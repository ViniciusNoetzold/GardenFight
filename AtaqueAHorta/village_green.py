"""Vila contínua, com duas margens, caminhos e desenho por profundidade."""
import math
import random
from functools import lru_cache
import pygame as pg
from depth_actor import actor
from depth_walk import Ground, V
from herbarium import text, frame, MINT, GOLD, PAPER
import well_art

DOORS=((11,46),(33,44),(55,46),(77,44),(10,17),(32,15),(56,17),(78,15))
BRIDGES=(22,66)
WELL=(44,39)
CHIMES=((16,34),(44,6),(80,23))
TREES=((3,20),(19,11),(44,16),(70,7),(85,21),(10,25),(51,24),
       (4,37),(29,35),(60,34),(85,39),(20,52),(48,54),(73,50))
INK="#281e36"
SIZE=(89,57)
OFFSET=V(720,540)


def garden():
    walls=[(0,26,19,6),(26,26,37,6),(70,26,19,6),(42,37,5,3)]
    walls.extend((x-5,y-8,11,6) for x,y in DOORS)
    walls.extend((x-1,y-1,3,2) for x,y in TREES)
    return Ground(SIZE,walls,DOORS[0])


# A primeira parada é diurna. A segunda pertence ao turno da noite.
ERRANDS=(((20,45),(15,49)),((43,41),(26,45)),((47,42),(64,44)),((68,45),(80,47)),
         ((19,16),(22,23)),((24,18),(39,20)),((65,18),(59,23)),((70,15),(82,20)))


def neighbors():
    walkers=[]
    for x,y in DOORS:
        w=garden()
        w.pos.update(x+4,y)
        w.goal=None
        walkers.append(w)
    return walkers


def shift(v,g,dt):
    for n,w in enumerate(v.walkers):
        if n>=4 and not v.district_open(g,n-4):
            continue
        home=V(DOORS[n])+(4,0)
        phase=(v.time+3*n)%20
        away=4<phase<15 and v.floor.pos.distance_to(DOORS[n])>6
        goal=V(ERRANDS[n][v.night]) if away else home
        if not g.settings.get("animations_enabled",True):
            w.pos=home
            w.goal=None
            w.moving=False
            continue
        if w.goal!=goal:
            w.go(goal)
            w.goal=goal
        w.step(V(),dt*3.4)


def direction(g):
    k=pg.key.get_pressed()
    d=V(int(k[pg.K_d])-int(k[pg.K_a]),int(k[pg.K_s])-int(k[pg.K_w]))
    js=g.gamepad.active_joystick()
    if js and not d:
        d=V(g.gamepad._read_axis(js,0),g.gamepad._read_axis(js,1))
        if d.length()<.4:
            d=V()
    return d


@lru_cache(2)
def landscape(night):
    rng=random.Random(182)
    s=pg.Surface((900,540))
    s.fill("#24384b" if night else "#63904b")
    grass="#325151" if night else "#87af52"
    path="#775557" if night else "#e0a465"
    edge="#573d50" if night else "#b47449"
    def point(x,y):
        return 180+6*x,135+round(4.5*y)
    for _ in range(640):
        x,y=rng.randrange(900),rng.randrange(540)
        pg.draw.ellipse(s,grass,(x,y,rng.randrange(12,56),rng.randrange(5,24)))
    for _ in range(4200):
        x,y=rng.randrange(900),rng.randrange(540)
        s.fill("#517066" if night else "#a6c960",(x,y,3,1))
        if rng.randrange(8)==0:
            s.fill(rng.choice(("#f6ce71","#ffd9bc","#ffa596")),(x,y-1,1,1))
    for color,w in ((edge,23),(path,20)):
        for row in (16,45):
            for x in BRIDGES:
                pg.draw.line(s,color,point(x,row),point(x,28),w+4)
            pg.draw.line(s,color,point(3,row),point(85,row),w)
        pg.draw.line(s,color,point(44,45),point(44,39),16)
    for _ in range(500):
        x,y=point(rng.randrange(4,85),rng.choice((16,45)))
        s.fill("#906961" if night else "#f7bf7c",(x,y+rng.randrange(-9,10),rng.randrange(1,4),1))
    for y,h,c in ((247,33,edge),(249,29,"#213952"),(251,25,"#215477" if night else "#338cb1"),(255,17,"#236482" if night else "#46b6c5")):
        s.fill(c,(0,y,900,h))
    for x in range(0,900,5):
        for y in (246,278):
            s.fill(grass,(x,y,5,rng.randrange(1,5)))
    for x in BRIDGES:
        a=point(x,0)[0]
        s.fill(INK,(a-23,241,47,45))
        for y in range(242,285,4):
            s.fill("#915545" if night else "#c27b46",(a-21,y,43,3))
            s.fill("#f3bb73",(a-19,y,38,1))
        for b in (a-23,a+20):
            s.fill("#67394a",(b,238,4,46))
            for y in (235,255,275):
                s.fill(INK,(b-1,y,6,9))
                s.fill("#e69d54",(b,y+1,4,3))
    for y in (-2,59):
        for x in range(-1,91,2):
            a,b=point(x,y)
            s.fill("#492e41",(a,b-8,3,10))
            s.fill("#926048",(a,b-6,12,3))
    for x in (-2,90):
        for y in range(-1,59):
            a,b=point(x,y)
            pg.draw.circle(s,"#1a3145" if night else "#346444",(a,b),6)
    for x in range(-30,120,4):
        for y in (-8,65):
            a,b=point(x,y)
            pg.draw.circle(s,"#172538" if night else "#285440",(a,b),28)
    for x in (-8,96):
        for y in range(-4,64,3):
            a,b=point(x,y)
            pg.draw.circle(s,"#172538" if night else "#285440",(a,b),35)
    for x in range(-3,94,3):
        for y in (-2,59):
            a,b=point(x,y)
            pg.draw.circle(s,"#25504f" if night else "#387044",(a,b),rng.randint(8,13))
    return pg.transform.scale_by(s,4)


@lru_cache(2)
def tree(night):
    s=pg.Surface((40,50),pg.SRCALPHA)
    s.fill(INK,(16,23,9,27))
    s.fill("#9d5941",(18,33,4,16))
    for x,y,r in ((20,21,17),(12,23,12),(28,23,12),(20,13,13)):
        pg.draw.circle(s,INK,(x,y),r)
        pg.draw.circle(s,"#184451" if night else "#286744",(x,y),r-1)
        pg.draw.circle(s,"#256259" if night else "#499440",(x,y-3),r-4)
        s.fill("#458979" if night else "#8dc94e",(x-4,y-8,6,3))
    for x,y in ((7,20),(17,10),(29,20),(17,27)):
        s.fill("#db6144",(x,y,3,3))
        s.fill("#ffcd6a",(x,y,1,1))
    return pg.transform.scale_by(s,4)


def paint(v,g,t):
    from village import scenery, FLAGS, DISTRICT, ACCENTS, PLACES
    from world_trophies import grade,COLORS
    floor=v.floor
    s=g.screen
    cam=floor.camera((640,405))
    def at(p):
        return floor.project(p)-cam
    s.blit(landscape(v.night),-OFFSET-cam)
    for j in range(80):
        x=(j*311+t*38)%2160
        if min(abs(x-b*24) for b in BRIDGES)>110:
            s.fill("#92d6cf",(int(x-cam.x),int(475+j*17%85-cam.y),16,3))
    sprites=[]
    v.targets=[]
    def add(image,p,solid=False):
        x,y=at(p)
        box=image.get_rect(midbottom=(round(x),round(y)))
        if box.colliderect(s.get_rect()):
            if solid and box.collidepoint(at(floor.pos)) and p[1]>floor.pos.y:
                image=image.copy()
                image.set_alpha(96)
            sprites.append((p[1],image,box))
        return box
    for j,p in enumerate(CHIMES):
        x,y=map(int,at(p))
        color=MINT if j in v.chimes else GOLD
        pg.draw.ellipse(s,INK,(x-18,y-5,36,10))
        s.fill(INK,(x-16,y-76,8,76))
        s.fill(INK,(x-16,y-77,42,7))
        for k in range(3):
            a=x+10*k+round(3*math.sin(t*3+k))
            pg.draw.line(s,INK,(x+10*k,y-71),(a,y-53),2)
            s.fill(INK,(a-4,y-54,10,32-k*6))
            s.fill(color,(a-2,y-52,6,28-k*6))
        if j not in v.chimes:
            pg.draw.circle(s,color,(x,y-92+round(4*math.sin(t*3))),5)
    for p in TREES:
        add(tree(v.night),p,True)
    add(well_art.well(),WELL,True)
    for district in (0,1):
        flags=tuple(row[4] for row in DISTRICT) if district else FLAGS
        mask=sum(1<<i for i,k in enumerate(flags) if k in g.meta["village"])
        occupied=sum(1<<i for i in range(4) if v.district_open(g,i)) if district else 15
        fixed=sum(1<<i for i in range(4) if g.meta["vila_jobs"][district*4+i]==5)&occupied
        houses=scenery(v.night,mask,district,occupied,fixed,True)
        for i,image in enumerate(houses):
            n=district*4+i
            x,y=DOORS[n]
            a,b=at((x,y-2))
            if not -180<a<1460 or not 0<b<994:
                continue
            pg.draw.ellipse(s,"#253448" if v.night else "#617843",(a-140,b-31,280,48))
            box=add(image,(x,y-2),True)
            v.targets.append((box,n))
            if not district and i<3 and i in g.meta["vila_songs"]:
                for j in range(9):
                    pos=(int(a+148+j*28),int(b-167+19*math.sin(j*.39)))
                    if j:
                        pg.draw.line(s,INK,last,pos,3)
                    last=pos
                    s.fill(ACCENTS[i],(*pos,10,14))
            if not district:
                for j in range(i*2,min(i*2+2,6)):
                    if grade(g.meta,j)=="S":
                        px,py=int(a-86+j%2*40),int(b+28)
                        pg.draw.circle(s,INK,(px,py),18)
                        pg.draw.circle(s,COLORS[j],(px,py),15)
                        text(s,g.menu_fonts["body"],"S",px,py,INK)
    for n,w in enumerate(v.walkers):
        if n>=4 and not v.district_open(g,n-4):
            continue
        npc=v.npc(g,n)
        if w.left:
            npc=pg.transform.flip(npc,True,False)
        pos=w.pos.copy()
        if w.moving:
            pos.y-=.24*abs(math.sin(t*10))
        pg.draw.ellipse(s,INK,(*(at(pos)-(30,5)),60,11))
        v.targets.append((add(npc,pos),n))
    if floor.path:
        for j,p in enumerate(floor.path):
            if j%2==0:
                pg.draw.circle(s,PAPER,at(p),3)
        pg.draw.ellipse(s,GOLD,(* (at(floor.path[-1])-(18,8)),36,16),3)
    hero=actor(v,g,floor,t)
    pg.draw.ellipse(s,INK,(607,396,66,14))
    add(hero,floor.pos)
    for _,img,box in sorted(sprites,key=lambda item:item[0]):
        s.blit(img,box)
    if v.night and g.settings.get("particles_enabled",True):
        for j in range(28):
            pg.draw.circle(s,GOLD,(int((j*161+10*math.sin(t+j)-cam.x)%1280),int((j*91+8*math.cos(t+j)-cam.y)%720)),2)
    # Miniatura do mesmo terreno e da rota escolhida.
    if not v.near():
        frame(s,pg.Rect(1020,537,235,162),"#bda072")
        def dot(p):
            return round(1034+p[0]*2.33),round(552+p[1]*2.3)
        s.fill("#328599",(1032,611,211,14))
        for x in BRIDGES:
            s.fill("#ddb276",(*dot((x-3,24)),15,23))
        for j,p in enumerate(DOORS):
            pg.draw.rect(s,ACCENTS[j%4],(*dot((p[0]-2,p[1]-5)),11,9))
        for j,p in enumerate(CHIMES):
            pg.draw.circle(s,MINT if j in v.chimes else GOLD,dot(p),3)
        for p in floor.path:
            pg.draw.circle(s,PAPER,dot(p),1)
        pg.draw.circle(s,INK,dot(floor.pos),7)
        pg.draw.circle(s,GOLD,dot(floor.pos),5)
