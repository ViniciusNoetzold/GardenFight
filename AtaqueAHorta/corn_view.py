"""Perspectiva com horizonte fixo. A mira usa a inversa no plano dos disparos."""
from functools import lru_cache
import math
import random
import pygame as pg
from depth_walk import V
from depth_actor import actor
from herbarium import GOLD, MINT, PAPER, frame

INK="#342133"


def inverse(mouse):
    # A altura da arma e dos projéteis acompanha a escala local.
    return V((mouse.x-640)/44,(mouse.y-386)/(301/15))


@lru_cache(1)
def ground():
    s=pg.Surface((640,360))
    for y in range(360):
        a,b,t=("#4298d4","#fff6bd",y/68) if y<68 else ("#e9d782","#89ad44",(y-68)/292)
        s.fill(pg.Color(a).lerp(b,t),(0,y,640,1))
    pg.draw.circle(s,"#fff8c4",(462,40),22)
    for j,c in enumerate(("#abb978","#708e65","#547754")):
        for x in range(0,650,4):
            h=int(47+j*11+10*math.sin(.029*x+j*4)+6*math.cos(.042*x+j))
            s.fill(c,(x,h,4,84-h))
    for x in range(0,646,6):
        y=82+int(4*math.cos(x*.056))
        pg.draw.circle(s,"#829b50",(x,y),4+x%7)
    # Moinho e celeiros da feira, além do limite do campo.
    for x,y in ((83,86),(512,91)):
        s.fill("#ac5d46",(x,y-12,30,14))
        s.fill("#6b4a40",(x+10,y-8,9,10))
        pg.draw.polygon(s,"#733d44",[(x-3,y-12),(x+15,y-23),(x+33,y-12)])
    pg.draw.polygon(s,"#e9c281",[(134,85),(139,53),(147,53),(154,85)])
    for j in range(4):
        a=V(143,57)
        pg.draw.line(s,"#704544",a,a+V(24,0).rotate(30+90*j),2)
        pg.draw.line(s,"#f8e9be",a+V(9,0).rotate(30+90*j),a+V(24,0).rotate(30+90*j),4)
    return pg.transform.scale_by(s,2)


@lru_cache(256)
def plant(size,variant,fog):
    s=pg.Surface((28,44),pg.SRCALPHA)
    for x,y in ((6,10),(21,7),(14,variant)):
        s.fill("#535b26",(x-1,y+4,3,39-y))
        s.fill("#f9c14e",(x,y,1,4))
        for i in range(4):
            d=(-1)**i
            h=y+8+i*5
            pg.draw.polygon(s,("#387336","#508d31","#74a834","#98bf39")[i],
                            [(x,h+7),(x+d*6,h),(x+d*10,h+1),(x+d*6,h+3),(x,h+10)])
        s.fill("#b86a24",(x-2,y+11,4,9))
        s.fill("#ffd246",(x-2,y+10,3,8))
        s.fill("#fff295",(x-2,y+11,1,5))
    if fog:
        s.fill((fog*19,fog*17,fog*12,0),special_flags=pg.BLEND_RGB_ADD)
    return pg.transform.scale(s,(size,round(size*1.57)))


@lru_cache(1)
def tufts():
    r=random.Random(43)
    return [(r.randrange(49),r.randrange(41),r.choice(("#76933a","#bacc52","#ffe079","#729438"))) for _ in range(650)]


def paint(field,v,g,posts,walls,start):
    s=g.screen
    s.blit(ground(),(0,0))
    pos=field.floor.pos
    def project(point):
        d=V(point)-pos
        k=15/max(2,15-d.y)
        return V(640+d.x*44*k,85+333*k),k
    def strip(x,y,w,h,color):
        if y-pos.y>8:
            return
        pg.draw.polygon(s,color,[project(p)[0] for p in ((x,y),(x+w,y),(x+w,y+h),(x,y+h))])
    for row in range(-20,53,4):
        strip(-60,row,165,3.9,"#baca65" if row%8 else "#98b657")
    strip(-.5,-.5,49,41,"#a6b746")
    for x,y in (*posts,start):
        for radius,color in ((3.0,"#b6b54c"),(2.25,"#c4ad55"),(1.6,"#daae61")):
            pg.draw.polygon(s,color,[project(V(x,y)+V(radius,0).rotate(30*j))[0] for j in range(12)])
    for x,y,w,h in walls:
        strip(x-.7,y-.6,w+.4,h+.4,"#7a8f33")
    for x,y,c in tufts():
        p,k=project((x,y))
        if 0<p.x<1280 and p.y<720:
            s.fill(c,(p.x,p.y,max(2,10*k),max(1,3*k)))
    layers=[]
    def sprite(pic,p,k,z,alt=0):
        img=pg.transform.scale_by(pic,k)
        layers.append((z,img,img.get_rect(midbottom=p-(0,alt*k))))
    from village_green import tree
    for a,b in [(x,y) for x in (-6,54) for y in range(-3,46,8)]+[(x,-6) for x in (-6,3,8,21,36,43,56)]:
        p,k=project((a,b))
        if -250<p.x<1530 and p.y<1040:
            sprite(tree(False),p,k*(.74+.09*((a+b)%5)),b)
    for x,y,w,h in (*walls,(-1,-1,51,1),(-1,41,51,1),(-1,0,1,41),(49,0,1,41)):
        for b in range(y,y+h):
            if b-pos.y>8:
                continue
            for a in range(x,x+w):
                p,k=project((a,b))
                if -100<p.x<1380:
                    pic=plant(max(12,round(k*14)*4),(a*7+b)%5,max(0,int(5-6*k)))
                    if b>pos.y and abs(p.x-640)<85 and p.y<595:
                        pic=pic.copy()
                        pic.set_alpha(98)
                    layers.append((b,pic,pic.get_rect(midbottom=p)))
    for j,o in enumerate((*posts,start)):
        p,k=project(o)
        if p.y>860:
            continue
        color=MINT if j in field.found or j==3 else GOLD
        pg.draw.ellipse(s,color,(p.x-57*k,p.y-29*k,114*k,58*k),max(1,int(4*k)))
        marker=pg.Surface((52,66),pg.SRCALPHA)
        if j==3:
            for a in (1,42):
                marker.fill(INK,(a,10,9,56))
                marker.fill("#a55a32",(a+2,12,5,50))
            marker.fill(INK,(0,0,52,17))
            marker.fill(color,(3,3,46,11))
        else:
            pg.draw.polygon(marker,INK,[(10,14),(40,14),(35,25),(47,42),(47,62),(6,62),(6,42),(16,25)])
            marker.fill("#bf7037",(9,39,35,20))
            marker.fill(color,(13,33,26,18))
            marker.fill("#f7bd67",(16,18,20,10))
            marker.fill(INK,(22,37,7,11))
        sprite(marker,p,k,o[1])
    for e in field.enemies:
        p,k=project(e.body.pos)
        if p.y>920:
            continue
        pic=field.sprites[int(e.shooter)]
        if e.flash>0:
            pic=pic.copy()
            pic.fill((170,140,100),special_flags=pg.BLEND_RGB_ADD)
        if e.shooter and e.timer<.55:
            tip,scale=project(e.body.pos+e.aim*12)
            pg.draw.line(s,"#fb5136",p-(0,32*k),tip-(0,32*scale),4)
        sprite(pic,p,k,e.body.pos.y,10 if e.shooter else 0)
        pg.draw.ellipse(s,INK,(p.x-23*k,p.y-6*k,46*k,12*k))
    pg.draw.ellipse(s,"#65592c",(608,408,64,18))
    t=field.t if g.settings.get("animations_enabled",True) else 0
    if field.immune<=0 or int(t*14)%2==0:
        sprite(actor(v,g,field.floor,t),V(640,418),1,pos.y)
    for _,pic,rect in sorted(layers,key=lambda row:row[0]):
        s.blit(pic,rect)
    end=project(pos+field.face*2)[0]
    end.y-=32*project(pos+field.face*2)[1]
    pg.draw.line(s,INK,(640,386),end,6)
    pg.draw.line(s,GOLD,(640,386),end,2)
    for point,_,bad,_ in field.bullets:
        p,k=project(point)
        p.y-=32*k
        pg.draw.circle(s,INK,p,max(4,int(11*k)))
        pg.draw.circle(s,"#ff473b" if bad else MINT,p,max(3,int(8*k)))
        pg.draw.circle(s,PAPER,p,max(1,int(3*k)))
    if g.settings.get("particles_enabled",True):
        for point,born in field.particles:
            p,k=project(point)
            pg.draw.circle(s,GOLD,p-(0,32*k),int((field.t-born)*150*k),3)
    def dot(p):
        return 1052+round(p[0]*4),521+round(p[1]*4)
    frame(s,pg.Rect(1038,506,226,193),GOLD)
    for x,y,w,h in walls:
        s.fill("#637a42",(*dot((x,y)),w*4,h*4))
    for j,p in enumerate(posts):
        pg.draw.circle(s,MINT if j in field.found else GOLD,dot(p),6)
    for e in field.enemies:
        pg.draw.circle(s,"#ff6040",dot(e.body.pos),4)
    pg.draw.rect(s,MINT,(*dot(start),7,7))
    pg.draw.circle(s,PAPER,dot(pos),5)
