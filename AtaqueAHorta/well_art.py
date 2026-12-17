"""O Lado B • cenários, criaturas e mecanismo do poço da Vila."""
from functools import lru_cache
import math
import random
import pygame as pg

INK=(17,13,32)
BRASS=(209,116,53)
GOLD=(255,205,94)
LIGHT=(255,247,186)
MINT=(94,249,202)
PINK=(255,105,164)
THEMES=(
    ((10,19,38),(34,94,111),(81,219,202),(32,51,72),(73,125,130)),
    ((24,14,42),(95,48,97),(242,141,214),(59,36,72),(133,81,135)),
    ((28,16,36),(137,63,51),(255,184,83),(72,42,56),(170,96,67)))


def mix(a,b,k):
    return tuple(round(i+(j-i)*k) for i,j in zip(a,b))


def circle(s,c,x,y,r,w=0):
    pg.draw.circle(s,c,(round(x),round(y)),r,w)


def dial(s,x,y,r,color):
    for radius,c in ((r+2,INK),(r,color),(r-3,INK)):
        circle(s,c,x,y,radius)
    for i in range(12):
        a=i*math.pi/6
        circle(s,color,x+(r-5)*math.cos(a),y+(r-5)*math.sin(a),1)
    pg.draw.lines(s,color,False,[(x-r//2,y-3),(x,y),(x+4,y-r//2)],2)
    circle(s,LIGHT,x,y,2)


@lru_cache(3)
def cavern(stage):
    """Parede distante de 480 x 180 pixels, com margem para paralaxe."""
    night,sky,lit,stone,edge=THEMES[stage]
    s=pg.Surface((480,180))
    rng=random.Random(470+stage)
    for y in range(180):
        s.fill(mix(night,sky,max(0,1-abs(y-105)/100)),(0,y,480,1))
    for x in range(0,480,4):
        h=rng.randrange(4,42)
        s.fill(mix(stone,sky,.42),(x,154-h,5,h))
    for x in range(0,541,60):
        # Aqueduto de tijolos e frestas de luz.
        for r,col in ((38,night),(34,edge),(32,stone),(26,night)):
            pg.draw.arc(s,col,(x-r,50-r,2*r,2*r),0,math.pi,3)
        for j in range(13):
            q=(x+24,50+j*8,13,8)
            s.fill(night,q)
            s.fill(stone,(q[0]+1,q[1],11,7))
            s.fill(edge,(q[0]+1,q[1],1,6))
        for a in range(8):
            u=x+rng.randint(-15,15)
            s.fill(mix(lit,sky,.15+.055*a),(u,44,rng.randint(1,3),104))
        if stage==0:
            for y in (43,73,113):
                s.fill(stone,(x-16,y,32,3))
                s.fill(edge,(x-15,y,31,1))
            for j in (-8,0,8):
                s.fill(BRASS,(x+j,42,2,102))
        elif stage==1:
            for i in range(8):
                u=x+rng.randint(-25,25)
                h=rng.randint(23,80)
                pg.draw.polygon(s,edge,[(u-9,146),(u,146-h),(u+9,146)])
                pg.draw.polygon(s,lit,[(u-6,140),(u,146-h),(u,130)])
        else:
            dial(s,x,75,25,edge)
            for d in (-1,1):
                s.fill(BRASS,(x+18*d,98,1,35))
                circle(s,GOLD,x+18*d,132,2)
    for i in range(90):
        x=rng.randrange(480)
        length=rng.randint(22,70)
        pg.draw.polygon(s,night,[(x-25,0),(x+18,0),(x+6,length-14),(x,length)])
        for y in range(12,length+8,4):
            u=x+round(math.sin(y*.26+i)*4)
            s.fill(stone,(u,y,2,6))
            if rng.random()<.5:
                s.fill(edge,(u-3,y,4,2))
        if i%6==0:
            circle(s,lit,u,y+4,2)
    for y in range(143,180):
        s.fill(mix(sky,night,(y-143)/37),(0,y,480,1))
        for _ in range(8):
            s.fill(edge,(rng.randrange(480),y,rng.randrange(3,50),1))
    return pg.transform.scale_by(s,4)


@lru_cache(24)
def glow(c,r):
    s=pg.Surface((2*r,2*r),pg.SRCALPHA)
    for j in range(24,0,-1):
        circle(s,(*c,round(150*(1-j/25)**2)),r,r,r*j//24)
    return s


def shine(s,x,y,c,r):
    s.blit(glow(c,r),(x-r,y-r))


def scenery(s,stage,cam,t):
    color=THEMES[stage][2]
    s.blit(cavern(stage),(-round(cam*.24),0))
    for i in range(54):
        x=(i*193-round(cam*.54)+round(18*math.sin(t+i)))%1310
        y=round(587-(i*137+t*(14+i%8))%484)
        s.fill(color,(x,y,4,4 if stage else 9))
    for x in range(0,1600,240):
        a=x-round(cam*.24)+36
        if -100<a<1380:
            shine(s,a,310,color,92)
            for i in range(4):
                y=int((t*147+77*i)%370)+190
                s.fill(color,(a+i*6,y,3,21))


@lru_cache(24)
def ledge(stage,width,ground):
    night,_,lit,stone,edge=THEMES[stage]
    s=pg.Surface((width,100 if ground else 62),pg.SRCALPHA)
    rng=random.Random(width+stage)
    for row in range(4 if ground else 1):
        for x in range(-32*(row%2),width,64):
            y=row*28
            s.fill(INK,(x,y,64,30))
            s.fill(stone,(x+3,y+3,58,22))
            s.fill(edge,(x+4,y+4,54,4))
            s.fill(night,(x+34,y+18,19,4))
            if not ground:
                pg.draw.polygon(s,INK,[(x+5,28),(x+36,28),(x+21,rng.randrange(30,62))])
    s.fill(lit,(0,0,width,5))
    for x in range(0,width,12):
        if rng.random()<.5:
            s.fill(edge,(x,5,6,rng.randrange(6,21)))
    return s


@lru_cache(1)
def well():
    s=pg.Surface((44,42),pg.SRCALPHA)
    for x in (6,35):
        s.fill(INK,(x-1,9,5,26))
        s.fill(BRASS,(x,9,2,26))
    for y in (25,31,37):
        for x in range(3,42,10):
            s.fill(INK,(x-1,y-1,11,6))
            s.fill("#685572",(x,y,9,4))
            s.fill("#b89180",(x,y,8,1))
    s.fill(MINT,(3,23,38,2))
    for i in range(6):
        s.fill(INK,(17-3*i,1+2*i,10+6*i,4))
        s.fill("#c44641",(18-3*i,2+2*i,8+6*i,2))
    s.fill(GOLD,(2,13,40,1))
    s.fill(GOLD,(21,14,1,7))
    circle(s,MINT,21,21,3)
    return pg.transform.scale_by(s,3)


def lamp(s,x,y,active):
    c=MINT if active else GOLD
    shine(s,x,y,c,75)
    pg.draw.rect(s,INK,(x-19,y-22,38,47),border_radius=8)
    s.fill(BRASS,(x-23,y-22,46,6))
    s.fill(GOLD,(x-23,y+20,46,5))
    s.fill(c,(x-12,y-12,24,28))
    s.fill(LIGHT,(x-7,y-9,7,18))
    pg.draw.arc(s,GOLD,(x-10,y-38,20,24),0,math.pi,4)


@lru_cache(12)
def creature(kind,pose):
    s=pg.Surface((34,30),pg.SRCALPHA)
    for d in (-1,1):
        if kind==0:
            tip=3+pose*10
            pg.draw.polygon(s,INK,[(16,16),(17+d*15,tip),(17+d*13,22),(17+d*9,19),(17+d*8,24)])
            pg.draw.polygon(s,"#aa55c6",[(17,16),(17+d*13,tip+4),(17+d*10,18)])
        else:
            pg.draw.lines(s,INK,False,[(16,16),(17+d*11,19),(17+d*14,25-pose*3)],3)
            if kind==1:
                pg.draw.polygon(s,PINK,[(17,15),(17+d*9,2),(17+d*10,15)])
            else:
                circle(s,BRASS,17+d*11,12,5)
                circle(s,GOLD,17+d*11,11,3)
    circle(s,INK,17,16,10)
    circle(s,"#573770",17,15,8)
    circle(s,INK,17,16,6)
    circle(s,PINK,17,16,4)
    circle(s,LIGHT,16,15,2)
    return pg.transform.scale_by(s,3)


@lru_cache(6)
def warden(form,pose):
    """Carretel, coroa de raízes e coração exposto."""
    s=pg.Surface((108,102),pg.SRCALPHA)
    c=(GOLD,PINK,MINT)[form]
    for d in (-1,1):
        if form:
            for i in range(4):
                x=54+d*(22+i*7)
                y=10+i*14+pose*3
                path=[(54,56),(x,y+22),(x+d*6,y+11),(x,y)]
                for col,w in ((INK,9),("#963d65",5),(c,1)):
                    pg.draw.lines(s,col,False,path,w)
                circle(s,c,x,y,3)
        for i in range(5):
            circle(s,INK,54+d*(25+4*i),56+i*5,7)
            circle(s,BRASS,54+d*(25+4*i),55+i*5,4)
        circle(s,INK,54+d*43,78,10)
        circle(s,c,54+d*43,78,6)
    for j in range(16):
        a=(j+pose*.25)*math.pi/8
        x,y=54+round(35*math.cos(a)),51+round(35*math.sin(a))
        s.fill(INK,(x-6,y-6,12,12))
        s.fill(BRASS,(x-4,y-4,8,8))
    for r,col in ((36,INK),(33,BRASS),(31,GOLD),(29,"#773543"),(25,INK),(21,"#363251")):
        circle(s,col,54,51,r)
    for j in range(12):
        a=j*math.pi/6
        circle(s,c,54+27*math.cos(a),51+27*math.sin(a),2)
    if form==2:
        for d in (-1,1):
            circle(s,c,54+d*7,46,10)
        pg.draw.polygon(s,c,[(38,49),(70,49),(54,69)])
        s.fill(LIGHT,(43,42,6,4))
        pg.draw.lines(s,INK,False,[(54,38),(50,50),(58,51),(54,65)],2)
    else:
        for d in (-1,1):
            x=54+d*10
            circle(s,INK,x,49,9)
            circle(s,c,x,50,6)
            circle(s,LIGHT,x-2,48,3)
            pg.draw.line(s,BRASS,(54+d*2,45),(54+d*17,37),4)
        for x in range(45,65,5):
            s.fill(GOLD,(x,62,3,6+pose))
    dial(s,54,15,12,c)
    return pg.transform.scale_by(s,3)
