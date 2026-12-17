"""Cenário da campanha. Os desenhos não consomem o gerador de sorte do combate."""
import math
import random
from functools import lru_cache
import pygame as pg
from biomes import shine

# sombra, folha, luz, flor, luz ambiente
COLORS = (
    ((29,65,54),(64,128,66),(154,197,71),(255,174,64),(255,235,150)),
    ((25,54,56),(31,101,83),(89,175,136),(255,135,159),(166,242,225)),
    ((73,39,61),(146,63,59),(216,115,59),(255,205,94),(255,177,116)),
    ((55,28,49),(110,45,55),(176,68,42),(255,152,57),(255,117,65)),
    ((26,26,49),(45,69,76),(71,137,126),(114,250,215),(128,228,212)),
    ((30,20,52),(67,41,91),(118,71,143),(249,159,231),(194,162,255)),
)


def growth(g, stage):
    if g.selected_mode != "CAMPAIGN":
        return 0
    cleared = 3 if g.meta["campaign_clear"] else g.story_menu.limit(g)-3*stage
    return max(0,min(3,cleared))


def cutout(sprite, size):
    # As folhas são opacas. A chave de cor permite pular os trechos vazios.
    surface=pg.transform.scale(sprite,size).convert()
    surface.set_colorkey((0,0,0),pg.RLEACCEL)
    return surface


@lru_cache(32)
def canopy(stage, bloom, flip):
    """Silhueta em três tons, com ramos e cachos em primeiro plano."""
    dark,mid,light,petal,_ = COLORS[stage]
    rng = random.Random(75+stage+flip*28)
    s = pg.Surface((142,124),pg.SRCALPHA)
    for x in range(6,126,11):
        y = int(15+(.008*(114-x)**2)*.44)+rng.randrange(12)
        pg.draw.line(s,dark,(0,24),(x,y),4)
        for _ in range(10):
            a,b = x+rng.randrange(-11,11),y+rng.randrange(-12,7)
            size = rng.randrange(4,12)
            for j,col in enumerate((dark,mid,light)):
                pg.draw.circle(s,col,(a,b-j*2),max(1,size-j*j*2))
        if rng.random()<.64:
            for k in range(rng.randrange(4,10)):
                u,v = int(x+3*math.sin(k*.6)),y+4*k
                s.fill(dark,(u,v,1,6))
                d = (-1)**k
                pg.draw.polygon(s,mid,[(u,v),(u+4*d,v+1),(u+6*d,v+5),(u+d,v+3)])
                if k%3<bloom:
                    s.fill(petal,(u+4*d,v+3,3,3))
                    s.fill((255,237,174),(u+4*d,v+3,2,1))
    pg.draw.polygon(s,dark,[(0,0),(140,0),(119,19),(72,24),(30,47),(0,86)])
    return cutout(pg.transform.flip(s,flip,False),(568,496))


@lru_cache(24)
def bank(stage,bloom):
    dark,mid,light,flower,_ = COLORS[stage]
    s = pg.Surface((524,98),pg.SRCALPHA)
    rng = random.Random(801+stage)
    for x in range(0,524,3):
        h=rng.randrange(4,16)+int(8*math.sin(x*.053))
        for i,c in enumerate((dark,mid,light)):
            a=96-h+i*3
            pg.draw.polygon(s,c,[(x-5,98),(x-4,a),(x,a+4),(x+4,a-4),(x+2,98)])
        if x%12==0:
            y=78-rng.randrange(11)
            s.fill(mid,(x,y,1,20))
            if (x//12)%3<bloom:
                for u,v in ((2,0),(-2,0),(0,-2),(0,2)):
                    s.fill(flower,(x+u-1,y+v-1,3,3))
                s.fill((255,248,169),(x-1,y-1,3,3))
            else:
                s.fill(light,(x-1,y,3,4))
    return cutout(s.subsurface((0,60,524,38)),(2096,152))


@lru_cache(12)
def haze(stage,far):
    s = pg.Surface((540,110),pg.SRCALPHA)
    rng = random.Random(20+stage+far)
    for j in range(45):
        x=rng.randrange(540)
        h=rng.randrange(4,19)
        pg.draw.ellipse(s,(*COLORS[stage][4],rng.randrange(10,27)),(x-50,68-h+rng.randrange(23),100,h*2))
    if far and stage in (0,1,2,4):
        for x in (90,121,319,394):
            for i in range(10):
                y=i*11
                a=x-y//2
                pg.draw.polygon(s,(*COLORS[stage][4],26-i*2),[(a,y),(a+14+i,y),(a+9+i,y+11),(a-5,y+11)])
    # Luz aditiva pré-calculada. A névoa baixa só ocupa a faixa do horizonte.
    light=pg.Surface(s.get_size())
    light.blit(s,(0,0))
    if far:
        return pg.transform.scale(light,(2160,660))
    return pg.transform.scale(light.subsurface((0,44,540,66)),(2160,252))


def wildlife(s,t,stage,level,offset,wind):
    dark,mid,light,flower,glow=COLORS[stage]
    # Pequenas folhas articuladas em torno da raiz.
    for i in range(33):
        x=(i*247+64)%2000-40+offset
        h=44+(31*i)%84
        dx=int(wind*h*.16+9*math.sin(t*2+x*.01))
        y=991-h
        pg.draw.lines(s,dark,False,[(x,992),(x+dx//3,y+h//2),(x+dx,y)],4)
        for j in (-1,1):
            a,b=x+dx,y+(j+1)*12
            pg.draw.polygon(s,mid,[(a,b+20),(a+24*j,b+10),(a+38*j,b-13),(a+13*j,b-6)])
            pg.draw.line(s,light,(a,b+18),(a+27*j,b-4),3)
        if level>i%3:
            for j in range(5):
                angle=j*math.tau/5
                pg.draw.circle(s,flower,(x+dx+round(10*math.cos(angle)),y-5+round(10*math.sin(angle))),8)
            pg.draw.circle(s,(255,241,162),(x+dx,y-5),7)
    # Coelho de orelhas móveis. A toca fica na camada distante.
    a=(1100 if stage%2 else 799)+offset
    b=874-int(8*max(0,math.sin(t*3))**8)
    fur=(224,185,135) if stage<4 else (162,151,195)
    for x,y,w,h in ((-32,-20,36,24),(-11,-35,28,32),(-40,-15,10,10),(-16,-55,9,21),(0,-60,8,26)):
        s.fill(dark,(a+x-3,b+y-3,w+6,h+6))
        s.fill(fur,(a+x,b+y,w,h))
    s.fill((252,164,132),(a+2,b-56,4,17))
    s.fill(dark,(a+7,b-28,5,6 if t%4>.15 else 2))
    s.fill((255,221,189),(a+13,b-18,8,5))
    for i in range(2+level):
        x=round(198+(i*401+58*t)%1530)
        y=round(760+53*math.sin(i+1.6*t)+40*math.cos(i*4+.73*t))
        w=4+round(10*abs(math.cos(10*t+i)))
        for d in (-1,1):
            u=x if d>0 else x-w
            s.fill(flower,(u,y-10,w,12))
            s.fill(light,(u,y+3,w,7))
            s.fill(glow,(u,y-10,w,3))
        s.fill(dark,(x-2,y-5,5,15))


@lru_cache(1)
def lightning():
    bolt=pg.Surface((460,500),pg.SRCALPHA)
    for points in ([(341,0),(241,131),(267,134),(176,211),(209,212),(62,391),(100,378),(0,490)],
                   [(250,151),(292,202),(284,213),(378,284)],[(168,264),(102,266),(60,309)]):
        pg.draw.lines(bolt,(151,191,250,90),False,points,15)
        pg.draw.lines(bolt,(220,245,255),False,points,4)
    return bolt


def paint(g,s,stage,origin):
    t = g.ambient_life.t if g.settings.get("animations_enabled",True) else 0.
    particles = g.settings.get("particles_enabled",True)
    level=growth(g,stage)
    view=g.walkway.camera_x+960 if g.walkway else g.player_x
    ratio=max(-1,min(1,(view-origin-960)/960))
    gust=math.sin(t*.84)+.42*math.sin(t*2.3)
    near=round(-ratio*74)
    wet=stage in (0,1,5)
    storm=(.5+.5*math.sin(t*.31+stage)) if wet else 0
    if stage==0:
        storm=max(0,storm*2-1) if g.campaign_wave>=3 else 0
    if level==3:
        storm*=.42
    # O céu escurece aos poucos. A luz da tempestade fica atrás dos atores.
    if storm>.03:
        s.fill((round(35*storm),round(27*storm),round(13*storm)),special_flags=pg.BLEND_RGB_SUB)
    if particles:
        s.blit(haze(stage,True),(-120-round(18*ratio+36*math.sin(.19*t)),70),special_flags=pg.BLEND_RGB_ADD)
        s.blit(haze(stage,False),(-120-round(42*ratio+68*math.cos(.24*t)),686),special_flags=pg.BLEND_RGB_ADD)
        phase=(t+stage*2)%7
        if storm>.58 and phase<.95:
            strength=math.sin(math.pi*phase/.95)**2
            shine(s,1270,250,(180,208,255),440,.78*strength)
            bolt=lightning()
            bolt.set_alpha(round(176*strength))
            s.blit(bolt,(975,0))
        if wet and storm>.12:
            for i in range(int(115*storm)):
                y=int((t*(510+i%9*31)+i*137)%890)+85
                x=int((i*421+t*55-y*(.15+.09*gust))%1930)
                pg.draw.line(s,(158,184,195),(x,y),(x-5,y+16+i%13),2)
    for side in (0,1):
        edge=1920-568 if side else 0
        s.blit(canopy(stage,level,side),(edge+near+round(7*gust)+(83 if side else -83),24))
    wildlife(s,t,stage,level,near,gust)
    s.blit(bank(stage,level),(-88+near,852))
