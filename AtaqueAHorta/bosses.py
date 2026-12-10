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
            for x in range(0, width, 8):
                pygame.draw.rect(surf, col, (x, y0 - 4, 4, 4))


def build_stage_maps(width, height, bg_game):
    """Constrói os 6 mapas pixel-art em resolução widescreen (com cerca proporcional)."""
    maps = []
    fence_y = height - 144
    hill_bot = fence_y + 22

    # 1. Cenoura — Horta Ensolarada (céu sólido fiel + cerca original sem esticar)
    m1 = pygame.Surface((width, height))
    m1.fill((52, 134, 182))
    m1.blit(_tinted_fence_strip(bg_game, width, height, None, fence_y=fence_y), (0, fence_y))
    maps.append(m1)

    # 2. Brócolis — Estufa da Floresta
    m2 = pygame.Surface((width, height))
    _draw_stepped_sky(m2, width, [
        (0, 130, (54, 152, 134)),
        (130, 260, (78, 178, 148)),
        (260, 390, (118, 204, 164)),
        (390, hill_bot, (164, 224, 182)),
    ])
    for gx in range(0, width + 1, 128):
        pygame.draw.line(m2, (210, 242, 222), (gx, 58), (gx, hill_bot), 4)
        pygame.draw.line(m2, (46, 108, 92), (gx + 3, 58), (gx + 3, hill_bot), 2)
    for gy in (165, 295, 420):
        pygame.draw.line(m2, (196, 234, 212), (0, gy), (width, gy), 3)
    for x in range(0, width, 8):
        hy = int((fence_y - 78) + math.sin(x * 0.0085) * 26)
        pygame.draw.rect(m2, (36, 112, 62), (x, hy, 8, hill_bot - hy))
        pygame.draw.rect(m2, (62, 148, 78), (x, hy, 8, 8))
    for tx in range(85, width, 185):
        pygame.draw.circle(m2, (28, 86, 46), (tx, fence_y - 28), 44)
        pygame.draw.circle(m2, (48, 134, 62), (tx - 6, fence_y - 36), 34)
    for vx in range(70, width, 165):
        vlen = 48 + (vx % 45)
        pygame.draw.line(m2, (32, 102, 44), (vx, 58), (vx, 58 + vlen), 4)
        for vy in range(72, 58 + vlen, 16):
            pygame.draw.rect(m2, (82, 184, 72), (vx - 8, vy, 8, 6))
            pygame.draw.rect(m2, (62, 152, 58), (vx + 2, vy + 6, 8, 6))
    m2.blit(_tinted_fence_strip(bg_game, width, height, (220, 255, 225, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m2)

    # 3. Cebola — Horta do Pôr do Sol
    m3 = pygame.Surface((width, height))
    _draw_stepped_sky(m3, width, [
        (0, 120, (98, 54, 128)),
        (120, 225, (164, 74, 122)),
        (225, 330, (226, 112, 92)),
        (330, 430, (248, 166, 94)),
        (430, hill_bot, (254, 214, 134)),
    ])
    pygame.draw.circle(m3, (255, 236, 156), (width // 2, fence_y - 26), 96)
    pygame.draw.circle(m3, (255, 248, 206), (width // 2, fence_y - 26), 70)
    for x in range(0, width, 8):
        hy = int((fence_y - 50) + math.sin(x * 0.0065 + 1.2) * 24)
        pygame.draw.rect(m3, (88, 46, 84), (x, hy, 8, hill_bot - hy))
        pygame.draw.rect(m3, (124, 62, 98), (x, hy, 8, 6))
    m3.blit(_tinted_fence_strip(bg_game, width, height, (255, 208, 186, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m3)

    # 4. Pimentão — Horta Vulcânica / Solo Ardente
    m4 = pygame.Surface((width, height))
    _draw_stepped_sky(m4, width, [
        (0, 120, (56, 20, 32)),
        (120, 230, (108, 30, 36)),
        (230, 340, (168, 52, 34)),
        (340, 445, (218, 94, 38)),
        (445, hill_bot, (246, 148, 54)),
    ])
    peaks = [
        [(0, hill_bot), (int(width * 0.16), 340), (int(width * 0.35), hill_bot)],
        [(int(width * 0.25), hill_bot), (width // 2, 310), (int(width * 0.74), hill_bot)],
        [(int(width * 0.62), hill_bot), (int(width * 0.84), 330), (width, hill_bot)],
    ]
    for pts in peaks:
        pygame.draw.polygon(m4, (58, 22, 24), pts)
        tip = pts[1]
        pygame.draw.polygon(m4, (255, 134, 36), [tip, (tip[0] - 18, tip[1] + 24), (tip[0] + 18, tip[1] + 24)])
    m4.blit(_tinted_fence_strip(bg_game, width, height, (255, 176, 150, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m4)

    # 5. Batata — Canteiro Subterrâneo / Raízes
    m5 = pygame.Surface((width, height))
    _draw_stepped_sky(m5, width, [
        (0, 130, (44, 34, 58)),
        (130, 260, (66, 48, 68)),
        (260, 390, (94, 68, 66)),
        (390, hill_bot, (124, 90, 70)),
    ])
    for lx in (int(width * 0.12), int(width * 0.31), width // 2, int(width * 0.69), int(width * 0.88)):
        pygame.draw.line(m5, (52, 38, 30), (lx, 58), (lx, 122), 3)
        glow = pygame.Surface((68, 68), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 212, 108, 60), (34, 34), 32)
        m5.blit(glow, (lx - 34, 92))
        pygame.draw.rect(m5, COL_OUTLINE, (lx - 9, 118, 18, 22))
        pygame.draw.rect(m5, (255, 220, 110), (lx - 6, 121, 12, 16))
    for x in range(0, width, 10):
        hy = int((fence_y - 60) + math.sin(x * 0.01 + 0.6) * 22)
        pygame.draw.rect(m5, (72, 50, 38), (x, hy, 10, hill_bot - hy))
        pygame.draw.rect(m5, (104, 74, 52), (x, hy, 10, 8))
    m5.blit(_tinted_fence_strip(bg_game, width, height, (232, 206, 178, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m5)

    # 6. Berinjela — Jardim Noturno Real (Chefão Final!)
    m6 = pygame.Surface((width, height))
    _draw_stepped_sky(m6, width, [
        (0, 130, (16, 14, 42)),
        (130, 260, (28, 22, 66)),
        (260, 390, (46, 30, 94)),
        (390, hill_bot, (68, 42, 118)),
    ])
    moon_cx, moon_cy = width - 115, 130
    halo = pygame.Surface((130, 130), pygame.SRCALPHA)
    pygame.draw.circle(halo, (226, 216, 255, 48), (65, 65), 62)
    m6.blit(halo, (moon_cx - 65, moon_cy - 65))
    pygame.draw.circle(m6, COL_OUTLINE, (moon_cx, moon_cy), 38)
    pygame.draw.circle(m6, (242, 238, 218), (moon_cx, moon_cy), 34)
    pygame.draw.circle(m6, (214, 208, 186), (moon_cx + 10, moon_cy - 8), 8)
    pygame.draw.circle(m6, (214, 208, 186), (moon_cx - 12, moon_cy + 10), 6)
    rng = random.Random(42)
    for _ in range(72):
        sx = rng.randint(15, width - 15)
        sy = rng.randint(68, fence_y - 70)
        sz = rng.choice([2, 2, 3, 4])
        col = rng.choice([(255, 255, 240), (220, 206, 255), (255, 236, 168)])
        pygame.draw.rect(m6, col, (sx, sy, sz, sz))
    for x in range(0, width, 8):
        hy = int((fence_y - 56) + math.sin(x * 0.0075) * 22)
        pygame.draw.rect(m6, (34, 22, 62), (x, hy, 8, hill_bot - hy))
        pygame.draw.rect(m6, (62, 40, 102), (x, hy, 8, 6))
    m6.blit(_tinted_fence_strip(bg_game, width, height, (186, 166, 236, 255), fence_y=fence_y), (0, fence_y))
    maps.append(m6)

    return maps


# --- Plataformas da Arena (objetos puláveis para subir e descer!) ---
class ArenaPlatform:
    def __init__(self, rect, kind="crates"):
        self.rect = rect
        self.kind = kind


def make_arena_platforms(width, ground_y):
    """Cria 3 plataformas abertas com boa altura para pular e circular livremente por baixo."""
    return [
        ArenaPlatform(pygame.Rect(150, ground_y - 148, 224, 24), kind="crates"),
        ArenaPlatform(pygame.Rect(width - 374, ground_y - 148, 224, 24), kind="crates"),
        ArenaPlatform(pygame.Rect(width // 2 - 128, ground_y - 266, 256, 22), kind="bridge"),
    ]


def draw_arena_platforms(surface, platforms, stage_index, ground_y, show_hitboxes=False):
    """Desenha plataformas flutuantes em pixel-art sem postes fechando o chão."""
    stage_accents = [
        (114, 188, 66),   # 1. Horta Ensolarada (folha verde)
        (82, 208, 118),   # 2. Estufa (musgo vivo)
        (244, 162, 82),   # 3. Pôr do Sol (dourado quente)
        (236, 78, 48),    # 4. Vulcânica (brasa rubra)
        (196, 146, 86),   # 5. Subterrânea (madeira clara)
        (168, 96, 236),   # 6. Jardim Noturno (real roxo)
    ]
    accent = stage_accents[stage_index % len(stage_accents)]

    for plat in platforms:
        r = plat.rect
        if plat.kind == "crates":
            # Mãos-francesas curtas sob a plataforma (deixam o chão totalmente livre!)
            for bx, sign in ((r.left + 12, 1), (r.right - 26, -1)):
                pts = [
                    (bx, r.bottom - 1),
                    (bx + 14, r.bottom - 1),
                    (bx + (14 if sign < 0 else 4), r.bottom + 18),
                    (bx + (10 if sign < 0 else 0), r.bottom + 18),
                ]
                pygame.draw.polygon(surface, COL_WOOD_DARK, pts)
                pygame.draw.polygon(surface, COL_OUTLINE, pts, 2)

            # Prancha superior de madeira
            pygame.draw.rect(surface, (18, 12, 8), r.move(0, 4))
            pygame.draw.rect(surface, COL_WOOD_MID, r)
            pygame.draw.rect(surface, COL_WOOD_LIGHT, (r.left + 3, r.top + 3, r.width - 6, 5))
            pygame.draw.rect(surface, COL_WOOD_DARK, (r.left + 3, r.bottom - 6, r.width - 6, 4))
            pygame.draw.rect(surface, COL_OUTLINE, r, 3)

            # Divisórias das tábuas + pregos dourados
            for sx in range(r.left + 56, r.right - 20, 56):
                pygame.draw.line(surface, COL_OUTLINE, (sx, r.top + 3), (sx, r.bottom - 3), 2)
            for nx in (r.left + 12, r.right - 16):
                pygame.draw.rect(surface, COL_OUTLINE, (nx - 1, r.top + 8, 6, 6))
                pygame.draw.rect(surface, COL_GOLD, (nx, r.top + 9, 4, 4))

            # Tufinho de folha/detalhe temático na borda
            for lx in (r.left + 18, r.right - 32):
                pygame.draw.rect(surface, COL_OUTLINE, (lx - 1, r.top + 1, 14, 6))
                pygame.draw.rect(surface, accent, (lx, r.top + 2, 12, 4))
        else:
            # Ponte suspensa de treliça da horta (suportes curtos decorativos + vinhas)
            for bx in (r.left + 14, r.right - 26):
                corbel = pygame.Rect(bx, r.bottom - 1, 12, 12)
                pygame.draw.rect(surface, COL_WOOD_DARK, corbel)
                pygame.draw.rect(surface, COL_OUTLINE, corbel, 2)

            pygame.draw.rect(surface, (18, 12, 8), r.move(0, 4))
            pygame.draw.rect(surface, (134, 72, 28), r)
            pygame.draw.rect(surface, COL_WOOD_LIGHT, (r.left + 3, r.top + 3, r.width - 6, 5))
            pygame.draw.rect(surface, accent, (r.left + 6, r.bottom - 6, r.width - 12, 3))
            pygame.draw.rect(surface, COL_OUTLINE, r, 3)

            for sx in range(r.left + 48, r.right - 20, 48):
                pygame.draw.line(surface, COL_OUTLINE, (sx, r.top + 3), (sx, r.bottom - 3), 2)

            # Vinhas decorativas curtas nas pontas
            for vx in (r.left + 8, r.right - 16):
                pygame.draw.rect(surface, COL_OUTLINE, (vx - 2, r.bottom, 10, 12))
                pygame.draw.rect(surface, accent, (vx, r.bottom + 1, 6, 9))

        if show_hitboxes:
            pygame.draw.rect(surface, COL_GOLD, (r.left, r.top, r.width, 6), 2)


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
            _pack("sprout_carrot", "Broto de Cenoura", "floater", crop_and_scale(orig_enemy_surf, 64), 0.95, 1.0, 1.0, 30, 2),
            _pack("winged_aphid", "Pulgão Alado", "zigzag", _make_aphid_sprite(5), 0.80, 1.32, 0.95, 35, 2),
            _pack("radish_tank", "Rabanete Robusto", "tank", _make_radish_tank_sprite(5), 1.65, 0.72, 1.25, 55, 3),
        ],
        # Fase 1: Estufa da Floresta (Brócolis)
        [
            _pack("spore_floret", "Florete Esporo", "floater", make_broccoli_boss(0, 4), 1.0, 1.0, 1.0, 35, 2),
            _pack("leaf_moth", "Mariposa Folha", "zigzag", _make_leaf_moth_sprite(5), 0.85, 1.38, 0.90, 40, 2),
            _pack("cauliflower_tank", "Couve-Flor Bruta", "tank", _make_cauliflower_tank_sprite(5), 1.75, 0.70, 1.30, 60, 3),
        ],
        # Fase 2: Horta do Pôr do Sol (Cebola)
        [
            _pack("weeping_onion", "Cebolinha Chorona", "floater", make_onion_boss(0, 4), 1.05, 1.02, 1.0, 40, 2),
            _pack("sunset_wasp", "Vespa do Ocaso", "diver", _make_sunset_wasp_sprite(5), 0.90, 1.35, 1.05, 50, 3),
            _pack("noble_garlic", "Alho Nobre", "tank", _make_garlic_tank_sprite(5), 1.85, 0.68, 1.30, 65, 3),
        ],
        # Fase 3: Horta Vulcânica (Pimentão)
        [
            _pack("ember_pepper", "Pimenta Brasa", "floater", make_pepper_boss(0, 4), 1.10, 1.06, 0.95, 45, 2),
            _pack("malagueta_dart", "Faísca Malagueta", "diver", _make_chili_spark_sprite(5), 0.95, 1.40, 1.0, 55, 3),
            _pack("volcano_mortar", "Pimentão Morteiro", "tank", _make_volcano_tank_sprite(5), 1.95, 0.66, 1.35, 75, 4),
        ],
        # Fase 4: Canteiro de Raízes (Batata)
        [
            _pack("stone_spud", "Batatinha Pedra", "floater", make_potato_boss(0, 4), 1.15, 0.96, 1.0, 50, 3),
            _pack("root_beetle", "Besouro Raiz", "diver", _make_root_beetle_sprite(5), 1.05, 1.32, 1.05, 60, 3),
            _pack("armored_cassava", "Mandioca Blindada", "tank", _make_cassava_tank_sprite(5), 2.10, 0.64, 1.35, 80, 4),
        ],
        # Fase 5: Jardim Noturno Real (Berinjela)
        [
            _pack("specter_eggplant", "Espectro Berinjela", "floater", make_eggplant_boss(0, 4), 1.20, 1.08, 0.92, 60, 3),
            _pack("garden_bat", "Morcego da Horta", "diver", _make_garden_bat_sprite(5), 1.05, 1.44, 0.95, 65, 3),
            _pack("royal_guard", "Guarda Real", "tank", _make_royal_guard_sprite(5), 2.25, 0.68, 1.30, 90, 4),
        ],
    ]
