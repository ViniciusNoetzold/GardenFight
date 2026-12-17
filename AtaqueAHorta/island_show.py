"""Apresentação, efeitos locais e resultado dos quatro duelos da fita."""
import math
import pygame as pg
from herbarium import frame,text,button,paragraph,GOLD,MINT,PAPER
from island_duel import NAMES, COLORS, INK, BACK
from island_arena import scenery, form, FORMS

CONTINUE=pg.Rect(421,601,438,58)
LINES=(
    ("VÓ ZU","Até o Badalo parou pra ouvir. Essa valsa já pode tocar na praça!","O sino errou o passo também. Ainda bem que vocês terminaram juntos."),
    ("VÔ TONICO","Nem uma gota fora do balde. Escuta a raiz cantando!","Tá de bota cheia d’água, mas trouxe o verso. Vem secar no sol."),
    ("DETETIVE ALECRIM","A asa enganou a lua inteira. Você seguiu o reflexo.","Achei pó de asa até no seu chapéu. Vamos juntar os versos?"),
    ("K-7","Sincronia perfeita. Até o relógio esperou você terminar.","Alguns segundos amassados. A chave e a pena chegaram inteiras."),
)

def ranking(d):
    points=max(0,100-10*d.damage-12*d.errors-5*d.expired+min(9,3*d.perfect))
    grade="S" if not (d.damage or d.errors or d.expired) else "A" if points>=80 else "B" if points>=55 else "C"
    return grade,min(100,points)

def weather(s,i,phase,t,particles=True):
    if not phase:
        return
    shade=pg.Surface((1280,450),pg.SRCALPHA)
    shade.fill(((102,41,4),(0,44,70),(30,5,62),(60,2,34))[i]+(42*phase,))
    s.blit(shade,(0,102))
    if not particles:
        return
    for k in range(12*phase):
        x=(k*337+round(25*t))%1280
        y=115+(k*179+round(40*t))%397
        if i==0:
            pg.draw.polygon(s,GOLD,[(x,y),(x+12,y-4),(x+7,y+6)])
        elif i==1:
            pg.draw.circle(s,MINT,(x,628-y),4+k%6,2)
        elif i==2:
            pg.draw.line(s,PAPER,(x-3,y),(x+3,y),2)
            pg.draw.line(s,PAPER,(x,y-3),(x,y+3),2)
        else:
            a=t+k
            pg.draw.line(s,COLORS[i],(x,y),(x+11*math.cos(a),y+11*math.sin(a)),3)

def cinema(g,i,p,out=False):
    s=g.screen
    s.blit(scenery(i),(0,0))
    s.fill(INK,(0,578,1280,142))
    u=1-p if out else p
    t=u*1.5
    weather(s,i,2 if out else 1,t,g.settings.get("particles_enabled",True))
    x,y=640,292
    if i==0:
        x+=round(280*math.sin(u*9)*(1-u))
        y-=round(315*(1-u)**2)
        pg.draw.line(s,GOLD,(640,0),(x,y),7)
    elif i==1:
        x-=round(820*(1-u)**2)
        y+=round(140*abs(math.sin(u*math.tau))*(1-u))
    elif i==2:
        x+=round(360*math.sin(7*u)*(1-u))
        y+=round(280*(1-u))
        pg.draw.ellipse(s,MINT,(x-150,530,300,18),3)
    else:
        for k in range(12):
            a=k*math.pi/6+u*math.tau
            r=145+220*(1-u)
            pg.draw.circle(s,GOLD,(640+r*math.cos(a),292+r*math.sin(a)),7)
    form(s,i,2 if out else 0,x,y,t,max(4,round(208*(u if out or i==3 else 1))))
    if out and g.settings.get("particles_enabled",True):
        for k in range(28):
            a=k*math.tau/28
            r=p*(175+75*(k%3))
            pg.draw.rect(s,GOLD if k%2 else COLORS[i],(640+r*math.cos(a),292+r*math.sin(a)+115*p*p,7,7))
    frame(s,pg.Rect(0,559,1280,161),COLORS[i])
    text(s,g.menu_fonts["h2"],NAMES[i],640,612,COLORS[i])
    text(s,g.menu_fonts["body"],"Sinal restaurado" if out else FORMS[i][0]+"   •   Prepare-se para ouvir",640,663,PAPER)
    if not out:
        button(s,BACK,g.menu_fonts["body"],"Sair [B]" if g.gamepad.using_gamepad else "Sair [Esc]",False)

class Result:
    def __init__(self,g,d):
        self.d=d
        self.grade,self.points=ranking(d)
        self.time=0.
        self.duration=1.25 if g.settings.get("animations_enabled",True) else 0.
        self.spoken=False
        self.who,*lines=LINES[d.i]
        self.line=lines[int(self.grade in ("B","C"))]
        key=str(d.i)
        records=dict(g.meta.get("duel_ranks",{}))
        self.best=records.get(key)
        if not self.best or "SABC".index(self.grade)<"SABC".index(self.best):
            self.best=records[key]=self.grade
            from meta_progression import save_meta_progress
            g.meta=save_meta_progress(dict(g.meta,duel_ranks=records))

    def update(self,g,dt):
        self.time+=dt
        if self.time>=self.duration:
            if not self.spoken:
                self.spoken=True
                g.dialogue_voice.begin(self.who,self.line)
            g.dialogue_voice.update(self.time-self.duration,34,g.settings)

    def event(self,g,e):
        if ((e.type==pg.KEYDOWN and e.key in (pg.K_ESCAPE,pg.K_RETURN,pg.K_SPACE)) or
                (e.type==pg.MOUSEBUTTONDOWN and e.button==1 and CONTINUE.collidepoint(g.to_virtual_pos(e.pos)))):
            if self.time<self.duration:
                self.time=self.duration
            else:
                g.dialogue_voice.stop()
                return True

    def draw(self,g):
        d=self.d
        if self.time<self.duration:
            cinema(g,d.i,self.time/self.duration,True)
            return
        s,f=g.screen,g.menu_fonts
        c=COLORS[d.i]
        s.fill(INK)
        s.blit(scenery(d.i),(0,0))
        frame(s,pg.Rect(134,48,1012,635),c)
        text(s,f["h2"],NAMES[d.i]+"   /   Vitória",640,104,c)
        pg.draw.line(s,c,(185,150),(1095,150),2)
        pg.draw.circle(s,GOLD,(345,296),107,5)
        pg.draw.circle(s,c,(345,296),98,2)
        glyph=f["h2"].render(self.grade,True,GOLD)
        glyph=pg.transform.scale_by(glyph,105/glyph.get_height())
        s.blit(glyph,glyph.get_rect(center=(345,296)))
        text(s,f["body"],f"{self.points} pontos   •   Melhor {self.best}",345,434,PAPER)
        for j,(label,val) in enumerate((("Golpes sofridos",d.damage),("Erros musicais",d.errors),
                                       ("Brechas perdidas",d.expired),("Esquivas perfeitas",d.perfect))):
            text(s,f["hud"],label,742,207+55*j,PAPER)
            text(s,f["hud"],str(val),972,207+55*j,MINT)
        text(s,f["body"],self.who,640,493,c)
        paragraph(s,f["body"],self.line,640,540,855,PAPER,25)
        button(s,CONTINUE,f["hud"],"Continuar [A]" if g.gamepad.using_gamepad else "Continuar [Enter]",True)
