"""Bancadas e caminhos internos. A posição de cada estação é medida pelos pés."""
import pygame as pg
from depth_walk import Ground, V
from depth_actor import actor
import room_art as art

BASE=V(45,257)


def layout(i):
    banks=[(17,3),(30,8),(43,3)]
    if i%3==1:
        banks=[(17,8),(30,3),(43,7)]
    if i%3==2:
        banks=[(17,3),(30,4),(43,6)]
    stops=[(5,9)]+[(x,y+2) for x,y in banks]
    walls=[(x-3,y-2,7,3) for x,y in banks]
    return Ground((51,15),walls,stops[0]),stops


def paint(r,v,g,t):
    s=g.screen
    i=r.place
    fixed=g.meta["vila_jobs"][i]==5
    bg=art.room(i,v.night,fixed)
    s.fill(art.INK)
    wall=art.room(i,v.night,fixed,True)
    s.blit(pg.transform.scale(wall.subsurface((0,106,1280,236)),(1280,150)),(0,99))
    s.blit(pg.transform.scale(wall.subsurface((0,405,1280,134)),(1280,288)),(0,249))
    for x in (54,620,1224):
        art.lamp(s,x,188,fixed)
    if fixed:
        art.dial(s,920,201,27,art.GOLD)
    floor=r.floor
    def at(p):
        return BASE+floor.project(p)
    sprites=[]
    for j,(x,y) in enumerate(r.stops[1:]):
        p=at((x,y-2))
        img=pg.Surface((180,164),pg.SRCALPHA)
        img.blit(pg.transform.scale(bg.subsurface(((113,191,268)[j]*4-108,332,216,92)),(180,70)),(0,94))
        tool=art.item("bell" if r.song is not None else art.TOOLS[i][j],j)
        img.blit(pg.transform.scale(tool,(111,101)),(34,0))
        if abs(floor.pos.x-x)<4 and floor.pos.y<y-2:
            img.set_alpha(96)
        pg.draw.ellipse(s,art.INK,(p.x-94,p.y-16,188,26))
        sprites.append((p.y,img,p))
        if r.slot==j+1:
            pg.draw.ellipse(s,art.GOLD,(* (at((x,y))-(39,12)),78,24),3)
    for p in floor.path:
        pg.draw.circle(s,art.PAPER,at(p),3)
    npc=v.npc(g,i,inside=True)
    if r.worker.left:
        npc=pg.transform.flip(npc,True,False)
    if not r.worker.moving and r.worker.pos.x!=5:
        from village_rooms import STATIONS
        j=STATIONS[i][v.night]
        tool=pg.transform.scale(art.item(art.TOOLS[i][j],j),(39,36))
        p=at(r.worker.pos)
        sprites.append((p.y+1,tool,p+(29,-12)))
    for img,pos in ((npc,r.worker.pos),(actor(v,g,floor,t),floor.pos)):
        p=at(pos)
        pg.draw.ellipse(s,art.INK,(p.x-34,p.y-7,68,12))
        sprites.append((p.y,img,p))
    for _,img,p in sorted(sprites,key=lambda row:row[0]):
        s.blit(img,img.get_rect(midbottom=p))
