"""A manhã da última cena, na cozinha de Zu."""
import math
from functools import lru_cache
import pygame as pg


@lru_cache(1)
def room():
    s=pg.Surface((320,106))
    ink="#402335"
    def block(color,x,y,w,h):
        s.fill(color,(x,y,w,h))
    s.fill("#c47d58")
    for y in range(0,91,10):
        block("#a8614b",0,y,320,1)
        block("#df9965",0,y+1,320,1)
        for x in range(15+y%20*4,320,88):
            block("#a8614b",x,y,1,11)
    # Janela da horta ao amanhecer.
    block(ink,120,5,80,59)
    block("#854441",122,7,76,55)
    for j,c in enumerate(("#92bfc5","#b6d4c5","#ffdda0","#ffd08a")):
        block(c,125,10+j*12,70,13)
    pg.draw.circle(s,"#fff2be",(174,35),10)
    for x in range(125,195):
        y=round(46+4*math.sin(x*.11))
        block("#95a36a",x,y,1,59-y)
        block("#687b57",x,53+round(2*math.sin(x*.19)),1,6)
    block("#8a5045",158,10,4,49)
    block("#8a5045",125,32,70,3)
    for d,x in ((1,120),(-1,200)):
        for i in range(4):
            a=x+i*d*4
            pg.draw.polygon(s,("#a64447","#cd5b49")[i%2],
                            [(a,6),(a+5*d,6),(x+6*d,40),(x+8*d,60),(x,60)])
    block("#65313c",115,62,90,4)
    block("#ffbb75",115,62,90,1)
    for x in (0,246):
        block(ink,x,20,74,5)
        block("#f7af66",x,20,74,1)
        for i,c in enumerate(("#e9c88d","#71a4a0","#a6a762")):
            u=x+9+21*i
            block(ink,u,9,12,11)
            block(c,u+1,10,10,9)
            block("#fff0c4",u+2,12,6,4)
            block(ink,u-1,7,14,3)
    block("#5c3340",0,81,320,25)
    for y in range(84,106,7):
        block("#94534a",0,y,320,5)
        block("#b46d52",0,y,320,1)
    for x in (0,244):
        block(ink,x,58,76,36)
        block("#92443c",x+2,62,72,30)
        block("#f8ad66",x,58,76,2)
        for i in (4,39):
            block("#b66345",x+i,64,32,25)
            block("#663441",x+i+12,68,8,3)
    # Bule esmaltado e canecas.
    pg.draw.circle(s,ink,(269,47),9,3)
    pg.draw.polygon(s,ink,[(278,42),(295,42),(300,38),(302,39),(295,56),(293,58),(275,58)])
    block("#548a88",276,43,17,13)
    block("#a9d6b3",278,44,3,10)
    block(ink,275,39,19,4)
    block(ink,282,36,5,4)
    for x in (18,37,56):
        pg.draw.circle(s,ink,(x+10,52),4,2)
        block(ink,x,47,11,11)
        block("#f6d199",x+1,49,9,7)
        block("#a53d3f",x+1,51,9,2)
    return pg.transform.scale(s,(1280,424))


def draw(g,t):
    g.screen.blit(room(),(0,0))
    if g.scene_key=="signal":
        g.screen.fill((95,88,150),(0,0,1280,424),special_flags=pg.BLEND_RGB_MULT)
        # O vaso fica no peitoril. O sinal reaparece antes da inicialização do Sete.
        g.screen.fill("#201533",(500,40,280,196))
        for i in range(14):
            g.screen.fill("#d6c1ef",(504+(i*65)%264,47+(i*31)%148,4,4))
        for rect in ((632,40,16,196),(500,128,280,12)):
            g.screen.fill("#532d49",rect)
        g.screen.fill("#863e50",(536,210,72,38))
        g.screen.fill("#d47558",(528,201,88,15))
        k=min(1,t*1.7) if g.scene_line==0 and g.settings.get("animations_enabled",True) else 1
        height=round(39*k)
        g.screen.fill("#9d66db",(568,201-height,9,height))
        if height>5:
            for d in (-1,1):
                for j in range(3):
                    g.screen.fill("#cb81ff" if int(t*5)%3 else "#9449ec",
                                  (568+d*(8+j*9),202-height-j*6,10,12))
        return
    for i in range(3):
        for j in range(6):
            phase=(t*.58+i*.32+j*.024)%1
            x=1136+i*13+round(7*math.sin(phase*9+i))
            g.screen.fill("#f8d6a3",(x,142-round(phase*42),4,4))
