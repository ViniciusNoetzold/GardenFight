"""Milharal Perdido • missão opcional de Zu, sem sobrescrever a partida."""
import math
import pygame as pg
from depth_walk import Ground,V
from village_green import direction
from herbarium import text,button,frame,GOLD,MINT,PAPER,FADE
from meta_progression import save_meta_progress,grant_instant_spoils
import corn_view as view

ENTRY=pg.Rect(653,463,249,46)
BACK=pg.Rect(32,22,155,46)
PLAY=pg.Rect(466,533,348,58)
START=(24,37)
POSTS=((6,30),(41,18),(12,6))
WALLS=((10,20,3,15),(16,25,17,3),(34,24,3,12),(0,16,16,3),
       (21,9,3,13),(28,12,11,3),(29,2,3,7),(5,6,3,6),(40,6,8,3))


class Pest:
    def __init__(self,pos,shooter):
        self.body=Ground((49,41),WALLS,pos)
        self.hp=3 if shooter else 4
        self.shooter=shooter
        self.timer=1.6
        self.flash=self.repath=0.
        self.aim=V()


class Field:
    def __init__(self,g):
        self.floor=Ground((49,41),WALLS,START)
        self.state="intro"
        self.t=self.cool=self.immune=self.dash=self.rest=0.
        self.hp=7
        self.face=V(0,-1)
        self.burst=V()
        self.bullets=[]
        self.enemies=[]
        self.found=set()
        self.active=None
        self.reward=False
        self.particles=[]
        self.armed=False
        self.sprites=[pg.transform.scale(g.special_enemy_sprites[k],(55,53))
                      for k in ("armored_beetle","healer_bee")]

    def event(self,g,e):
        k=e.key if e.type==pg.KEYDOWN else None
        p=g.to_virtual_pos(e.pos) if e.type==pg.MOUSEBUTTONDOWN and e.button==1 else (-1,-1)
        if k==pg.K_ESCAPE and self.state=="play":
            self.state="pause"
            self.armed=False
            return False
        if k==pg.K_ESCAPE or (self.state!="play" and BACK.collidepoint(p)):
            return True
        if self.state!="play":
            if k in (pg.K_RETURN,pg.K_SPACE) or PLAY.collidepoint(p):
                if self.state=="won":
                    return True
                if self.state=="lost":
                    self.__init__(g)
                self.state="play"
            return False
        if k in (pg.K_LSHIFT,pg.K_RSHIFT,pg.K_SPACE,pg.K_r) and self.rest<=0:
            d=direction(g)
            self.burst=d.normalize() if d else self.face.copy()
            self.dash=.16
            self.rest=1.15
            self.immune=max(self.immune,.26)
        return False

    def update(self,g,dt):
        if self.state!="play":
            return
        move=direction(g)
        mouse=V(g.get_virtual_mouse())
        aim=view.inverse(mouse)
        held=pg.mouse.get_pressed()[0]
        js=g.gamepad.active_joystick()
        if js:
            stick=V(g.gamepad._read_axis(js,2),g.gamepad._read_axis(js,3))
            if stick.length()>.4:
                aim=V(stick.x,stick.y*1.65)
                held=True
        if not held:
            self.armed=True
        if aim:
            self.face=aim.normalize()
        dt=min(dt,.15)
        while dt>0 and self.state=="play":
            tick=min(dt,1/60)
            self.step(g,tick,move,held and self.armed)
            dt-=tick

    def fire(self,p,d,hostile=False):
        self.bullets.append((V(p),d*(9 if hostile else 26),hostile,2.4 if hostile else .87))

    def hurt(self,g):
        if self.immune<=0:
            self.hp-=1
            self.immune=1.1
            g.sfx.play("hit")
            if self.hp<=0:
                self.state="lost"

    def step(self,g,dt,move,fire):
        self.t+=dt
        self.cool-=dt
        self.immune-=dt
        self.rest-=dt
        self.dash-=dt
        self.floor.step(self.burst if self.dash>0 else move,dt*(22 if self.dash>0 else 7))
        self.floor.look=self.face if fire or not move else move
        hero=self.floor.pos
        if fire and self.cool<=0:
            self.fire(hero,self.face)
            self.cool=.16
            g.sfx.play("shoot")
        if self.active is None:
            for i,post in enumerate(POSTS):
                if i not in self.found and hero.distance_to(post)<3.5:
                    self.active=i
                    for j in range(4+len(self.found)*2):
                        spawn=V(post)+V(7,0).rotate(j*137)
                        # Procura um espaço livre, longe da chegada do jogador.
                        options=[(x,y) for x in range(max(0,post[0]-9),min(49,post[0]+10))
                                 for y in range(max(0,post[1]-9),min(41,post[1]+10))
                                 if hero.distance_to((x,y))>5 and self.floor.clear((x,y))
                                 and all(e.body.pos.distance_to((x,y))>2 for e in self.enemies)]
                        self.enemies.append(Pest(min(options,key=spawn.distance_squared_to),j%3==1))
                    break
        for e in self.enemies:
            delta=hero-e.body.pos
            dist=delta.length()
            e.timer-=dt
            e.flash-=dt
            e.repath-=dt
            # Exija folga nas quinas antes de parar e disparar entre as fileiras.
            visible=False
            if e.shooter and 2<dist<12:
                margin=delta.normalize().rotate(90)*.25
                visible=all(self.floor.clear(e.body.pos.lerp(hero,j/48)+offset)
                            for j in range(1,49) for offset in (margin,-margin))
            if e.shooter and visible and dist>2:
                if e.timer>.55 and dist:
                    e.aim=delta.normalize()
                if e.timer<=0:
                    self.fire(e.body.pos,e.aim if e.aim else delta.normalize(),True)
                    e.timer=2.2
            elif dist>.45:
                if e.repath<=0:
                    e.body.go(hero)
                    e.repath=.45
                e.body.step(V(),dt*(2.6+.35*len(self.found)))
                e.timer=max(.85,e.timer)
            if dist<1.05:
                self.hurt(g)
                if self.state=="lost":
                    return
        live=[]
        for pos,velocity,bad,life in self.bullets:
            pos+=velocity*dt
            if life<=0 or not self.floor.clear(pos):
                continue
            if bad and pos.distance_to(hero)<.77:
                self.hurt(g)
                if self.state=="lost":
                    return
                continue
            target=None if bad else next((e for e in self.enemies if e.body.pos.distance_to(pos)<.92),None)
            if target:
                target.hp-=1
                target.flash=.12
                self.particles.append((pos,self.t))
                if not target.hp:
                    self.enemies.remove(target)
                continue
            live.append((pos,velocity,bad,life-dt))
        self.bullets=live
        self.particles=[a for a in self.particles if self.t-a[1]<.22]
        if self.active is not None and not self.enemies:
            self.found.add(self.active)
            self.active=None
            self.hp=min(7,self.hp+1)
            self.bullets.clear()
            g.sfx.play("pickup")
        if len(self.found)==3 and hero.distance_to(START)<2:
            self.state="won"
            if not g.meta["corn_clear"]:
                data=dict(g.meta,corn_clear=True)
                grant_instant_spoils(data,35)
                g.meta=save_meta_progress(data)
                self.reward=True
            g.sfx.play("level_up")

    def draw(self,v,g):
        s,f=g.screen,g.menu_fonts
        mouse=g.get_virtual_mouse()
        view.paint(self,v,g,POSTS,WALLS,START)
        if self.state=="play":
            text(s,f["body"],"Pausa [Esc]",110,42,PAPER)
        else:
            button(s,BACK,f["body"],"Vila [Esc]",BACK.collidepoint(mouse))
        if self.state=="play":
            task=("Volte à porteira" if len(self.found)==3 else "Ache os sacos de milho") if self.active is None else f"Afaste as pragas  •  {len(self.enemies)} restantes"
            frame(s,pg.Rect(310,18,660,60),GOLD)
            text(s,f["hud"],f"MILHARAL   {len(self.found)}/3    •    {task}",640,47,PAPER,618)
            frame(s,pg.Rect(24,639,396,59),MINT)
            for j in range(7):
                s.fill("#ed5744" if j<self.hp else "#573743",(44+j*28,658,23,20))
            text(s,f["body"],"Dash pronto" if self.rest<=0 else f"Dash {self.rest:.1f}s",326,668,MINT)
            return
        title,lines,action={
            "intro":("O MILHARAL PERDIDO",("Rádio Cocoricó  •  Vó Zu","Meu neto, as pragas cercaram o milho da Feira!","Ache os três sacos, afaste as pragas e volte à porteira.","WASD move  •  Mouse mira e atira  •  Shift esquiva","Controle  •  Analógicos para mover e disparar  •  X esquiva"),"Entrar [Enter]"),
            "pause":("PAUSA",("A coleta continua ao retomar.","Esc volta à Vila e encerra esta tentativa."),"Retomar [Enter]"),
            "lost":("SINAL PERDIDO",("Rádio Cocoricó  •  Vó Zu","Ô menino, nem o milho aguenta tanta pancada.","Respira e usa as fileiras pra se proteger."),"Tentar de novo [Enter]"),
            "won":("MILHO A SALVO",("Rádio Cocoricó  •  Vó Zu","Três sacos inteiros! Agora só falta a pamonha.","E tirar esse besouro da minha receita.", "+35 Espólios" if self.reward else "Recompensa já recebida"),"Voltar à Vila [Enter]")
        }[self.state]
        frame(s,pg.Rect(204,122,872,500),GOLD)
        text(s,f["h2"],title,640,186,GOLD)
        for j,line in enumerate(lines):
            text(s,f["hud"],line,640,263+j*48,MINT if not j else PAPER,814)
        button(s,PLAY,f["body"],action,PLAY.collidepoint(mouse))
