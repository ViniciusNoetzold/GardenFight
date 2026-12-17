"""Combate lateral entre as chamadas da fita."""
import math
from functools import lru_cache
import pygame as pg
from herbarium import text, button, frame, GOLD, MINT, PAPER, FADE
from pixel_art import crop_and_scale
from table_music import chime
from island_duel import COLORS, INK, NAMES, BACK, portrait

FLOOR=552
POSTS=(175,640,1105)
DEVICES=("Sino","Válvula","Lanterna","Pêndulo")
WARN=("Salte sobre a onda","Pule a roda ou use o dash","Saia da chuva de asas","Fuja dos ponteiros")
FORMS=(("Bronze","Campanário","Carrilhão"),("Moinho","Turbina","Engrenagem"),
       ("Crisálida","Luar","Eclipse"),("Minuto","Hora","Meia-noite"))
RED=(255,89,86)
BUTTONS=[pg.Rect(29+204*i,648,196,49) for i in range(6)]

@lru_cache(4)
def scenery(i):
    from after_atlas import vista
    return pg.transform.scale(vista(i+4),(1280,580))

def form(s,i,phase,x,y,t,size=156):
    x,y=round(x),round(y)
    c=COLORS[i]
    # Apêndices articulados por forma, inclusive durante a chamada musical.
    for side in (-1,1):
        for k in range(phase):
            a=t*(1.7+k)+k*math.pi
            px=x+side*round(size*(.57+.17*k+.07*math.sin(a)))
            py=y+round(size*(.23*math.cos(a)+.25*k-.12))
            if i==0:
                pg.draw.line(s,GOLD,(x,y-40),(px,py),5)
                pg.draw.polygon(s,c,[(px-10,py-18),(px+10,py-18),(px+23,py+14),(px-23,py+14)])
                pg.draw.circle(s,PAPER,(px,py+16),6)
            elif i==1:
                for j in range(8):
                    b=a+j*math.pi/4
                    pg.draw.line(s,c,(px,py),(px+32*math.cos(b),py+32*math.sin(b)),9)
                pg.draw.circle(s,INK,(px,py),24)
                pg.draw.circle(s,GOLD,(px,py),16,5)
            elif i==2:
                pg.draw.polygon(s,c if not k else GOLD,[(x,y),(px,py-48),(px+side*34,py),(px,py+42)])
                pg.draw.circle(s,INK,(px,py),17)
                pg.draw.circle(s,PAPER,(px,py),9)
            else:
                b=side*a
                tip=(x+size*.85*math.cos(b),y+size*.64*math.sin(b))
                pg.draw.line(s,GOLD,(x,y),tip,6)
                pg.draw.circle(s,c,tip,10)
    img=portrait(i,int(t*4)%2)
    width=size*(1+.2*math.sin(7*t)) if i==2 else size
    img=pg.transform.scale(img,(round(width),size))
    if i==0:
        img=pg.transform.rotate(img,15*math.sin(t*5))
    if i==1:
        img=pg.transform.rotate(img,t*75%360)
    s.blit(img,img.get_rect(center=(x,y)))

class Arena:
    def __init__(self,g,d):
        self.d=d
        self.x=640.
        self.y=FLOOR
        self.vy=0.
        self.face=1
        self.pointer=0
        self.dash=self.cool=self.hurt=self.swing=self.flash=0.
        self.idle=crop_and_scale(g.player_img_right,78)
        self.walk=[crop_and_scale(img,78) for img in g.player_anims["right"]["walk"]]
        self.begin(g)

    def begin(self,g):
        d=self.d
        self.i=d.i
        first=d.answer[-1]
        self.order=[first,(first+1+d.round%2)%3]
        if d.phase==2:
            self.order.append(3-sum(self.order))
        self.counter=self.slow=self.pause=self.shake=self.notice=0.
        self.sparks=[]
        self.parried=False
        self.index=0
        self.hits=3+d.phase
        self.open=0.
        self.bx=640
        self.by=232
        self.pointer=0
        self.waves=[]
        self.delay=.65
        self.warning=0.
        self.marks=[]
        self.hurt=self.swing=self.flash=self.dash=0.
        self.cool=0.
        self.vy=0.
        self.y=FLOOR
        g.sfx.play("pickup")

    def impact(self,g,x,y,color,heavy=False):
        if g.settings.get("animations_enabled",True):
            if g.settings.get("duel_pause",True):
                self.pause=.065 if heavy else .038
            if g.settings.get("screen_shake",True):
                self.shake=.15 if heavy else .09
        if g.settings.get("particles_enabled",True):
            for k in range(18 if heavy else 11):
                a=2.4*k
                v=115+43*(k%6)
                self.sparks.append([x,y,v*math.cos(a),v*math.sin(a)-90,.24+.055*(k%4),color if k%3 else PAPER])

    def move(self,g,pad=None):
        keys=pg.key.get_pressed()
        return (int(keys[pg.K_d] or keys[pg.K_RIGHT])-int(keys[pg.K_a] or keys[pg.K_LEFT])
                or self.pointer or (pad or g.gamepad.get_combat_state())["move_dir"])

    def event(self,g,e):
        k=e.key if e.type==pg.KEYDOWN else None
        if e.type in (pg.MOUSEBUTTONUP,pg.WINDOWFOCUSLOST):
            self.pointer=0
        if e.type==pg.MOUSEBUTTONDOWN:
            p=g.to_virtual_pos(e.pos)
            if e.button==3:
                k=pg.K_LSHIFT
            elif e.button==1:
                if BACK.collidepoint(p):
                    return True
                k=pg.K_j
                for j,b in enumerate(BUTTONS):
                    if b.collidepoint(p):
                        if j<2:
                            self.pointer=2*j-1
                            return False
                        k=(pg.K_SPACE,pg.K_LSHIFT,pg.K_f,pg.K_j)[j-2]
        if k==pg.K_ESCAPE:
            return True
        if k in (pg.K_SPACE,pg.K_w,pg.K_UP,pg.K_RETURN) and self.y==FLOOR:
            self.vy=-800.
            g.sfx.play("jump")
        elif k in (pg.K_LSHIFT,pg.K_RSHIFT) and not self.cool:
            self.face=getattr(e,"direction",None) or self.move(g) or self.face
            self.parried=False
            self.dash=.21
            self.cool=1.05
            g.sfx.play("dash")
        elif k in (pg.K_f,pg.K_c) and not self.open:
            j=self.order[self.index]
            if abs(self.x-POSTS[j])<=95 and self.y>FLOOR-115:
                self.index+=1
                chime(g,j)
                if self.index==len(self.order):
                    self.open=5.6
                    self.bx=640 if j!=1 else (175 if self.x>640 else 1105)
                    self.by=FLOOR-84
                    self.warning=0.
                    self.waves.clear()
                    g.sfx.play("pickup")
        elif k in (pg.K_j,pg.K_x,pg.K_z,pg.K_r) and not self.swing:
            self.swing=.34
            g.sfx.play("shoot")
            if self.open and abs(self.x-self.bx)<=148 and self.y>FLOOR-168:
                self.face=1 if self.x<self.bx else -1
                self.flash=.15
                self.hits=max(0,self.hits-(2 if self.counter else 1))
                self.impact(g,self.bx-self.face*45,self.by,GOLD,bool(self.counter or not self.hits))
                self.counter=False
                g.sfx.play("hit")
                if not self.hits:
                    d=self.d
                    d.round+=1
                    d.state="won" if d.round==6 else "transform" if d.round%2==0 else "strike"
                    d.left=1.65 if d.state=="transform" else .85
                    if d.state=="transform":
                        d.hp=min(5,d.hp+1)
                    g.sfx.play("level_up")
        return False

    def telegraph(self,g):
        phase=self.d.phase
        self.warning=1.15-.13*phase
        self.side=1 if self.x>=640 else -1
        self.marks=[round(self.x)]
        if self.i>=2:
            for j in range(phase+1):
                self.marks.append(70+(self.marks[0]+(j+1)*335-70)%1140)
        g.sfx.play("elite_spawn")

    def release(self):
        phase=self.d.phase
        speed=420+70*phase
        if self.i==0:
            for side in (-1,1):
                self.waves.append([self.marks[0],FLOOR-23,side*speed,0,46,.0])
        elif self.i==1:
            self.waves.append([40 if self.side>0 else 1240,FLOOR-48,self.side*speed,0,92,0])
        elif self.i==2:
            for j,x in enumerate(self.marks):
                self.waves.append([x,135,0,speed,64,.09*j])
        else:
            for j,x in enumerate(reversed(self.marks)):
                self.waves.append([x,FLOOR-15,0,-speed,56,.22*j])
        self.delay=1.28-.17*phase

    def tick(self,g,dt,move):
        for key in ("cool","dash","hurt","swing","flash"):
            setattr(self,key,max(0.,getattr(self,key)-dt))
        if move and not self.dash:
            self.face=move
        self.x=min(1242,max(38,self.x+dt*(self.face*1000 if self.dash else move*427)))
        self.vy+=1860*dt
        self.y=min(FLOOR,self.y+self.vy*dt)
        if self.y==FLOOR:
            self.vy=0.
        if self.open:
            self.open=max(0.,self.open-dt)
            if not self.open:
                self.d.expired+=1
                self.index=0
                self.delay=.5
            return
        self.bx=640+290*math.sin(self.d.t*1.3)
        self.by=230+26*math.sin(self.d.t*2.7)
        if self.warning:
            self.warning=max(0.,self.warning-dt)
            if not self.warning:
                self.release()
        else:
            self.delay-=dt
            if self.delay<=0:
                self.telegraph(g)
        body=pg.Rect(self.x-19,self.y-71,38,71)
        for w in self.waves[:]:
            if w[5]>0:
                w[5]-=dt
                continue
            w[0]+=w[2]*dt
            w[1]+=w[3]*dt
            x,y,_,_,size,_=w
            if x<-60 or x>1340 or y<82 or y>FLOOR+42:
                self.waves.remove(w)
            elif body.colliderect(pg.Rect(x-size*.43,y-size*.43,size*.86,size*.86)):
                if self.dash:
                    self.waves.remove(w)
                    if self.dash>=.12 and not self.parried and not self.hurt:
                        self.parried=True
                        self.counter=True
                        self.d.perfect+=1
                        self.notice=.85
                        self.slow=.32 if g.settings.get("animations_enabled",True) else 0.
                        self.impact(g,x,y,MINT,True)
                        chime(g,3)
                    else:
                        g.sfx.play("pickup")
                elif not self.hurt:
                    self.hurt=1.25
                    self.d.damage+=1
                    self.impact(g,self.x,self.y-45,RED)
                    self.d.hp-=1
                    g.sfx.play("hit")
                    if not self.d.hp:
                        self.d.state="lost"
                        return

    def update(self,g,dt):
        pad=g.gamepad.get_combat_state()
        move=self.move(g,pad)
        if pad["dash_edge"]:
            self.event(g,pg.event.Event(pg.KEYDOWN,key=pg.K_LSHIFT,direction=move))
        if pad["shoot_held"] and not self.swing:
            self.event(g,pg.event.Event(pg.KEYDOWN,key=pg.K_j))
        self.moving=bool(move)
        for p in self.sparks:
            p[0]+=p[2]*dt
            p[1]+=p[3]*dt
            p[3]+=800*dt
            p[4]-=dt
        self.sparks=[p for p in self.sparks if p[4]>0]
        self.shake=max(0.,self.shake-dt)
        self.notice=max(0.,self.notice-dt)
        pause=min(dt,self.pause)
        self.pause-=pause
        dt-=pause
        slow=min(dt,self.slow)
        self.slow-=slow
        dt-=.6*slow
        while dt>0 and self.d.state=="arena":
            delta=min(dt,1/120)
            self.tick(g,delta,move)
            dt-=delta

    def device(self,s,j,t):
        x=POSTS[j]
        c=GOLD if not self.open and self.order[self.index]==j else MINT if j in self.order[:self.index] else FADE
        s.fill(INK,(x-33,490,66,62))
        s.fill(c,(x-27,497,54,6))
        pg.draw.circle(s,INK,(x,448),43)
        pg.draw.circle(s,c,(x,448),39,3)
        if self.i==0:
            pg.draw.polygon(s,c,[(x-12,427),(x+12,427),(x+23,460),(x-23,460)])
            pg.draw.circle(s,c,(x,467),6)
        elif self.i==1:
            pg.draw.circle(s,c,(x,448),25,6)
            for n in range(4):
                a=t+n*math.pi/2
                pg.draw.line(s,c,(x,448),(x+24*math.cos(a),448+24*math.sin(a)),5)
        elif self.i==2:
            pg.draw.polygon(s,c,[(x,420),(x+20,448),(x,476),(x-20,448)])
            pg.draw.circle(s,PAPER,(x,448),8)
        else:
            a=.75*math.sin(4*t)
            p=(x+22*math.sin(a),438+22*math.cos(a))
            pg.draw.line(s,c,(x,423),p,5)
            pg.draw.circle(s,c,p,12)
        if c==GOLD:
            y=386+round(6*math.sin(t*6))
            pg.draw.polygon(s,GOLD,[(x-14,y-13),(x+14,y-13),(x,y+3)])

    def draw(self,g):
        d=self.d
        s,f=g.screen,g.menu_fonts
        c=COLORS[self.i]
        pad=g.gamepad.using_gamepad
        t=d.t if g.settings.get("animations_enabled",True) else 0.
        from island_show import weather
        s.blit(scenery(self.i),(0,0))
        weather(s,self.i,d.phase,t,g.settings.get("particles_enabled",True))
        if g.settings.get("particles_enabled",True):
            for k in range(10+d.phase*6):
                px=(k*211+int(t*33))%1280
                py=135+(k*79-int(t*29))%371
                s.fill(c,(px,py,3,3))
        s.fill(INK,(0,FLOOR,1280,720-FLOOR))
        s.fill(c,(0,FLOOR,1280,6))
        for j in range(3):
            self.device(s,j,t)
        if self.warning:
            for a in self.marks:
                if self.i==1:
                    a=65 if self.side>0 else 1215
                pg.draw.rect(s,RED,(a-42,348 if self.i>=2 else 475,84,204 if self.i>=2 else 77),4)
                text(s,f["h2"],"!",a,390 if self.i>=2 else 510,RED)
        for x,y,_,_,size,delay in self.waves:
            if delay>0:
                continue
            pg.draw.circle(s,RED,(x,y),size//2)
            pg.draw.circle(s,PAPER,(x,y),size//2,3)
            if self.i==1:
                s.blit(pg.transform.scale(portrait(1,0),(84,84)),(x-42,y-42))
            elif self.i==2:
                s.blit(pg.transform.scale(portrait(2,0),(56,56)),(x-28,y-28))
            elif self.i==3:
                pg.draw.polygon(s,INK,[(x,y-24),(x-12,y+13),(x+12,y+13)])
            else:
                pg.draw.circle(s,GOLD,(x,y),13,4)
        if d.state=="transform":
            scale=1-d.left/1.65
            pg.draw.circle(s,c,(640,295),round(60+235*scale),5)
            form(s,self.i,d.phase+int(scale>.45),640,295,t,round(160+90*math.sin(math.pi*scale)))
        else:
            recoil=round(self.face*self.flash*100) if t else 0
            form(s,self.i,d.phase,self.bx+recoil,self.by,t)
        if self.flash:
            pg.draw.circle(s,PAPER,(self.bx,self.by),92,6)
        x,y=round(self.x),round(self.y)
        if self.counter:
            pg.draw.circle(s,MINT,(x,y-39),49,3)
        if self.dash:
            from world_trophies import trail
            trail(g,s,x,y-38,self.face,t)
            pg.draw.line(s,MINT,(x-116*self.face,y-38),(x,y-38),14)
        sprite=self.walk[int(t*9)%len(self.walk)] if getattr(self,"moving",False) and y==FLOOR else self.idle
        if self.face<0:
            sprite=pg.transform.flip(sprite,True,False)
        s.blit(sprite,sprite.get_rect(midbottom=(x,y)))
        if self.hurt:
            pg.draw.circle(s,RED,(x,y-40),48,3)
        if self.swing:
            a=1.6-self.swing*8
            tip=(x+self.face*96*math.cos(a),y-37+85*math.sin(a))
            if t:
                arc=[(x+self.face*95*math.cos(a-.12*k),y-37+85*math.sin(a-.12*k)) for k in range(8)]
                pg.draw.lines(s,GOLD,False,arc,6)
            pg.draw.line(s,(194,125,76),(x,y-38),tip,10)
            blade=pg.Surface((36,46),pg.SRCALPHA)
            pg.draw.polygon(blade,PAPER,[(3,3),(33,3),(33,30),(18,44),(3,30)])
            pg.draw.polygon(blade,FADE,[(18,6),(30,6),(30,27),(18,39)])
            blade=pg.transform.rotate(blade,self.face*(90-math.degrees(a)))
            s.blit(blade,blade.get_rect(center=tip))
        for px,py,vx,vy,life,color in self.sparks:
            pg.draw.line(s,color,(px,py),(px-vx*.035,py-vy*.035),max(1,round(life*14)))
        if self.shake:
            old=s.get_clip()
            s.set_clip((0,102,1280,450))
            s.scroll(round(44*self.shake*math.sin(t*130)),round(24*self.shake*math.cos(t*111)))
            s.set_clip(old)
        if self.notice:
            frame(s,pg.Rect(422,112,436,43),MINT)
            text(s,f["hud"],"Esquiva perfeita!",640,134,MINT)
        frame(s,pg.Rect(16,12,1248,88),c)
        button(s,BACK,f["body"],"Sair [B]" if pad else "Sair [Esc]",False)
        text(s,f["hud"],NAMES[self.i]+"    •    "+FORMS[self.i][d.phase],640,39,c)
        for j in range(6):
            s.fill(c if j<6-d.round else (66,45,67),(410+78*j,68,72,10))
        for j in range(5):
            s.fill(MINT if j<d.hp else (66,45,67),(1050+j*33,48,28,14))
        if d.state=="transform":
            hint="Nova forma   •   "+FORMS[self.i][d.phase+1]
        elif self.open:
            hint=f"Guarda aberta!   •   Aproxime-se e golpeie   •   {self.hits} restantes   /   {self.open:.1f} s"
        else:
            hint=f"{DEVICES[self.i]} {self.order[self.index]+1}   •   Ative o mecanismo dourado   •   {self.index}/{len(self.order)}"
        text(s,f["hud"],hint,640,583,GOLD)
        status="Dash pronto" if not self.cool else f"Dash  {self.cool:.1f} s"
        if self.counter:
            status+="    •    Próximo golpe ×2"
        text(s,f["body"],WARN[self.i] if self.warning else status,640,620,RED if self.warning else MINT)
        labels=("←","→","Pular A","Dash LT","Usar Y","Pá X / RT") if pad else ("Esq. [A]","Dir. [D]","Pular [Espaço]","Dash [Shift]","Usar [F]","Pá [J / clique]")
        for b,label in zip(BUTTONS,labels):
            button(s,b,f["body"],label,b.collidepoint(g.get_virtual_mouse()))
