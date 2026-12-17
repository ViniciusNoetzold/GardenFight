"""Eventos de oito segundos com efeitos locais, sem consumir o RNG dos encontros."""
import math
import pygame as pg
from herbarium import frame,text,PAPER,MINT
from world_trophies import COLORS

NAMES=("Vento de sementes","Chuva da estufa","Névoa do poente","Chuva de cinzas","Tremor das raízes","Chuva de estrelas")
HINTS=("Pule para colher 1 semente","Receba 1 água","Dash recarrega 25% mais rápido",
       "Tiros carregam mais a Ultimate","Pouse para recuperar o dash","Esquiva perfeita dá +15 de Ultimate")

class Weather:
    def __init__(self,raw=None):
        raw=raw if isinstance(raw,dict) else {}
        ms=raw.get("ms")
        self.t=ms/1000 if type(ms) is int and 0<=ms<36000 else 0.
        self.used=raw.get("used") is True
        self.air=False
        self.world=-1
        self.burst=0.

    def dump(self):
        return dict(ms=int(self.t*1000),used=self.used)

    def active(self,g):
        return (g.selected_mode=="CAMPAIGN" and not g.quest.route and not g.walkway
                and g.campaign_phase in ("BOSS","WAVES") and not g.pending_post and not g.register)

    def live(self,g,i):
        return self.world==i and g.stage_index==i and 6<=self.t<14 and self.active(g)

    def tick(self,g,dt):
        if not self.active(g):
            return
        i=self.world=g.stage_index
        self.t=(self.t+dt)%36
        self.burst=max(0.,self.burst-dt)
        if not self.live(g,i):
            self.air=self.used=False
            return
        if i==2:
            g.dash_cooldown=max(0.,g.dash_cooldown-.25*dt)
        if not g.on_ground:
            self.air=True
        if self.used:
            return
        if i==0 and g.player_vy<0 and g.garden_seeds<9:
            g.garden_seeds+=1
        elif i==1 and g.garden_water<9:
            g.garden_water+=1
        elif i==4 and self.air and g.on_ground and g.dash_cooldown>0:
            g.dash_cooldown=0.
        else:
            if i==4 and g.on_ground:
                self.air=False
            return
        self.used=True
        self.burst=.85
        g.sfx.play("pickup")

    def hud(self,g,s):
        if not self.live(g,g.stage_index) or (self.t>8.7 and not self.burst):
            return
        i=g.stage_index
        msg=NAMES[i]+"   •   "+("Bônus recebido" if self.burst else HINTS[i])
        panel=pg.Surface((500,36),pg.SRCALPHA)
        frame(panel,pg.Rect(0,0,500,36),MINT if self.burst else COLORS[i])
        text(panel,g.menu_fonts["small"],msg,250,18,PAPER,478)
        panel.set_alpha(round(255*min(1,max(self.burst,8.7-self.t)*2)))
        s.blit(panel,(16,111 if g.event_mgr.is_active() else 78))

    def draw(self,g,s):
        if not self.active(g) or not g.settings.get("animations_enabled",True):
            return
        i=g.stage_index
        w,h=s.get_size()
        t=self.t
        # Pequenos habitantes do horizonte, sempre atrás do combate.
        for j in range(4):
            x=round((w+140)*(t/36)+j*44-155)
            y=round(h*.37+23*math.sin(t+j)+11*j)
            flap=round(10*math.sin(t*7+j))
            if i in (0,2,5):
                pg.draw.lines(s,(52,38,64) if i!=5 else (201,196,238),False,
                              [(x-14,y-flap),(x,y),(x+14,y-flap)],3)
            else:
                pg.draw.circle(s,COLORS[i],(x,y),5)
                pg.draw.ellipse(s,PAPER,(x-8,y-abs(flap),7,6))
        if not self.live(g,i):
            return
        a=min(1,t-6,14-t)
        if i==2:
            for j in range(4):
                rect=pg.Rect((t*149+j*565)%(w+650)-650,310+j*102,633,57)
                cloud=pg.Surface(rect.size,pg.SRCALPHA)
                pg.draw.ellipse(cloud,(241,222,240,round(a*57)),cloud.get_rect())
                s.blit(cloud,rect)
        if not g.settings.get("particles_enabled",True):
            return
        for j in range(round(76*a)):
            x=int((j*419+t*(330 if i==0 else -114))%w)
            y=int(110+(j*197+t*(612 if i==1 else 153))%(h-210))
            if i==0:
                pg.draw.polygon(s,(180,218,79),[(x,y),(x+18,y-7),(x+11,y+2)])
            elif i==1:
                pg.draw.line(s,(148,210,241),(x,y),(x-5,y+20),2)
            elif i==2:
                pg.draw.circle(s,(254,208,151),(x,y),2)
            elif i==3:
                pg.draw.rect(s,(255,180,93) if j%3 else (71,49,62),(x,h-y,5,7))
            elif i==4:
                pg.draw.rect(s,(202,159,94),(x,g.GROUND_Y-10-abs(math.sin(6*t+j))*47,6,5))
            else:
                pg.draw.line(s,(158,194,248),(x,y),(x+13,y-12),2)
                pg.draw.circle(s,PAPER,(x,y),3)

def regalia(g,s,rect,t):
    a=g.world_attempt
    if not a or not g.duel:
        return
    phase=g.duel.phase
    if not phase:
        return
    i=g.stage_index
    x,y=rect.center
    r=max(rect.size)//2+18
    c=COLORS[i]
    if a.pulse and t:
        pg.draw.circle(s,c,(x,y),round(r+150*(1-a.pulse/.64)),4)
    for j in range(3+phase*2):
        ang=math.tau*j/(3+phase*2)+t*(1+phase*.4)
        u,v=round(x+r*math.cos(ang)),round(y+r*.82*math.sin(ang))
        if i==0:
            pg.draw.polygon(s,c,[(u-8,v-8),(u+8,v-8),(u,v+14)])
            pg.draw.line(s,(114,214,66),(u,v-7),(u+4,v-18),5)
        elif i==1:
            pg.draw.circle(s,c,(u,v),12,3)
            pg.draw.circle(s,PAPER,(u-3,v-4),3)
        elif i==2:
            pg.draw.arc(s,c,(u-14,v-18,28,36),ang,ang+4,5)
        elif i==3:
            pg.draw.polygon(s,c,[(u-9,v+6),(u+4,v-23),(u+10,v+6),(u,v+11)])
            pg.draw.circle(s,(255,214,82),(u,v+2),5)
        elif i==4:
            pg.draw.rect(s,c,(u-8,v-8,16,16))
            pg.draw.rect(s,(112,64,46),(u-5,v-4,8,9))
        else:
            pg.draw.polygon(s,c,[(u,v-16),(u-9,v),(u,v+16),(u+9,v)])
            pg.draw.circle(s,PAPER,(u,v),4)
