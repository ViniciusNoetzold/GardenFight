"""Cenários e habitantes do Pomar. O fundo usa pixels de 4 unidades do mundo."""
from functools import lru_cache
import math
import random
import pygame as pg
from bosses import _make_white_flash
from pixel_art import _render_pixel_grid

INK = "#19152e"
LIGHT = "#fff2b1"
MINT = "#72f6dc"
GOLD = "#ffc35c"
PEACH = "#ff7f66"
PALETTES = (
    ("#302055","#cd496d","#ffaf63","#693054","#392440","#291c39","#a63250","#e04a48","#ff8c47"),
    ("#091437","#22518d","#58ddc5","#255278","#133655","#0b1d37","#0f535d","#187a74","#45b890"),
    ("#42255e","#b56292","#ffce98","#774575","#492855","#271b40","#8f3463","#d45386","#ff9e9c"),
)


def grad(a,b,k):
    return tuple(round(x+(y-x)*k) for x,y in zip(pg.Color(a)[:3],pg.Color(b)[:3]))


def branch(s,rng,x,y,h,pal):
    dark,mid,hi = pal[-3:]
    pts=[(x,y),(x-5,y-h//3),(x+3,y-2*h//3),(x-2,y-h)]
    for d,c in [(15,INK),(10,"#50263f"),(4,"#85404a")]:
        pg.draw.lines(s,c,False,[(a-d//4,b) for a,b in pts],d)
    for d in (-1,1):
        pg.draw.lines(s,INK,False,[(x,y-30),(x+22*d,y-45),(x+35*d,y-h+4)],7)
        pg.draw.line(s,INK,(x,y-10),(x+19*d,y),5)
    for dx,dy,r in [(-31,4,22),(29,6,25),(0,-8,32),(-18,-20,19),(18,-17,19)]:
        a,b=x+dx,y-h+dy
        for i in range(18):
            u,v = rng.randrange(-r,r),rng.randrange(-r,r)
            if u*u+v*v>r*r:
                continue
            rr=rng.randint(9,16)
            for oy,c in [(3,INK),(0,dark),(-4,mid)]:
                pg.draw.circle(s,c,(a+u,b+v+oy),rr)
            pg.draw.ellipse(s,hi,(a+u-rr+2,b+v-rr-4,rr+3,5))
    for i in range(66):
        a=x+rng.randint(-48,48)
        b=y-h+rng.randint(-27,19)
        if s.get_rect().collidepoint(a,b) and s.get_at((a,b)) in [pg.Color(c) for c in (dark,mid,hi)]:
            if i%3:
                s.fill(hi,(a,b,3,2))
            else:
                pg.draw.circle(s,INK,(a,b+1),4)
                pg.draw.circle(s,PEACH,(a,b),3)
                s.fill(LIGHT,(a-2,b-2,2,2))
                s.fill(MINT,(a,b-4,3,1))


@lru_cache(3)
def background(n):
    p=PALETTES[n]
    rng=random.Random(1983+n)
    s=pg.Surface((480,270))
    for y in range(270):
        k=min(1,(y//4)*4/172)
        s.fill(grad(p[0],p[1],k*2) if k<.5 else grad(p[1],p[2],k*2-1),(0,y,480,1))
    for _ in range(125):
        x,y=rng.randrange(480),rng.randrange(23,125)
        s.fill(LIGHT,(x,y,1,1))
        if rng.random()<.08:
            s.fill(LIGHT,(x-1,y,3,1)); s.fill(LIGHT,(x,y-2,1,5))
    x,y=[(300,100),(172,72),(240,100)][n]
    for r in range(62,29,-4):
        pg.draw.circle(s,grad(p[1],p[2],(64-r)/37),(x,y),r)
    pg.draw.circle(s,LIGHT,(x,y),29)
    if n==1:
        pg.draw.circle(s,p[1],(x-11,y-7),24)
    for _ in range(26):
        a,b=rng.randrange(480),rng.randrange(68,152)
        s.fill(grad(p[1],p[2],.55),(a,b,rng.randrange(9,57),1))
    for j in range(3):
        c=grad(p[3],p[2],.43-j*.19)
        for a in range(480):
            b=round(146+19*j+15*math.sin(a/43+j*3)+7*math.sin(a/17+j))
            s.fill(c,(a,b,1,103))
            if not a%5:
                h=rng.randint(3,15)
                pg.draw.polygon(s,c,[(a-5,b+4),(a,b-h),(a+5,b+4)])
    if n==0:
        # Casinha do rádio, varal e linhas de macieiras.
        s.fill(p[4],(74,152,78,56))
        s.fill(INK,(129,122,9,22))
        pg.draw.polygon(s,INK,[(64,155),(112,117),(164,155)])
        for i in range(4):
            pg.draw.line(s,"#ae4253",(74+i*9,150-i*7),(148-i*9,150-i*7),2)
        for a in (82,102,124):
            s.fill(INK,(a,161,16,23)); s.fill(GOLD,(a+2,163,12,18))
            s.fill(INK,(a+7,163,2,20));s.fill(INK,(a,170,16,2))
        for i in range(6):
            for d in (-1,1):
                a=233+d*(55+i*27)
                b=193+i*5
                s.fill(p[4],(a-2,b-30,5,36))
                pg.draw.circle(s,p[4],(a,b-30),13+i*2)
                pg.draw.circle(s,p[6],(a-3,b-35),11+i*2)
        for a in range(480):
            b=round(78+abs(math.sin(math.pi*a/240))*39)
            s.fill(INK,(a,b,1,1))
            if a%24==0:
                s.fill(INK,(a,b,1,5));s.fill("#f57248",(a-3,b+4,7,8));s.fill(LIGHT,(a-2,b+5,5,5))
    if n==1:
        for a in range(-20,490,80):
            s.fill(p[4],(a,134,12,78))
            for r in range(3):
                pg.draw.arc(s,p[4],(a+5,133+r*4,82,87),0,math.pi,7)
        s.fill(p[4],(0,129,480,13));s.fill(MINT,(0,129,480,2))
        for a in (102,328):
            s.fill(p[7],(a,132,17,85))
            for dx in (1,4,12):
                s.fill(p[8],(a+dx,132,2,84))
        s.fill("#133656",(0,205,480,43))
        for _ in range(168):
            a,b=rng.randrange(480),rng.randrange(205,244)
            s.fill(rng.choice(p[6:]),(a,b,rng.randrange(2,19),1))
    if n==2:
        for r in (96,138,173):
            pg.draw.arc(s,p[4],(240-r,39,r*2,301),0,math.pi,3)
        for a in (68,102,144,335,377,412):
            s.fill(p[4],(a,180,3,60))
        for b in (112,155,190):
            s.fill(p[4],(68,b,345,2))
        for a in range(78,410,15):
            s.fill(p[4],(a,112,1,(a*13)%37))
            pg.draw.circle(s,GOLD,(a,112+(a*13)%37),2)
        for i in range(3):
            s.fill(p[4],(154-i*17,211+i*7,172+i*34,8))
            s.fill(p[7],(154-i*17,211+i*7,172+i*34,2))
    for d in (-1,1):
        a=240+d*191
        branch(s,rng,a,238,106+12*n,p)
        branch(s,rng,240+d*244,203,143,p)
    for a in range(0,480,4):
        b=rng.randint(225,243)
        pg.draw.circle(s,p[5],(a,b),rng.randint(7,13))
        s.fill(p[8],(a,b-5,2,3))
    s.fill(p[5],(0,237,480,34))
    return pg.transform.scale(s,(1920,1080))


def paint(g,s,n):
    s.blit(background(n),(0,0))
    t=g.quest.time if g.settings.get("animations_enabled", True) else 0
    if n==1:
        for i in range(12):
            a=t*.43+math.tau*i/12
            x,y=1280+int(190*math.cos(a)),655+int(190*math.sin(a))
            pg.draw.line(s,INK,(1280,655),(x,y),11)
            pg.draw.rect(s,"#ad674b",(x-14,y-14,28,28))
        for r,c in [(190,INK),(174,"#a35743"),(42,INK),(25,GOLD)]:
            pg.draw.circle(s,c,(1280,655),r,11)
    if g.settings.get("particles_enabled",True):
        for i in range(25):
            x=int((i*177+47*math.sin(i+t)+t*(22 if n!=1 else -12))%1920)
            y=int(118+(i*97+t*(48 if n==2 else 11)+25*math.sin(i+t*1.6))%804)
            s.fill((LIGHT,MINT,"#ffb1ca")[n],(x,y,8 if n==2 else 5,4))


def guardian(frame):
    s=pg.Surface((44,42),pg.SRCALPHA)
    for d in (-1,1):
        for i in range(3):
            x=22+d*(8+i*5)
            y=20+i*4+frame
            pg.draw.line(s,INK,(22,17),(x,y),5)
            pg.draw.circle(s,"#9d5452",(x,y),2)
            pg.draw.line(s,INK,(x,y),(x-d*2,y+6),3)
        for x,y in [(10,11),(16,6),(7,16)]:
            a=22+d*x
            for j,c in enumerate([INK,"#8d2948","#e94a52","#ff9965"]):
                pg.draw.circle(s,c,(a,y-j),6-j)
            s.fill(LIGHT,(a-2,y-5,2,2))
    for r,c in [(15,INK),(13,"#88474c"),(11,GOLD),(9,INK),(7,"#27405c")]:
        pg.draw.circle(s,c,(22,21),r)
    for i in range(12):
        a=math.tau*i/12
        s.fill(INK,(21+round(11*math.cos(a)),20+round(11*math.sin(a)),2,2))
    for x in (17,24):
        s.fill(MINT,(x,19,3,4 if frame==0 else 2))
    s.fill(GOLD,(21,25,2,1))
    s.fill(INK,(20,34,4,5))
    pg.draw.circle(s,GOLD,(22,38-frame),3)
    return pg.transform.scale(s,(264,252))


def boss(base):
    frames=[guardian(i) for i in range(2)]
    return dict(base,id="orchard",pattern="orchard",name="SENTINELA DO POMAR",map_name="O Pomar Esquecido",
                frames=frames,flash_frames=[_make_white_flash(f) for f in frames],accent=(255,164,90),
                hp=620,speed=134,reward=3000,attack_interval=1.85)


GRIDS = [
["...gg...g...","....gg.#....","..#####gg...","##rwwrrr##..","#rwwrrrro#..","#rr####rr#..","#ro#cc#ro#..",".#oo##oo#...","..######....","..#....#...."],
["wcc......ccw","cwwc.##.cwwc",".ccccggcccc.",".bb#gwwg#bb.","..#g####g#..","..#gc##cg#..","...#gggg#...","....#bb#....",".....##.....","............"],
[".g...##...g.","..g.#yy#.g..","####ywwy####","byy#yyyy#yyb",".bb######bb.",".#o#c##c#o#.","..##oooo##..","...#yyyy#...","..#..##..#..",".y........y."]]


@lru_cache(None)
def critter(i):
    return _render_pixel_grid(GRIDS[i],dict(zip("#grwocby",(INK,"#76cb61","#f84851",LIGHT,"#a13e39",MINT,"#44659b",GOLD))),6)


@lru_cache(2)
def hideout(tunnel):
    s=pg.Surface((320,108))
    rng=random.Random(7)
    s.fill("#152437" if tunnel else "#371c31")
    for j in range(11):
        y=10*j
        for i in range(-1,12):
            x=32*i+16*(j%2)
            color=rng.choice(("#21465a","#275066","#1c3a4d") if tunnel else ("#753b38","#653039","#82403a"))
            s.fill(color,(x,y,31,9))
            s.fill(INK,(x+2,y+5,2,1))
    if tunnel:
        for x in (22,160,298):
            for r,c in ((42,INK),(37,"#427181"),(33,INK)):
                pg.draw.circle(s,c,(x,60),r)
                s.fill(c,(x-r,60,2*r,46))
            for d in (-18,-6,6,18):
                s.fill("#265065",(x+d,29,3,74))
        for x in (63,247):
            s.fill("#936046",(x,0,11,100))
            s.fill("#dd9052",(x+2,0,3,100))
            for y in (8,50,85):
                s.fill("#482635",(x-2,y,15,6))
        for x in range(0,320,4):
            s.fill("#279792",(x,96+round(2*math.sin(x)),4,8))
    else:
        for a in (-2,158,317):
            for d in (-1,1):
                pg.draw.line(s,INK,(a,-4),(a+d*100,57),9)
                pg.draw.line(s,"#aa5340",(a,-4),(a+d*100,57),3)
        for r,c in ((29,INK),(25,"#c7734a"),(22,"#864568")):
            pg.draw.circle(s,c,(160,43),r)
        pg.draw.circle(s,GOLD,(169,39),10)
        s.fill(INK,(158,20,4,45));s.fill(INK,(138,42,44,3))
        for x in (2,256):
            s.fill(INK,(x,73,62,9))
            for j in range(3):
                a=x+4+j*19
                s.fill("#c47644",(a,54,14,19))
                s.fill(GOLD,(a,59,14,8))
                s.fill(INK,(a-1,53,16,3))
                for k in range(j+1):
                    s.fill(INK,(a+2+4*k,61,2,4))
    for y in range(101,108):
        s.fill(INK,(0,y,320,1))
    return pg.transform.scale(s,(1280,432))


def floor(s,platforms,n,debug):
    wood=(("#643440","#b45a42","#faac5d"),("#153044","#326073","#55bea7"),("#442241","#954666","#f8928c"))[n]
    for platform in platforms:
        r=platform.rect
        s.fill(INK,r)
        for y in range(r.y+8,r.bottom,36):
            for x in range(r.x+3,r.right-5,96):
                w=min(91,r.right-x-3)
                h=min(31,r.bottom-y)
                s.fill(wood[0],(x,y,w,h))
                s.fill(wood[1],(x,y,w,4))
                if h>16:
                    s.fill(INK,(x+5,y+10,5,5))
                    s.fill(wood[1],(x+16,y+12,w//2,3))
        s.fill(wood[2],(r.x,r.y,r.w,6))
        for x in range(r.x+9,r.right-12,47):
            s.fill(wood[2],(x,r.y+5,6,6))
        if debug:
            pg.draw.rect(s,MINT,r,2)


@lru_cache(1)
def young_seven():
    return _render_pixel_grid([
        ".......y........",".......#........","..###########...",
        ".#bbbbbbbbbbb#..",".#wcccccccccb#..",".#b#########b#..",
        ".#b#cc###cc#b#..",".#b#cc###cc#b#..",".#b#########b#..",
        "..##bbbbbbb##...","....#######.....",".###bbyyybb###..",
        "#bc#bb##ybb#cb#.","#bb#bby#ybb#bb#.","..##bby#bbb##...",
        "....#######.....","....#bb##bb#....","...#ccc##ccc#...","...####..####..."],
        dict(zip("#ybcw",(INK,GOLD,"#38788a",MINT,LIGHT))),6)
