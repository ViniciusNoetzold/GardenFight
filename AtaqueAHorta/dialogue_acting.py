"""Direção das falas. O relógio da reação é independente do botão Mostrar tudo."""
import math
import pygame as pg
from campaign_fx import draw_emblem
from pixel_art import COL_GOLD
from story_data import COMIC_BREAKS

INK = (44, 22, 37)
SKIN = (248, 167, 96)
RADIO_ZU = "RÁDIO  /  VÓ ZU"
HERO = "DEFENSOR"

# Centro dos olhos, meia distância entre pupilas e centro da boca.
FACES = {
    HERO:(6,-19,11,7,-7), "VÔ TONICO":(-6,-6,9,-6,6),
    "DETETIVE ALECRIM":(-6,-10,9,-6,1),
    "MESTRE HORTELINO":(-6,-5,8,-6,6), "XERIFE MANDACARU":(-6,-10,9,-6,1),
    "SARGENTO GEADA":(-6,-7,8,-6,4), "DRA. RAIZA":(-6,-10,9,-6,0),
    "CAVALEIRO ABÓBORA":(-6,-4,8,-6,6),
}
BOSSES = {
    "CENOURA FURIOSA":(6,1,9,6,17), "REI BRÓCOLIS":(3,-3,19,2,10),
    "BARÃO CEBOLA":(6,3,20,0,21), "GENERAL PIMENTÃO":(0,-5,16,0,16),
    "TITÃ BATATA":(0,-7,22,-2,16), "LORDE BERINJELA":(4,6,15,3,22),
}
MOUTHS = {"SEU TRAPO":(0,-6),"CABO RABANETE":(0,22),"DUQUE SHIITAKE":(0,13),
          "TENENTE MALAGUETA":(-8,21),"CAPATAZ CARÁ":(0,13),"CONDESSA BETERRABA":(0,11),
          "MELANCIÃO":(0,4)}
BEATS = {
    ("prologue",1):"warm", ("prologue",4):"proud", ("prologue",6):"shock",
    ("prologue",9):"worried", ("pre1",2):"salute", ("post1",1):"weary",
    ("intro3",6):"silence", ("intro4",4):"cold", ("post6",5):"shock",
    ("post6",8):"weary", ("fair",3):"deadpan", ("fair",8):"sleep",
    ("orchard_intro",8):"warm", ("orchard_loft",5):"warm",
    ("zero_end",3):"care", ("zero_end",4):"warm", ("zero_end",5):"warm",
    ("true_end",2):"worried", ("true_end",3):"worried", ("true_end",4):"blink",
}


def mood(key, index, words):
    if (key,index) in BEATS:
        return BEATS[key,index]
    if "♥" in words or words.startswith(("Haha","HAH")):
        return "warm"
    if "?" in words:
        return "curious"
    if index in COMIC_BREAKS.get(key,()):
        return "deadpan"
    if words.startswith(("…","...")):
        return "weary"
    if "!" in words:
        return "shock" if words.startswith("!") else "bold"
    return "calm"


def reaction(beat):
    if beat in ("shock","bold","salute"):
        return "startled"
    if beat in ("warm","care"):
        return "warm"
    if beat in ("deadpan","silence","cold"):
        return "curious"
    return "calm"


def gesture(beat,t):
    """Deslocamento horizontal em direção ao centro e altura acima do chão."""
    spring = math.sin(math.pi*min(1,t/.42))
    nod = math.sin(math.pi*max(0,min(1,(t-.23)/.52)))
    if beat in ("shock","salute"):
        return -round(18*spring), round(26*spring)
    if beat=="startled":
        return -round(14*nod),round(8*nod)
    if beat=="cold":
        return round(4*math.sin(43*t)),0
    if beat=="care":
        return round(26*min(1,t*2)), -round(24*spring)
    if beat in ("curious","bold"):
        return round(17*nod),round(5*nod)
    if beat in ("warm","proud"):
        return round(8*nod),round(9*spring)
    return 0,0


def tile(name,sprite,beat,t,speaking,skin="classic",animate=True):
    """Desenha na cópia local. Os sprites usados na batalha permanecem intactos."""
    out=pg.Surface((184,148),pg.SRCALPHA)
    if sprite:
        out.blit(sprite,sprite.get_rect(center=(92,74)))
    else:
        draw_emblem(out,name,92,74,COL_GOLD)
    def bar(color,x,y,w,h):
        out.fill(color,(92+x,74+y,w,h))
    def stroke(points,color=INK,width=3):
        pg.draw.lines(out,color,False,[(92+x,74+y) for x,y in points],width)
    blink = animate and (t+.13*(len(name)%5))%3.1>2.96
    open_mouth = speaking and animate and int(t*11)%3!=0
    if name in ("VÓ ZU",RADIO_ZU):
        for side in (-1,1):
            x=20*side
            if blink or beat=="warm":
                bar(SKIN,x-4,0,8,8)
                stroke([(x-5,5),(x,2),(x+5,5)])
            lift=5 if beat=="curious" and side==1 else 0
            bar(INK,x-7,-11-lift,14,4)
            if beat=="warm":
                bar((226,109,92),x-6,10,12,4)
        bar(SKIN,-8,16,16,8)
        if open_mouth:
            bar(INK,-8,15,16,9)
            bar((232,111,99),-4,20,8,4)
        elif beat=="warm":
            stroke([(-9,15),(-4,20),(4,20),(9,15)])
        elif beat=="worried":
            stroke([(-8,22),(0,16),(8,22)])
        else:
            bar(INK,-6,18,12,3)
    elif name=="K-7":
        for x in (-15,15):
            bar((24,20,43),x-6,-21,12,12)
            if beat=="off":
                continue
            if beat=="warm":
                stroke([(x-6,-13),(x,-19),(x+5,-13)],(112,255,225),4)
            else:
                bar((112,255,225),x-6,-16 if blink else -21,12,3 if blink else 12)
        if speaking:
            for i in range(5):
                bar(COL_GOLD,-10+4*i,-5,3,2+int(4*abs(math.sin(t*12+i))))
    elif name in FACES:
        if name==HERO and skin=="debug_stickman":
            if beat=="marked" or (beat=="blink" and animate and t<.36):
                bar((197,89,255),2,-37,5,5)
            return out
        x,y,r,mx,my=FACES[name]
        if name==HERO and skin!="classic":
            x,y,r,mx,my=6,-10,9,6,1
        if beat=="marked":
            bar((197,89,255),x+r-3,y-3,6,6)
        if beat=="blink":
            blink=animate and .36<=t<.54
            if animate and t<.36:
                bar((197,89,255),x+r-3,y-3,6,6)
        for side in (-1,1):
            u=x+r*side
            if blink or beat in ("weary","deadpan","warm"):
                bar(SKIN,u-3,y-5,6,10)
                h=3 if beat=="warm" else 0
                stroke([(u-4,y+1),(u,y+1-h),(u+4,y+1)])
            if beat in ("shock","salute","startled","curious","worried","bold"):
                v=y-8-(4 if beat=="curious" and side==1 else 0)
                slope=3 if beat=="bold" else -3 if beat=="worried" else 0
                stroke([(u-5*side,v+slope),(u+4*side,v)])
        if beat in ("shock","startled","salute"):
            bar(INK,mx-4,my-3,8,7)
        elif open_mouth:
            bar(INK,mx-4,my-2,8,6)
            bar((242,115,100),mx-2,my+1,4,2)
        if beat=="warm":
            stroke([(mx-5,my-2),(mx-2,my+1),(mx+2,my+1),(mx+5,my-2)])
        if beat=="salute":
            # A mão sobe do ombro até a testa na ordem da sargento Karola.
            k=min(1,t*6) if animate else 1
            bar((0,0,0,0),16,9,22,28)
            bar(INK,14,9,3,26)
            arm=[(15,9),(31,5),(round(33-13*k),round(3-31*k))]
            stroke(arm,INK,11)
            stroke(arm,SKIN,6)
            u,v=arm[-1]
            bar(SKIN,u-6,v-3,11,6)
    elif name=="ENTITY_0x00":
        # Um único olho digital na raiz da Semente Zero.
        if blink:
            bar(INK,-18,-10,10,16)
            bar((146,245,246),-18,-3,10,3)
        elif speaking:
            bar((203,239,255),-17,-9,6,6)
            if int(t*12)%5==0:
                bar((156,87,200),-32,8,42,3)
    elif name=="SENTINELA DO POMAR":
        if blink:
            for u in (-9,9):
                bar((36,28,62),u-4,-4,8,12)
                bar((108,238,217),u-4,1,8,3)
        if open_mouth:
            bar(COL_GOLD,-6,11,12,3)
    elif name in BOSSES or name in MOUTHS:
        if name in BOSSES:
            x,y,r,mx,my=BOSSES[name]
            for side in (-1,1):
                u=x+r*side
                v=y-10-(5 if beat=="curious" and side==1 else 0)
                if beat in ("bold","shock","curious","weary"):
                    stroke([(u-6*side,v+3),(u+6*side,v-3 if beat=="bold" else v)],width=4)
                if beat=="sleep" or blink:
                    bar(INK,u-7,y-3,14,6)
        else:
            mx,my=MOUTHS[name]
        if open_mouth and beat!="sleep":
            bar(INK,mx-8,my-5,16,10)
            bar((234,105,110),mx-5,my+1,10,4)
    return out
