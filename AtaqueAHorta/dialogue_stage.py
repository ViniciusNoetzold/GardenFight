"""Encenação da campanha em coordenadas virtuais de 1280 × 720."""
from functools import lru_cache
import math
import pygame
from pixel_art import _render_pixel_grid, COL_GOLD, draw_text_outlined
from campaign_fx import draw_emblem
from campaign_cinema import expression
from story_data import SCENES

INK = (40, 23, 38)
PAPER = (255, 240, 198)
RADIO = ("RÁDIO  /  VÓ ZU", "RÁDIO COCORICÓ")
HERO = "DEFENSOR"
FLOOR = 405


@lru_cache(None)
def tonico():
    return _render_pixel_grid([
        ".....XXXXX......",
        "....XYYYYYX.....",
        "....XYWWYYX.....",
        "....XBBBBBX.....",
        ".XXXYYYYYYYXXX..",
        "XYYYYYYYYYYYYYX.",
        ".XXBBSSSSBBXXX..",
        "..XWSXSSXSWX....",
        "..XWSXSSXSWX....",
        "...XSYYYYSSX....",
        "...XWWWWWWWX....",
        "....XBBSSXX.....",
        "...XBYXWWXYX....",
        "..XBBBYXXYBBX...",
        "..XSXBYBBYXSX...",
        "...XXBYYYYXX....",
        "....XBBXXBBX....",
        "....XXX..XXX....",
    ], {"X":INK,"Y":(195,137,65),"B":(111,62,41),"S":(240,181,111),"W":PAPER}, 6)


def partner(key, index):
    # Reconstitui o interlocutor ao carregar uma cena ou mostrar uma reação.
    if (key,index) in {("intro3",1), ("post7",2)}:
        return "XERIFE MANDACARU" if key=="intro3" else "VÓ ZU"
    scene = SCENES[key]
    for who, _ in (*reversed(scene[:index+1]), *scene[index+1:]):
        if who not in (HERO, "NARRAÇÃO", "TODOS OS HUMANOS"):
            return who
    return None


def prepare(g):
    g.stage_partner = partner(g.scene_key, g.scene_line)
    g.stage_hero = g._portrait(HERO)
    g.stage_guest = g._portrait(g.stage_partner) if g.stage_partner else None
    if g.stage_partner in {"DETETIVE ALECRIM","MESTRE HORTELINO","XERIFE MANDACARU",
                            "SARGENTO GEADA","DRA. RAIZA","CAVALEIRO ABÓBORA","K-7"}:
        g.stage_guest = pygame.transform.flip(g.stage_guest, True, False)
    g.reaction_time = 0.
    if g.story_speaker in RADIO and (not g.scene_line or
            SCENES[g.scene_key][g.scene_line-1][0] not in RADIO):
        g.dialogue_voice.call_radio(g.settings)


def bubble(s, x, y, text, font):
    box = pygame.Rect(x-45,y-65,90,54)
    pygame.draw.polygon(s,INK,[(x-13,y-14),(x-5,y+6),(x+15,y-14)])
    pygame.draw.rect(s,INK,box,border_radius=12)
    pygame.draw.rect(s,PAPER,box.inflate(-8,-8),border_radius=9)
    pygame.draw.polygon(s,PAPER,[(x-9,y-19),(x-4,y),(x+12,y-19)])
    if text.startswith("♥"):
        for i, row in enumerate(("0110110","1111111","1111111","0111110","0011100","0001000")):
            for j, p in enumerate(row):
                if p == "1":
                    pygame.draw.rect(s,(213,46,75),(x-17+j*5,y-53+i*5,5,5))
    else:
        img = font.render(text if text in ("!","?","!!","!!!","?!") else "...",True,INK)
        s.blit(img,img.get_rect(center=box.center))


def actor(g, name, sprite, x, active, t):
    radio = name in RADIO
    tile = pygame.Surface((184,148),pygame.SRCALPHA)
    box = tile.get_rect()
    if sprite:
        tile.blit(sprite,sprite.get_rect(center=box.center))
    else:
        draw_emblem(tile,name,*box.center,COL_GOLD)
    if active and g.settings.get("animations_enabled",True):
        if name != HERO and name not in RADIO:
            expression(g,tile,box,0)
        if name in ("VÓ ZU",RADIO[0]) and g._visible_letters()<g.story_length and int(t*10)%2:
            pygame.draw.rect(tile,INK,(84,89,16,9))
            pygame.draw.rect(tile,(224,95,91),(88,94,8,4))
    if not active and g.story_speaker!="NARRAÇÃO":
        tile.fill((198,192,205,255),special_flags=pygame.BLEND_RGBA_MULT)
    bob = round(3*math.sin(t*6)) if active else 0
    s = g.screen
    if radio:
        # Moldura do receptor, crista, bico e medidor de sinal.
        frame = pygame.Rect(x-102,165+bob,204,186)
        for dx,h in ((-31,20),(-6,32),(19,24)):
            pygame.draw.rect(s,INK,(x+dx,frame.y-h,29,h+8),border_radius=12)
            pygame.draw.rect(s,(223,55,58),(x+dx+4,frame.y-h+4,21,h+4),border_radius=10)
        for pad,col in ((0,INK),(5,PAPER),(13,(32,52,56))):
            pygame.draw.rect(s,col,frame.inflate(-2*pad,-2*pad),border_radius=12)
        s.blit(tile,tile.get_rect(center=frame.center))
        for i in range(5):
            h = 6+int(16*abs(math.sin(t*13+i))) if active else 5
            pygame.draw.rect(s,(108,244,167),(x+47,frame.bottom-26-i*8,h,4))
        pygame.draw.polygon(s,INK,[(x-21,frame.bottom-7),(x+21,frame.bottom-7),(x,frame.bottom+15)])
        pygame.draw.polygon(s,COL_GOLD,[(x-14,frame.bottom-4),(x+14,frame.bottom-4),(x,frame.bottom+10)])
        return
    h = sprite.get_height() if sprite else 112
    if name==HERO and active and t<.32:
        bob -= round(18*math.sin(math.pi*t/.32))
    pygame.draw.ellipse(s,(62,37,40),(x-85,FLOOR-12,170,20))
    img = pygame.transform.scale(tile,(tile.get_width()*2,tile.get_height()*2))
    s.blit(img,img.get_rect(center=(x,FLOOR-h+bob)))
    if active and name==HERO and g.reaction_time<.6 and g.settings.get("animations_enabled",True):
        bubble(s,x,FLOOR-2*h-10+bob,g.story_lines[0].split()[0],g.font_h2)


@lru_cache(None)
def prop(kind):
    grids = {
        "espinho": (
            ".......R.R...", "......RRRR...", ".....XGGX....",
            "....XLGGGX...", "....XLGDGX.X.", ".XX.XLGDGXXGX",
            "XLGXXLGDGXXGX", "XLGDXLGDGGGDX", ".XGGGLGDGDDX.",
            "..XXXLGDGXX..", "....XLGDGX...", "..XXXXXXXXXX.",
            "..XYYYYYYYYX.", "..XXXXXXXXXX.", "...XRRRRRBX..",
            "...XYRRRRBX..", "....XXXXXX..."),
        "mala": (
            "....XXXXX....","....X...X....","....X...X....",
            ".XXXXXXXXXXX.","XYYBYYYYYBYYX","XRRBRRRRRBRRX",
            "XRRBRRRWWBWRX","XRRBRRRWWBWRX","XRRBRRRRRBRRX",
            "XBBBBBBBBBBBX",".XXXXXXXXXXX.","..XX.....XX.."),
        "semente": (
            ".....XX","....XPX","..XXPVX",".XPPVVX","XPWVVVX","XPVVVX.",".XXXX.."),
    }
    return _render_pixel_grid(grids[kind], {
        "X":INK,"Y":(255,185,71),"B":(141,64,50),"W":PAPER,"R":(226,83,62),
        "L":(180,231,76),"G":(93,175,78),"D":(36,113,80),
        "P":(218,136,255),"V":(125,53,190),
    }, 7 if kind=="espinho" else 6)


def details(g,t):
    s, key, i = g.screen, g.scene_key, g.scene_line
    if key=="intro3" and i>=1:
        s.blit(prop("espinho"),(993,FLOOR-119))
        if i==6:
            bubble(s,1038,FLOOR-132,"...",g.font_h2)
    elif key=="prologue" and i<12:
        s.blit(prop("mala"),(265,FLOOR-72))
    elif key=="zero_end":
        seed = prop("semente")
        moving = g.settings.get("animations_enabled",True)
        progress = min(1,t*1.8) if i==3 and moving else float(i>=3)
        shake = round(4*math.sin(t*38)) if i<3 else 0
        x = 642 - round(138*progress) + shake
        y = FLOOR - round(80*progress+32*math.sin(progress*math.pi))
        s.blit(seed,seed.get_rect(midbottom=(x,y)))
        if i==6:
            fade = pygame.Surface((1280,430))
            fade.fill(PAPER)
            fade.set_alpha(min(255,int(t*260)) if moving else 255)
            s.blit(fade,(0,0))
    elif key=="post7" and i>=2:
        hat = g.merchant["frames"][0].subsurface((24,4,128,32))
        x,y = (675,FLOOR) if i<4 else (810,FLOOR-20)
        s.blit(hat,hat.get_rect(midbottom=(x,y)))
        if i==7 and t<1:
            s.blit(prop("semente"),(620,FLOOR-42-round(112*math.sin(math.pi*t))))


def draw(g):
    t = g.reaction_time if g.settings.get("animations_enabled",True) else 0.
    if g.scene_key=="zero_hint" and g.scene_line<4:
        g.screen.fill((255,202,141),(0,0,1280,430),special_flags=pygame.BLEND_RGB_MULT)
    if g.scene_key in ("orchard_loft","orchard_tunnel","orchard_glass") and g.stage_partner in ("VÔ TONICO","K-7"):
        draw_text_outlined(g.screen,"FITA  •  JUL 1983",g.font_hud,COL_GOLD,(640,47),center=True)
        actor(g,"VÔ TONICO",tonico(),442,g.story_speaker=="VÔ TONICO",t)
        actor(g,"K-7",g._portrait("K-7"),838,g.story_speaker=="K-7",t)
        if g.story_speaker in ("VÔ TONICO","K-7"):
            x=442 if g.story_speaker=="VÔ TONICO" else 838
            pygame.draw.polygon(g.screen,COL_GOLD,[(x-13,432),(x,417),(x+13,432)])
        return
    actor(g,HERO,g.stage_hero,442,g.story_speaker==HERO,t)
    if g.stage_partner:
        actor(g,g.stage_partner,g.stage_guest,838,g.story_speaker==g.stage_partner,t)
    if g.scene_key=="prologue" and 5<=g.scene_line<=7:
        carrot = g.boss_configs[0]["frames"][0]
        height = min(1,t*3) if g.scene_line==5 and g.settings.get("animations_enabled",True) else 1
        rect = carrot.get_rect(midbottom=(1056,FLOOR))
        rect.y += int((1-height)*rect.h)
        old = g.screen.get_clip()
        g.screen.set_clip((0,0,1280,FLOOR))
        g.screen.blit(carrot,rect)
        g.screen.set_clip(old)
    details(g,t)
    if g.story_speaker not in ("NARRAÇÃO","TODOS OS HUMANOS"):
        x = 442 if g.story_speaker==HERO else 838
        pygame.draw.polygon(g.screen,INK,[(x-22,435),(x,410),(x+22,435)])
        pygame.draw.polygon(g.screen,COL_GOLD,[(x-13,432),(x,417),(x+13,432)])
