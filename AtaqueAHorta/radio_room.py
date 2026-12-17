"""Percursos da fita 04. Física em coordenadas do mundo e câmera contínua."""
from functools import lru_cache
import math
import random
import pygame as pg
from journey_data import KEYS, TITLES, STAGES, FOES, PRIZES, LENGTH, rounds
from meta_progression import save_meta_progress, grant_instant_spoils
from pixel_art import crop_and_scale
from table_music import chime
import danger_cues

FLOOR=551
BACK=pg.Rect(28,26,134,44)
LEFT=pg.Rect(25,643,128,48)
RIGHT=pg.Rect(164,643,128,48)
JUMP=pg.Rect(845,643,162,48)
ACT=pg.Rect(1018,643,233,48)
RETRY=pg.Rect(465,388,350,60)
STATIONS=(500,1330,2160)
EXIT=2890
COLOR=((111,237,210),(255,168,214),(255,188,93))


@lru_cache(6)
def guardian(i,pose):
    from pixel_art import _render_pixel_grid
    rows=(
        ("......BB.......",".....BYYB......","....BYWWYB.....","...BBBBBBBB....","..BCRRRRRCCB...",
         ".BCBBBBBBBBBB..",".BRBWWBBWWBRB..",".BRBBBBBBBBRB..","..BRCCCCCCRB...","...BBBBBBBB....",
         "....BYYYYB.....",".....BYYB......","......BB......."),
        ("...C.......C...",".B..B.....B..B.","BCB..B...B..BCB","BCYBBBBBBBBBYCB","BRWYBCCCCCByWRB",
         "BCRRBBWBBWWRRCB",".BYYBRRBRRBYYB.","..BBCBYBYBCBB..",".BWWCBCCCB CWWB.".replace(" ",""),
         ".BCYRBBCBBRYCB.","..BBB..B..BBB.."),
        ("...B.......B...","....B.....B....",".....B...B.....","..BBBBBBBBBBB..",".BCYYYYYYYYYCB.",
         ".BCBBBBBBBBBCB.",".BCBWRRBRRWBCB.",".BCBBBBBBBBBCB.",".BCCCCCCCCCCCB.",".BRBBRBBRBBRRB.",
         "..BBBBBBBBBBB..","...BB.....BB..."),
    )[i]
    lines=[r.upper().ljust(15,".") for r in rows]
    if pose:
        lines=[("."+r[1:-1]+".") if i==1 else r.replace("WW","YY") for r in lines]
    return _render_pixel_grid(lines,dict(B=(23,16,39),C=COLOR[i],R=(178,61,72),Y=(255,203,86),W=(255,250,209)),5)


class Room:
    def __init__(self,key,g):
        self.key=key
        self.i=KEYS.index(key)
        data=g.meta["journeys"].get(key,{})
        self.sector=data.get("sector",0)
        self.step=data.get("step",0)
        self.relics=data.get("relics",0)
        self.won=data.get("won",False)
        self.hero=crop_and_scale(g.player_img_right,68)
        self.walk=[crop_and_scale(img,68) for img in g.player_anims["right"]["walk"]]
        self.done=False
        self.result=""
        self.t=self.cam=0.
        self.click_dir=0
        self.losses=0
        self.setup(g)

    def setup(self,g):
        self.count=rounds(self.i,self.sector)
        self.origin=self.sector*LENGTH
        # Os marcos permanecem na mesma ordem ao retomar um trecho.
        self.offsets=tuple(x+round(112*math.sin(j*5+self.sector*2+self.i)) for j,x in enumerate(STATIONS))
        self.x=self.origin+134.
        self.y=float(FLOOR)
        self.vx=self.vy=0.
        self.face=1
        self.floor_id=-1
        self.hp=5
        self.hurt=self.cool=self.pulse=self.echo=self.jump=self.opening=0.
        self.warn=self.flash=self.shot=self.lift=0.
        self.volley=0
        self.zone=None
        self.timer=3.
        self.state="play"
        self.rng=random.Random(481+100*self.i+self.sector)
        self.path=[]
        while len(self.path)<self.count:
            turn=self.rng.sample(range(3),3)
            if self.path and turn[0]==self.path[-1]:
                turn.reverse()
            self.path.extend(turn)
        self.path=self.path[:self.count]
        self.sequence=[self.rng.randrange(3) for _ in self.path]
        self.secret=self.rng.randrange(3)
        self.last=self.sector==len(STAGES[self.i])-1
        self.notify(STAGES[self.i][self.sector]+"   •   "+FOES[self.i],2.2)
        self.prepare()
        if self.step:
            self.x=self.origin+self.offsets[self.path[self.step-1]]
        self.cam=max(0,self.x-555)

    def prepare(self):
        self.guard=3+self.sector//2+int(self.last)*2
        self.echo=self.opening=0.
        self.beat=0.
        self.target=self.path[self.step] if self.step<self.count else None
        self.dial=0
        self.delivery=None
        self.chain=0
        self.steady=0.

    def notify(self,msg,seconds=1.6):
        self.message=msg
        self.notice=seconds

    def save(self,g,reward=0,finish=False):
        data=dict(g.meta,journeys=dict(g.meta["journeys"]))
        data["journeys"][self.key]=dict(sector=0 if finish else self.sector,step=0 if finish else self.step,
                                         relics=self.relics,won=self.won or finish)
        if finish and self.key not in data["home"]:
            data["home"]=data["home"]+[self.key]
        if reward:
            grant_instant_spoils(data,reward)
        g.meta=save_meta_progress(data)

    def event(self,g,e):
        k=e.key if e.type==pg.KEYDOWN else None
        if e.type==pg.MOUSEBUTTONUP or e.type==pg.WINDOWFOCUSLOST:
            self.click_dir=0
        if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
            p=g.to_virtual_pos(e.pos)
            if BACK.collidepoint(p):
                k=pg.K_ESCAPE
            elif self.state=="lost" and RETRY.collidepoint(p):
                k=pg.K_RETURN
            elif JUMP.collidepoint(p):
                k=pg.K_SPACE
            elif ACT.collidepoint(p):
                k=pg.K_f
            elif LEFT.collidepoint(p) or RIGHT.collidepoint(p):
                self.click_dir=1 if RIGHT.collidepoint(p) else -1
        if k==pg.K_ESCAPE:
            return True
        if self.state=="lost":
            if k in (pg.K_RETURN,pg.K_SPACE):
                self.setup(g)
            return
        if self.state!="play":
            return
        if k in (pg.K_SPACE,pg.K_RETURN,pg.K_w,pg.K_UP):
            self.jump=.15
        if k in (pg.K_DOWN,pg.K_s) and self.floor_id not in (None,-1):
            self.y+=7
            self.floor_id=None
            self.vy=280
        if k in (pg.K_f,pg.K_c,pg.K_r):
            self.action(g)

    def platforms(self):
        for j,offset in enumerate(self.offsets):
            x=self.origin+offset
            dy=round(32*math.sin(self.t*1.85+j)) if self.sector or j==self.secret else 0
            yield x-185,426+dy,174
            yield x,316,240
            yield x+181,424-dy,160
            yield x+340,304,125

    def elevated(self,j):
        if self.i==1:
            return (self.sector+j)%3==2
        return (self.sector+j)%2==1 or self.last

    def station(self,j):
        return self.origin+self.offsets[j],316 if self.elevated(j) else FLOOR

    def foe(self):
        x,y=self.station(self.target)
        return x+116*math.cos(2*self.t),y-132+24*math.sin(3*self.t)

    def destination(self):
        if self.delivery is not None:
            # As raízes bebem no chão. As lanternas e antenas também ficam nos telhados.
            upper=self.i!=0 and (self.step+self.sector+self.chain)%2
            return self.origin+self.offsets[self.delivery],316 if upper else FLOOR
        return self.station(self.target)

    def deliver(self,g):
        self.chain+=1
        chime(g,self.chain%3)
        if self.chain < 1+int(self.sector>=2)+int(self.last):
            self.delivery=(self.delivery+1+self.chain%2)%3
            self.steady=0.
            self.notify(("Leve a água à próxima raiz","A mariposa mudou de lanterna","Retransmita na antena seguinte")[self.i])
            return
        self.step+=1
        self.zone=None
        self.timer=2.8
        self.hp=min(5,self.hp+1)
        self.prepare()
        self.save(g)
        self.notify("Marco salvo",1.2)
        g.sfx.play("pickup")

    def near(self):
        for j in range(3):
            x,y=self.station(j)
            if abs(x-self.x)<112 and abs(y-self.y)<46:
                return j

    def damage(self,g):
        if self.hurt or self.state!="play":
            return
        self.hurt=1.55
        self.hp-=1
        self.losses+=1
        g.sfx.play("hit")
        if not self.hp:
            self.state="lost"

    def action(self,g):
        if self.cool:
            return
        self.cool=.24
        if self.target is None:
            if abs(self.x-(self.origin+EXIT))<100:
                self.advance(g)
            return
        if self.delivery is not None:
            tx,ty=self.destination()
            if abs(self.x-tx)<108 and abs(self.y-ty)<43:
                if self.i==0 and self.beat>=2:
                    self.notify("Gire a válvula durante a batida")
                elif self.i==1 and self.steady<.55:
                    self.notify("Aguarde a mariposa pousar")
                else:
                    self.deliver(g)
            return
        if self.opening:
            return
        j=self.near()
        if self.i==2 and not self.echo:
            self.echo=11.
            g.dialogue_voice.call_radio(g.settings)
            chime(g,self.target)
            self.notify("Sinal captado   •   Siga a antena marcada")
            return
        if j is None:
            self.notify("Chegue perto do mecanismo")
            return
        if j!=self.target:
            self.echo=0
            self.notify(("Raiz adormecida","É uma cópia! Veja o reflexo.","Frequência errada. Ligue o rádio.")[self.i])
            self.timer=min(self.timer,.25)
            return
        if self.i==0 and self.beat>=2:
            self.notify("Espere a próxima batida")
            return
        if self.i==2:
            if self.dial!=self.sequence[self.step]:
                self.dial=(self.dial+1)%3
                chime(g,self.dial)
                self.notify("Ajuste o dial até as notas coincidirem",.8)
                return
        self.opening=9.
        self.pulse=.38
        self.shot=0.
        self.notify("Guarda exposta   •   Fique por perto e desvie",1.4)
        g.sfx.play("pickup")

    def advance(self,g):
        if self.last:
            self.zone=None
            if self.i==0:
                self.state="rise"
            else:
                self.state="duel"
            return
        old_x,old_cam,life=self.x,self.cam,self.hp
        self.sector+=1
        self.step=0
        self.setup(g)
        self.x,self.cam,self.hp=old_x,old_cam,min(5,life+2)
        self.save(g)
        g.sfx.play("level_up")

    def finish(self,g):
        prize=0 if self.won else (40,55,70)[self.i]
        self.save(g,prize,True)
        self.done=True
        self.result=f"{PRIZES[self.i]}   •   +{prize} Espólios" if prize else "Percurso concluído"
        g.sfx.play("level_up")

    def attack(self,g,dt):
        if self.zone:
            self.warn-=dt
            if self.warn<=0:
                body=pg.Rect(self.x-16,self.y-58,32,58)
                if self.zone.colliderect(body):
                    self.damage(g)
                if self.warn<-.22:
                    self.zone=None
            return
        self.timer-=dt
        if self.timer>0:
            return
        self.volley+=1
        w=130+6*self.sector
        if (self.i==0 and (self.sector<2 or self.volley%3)) or (self.i==2 and self.volley%3==1):
            self.kind="root_spike"
            self.zone=pg.Rect(self.x-w/2,self.y-62,w,62)
        elif (self.i==1 and self.volley%2) or (self.i==2 and self.volley%3==0):
            self.kind="sweep"
            self.zone=pg.Rect(self.origin-250,self.y-42,LENGTH+300,42)
        else:
            self.kind="arcane_pillar"
            self.zone=pg.Rect(self.x-w/2,100,w,FLOOR-100)
        self.warn=self.lead=1.36-.038*self.sector+(.23 if self.i==2 else 0.)
        self.timer=3.6-.11*self.sector-(.55 if self.opening else 0.)
        g.sfx.play(danger_cues.SOUNDS[self.kind])

    def tick(self,g,dt,move):
        self.t+=dt
        for attr in ("hurt","notice","cool","jump","echo","pulse","shot","flash","opening"):
            setattr(self,attr,max(0.,getattr(self,attr)-dt))
        if self.state=="rise":
            self.lift+=dt
            self.y=max(132,FLOOR-self.lift*135)
            if self.lift>=3.4:
                self.state="duel"
            return
        self.beat+=dt
        if self.beat>=3.7:
            self.beat-=3.7
            if self.i==0 and self.target is not None and not self.opening:
                chime(g,0)
        pads=list(self.platforms())
        if move:
            self.face=move
        self.vx=move*335
        self.x=max(max(32,self.origin-242),min(self.origin+EXIT+60,self.x+self.vx*dt))
        if self.floor_id is not None:
            if self.floor_id>=0:
                self.y=pads[self.floor_id][1]
            if self.jump:
                self.vy=-825
                self.jump=0.
                self.floor_id=None
                g.sfx.play("jump")
        old=self.y
        self.vy+=1820*dt
        self.y+=self.vy*dt
        self.floor_id=None
        for idx,(x,y,width) in enumerate(pads):
            if abs(self.x-x)<=width/2 and old<=y<=self.y and self.vy>=0:
                self.floor_id=idx
                self.y,self.vy=y,0.
        if self.y>=FLOOR:
            self.y,self.vy,self.floor_id=FLOOR,0.,-1
        self.cam=max(0,min(self.origin+LENGTH-1070,self.x-548))
        if self.floor_id==self.secret*4+3 and not self.relics&(1<<self.sector):
            self.relics|=1<<self.sector
            self.hp=min(5,self.hp+1)
            self.save(g,8)
            self.notify("Fragmento secreto   •   +8 Espólios")
            g.sfx.play("level_up")
        if self.target is None:
            return
        self.attack(g,dt)
        if self.state=="lost":
            return
        if self.delivery is not None:
            tx,ty=self.destination()
            self.steady=self.steady+dt if abs(self.x-tx)<108 and abs(self.y-ty)<43 else 0.
            return
        if self.opening and not self.shot:
            a,b=self.foe()
            if math.dist((self.x,self.y-43),(a,b))<388:
                self.shot=.73
                self.flash=.13
                self.guard-=1
                g.sfx.play("shoot")
                if not self.guard:
                    self.opening=0
                    self.delivery=(self.target+1+(self.sector+self.step)%2)%3
                    self.notify(("Água recuperada","Mariposa resgatada","Sinal recuperado")[self.i])
                    g.sfx.play("pickup")

    def update(self,g,dt):
        if self.state=="lost":
            return
        keys=pg.key.get_pressed()
        move=int(keys[pg.K_RIGHT] or keys[pg.K_d])-int(keys[pg.K_LEFT] or keys[pg.K_a])
        move=move or self.click_dir or g.gamepad.get_combat_state()["move_dir"]
        while dt>0 and not self.done and self.state not in ("lost","duel"):
            delta=min(dt,1/90)
            self.tick(g,delta,move)
            dt-=delta

    def draw(self,g):
        from journey_art import draw
        draw(self,g)
