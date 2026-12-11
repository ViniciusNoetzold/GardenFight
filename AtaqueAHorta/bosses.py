import math
import random
import pygame

from pixel_art import (
    COL_CREAM,
    COL_CYAN,
    COL_GOLD,
    COL_GREEN_LIGHT,
    COL_OUTLINE,
    COL_PURPLE,
    COL_RED,
    COL_RED_LIGHT,
    COL_WHITE,
    COL_WOOD_DARK,
    COL_WOOD_LIGHT,
    COL_WOOD_MID,
    _render_pixel_grid,
    crop_and_scale,
    draw_pixel_cloud,
    draw_pixel_sun,
)


def _make_white_flash(surface):
    """Cria versão branca brilhante da sprite para feedback visual ao acertar o boss."""
    flash = surface.copy()
    w, h = flash.get_size()
    for y in range(h):
        for x in range(w):
            r, g, b, a = flash.get_at((x, y))
            if a > 40:
                flash.set_at((x, y), (255, 255, 255, a))
    return flash


# --- Sprites de Tiros do Jogador ---
def make_seed_shot_sprite(scale=3):
    """Semente energética disparada pelo jogador contra os bosses."""
    grid = [
        "..OO..",
        ".OGGO.",
        "OGWWGO",
        "OGLLGO",
        ".OGGO.",
        "..OO..",
    ]
    pal = {"O": COL_OUTLINE, "G": (72, 198, 66), "L": (152, 242, 98), "W": (244, 255, 224)}
    return _render_pixel_grid(grid, pal, scale)


def make_super_shot_sprite(scale=3):
    """Super tiro dourado (Especial)."""
    grid = [
        "...OO...",
        "..OYYO..",
        ".OYWWYO.",
        "OYWWWWYO",
        "OYYYYYYO",
        ".OYYDYO.",
        "..OYYO..",
        "...OO...",
    ]
    pal = {"O": COL_OUTLINE, "Y": COL_GOLD, "W": (255, 254, 225), "D": (228, 134, 18)}
    return _render_pixel_grid(grid, pal, scale)


# --- Boss 2: Rei Brócolis (2 frames de animação) ---
def make_broccoli_boss(frame=0, scale=6):
    if frame == 0:
        grid = [
            "....OOOO..OOOO....",
            "..OOGGGGOOGGGGOO..",
            ".OGLLGGGGGGLLGGGO.",
            "OGLLGGGGGGGGGGGDGO",
            "OGGGGOOGGGGOOGGDGO",
            "OGGGGGGGGGGGGGGDGO",
            ".OGGGOOOGGGGOOGGO.",
            "..OOGOWOGGGOWOGO..",
            "...OGOOOOOOGOOO...",
            "...OGGGOMMMOGGO...",
            "....OOGGGGGGOO....",
            ".....OOLTTLOO.....",
            ".....OLTTTTDO.....",
            ".....OLTTTTDO.....",
            ".....OOTTTDOO.....",
            "......OOOOOO......",
        ]
    else:
        grid = [
            "...OOOOO..OOOOO...",
            ".OOGLLGGOOGGLLGGO.",
            "OGLLGGGGGGGGGGGDGO",
            "OGGGGGGGGGGGGGGDGO",
            "OGGGGOOGGGGOOGGDGO",
            "OGGGGGGGGGGGGGGDGO",
            ".OGGGOOOGGGGOOGGO.",
            "..OOGOWOGGGOWOGO..",
            "...OGOOOOOOGOOO...",
            "...OGGGOOOOGGGO...",
            "....OOGGMMMGOO....",
            ".....OOLTTLOO.....",
            ".....OLTTTTDO.....",
            ".....OLTTTTDO.....",
            ".....OOTTTDOO.....",
            "......OOOOOO......",
        ]
    pal = {
        "O": COL_OUTLINE,
        "G": (48, 146, 52),
        "L": (106, 206, 78),
        "D": (26, 92, 34),
        "T": (132, 188, 76),
        "W": COL_WHITE,
        "M": (196, 42, 42),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_broccoli_proj(scale=3):
    grid = [
        "..OOOOOO..",
        ".OGLLGGGO.",
        "OGLLGGGGDO",
        "OGGGGGGGDO",
        ".OOGGGDOO.",
        "...OTTO...",
        "...OTDO...",
        "....OO....",
    ]
    pal = {"O": COL_OUTLINE, "G": (52, 152, 54), "L": (118, 214, 84), "D": (28, 96, 36), "T": (146, 202, 86)}
    return _render_pixel_grid(grid, pal, scale)


# --- Boss 3: Barão Cebola (2 frames de animação) ---
def make_onion_boss(frame=0, scale=6):
    top = ".......OGGO......." if frame == 0 else "......OGGGO......."
    top2 = "......OGLLGO......" if frame == 0 else ".....OGLLLGO......"
    tear = "O" if frame == 0 else "C"
    grid = [
        top,
        top2,
        ".......OGGO.......",
        "......OOPPO.......",
        "....OOPPPPPPPO....",
        "...OPWPPPPPPPDO...",
        "..OPWWPPPPPPPPDO..",
        ".OPWPOOPPPPOOPPDO.",
        ".OPPPOWOPPPOWOPDO.",
        f".OPPP{tear}PPPPPP{tear}PPDO.",
        ".OPPPPPOOOOOPPPDO.",
        "..OPPPOMMMMOPPDO..",
        "..OPPPPPPPPPPDDO..",
        "...OOPPPPPPPDOO...",
        ".....OOPPPDOO.....",
        ".......OOOO.......",
    ]
    pal = {
        "O": COL_OUTLINE,
        "G": (82, 178, 62),
        "L": (146, 226, 98),
        "P": (184, 114, 198),
        "W": (244, 216, 248),
        "D": (122, 58, 140),
        "M": (52, 18, 56),
        "C": COL_CYAN,
    }
    return _render_pixel_grid(grid, pal, scale)


def make_onion_proj(scale=3):
    grid = [
        "....OO....",
        "...OCCO...",
        "..OCWWCO..",
        ".OCWWCCDO.",
        "OCWCCCCDDO",
        "OCCCCCCDDO",
        ".OCCCCDDO.",
        "..OOCDOO..",
        "....OO....",
    ]
    pal = {"O": COL_OUTLINE, "C": (112, 224, 255), "W": (236, 252, 255), "D": (54, 134, 206)}
    return _render_pixel_grid(grid, pal, scale)


# --- Boss 4: General Pimentão (2 frames de animação flamejante) ---
def make_pepper_boss(frame=0, scale=6):
    flame = "Y" if frame == 0 else "F"
    grid = [
        ".......OOOO.......",
        "......OGGLGO......",
        "....OOOGGGOOO.....",
        "..OORRRRRRRRROO...",
        ".ORWWRRRRRRRRRDO..",
        "ORWWRRRRRRRRRRRDO.",
        "ORWRROORRRROORRD0.".replace("0", "O"),
        f"ORRRRO{flame}ORRO{flame}ORRRDO.",
        "ORRRRRRRRRRRRRRDO.",
        "ORRRRRROOOORRRRDO.",
        "ORRRRROYYYYORRRDO.",
        ".ORRRROOOOOORRRDO.",
        ".ORRRRRRRRRRRRDDO.",
        "..ORRRRDRRRRRDDO..",
        "...OORROOORROOO...",
        "....OOO....OOO....",
    ]
    pal = {
        "O": COL_OUTLINE,
        "G": (52, 158, 48),
        "L": (114, 212, 74),
        "R": (228, 48, 36),
        "W": (255, 162, 132),
        "D": (146, 20, 18),
        "Y": (255, 222, 62),
        "F": (255, 134, 28),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_pepper_proj(scale=3):
    grid = [
        "...OO...",
        "..OYYO..",
        ".OYFFYO.",
        "OYFWWFYO",
        "OFRWWFRO",
        "OFRRRFRO",
        ".OFRRFO.",
        "..OORO..",
        "...OO...",
    ]
    pal = {"O": COL_OUTLINE, "Y": (255, 232, 72), "F": (255, 128, 24), "R": (224, 40, 28), "W": COL_WHITE}
    return _render_pixel_grid(grid, pal, scale)


# --- Boss 5: Titã Batata (2 frames de animação bem brava!) ---
def make_potato_boss(frame=0, scale=7):
    mouth = "OMMMMMO" if frame == 0 else "OMOOOMO"
    pupil = "O" if frame == 0 else "R"
    grid = [
        ".....OOOOOOOO.....",
        "...OOBBBBBBBBOO...",
        "..OBLLBBBBBBBBDO..",
        ".OBLBBBBDBBBBBBDO.",
        ".OBBBOOBBBBOOBBDO.",
        "OBBBBBBOOBOOBBBBDO",
        f"OBBBO{pupil}WBBBBW{pupil}OBDO",
        "OBBBOOWBBBBWOOBBDO",
        "OBBBBBBBBBBBBBBDDO",
        "OBBBDBBBBBBBBDBDDO",
        f"OBBBB{mouth}BBBDO",
        ".OBBBBBBBBBBBBBDO.",
        ".OBBBDDBBBBBBBDO..",
        "..OOBBBBBBBBBDO...",
        "....OOBBBBBDOO....",
        "......OOOOOO......",
    ]
    pal = {
        "O": COL_OUTLINE,
        "B": (198, 148, 86),
        "L": (236, 196, 134),
        "D": (134, 88, 44),
        "W": COL_WHITE,
        "M": (62, 34, 18),
        "R": (220, 46, 36),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_potato_proj(scale=3):
    grid = [
        "..OOOOOO..",
        ".OBLLBBBO.",
        "OBLBBDBBDO",
        "OBBBBBBBDO",
        "OBBDBBBBDO",
        ".OBBBBBDO.",
        "..OOBDOO..",
        "....OO....",
    ]
    pal = {"O": COL_OUTLINE, "B": (192, 142, 82), "L": (234, 192, 130), "D": (128, 82, 38)}
    return _render_pixel_grid(grid, pal, scale)


# --- Boss 6 (Chefão Final!): Lorde Berinjela (formato clássico de berinjela + coroa real!) ---
def make_eggplant_boss(frame=0, scale=7):
    eye = "Y" if frame == 0 else "R"
    gem = "C" if frame == 0 else "Y"
    grid = [
        ".....O..OO..O.....",
        "....OYOOYYOOYO....",
        f"....OYY{gem}YY{gem}YYO....",
        "....OOOOOOOOOO....",
        "....OOGGLGGGOO....",
        "...OGGGGGGGGGGO...",
        "....OOPPPPPPOO....",
        "...OPWPPPPPPPDO...",
        "..OPWWPPPPPPPPDO..",
        "..OPWPOOPPPPOOPO..",
        f".OPPPPO{eye}OPPPPO{eye}OPO.",
        ".OPPPPPPPPPPPPPDO.",
        ".OPPPPOOOOOOOOPDO.",
        "OPPPPOYWWWWWYOPDDO",
        "OPPPPPOOOOOOOOPDDO",
        "OPPPPPPPPPPPPPPDDO",
        ".OPPPPPPPPPPPPDDO.",
        "..OOPPPPPPPPPDOO..",
        "....OOOOOOOOOO....",
    ]
    pal = {
        "O": COL_OUTLINE,
        "Y": COL_GOLD,
        "C": COL_CYAN,
        "G": (48, 142, 54),
        "L": (108, 204, 82),
        "P": (106, 42, 148),
        "W": (182, 114, 224),
        "D": (58, 18, 88),
        "R": (255, 68, 68),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_eggplant_proj(scale=3):
    grid = [
        "...OOOO...",
        "..OPWWPO..",
        ".OPWYYWPO.",
        "OPWYWWYWPO",
        "OPWYYYYWDO",
        "OPPPPPPPDO",
        ".OPPPPPDO.",
        "..OOPDOO..",
        "....OO....",
    ]
    pal = {
        "O": COL_OUTLINE,
        "P": (124, 46, 178),
        "W": (212, 142, 255),
        "Y": (255, 224, 92),
        "D": (62, 18, 98),
    }
    return _render_pixel_grid(grid, pal, scale)


# --- Geradores dos 6 Mapas Temáticos (100% Pygame Pixel-Art!) ---
def _tinted_fence_strip(bg_game, width, height, tint_rgba, fence_y=576, scale=0.62):
    """Pega a cerca e grama originais, reduz proporcionalmente e preenche até o rodapé sem distorcer."""
    src_y = 496
    src_w, src_h = bg_game.get_size()
    src_strip_h = max(1, src_h - src_y)
    base_tile = bg_game.subsurface(pygame.Rect(0, src_y, src_w, src_strip_h)).copy().convert_alpha()
    # Remove os poucos pixels de céu azul acima das pontas da grama
    for fy in range(18):
        for fx in range(src_w):
            r, g, b, _a = base_tile.get_at((fx, fy))
            if b > r + 30 and b > g + 10:
                base_tile.set_at((fx, fy), (0, 0, 0, 0))

    scaled_w = max(1, int(round(src_w * scale)))
    scaled_h = max(1, int(round(src_strip_h * scale)))
    scaled_tile = pygame.transform.scale(base_tile, (scaled_w, scaled_h))

    strip_h = max(1, height - fence_y)
    strip = pygame.Surface((width, strip_h), pygame.SRCALPHA)
    for x in range(0, width, scaled_w):
        strip.blit(scaled_tile, (x, 0))

    if scaled_h < strip_h:
        slice_h = min(14, scaled_h)
        dirt_slice = scaled_tile.subsurface(pygame.Rect(0, scaled_h - slice_h, scaled_w, slice_h))
        dy = scaled_h
        while dy < strip_h:
            for x in range(0, width, scaled_w):
                strip.blit(dirt_slice, (x, dy))
            dy += slice_h

    if tint_rgba:
        overlay = pygame.Surface(strip.get_size(), pygame.SRCALPHA)
        overlay.fill(tint_rgba)
        strip.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return strip


def _draw_stepped_sky(surf, width, bands):
    for y0, y1, col in bands:
        pygame.draw.rect(surf, col, (0, y0, width, y1 - y0))
        if y0 > 0:
            # Dithering 16-bit em 2 fileiras suaves entre faixas do céu
            for x in range(0, width, 8):
                pygame.draw.rect(surf, col, (x, y0 - 4, 4, 4))
            for x in range(4, width, 16):
                pygame.draw.rect(surf, col, (x, y0 - 8, 4, 4))


def _draw_pixel_tree(surf, cx, base_y, trunk_h, canopy_r, leaf_dark, leaf_mid, leaf_light):
    # Tronco rústico
    tw = max(8, canopy_r // 3)
    pygame.draw.rect(surf, COL_OUTLINE, (cx - tw // 2 - 2, base_y - trunk_h - 2, tw + 4, trunk_h + 4))
    pygame.draw.rect(surf, (96, 56, 30), (cx - tw // 2, base_y - trunk_h, tw, trunk_h))
    pygame.draw.rect(surf, (134, 82, 44), (cx - tw // 2 + 2, base_y - trunk_h, max(2, tw // 3), trunk_h))
    # Copa pixelada em 3 blocos arredondados
    cy = base_y - trunk_h - canopy_r // 2
    for ox, oy, rad in ((-canopy_r // 2, 4, int(canopy_r * 0.72)), (canopy_r // 2, 6, int(canopy_r * 0.68)), (0, -4, canopy_r)):
        pygame.draw.circle(surf, COL_OUTLINE, (cx + ox, cy + oy), rad + 3)
    for ox, oy, rad in ((-canopy_r // 2, 4, int(canopy_r * 0.72)), (canopy_r // 2, 6, int(canopy_r * 0.68)), (0, -4, canopy_r)):
        pygame.draw.circle(surf, leaf_dark, (cx + ox, cy + oy), rad)
    for ox, oy, rad in ((-canopy_r // 2, 1, int(canopy_r * 0.58)), (canopy_r // 2, 3, int(canopy_r * 0.54)), (0, -7, int(canopy_r * 0.82))):
        pygame.draw.circle(surf, leaf_mid, (cx + ox, cy + oy), rad)
    pygame.draw.circle(surf, leaf_light, (cx - canopy_r // 4, cy - canopy_r // 3), max(6, int(canopy_r * 0.42)))


def _draw_pixel_barn(surf, bx, base_y):
    """Pequeno celeiro vermelho 16-bit nas colinas ao fundo da Horta."""
    bw, bh = 84, 58
    body = pygame.Rect(bx, base_y - bh, bw, bh)
    roof = [
        (bx - 10, base_y - bh + 4),
        (bx + 14, base_y - bh - 26),
        (bx + bw // 2, base_y - bh - 36),
        (bx + bw - 14, base_y - bh - 26),
        (bx + bw + 10, base_y - bh + 4),
    ]
    pygame.draw.polygon(surf, COL_OUTLINE, roof)
    pygame.draw.polygon(surf, (132, 34, 30), [(p[0], p[1] + 2) for p in roof])
    pygame.draw.rect(surf, COL_OUTLINE, body.inflate(4, 4))
    pygame.draw.rect(surf, (176, 46, 38), body)
    pygame.draw.rect(surf, (144, 34, 28), (bx + bw - 16, base_y - bh, 16, bh))
    # Porta de celeiro com X branco
    door = pygame.Rect(bx + bw // 2 - 14, base_y - 30, 28, 30)
    pygame.draw.rect(surf, (112, 26, 22), door)
    pygame.draw.rect(surf, (242, 232, 210), door, 2)
    pygame.draw.line(surf, (242, 232, 210), door.topleft, door.bottomright, 2)
    pygame.draw.line(surf, (242, 232, 210), door.topright, door.bottomleft, 2)
    # Janelinha superior
    win = pygame.Rect(bx + bw // 2 - 7, base_y - bh + 8, 14, 12)
    pygame.draw.rect(surf, (46, 30, 24), win)
    pygame.draw.rect(surf, (242, 232, 210), win, 2)


def _draw_pixel_windmill(surf, cx, base_y):
    """Moinho rústico de fazenda nas colinas ao fundo."""
    tower = [(cx - 20, base_y), (cx - 12, base_y - 84), (cx + 12, base_y - 84), (cx + 20, base_y)]
    pygame.draw.polygon(surf, COL_OUTLINE, [(cx - 22, base_y), (cx - 14, base_y - 86), (cx + 14, base_y - 86), (cx + 22, base_y)])
    pygame.draw.polygon(surf, (168, 118, 72), tower)
    pygame.draw.polygon(surf, (132, 86, 48), [(cx + 2, base_y), (cx + 2, base_y - 84), (cx + 12, base_y - 84), (cx + 20, base_y)])
    # Telhado cônico (as pás giratórias são renderizadas ao vivo por StageAmbientLife!)
    cap = [(cx - 16, base_y - 82), (cx, base_y - 102), (cx + 16, base_y - 82)]
    pygame.draw.polygon(surf, COL_OUTLINE, cap)
    pygame.draw.polygon(surf, (148, 46, 36), [(cx - 13, base_y - 83), (cx, base_y - 98), (cx + 13, base_y - 83)])
    hub_y = base_y - 74
    pygame.draw.circle(surf, COL_OUTLINE, (cx, hub_y), 5)
    pygame.draw.circle(surf, COL_GOLD, (cx, hub_y), 3)


def _draw_distant_cloud_band(surf, width, y_base, col_main, col_hi, seed=7):
    rng = random.Random(seed)
    for cx in range(40, width, 170):
        ox = cx + rng.randint(-28, 28)
        oy = y_base + rng.randint(-12, 16)
        rw = rng.randint(46, 78)
        rh = rng.randint(16, 24)
        pygame.draw.rect(surf, col_main, (ox - rw // 2, oy, rw, rh))
        pygame.draw.rect(surf, col_hi, (ox - rw // 3, oy - rh // 2, int(rw * 0.66), rh))


def build_stage_maps(width, height, bg_game):
    """Constrói os 6 mapas pixel-art ricos em camadas, céus e detalhes ambientais."""
    maps = []
    fence_y = height - int(round(height * 0.195))
    hill_bot = fence_y + 26

    # 1. Cenoura — Horta Ensolarada (céu degradê 16-bit + montanhas + colinas + celeiro + moinho + árvores!)
    m1 = pygame.Surface((width, height))
    _draw_stepped_sky(m1, width, [
        (0, int(height * 0.13), (40, 124, 194)),
        (int(height * 0.13), int(height * 0.26), (54, 146, 212)),
        (int(height * 0.26), int(height * 0.39), (78, 172, 228)),
        (int(height * 0.39), int(height * 0.52), (116, 198, 238)),
        (int(height * 0.52), int(height * 0.64), (160, 222, 244)),
        (int(height * 0.64), hill_bot, (198, 238, 242)),
    ])
    # Raios solares sutis no canto superior direito
    sun_glow = pygame.Surface((260, 260), pygame.SRCALPHA)
    pygame.draw.circle(sun_glow, (255, 246, 180, 42), (130, 130), 120)
    pygame.draw.circle(sun_glow, (255, 248, 200, 58), (130, 130), 76)
    m1.blit(sun_glow, (width - 210, -2))

    # Montanhas distantes em silhueta azul-esverdeada
    for x in range(0, width, 8):
        my = int(fence_y - 128 - abs(math.sin(x * 0.0042 + 0.5)) * 54 - math.sin(x * 0.011) * 14)
        pygame.draw.rect(m1, (92, 162, 174), (x, my, 8, hill_bot - my))
        pygame.draw.rect(m1, (124, 192, 198), (x, my, 8, 6))

    # Colina média verde-esmeralda com celeiro e moinho
    for x in range(0, width, 8):
        hy = int((fence_y - 76) + math.sin(x * 0.0052 + 0.9) * 24 + math.cos(x * 0.012) * 8)
        pygame.draw.rect(m1, (64, 154, 68), (x, hy, 8, hill_bot - hy))
        pygame.draw.rect(m1, (96, 188, 84), (x, hy, 8, 6))

    _draw_pixel_barn(m1, int(width * 0.11), fence_y - 42)
    _draw_pixel_windmill(m1, width - int(width * 0.145), fence_y - 44)

    # Colina frontal vibrante com árvores frutíferas e florzinhas
    for x in range(0, width, 8):
        hy = int((fence_y - 36) + math.sin(x * 0.0082 + 2.4) * 14)
        pygame.draw.rect(m1, (50, 134, 48), (x, hy, 8, hill_bot - hy))
        pygame.draw.rect(m1, (84, 178, 66), (x, hy, 8, 5))

    for frac, th, cr in ((0.045, 28, 22), (0.225, 32, 26), (0.40, 24, 20), (0.64, 30, 24), (0.94, 30, 24)):
        _draw_pixel_tree(m1, int(width * frac), fence_y - 12, th, cr, (32, 104, 40), (54, 146, 52), (106, 202, 74))

    rng1 = random.Random(101)
    for fx in range(28, width - 20, 44):
        fy = fence_y - rng1.randint(6, 26)
        fcol = rng1.choice([(255, 228, 76), (255, 118, 108), (255, 250, 236), (255, 174, 212)])
        pygame.draw.rect(m1, COL_OUTLINE, (fx - 1, fy - 1, 6, 6))
        pygame.draw.rect(m1, fcol, (fx, fy, 4, 4))

    m1.blit(_tinted_fence_strip(bg_game, width, height, None, fence_y=fence_y), (0, fence_y))
    maps.append(m1)

    # 2. Brócolis — Estufa da Floresta (arcos de vidro + feixes de luz + floresta exuberante)
    m2 = pygame.Surface((width, height))
    _draw_stepped_sky(m2, width, [
        (0, int(height * 0.15), (38, 132, 124)),
        (int(height * 0.15), int(height * 0.30), (58, 162, 142)),
        (int(height * 0.30), int(height * 0.46), (92, 192, 158)),
        (int(height * 0.46), int(height * 0.62), (134, 216, 174)),
        (int(height * 0.62), hill_bot, (172, 232, 188)),
    ])
    # Feixes diagonais de luz solar atravessando o vidro da estufa
    rays = pygame.Surface((width, hill_bot), pygame.SRCALPHA)
    for rx in range(120, width, 310):
        pts = [(rx, 54), (rx + 96, 54), (rx - 40, hill_bot), (rx - 136, hill_bot)]
        pygame.draw.polygon(rays, (230, 255, 232, 28), pts)
    m2.blit(rays, (0, 0))
    # Estrutura de vidro e arcos metálicos
    for gx in range(0, width + 1, 160):
        pygame.draw.line(m2, (214, 246, 226), (gx, 56), (gx, hill_bot), 5)
        pygame.draw.line(m2, (42, 104, 88), (gx + 4, 56), (gx + 4, hill_bot), 2)
        if gx < width:
            arc_r = pygame.Rect(gx, 54, 160, 110)
            pygame.draw.arc(m2, (206, 242, 220), arc_r, 0, math.pi, 4)
    for gy in (int(height * 0.25), int(height * 0.44), int(height * 0.61)):
        pygame.draw.line(m2, (186, 232, 208), (0, gy), (width, gy), 3)
    for x in range(0, width, 8):
        hy = int((fence_y - 90) + math.sin(x * 0.0075) * 26)
        pygame.draw.rect(m2, (30, 98, 56), (x, hy, 8, hill_bot - hy))
        pygame.draw.rect(m2, (56, 142, 74), (x, hy, 8, 7))
    for tx in range(75, width, 160):
        _draw_pixel_tree(m2, tx, fence_y - 10, 26, 28, (22, 78, 44), (42, 124, 58), (88, 186, 82))
    for vx in range(60, width, 145):
        vlen = 52 + (vx % 52)
        pygame.draw.line(m2, (28, 96, 42), (vx, 56), (vx, 56 + vlen), 4)
        for vy in range(68, 56 + vlen, 14):
            pygame.draw.rect(m2, (82, 192, 76), (vx - 8, vy, 8, 6))
            pygame.draw.rect(m2, (56, 152, 56), (vx + 2, vy + 6, 8, 6))
    m2.blit(_tinted_fence_strip(bg_game, width, height, (214, 255, 222, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m2)

    # 3. Cebola — Horta do Pôr do Sol (sol gigante com raios + nuvens douradas + silhuetas)
    m3 = pygame.Surface((width, height))
    _draw_stepped_sky(m3, width, [
        (0, int(height * 0.14), (76, 42, 114)),
        (int(height * 0.14), int(height * 0.27), (142, 62, 118)),
        (int(height * 0.27), int(height * 0.40), (208, 96, 92)),
        (int(height * 0.40), int(height * 0.53), (242, 146, 86)),
        (int(height * 0.53), int(height * 0.65), (254, 194, 112)),
        (int(height * 0.65), hill_bot, (255, 226, 156)),
    ])
    # Halo do pôr do sol
    sun_x, sun_y = width // 2, fence_y - 44
    s_halo = pygame.Surface((320, 320), pygame.SRCALPHA)
    pygame.draw.circle(s_halo, (255, 212, 120, 48), (160, 160), 152)
    pygame.draw.circle(s_halo, (255, 232, 156, 72), (160, 160), 116)
    m3.blit(s_halo, (sun_x - 160, sun_y - 160))
    pygame.draw.circle(m3, (255, 232, 142), (sun_x, sun_y), 92)
    pygame.draw.circle(m3, (255, 248, 206), (sun_x, sun_y), 66)
    _draw_distant_cloud_band(m3, width, int(height * 0.33), (238, 128, 104), (255, 186, 122), seed=33)
    for x in range(0, width, 8):
        hy = int((fence_y - 78) + math.sin(x * 0.0055 + 0.4) * 26)
        pygame.draw.rect(m3, (108, 52, 92), (x, hy, 8, hill_bot - hy))
        pygame.draw.rect(m3, (154, 74, 104), (x, hy, 8, 5))
    for x in range(0, width, 8):
        hy = int((fence_y - 42) + math.sin(x * 0.0085 + 2.0) * 18)
        pygame.draw.rect(m3, (68, 34, 68), (x, hy, 8, hill_bot - hy))
        pygame.draw.rect(m3, (104, 50, 86), (x, hy, 8, 5))
    for tx in (int(width * 0.075), int(width * 0.24), width - int(width * 0.24), width - int(width * 0.08)):
        _draw_pixel_tree(m3, tx, fence_y - 10, 26, 24, (44, 22, 48), (68, 34, 66), (118, 56, 86))
    m3.blit(_tinted_fence_strip(bg_game, width, height, (255, 204, 178, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m3)

    # 4. Pimentão — Horta Vulcânica / Solo Ardente (vulcões com lava escorrendo + nuvens rubras)
    m4 = pygame.Surface((width, height))
    _draw_stepped_sky(m4, width, [
        (0, int(height * 0.15), (46, 16, 28)),
        (int(height * 0.15), int(height * 0.29), (96, 26, 34)),
        (int(height * 0.29), int(height * 0.44), (156, 46, 32)),
        (int(height * 0.44), int(height * 0.59), (214, 88, 36)),
        (int(height * 0.59), hill_bot, (248, 146, 52)),
    ])
    _draw_distant_cloud_band(m4, width, int(height * 0.25), (82, 30, 36), (132, 48, 40), seed=44)
    peaks = [
        [(0, hill_bot), (int(width * 0.16), fence_y - 254), (int(width * 0.36), hill_bot)],
        [(int(width * 0.24), hill_bot), (width // 2, fence_y - 290), (int(width * 0.76), hill_bot)],
        [(int(width * 0.62), hill_bot), (int(width * 0.84), fence_y - 264), (width, hill_bot)],
    ]
    for pts in peaks:
        pygame.draw.polygon(m4, (48, 18, 22), pts)
        tip = pts[1]
        pygame.draw.polygon(m4, (74, 28, 28), [tip, (tip[0] + 6, tip[1] + 90), pts[2]])
        pygame.draw.polygon(m4, (255, 134, 36), [tip, (tip[0] - 20, tip[1] + 28), (tip[0] + 20, tip[1] + 28)])
        pygame.draw.polygon(m4, (255, 224, 96), [tip, (tip[0] - 8, tip[1] + 18), (tip[0] + 8, tip[1] + 18)])
        # Veio de lava descendo o vulcão
        pygame.draw.line(m4, (255, 112, 32), (tip[0] - 4, tip[1] + 24), (tip[0] - 26, hill_bot - 40), 5)
        pygame.draw.line(m4, (255, 210, 82), (tip[0] - 4, tip[1] + 24), (tip[0] - 26, hill_bot - 40), 2)
    m4.blit(_tinted_fence_strip(bg_game, width, height, (255, 170, 142, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m4)

    # 5. Batata — Canteiro Subterrâneo / Raízes (estalactites + vigas + lanternas + cristais)
    m5 = pygame.Surface((width, height))
    _draw_stepped_sky(m5, width, [
        (0, int(height * 0.16), (34, 26, 48)),
        (int(height * 0.16), int(height * 0.33), (56, 40, 58)),
        (int(height * 0.33), int(height * 0.50), (84, 60, 58)),
        (int(height * 0.50), hill_bot, (116, 84, 64)),
    ])
    # Estalactites e raízes no teto
    rng5 = random.Random(55)
    for rx in range(24, width, 54):
        rh = rng5.randint(24, 64)
        pygame.draw.polygon(m5, (42, 28, 34), [(rx - 14, 54), (rx + 14, 54), (rx, 54 + rh)])
        pygame.draw.polygon(m5, (68, 48, 46), [(rx - 8, 54), (rx + 2, 54), (rx, 54 + rh - 6)])
    for lx in (int(width * 0.12), int(width * 0.31), width // 2, int(width * 0.69), int(width * 0.88)):
        pygame.draw.line(m5, (48, 34, 26), (lx, 54), (lx, 122), 3)
        glow = pygame.Surface((92, 92), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 206, 98, 58), (46, 46), 44)
        pygame.draw.circle(glow, (255, 236, 152, 72), (46, 46), 24)
        m5.blit(glow, (lx - 46, 82))
        pygame.draw.rect(m5, COL_OUTLINE, (lx - 9, 118, 18, 22))
        pygame.draw.rect(m5, (255, 220, 110), (lx - 6, 121, 12, 16))
    for x in range(0, width, 10):
        hy = int((fence_y - 68) + math.sin(x * 0.01 + 0.6) * 24)
        pygame.draw.rect(m5, (64, 44, 34), (x, hy, 10, hill_bot - hy))
        pygame.draw.rect(m5, (96, 68, 48), (x, hy, 10, 7))
    # Cristais brilhantes na caverna
    for frac in (0.14, 0.34, 0.64, 0.86):
        cx = int(width * frac)
        cy = fence_y - 26
        pygame.draw.polygon(m5, COL_OUTLINE, [(cx - 10, cy + 16), (cx, cy - 18), (cx + 10, cy + 16)])
        pygame.draw.polygon(m5, (92, 218, 236), [(cx - 7, cy + 14), (cx, cy - 14), (cx + 7, cy + 14)])
        pygame.draw.polygon(m5, (206, 250, 255), [(cx - 3, cy + 8), (cx, cy - 10), (cx + 2, cy + 8)])
    m5.blit(_tinted_fence_strip(bg_game, width, height, (226, 198, 168, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m5)

    # 6. Berinjela — Jardim Noturno Real (estrelas + lua cheia + castelo gótico ao fundo!)
    m6 = pygame.Surface((width, height))
    _draw_stepped_sky(m6, width, [
        (0, int(height * 0.16), (14, 12, 38)),
        (int(height * 0.16), int(height * 0.33), (24, 18, 62)),
        (int(height * 0.33), int(height * 0.50), (42, 26, 90)),
        (int(height * 0.50), hill_bot, (66, 38, 116)),
    ])
    moon_cx, moon_cy = width - 125, 134
    halo = pygame.Surface((160, 160), pygame.SRCALPHA)
    pygame.draw.circle(halo, (226, 216, 255, 42), (80, 80), 76)
    pygame.draw.circle(halo, (244, 238, 255, 64), (80, 80), 50)
    m6.blit(halo, (moon_cx - 80, moon_cy - 80))
    pygame.draw.circle(m6, COL_OUTLINE, (moon_cx, moon_cy), 38)
    pygame.draw.circle(m6, (244, 240, 220), (moon_cx, moon_cy), 34)
    pygame.draw.circle(m6, (214, 208, 186), (moon_cx + 10, moon_cy - 8), 8)
    pygame.draw.circle(m6, (214, 208, 186), (moon_cx - 12, moon_cy + 10), 6)
    rng = random.Random(42)
    for _ in range(96):
        sx = rng.randint(15, width - 15)
        sy = rng.randint(64, max(80, fence_y - 74))
        sz = rng.choice([2, 2, 3, 4])
        col = rng.choice([(255, 255, 240), (220, 206, 255), (255, 236, 168)])
        pygame.draw.rect(m6, col, (sx, sy, sz, sz))
    # Silhueta do Castelo Real do Lorde Berinjela ao centro-fundo
    cast_x = width // 2
    cast_y = fence_y - 38
    pygame.draw.rect(m6, (28, 16, 52), (cast_x - 110, cast_y - 90, 220, 110))
    for tx, th, tw in ((cast_x - 124, 136, 36), (cast_x - 52, 152, 34), (cast_x + 18, 152, 34), (cast_x + 88, 136, 36)):
        pygame.draw.rect(m6, (24, 14, 46), (tx, cast_y - th, tw, th + 20))
        pygame.draw.polygon(m6, (44, 22, 74), [(tx - 4, cast_y - th), (tx + tw // 2, cast_y - th - 28), (tx + tw + 4, cast_y - th)])
        # Janelinha iluminada
        pygame.draw.rect(m6, (248, 206, 88), (tx + tw // 2 - 4, cast_y - th + 24, 8, 14))
    for x in range(0, width, 8):
        hy = int((fence_y - 54) + math.sin(x * 0.0075) * 20)
        pygame.draw.rect(m6, (32, 20, 58), (x, hy, 8, hill_bot - hy))
        pygame.draw.rect(m6, (58, 36, 98), (x, hy, 8, 6))
    m6.blit(_tinted_fence_strip(bg_game, width, height, (184, 162, 236, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m6)

    return maps


# --- Plataformas / Blocos Sólidos da Arena (apoiados no chão em degraus!) ---
class ArenaPlatform:
    def __init__(self, rect, kind="hay_block", solid=True):
        self.rect = rect
        self.kind = kind
        self.solid = bool(solid)


def make_arena_platforms(width, ground_y):
    """
    Cria os 6 blocos sólidos apoiados no chão conforme o layout da arena:
    - Terraço duplo na esquerda (inferior 520x84 + superior 248x84)
    - Vale central aberto (520..948)
    - Bloco isolado centro-direita (948..1132)
    - Escada crescente de 3 degraus na direita (1236, 1336, 1436)
    """
    sx = width / 1536.0
    specs = [
        (0, 84, 520, "hay_block"),
        (0, 168, 248, "hay_block"),
        (948, 84, 184, "hay_block"),
        (1236, 84, 100, "hay_step"),
        (1336, 160, 100, "hay_step"),
        (1436, 236, 100, "hay_step"),
    ]
    out = []
    for x0, h_above, w, kind in specs:
        rx = int(round(x0 * sx))
        rw = int(round(w * sx))
        if x0 + w >= 1536:
            rw = width - rx
        out.append(ArenaPlatform(pygame.Rect(rx, ground_y - h_above, rw, h_above), kind=kind, solid=True))
    return out


def _draw_hay_module(surface, box, base_col, hi_col, dark_col, rope_col, knot_col, show_tufts=True):
    """Desenha um fardo de feno pixel-art amarrado com cordas duplas e fiapos."""
    pygame.draw.rect(surface, base_col, box)
    # Luz superior e sombra inferior do fardo
    pygame.draw.rect(surface, hi_col, (box.left + 3, box.top + 3, box.width - 6, 7))
    pygame.draw.rect(surface, dark_col, (box.left + 3, box.bottom - 9, box.width - 6, 6))

    # Textura de palha trançada em camadas horizontais determinísticas
    for ry in range(box.top + 14, box.bottom - 10, 10):
        offset = ((ry // 10) % 2) * 12
        for rx in range(box.left + 6 + offset, box.right - 14, 24):
            seg_w = min(14, box.right - 6 - rx)
            if seg_w > 3:
                col_s = hi_col if ((rx + ry) // 10) % 2 == 0 else dark_col
                pygame.draw.rect(surface, col_s, (rx, ry, seg_w, 3))

    # Cordas duplas verticais amarrando o fardo
    rope_xs = (
        (box.left + int(box.width * 0.25), box.left + int(box.width * 0.75))
        if box.width >= 90
        else (box.centerx,)
    )
    for rx in rope_xs:
        pygame.draw.rect(surface, COL_OUTLINE, (rx - 3, box.top + 1, 7, box.height - 2))
        pygame.draw.rect(surface, rope_col, (rx - 2, box.top + 2, 5, box.height - 4))
        pygame.draw.rect(surface, knot_col, (rx - 2, box.centery - 2, 5, 4))

    pygame.draw.rect(surface, COL_OUTLINE, box, 3)

    if show_tufts:
        for tx in range(box.left + 12, box.right - 12, 28):
            pygame.draw.rect(surface, COL_OUTLINE, (tx - 1, box.top - 4, 8, 5))
            pygame.draw.rect(surface, hi_col, (tx, box.top - 3, 6, 3))


def _draw_crate_module(surface, box, plank_mid, plank_hi, plank_dark, moss_col, moss_hi, is_top=True):
    """Caixote de madeira rústico com reforço diagonal e musgo da estufa no topo."""
    pygame.draw.rect(surface, plank_mid, box)
    pygame.draw.rect(surface, plank_hi, (box.left + 3, box.top + 3, box.width - 6, 6))
    pygame.draw.rect(surface, plank_dark, (box.left + 3, box.bottom - 8, box.width - 6, 5))
    for sy in range(box.top + 22, box.bottom - 10, 22):
        pygame.draw.line(surface, plank_dark, (box.left + 4, sy), (box.right - 4, sy), 2)
    pygame.draw.line(surface, plank_dark, (box.left + 8, box.top + 8), (box.right - 8, box.bottom - 8), 5)
    pygame.draw.line(surface, plank_hi, (box.left + 8, box.top + 8), (box.right - 8, box.bottom - 8), 2)
    # Moldura lateral e pregos
    pygame.draw.rect(surface, plank_dark, (box.left + 3, box.top + 3, 7, box.height - 6))
    pygame.draw.rect(surface, plank_dark, (box.right - 10, box.top + 3, 7, box.height - 6))
    for nx, ny in ((box.left + 5, box.top + 6), (box.right - 8, box.top + 6), (box.left + 5, box.bottom - 9), (box.right - 8, box.bottom - 9)):
        pygame.draw.rect(surface, COL_GOLD, (nx, ny, 3, 3))
    pygame.draw.rect(surface, COL_OUTLINE, box, 3)

    if is_top:
        pygame.draw.rect(surface, COL_OUTLINE, (box.left, box.top - 3, box.width, 9))
        pygame.draw.rect(surface, moss_col, (box.left + 2, box.top - 1, box.width - 4, 6))
        pygame.draw.rect(surface, moss_hi, (box.left + 4, box.top - 1, box.width - 8, 2))
        for gx in range(box.left + 10, box.right - 14, 24):
            dh = 6 if (gx // 24) % 2 == 0 else 9
            pygame.draw.rect(surface, COL_OUTLINE, (gx - 1, box.top + 5, 8, dh + 1))
            pygame.draw.rect(surface, moss_col, (gx, box.top + 5, 6, dh - 1))


def _draw_stone_module(surface, box, base_col, hi_col, dark_col, vein_col, vein_hi, cap_col=None, cap_hi=None, is_top=True):
    """Bloco facetado de basalto vulcânico ou pedra real com fissuras/frisos."""
    pygame.draw.rect(surface, base_col, box)
    pygame.draw.rect(surface, hi_col, (box.left + 3, box.top + 3, box.width - 6, 6))
    pygame.draw.rect(surface, dark_col, (box.left + 3, box.bottom - 9, box.width - 6, 6))
    # Assentamento de pedras internas
    mid_y = box.centery
    pygame.draw.line(surface, dark_col, (box.left + 4, mid_y), (box.right - 4, mid_y), 3)
    pygame.draw.line(surface, dark_col, (box.centerx, box.top + 6), (box.centerx, mid_y), 3)
    # Fissuras de lava ou frisos arcanos
    pygame.draw.line(surface, vein_col, (box.left + 14, box.top + 14), (box.centerx - 6, mid_y - 2), 3)
    pygame.draw.line(surface, vein_hi, (box.left + 15, box.top + 14), (box.centerx - 7, mid_y - 2), 1)
    pygame.draw.line(surface, vein_col, (box.centerx + 10, mid_y + 4), (box.right - 14, box.bottom - 12), 3)
    pygame.draw.line(surface, vein_hi, (box.centerx + 11, mid_y + 4), (box.right - 15, box.bottom - 12), 1)
    pygame.draw.rect(surface, COL_OUTLINE, box, 3)

    if is_top and cap_col is not None:
        pygame.draw.rect(surface, COL_OUTLINE, (box.left, box.top - 3, box.width, 8))
        pygame.draw.rect(surface, cap_col, (box.left + 2, box.top - 1, box.width - 4, 5))
        if cap_hi:
            pygame.draw.rect(surface, cap_hi, (box.left + 4, box.top - 1, box.width - 8, 2))


def draw_arena_platforms(surface, platforms, stage_index, ground_y, show_hitboxes=False):
    """Desenha os blocos sólidos apoiados no chão subdivididos em módulos temáticos por bioma."""
    biome = stage_index % 6
    for plat in platforms:
        r = plat.rect
        # Sombra de contato no chão quando apoiado no solo
        if r.bottom >= ground_y - 4:
            sh = pygame.Surface((r.width + 10, 12), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (14, 10, 8, 110), (0, 0, r.width + 10, 12))
            surface.blit(sh, (r.left - 5, ground_y - 5))

        rows = max(1, int(round(r.height / 80.0)))
        row_h_list = []
        rem_h = r.height
        for ri in range(rows):
            h_piece = rem_h if ri == rows - 1 else rem_h // (rows - ri)
            row_h_list.append(h_piece)
            rem_h -= h_piece

        cols = max(1, int(round(r.width / 118.0)))
        col_w_list = []
        rem_w = r.width
        for ci in range(cols):
            w_piece = rem_w if ci == cols - 1 else rem_w // (cols - ci)
            col_w_list.append(w_piece)
            rem_w -= w_piece

        cur_y = r.top
        for ri, bh in enumerate(row_h_list):
            is_top = ri == 0
            cur_x = r.left
            for ci, bw in enumerate(col_w_list):
                box = pygame.Rect(cur_x, cur_y, bw, bh)
                if biome == 0:
                    # 1. Horta Ensolarada: Blocos de Feno clássicos!
                    _draw_hay_module(
                        surface,
                        box,
                        (226, 178, 56),
                        (248, 214, 98),
                        (174, 124, 30),
                        (146, 72, 34),
                        (212, 122, 58),
                        show_tufts=is_top,
                    )
                elif biome == 1:
                    # 2. Estufa da Floresta: Caixotes de Madeira com Musgo
                    _draw_crate_module(
                        surface,
                        box,
                        (134, 90, 48),
                        (176, 126, 72),
                        (86, 54, 28),
                        (72, 194, 102),
                        (142, 238, 152),
                        is_top=is_top,
                    )
                elif biome == 2:
                    # 3. Horta do Pôr do Sol: Feno Dourado/Alaranjado
                    _draw_hay_module(
                        surface,
                        box,
                        (232, 146, 54),
                        (255, 198, 96),
                        (176, 90, 32),
                        (124, 48, 58),
                        (206, 98, 72),
                        show_tufts=is_top,
                    )
                elif biome == 3:
                    # 4. Vulcânica: Blocos de Basalto & Lava
                    _draw_stone_module(
                        surface,
                        box,
                        (58, 38, 42),
                        (88, 56, 58),
                        (36, 22, 26),
                        (242, 92, 34),
                        (255, 206, 82),
                        cap_col=(236, 82, 38),
                        cap_hi=(255, 176, 72),
                        is_top=is_top,
                    )
                elif biome == 4:
                    # 5. Subterrânea: Blocos Terrosos & Madeira com Raízes
                    _draw_crate_module(
                        surface,
                        box,
                        (114, 76, 46),
                        (154, 108, 68),
                        (74, 46, 28),
                        (176, 134, 72),
                        (226, 186, 114),
                        is_top=is_top,
                    )
                else:
                    # 6. Jardim Noturno Real: Pedra Real com Hera Roxa
                    _draw_stone_module(
                        surface,
                        box,
                        (72, 48, 104),
                        (106, 74, 146),
                        (44, 28, 68),
                        (164, 92, 214),
                        (248, 204, 88),
                        cap_col=(148, 86, 224),
                        cap_hi=(212, 162, 255),
                        is_top=is_top,
                    )
                cur_x += bw
            cur_y += bh

        if show_hitboxes:
            pygame.draw.rect(surface, COL_GOLD, r, 2)


def load_all_bosses(orig_enemy_surf, orig_proj_surf):
    """Carrega os 6 bosses na ordem: Cenoura, Brócolis, Cebola, Pimentão, Batata, Berinjela."""
    carrot_f0 = crop_and_scale(orig_enemy_surf, 152)
    carrot_f1 = pygame.transform.scale(carrot_f0, (carrot_f0.get_width() + 4, carrot_f0.get_height() - 4))
    carrot_proj = crop_and_scale(orig_proj_surf, 64)

    broc_f0, broc_f1 = make_broccoli_boss(0, 8), make_broccoli_boss(1, 8)
    broc_proj = make_broccoli_proj(5)

    onion_f0, onion_f1 = make_onion_boss(0, 8), make_onion_boss(1, 8)
    onion_proj = make_onion_proj(5)

    pep_f0, pep_f1 = make_pepper_boss(0, 8), make_pepper_boss(1, 8)
    pep_proj = make_pepper_proj(5)

    pot_f0, pot_f1 = make_potato_boss(0, 8), make_potato_boss(1, 8)
    pot_proj = make_potato_proj(5)

    egg_f0, egg_f1 = make_eggplant_boss(0, 8), make_eggplant_boss(1, 8)
    egg_proj = make_eggplant_proj(5)

    configs = [
        {
            "id": "carrot",
            "name": "CENOURA FURIOSA",
            "map_name": "Horta Ensolarada",
            "hp": 280,
            "speed": 130.0,
            "attack_interval": 1.05,
            "reward": 300,
            "pattern": "carrot",
            "accent": (244, 132, 34),
            "frames": [carrot_f0, carrot_f1],
            "proj_sprite": carrot_proj,
            "proj_kind": "carrot",
            "voice": "Fase 1! Cenoura Furiosa!",
            "chapter_title": "CAPÍTULO 1 — HORTA ENSOLARADA",
            "story_intro": "A manhã parecia calma, mas os vegetais se rebelaram! Atravesse 5 ondas de brotos e pulgões até encarar a Cenoura Furiosa.",
            "boss_quote": "NINGUÉM COLHE MINHAS RAÍZES SEM LUTAR!",
            "story_outro": "Horta Ensolarada salva! Siga a seta à direita rumo à Estufa da Floresta...",
        },
        {
            "id": "broccoli",
            "name": "REI BRÓCOLIS",
            "map_name": "Estufa da Floresta",
            "hp": 360,
            "speed": 145.0,
            "attack_interval": 1.15,
            "reward": 500,
            "pattern": "broccoli",
            "accent": (88, 206, 78),
            "frames": [broc_f0, broc_f1],
            "proj_sprite": broc_proj,
            "proj_kind": "broccoli",
            "voice": "Fase 2! Rei Brócolis!",
            "chapter_title": "CAPÍTULO 2 — ESTUFA DA FLORESTA",
            "story_intro": "Esporos verdes dominaram a estufa! Sobreviva às mariposas e couves-flores para enfrentar o Rei Brócolis.",
            "boss_quote": "MINHA COROA VERDE ESMAGARÁ SUA COLHEITA!",
            "story_outro": "Estufa purificada! Avance para o oeste rumo à Horta do Pôr do Sol...",
        },
        {
            "id": "onion",
            "name": "BARÃO CEBOLA",
            "map_name": "Horta do Pôr do Sol",
            "hp": 430,
            "speed": 160.0,
            "attack_interval": 1.05,
            "reward": 700,
            "pattern": "onion",
            "accent": (212, 134, 232),
            "frames": [onion_f0, onion_f1],
            "proj_sprite": onion_proj,
            "proj_kind": "onion",
            "voice": "Fase 3! Barão Cebola!",
            "chapter_title": "CAPÍTULO 3 — HORTA DO PÔR DO SOL",
            "story_intro": "O crepúsculo traz vespas rápidas e lágrimas ácidas! Vença as 5 ondas douradas antes do duelo contra o Barão Cebola.",
            "boss_quote": "MINHAS CAMADAS FARÃO ATÉ HERÓIS CHORAREM!",
            "story_outro": "Lágrimas secas! Siga adiante até as brasas da Horta Vulcânica...",
        },
        {
            "id": "pepper",
            "name": "GENERAL PIMENTÃO",
            "map_name": "Horta Vulcânica",
            "hp": 500,
            "speed": 185.0,
            "attack_interval": 0.92,
            "reward": 900,
            "pattern": "pepper",
            "accent": (248, 78, 52),
            "frames": [pep_f0, pep_f1],
            "proj_sprite": pep_proj,
            "proj_kind": "pepper",
            "voice": "Fase 4! General Pimentão!",
            "chapter_title": "CAPÍTULO 4 — HORTA VULCÂNICA",
            "story_intro": "Cinzas e pimentas incandescentes fervem no ar! Rompa a linha de fogo das 5 ondas e derrote o General Pimentão.",
            "boss_quote": "SINTA O FOGO ARDENTE DA MINHA ARTILHARIA!",
            "story_outro": "Chamas apagadas! Desça pelas trilhas até o Canteiro de Raízes...",
        },
        {
            "id": "potato",
            "name": "TITÃ BATATA",
            "map_name": "Canteiro de Raízes",
            "hp": 580,
            "speed": 140.0,
            "attack_interval": 1.15,
            "reward": 1200,
            "pattern": "potato",
            "accent": (228, 176, 98),
            "frames": [pot_f0, pot_f1],
            "proj_sprite": pot_proj,
            "proj_kind": "potato",
            "voice": "Fase 5! Titã Batata!",
            "chapter_title": "CAPÍTULO 5 — CANTEIRO DE RAÍZES",
            "story_intro": "Besouros blindados e mandiocas gigantes protegem o subsolo! Quebre as 5 ondas antes que o Titã Batata desperte.",
            "boss_quote": "SOU DURA NA QUEDA — PREPARE-SE PARA ROLAR!",
            "story_outro": "Falta pouco! Atravesse o portão rumo ao Jardim Noturno Real!",
        },
        {
            "id": "eggplant",
            "name": "LORDE BERINJELA",
            "map_name": "Jardim Noturno Real",
            "hp": 720,
            "speed": 205.0,
            "attack_interval": 0.88,
            "reward": 2000,
            "pattern": "eggplant",
            "accent": (176, 96, 242),
            "frames": [egg_f0, egg_f1],
            "proj_sprite": egg_proj,
            "proj_kind": "eggplant",
            "voice": "Chefe Final! Lorde Berinjela!",
            "chapter_title": "CAPÍTULO FINAL — JARDIM NOTURNO REAL",
            "story_intro": "Sob a lua cheia, o Lorde Berinjela comanda morcegos e guardas reais! Vença suas últimas 5 ondas e liberte toda a horta.",
            "boss_quote": "EU SOU O REI SOMBRIO DA HORTA — SEU FIM CHEGOU!",
            "story_outro": "Lorde Berinjela derrotado! A paz retornou a toda a fazenda!",
        },
    ]

    for cfg in configs:
        cfg["flash_frames"] = [_make_white_flash(f) for f in cfg["frames"]]
    return configs


def make_xp_gem_sprite(scale=3):
    """Cristal verde-ciano de XP estilo roguelike (Seraph's Last Stand)."""
    grid = [
        "...OO...",
        "..OCCO..",
        ".OCWWCO.",
        "OCWWCCDO",
        "OCCCCDDO",
        ".OCCDDO.",
        "..OCDO..",
        "...OO...",
    ]
    pal = {"O": COL_OUTLINE, "C": (72, 236, 198), "W": (236, 255, 248), "D": (24, 152, 134)}
    return _render_pixel_grid(grid, pal, scale)


def make_tiny_xp_gem_sprite(scale=2):
    """Cristal pequeno e apagado (+1 XP) deixado por itens esfarelados no chão."""
    grid = [
        "..OO..",
        ".OCCO.",
        "OCWWDO",
        "OCCDDO",
        ".OCDO.",
        "..OO..",
    ]
    pal = {"O": COL_OUTLINE, "C": (118, 196, 192), "W": (208, 240, 238), "D": (62, 118, 122)}
    return _render_pixel_grid(grid, pal, scale)


def make_orbital_sprite(scale=3):
    """Orbe guardião que gira ao redor do jogador destruindo ataques."""
    grid = [
        "..OOOO..",
        ".OCWWCO.",
        "OCWYYWCO",
        "OCYYYYCO",
        "OCCCCCDO",
        ".OCCDDO.",
        "..OOOO..",
    ]
    pal = {"O": COL_OUTLINE, "C": COL_CYAN, "W": COL_WHITE, "Y": COL_GOLD, "D": (24, 118, 178)}
    return _render_pixel_grid(grid, pal, scale)


def load_minion_sprites(orig_enemy_surf):
    """Mini-inimigos voadores para retrocompatibilidade."""
    mini_carrot = crop_and_scale(orig_enemy_surf, 56)
    mini_broc = make_broccoli_boss(0, 3)
    mini_onion = make_onion_boss(0, 3)
    mini_pepper = make_pepper_boss(0, 3)
    mini_potato = make_potato_boss(0, 3)
    mini_eggplant = make_eggplant_boss(0, 3)
    sprites = [mini_carrot, mini_broc, mini_onion, mini_pepper, mini_potato, mini_eggplant]
    return [(s, _make_white_flash(s)) for s in sprites]


def _make_aphid_sprite(scale=4):
    grid = [
        ".OO......OO.",
        "OWWO....OWWO",
        ".OWOOOOOOWO.",
        "..OGGGGGGO..",
        ".OGWOGGOWGO.",
        ".OGGGGGGGGO.",
        "..OGOMMOGO..",
        "...OOOOOO...",
    ]
    pal = {"O": COL_OUTLINE, "W": (224, 248, 255), "G": (106, 204, 68), "M": (32, 82, 26)}
    return _render_pixel_grid(grid, pal, scale)


def _make_radish_tank_sprite(scale=4):
    grid = [
        "...OG..GO...",
        "..OGLOOLGO..",
        "...OOOOOO...",
        "..OORRRROO..",
        ".ORWROORWRO.",
        "ORROOWWOORRO",
        "ORRRRRRRRRRO",
        "OORWWWWWWROO",
        ".OOWWWWWWO..",
        "..OOWWWWO...",
        "....OOOO....",
    ]
    pal = {
        "O": COL_OUTLINE,
        "G": (56, 156, 48),
        "L": (122, 218, 84),
        "R": (212, 42, 74),
        "W": (248, 236, 240),
    }
    return _render_pixel_grid(grid, pal, scale)


def _make_leaf_moth_sprite(scale=4):
    grid = [
        ".OOO....OOO.",
        "OGLLO..OLLGO",
        "OGGLOOOOOGGO",
        "OGGGOYYOGGGO",
        ".OGGOOOOGGO.",
        "..OOGGGGOO..",
        "....OOOO....",
    ]
    pal = {"O": COL_OUTLINE, "G": (56, 152, 62), "L": (144, 228, 92), "Y": COL_GOLD}
    return _render_pixel_grid(grid, pal, scale)


def _make_cauliflower_tank_sprite(scale=4):
    grid = [
        "...OOOOOO...",
        ".OOWWWWWWO..",
        "OWWWWWWWWWO.",
        "OWWOOOWWOOWO",
        "OWWROWOWROWO",
        "OWWWWWWWWWWO",
        ".OGGWWWWGGO.",
        ".OGLLGGLLGO.",
        "..OOGGGGOO..",
        "....OOOO....",
    ]
    pal = {
        "O": COL_OUTLINE,
        "W": (244, 242, 224),
        "R": (196, 42, 42),
        "G": (56, 148, 56),
        "L": (118, 206, 86),
    }
    return _render_pixel_grid(grid, pal, scale)


def _make_sunset_wasp_sprite(scale=4):
    grid = [
        "..OO....OO..",
        ".OWWO..OWWO.",
        "..OOOOOOOO..",
        ".OPPPYYPPPO.",
        "OOROYOOYOROO",
        "OYYYYPPYYYYO",
        ".OORRRRRROO.",
        "...OO..OO...",
    ]
    pal = {"O": COL_OUTLINE, "W": (255, 224, 192), "P": (162, 64, 178), "Y": COL_GOLD, "R": COL_RED}
    return _render_pixel_grid(grid, pal, scale)


def _make_garlic_tank_sprite(scale=4):
    grid = [
        ".....OO.....",
        "....OLLO....",
        "...OOWWOO...",
        "..OWWWWWWO..",
        ".OWWOOWWOOW.",
        "OWWWOOWWOWWO",
        "OWWCCCCCCWWO",
        ".OWWWWWWWWO.",
        "..OOWWWWOO..",
        "....OOOO....",
    ]
    pal = {"O": COL_OUTLINE, "L": (212, 168, 228), "W": (246, 236, 248), "C": (178, 128, 202)}
    return _render_pixel_grid(grid, pal, scale)


def _make_chili_spark_sprite(scale=4):
    grid = [
        "....OGGO....",
        "...OORROO...",
        "..ORWWWWRO..",
        "..ORYORYRO..",
        "..ORRRRRRO..",
        "...OORROO...",
        "....ORRO....",
        ".....OO.....",
    ]
    pal = {"O": COL_OUTLINE, "G": (72, 182, 56), "R": (236, 48, 32), "W": (255, 162, 86), "Y": COL_GOLD}
    return _render_pixel_grid(grid, pal, scale)


def _make_volcano_tank_sprite(scale=4):
    grid = [
        "....OGGO....",
        "..OORRRROO..",
        ".ORDDRRRDRO.",
        "ORROOWWOORRO",
        "OROYROOYRORO",
        "ORRRRRRRRRRO",
        ".ORFFRRFFRO.",
        "..OORRRROO..",
        "....OOOO....",
    ]
    pal = {"O": COL_OUTLINE, "G": (68, 162, 54), "R": (198, 34, 24), "D": (112, 18, 16), "W": COL_WHITE, "Y": COL_GOLD, "F": (255, 132, 28)}
    return _render_pixel_grid(grid, pal, scale)


def _make_root_beetle_sprite(scale=4):
    grid = [
        "..O......O..",
        ".OO.OOOO.OO.",
        "..OBBBBBBO..",
        ".OBYYBBYYBO.",
        "OBBDDDDDDBBO",
        "OBBDDDDDDBBO",
        ".OBBBBBBBBO.",
        "..O..OO..O..",
    ]
    pal = {"O": COL_OUTLINE, "B": (152, 92, 44), "D": (92, 52, 22), "Y": COL_GOLD}
    return _render_pixel_grid(grid, pal, scale)


def _make_cassava_tank_sprite(scale=4):
    grid = [
        "...OOGGOO...",
        "..OBBBBBBOO.",
        ".OBBDDDDDBBO",
        "OBROWWOOWRBO",
        "OBBBBBBBBBBO",
        "OBBDDDDDDBBO",
        ".OBBWWWWBBO.",
        "..OOBBBBOO..",
        "....OOOO....",
    ]
    pal = {"O": COL_OUTLINE, "G": (74, 164, 58), "B": (166, 114, 62), "D": (106, 68, 32), "R": COL_RED, "W": (238, 226, 198)}
    return _render_pixel_grid(grid, pal, scale)


def _make_garden_bat_sprite(scale=4):
    grid = [
        ".OO......OO.",
        "OPO.OOOO.OPO",
        "OPPOYOOYOPPO",
        "OPPPPPPPPPPO",
        ".OOPOMMOPOO.",
        "..OO....OO..",
    ]
    pal = {"O": COL_OUTLINE, "P": (118, 46, 162), "Y": COL_GOLD, "M": (244, 228, 255)}
    return _render_pixel_grid(grid, pal, scale)


def _make_royal_guard_sprite(scale=4):
    grid = [
        "...OYOOYO...",
        "...OYYYYO...",
        "..OOPPPPOO..",
        ".OPPRWWPPPO.",
        "OPPPPPPPPPPO",
        "OPOCCCCCCOPO",
        ".OPPPPPPPPO.",
        "..OODDDDOO..",
        "....OOOO....",
    ]
    pal = {"O": COL_OUTLINE, "Y": COL_GOLD, "P": (108, 42, 152), "R": COL_RED_LIGHT, "W": COL_WHITE, "C": COL_CYAN, "D": (54, 18, 82)}
    return _render_pixel_grid(grid, pal, scale)


def load_themed_stage_enemies(orig_enemy_surf):
    """Retorna 3 variações de inimigos temáticos para cada uma das 6 fases."""
    def _pack(eid, name, arch, surf, hp_m=1.0, spd_m=1.0, fire_m=1.0, score=35, xp=2):
        return {
            "id": eid,
            "name": name,
            "archetype": arch,
            "sprite": surf,
            "flash_sprite": _make_white_flash(surf),
            "hp_mult": hp_m,
            "speed_mult": spd_m,
            "fire_mult": fire_m,
            "score": score,
            "xp_gems": xp,
        }

    return [
        # Fase 0: Horta Ensolarada (Cenoura)
        [
            _pack("sprout_carrot", "Broto de Cenoura", "floater", crop_and_scale(orig_enemy_surf, 82), 0.95, 1.0, 1.0, 30, 2),
            _pack("winged_aphid", "Pulgão Alado", "zigzag", _make_aphid_sprite(6), 0.80, 1.32, 0.95, 35, 2),
            _pack("radish_tank", "Rabanete Robusto", "tank", _make_radish_tank_sprite(6), 1.65, 0.72, 1.25, 55, 3),
        ],
        # Fase 1: Estufa da Floresta (Brócolis)
        [
            _pack("spore_floret", "Florete Esporo", "floater", make_broccoli_boss(0, 5), 1.0, 1.0, 1.0, 35, 2),
            _pack("leaf_moth", "Mariposa Folha", "zigzag", _make_leaf_moth_sprite(6), 0.85, 1.38, 0.90, 40, 2),
            _pack("cauliflower_tank", "Couve-Flor Bruta", "tank", _make_cauliflower_tank_sprite(6), 1.75, 0.70, 1.30, 60, 3),
        ],
        # Fase 2: Horta do Pôr do Sol (Cebola)
        [
            _pack("weeping_onion", "Cebolinha Chorona", "floater", make_onion_boss(0, 5), 1.05, 1.02, 1.0, 40, 2),
            _pack("sunset_wasp", "Vespa do Ocaso", "diver", _make_sunset_wasp_sprite(6), 0.90, 1.35, 1.05, 50, 3),
            _pack("noble_garlic", "Alho Nobre", "tank", _make_garlic_tank_sprite(6), 1.85, 0.68, 1.30, 65, 3),
        ],
        # Fase 3: Horta Vulcânica (Pimentão)
        [
            _pack("ember_pepper", "Pimenta Brasa", "floater", make_pepper_boss(0, 5), 1.10, 1.06, 0.95, 45, 2),
            _pack("malagueta_dart", "Faísca Malagueta", "diver", _make_chili_spark_sprite(6), 0.95, 1.40, 1.0, 55, 3),
            _pack("volcano_mortar", "Pimentão Morteiro", "tank", _make_volcano_tank_sprite(6), 1.95, 0.66, 1.35, 75, 4),
        ],
        # Fase 4: Canteiro de Raízes (Batata)
        [
            _pack("stone_spud", "Batatinha Pedra", "floater", make_potato_boss(0, 5), 1.15, 0.96, 1.0, 50, 3),
            _pack("root_beetle", "Besouro Raiz", "diver", _make_root_beetle_sprite(6), 1.05, 1.32, 1.05, 60, 3),
            _pack("armored_cassava", "Mandioca Blindada", "tank", _make_cassava_tank_sprite(6), 2.10, 0.64, 1.35, 80, 4),
        ],
        # Fase 5: Jardim Noturno Real (Berinjela)
        [
            _pack("specter_eggplant", "Espectro Berinjela", "floater", make_eggplant_boss(0, 5), 1.20, 1.08, 0.92, 60, 3),
            _pack("garden_bat", "Morcego da Horta", "diver", _make_garden_bat_sprite(6), 1.05, 1.44, 0.95, 65, 3),
            _pack("royal_guard", "Guarda Real", "tank", _make_royal_guard_sprite(6), 2.25, 0.68, 1.30, 90, 4),
        ],
    ]
