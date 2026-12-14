"""Animações do Defensor sem alterar física, dano ou tempo de recarga."""
from functools import lru_cache
import math
import pygame
from player_sprites import get_skin_info
from pixel_art import _render_pixel_grid

# Emblemas de sete pixels. Cada linha é uma máscara de bits.
MARKS = {
    "classic": (3,7,54,60,24,8,8),
    "straw_farmer": (8,28,42,28,8,24,8),
    "explorer": (1,3,7,78,124,24,36),
    "winter_parka": (73,42,28,127,28,42,73),
    "detective": (28,34,34,34,29,6,3),
    "cowboy": (65,107,62,28,62,107,65),
    "wizard": (8,12,30,127,60,24,8),
    "royal_lord": (8,73,107,127,62,0,62),
    "scarecrow_legend": (8,28,127,8,28,42,8),
    "pumpkin_knight": (4,8,62,85,127,85,62),
    "cyber_gardener": (42,127,99,107,99,127,42),
    "debug_stickman": (8,42,73,73,73,42,8),
}


@lru_cache(None)
def emblem(skin):
    color=get_skin_info(skin)["ultimate"]["color"]
    grid=["".join("X" if row & (64>>i) else "." for i in range(7)) for row in MARKS[skin]]
    shape=_render_pixel_grid(grid,{"X":color},3)
    result=pygame.Surface((25,25),pygame.SRCALPHA)
    outline=pygame.mask.from_surface(shape).to_surface(setcolor=(39,22,41),unsetcolor=(0,0,0,0))
    for pos in ((0,2),(4,2),(2,0),(2,4)):
        result.blit(outline,pos)
    result.blit(shape,(2,2))
    return result


class Motion:
    def __init__(self):
        self.land=self.pickup=self.cast=self.rest=self.win=self.stride=0.
        self.brake=self.level=0.
        self.dashing=False

    def update(self,g,dt):
        for key in ("land","pickup","cast","brake","level"):
            setattr(self,key,max(0.,getattr(self,key)-dt))
        if self.dashing and g.dash_timer<=0:
            self.brake=.105
        self.dashing=g.dash_timer>0
        self.win=self.win+dt if g.celebrate_timer>0 else 0.
        moving=abs(g.player_vx)>35
        if moving and g.on_ground and not self.dashing:
            self.stride=(self.stride+abs(g.player_vx)*dt/23)%6
        else:
            self.stride=0.
        resting=g.on_ground and not moving and not (self.dashing or g.shoot_anim_timer or
                self.cast or self.pickup or g.hurt_anim_timer or g.celebrate_timer)
        self.rest=self.rest+dt if resting else 0.

    def sprite(self,g,p):
        if g.celebrate_timer>0:
            return p["win"][min(3,int((self.win%.74)*6))]
        if g.hurt_anim_timer>0:
            if g.hurt_anim_timer<.11 and g.on_ground:
                return p["land"][1]
            return p["hurt"]
        if g.dash_timer>0:
            return p["dash"]
        if self.cast>.29:
            return p["cast"][int(self.cast<.51)]
        if not g.on_ground:
            if abs(g.player_vy)<115:
                return p["apex"]
            return p["jump"] if g.player_vy<0 else p["fall"]
        if self.land>0:
            return p["land"][int(self.land<.075)]
        if self.brake>0:
            return p["brake"]
        if abs(g.player_vx)>35:
            frames=p["run_fire" if g.shoot_anim_timer>0 else "run"]
            return frames[int(self.stride*len(frames)/6)]
        if g.shoot_anim_timer>0:
            return p["shoot_idle"]
        if self.pickup>0:
            return p["collect"]
        if self.rest>=4 and self.rest%4<1.3:
            return p["rest"][int(self.rest%4/.44)]
        return p["idle"][2 if g.anim_t%3.4>3.26 else int(g.anim_t*2.2)%2]

    def draw(self,g,s):
        if not g.settings.get("particles_enabled",True):
            return
        x,y=round(g.player_x),round(g.player_y)
        icon=emblem(g.player_skin_id)
        color=get_skin_info(g.player_skin_id)["ultimate"]["color"]
        if g.celebrate_timer>0 or self.cast>0:
            u=self.win%.74/.74 if g.celebrate_timer>0 else 1-self.cast/.62
            radius=44+round(40*math.sin(math.pi*u))
            for i in range(5):
                angle=math.tau*(i/5+.36*u)
                center=(x+round(radius*math.cos(angle)),y-49+round(radius*.72*math.sin(angle)))
                s.blit(icon,icon.get_rect(center=center))
        elif g.dash_timer>0:
            for i in range(3):
                px=x-g.dash_dir*(38+26*i)
                pygame.draw.line(s,color,(px,y-24-i*15),(px-g.dash_dir*26,y-24-i*15),4)
            s.blit(icon,icon.get_rect(center=(x-g.dash_dir*65,y-68)))
        elif self.pickup or self.level:
            height=round(38*(1-max(self.pickup/.38,self.level/.9)))
            s.blit(icon,icon.get_rect(center=(x,y-101-height)))
        # Um losango extra a cada três níveis, visível no descanso e ao evoluir.
        if (self.level or self.rest>=4) and not (g.celebrate_timer or self.cast or g.dash_timer):
            n=min(5,1+(g.xp_level-1)//3)
            for i in range(n):
                cx=x+14*i-7*(n-1)
                pygame.draw.polygon(s,color,[(cx,y-96),(cx+5,y-90),(cx,y-84),(cx-5,y-90)])
