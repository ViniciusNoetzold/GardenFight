"""Passadas de frente, costas e perfil para a exploração."""
from functools import lru_cache
import pygame as pg
from player_sprites import get_skin_info


@lru_cache(160)
def portrait(skin,back,step):
    info=get_skin_info(skin)
    colors=info["colors"]
    ink="#301827"
    hair="#653823"
    shirt=colors.get("shirt","#cc4833")
    pants=colors.get("pants","#405686")
    boot=colors.get("boot","#783d28")
    hat=info["accent"] if info.get("hat") else hair
    s=pg.Surface((19,26),pg.SRCALPHA)
    def box(x,y,w,h,c):
        s.fill(c,(x,y,w,h))
    for sign in (-1,1):
        lift=int(step==sign)
        x=7+sign*3
        box(x,17,5,9-lift*2,ink)
        box(x+1,18,3,4-lift,pants)
        box(x+1,23-lift*2,3,2,boot)
        x=7+sign*6
        box(x,12+lift,5,8,ink)
        box(x+1,13+lift,3,4,shirt)
        box(x+1,17+lift,3,2,"#f6aa64")
    box(4,11,11,10,ink)
    box(5,12,9,7,shirt)
    box(5,18,9,1,colors.get("shirt_d","#913535"))
    box(8,19,3,1,"#ffd269")
    if back:
        box(6,13,7,5,ink)
        box(7,14,5,3,"#c57739")
        box(9,15,1,1,"#ffd269")
    else:
        box(9,13,1,5,"#faab57")
    box(3,3,13,10,ink)
    box(4,4,11,8,hair if back else "#f4ad6b")
    if not back:
        for x in (6,12):
            box(x,7,1,3,ink)
        box(8,11,3,1,hair)
    else:
        for x in (5,8,12):
            box(x,6,1,5,"#52251c")
    box(4,1,11,5,ink)
    box(5,2,9,3,hat)
    box(6,2,4,1,"#f1af58")
    if info.get("hat"):
        box(0,4,19,3,ink)
        box(1,5,17,1,hat)
    else:
        box(3,4,13,2,hair)
        box(4,5,2,3,hair)
    return pg.transform.scale_by(s,3)


def actor(v,g,floor,t):
    look=floor.look
    if abs(look.y)>abs(look.x):
        step=(0,1,0,-1)[int(t*10)%4] if floor.moving else 0
        return portrait(g.player_skin_id,look.y<0,step)
    sprite=v.frames[int(t*10)%len(v.frames)] if floor.moving else v.hero
    return pg.transform.flip(sprite,True,False) if look.x<0 else sprite
