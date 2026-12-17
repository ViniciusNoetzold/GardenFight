"""Duelos da fita. Uma chamada musical e uma resposta por vez."""
import math
from functools import lru_cache
import pygame as pg
from herbarium import frame, text, button, GOLD, PAPER, MINT, FADE
from table_music import chime
from pixel_art import _render_pixel_grid

NAMES=("Badalo Teimoso","Roda de Lodo","Dama do Luar","Relojoeiro Rubro")
CUES=("Repita as notas da valsa.","Abra a única válvula livre a cada batida.",
      "Siga as asas no reflexo da água.","Devolva as notas da última para a primeira.")
END=("O sino sossegou. Zu reconheceu a segunda voz debaixo da feira.",
     "Quando a raiz bebe a lua…","…a asa abre a porta da rua. Ouça a cantiga na mesa.",
     "O relógio voltou a andar. Atrás dele, uma pena vermelha e uma chave miúda.")
COLORS=((255,180,64),(89,221,200),(242,134,221),(245,88,80))
INK=(23,13,36)
BACK=pg.Rect(40,31,150,48)
PADS=[pg.Rect(157+j*333,517,300,87) for j in range(3)]
OK=pg.Rect(440,520,400,66)
ART=(
(".......YYY.......","......YBBBY......",".......YYY.......",".....CCCCCCC.....","....CWWYCCCCB....","...CWYYYYCCCCB...",
 "...CYYYYYYCCCB...","...CBBCCCCCBBB...","..CYBWWBCBWWBCB..","..CYBBBBBBBBBCB..","..CYCCCCCCCCCBB..",
 ".CYCCCCCCCCCCCCB.","CYYYYYYYYYYYYYYYC","BBBBBBBRRRBBBBBBB","......RYYYR......",".......RRR......."),
("......CCCCC......","...CCCYYCYYCCC...","..CYBBCBCBCBBYC..",".CYBBBCCCCCBBBYC.",".CBCCBBBBBBBCCBC.",
 "CYBCBBRRRRRBBCBYC","CBBBCRBBRBBRCBBBC","YCCCBCWWRWWCBCCCY","CCCCBRBBBBBRBCCCC","YCCCBCRRRRRCBCCCY",
 "CBBBCBBYYYBBCBBBC","CYBCBBBBBBBBBCBYC",".CBCCCCBBBCCCCBC.",".CYBBBCCCCCBBBYC.","..CYBBCBCBCBBYC..","...CCCYYCYYCCC...","......CCCCC......"),
("C.....Y...Y.....C","CY...Y..Y..Y...YC","CWW..C.YYY.C..WWC","CWCC..CCYCC..CCWC","CRRCC.CCCCC.CCRRC",
 "CRYWCCBBRBBCCWYRC",".CRYCWBBBBBWCYRC.",".CCRCBWWBWWBCRCC.","..CCCBBYYYBBCCC..","....CYCBYBCYC....",
 "..CCYCCBYBCCYCC..",".CCYRCBBYBBCRYCC.",".CYRRC.BYB.CRRYC.",".CRRC..BYB..CRRC.","..CC....Y....CC..","..C...........C.."),
("....Y...Y...Y....",".....YYYCYYY.....","......RRCRR......","....CCCCCCCCC....","...CRRRRYRRRRC...",
 "..CRBWWWBWWW BRC..".replace(" ",""),"..CRWWWWBWWWWRC..",".CRWWWWWBWWWWWRC.",".CYWWWWWBBBWWWYC.",
 ".CRWBBWWYWWBBWRC.","..CRWWBBBBBWWRC..","..CRBWWWWWWW BRC..".replace(" ",""),"...CRRRRYRRRRC....","....CCCCCCCCC....",".......BYB.......","......BYYYB......",".......BBB......."))

@lru_cache(8)
def portrait(i,pose):
    rows=[line[:17].ljust(17,".") for line in ART[i]]
    if pose:
        rows=[line.replace("W","Y") for line in rows]
    return _render_pixel_grid(rows,dict(B=INK,C=COLORS[i],Y=GOLD,W=PAPER,R=(138,58,74)),10)

class Duel:
    def __init__(self,g,i):
        self.i=i
        self.t=0.
        self.hp=5
        self.round=0
        self.damage=self.expired=self.perfect=0
        self.errors=0
        self.arena=None
        self.slot=1
        self.phase=0
        if g.settings.get("animations_enabled",True):
            self.state="entry"
            self.left=1.45
        else:
            self.start(g)

    def start(self,g):
        self.phase=self.round//2
        length=2+self.phase
        patterns=((0,1,2,2),(2,1,0,1),(0,2,1,0),(1,0,2,1),(0,1,2,0),(2,2,1,0))
        self.notes=tuple((n+self.i+self.errors)%3 for n in patterns[self.round][:length])
        self.answer=self.notes[::-1] if self.i==3 else self.notes
        self.state="watch"
        self.step=0
        self.beat=.92-.09*self.phase
        self.left=self.beat
        chime(g,self.notes[0])

    def response_time(self):
        if self.i==1:
            return 2.15-.35*self.phase
        if self.i==2:
            return 2.75-.28*self.phase
        return 3.6 if not self.step else 2.8-.35*self.phase

    def respond(self,g,j):
        if self.state!="answer":
            return
        if self.i==2 and self.left>self.response_time()-.42:
            # O primeiro brilho é uma isca. O reflexo vem depois.
            return
        if j!=self.answer[self.step]:
            self.hp-=1
            self.errors+=1
            self.state="miss" if self.hp else "lost"
            self.left=1.05
            g.sfx.play("hit")
            return
        chime(g,j)
        self.step+=1
        self.left=self.response_time()
        if self.step==len(self.answer):
            from island_arena import Arena
            self.state="arena"
            if self.arena is None:
                self.arena=Arena(g,self)
            else:
                self.arena.begin(g)

    def update(self,g,dt):
        self.t+=dt
        if self.state=="arena":
            self.arena.update(g,dt)
            return
        if self.state in ("lost","won"):
            return
        self.left-=dt
        if self.left>0:
            return
        if self.state=="watch":
            self.step+=1
            if self.step<len(self.notes):
                chime(g,self.notes[self.step])
                self.left=self.beat
            else:
                self.step=0
                self.state="answer"
                self.left=self.response_time()
        elif self.state=="answer":
            self.respond(g,-1)
        else:
            self.start(g)

    def event(self,g,e):
        if self.state=="entry":
            if e.type==pg.KEYDOWN:
                if e.key==pg.K_ESCAPE:
                    return True
                if e.key in (pg.K_RETURN,pg.K_SPACE):
                    self.start(g)
            return e.type==pg.MOUSEBUTTONDOWN and e.button==1 and BACK.collidepoint(g.to_virtual_pos(e.pos))
        if self.state=="arena":
            return self.arena.event(g,e)
        if self.state=="transform":
            return (e.type==pg.KEYDOWN and e.key==pg.K_ESCAPE) or (
                e.type==pg.MOUSEBUTTONDOWN and e.button==1 and BACK.collidepoint(g.to_virtual_pos(e.pos)))
        k=e.key if e.type==pg.KEYDOWN else None
        if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
            p=g.to_virtual_pos(e.pos)
            if BACK.collidepoint(p):
                k=pg.K_ESCAPE
            elif self.state in ("lost","won") and OK.collidepoint(p):
                k=pg.K_RETURN
            elif self.state=="answer":
                for j,b in enumerate(PADS):
                    if b.collidepoint(p):
                        self.slot=j
                        k=pg.K_RETURN
        if k==pg.K_ESCAPE:
            return True
        if self.state=="lost" and k in (pg.K_RETURN,pg.K_SPACE):
            self.__init__(g,self.i)
        elif k in (pg.K_LEFT,pg.K_a,pg.K_RIGHT,pg.K_d):
            self.slot=(self.slot+(1 if k in (pg.K_RIGHT,pg.K_d) else -1))%3
        elif k in (pg.K_1,pg.K_2,pg.K_3):
            self.slot=k-pg.K_1
            self.respond(g,self.slot)
        elif k in (pg.K_RETURN,pg.K_SPACE,pg.K_f,pg.K_c):
            self.respond(g,self.slot)
        return False

    def draw(self,g):
        if self.state=="entry":
            from island_show import cinema
            cinema(g,self.i,1-self.left/1.45)
            return
        if self.state in ("arena","transform"):
            self.arena.draw(g)
            return
        from after_atlas import vista
        s,f=g.screen,g.menu_fonts
        i=self.i
        c=COLORS[i]
        t=self.t if g.settings.get("animations_enabled",True) else 0
        s.fill(INK)
        s.blit(pg.transform.scale(vista(4+i),(1280,578)),(0,0))
        frame(s,pg.Rect(18,12,1244,90),c)
        button(s,BACK,f["body"],"Sair [B]" if g.gamepad.using_gamepad else "Sair [Esc]",False)
        text(s,f["hud"],NAMES[i]+f"    /    Forma {self.phase+1} de 3",640,40,c)
        for j in range(6):
            s.fill(c if j<6-self.round else (66,45,67),(410+78*j,68,72,10))
        for j in range(5):
            s.fill(MINT if j<self.hp else (66,45,67),(1050+j*33,48,28,14))
        y=226+round(8*math.sin(4*t))
        clip=s.get_clip()
        s.set_clip((0,104,1280,265))
        for j in range(3+self.phase):
            pg.draw.circle(s,c,(640,y),102+int((t*36+j*32)%75),2)
        from island_arena import form
        form(s,i,self.phase,640,y,t,170)
        s.set_clip(clip)
        frame(s,pg.Rect(50,370,1180,330),c)
        if self.state in ("won","lost"):
            text(s,f["h2"],"Sinal restaurado" if self.state=="won" else "O sinal caiu",640,431,GOLD)
            button(s,OK,f["hud"],"Tentar de novo" if self.state=="lost" else "Vitória",True)
            return
        message={"watch":"Ouça","answer":"Sua vez","miss":"O sinal falhou. Ouça de novo.","strike":"Acertou!"}[self.state]
        text(s,f["hud"],message,640,405,MINT if self.state=="answer" else GOLD)
        text(s,f["body"],CUES[i],640,446,PAPER)
        duration=self.beat if self.state=="watch" else self.response_time()
        s.fill(c,(158,472,round(965*max(0,min(1,self.left/duration))),7))
        for k in range(len(self.notes)):
            x=640+26*k-13*(len(self.notes)-1)
            s.fill(MINT if k<self.step else FADE,(x-8,348,16,7))
        for j,b in enumerate(PADS):
            note=self.notes[min(self.step,len(self.notes)-1)]
            lit=self.state=="watch" and self.left>.09 and j==note
            label=("Dó","Mi","Sol")[j]
            if i==1 and self.state in ("watch","answer"):
                label="Livre" if j==note else "Lodo"
                lit=j==note
            elif i==2:
                if self.state in ("answer","watch"):
                    delay=self.state=="answer" and self.left>duration-.42
                    if j==(note+1+self.phase%2)%3:
                        text(s,f["small"],"Asa",b.centerx,500,FADE)
                    lit=not delay and j==note
                    if lit:
                        text(s,f["body"],"Reflexo",b.centerx,624,MINT)
                        wing=pg.transform.scale(portrait(i,0),(40,35))
                        s.blit(pg.transform.flip(wing,False,True),(b.centerx-112,613))
            elif i==3:
                label=("I","II","III")[j]
            button(s,b,f["hud"],f"{j+1}   {label}",lit)
            if lit:
                pg.draw.rect(s,GOLD,b.inflate(8,8),4)
            if self.slot==j:
                pg.draw.rect(s,MINT,b.inflate(16,16),2)
        text(s,f["body"],"Direcional + A" if g.gamepad.using_gamepad else "1 / 2 / 3    •    Clique ou setas + Enter",640,663,FADE)
