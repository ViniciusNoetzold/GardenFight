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


# Paleta de cada horizonte: plano médio, sombra, recorte de luz, detalhe.
RIDGES = (
    ("#6e9e67","#46764e","#88af62","#ecbd63"),
    ("#39786e","#244d50","#4e9072","#8db995"),
    ("#95545a","#663b50","#ac6260","#de855e"),
    ("#853845","#442636","#763647","#ee7842"),
    ("#443b54","#272539","#435264","#62c1be"),
    ("#473673","#241e45","#443263","#bd91c6"),
    ("#261c3e","#130f28","#38264c","#9367ba"),
    ("#59304f","#2d1b3d","#663653","#db9573"),
)


@lru_cache(16)
def ridge(stage, near):
    """Faixas periódicas. O último degrau fecha o ciclo sem emenda na câmera."""
    mid, dark, light, detail = RIDGES[stage]
    w = 240 if near else 480
    s = pg.Surface((w, 62),pg.SRCALPHA)
    def height(x):
        a = math.tau*x/w
        return round(40+3*math.sin(a*2)+2*math.cos(3*a) if near else
                     21+6*math.sin(a*2+stage)+3*math.cos(a*5))
    for x in range(0,w,2):
        y = height(x)
        s.fill(dark if near else mid,(x,y,2,62-y))
        if stage==3 and not near:
            s.fill(detail,(x,33+round(2*math.sin(x*.07)),2,4))
        if near:
            s.fill(light,(x,y,2,1))
    if near:
        # Somente pequenos grupos de textura, sem detalhes atrás das placas.
        for x in (13,21,27,137,149,188):
            y=height(x)
            if stage in (0,1,5,7):
                pg.draw.polygon(s,dark,[(x-3,y+1),(x-5,y-4),(x,y-1),(x+2,y-6),(x+3,y+2)])
            else:
                s.fill(light,(x,y+3,5,1))
    else:
        if stage==0:
            # Sulcos convergentes na lavoura, abaixo do moinho.
            for x in (39,66,93,318,346,374):
                pg.draw.line(s,light,(x,height(x)+1),(x+(x-223)//5,51),2)
        elif stage==1:
            for x in (16,34,91,307,324,432):
                y=height(x)
                pg.draw.line(s,mid,(x,y),(x,y-15),3)
                for dx in (-5,5,0):
                    pg.draw.circle(s,mid,(x+dx,y-16-5*(dx==0)),7)
        elif stage==2:
            for x,h in ((60,10),(74,16),(392,12)):
                y=height(x)
                s.fill(mid,(x,y-h,19,h+7))
                s.fill(mid,(x-2,y-h,23,2))
                s.fill(detail,(x+5,y-h+4,3,3))
        elif stage==3:
            for x in (33,42,166,172,185,392):
                y=height(x)-8
                s.fill(mid,(x,y,8,15))
                s.fill(light,(x,y,8,2))
        elif stage==4:
            for x,h in ((41,13),(49,21),(58,8),(353,11),(360,18)):
                y=height(x)+4
                pg.draw.polygon(s,light,[(x-5,y),(x-4,y-h),(x,y-h-5),(x+5,y-h),(x+5,y)])
                pg.draw.polygon(s,detail,[(x-4,y-h),(x,y-h-5),(x,y-2)])
        elif stage==5:
            for x in (53,337):
                y=height(x)
                pg.draw.arc(s,mid,(x,y-19,44,40),0,math.pi,5)
                for u in (x,x+39):
                    s.fill(mid,(u,y-4,5,16))
                    s.fill(light,(u-1,y-4,7,2))
        elif stage==6:
            for x in (46,82,291,354,370):
                y=height(x)
                s.fill(mid,(x,y-10,8,17))
                s.fill(detail,(x,y-10,8,1))
    return cutout(s,(w*4,248))


def depth(s,stage,scroll):
    # A linha de jogo em y=996 permanece fixa. A câmera move só a paisagem.
    for near, rate in ((False,.5),(True,.75)):
        strip = ridge(stage,near)
        width = strip.get_width()
        start = -(round(scroll*rate)%width)
        for x in range(start,1920,width):
            s.blit(strip,(x,748))
    s.fill(RIDGES[stage][2],(0,992,1920,4))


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
    if stage not in (0,1,5):
        return
    for i in range(1+level//2):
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
    scroll = origin if g.walkway else (g.player_x-960)*.08
    ratio = math.sin(scroll*math.tau/3840)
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
    depth(s,stage,scroll)
    if stage in (0,1,5):
        for side in ((0,1) if stage==1 else (0,)):
            edge=1920-568 if side else 0
            inset=226 if stage==1 else 340
            s.blit(canopy(stage,level,side),(edge+near+round(5*gust)+(inset if side else -inset),-38))
    if particles:
        wildlife(s,t,stage,level,near,gust)
