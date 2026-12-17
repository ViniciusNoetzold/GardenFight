"""Formas de aviso legíveis também sem cor ou animações."""
import pygame

INK = (24,18,33)
COLORS = {
    "ice": (143,231,255),
    "acid": (202,249,103),
    "fire": (255,185,95),
    "root_spike": (255,224,155),
    "arcane_pillar": (226,190,255),
    "projectile": (156,235,255),
    "sweep": (255,224,155),
}
SOUNDS = {kind:f"warn_{kind}" for kind in COLORS}
GLYPHS = {
    "ice": ((-10,0),(-5,-9),(5,-9),(10,0),(5,9),(-5,9)),
    "acid": ((0,-10),(-7,-1),(-7,5),(-4,8),(4,8),(7,5),(7,-1)),
    "fire": ((-8,8),(-8,0),(-3,-4),(-2,2),(3,-10),(8,-2),(8,5),(5,8)),
    "root_spike": ((-9,8),(0,-9),(9,8)),
    "arcane_pillar": ((0,-10),(8,0),(0,10),(-8,0)),
    "projectile": ((-10,-3),(0,-3),(0,-8),(9,0),(0,8),(0,3),(-10,3)),
    "sweep": ((-9,-1),(0,-10),(9,-1),(4,-1),(4,8),(-4,8),(-4,-1)),
}


def badge(surface, kind, center, remaining, facing=1, vertical=False):
    x,y = center
    color = COLORS[kind]
    pygame.draw.rect(surface,INK,(x-15,y-15,30,34),border_radius=5)
    points = ([(x-dy,y+facing*dx) for dx,dy in GLYPHS[kind]] if vertical else
              [(x+facing*dx,y+dy) for dx,dy in GLYPHS[kind]])
    pygame.draw.polygon(surface,color,points)
    pygame.draw.rect(surface,(91,82,108),(x-11,y+12,22,3))
    pygame.draw.rect(surface,color,(x-11,y+12,round(22*max(0.,min(1.,remaining))),3))


def area(surface, rect, kind, remaining, marker=None):
    color = COLORS[kind]
    pygame.draw.rect(surface,INK,rect.inflate(4,4),4)
    pygame.draw.rect(surface,color,rect,2)
    if rect.height>45:
        for x in (rect.left+6,rect.right-7):
            for y in range(rect.top+6,rect.bottom-8,18):
                pygame.draw.line(surface,color,(x,y),(x,y+7),2)
    if marker is not None:
        badge(surface,kind,marker,remaining)
