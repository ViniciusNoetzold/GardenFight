"""Expedição do poço. O marco de cada galeria pertence ao perfil, fora do save da História."""
import math
import pygame as pg
import movement
import danger_cues
import well_art as art
from herbarium import text, frame, button, paragraph, MINT, GOLD, FADE, PAPER
from meta_progression import save_meta_progress, FormStats
from orchard_art import young_seven
from pixel_art import crop_and_scale

ENTRY=pg.Rect(919,464,315,48)
START=pg.Rect(862,594,337,55)
FLOOR=616
NAMES=("A cisterna dos assobios","A mina das vozes","O relógio de barro")
FORMS=("Zelador do Poço","Coroa da Semente Zero","Coração de Tonico")
RELICS=(("Pavio de cobre","O eco alcança mais longe e desfaz disparos."),
        ("Chave de dar corda","O primeiro golpe de cada galeria é absorvido."),
        ("Colher da Zu","Na próxima descida, K-7 dispara mais rápido."))
# Cada ponto marca o centro de uma plataforma e a altura dos pés.
ROOMS=(
    ((500,492),(1160,616),(1770,492),(2320,368)),
    ((460,616),(1010,492),(1590,368),(2240,492),(2800,368)),
    ((520,492),(1090,368),(1570,492)),
)
EXITS=(2720,3140,1930)
STORY=(
    ("A cisterna dos assobios","K-7",
     "O balde subiu com duas marcas de dedo. Uma era do Vô. A outra era minha. Eu nunca desci aqui.",
     "Leve a lanterna até cada lampião. Use o eco perto dele. O pulso também revela as pragas para K-7."),
    ("A mina das vozes","Vô Tonico • fita 03",
     "Fiz um molde da sua mão, Sete. Quando a Zu batia na panela, ele respondia pelo cano. Era pra ela saber que eu tava bem.",
     "Use o eco perto das pontes de cristal para solidificá-las por 5 segundos. O pavio também apaga gotas roxas."),
    ("O relógio de barro","K-7",
     "A Semente Zero fez raiz no molde. Ela aprendeu a bater duas vezes. Mas quem continua dando corda no relógio?",
     "Passe pelos pêndulos com o dash. Acenda os três lampiões e use o eco para abrir a couraça do Zelador."),
    ("A segunda batida","Vô Tonico • última gravação",
     "A primeira pancada era a mola, Sete. A segunda era eu. Ontem a mola quebrou. Hoje bati duas vezes pra você não se assustar.",
     "No fundo da caixa há uma colher ainda morna e terra vermelha nas dobradiças de uma portinha."),
    ("Um lugar à mesa","K-7",
     "Encostei a colher no cano. Uma batida. Do outro lado, alguém errou o começo da valsa da Zu. O Vô sempre erra no mesmo lugar.",
     "K-7 vira a fita. Pela primeira vez em quarenta anos, grava a própria voz. “Pode subir, Antônio. Eu cuido da horta.”"),
)


def marker(g):
    return g.meta.get("side_b",0)


def village_icon(g,t):
    s=g.screen
    s.blit(art.well(),(885,332))
    art.shine(s,949,396,art.MINT,48)
    from continuations import available
    key="Y" if g.gamepad.using_gamepad else "P"
    name="O Lado B" if available(g.meta,"well") else "Poço  •  Após o Pomar"
    button(s,ENTRY,g.menu_fonts["body"],f"{name}   [{key}]",ENTRY.collidepoint(g.get_virtual_mouse()))


class Expedition:
    def __init__(self,g):
        self.hero=crop_and_scale(g.player_img_right,73)
        self.steps=[crop_and_scale(im,73) for im in g.player_anims["right"]["walk"]]
        self.k7=crop_and_scale(young_seven(),58)
        self.module=g.meta.get("well_module","")
        self.index=min(marker(g),2) if marker(g)<3 else 0
        self.state="choose"
        self.t=0.
        self.cam=0
        self.voice_clock=0.
        self.notice=""
        self.notice_time=0.

    def say(self,msg,duration=3.):
        self.notice=msg
        self.notice_time=duration

    def scene(self,g,index):
        self.scene_id=index
        self.state="scene"
        self.voice_clock=0.
        who=STORY[index][1].split(" •")[0].upper()
        g.dialogue_voice.begin(who,STORY[index][2])
        g.sfx.play("click")

    def start(self,g):
        self.state="explore"
        self.cam=0
        self.t=0.
        self.x,self.y=110.,float(FLOOR)
        self.bridges=0.
        self.vx=self.vy=0.
        self.facing=1
        self.grounded=True
        self.dash=self.cool=self.pulse=self.echo_cd=self.hurt=self.fire=0.
        self.pending_jump=0.
        self.hp=6
        self.shield=marker(g)>=2
        self.lit=set()
        self.drops=[]
        self.beam=None
        self.beam_time=0.
        self.boss_hp=0
        self.notice_time=0.
        self.enemies=[]
        for i,(x,y) in enumerate(ROOMS[self.index]):
            kind=(self.index+i)%3
            self.enemies.append(dict(kind=kind,x=x+106,y=y-65,base=x+106,
                                     height=y-65,hp=3+kind,seen=0.,cd=1.35))
        self.platforms=[(x,y,236) for x,y in ROOMS[self.index] if y<FLOOR]
        for x,y in ROOMS[self.index]:
            if y==368:
                self.platforms.append((x-209,492,158))
        self.say(("K-7   •   Fique perto da chama e solte um eco.",
                  "K-7   •   O eco também desfaz disparos.",
                  "K-7   •   A chave absorve o primeiro golpe.")[self.index])

    def event(self,g,e):
        key=e.key if e.type==pg.KEYDOWN else None
        if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
            p=g.to_virtual_pos(e.pos)
            if START.collidepoint(p):
                key=pg.K_RETURN
            if self.state=="choose" and 188<=p[1]<=478:
                for i in range(3):
                    if abs(p[0]-(256+i*384))<174 and i<=marker(g):
                        self.index=i
        if key==pg.K_ESCAPE:
            g.dialogue_voice.stop()
            if self.state in ("explore","boss"):
                self.resume=self.state
                self.state="paused"
            else:
                return True
        elif self.state=="choose" and key in (pg.K_LEFT,pg.K_a,pg.K_RIGHT,pg.K_d):
            self.index=(self.index+(1 if key in (pg.K_RIGHT,pg.K_d) else -1))%min(3,marker(g)+1)
        elif self.state in ("explore","boss"):
            if key in (pg.K_RETURN,pg.K_SPACE,pg.K_UP,pg.K_w):
                self.pending_jump=.14
            if key in (pg.K_r,pg.K_LSHIFT,pg.K_RSHIFT,pg.K_x) and self.cool<=0:
                self.dash=movement.DASH_DURATION
                self.cool=1.25
                self.vy=0.
                g.sfx.play("dash")
            if key in (pg.K_f,pg.K_c):
                self.echo(g)
        elif key in (pg.K_RETURN,pg.K_SPACE,pg.K_f):
            if self.state=="choose":
                self.scene(g,self.index)
            elif self.state=="scene":
                g.dialogue_voice.stop()
                if self.scene_id==3:
                    self.scene(g,4)
                elif self.scene_id==4:
                    self.state="won"
                else:
                    self.start(g)
            elif self.state=="paused":
                self.state=self.resume
            elif self.state=="lost":
                if self.boss_hp:
                    self.start(g)
                    self.duel(g)
                else:
                    self.start(g)
            elif self.state=="won":
                if self.index==2:
                    return True
                self.index+=1
                self.scene(g,self.index)
        return False

    def echo(self,g):
        if self.echo_cd>0:
            return
        self.bridges=5.
        self.pulse=.56
        self.echo_cd=1.7
        self.origin=(self.x,self.y-40)
        self.range=335 if self.module=="light" else 275 if marker(g)>=1 else 205
        g.sfx.play("pickup")
        def close(x,y):
            return math.dist(self.origin,(x,y))<=self.range
        if marker(g)>=1:
            self.drops=[d for d in self.drops if not close(*d[:2])]
        if self.state=="boss":
            self.exposed=3.2 if self.module=="echo" else 2.45
            self.say("K-7   •   A engrenagem abriu!",1.25)
            return
        for i,(x,y) in enumerate(ROOMS[self.index]):
            if i not in self.lit and close(x,y-39) and abs(self.y-y)<94:
                self.lit.add(i)
                healing="   •   +1 vida" if self.hp<6 else ""
                self.hp=min(6,self.hp+1)
                self.say(f"Lampião {len(self.lit)}/{len(ROOMS[self.index])} aceso"+healing,1.4)
        for m in self.enemies:
            if close(m["x"],m["y"]):
                m["seen"]=6. if self.module=="echo" else 4.
                m["hp"]-=1

    def complete(self,g):
        g.meta["side_b"]=max(marker(g),self.index+1)
        g.meta=save_meta_progress(g.meta)
        g.sfx.play("level_up")
        if self.index==2:
            self.scene(g,3)
        else:
            self.state="won"

    def duel(self,g):
        self.state="boss"
        self.cam=0
        self.hurt=self.pending_jump=self.beam_time=self.fire=0.
        self.grounded=True
        self.x,self.y=250.,float(FLOOR)
        self.vx=self.vy=self.dash=self.cool=self.echo_cd=self.pulse=0.
        self.hp=6
        self.shield=True
        self.enemies=[]
        self.platforms=[]
        self.drops=[]
        self.stats=FormStats("zelador")
        self.form=0
        self.boss_hp=36
        self.exposed=0.
        self.attack=0
        self.zones=[]
        self.timer=2.4
        self.say("Zelador   •   PROIBIDO ACORDAR O HOMEM DO OUTRO LADO.",2.3)

    def damage(self,g):
        if self.dash>0 or self.hurt>0:
            return
        if self.shield:
            self.shield=False
            self.say("A chave de Tonico absorveu o golpe.",1.4)
        else:
            self.hp-=1
            if self.state=="boss":
                self.stats.hits+=1
        self.hurt=1.15
        g.sfx.play("hit")
        if self.hp<=0:
            if self.state=="boss":
                self.stats.finish(g,self.form)
            self.state="lost"

    def shoot(self,x,y):
        dx,dy=self.x-x,self.y-34-y
        v=260/max(1,math.hypot(dx,dy))
        self.drops.append([x,y,dx*v,dy*v])

    def boss(self,g,dt,body):
        self.stats.time+=dt
        self.timer-=dt
        self.exposed=max(0.,self.exposed-dt)
        if self.timer<=0:
            self.stats.attacks+=1
            self.attack+=1
            if self.attack%3==0 and self.form>=1:
                self.zones=[pg.Rect(0,FLOOR-42,1280,42)]
            else:
                self.zones=[pg.Rect(self.x-69,100,138,516)]
                if self.form==2:
                    self.zones.extend(pg.Rect(self.x+d*270-58,100,116,516) for d in (-1,1))
            if self.form:
                self.shoot(1024,344)
            self.timer=(2.35,2.02,1.85)[self.form]
            self.warning=.98-.12*self.form
            kind="sweep" if self.zones[0].width>500 else "arcane_pillar"
            g.sfx.play(danger_cues.SOUNDS[kind])
        if self.zones:
            self.warning-=dt
            if self.warning<=0:
                if body.collidelist(self.zones)!=-1:
                    self.damage(g)
                if self.warning<-.20:
                    self.zones=[]
        if self.state!="boss":
            return
        if self.exposed>0 and self.fire<=0:
            self.zap(g,1024,344)
            self.boss_hp-=1
            if self.boss_hp%12==0:
                self.stats.finish(g,self.form)
            if self.boss_hp==0:
                self.complete(g)
            elif self.boss_hp in (24,12):
                self.form+=1
                self.zones=[]
                self.drops=[]
                self.timer=2.35
                self.exposed=0
                self.echo_cd=0
                self.say(("Semente Zero   •   EU SEI IMITAR A MÃO DELE.",
                          "K-7   •   O coração é de barro. O som vem de trás!")[self.form-1],2.2)
                g.sfx.play("level_up")

    def zap(self,g,x,y):
        self.beam=(x,y)
        self.beam_time=.12
        self.fire=.27 if self.module=="speed" else .33 if marker(g)==3 else .42
        g.sfx.play("shoot")

    def update(self,g,dt):
        if self.state=="scene":
            self.voice_clock+=dt
            g.dialogue_voice.update(self.voice_clock,34,g.settings)
            return
        if self.state not in ("explore","boss"):
            return
        while dt>0 and self.state in ("explore","boss"):
            step=min(dt,1/60)
            self.step(g,step)
            dt-=step

    def pendulums(self):
        if self.index==2 and self.state=="explore":
            for x in (760,1330,1750):
                a=.48*math.sin(self.t*2.2+x)
                yield x,round(x+math.sin(a)*431),round(119+math.cos(a)*431)

    def step(self,g,dt):
        self.t+=dt
        for key in ("bridges","pulse","echo_cd","cool","hurt","notice_time","beam_time","fire"):
            setattr(self,key,max(0.,getattr(self,key)-dt))
        keys=pg.key.get_pressed()
        move=int(keys[pg.K_d] or keys[pg.K_RIGHT])-int(keys[pg.K_a] or keys[pg.K_LEFT])
        move=move or g.gamepad.get_combat_state()["move_dir"]
        arena=self.state=="boss"
        end=1280 if arena else EXITS[self.index]+110
        if self.dash>0:
            if self.dash==movement.DASH_DURATION and move:
                self.facing=move
            self.x+=self.facing*movement.DASH_SPEED*min(self.dash,dt)
            self.vx=0
        else:
            if move:
                self.facing=move
            self.vx=movement.steer(self.vx,move*movement.RUN_SPEED,dt)
            self.x+=self.vx*dt
            if self.pending_jump and self.grounded:
                self.vy=-810.
                self.pending_jump=0.
                g.sfx.play("jump")
            self.pending_jump=max(0.,self.pending_jump-dt)
            old=self.y
            self.vy+=1850*dt
            self.y+=self.vy*dt
            self.grounded=False
            for x,y,width in sorted(self.platforms+[(end/2,FLOOR,end)],key=lambda p:p[1]):
                if self.index==1 and width==158 and not self.bridges:
                    continue
                if abs(self.x-x)<=width/2 and old<=y<=self.y:
                    self.y=y
                    self.vy=0.
                    self.grounded=True
                    break
        self.x=max(32,min(end-32,self.x))
        self.cam=max(0,min(end-1280,self.x-490))
        body=pg.Rect(self.x-18,self.y-65,36,65)
        if arena:
            self.boss(g,dt,body)
            if self.state!="boss":
                return
        else:
            for _,px,py in self.pendulums():
                if body.inflate(52,52).collidepoint(px,py):
                    self.damage(g)
            for m in self.enemies[:]:
                m["seen"]=max(0.,m["seen"]-dt)
                m["x"]=m["base"]+99*math.sin(self.t*1.65+m["base"])
                m["y"]=m["height"]+34*math.cos(self.t*2+m["base"])
                dist=math.dist((self.x,self.y-34),(m["x"],m["y"]))
                if m["seen"] and dist<530 and not self.fire and m["hp"]>0:
                    self.zap(g,m["x"],m["y"])
                    m["hp"]-=1
                if m["hp"]<=0:
                    self.enemies.remove(m)
                    continue
                if dist<48:
                    self.damage(g)
                if dist<470 and m["kind"]!=0:
                    m["cd"]-=dt
                    if m["cd"]<=0:
                        self.shoot(m["x"],m["y"])
                        m["cd"]=2.25 if m["kind"]==1 else 1.73
            if self.state=="lost":
                return
            if self.x>=EXITS[self.index]-36 and len(self.lit)==len(ROOMS[self.index]):
                if self.index==2:
                    self.duel(g)
                else:
                    self.complete(g)
                return
        for d in self.drops[:]:
            d[0]+=d[2]*dt
            d[1]+=d[3]*dt
            if body.inflate(18,18).collidepoint(d[:2]):
                self.damage(g)
                self.drops.remove(d)
            elif not 0<d[0]<end or not 50<d[1]<FLOOR:
                self.drops.remove(d)
        self.dash=max(0.,self.dash-dt)


    def draw(self,g):
        s,f=g.screen,g.menu_fonts
        i=self.index
        t=self.t if g.settings.get("animations_enabled",True) else 0.
        cam=round(self.cam)
        art.scenery(s,i,cam,t)
        pad=g.gamepad.using_gamepad
        if self.state not in ("explore","boss"):
            self.panel(g)
            return
        boss=self.state=="boss"
        for anchor,px,py in self.pendulums():
            pg.draw.line(s,art.INK,(anchor-cam,100),(px-cam,py),9)
            pg.draw.line(s,GOLD,(anchor-cam,100),(px-cam,py),3)
        for x,y,w in self.platforms:
            if i==1 and w==158:
                if not self.bridges:
                    for a in range(-75,76,20):
                        s.fill(art.PINK,(x-cam+a,y,11,4))
                    text(s,f["body"],"Use o eco",x-cam,y-24,PAPER)
                    continue
                color=art.PINK if self.bridges<=1.7 else GOLD
                s.fill(color,(x-cam-w//2,y-8,round(w*self.bridges/5),5))
                frame(s,pg.Rect(x-cam-68,y+26,136,29),color)
                label="Renove" if self.bridges<=1.7 else "Cristal"
                text(s,f["small"],f"{label}  {math.ceil(self.bridges*10)/10:.1f} s",x-cam,y+41,color)
            s.blit(art.ledge(i,w,False),(x-w//2-cam,y))
        s.blit(art.ledge(i,1280,True),(0,FLOOR))
        x,y=round(self.x)-cam,round(self.y)
        guide=(max(47,min(1230,x-self.facing*91)),y-119+round(7*math.sin(t*4)))
        if boss:
            target=(1024,344)
            art.shine(s,*target,(GOLD,art.PINK,MINT)[self.form],233)
            img=art.warden(self.form,int(t*3)%2)
            s.blit(img,img.get_rect(center=(1024,344+round(10*math.sin(t*2)))))
            if not self.exposed:
                pg.draw.circle(s,GOLD,target,172,4)
                frame(s,pg.Rect(855,526,338,40),GOLD)
                text(s,f["body"],"Use o eco para romper a proteção",1024,546,GOLD)
            for z in self.zones:
                if self.warning>0:
                    kind="sweep" if z.width>500 else "arcane_pillar"
                    pg.draw.rect(s,danger_cues.COLORS[kind],z,4)
                    danger_cues.badge(s,kind,(max(20,min(1260,z.centerx)),z.bottom-85),self.warning/(.98-.12*self.form))
                    for j in range(z.left+8,z.right,24):
                        s.fill(art.PINK,(j,z.bottom-16,11,14))
                    text(s,f["hud"],"PULE" if z.width>500 else "SAIA",max(60,min(1220,z.centerx)),z.bottom-38,PAPER)
                else:
                    s.fill(art.PINK,z)
                    pg.draw.rect(s,PAPER,z,6)
        else:
            exit_x=EXITS[i]-cam
            ready=len(self.lit)==len(ROOMS[i])
            c=MINT if ready else FADE
            if -120<exit_x<1400:
                pg.draw.rect(s,art.INK,(exit_x-54,444,108,172),border_radius=38)
                pg.draw.rect(s,c,(exit_x-54,444,108,172),6,border_radius=38)
                for a in range(3):
                    u=exit_x-24+20*a
                    pg.draw.lines(s,c,False,[(u,508),(u+12,524),(u,540)],5)
                text(s,f["body"],"ENTRAR" if ready else "Faltam luzes",exit_x,412,c)
            for j,(u,v) in enumerate(ROOMS[i]):
                if -90<u-cam<1370:
                    art.lamp(s,u-cam,v-40,j in self.lit)
            # A lanterna recorta a penumbra sem esconder os ataques.
            if not hasattr(self,"shade"):
                self.shade=pg.Surface((1280,616),pg.SRCALPHA)
            shade=self.shade
            shade.fill((7,4,23,134))
            for j,(u,v) in enumerate(ROOMS[i]):
                if j in self.lit:
                    pg.draw.circle(shade,(0,0,0,0),(u-cam,v-40),167)
            for j in range(8):
                pg.draw.circle(shade,(7,4,23,105-j*15),guide,280-16*j)
            s.blit(shade,(0,0))
            for m in self.enemies:
                a,b=round(m["x"])-cam,round(m["y"])
                img=art.creature(m["kind"],int(5*t)%2)
                if m["seen"]:
                    art.shine(s,a,b,MINT,76)
                    s.fill(MINT,(a-23,b-53,10*m["hp"],5))
                else:
                    img=img.copy()
                    img.set_alpha(155)
                s.blit(img,img.get_rect(center=(a,b)))
            missing=[p for j,p in enumerate(ROOMS[i]) if j not in self.lit]
            u,v=min(missing,key=lambda p:abs(p[0]-self.x)) if missing else (EXITS[i],FLOOR)
            a=max(87,min(1193,u-cam))
            info="SAÍDA" if not missing else "ECO" if abs(u-self.x)<150 and abs(v-self.y)<94 else "LUZ"
            info=("<  " if u-cam<87 else "")+info+("  >" if u-cam>1193 else "")
            frame(s,pg.Rect(a-46,v-143,92,29),GOLD)
            text(s,f["small"],info,a,v-128,GOLD)
        for _,px,py in self.pendulums():
            art.dial(s,px-cam,py,32,art.PINK)
        for a,b,_,_ in self.drops:
            art.circle(s,art.INK,a-cam,b,14)
            art.circle(s,art.PINK,a-cam,b,10)
            art.circle(s,PAPER,a-cam-2,b-2,5)
        if self.pulse:
            radius=round(self.range*(1-self.pulse/.56))
            pg.draw.circle(s,MINT,(round(self.origin[0])-cam,round(self.origin[1])),radius,4)
        if self.beam_time:
            pg.draw.line(s,MINT,guide,(self.beam[0]-cam,self.beam[1]),5)
        if self.dash:
            pg.draw.line(s,MINT,(x,y-36),(x-self.facing*102,y-36),7)
        body=self.steps[int(t*10)%len(self.steps)] if abs(self.vx)>50 and self.grounded else self.hero
        if self.facing<0:
            body=pg.transform.flip(body,True,False)
        if self.hurt:
            pg.draw.circle(s,art.PINK,(x,y-37),47,3)
        s.blit(body,body.get_rect(midbottom=(x,y)))
        art.shine(s,*guide,GOLD,153 if self.module=="light" else 99)
        s.blit(self.k7,self.k7.get_rect(center=guide))
        art.lamp(s,guide[0]+self.facing*39,guide[1]+14,True)
        frame(s,pg.Rect(17,14,1246,73),art.THEMES[i][2])
        text(s,f["small"],"O LADO B    /    0"+str(i+1),158,37,FADE)
        for n in range(6):
            s.fill(art.PINK if self.hp>n else (80,55,75),(52+n*34,53,29,13))
        if self.shield:
            text(s,f["small"],"+1",277,59,MINT)
        text(s,f["hud"],FORMS[self.form] if boss else NAMES[i],640,39,PAPER)
        if boss:
            s.fill((94,58,87),(424,59,432,10))
            s.fill(art.PINK,(424,59,self.boss_hp*12,10))
        else:
            text(s,f["body"],f"Lampiões   {len(self.lit)} / {len(ROOMS[i])}",640,65,GOLD)
        for a,title,cd in ((1008,"ECO",self.echo_cd),(1154,"DASH",self.cool)):
            text(s,f["body"],title,a,38,FADE)
            text(s,f["body"],f"{cd:.1f} s" if cd else "PRONTO",a,62,GOLD if cd else MINT)
        if self.notice_time>0:
            frame(s,pg.Rect(310,101,660,40),GOLD)
            text(s,f["body"],self.notice,640,121,PAPER,630)
        frame(s,pg.Rect(17,645,1246,55),art.THEMES[i][2])
        controls=("Direcional   mover      A   pular      X   dash      Y   eco      B   pausa" if pad else
                  "A / D   mover       Espaço   pular       Shift   dash       F   eco       Esc   pausa")
        text(s,f["body"],controls,640,672,PAPER)

    def panel(self,g):
        s,f=g.screen,g.menu_fonts
        i=self.index
        frame(s,pg.Rect(44,39,1192,636),art.THEMES[i][2],(21,16,37))
        text(s,f["small"],"O LADO B     /     POÇO DA VILA     •     4.8.6",640,82,MINT)
        action="Continuar"
        pad=g.gamepad.using_gamepad
        hint="B   voltar" if pad else "Esc   voltar à Vila"
        if self.state=="choose":
            text(s,f["h2"],"Onde a água guarda as vozes",640,132,GOLD)
            for j,name in enumerate(NAMES):
                a=256+j*384
                color=art.THEMES[j][2] if j<=marker(g) else FADE
                box=pg.Rect(a-175,191,350,286)
                frame(s,box,GOLD if j==i else (70,57,90))
                pic=pg.transform.scale(art.cavern(j).subsurface((80,125,920,430)),(332,155))
                s.blit(pic,(a-166,200))
                text(s,f["body"],name,a,389,color)
                state="Recuperada" if marker(g)>j else "Disponível" if marker(g)==j else "Trancada"
                text(s,f["small"],f"0{j+1}   /   {state}",a,428,PAPER if j==i else FADE)
            text(s,f["body"],"Escolha com as setas. Cada galeria concluída guarda uma relíquia e libera a próxima.",640,524,PAPER)
            text(s,f["small"],"As relíquias do poço só funcionam aqui. Voltar à Vila mantém as galerias concluídas.",640,558,FADE)
            action="Descer"
        else:
            if self.state=="scene":
                title,who,body,extra=STORY[self.scene_id]
            elif self.state=="won":
                title,extra=RELICS[i]
                who="Relíquia do Vô Tonico"
                body="O Sete limpa a peça na barra do seu avental e a encaixa no compartimento da lanterna."
                action="Voltar à Vila" if i==2 else "Próxima galeria"
            elif self.state=="paused":
                title,who,body,extra=NAMES[i],"Pausa","A lanterna continua acesa.","Sair reinicia a galeria atual. As relíquias conquistadas ficam com você."
            else:
                title,who="A luz se apagou","K-7"
                body="Eu marquei o caminho de volta com giz. Quer tentar de novo?"
                extra="Você volta ao início do duelo." if self.boss_hp else "Você volta ao início da galeria."
                action="Tentar de novo"
            text(s,f["h2"],title,640,152,GOLD)
            frame(s,pg.Rect(110,217,1060,308),art.THEMES[i][2])
            art.shine(s,268,370,art.THEMES[i][2],140)
            portrait=pg.transform.scale_by(self.k7,2.7)
            s.blit(portrait,portrait.get_rect(center=(267,366)))
            text(s,f["hud"],who,423,268,MINT,685,True)
            paragraph(s,f["body"],body,768,316,680,PAPER,26)
            paragraph(s,f["body"],extra,768,436,672,GOLD,25)
        text(s,f["body"],hint,220,621,FADE)
        button(s,START,f["body"],action+("  [A]" if pad else "  [Enter]"),START.collidepoint(g.get_virtual_mouse()))
