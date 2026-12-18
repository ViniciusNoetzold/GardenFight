"""Encenação da campanha em coordenadas virtuais de 1280 × 720."""
from functools import lru_cache
import math
import pygame
from pixel_art import _render_pixel_grid, COL_GOLD, draw_text_outlined
import dialogue_acting as acting
from story_data import SCENES
import dialogue_kitchen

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
    g.beat = acting.mood(g.scene_key,g.scene_line," ".join(g.story_lines))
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
    moving = g.settings.get("animations_enabled",True)
    beat = g.beat if active else acting.reaction(g.beat)
    if g.scene_key=="prologue" and g.scene_line==5 and name==HERO:
        beat="startled"
        t=max(0,t-.35)
    if g.scene_key=="zero_end" and g.scene_line==3 and name==HERO:
        beat="care"
    if g.scene_key=="true_end" and g.scene_line in (2,3) and name==HERO:
        beat="marked"
    if g.scene_key=="signal" and name=="K-7" and (g.scene_line==0 or (g.scene_line==1 and moving and t<.4)):
        beat="off"
    speaking = active and g._visible_letters()<g.story_length and name!=HERO
    tile = acting.tile(name,sprite,beat,t,speaking,g.player_skin_id,moving)
    if active:
        g.dialogue_face = tile
    dx,dy = acting.gesture(beat,t) if moving else (0,0)
    x += dx if x<640 else -dx
    if g.scene_key=="pre3" and name=="BARÃO CEBOLA":
        # A cartola repousa sobre o talo. O monóculo fica no olho oposto à lágrima.
        tile.fill(INK,(71,6,42,24))
        tile.fill((90,59,103),(75,9,6,18))
        tile.fill((171,61,100),(72,23,40,6))
        tile.fill(INK,(62,29,60,6))
        pygame.draw.circle(tile,INK,(78,77),14,4)
        pygame.draw.circle(tile,COL_GOLD,(78,77),13,2)
        for i in range(5):
            tile.fill(COL_GOLD,(65-i,83+4*i,2,2))
    if g.scene_key=="pre3" and (name=="BARÃO CEBOLA" or (name==HERO and g.scene_line in (2,3))):
        u,v=(116,83) if name!=HERO else (109,64)
        if moving:
            v+=int((t*22)%15)
        pygame.draw.rect(tile,(80,185,244),(u-2,v,5,7))
        pygame.draw.rect(tile,PAPER,(u-1,v,2,3))
    if not active and g.story_speaker!="NARRAÇÃO":
        tile.fill((198,192,205,255),special_flags=pygame.BLEND_RGBA_MULT)
    bob = (round(3*math.sin(t*6)) if active else 0)-dy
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
    if beat=="sleep":
        for i in range(3):
            draw_text_outlined(s,"z",g.font_hud,COL_GOLD,(x+76+i*19,FLOOR-180-18*i+round(4*math.sin(t*3+i))))
    if beat=="cold" and moving:
        for side in (-1,1):
            for i in range(2):
                u=x+side*(86+i*10)
                v=FLOOR-131+round(4*math.sin(34*t))
                pygame.draw.lines(s,PAPER,False,[(u,v),(u+5*side,v+8),(u,v+16)],3)
    pygame.draw.ellipse(s,(62,37,40),(x-85,FLOOR-12,170,20))
    if g.scene_key=="pre3" and name=="BARÃO CEBOLA":
        for i in range(2):
            s.fill(INK,(x-106,FLOOR-42+i*21,212,21))
            s.fill((155,80,51),(x-101,FLOOR-39+i*21,202,15))
            s.fill((213,137,77),(x-101,FLOOR-39+i*21,202,3))
            for d in (-1,1):
                s.fill(INK,(x+91*d,FLOOR-34+i*21,5,5))
        bob-=42
    img = pygame.transform.scale(tile,(tile.get_width()*2,tile.get_height()*2))
    s.blit(img,img.get_rect(center=(x,FLOOR-h+bob)))
    if active and name==HERO and g.reaction_time<.6 and g.settings.get("animations_enabled",True):
        bubble(s,x,max(168,FLOOR-2*h-10+bob),g.story_lines[0].split()[0],g.font_h2)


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
        if progress>.55:
            for side in (-1,1):
                hand=pygame.Rect(x+side*16-10,y-12,20,15)
                pygame.draw.rect(s,INK,hand.inflate(6,6))
                pygame.draw.rect(s,acting.SKIN,hand)
        s.blit(seed,seed.get_rect(midbottom=(x,y)))
        if i==6:
            fade = pygame.Surface((1280,430))
            fade.fill(PAPER)
            fade.set_alpha(min(255,int(t*260)) if moving else 255)
            s.blit(fade,(0,0))
    elif key=="post7" and i>=2:
        hat = g.merchant["frames"][0].subsurface((24,4,128,32))
        moving=g.settings.get("animations_enabled",True)
        roll=min(1,t*1.7) if i==2 and moving else 1
        lift=min(1,t*1.8) if i==4 and moving else float(i>=4)
        x=round(532+143*roll+149*lift)
        y=FLOOR-round(32*math.sin(math.pi*roll)+39*lift)
        if roll<1:
            hat=pygame.transform.rotate(hat,round((1-roll)*180))
        s.blit(hat,hat.get_rect(midbottom=(x,y)))
        if i==7 and t<1:
            s.blit(prop("semente"),(620,FLOOR-42-round(112*math.sin(math.pi*t))))


def cast(g):
    t = g.reaction_time if g.settings.get("animations_enabled",True) else 0.
    if g.scene_key in ("true_end","signal"):
        dialogue_kitchen.draw(g,t)
        if g.scene_key=="signal":
            actor(g,"K-7",g.stage_guest,838,g.story_speaker=="K-7",t)
            return
    if g.scene_key=="zero_hint" and g.scene_line<4:
        g.screen.fill((255,202,141),(0,0,1280,430),special_flags=pygame.BLEND_RGB_MULT)
    if g.scene_key in FLASHBACKS and g.stage_partner in ("VÔ TONICO","K-7"):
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


def shot(g):
    """Ponto de interesse e ampliação. A caixa e o HUD ficam fora do recorte."""
    key,index=g.scene_key,g.scene_line
    if key=="prologue" and 5<=index<=7:
        return 830,1.14
    if key=="pre3":
        return (442,1.12) if index==2 else (838,1.11)
    if key=="intro3" and index==6:
        return 963,1.42
    if key=="zero_end":
        return (536,1.31) if index in (3,4) else (640,1.0)
    if key.startswith(("post","won")) and index==0:
        return 640,1.0
    if g.story_speaker in ("NARRAÇÃO","TODOS OS HUMANOS"):
        return 640,1.0
    left=g.story_speaker==HERO or g.story_speaker=="VÔ TONICO" and key in FLASHBACKS
    focus=442 if left else 838
    if g.beat in ("shock","blink","salute","deadpan"):
        return focus,1.27 if left else 1.34
    if g.story_speaker in RADIO:
        return focus,1.15
    return focus,1.19 if g.beat in ("warm","curious","bold","worried") else 1.09


FLASHBACKS=("orchard_loft","orchard_tunnel","orchard_glass")


def draw(g):
    g.dialogue_face=None
    cast(g)
    moving=g.settings.get("animations_enabled",True)
    if moving:
        focus,zoom=shot(g)
        t=min(1,g.reaction_time/(.32 if g.beat=="shock" else .68))
        ease=t*t*(3-2*t)
        scale=1+(zoom-1)*(.72+.28*ease)
        if scale>1:
            w,h=round(1280/scale),round(421/scale)
            # Conservar os pés, a mala e a semente no limite inferior do quadro.
            # Deslocar a pessoa em destaque para o terço interno do quadro.
            x=max(0,min(1280-w,round((1280-w)*(.5+(focus-640)/520))))
            src=g.screen.subsurface((x,421-h,w,h))
            g.screen.blit(pygame.transform.scale(src,(1280,421)),(0,0))
    if g.scene_key in FLASHBACKS and g.stage_partner in ("VÔ TONICO","K-7"):
        pygame.draw.rect(g.screen,INK,(515,18,250,37))
        pygame.draw.rect(g.screen,(250,106,85),(529,32,9,9))
        draw_text_outlined(g.screen,"FITA  •  JUL 1983",g.font_hud,COL_GOLD,(650,37),center=True)
