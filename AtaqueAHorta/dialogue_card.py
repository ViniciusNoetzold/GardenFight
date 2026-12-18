"""Cartão de fala em coordenadas virtuais. O texto mantém a quebra durante a digitação."""
import pygame as pg
from campaign_fx import draw_emblem
from story_data import SCENES

INK = (21, 16, 32)
PAPER = (255, 246, 218)
GOLD = (255, 207, 101)
MINT = (136, 235, 176)
LILAC = (203, 181, 247)


def layout():
    panel = pg.Rect(88, 421, 1104, 282)
    return panel, pg.Rect(panel.right-285, panel.bottom-66, 255, 44)


def back_rect(panel):
    return pg.Rect(panel.x+220, panel.bottom-66, 202, 44)


def bevel(surface, rect, color, cut=6):
    pg.draw.rect(surface, color, rect.inflate(-cut*2, 0))
    pg.draw.rect(surface, color, rect.inflate(0, -cut*2))


def draw(g, title):
    s, who = g.screen, g.story_speaker
    panel, advance = layout()
    visible = min(g.story_length, g._visible_letters())
    done = visible == g.story_length
    total = len(SCENES[g.scene_key])
    current = g.scene_line+1
    pad = g.gamepad.using_gamepad
    mouse = g.get_virtual_mouse()
    tone = MINT if who == "DEFENSOR" else LILAC if who == "NARRAÇÃO" else GOLD
    x, top = panel.x+190, panel.top
    right = panel.right-30
    bevel(s, panel.move(0, 6), INK)
    bevel(s, panel, (110, 67, 52))
    bevel(s, panel.inflate(-6,-6), GOLD)
    bevel(s, panel.inflate(-12,-12), INK)
    bevel(s, panel.inflate(-20,-20), (39, 30, 48))
    face = pg.Rect(panel.x+30, top+27, 138, 166)
    bevel(s, face, tone)
    bevel(s, face.inflate(-6,-6), INK)
    for i in range(4):
        pg.draw.rect(s, (52+i*6, 43+i*4, 68+i*4), (face.x+8,face.y+9+i*37,122,37))
    portrait = g.dialogue_face
    if portrait:
        portrait = portrait.subsurface(portrait.get_bounding_rect())
    if portrait:
        box = portrait.get_rect().fit(face.inflate(-22,-35))
        s.blit(pg.transform.scale(portrait,box.size), box)
    else:
        draw_emblem(s,who,*face.center,tone)
    for i in range(5):
        h = (4,8,12,8,4)[i] if done else 4+4*((visible//3+i*2)%4)
        pg.draw.rect(s,tone,(face.centerx-22+i*10,face.bottom-9-h,5,h))

    name = g.font_h2.render(who, True, tone)
    s.blit(name,(x,top+22))
    tag = g.font_body.render(title.upper(), True, (225,208,193))
    room = right-x-name.get_width()-24
    if tag.get_width()>room:
        tag = pg.transform.smoothscale(tag,(room,tag.get_height()))
    s.blit(tag,(right-tag.get_width(),top+25))
    pg.draw.rect(s,(94,73,90),(x,top+59,right-x,2))
    pg.draw.rect(s,tone,(x,top+58,54,4))
    remaining = visible
    for i,line in enumerate(g.story_lines):
        if remaining <= 0:
            break
        s.blit(g.font_dialogue.render(line[:remaining],True,PAPER),(x,top+71+i*32))
        remaining -= len(line)

    def button(rect, label, primary=False):
        hover = rect.collidepoint(mouse)
        color = (158,243,180) if hover else MINT
        bevel(s,rect, color if primary else (113,91,117) if hover else (66,53,79))
        image = g.font_body.render(label,True,INK if primary else PAPER)
        s.blit(image,image.get_rect(center=rect.center))
    button(g._skip_rect(panel), "Pular cena   [B]" if pad else "Pular cena   [Esc]")
    if g.scene_line:
        button(back_rect(panel),"Fala anterior   [Y]" if pad else "Fala anterior   [←]")
    verb = "Mostrar tudo" if not done else "Concluir" if current==total else "Avançar"
    button(advance,verb+("   [A]" if pad else "   [Espaço]"),True)
    count = g.font_body.render(f"{current:02} / {total:02}",True,PAPER)
    s.blit(count,(x+264,advance.y+10))
    bar = pg.Rect(x+350,advance.centery-3,180,6)
    pg.draw.rect(s,(93,76,106),bar)
    pg.draw.rect(s,tone,(bar.x,bar.y,round(bar.w*current/total),bar.h))
    pg.mouse.set_cursor(pg.SYSTEM_CURSOR_HAND if panel.collidepoint(mouse) else pg.SYSTEM_CURSOR_ARROW)
