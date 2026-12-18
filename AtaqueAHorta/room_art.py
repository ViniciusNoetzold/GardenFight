"""Cenários internos da Vila em grade de quatro pixels."""
from functools import lru_cache
import math
import pygame as pg
from well_art import lamp, dial, shine
from herbarium import GOLD,MINT,PAPER

INK="#241a32"
THEMES=(
    ("#aa5a43","#793e3b","#ffbb70"),("#38657b","#2a405b","#7ee9d0"),
    ("#67516f","#493550","#ffd170"),("#83476f","#502f59","#f598bf"),
    ("#635055","#443343","#e7ae70"),("#437960","#245052","#afe978"),
    ("#ac6141","#73343a","#ffc479"),("#50789c","#324970","#9df1f7"))
TOOLS=(("oven","book","bowl"),("wrench","coil","radio"),("bell",)*3,
       ("cloth","sewing","thread"),("letter","file","map"),("can","seeds","sun"),
       ("pump","jug","cactus"),("temp","locker","ice"))


@lru_cache(16)
def room(i,night,fixed,bare=False):
    wall,shade,trim=THEMES[i]
    s=pg.Surface((320,180))
    def box(c,x,y,w,h):
        s.fill(c,(x,y,w,h))
    s.fill(shade)
    for y in range(26,106,9):
        box(wall,0,y,320,8)
        for x in range(y%2*21,320,46):
            box(shade,x,y,1,9)
    for x in (7,72,150,229,307):
        box(INK,x,22,8,89)
        box(shade,x+1,25,5,80)
    for x in ((40,112,193,269) if i in (2,5) else (40,)):
        box(INK,x-20,45,40,42)
        for n,c in enumerate(("#23224c","#46346a","#825083") if night else ("#67b5cf","#a2dbd3","#ffcd81")):
            box(c,x-18,47+12*n,36,12)
        pg.draw.circle(s,PAPER if night else GOLD,(x+8,56),5)
        for u in range(-18,18,3):
            h=6+u*u//40
            box("#293454" if night else "#578366",x+u,83-h,3,h)
        box(INK,x-1,46,2,38)
        box(INK,x-18,65,36,2)
        box(trim,x-22,84,44,2)
    if i==3:
        for x in range(0,320,12):
            box(trim if x%24 else PAPER,x,25,12,10+(x//12)%2*3)
    if i in (1,7):
        for x in range(4,304,18):
            box(INK,x,28,16,6)
            box(trim,x,29,16,2)
    if i==5:
        for x in range(5,320,10):
            for y in range(26,29+(x*7)%10,3):
                box("#275348",x,y,3,4)
                box("#85b862",x+y%2*4-2,y,4,2)
    box(INK,0,101,320,38)
    for y in range(103,137,6):
        box("#714039",0,y,320,5)
        box("#985341",0,y,320,1)
        for x in range(y%4*12,320,56):
            box(INK,x,y,1,5)
    for x in (() if bare else (113,191,268)):
        box(INK,x-24,86,48,20)
        box(shade,x-22,90,44,14)
        for y in (91,98):
            box("#aa6745",x-20,y,40,5)
            box(GOLD,x-3,y,6,2)
        box(INK,x-27,83,54,6)
        box("#ecaf65",x-25,84,50,2)
    if fixed:
        box(INK,12,112,296,15)
        box(shade,13,113,294,13)
        for y in (114,124):
            box(trim,14,y,292,1)
        for x in range(18,304,12):
            pg.draw.polygon(s,trim,[(x,119),(x+3,117),(x+6,119),(x+3,121)])
        for x in (12,65,155,232,311):
            box(trim,x,31,1,54)
    else:
        for x in (82,160,239):
            pg.draw.lines(s,INK,False,[(x,50),(x+5,56),(x+2,59),(x+9,66)])
            for end in ((x+13,27),(x+2,43),(x+12,39)):
                pg.draw.line(s,"#c8a7a0",(x-4,26),end)
    if night:
        s.fill((180,173,212),special_flags=pg.BLEND_RGB_MULT)
    return pg.transform.scale(s,(1280,720))


@lru_cache(48)
def item(kind,slot):
    s=pg.Surface((44,40),pg.SRCALPHA)
    def box(c,x,y,w,h):
        s.fill(c,(x,y,w,h))
    def circle(c,x,y,r):
        pg.draw.circle(s,c,(x,y),r)
    def line(c,a,b,n=2):
        pg.draw.line(s,c,a,b,n)
    def case(c,x,y,w,h):
        box(INK,x-2,y-2,w+4,h+4)
        box(c,x,y,w,h)
        box(PAPER,x,y,w,1)
    red="#d75c43"
    blue="#4784a1"
    brass="#ca7939"
    if kind=="bell":
        r=15-slot*2
        box(INK,20,0,4,33)
        circle(GOLD,22,34,4)
        circle(INK,22,21,r+2)
        circle(brass,22,21,r)
        box(brass,22-r,21,2*r,10)
        box(GOLD,24-r,17,3,11)
        case(GOLD,19-r,30,6+r*2,2)
    elif kind in ("book","letter","map"):
        case("#ad5644",7,10,30,26)
        case(PAPER,9,7,25,26)
        for y in range(12,26,4):
            box("#bf8c66",12,y,14,1)
        if kind=="map":
            pg.draw.lines(s,blue,False,[(10,10),(17,16),(16,22),(28,31)],2)
        circle(red,28,25,4)
        box(GOLD,27,23,2,4)
    elif kind=="cactus":
        from dialogue_stage import prop
        s.blit(pg.transform.scale(prop("espinho"),(28,36)),(8,4))
    elif kind=="sun":
        for d in (-1,0,1):
            line(GOLD,(22+d*16,4),(22-d*16,36))
        circle(INK,22,20,13)
        circle(GOLD,22,20,11)
        circle(PAPER,19,17,5)
    elif kind in ("can","jug","bowl","seeds"):
        if kind=="can":
            line(INK,(13,30),(2,13),6)
            line(MINT,(13,30),(2,13),3)
        if kind=="jug":
            case(brass,18,8,8,11)
        if kind in ("bowl","seeds"):
            for x in (14,22,30):
                circle(PAPER if kind=="bowl" else GOLD,x,23,6)
        case(blue if kind in ("can","jug") else red,11,22 if kind!="jug" else 16,23,14 if kind!="jug" else 20)
        box(MINT,14,25,3,8)
    elif kind in ("locker","file","oven","radio"):
        case(blue if kind in ("locker","radio") else brass,6,13,32,24)
        if kind=="radio":
            line(INK,(25,12),(37,1))
            circle(INK,16,25,8)
            circle(MINT,16,25,5)
            box(GOLD,26,21,8,3)
        elif kind=="oven":
            case(INK,13,21,18,13)
            for x in (15,20,25):
                box(red,x,26-x%4,4,7)
                box(GOLD,x,29,4,4)
        else:
            for y in (16,26):
                case("#785254",10,y,24,7)
                box(GOLD,18,y+2,8,2)
    elif kind=="ice":
        for x,y in ((7,22),(23,21),(15,7)):
            case(MINT,x,y,13,14)
            line(PAPER,(x+3,y+8),(x+8,y+3))
    elif kind=="temp":
        case(PAPER,19,4,6,26)
        circle(INK,22,31,8)
        circle(red,22,31,6)
        box(red,21,12,2,17)
        for y in range(8,26,5):
            box(PAPER,26,y,5,1)
    elif kind in ("thread","cloth","coil"):
        for y in range(10,35,4):
            case((red,blue,MINT)[(y//4)%3] if kind=="cloth" else GOLD if kind=="thread" else brass,10,y,24,3)
        for y in (7,35):
            case(blue,6,y,32,2)
    elif kind=="wrench":
        line(INK,(11,33),(29,13),10)
        line("#88a6bf",(11,33),(29,13),6)
        circle(INK,29,12,10)
        circle("#88a6bf",29,12,8)
        circle((0,0,0,0),32,7,6)
    elif kind in ("pump","sewing"):
        case(blue,22,11,9,23)
        case(red,9,10,20,6)
        box(INK,10,16,3,11)
        case(brass,6,34,32,3)
        if kind=="pump":
            line(INK,(24,11),(37,3),4)
        else:
            circle(GOLD,30,14,6)
    return pg.transform.scale(s,(176,160))


def paint(s,i,night,fixed,t,notes):
    s.blit(room(i,night,fixed),(0,0))
    for x in (56,608,1234):
        lamp(s,x,193+round(3*math.sin(t+x)),fixed)
    if fixed:
        dial(s,920,262,36,GOLD)
    for j,x in enumerate((453,765,1073)):
        kind="bell" if notes else TOOLS[i][j]
        sprite=item(kind,j)
        if kind in ("oven","sun","ice","coil"):
            shine(s,x,278,MINT if kind in ("ice","coil") else GOLD,96)
        s.blit(sprite,sprite.get_rect(midbottom=(x,332)))
