"""Pixel art dos achados do Detetive Alecrim e da casa de Josefina."""
from functools import lru_cache
from math import sin
import pygame as pg

INK = "#24192e"
GOLD = "#ffcc59"
CREAM = "#fff2be"
MINT = "#74edc7"
LILAC = "#dcadff"


def block(s, color, x, y, w, h):
    s.fill(color, (x,y,w,h))


def poly(s, color, *points):
    pg.draw.polygon(s,color,points)


def enlarge(s, scale=3):
    return pg.transform.scale_by(s,scale)


def outline(s):
    edge=pg.mask.from_surface(s).to_surface(setcolor=INK,unsetcolor=(0,0,0,0))
    out=pg.Surface(s.get_size(),pg.SRCALPHA)
    for dx,dy in ((-1,0),(1,0),(0,1),(0,-1)):
        out.blit(edge,(dx,dy))
    out.blit(s,(0,0))
    return out


@lru_cache(2)
def keepsake(page):
    s=pg.Surface((30,30), pg.SRCALPHA)
    if page:
        # Envelope aberto, papel pautado, pena verde e sinete de cera.
        poly(s,"#a75531",(3,13),(14,4),(25,13),(25,25),(3,25))
        block(s,"#794335",5,6,18,17)
        block(s,CREAM,6,6,16,15)
        block(s,"#ffffff",7,6,14,2)
        for i,w in enumerate((11,9,7)):
            block(s,"#b36746",8,9+i*3,w,1)
        for a,b in ((3,14),(25,14)):
            poly(s,"#e89638",(a,b),(14,20),(a,25))
        poly(s,"#ffc95d",(3,15),(14,21),(25,15),(25,24),(3,24))
        poly(s,"#b76035",(3,24),(14,17),(25,24))
        poly(s,"#ffe298",(3,24),(14,19),(25,24))
        pg.draw.circle(s,"#852142",(14,20),4)
        pg.draw.circle(s,"#ed433c",(14,19),3)
        block(s,"#ff9b63",12,18,3,1)
        block(s,GOLD,14,20,2,2)
        poly(s,INK,(17,15),(20,6),(27,2),(26,10))
        poly(s,"#249781",(19,13),(21,6),(27,3),(25,10))
        poly(s,MINT,(20,11),(21,6),(27,3))
        pg.draw.line(s,CREAM,(17,16),(25,6))
    else:
        # Pasta violeta com cantoneiras, ficha e lente de latão.
        block(s,"#653099",3,5,19,21)
        block(s,"#ac66eb",4,4,8,4)
        block(s,CREAM,6,6,16,14)
        block(s,"#d09770",8,8,10,1)
        block(s,"#402263",3,10,20,16)
        block(s,"#8844c1",4,11,18,13)
        block(s,"#cb88fc",4,11,18,2)
        block(s,"#542984",5,15,14,8)
        for x in (4,18):
            block(s,GOLD,x,23,4,2)
            block(s,CREAM,x,22,2,2)
        for color,width in ((INK,6),("#a95533",4),(GOLD,2)):
            pg.draw.line(s,color,(18,17),(26,25),width)
        for r,c in ((9,INK),(8,"#d57829"),(7,GOLD),(6,INK),(5,"#227688")):
            pg.draw.circle(s,c,(15,13),r)
        pg.draw.circle(s,"#48c6d1",(14,12),4)
        block(s,"#b8ffff",12,10,4,2)
        block(s,"white",11,12,2,2)
        block(s,CREAM,11,6,6,1)
        block(s,CREAM,25,23,2,2)
    return enlarge(outline(s))


@lru_cache(12)
def house(blink,peck,damage):
    s=pg.Surface((70,63),pg.SRCALPHA)
    # Tábuas, vigas, pregos e sombra sob o beiral.
    block(s,INK,9,26,52,34)
    for i in range(8):
        x=11+6*i
        block(s,("#a9532e","#bf6836")[i%2],x,28,5,29)
        block(s,"#e29248",x,31,1,24)
        block(s,"#91462c",x+3,36+i%3*3,1,6)
    block(s,"#70322c",10,26,50,6)
    for x in (10,55):
        block(s,"#7e3e30",x,29,5,29)
        block(s,"#e78a45",x,31,3,25)
        block(s,"#ffe379",x,32,1,22)
        for y in (34,52):
            block(s,INK,x+1,y,2,2)
    block(s,"#552838",9,56,52,3)
    block(s,"#eb9948",8,55,54,2)
    # Porta em arco com moldura de pinho.
    for r,c in ((15,INK),(14,"#f9bb5d"),(12,"#743430"),(11,"#362031")):
        pg.draw.circle(s,c,(35,43),r)
        block(s,c,35-r,43,2*r,12)
    # Telhas escalonadas e cumeeira.
    poly(s,INK,(2,28),(32,5),(37,5),(67,28),(67,31),(2,31))
    poly(s,"#91213c",(4,28),(34,6),(65,28))
    for j in range(4):
        y=9+j*5
        w=5+j*7
        poly(s,"#dc3941",(35-w,y+4),(32-w,y+6),(38+w,y+6),(35+w,y+4),(29+w,y),(41-w,y))
        block(s,"#ff7951",35-w,y+3,w*2,2)
        for x in range(35-w+3,35+w,8):
            block(s,"#a72839",x,y+2,1,4)
    block(s,"#ffb260",4,28,62,1)
    block(s,"#733034",31,4,8,4)
    block(s,"#ff764a",30,4,10,2)
    # Pequena janela redonda no sótão.
    for r,c in ((7,INK),(6,GOLD),(4,"#633044")):
        pg.draw.circle(s,c,(35,19),r)
    block(s,"#ffb34c",34,15,2,8)
    block(s,"#ffb34c",31,18,8,2)
    for i in range(damage):
        x=(17,50,23)[i]
        pg.draw.lines(s,INK,False,[(x,31),(x+2,36),(x-1,37),(x,42)],2)
    # Josefina inclina a cabeça e pisca no ninho.
    block(s,"#f7bd68",26,46,4,5)
    poly(s,CREAM,(26,42),(32,45),(39,42),(42,52),(29,52))
    pg.draw.ellipse(s,"#fffcde",(28,43,15,10))
    pg.draw.ellipse(s,"#edb65d",(30,45,7,5))
    block(s,"#ffeab0",30,45,6,3)
    x,y=38+peck,41+peck*2
    for dx,dy in ((-3,-6),(0,-7),(3,-6),(3,4)):
        pg.draw.circle(s,"#f44242",(x+dx,y+dy),2)
    pg.draw.circle(s,"#fffce2",(x,y),5)
    block(s,INK,x+1,y-2,2,1 if blink else 3)
    poly(s,"#ff9f21",(x+4,y),(x+7,y+1),(x+4,y+2))
    for i in range(12):
        a=24+2*i
        pg.draw.line(s,("#ffd85e","#c47231")[i%2],(a,51+i%3),(a+3,55),2)
    for j in range(3):
        w=10+3*j
        block(s,"#6a3634",35-w,55+2*j,2*w,2)
        block(s,"#edab61",36-w,55+2*j,2*w-2,1)
    for x in (6,59):
        for dx in (-4,1,6):
            poly(s,"#549b3b",(x,59),(x+dx,50),(x+3,57))
        pg.draw.circle(s,"#ffcf38",(x,49),4)
        pg.draw.circle(s,"#8e4330",(x,49),2)
        block(s,"#ffea7c",x-1,45,2,2)
    return enlarge(outline(s))


@lru_cache(32)
def tag(font,title,color):
    label=font.render(title,True,pg.Color(color))
    w=label.get_width()+24
    s=pg.Surface((w,29),pg.SRCALPHA)
    pg.draw.rect(s,INK,s.get_rect(),border_radius=7)
    pg.draw.rect(s,color,(2,2,w-4,25),1,border_radius=6)
    s.blit(label,label.get_rect(center=(w//2,14)))
    return s


def pickup(g,s,x,page,n,t):
    y=round(g._find_safe_floor_y(x))
    color=MINT if page else LILAC
    name=("DIÁRIO " if page else "PROVA ")+str(n)
    pg.draw.ellipse(s,INK,(x-32,y-9,64,9))
    pg.draw.ellipse(s,color,(x-23,y-7,46,4))
    cy=y-57+round(5*sin(t*4+n))
    icon=keepsake(page)
    s.blit(icon,icon.get_rect(center=(x,cy)))
    for j in range(3):
        a=x+(-42,42,36)[j]
        b=cy+(-16,18,-31)[j]
        r=5+round(3*sin(5*t+j*2))
        poly(s,color,(a-r,b),(a-2,b-2),(a,b-r-2),(a+2,b-2),(a+r,b),(a,b+r+2))
        block(s,"white",a-1,b-1,3,3)
    title=tag(g.font_hud,name,color)
    s.blit(title,title.get_rect(midbottom=(x,y-106)))


def coop(g,s,hp,t):
    x,y=420,round(g._find_safe_floor_y(420))
    sprite=house(t%3.4>3.22,int(t%2.7>2.35),4-hp)
    s.blit(sprite,sprite.get_rect(midbottom=(x,y)))
    title=tag(g.font_hud,f"GALINHEIRO {hp}/4",GOLD)
    s.blit(title,title.get_rect(midbottom=(x,y-204)))
    pg.draw.rect(s,INK,(x-63,y-206,126,15),border_radius=4)
    for j in range(4):
        c=("#89e75f" if hp>2 else "#ff784d") if j<hp else "#654050"
        block(s,c,x-59+j*30,y-203,28,8)
        if j<hp:
            block(s,CREAM,x-58+j*30,y-203,26,2)



@lru_cache(2)
def shrine(color):
    """Pedestal de pedra com uma fenda luminosa sob a gema do selo."""
    s=pg.Surface((26,38),pg.SRCALPHA)
    for x in (4,18):
        block(s,"#51395a",x,9,4,22)
        block(s,"#9877a1",x,10,1,20)
        block(s,color,x+1,13,1,11)
        poly(s,"#a68ab5",(x,13),(x-2,4),(x+5,10),(x+4,14))
        block(s,CREAM,x-1,6,1,3)
    for y,w in ((32,11),(28,9),(25,7)):
        block(s,INK,13-w,y,2*w,5)
        block(s,"#644869",14-w,y,2*w-2,3)
        block(s,"#ba8b91",14-w,y,2*w-2,1)
    for y in (18,22,26):
        poly(s,color,(10,y),(13,y+2),(16,y),(13,y+4))
    return enlarge(outline(s))
