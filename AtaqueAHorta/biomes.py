"""Paisagens em pixels da campanha. A arte fixa é incorporada aos próprios mapas."""
import math
import random
from functools import lru_cache

import pygame

W, H = 480, 270


def decorate(maps):
    for i, surface in enumerate(maps):
        layer = pygame.Surface((W,H), pygame.SRCALPHA)
        rng = random.Random(406+i)
        (farm, glasshouse, frontier, caldera, roots, palace)[i](layer,rng)
        surface.blit(pygame.transform.scale(layer,surface.get_size()),(0,0))
        # Perspectiva atmosférica aplicada uma vez, antes das luzes e dos atores.
        mist = ((164,209,194),(133,207,187),(244,155,119),
                (177,86,79),(88,103,119),(93,74,142))[i]
        veil = pygame.Surface((1,H),pygame.SRCALPHA)
        for y in range(H):
            alpha = min(88,max(0,y-104))
            veil.set_at((0,y),(*mist,alpha))
        surface.blit(pygame.transform.scale(veil,surface.get_size()),(0,0))


def rect(s,c,x,y,w,h):
    pygame.draw.rect(s,c,(x,y,w,h))


def foliage(s,r,x,y,size,palette):
    dark,mid,light = palette
    for dx,dy in ((0,0),(-.56,.12),(.59,.07),(0,-.35)):
        xx,yy = x+round(dx*size),y+round(dy*size)
        a = r.randint(size*5//10,size*8//10)
        pygame.draw.circle(s,dark,(xx,yy),a)
        pygame.draw.circle(s,mid,(xx,yy-a//4),a*4//5)
        pygame.draw.circle(s,light,(xx-a//4,yy-a//2),a//2)
        for _ in range(6):
            rect(s,light,xx+r.randint(-a,a),yy+r.randint(-a,0),3,2)


def farm(s,r):
    for x in (114,353):
        y = 173+r.randrange(9)
        rect(s,(101,71,48),x-3,y,6,208-y)
        rect(s,(164,105,55),x-2,y,2,208-y)
        foliage(s,r,x,y,14 if x==114 else 19,((26,96,65),(43,140,69),(102,189,68)))
        for _ in range(8):
            a,b = x+r.randint(-15,15),y+r.randint(-9,7)
            rect(s,(178,56,42),a,b,3,3)
            rect(s,(255,154,65),a,b,2,1)
    for x in (162,):
        for n in range(7):
            a,b = x+n*7,205+r.randrange(5)
            rect(s,(234,197,130),a,b-7,2,10)
            rect(s,(199,151,86),a,b-6,1,10)
        rect(s,(245,215,146),x,204,44,2)
    for x in (22,31,40,304,313,322,330):
        y = r.randint(188,212)
        rect(s,(45,111,47),x,y,2,216-y)
        pygame.draw.line(s,(101,166,43),(x,y+8),(x-4,y+4),2)
        pygame.draw.circle(s,(249,189,47),(x,y),4)
        pygame.draw.circle(s,(129,73,32),(x,y),2)


def glasshouse(s,r):
    for x in (9,38,73,103,132,293,323,349,432,466):
        y = r.randrange(153,196)
        rect(s,(49,135,107),x,y,4,204-y)
        foliage(s,r,x,y,17,((42,125,97),(56,149,110),(85,175,126)))
    for x in range(0,W,40):
        pygame.draw.lines(s,(54,122,108),False,[(x-20,76),(x-17,62),(x-9,52),(x,49),
                                                  (x+9,52),(x+17,62),(x+20,76)],2)
    rect(s,(56,120,109),0,41,W,4)
    rect(s,(154,218,170),0,41,W,1)
    for x in (6,19,35,49,77,102,179,203,344,390,407,441,459,474):
        n = r.randrange(4,14) if 90<x<390 else r.randrange(9,26)
        for j in range(n):
            a,b = x+int(math.sin(j*.49)*3),26+j*4
            rect(s,(36,99,68),a,b,2,5)
            d = (-1)**j
            pygame.draw.polygon(s,(68,145,76) if d==1 else (91,169,83),
                                [(a,b),(a+d*6,b+1),(a+d*5,b+6),(a,b+3)])
        if x%36==0:
            rect(s,(222,131,165),a-1,b+4,4,5)
    for x in (9,53,422,473):
        for dx in range(-30,31,10):
            y = r.randint(123,175)
            pygame.draw.polygon(s,(21,98,82),[(x,216),(x+dx-10,y+17),(x+dx,y),(x+dx+10,y+24)])
            pygame.draw.line(s,(68,157,97),(x,216),(x+dx,y+4),2)
        foliage(s,r,x,199,23,((20,85,72),(25,114,83),(62,154,76)))


def frontier(s,r):
    for x,y,w in [(0,148,38),(30,160,38),(135,173,23),(361,162,32),(425,145,39),(458,137,23)]:
        for i,c in enumerate(((186,87,76),(156,66,75),(124,56,74))):
            u = x+i*2
            pygame.draw.polygon(s,c,[(u-21,197),(u,y+10*i),(u+w,y+10*i),(u+w+14,197)])
            rect(s,(228,133,78),u,y+10*i,w,2)
    for x,h in ((70,43),(93,27),(397,50)):
        col=(74,40,65)
        rect(s,col,x,198-h,6,h+10)
        for d in (-1,1):
            y=198-h//2+d*5
            rect(s,col,x+3+d*10,y-12,4,14)
            pygame.draw.line(s,col,(x+2,y),(x+4+d*10,y),4)
    for x in (20,104,375,450):
        rect(s,(70,38,55),x-1,139,3,66)
        rect(s,(70,38,55),x-8,143,17,2)
    for a,b in ((20,104),(375,450)):
        for x in range(a,b):
            rect(s,(78,42,65),x,144+round(10*math.sin(math.pi*(x-a)/(b-a))),1,1)
    for x in range(0,W,5):
        rect(s,(65,35,59),x,201+r.randrange(9),6,8)


def caldera(s,r):
    for x,y in ((77,154),(240,145),(403,151)):
        for direction in (-1,1):
            for n in range(2):
                pts = [(x,y)]
                for j in range(1,9):
                    pts.append((x+direction*(n+1)*j*2+r.randrange(-3,4),y+j*7))
                pygame.draw.lines(s,(103,36,44),False,pts,3)
                if n<2:
                    pygame.draw.lines(s,(223,66,31),False,pts,2)
                    pygame.draw.lines(s,(255,161,45),False,pts[:4],1)
        rect(s,(252,164,41),x-7,y,15,3)
    for x in range(0,W,9):
        y = 204-r.randrange(12)-max(0,54-min(x,W-x))
        rect(s,(45,22,41),x,y,10,217-y)
        rect(s,(96,40,55),x,y,10,3)
        rect(s,(66,29,51),x,y+3,3,214-y)
        if x%27==0:
            rect(s,(224,78,43),x+8,y+4,1,8)
    for x in (41,446):
        for j in range(6):
            d = (-1)**j
            a,b = x+d*(j*3),189-j*5
            pygame.draw.line(s,(39,21,38),(x,204),(a,b),3)
            pygame.draw.polygon(s,(147,52,50),[(a-5,b-3),(a+4,b-4),(a,b+11)])
            rect(s,(238,107,37),a-2,b-4,3,6)


def roots(s,r):
    for x in (64,386):
        y = r.randint(125,159)
        rect(s,(68,49,61),x,y,23,211-y)
        rect(s,(100,74,69),x+2,y,6,207-y)
        for b in range(y,204,15):
            rect(s,(54,41,52),x,b,23,2)
        rect(s,(56,45,55),x-4,y-4,31,8)
        pygame.draw.lines(s,(76,181,151),False,[(x+12,y+8),(x+7,y+16),(x+12,y+21),(x+17,y+16),(x+12,y+8)],2)
    for x in (1,12,31,66,95,142,289,365,397,448,462,475):
        length = r.randint(17,53)+max(0,68-min(x,W-x))
        a = x
        for j in range(length):
            a += r.choice((-1,0,0,1))
            w = int(13*(1-j/length))+1
            rect(s,(51,29,44),a,21+j,w,2)
            rect(s,(107,62,52),a,21+j,w//3,2)
            if j%17==0:
                pygame.draw.lines(s,(61,33,41),False,[(a,21+j),(a-7,28+j),(a-9,37+j)],2)
    for x in range(0,W,7):
        y=r.randint(187,213)
        rect(s,(45,38,50),x,y,8,216-y)
        if 56<x<88 or 365<x<397:
            rect(s,(74,141,139),x+3,y-7,2,8)
            pygame.draw.circle(s,(51,181,173),(x+4,y-8),4)
            rect(s,(161,239,194),x,y-10,8,2)


def palace(s,r):
    for x in (31,369):
        for dx in (-19,19):
            pygame.draw.polygon(s,(31,23,64),[(x+dx-12,202),(x+dx,129),(x+dx+12,202)])
        rect(s,(46,33,88),x-8,105,17,98)
        rect(s,(85,61,135),x-8,105,4,98)
        rect(s,(23,17,52),x-11,103,23,6)
        pygame.draw.polygon(s,(25,18,60),[(x-12,103),(x,73),(x+12,103)])
        rect(s,(155,103,164),x,65,1,13)
        pygame.draw.polygon(s,(143,49,113),[(x+1,65),(x+14,68),(x+1,72)])
        for y in range(118,180,20):
            rect(s,(23,18,47),x-3,y,6,12)
            rect(s,(255,201,113),x-2,y+2,3,7)
    for x in range(0,W,10):
        if 148<x<336:
            continue
        rect(s,(25,17,47),x,165,2,43)
        pygame.draw.polygon(s,(36,23,65),[(x-2,167),(x+1,161),(x+4,167)])
        rect(s,(27,17,47),x,175,10,2)
    for x in (12,30,47,120,139,333,350,436,451,470):
        foliage(s,r,x,206,12,((30,22,55),(48,39,84),(77,54,119)))
        for i in range(3):
            a,b = x+r.randrange(13),193+r.randrange(13)
            rect(s,(150,66,134),a,b,4,4)
            rect(s,(235,116,170),a,b,2,2)



@lru_cache(maxsize=12)
def halo(rgb, radius):
    # Anéis em escala inteira. A transparência varia com o tempo sem recriar a luz.
    light = pygame.Surface((2*radius,2*radius),pygame.SRCALPHA)
    for j in range(12,0,-1):
        pygame.draw.circle(light,(*rgb, (13-j)**2),(radius,radius),radius*j//12)
    return light


def shine(s,x,y,color,radius,brightness):
    light = halo(color,radius)
    light.set_alpha(round(255*max(0,min(brightness,1))))
    s.blit(light,(x-radius,y-radius))


def weather(g,s,stage):
    """Luzes locais e clima atrás das plataformas. O relógio para junto com a partida."""
    t = g.ambient_life.t if g.settings.get("animations_enabled",True) else 0
    particles = g.settings.get("particles_enabled",True)
    wave = g.campaign_wave if g.selected_mode=="CAMPAIGN" else 1
    rage = g.boss_alive and g._is_boss_enraged()
    intensity = 1 if rage else .35 + min(5,wave)*.09
    if stage==0:
        # Pólen e pétalas carregadas pela brisa do pomar.
        shine(s,1638,216,(255,238,131),320,.48+.13*math.sin(t*.7))
        if particles:
            for i in range(15):
                x = int((i*319+t*(38+i))%1984)-32
                y = int(560+(i*49)%248+22*math.sin(t*2+i))
                rect(s,(252,217,126),x,y,8,3)
                rect(s,(255,239,190),x+3,y-3,5,3)
    elif stage==1:
        # Água que escorre pelo teto da estufa e cai das folhas.
        wet = g.quest.mission=="fog"
        for x in (240,880,1510):
            shine(s,x,220,(188,250,180),196,.48+.2*math.sin(t+x))
        if particles:
            for i in range(46 if wet else 20):
                x = (i*113+17)%1920
                y = int((311*i+t*(230+i%7*21))%700)+98
                pygame.draw.line(s,(161,219,203),(x,y),(x-3,y+17),2)
    elif stage==2:
        # Poeira do caminho. O arco do sol afunda atrás das colinas.
        y = 637+min(wave,5)*22
        shine(s,960,y,(255,188,89),208,.75)
        for j in range(0,62,8):
            a = int(math.sqrt(64**2-j**2))
            if y+j<763:
                rect(s,(255,228,149),960-a,y+j,2*a,5)
            rect(s,(255,239,173),960-a,y-j,2*a,5)
        if particles:
            for i in range(12):
                x = int((t*(114+i*4)+i*437)%2100)-150
                y = round(687+54*math.sin(t*.6+i)+i*6)
                rect(s,(208,114,88),x,y,26+i*3,3)
    elif stage==3:
        cold = g.quest.mission=="ice"
        for i,(x,y) in enumerate(((308,616),(960,580),(1612,604))):
            pulse = .75+.22*math.sin(t*3+i)
            shine(s,x,y,(255,111,28),196,pulse*intensity)
            if particles:
                for j in range(9):
                    u = (j/9+t*.46+i*.28)%1
                    dx = round((j-4)*u*27)
                    h = round(u*(1-u)*(320+j*33)*intensity)
                    rect(s,(223,102,46),x+dx,y-h,5,6)
        if particles:
            for i in range(38):
                x = int((i*251+t*39)%1920)
                y = int((i*147+t*(44+i))%738)+100
                rect(s,(193,225,236) if cold else (119,65,69),x,y,6,4)
    elif stage==4:
        for i,x in enumerate((270,1570)):
            y = 300+(i%3)*47
            rect(s,(48,28,41),x-3,70,6,y-70)
            rect(s,(48,28,41),x-17,y,34,46)
            rect(s,(245,160,67),x-10,y+7,20,31)
            rect(s,(255,234,152),x-6,y+13,12,22)
            shine(s,x,y+21,(255,160,68),144,.68+.16*math.sin(t*4+x)+.09*math.sin(7*t))
        for i,x in enumerate((216,481,1392,1706)):
            shine(s,x,716,(83,225,199),136,.42+.23*math.sin(t*2+i))
    elif stage==5:
        for x in (124,1476):
            shine(s,x,502,(255,176,100),84,.64+.25*math.sin(t*2+x))
        shine(s,1630,207,(203,206,255),176,.76)
        if particles:
            for i in range(10):
                x = int((i*91+t*38+26*math.sin(i+t))%1920)
                y = int((i*117+t*(36+i))%735)+120
                rect(s,(165,95,157),x,y,8,4)
                rect(s,(200,117,171),x+4,y-3,4,3)


def memory(g,s):
    """Raízes digitais ligam as memórias nas bordas do Canteiro Zero."""
    t = g.ambient_life.t if g.settings.get("animations_enabled",True) else 0.
    void = g.campaign_wave==5 or g.boss_alive
    for edge,d in ((0,1),(1919,-1)):
        for i in range(4):
            x = edge+d*(34+i*49)
            start = 108+(i*153)%613
            end = start+52+27*(i%4)
            points = [(edge,start),(x,start),(x+d*48,start+48),(x+d*48,end)]
            pygame.draw.lines(s,(53,28,83) if void else (87,44,106),False,points,5)
            pygame.draw.rect(s,(133,64,166),(x+d*48-7,end-7,15,15),3)
            a = int((t*86+i*37)%(34+i*49))
            rect(s,(132,170,199),edge+d*a,start-2,14,4)
    if not void:
        # As falhas ficam no fundo e não deslocam inimigos nem avisos.
        for i in range(4):
            x = (i*347+int(t*1.7)*73)%1620
            y = 176+(i*197)%593
            s.blit(g.stage_maps[(i+g.campaign_wave)%6],(x,y),(x+56,y,184,5+i%3*3))
            rect(s,(148,66,155),x-15,y+11,45,3)
    elif not g.quest.fight and g.campaign_phase=="WAVES":
        scan = int(g.quest.time*330)%1080 if g.settings.get("animations_enabled",True) else 540
        for i in range(9):
            rect(s,(8,18+i*5,30+i*6),0,scan-72+i*8,1920,8)
        rect(s,(97,190,190),0,scan,1920,3)
