from collections import deque
import math
import random
import pygame

from pixel_art import (
    COL_CREAM,
    COL_CYAN,
    COL_CYAN_DARK,
    COL_GOLD,
    COL_GOLD_DARK,
    COL_GREEN,
    COL_GREEN_DARK,
    COL_GREEN_LIGHT,
    COL_MUTED,
    COL_OUTLINE,
    COL_RED,
    COL_RED_DARK,
    COL_RED_LIGHT,
    COL_WHITE,
    COL_WOOD_DARK,
    COL_WOOD_LIGHT,
    COL_WOOD_MID,
    _render_pixel_grid,
    draw_pixel_cloud,
    draw_text_outlined,
)


# --- Ícones Pixel-Art para os Botões e Decorações do Menu ---
def make_trophy_icon(scale=2):
    grid = [
        "..OOOOOOOO..",
        ".OYYYYYYYYO.",
        "OOYWWYYYYYOO",
        "O.OYYYYYYO.O",
        "OO.OYYYYO.OO",
        "...OOYYOO...",
        ".....OO.....",
        "....OYYO....",
        "...OYYYYO...",
        "..OOOOOOOO..",
    ]
    pal = {"O": COL_OUTLINE, "Y": COL_GOLD, "W": (255, 252, 200)}
    return _render_pixel_grid(grid, pal, scale)


def make_mic_icon(scale=2):
    grid = [
        "...OOOO...",
        "..OWWWWO..",
        "..OWCCWO..",
        "..OWCCWO..",
        "..OWWWWO..",
        ".O.OOOO.O.",
        ".O......O.",
        "..OOOOOO..",
        "....OO....",
        "..OOOOOO..",
    ]
    pal = {"O": COL_OUTLINE, "W": COL_WHITE, "C": COL_CYAN}
    return _render_pixel_grid(grid, pal, scale)


def make_play_icon(scale=2):
    grid = [
        ".OO.......",
        ".OYYO.....",
        ".OYWYYO...",
        ".OYWWYYYO.",
        ".OYWWYYYO.",
        ".OYWYYO...",
        ".OYYO.....",
        ".OO.......",
    ]
    pal = {"O": COL_OUTLINE, "Y": COL_WHITE, "W": (235, 255, 210)}
    return _render_pixel_grid(grid, pal, scale)


def make_book_icon(scale=2):
    grid = [
        ".OOOOOOOO.",
        "OBBWWWWBBO",
        "OBWBBBBWBO",
        "OBWWWWWWBO",
        "OBWBBBBWBO",
        "OBWWWWWWBO",
        "OBBWWWWBBO",
        ".OOOOOOOO.",
    ]
    pal = {"O": COL_OUTLINE, "B": COL_WOOD_LIGHT, "W": COL_CREAM}
    return _render_pixel_grid(grid, pal, scale)


def make_speaker_icon(muted=False, scale=2):
    if muted:
        grid = [
            "...OO.....",
            "..OWO..R.R",
            "OOWWO...R.",
            "OWWWO..R.R",
            "OOWWO.....",
            "..OWO.....",
            "...OO.....",
        ]
    else:
        grid = [
            "...OO..C..",
            "..OWO...C.",
            "OOWWO.C..C",
            "OWWWO..C.C",
            "OOWWO.C..C",
            "..OWO...C.",
            "...OO..C..",
        ]
    pal = {"O": COL_OUTLINE, "W": COL_CREAM, "C": COL_GOLD, "R": COL_RED_LIGHT}
    return _render_pixel_grid(grid, pal, scale)


def make_gear_icon(scale=2):
    grid = [
        "...OO.OO...",
        ".O.OOOOO.O.",
        ".OOOOOOOOO.",
        "OOWWOOOWWOO",
        "OOWO...OWOO",
        "OOWWOOOWWOO",
        ".OOOOOOOOO.",
        ".O.OOOOO.O.",
        "...OO.OO...",
    ]
    pal = {"O": COL_OUTLINE, "W": COL_GOLD}
    return _render_pixel_grid(grid, pal, scale)


def make_leaf_cluster(flip=False, scale=3):
    grid = [
        "..OOO.....",
        ".OGGGO....",
        "OGLLGGO...",
        "OGGGGOOO..",
        ".OOOGGGGO.",
        "...OGLGGO.",
        "....OOOO..",
    ]
    pal = {"O": COL_OUTLINE, "G": (56, 148, 42), "L": (122, 212, 74)}
    surf = _render_pixel_grid(grid, pal, scale)
    return pygame.transform.flip(surf, True, False) if flip else surf


def make_hat_icon(scale=2):
    grid = [
        "....OOOO....",
        "...OYYYYO...",
        "..OYYYYYYO..",
        "..ORRRRRRO..",
        "OOYYYYYYYYOO",
        "OYYYYYYYYYYO",
        ".OOOOOOOOOO.",
    ]
    pal = {"O": COL_OUTLINE, "Y": COL_GOLD, "R": COL_RED}
    return _render_pixel_grid(grid, pal, scale)


def make_spoils_icon(scale=2):
    grid = [
        "...OO...",
        "..OYYO..",
        ".OYWWYO.",
        "OYYYYYYO",
        "OYYDDYYO",
        ".OYYYYO.",
        "..OYYO..",
        "...OO...",
    ]
    pal = {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE, "D": (196, 134, 24)}
    return _render_pixel_grid(grid, pal, scale)


def extract_title_logo(start_screen_surface):
    """Extrai o logo original 'ATAQUE DA HORTA' do startScreen.png com fundo transparente limpo."""
    sub = start_screen_surface.subsurface(pygame.Rect(210, 40, 580, 300)).copy().convert_alpha()
    w, h = sub.get_size()

    def is_sky(c):
        r, g, b, _a = c
        return b > r + 38 and b > g + 14 and r < 115

    visited = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if not visited[idx] and is_sky(sub.get_at((x, y))):
                visited[idx] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if not visited[idx] and is_sky(sub.get_at((x, y))):
                visited[idx] = 1
                q.append((x, y))

    while q:
        x, y = q.popleft()
        sub.set_at((x, y), (0, 0, 0, 0))
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx] and is_sky(sub.get_at((nx, ny))):
                    visited[idx] = 1
                    q.append((nx, ny))

    # Remove o céu azul de dentro das letras fechadas (O, A, Q, D, R)
    for y in range(h):
        for x in range(w):
            c = sub.get_at((x, y))
            if c[3] > 0 and is_sky(c):
                sub.set_at((x, y), (0, 0, 0, 0))

    # Remove leve franja azulada externa de 1px
    fringe = []
    for y in range(h):
        for x in range(w):
            c = sub.get_at((x, y))
            if c[3] > 0 and c[2] > c[0] + 22 and c[2] > c[1] + 8 and c[0] < 130:
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and sub.get_at((nx, ny))[3] == 0:
                        fringe.append((x, y))
                        break
    for x, y in fringe:
        sub.set_at((x, y), (0, 0, 0, 0))

    bbox = sub.get_bounding_rect()
    logo = sub.subsurface(bbox).copy()

    # Gera sombra escura macia compatível para flutuação
    shadow = logo.copy()
    shadow.fill((20, 32, 48, 125), special_flags=pygame.BLEND_RGBA_MULT)
    return logo, shadow


def _build_pixel_sky_and_hills(width, height, bg_game_surface):
    """Pré-renderiza o céu ensolarado em faixas pixeladas + colinas + celeiro + cerca proporcional."""
    surf = pygame.Surface((width, height))
    fence_y = height - 144
    hill_bot = fence_y + 22

    # 1. Céu em degraus 16-bit (alegre e luminoso)
    sky_bands = [
        (0, 90, (42, 134, 198)),
        (90, 185, (56, 152, 212)),
        (185, 280, (76, 172, 226)),
        (280, 365, (108, 192, 236)),
        (365, 445, (148, 214, 244)),
        (445, hill_bot, (186, 232, 240)),
    ]
    for y0, y1, col in sky_bands:
        pygame.draw.rect(surf, col, (0, y0, width, y1 - y0))
        if y0 > 0:
            for x in range(0, width, 8):
                pygame.draw.rect(surf, col, (x, y0 - 4, 4, 4))

    # 2. Colina distante (verde azulado suave, blocos pixelados de 6px)
    px = 6
    for x in range(0, width, px):
        h_y = int((fence_y - 78) + math.sin(x * 0.0055 + 0.5) * 28 + math.cos(x * 0.011) * 10)
        h_y = (h_y // px) * px
        pygame.draw.rect(surf, (92, 172, 118), (x, h_y, px, hill_bot - h_y))
        pygame.draw.rect(surf, (118, 194, 134), (x, h_y, px, px))

    # 3. Celeiro fofo em pixel-art plantado firmemente na colina esquerda
    bx, by = 148, 444
    roof_pts = [(bx - 6, by + 26), (bx + 36, by), (bx + 78, by + 26)]
    pygame.draw.polygon(surf, COL_OUTLINE, [(p[0], p[1] - 2) for p in roof_pts])
    pygame.draw.polygon(surf, (152, 42, 34), roof_pts)
    pygame.draw.polygon(surf, (196, 58, 44), [(bx, by + 24), (bx + 36, by + 4), (bx + 72, by + 24)])
    pygame.draw.rect(surf, COL_OUTLINE, (bx + 2, by + 24, 68, 48))
    pygame.draw.rect(surf, (196, 48, 40), (bx + 5, by + 26, 62, 44))
    pygame.draw.rect(surf, (224, 72, 58), (bx + 5, by + 26, 18, 44))
    pygame.draw.rect(surf, COL_CREAM, (bx + 24, by + 42, 24, 28))
    pygame.draw.rect(surf, (142, 36, 30), (bx + 27, by + 45, 18, 22))
    pygame.draw.line(surf, COL_CREAM, (bx + 27, by + 45), (bx + 44, by + 66), 2)
    pygame.draw.line(surf, COL_CREAM, (bx + 44, by + 45), (bx + 27, by + 66), 2)
    pygame.draw.rect(surf, COL_CREAM, (bx + 31, by + 16, 10, 10))
    pygame.draw.rect(surf, (68, 48, 40), (bx + 33, by + 18, 6, 6))

    # 4. Colina intermediária (verde vivo da horta)
    for x in range(0, width, px):
        h_y = int((fence_y - 38) + math.sin(x * 0.0072 + 2.4) * 20 + math.sin(x * 0.018) * 6)
        h_y = (h_y // px) * px
        pygame.draw.rect(surf, (64, 152, 58), (x, h_y, px, hill_bot - h_y))
        pygame.draw.rect(surf, (104, 188, 72), (x, h_y, px, px))

    # 5. Árvores pixel-art fofas nas colinas
    for tx, ty, sc in ((58, 512, 1.0), (295, 520, 0.85), (970, 516, 0.9), (1222, 508, 1.05)):
        tw, th = int(12 * sc), int(26 * sc)
        pygame.draw.rect(surf, COL_OUTLINE, (tx - tw // 2 - 2, ty - 2, tw + 4, th + 4))
        pygame.draw.rect(surf, COL_WOOD_DARK, (tx - tw // 2, ty, tw, th))
        r1 = int(20 * sc)
        pygame.draw.circle(surf, COL_OUTLINE, (tx, ty - 8), r1 + 3)
        pygame.draw.circle(surf, (46, 128, 42), (tx, ty - 8), r1)
        pygame.draw.circle(surf, (88, 178, 62), (tx - 4, ty - 13), max(4, r1 - 6))
        pygame.draw.circle(surf, (132, 212, 82), (tx - 7, ty - 17), max(3, r1 - 12))

    # 6. Torre fixa do Moinho de Vento à direita (as pás giram ao vivo!)
    mx, my = width - 175, 500
    tower_pts = [(mx - 18, my + 48), (mx - 11, my - 26), (mx + 11, my - 26), (mx + 18, my + 48)]
    pygame.draw.polygon(surf, COL_OUTLINE, [(mx - 21, my + 50), (mx - 14, my - 29), (mx + 14, my - 29), (mx + 21, my + 50)])
    pygame.draw.polygon(surf, (198, 134, 68), tower_pts)
    pygame.draw.polygon(surf, (232, 174, 102), [(mx - 14, my + 46), (mx - 9, my - 24), (mx, my - 24), (mx - 2, my + 46)])
    pygame.draw.polygon(surf, COL_OUTLINE, [(mx - 17, my - 24), (mx, my - 46), (mx + 17, my - 24)])
    pygame.draw.polygon(surf, (176, 52, 38), [(mx - 13, my - 26), (mx, my - 42), (mx + 13, my - 26)])
    pygame.draw.rect(surf, COL_WOOD_DARK, (mx - 6, my + 24, 12, 22))

    # 7. Faixa icônica de grama + cerca de madeira + terra reduzida proporcionalmente
    src_y = 496
    src_w, src_h = bg_game_surface.get_size()
    src_strip_h = max(1, src_h - src_y)
    base_tile = bg_game_surface.subsurface(pygame.Rect(0, src_y, src_w, src_strip_h)).copy().convert_alpha()
    for fy in range(18):
        for fx in range(src_w):
            r, g, b, _a = base_tile.get_at((fx, fy))
            if b > r + 30 and b > g + 10:
                base_tile.set_at((fx, fy), (0, 0, 0, 0))
    scale = 0.62
    scaled_w = max(1, int(round(src_w * scale)))
    scaled_h = max(1, int(round(src_strip_h * scale)))
    scaled_tile = pygame.transform.scale(base_tile, (scaled_w, scaled_h))
    strip_h = max(1, height - fence_y)
    for x in range(0, width, scaled_w):
        surf.blit(scaled_tile, (x, fence_y))
    if scaled_h < strip_h:
        slice_h = min(14, scaled_h)
        dirt_slice = scaled_tile.subsurface(pygame.Rect(0, scaled_h - slice_h, scaled_w, slice_h))
        dy = fence_y + scaled_h
        while dy < height:
            for x in range(0, width, scaled_w):
                surf.blit(dirt_slice, (x, dy))
            dy += slice_h

    return surf


class AnimatedMenuScene:
    """Menu principal alegre, vivo e totalmente animado em Pygame puro."""

    def __init__(self, width, height, bg_start, bg_game, player_right, player_left, enemy_img, golden_img, tomato_img, player_anims=None):
        self.width = width
        self.height = height
        self.ground_y = height - 46

        self.backdrop = _build_pixel_sky_and_hills(width, height, bg_game)
        self.logo_raw, self.logo_shadow_raw = extract_title_logo(bg_start)

        # Pré-escala base do logo para ficar perfeitamente proporcional sobre o hub
        base_w = 456
        base_h = int(self.logo_raw.get_height() * (base_w / self.logo_raw.get_width()))
        self.logo_base = pygame.transform.scale(self.logo_raw, (base_w, base_h))
        self.logo_shadow_base = pygame.transform.scale(self.logo_shadow_raw, (base_w, base_h))

        self.player_right = player_right
        self.player_left = player_left
        self.player_anims = player_anims
        self.skin_name = "Clássico"
        self.enemy_img = enemy_img
        self.golden_mini = pygame.transform.scale(golden_img, (34, 34))
        self.tomato_mini = pygame.transform.scale(tomato_img, (30, 28))

        # Ícones pixel-art dos botões e enfeites
        self.icon_trophy = make_trophy_icon(scale=2)
        self.icon_mic = make_mic_icon(scale=2)
        self.icon_play = make_play_icon(scale=2)
        self.icon_book = make_book_icon(scale=2)
        self.icon_spk_on = make_speaker_icon(muted=False, scale=2)
        self.icon_spk_off = make_speaker_icon(muted=True, scale=2)
        self.icon_gear = make_gear_icon(scale=2)
        self.icon_hat = make_hat_icon(scale=2)
        self.icon_spoils = make_spoils_icon(scale=2)
        self.leaf_left = make_leaf_cluster(flip=False, scale=3)
        self.leaf_right = make_leaf_cluster(flip=True, scale=3)

        # Tempo & animações
        self.t = 0.0
        self.windmill_angle = 0.0
        self.sun_angle = 0.0

        # Nuvens em 2 camadas de paralaxe
        self.far_clouds = [
            {"x": 110.0, "y": 82.0, "speed": 7.0, "scale": 0.78},
            {"x": 540.0, "y": 58.0, "speed": 5.5, "scale": 0.68},
            {"x": 940.0, "y": 95.0, "speed": 6.5, "scale": 0.74},
        ]
        self.near_clouds = [
            {"x": 220.0, "y": 146.0, "speed": 15.0, "scale": 1.15},
            {"x": 860.0, "y": 185.0, "speed": 12.0, "scale": 1.0},
            {"x": 1180.0, "y": 240.0, "speed": 14.0, "scale": 0.92},
        ]

        # Florzinhas pixeladas na grama que balançam no vento
        self.flowers = []
        flower_colors = [(255, 224, 68), (248, 92, 82), (255, 250, 236), (255, 166, 206)]
        for fx in (44, 96, 198, 260, 322, width - 322, width - 256, width - 192, width - 118, width - 52):
            self.flowers.append({
                "x": fx,
                "y": random.randint(height - 140, height - 122),
                "color": random.choice(flower_colors),
                "phase": random.uniform(0, 6.28),
            })

        # Borboletas pixel-art voando alegremente pelos cantos da horta
        self.butterflies = [
            {"x": 165.0, "y": 420.0, "vx": 32.0, "phase": 0.0, "color": (255, 216, 62), "zone": (40, 320)},
            {"x": float(width - 170), "y": 440.0, "vx": -28.0, "phase": 2.1, "color": (255, 136, 188), "zone": (width - 320, width - 40)},
            {"x": 220.0, "y": 315.0, "vx": 24.0, "phase": 4.2, "color": (244, 250, 255), "zone": (40, 310)},
        ]

        # Partículas de pólen / brilho solar flutuando
        self.motes = [
            {
                "x": random.uniform(20, width - 20),
                "y": random.uniform(60, 560),
                "vy": random.uniform(-16, -8),
                "vx": random.uniform(4, 12),
                "phase": random.uniform(0, 6.28),
                "size": random.choice([3, 4, 5]),
            }
            for _ in range(22)
        ]

        # Estrelinhas brilhando em volta do logo
        self.sparkles = [
            {"ox": -215, "oy": -72, "phase": 0.0},
            {"ox": 218, "oy": -68, "phase": 1.6},
            {"ox": -185, "oy": 86, "phase": 3.1},
            {"ox": 195, "oy": 78, "phase": 4.5},
        ]

        # Animação alegre do personagem na esquerda (pula de vez em quando!)
        self.hero_hop_timer = 2.5
        self.hero_hop_y = 0.0
        self.hero_hop_vy = 0.0

        # Estado elástico de hover por botão (0..1)
        self.btn_hover = {
            k: 0.0
            for k in (
                "fullscreen",
                "mode_campaign",
                "mode_infinite",
                "mode_daily",
                "mode_arcade",
                "inf_map_prev",
                "inf_map_next",
                "voice",
                "continue_save",
                "play",
                "run_prep",
                "trophies",
                "rank",
                "help",
                "settings",
                "meta_shop",
                "skins",
                "encyclopedia",
                "hero_skin",
                "quit",
            )
        }
        self.last_hovered_key = None

    def set_player_anims(self, player_anims, skin_name=None):
        self.player_anims = player_anims
        self.player_right = player_anims["right"]["idle"][0]
        self.player_left = player_anims["left"]["idle"][0]
        if skin_name is not None:
            self.skin_name = skin_name

    def get_rects(self, has_save=False):
        panel = pygame.Rect(self.width // 2 - 308, 320, 616, 346)
        fullscreen_btn = pygame.Rect(30, 114, 226, 30)
        pad_x = 24
        inner_w = panel.width - pad_x * 2  # 568px
        mgap = 8
        mw = (inner_w - mgap * 3) // 4  # 136px
        mx0 = panel.left + pad_x
        mode_campaign = pygame.Rect(mx0, panel.top + 32, mw, 34)
        mode_infinite = pygame.Rect(mode_campaign.right + mgap, panel.top + 32, mw, 34)
        mode_daily = pygame.Rect(mode_infinite.right + mgap, panel.top + 32, mw, 34)
        mode_arcade = pygame.Rect(mode_daily.right + mgap, panel.top + 32, mw, 34)

        input_box = pygame.Rect(0, 0, 0, 0)
        voice_btn = pygame.Rect(0, 0, 0, 0)
        if has_save:
            continue_btn = pygame.Rect(mx0, panel.top + 108, 332, 52)
            play_btn = pygame.Rect(continue_btn.right + 10, panel.top + 108, inner_w - 342, 52)
        else:
            continue_btn = pygame.Rect(0, 0, 0, 0)
            play_btn = pygame.Rect(mx0, panel.top + 108, inner_w, 52)

        run_prep_btn = pygame.Rect(mx0, panel.top + 178, 356, 38)
        trophies_btn = pygame.Rect(run_prep_btn.right + 10, panel.top + 178, inner_w - 366, 38)

        row3_w = (inner_w - 20) // 3  # 182px
        rank_btn = pygame.Rect(mx0, panel.top + 226, row3_w, 38)
        help_btn = pygame.Rect(rank_btn.right + 10, panel.top + 226, row3_w, 38)
        settings_btn = pygame.Rect(help_btn.right + 10, panel.top + 226, inner_w - row3_w * 2 - 20, 38)

        meta_shop_btn = pygame.Rect(mx0, panel.top + 274, 152, 38)
        skins_btn = pygame.Rect(meta_shop_btn.right + 10, panel.top + 274, 134, 38)
        encyclopedia_btn = pygame.Rect(skins_btn.right + 10, panel.top + 274, 146, 38)
        quit_btn = pygame.Rect(encyclopedia_btn.right + 10, panel.top + 274, inner_w - 152 - 134 - 146 - 30, 38)
        hero_skin_rect = pygame.Rect(74, self.ground_y - 166, 132, 170)
        inf_map_prev = pygame.Rect(mx0, panel.top + 73, 34, 24)
        inf_map_next = pygame.Rect(panel.right - pad_x - 34, panel.top + 73, 34, 24)
        inf_map_pill = pygame.Rect(inf_map_prev.right + 4, panel.top + 73, inner_w - 76, 24)
        return {
            "panel": panel,
            "fullscreen": fullscreen_btn,
            "mode_campaign": mode_campaign,
            "mode_infinite": mode_infinite,
            "mode_daily": mode_daily,
            "mode_arcade": mode_arcade,
            "inf_map_prev": inf_map_prev,
            "inf_map_next": inf_map_next,
            "inf_map_pill": inf_map_pill,
            "input": input_box,
            "voice": voice_btn,
            "continue_save": continue_btn,
            "play": play_btn,
            "run_prep": run_prep_btn,
            "trophies": trophies_btn,
            "rank": rank_btn,
            "help": help_btn,
            "settings": settings_btn,
            "meta_shop": meta_shop_btn,
            "skins": skins_btn,
            "encyclopedia": encyclopedia_btn,
            "hero_skin": hero_skin_rect,
            "quit": quit_btn,
        }

    def update(self, dt, mouse_pos, sfx=None, animations_enabled=True, has_save=False):
        if animations_enabled:
            self.t += dt
            self.sun_angle = (self.sun_angle + 18.0 * dt) % 360.0
            self.windmill_angle = (self.windmill_angle + 38.0 * dt) % 360.0

            # Nuvens
            for layer in (self.far_clouds, self.near_clouds):
                for c in layer:
                    c["x"] += c["speed"] * dt
                    if c["x"] > self.width + 80:
                        c["x"] = -80.0

            # Borboletas
            for b in self.butterflies:
                b["phase"] += dt * 11.0
                b["x"] += b["vx"] * dt
                b["y"] += math.sin(b["phase"] * 0.45) * 28.0 * dt
                zmin, zmax = b["zone"]
                if b["x"] < zmin:
                    b["x"] = zmin
                    b["vx"] = abs(b["vx"])
                elif b["x"] > zmax:
                    b["x"] = zmax
                    b["vx"] = -abs(b["vx"])
                b["y"] = max(255.0, min(505.0, b["y"]))

            # Pólen dourado
            for m in self.motes:
                m["x"] += (m["vx"] + math.sin(self.t * 1.8 + m["phase"]) * 8.0) * dt
                m["y"] += m["vy"] * dt
                if m["y"] < 30:
                    m["y"] = 560.0
                    m["x"] = random.uniform(20, self.width - 20)
                if m["x"] > self.width + 10:
                    m["x"] = -10.0

            # Saltinho alegre periódico do herói
            self.hero_hop_timer -= dt
            if self.hero_hop_timer <= 0 and self.hero_hop_y == 0.0:
                self.hero_hop_vy = -210.0
                self.hero_hop_timer = random.uniform(3.2, 5.5)
            if self.hero_hop_y < 0.0 or self.hero_hop_vy != 0.0:
                self.hero_hop_y += self.hero_hop_vy * dt
                self.hero_hop_vy += 680.0 * dt
                if self.hero_hop_y >= 0.0:
                    self.hero_hop_y = 0.0
                    self.hero_hop_vy = 0.0
        else:
            self.hero_hop_y = 0.0
            self.hero_hop_vy = 0.0

        # Suavização elástica do hover nos botões + som suave ao passar o mouse
        rects = self.get_rects(has_save=has_save)
        current_hover = None
        for key in self.btn_hover:
            is_h = rects[key].width > 0 and rects[key].collidepoint(mouse_pos)
            if is_h:
                current_hover = key
            target = 1.0 if is_h else 0.0
            self.btn_hover[key] += (target - self.btn_hover[key]) * min(1.0, dt * 15.0)

        if current_hover != self.last_hovered_key:
            if current_hover is not None and sfx is not None:
                sfx.play("hover")
            self.last_hovered_key = current_hover

    def _draw_sun_with_beams(self, surface):
        cx, cy = self.width - 115, 96
        # Raios solares translúcidos girando suavemente no céu
        beam_surf = pygame.Surface((320, 320), pygame.SRCALPHA)
        bcx, bcy = 160, 160
        for i in range(8):
            a0 = math.radians(self.sun_angle * 0.45 + i * 45)
            a1 = a0 + math.radians(16)
            pts = [
                (bcx, bcy),
                (bcx + math.cos(a0) * 155, bcy + math.sin(a0) * 155),
                (bcx + math.cos(a1) * 155, bcy + math.sin(a1) * 155),
            ]
            pygame.draw.polygon(beam_surf, (255, 246, 178, 34), pts)
        surface.blit(beam_surf, (cx - bcx, cy - bcy))

        # Halo pulsante suave
        pulse = int(48 + math.sin(self.t * 2.5) * 4)
        halo = pygame.Surface((pulse * 2 + 4, pulse * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(halo, (255, 236, 120, 62), (pulse + 2, pulse + 2), pulse)
        surface.blit(halo, (cx - pulse - 2, cy - pulse - 2))

        # Raios pixelados girando ao redor do sol
        radius = 33
        for i in range(8):
            rad = math.radians(i * 45 + self.sun_angle)
            rx = int(cx + math.cos(rad) * (radius + 15))
            ry = int(cy + math.sin(rad) * (radius + 15))
            pygame.draw.rect(surface, COL_OUTLINE, (rx - 6, ry - 6, 12, 12))
            pygame.draw.rect(surface, (255, 224, 68), (rx - 4, ry - 4, 8, 8))

        pygame.draw.circle(surface, COL_OUTLINE, (cx, cy), radius + 4)
        pygame.draw.circle(surface, (248, 196, 36), (cx, cy), radius)
        pygame.draw.circle(surface, (255, 236, 108), (cx - 5, cy - 5), radius - 10)

    def _draw_windmill_blades(self, surface):
        cx, cy = self.width - 175, 472
        for i in range(4):
            ang = math.radians(self.windmill_angle + i * 90)
            ca, sa = math.cos(ang), math.sin(ang)
            px_v, py_v = -sa, ca
            # Haste da pá
            tip_x = cx + ca * 44
            tip_y = cy + sa * 44
            # Vela retangular pixelada
            p1 = (cx + ca * 10, cy + sa * 10)
            p2 = (cx + ca * 42, cy + sa * 42)
            p3 = (p2[0] + px_v * 11, p2[1] + py_v * 11)
            p4 = (p1[0] + px_v * 9, p1[1] + py_v * 9)
            pygame.draw.polygon(surface, COL_OUTLINE, [p1, p2, p3, p4])
            pygame.draw.polygon(surface, COL_CREAM, [p1, p2, p3, p4])
            pygame.draw.polygon(surface, COL_WOOD_DARK, [p1, p2, p3, p4], 2)
            pygame.draw.line(surface, COL_WOOD_DARK, (cx, cy), (tip_x, tip_y), 3)
        pygame.draw.circle(surface, COL_OUTLINE, (cx, cy), 7)
        pygame.draw.circle(surface, COL_WOOD_LIGHT, (cx, cy), 4)

    def _draw_flowers_and_butterflies(self, surface):
        # Florzinhas balançando na grama
        for f in self.flowers:
            sway = int(round(math.sin(self.t * 2.4 + f["phase"]) * 2.0))
            fx, fy = f["x"], f["y"]
            pygame.draw.line(surface, (36, 108, 32), (fx, fy + 10), (fx + sway, fy), 2)
            pygame.draw.rect(surface, COL_OUTLINE, (fx + sway - 4, fy - 4, 8, 8))
            pygame.draw.rect(surface, f["color"], (fx + sway - 3, fy - 3, 6, 6))
            pygame.draw.rect(surface, COL_GOLD, (fx + sway - 1, fy - 1, 2, 2))

        # Borboletas com asas pixeladas batendo
        for b in self.butterflies:
            bx, by = int(b["x"]), int(b["y"])
            flap = math.sin(b["phase"]) > 0
            w_h = 8 if flap else 4
            w_y = by - 5 if flap else by - 2
            pygame.draw.rect(surface, COL_OUTLINE, (bx - 7, w_y - 1, 6, w_h + 2))
            pygame.draw.rect(surface, COL_OUTLINE, (bx + 1, w_y - 1, 6, w_h + 2))
            pygame.draw.rect(surface, b["color"], (bx - 6, w_y, 4, w_h))
            pygame.draw.rect(surface, b["color"], (bx + 2, w_y, 4, w_h))
            pygame.draw.rect(surface, COL_OUTLINE, (bx - 1, by - 3, 2, 6))

    def _draw_sparkle(self, surface, x, y, size, color=COL_WHITE):
        if size <= 1:
            return
        ix, iy = int(x), int(y)
        pygame.draw.rect(surface, color, (ix - size, iy - 1, size * 2, 3))
        pygame.draw.rect(surface, color, (ix - 1, iy - size, 3, size * 2))
        pygame.draw.rect(surface, COL_GOLD, (ix - 1, iy - 1, 3, 3))

    def _draw_swaying_logo(self, surface, animations_enabled=True):
        cx = self.width // 2
        if animations_enabled:
            cy = 148 + math.sin(self.t * 2.15) * 6.5
            angle = math.sin(self.t * 1.35) * 2.1
            scale = 0.92 + math.sin(self.t * 2.6) * 0.016
        else:
            cy = 148.0
            angle = 0.0
            scale = 0.92

        rot_shadow = pygame.transform.rotozoom(self.logo_shadow_base, angle, scale)
        rot_logo = pygame.transform.rotozoom(self.logo_base, angle, scale)

        surface.blit(rot_shadow, rot_shadow.get_rect(center=(int(cx + 5), int(cy + 8))))
        surface.blit(rot_logo, rot_logo.get_rect(center=(int(cx), int(cy))))

        # Brilhos pixelados piscando suavemente ao redor do título
        if animations_enabled:
            for sp in self.sparkles:
                twinkle = (math.sin(self.t * 3.4 + sp["phase"]) + 1.0) * 0.5
                if twinkle > 0.55:
                    sz = int((twinkle - 0.55) / 0.45 * 8)
                    self._draw_sparkle(surface, cx + sp["ox"], cy + sp["oy"], sz)

    def _draw_joyful_button(
        self,
        surface,
        rect,
        text,
        font,
        hover_t,
        style="green",
        icon=None,
        disabled=False,
        pulse=False,
        animations_enabled=True,
    ):
        styles = {
            "green": ((46, 164, 68), (82, 212, 102), (28, 112, 46), COL_WHITE),
            "gold": ((236, 184, 48), (255, 224, 108), (168, 118, 20), (24, 16, 10)),
            "red": ((198, 52, 52), (236, 88, 84), (132, 28, 32), COL_WHITE),
            "wood": ((58, 48, 66), (86, 74, 98), (34, 28, 42), COL_CREAM),
            "cyan": ((34, 146, 196), (74, 198, 244), (20, 96, 138), COL_WHITE),
        }
        base, light, dark, text_col = styles.get(style, styles["green"])
        if disabled:
            base, light, dark, text_col = (74, 70, 78), (94, 90, 98), (46, 44, 52), (176, 172, 180)
            hover_t = 0.0

        # Leve expansão elástica no hover + batimento suave no botão principal JOGAR
        grow_w = int(round(hover_t * 4))
        lift_y = int(round(hover_t * 2))
        if pulse and animations_enabled and not disabled:
            p = math.sin(self.t * 3.6) * 1.5
            grow_w += int(round(p))

        draw_rect = rect.inflate(grow_w * 2, int(round(hover_t * 2))).move(0, -lift_y)
        rad = 9 if draw_rect.height >= 44 else 7

        # Sombra suave translúcida
        sh_surf = pygame.Surface((draw_rect.width + 6, draw_rect.height + 6), pygame.SRCALPHA)
        pygame.draw.rect(sh_surf, (6, 4, 10, 128), (0, 0, draw_rect.width + 6, draw_rect.height + 6), border_radius=rad + 2)
        surface.blit(sh_surf, (draw_rect.left - 3, draw_rect.top + 3))

        # Corpo principal com mistura suave no hover
        fill_col = tuple(int(base[i] + (light[i] - base[i]) * (hover_t * 0.65)) for i in range(3))
        pygame.draw.rect(surface, fill_col, draw_rect, border_radius=rad)

        # Brilho vítreo sutil na metade superior + base sombreada elegante
        gloss = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(
            gloss,
            (255, 255, 255, 42 if style != "wood" else 24),
            (2, 2, draw_rect.width - 4, max(6, draw_rect.height // 2 - 2)),
            border_top_left_radius=max(2, rad - 2),
            border_top_right_radius=max(2, rad - 2),
        )
        pygame.draw.rect(
            gloss,
            (*dark, 200),
            (2, draw_rect.height - 6, draw_rect.width - 4, 4),
            border_bottom_left_radius=max(2, rad - 2),
            border_bottom_right_radius=max(2, rad - 2),
        )
        surface.blit(gloss, draw_rect.topleft)

        # Brilho diagonal passando no botão principal JOGAR periodicamente
        if pulse and animations_enabled and not disabled:
            cycle = (self.t * 0.55) % 2.4
            if cycle < 0.7:
                prog = cycle / 0.7
                glint = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
                gx = int(-40 + prog * (draw_rect.width + 80))
                pts = [(gx, 0), (gx + 28, 0), (gx + 8, draw_rect.height), (gx - 20, draw_rect.height)]
                pygame.draw.polygon(glint, (255, 255, 255, 54), pts)
                surface.blit(glint, draw_rect.topleft)

        # Borda limpa + destaque dourado no hover
        rim_col = COL_GOLD if hover_t > 0.35 else (light if style != "wood" else (118, 102, 132))
        pygame.draw.rect(surface, (14, 10, 18), draw_rect.inflate(2, 2), 2, border_radius=rad + 1)
        pygame.draw.rect(surface, rim_col, draw_rect, 2 if hover_t > 0.35 else 1, border_radius=rad)

        # Texto + ícone centralizados juntos
        txt_surf = font.render(text, True, text_col)
        txt_shadow = font.render(text, True, COL_OUTLINE)
        gap = 8 if icon else 0
        total_w = txt_surf.get_width() + (icon.get_width() + gap if icon else 0)
        start_x = draw_rect.centerx - total_w // 2

        if icon:
            iy = draw_rect.centery - icon.get_height() // 2
            surface.blit(icon, (start_x, iy))
            tx = start_x + icon.get_width() + gap
        else:
            tx = start_x

        ty = draw_rect.centery - txt_surf.get_height() // 2
        if text_col[0] > 90:
            surface.blit(txt_shadow, (tx + 2, ty + 2))
        surface.blit(txt_surf, (tx, ty))

    def _draw_farm_sign_panel(self, surface, rect):
        """Painel principal elegante em vidro escuro com degradê suave, moldura dourada e charme da horta."""
        # Sombra ambiente difusa
        sh = pygame.Surface((rect.width + 18, rect.height + 18), pygame.SRCALPHA)
        pygame.draw.rect(sh, (8, 6, 14, 138), (0, 0, rect.width + 18, rect.height + 18), border_radius=18)
        surface.blit(sh, (rect.left - 9, rect.top - 3))

        # Fundo com degradê vertical suave (sem riscos/listras)
        bg = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        for y in range(rect.height):
            t_y = y / max(1, rect.height - 1)
            r_c = int(34 - 16 * t_y)
            g_c = int(26 - 12 * t_y)
            b_c = int(42 - 18 * t_y)
            pygame.draw.line(bg, (r_c, g_c, b_c, 232), (0, y), (rect.width, y))

        # Recorte com cantos arredondados
        mask = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, rect.width, rect.height), border_radius=14)
        bg.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

        # Faixa sutil de brilho no topo + área destacada para o seletor de modos
        top_glow = pygame.Surface((rect.width - 8, 96), pygame.SRCALPHA)
        pygame.draw.rect(
            top_glow,
            (64, 50, 78, 82),
            (0, 0, rect.width - 8, 96),
            border_top_left_radius=12,
            border_top_right_radius=12,
        )
        bg.blit(top_glow, (4, 4))

        # Divisória dourada suave entre JOGAR e os atalhos secundários
        pygame.draw.line(bg, (218, 174, 86, 78), (24, 169), (rect.width - 24, 169), 1)
        surface.blit(bg, rect.topleft)

        # Moldura dupla elegante (contorno escuro + fio dourado)
        pygame.draw.rect(surface, (14, 10, 18), rect.inflate(4, 4), 3, border_radius=16)
        pygame.draw.rect(surface, COL_GOLD, rect, 2, border_radius=14)
        pygame.draw.rect(surface, (116, 92, 68), rect.inflate(-6, -6), 1, border_radius=11)

        # Folhinhas decorativas nos cantos superiores + mini legumes saltitantes
        surface.blit(self.leaf_left, (rect.left - 8, rect.top - 10))
        surface.blit(self.leaf_right, (rect.right - self.leaf_right.get_width() + 8, rect.top - 10))
        bob_l = int(math.sin(self.t * 3.0) * 3)
        bob_r = int(math.sin(self.t * 3.0 + 1.5) * 3)
        surface.blit(self.tomato_mini, (rect.left + 14, rect.top - 18 + bob_l))
        surface.blit(self.golden_mini, (rect.right - 46, rect.top - 22 + bob_r))

    def draw(
        self,
        surface,
        player_name,
        best_score,
        input_active,
        voice_listening,
        audio_enabled,
        feedback_text,
        feedback_timer,
        fonts,
        selected_mode="CAMPAIGN",
        is_fullscreen=False,
        animations_enabled=True,
        particles_enabled=True,
        save_info=None,
        spoils_balance=0,
        prep_summary="",
        trophy_count=(0, 21),
        daily_summary="",
        infinite_map_label="ROTATIVO (5 ONDAS)",
    ):
        # 1. Fundo pré-renderizado (céu ensolarado + colinas + celeiro + cerca original)
        surface.blit(self.backdrop, (0, 0))

        # 2. Sol com raios girando + nuvens distantes + pás do moinho
        self._draw_sun_with_beams(surface)
        for c in self.far_clouds:
            draw_pixel_cloud(surface, c["x"], c["y"], c["scale"])
        self._draw_windmill_blades(surface)

        # 3. Nuvens próximas (atrás do logo para nunca cobrir as letras!)
        for c in self.near_clouds:
            draw_pixel_cloud(surface, c["x"], c["y"], c["scale"])

        # 4. Pólen solar flutuante
        if particles_enabled:
            for m in self.motes:
                sz = m["size"]
                ms = pygame.Surface((sz * 2, sz * 2), pygame.SRCALPHA)
                pygame.draw.rect(ms, (255, 248, 196, 155), (0, 0, sz, sz))
                surface.blit(ms, (int(m["x"]), int(m["y"])))

        # 5. Flores balançando e borboletas
        self._draw_flowers_and_butterflies(surface)

        # 6. Personagem à esquerda (com sombra, respiração, piscar e saltinhos alegres!)
        hero_x = 140
        hop_y = self.hero_hop_y if animations_enabled else 0.0
        sh_scale = max(0.6, 1.0 + hop_y / 140.0)
        sh_w, sh_h = int(58 * sh_scale), int(16 * sh_scale)
        sh_surf = pygame.Surface((sh_w, sh_h), pygame.SRCALPHA)
        pygame.draw.ellipse(sh_surf, (20, 14, 10, 115), (0, 0, sh_w, sh_h))
        surface.blit(sh_surf, (hero_x - sh_w // 2, self.ground_y - sh_h // 2))
        if self.player_anims and animations_enabled:
            pack = self.player_anims["right"]
            if hop_y < 0.0:
                hero_spr = pack["jump"] if self.hero_hop_vy < 0 else pack["fall"]
            elif (self.t % 3.4) > 3.26:
                hero_spr = pack["idle"][2]
            else:
                hero_spr = pack["idle"][int(self.t * 2.2) % 2]
        else:
            hero_spr = self.player_right
        hero_rect = hero_spr.get_rect(midbottom=(hero_x, int(self.ground_y + hop_y)))
        surface.blit(hero_spr, hero_rect)

        # Plaquinha discreta acima do herói indicando a skin atual (clicável!)
        hero_hov = self.btn_hover.get("hero_skin", 0.0)
        tag_text = "TROCAR SKIN!" if hero_hov > 0.35 else self.skin_name
        tag_surf = fonts["small"].render(tag_text, True, COL_GOLD if hero_hov > 0.35 else COL_CREAM)
        tag_w = max(116, tag_surf.get_width() + 20)
        tag_rect = pygame.Rect(hero_x - tag_w // 2, self.ground_y - 168 - int(hero_hov * 3), tag_w, 24)
        pygame.draw.rect(surface, (28, 19, 14), tag_rect)
        pygame.draw.rect(surface, COL_GOLD if hero_hov > 0.35 else COL_WOOD_LIGHT, tag_rect, 2)
        draw_text_outlined(
            surface,
            tag_text,
            fonts["small"],
            COL_GOLD if hero_hov > 0.35 else COL_CREAM,
            tag_rect.center,
            center=True,
            offset=1,
        )

        # 7. Chefe Cenoura à direita balançando com inclinação travessa
        boss_x = self.width - 140
        if animations_enabled:
            boss_y = 286 + math.sin(self.t * 2.8) * 12.0
            boss_ang = math.sin(self.t * 1.9) * 5.5
        else:
            boss_y = 286.0
            boss_ang = 0.0
        boss_rot = pygame.transform.rotate(self.enemy_img, boss_ang)
        surface.blit(boss_rot, boss_rot.get_rect(center=(boss_x, int(boss_y))))

        # 8. Logo original 'ATAQUE DA HORTA' com balanço suave e brilhos
        self._draw_swaying_logo(surface, animations_enabled=animations_enabled)

        # 9. Card unificado & polido de Perfil / Recorde / Espólios / Tela Cheia (canto superior esquerdo)
        has_save = save_info is not None
        r = self.get_rects(has_save=has_save)
        hdr = pygame.Rect(18, 16, 250, 138)
        sh = pygame.Surface((hdr.width + 6, hdr.height + 6), pygame.SRCALPHA)
        pygame.draw.rect(sh, (8, 6, 12, 115), (0, 0, hdr.width + 6, hdr.height + 6), border_radius=10)
        surface.blit(sh, (hdr.left - 1, hdr.top + 3))
        card_bg = pygame.Surface((hdr.width, hdr.height), pygame.SRCALPHA)
        pygame.draw.rect(card_bg, (24, 18, 22, 232), (0, 0, hdr.width, hdr.height), border_radius=8)
        pygame.draw.rect(card_bg, (54, 40, 32, 200), (2, 2, hdr.width - 4, 28), border_top_left_radius=6, border_top_right_radius=6)
        surface.blit(card_bg, hdr.topleft)
        pygame.draw.rect(surface, COL_GOLD, hdr, 2, border_radius=8)
        pygame.draw.line(surface, (112, 82, 46), (hdr.left + 8, hdr.top + 30), (hdr.right - 8, hdr.top + 30), 1)

        nick_disp = (player_name or "JOGADOR").upper()[:14]
        draw_text_outlined(surface, f"DEFENSOR: {nick_disp}", fonts["small"], COL_GOLD, (hdr.centerx, hdr.top + 15), center=True, offset=1)

        # Duas pílulas lado a lado: Recorde & Espólios
        rec_pill = pygame.Rect(hdr.left + 12, hdr.top + 38, 110, 52)
        sp_pill = pygame.Rect(rec_pill.right + 6, hdr.top + 38, 110, 52)
        for pill, border_c in ((rec_pill, (218, 168, 72)), (sp_pill, (118, 214, 168))):
            pygame.draw.rect(surface, (16, 12, 16), pill, border_radius=5)
            pygame.draw.rect(surface, border_c, pill, 1, border_radius=5)
        surface.blit(self.icon_trophy, (rec_pill.left + 8, rec_pill.top + 6))
        draw_text_outlined(surface, "RECORDE", fonts["small"], COL_MUTED, (rec_pill.left + 32, rec_pill.top + 6), offset=1)
        draw_text_outlined(surface, str(int(best_score)), fonts["hud"], COL_GOLD, (rec_pill.centerx, rec_pill.top + 36), center=True, offset=1)

        surface.blit(self.icon_spoils, (sp_pill.left + 8, sp_pill.top + 7))
        draw_text_outlined(surface, "ESPÓLIOS", fonts["small"], COL_MUTED, (sp_pill.left + 30, sp_pill.top + 6), offset=1)
        draw_text_outlined(surface, str(int(spoils_balance)), fonts["hud"], COL_GREEN_LIGHT, (sp_pill.centerx, sp_pill.top + 36), center=True, offset=1)

        fs_lbl = "MODO JANELA  [F11]" if is_fullscreen else "TELA CHEIA  [F11]"
        self._draw_joyful_button(
            surface,
            r["fullscreen"],
            fs_lbl,
            fonts["small"],
            self.btn_hover["fullscreen"],
            style="wood",
        )
        if has_save:
            save_box = pygame.Rect(18, hdr.bottom + 8, 250, 48)
            pygame.draw.rect(surface, (24, 18, 22), save_box, border_radius=6)
            pygame.draw.rect(surface, COL_GREEN_LIGHT, save_box, 2, border_radius=6)
            st_i = int(save_info.get("stage_index", 0)) + 1
            mode_s = save_info.get("selected_mode", "CAMPAIGN")
            if mode_s == "INFINITE":
                l1 = f"SAVE: ONDA {save_info.get('infinite_wave', 1)}"
            else:
                cw = int(save_info.get("campaign_wave", 1))
                cph = save_info.get("campaign_phase", "WAVES")
                l1 = f"SAVE: FASE {st_i}/6 • {'CHEFE' if cph == 'BOSS' else f'O.{cw}/5'}"
            l2 = f"{int(save_info.get('score', 0))} PTS  •  {save_info.get('player_name', '')[:8]}"
            draw_text_outlined(surface, l1, fonts["small"], COL_GREEN_LIGHT, (save_box.centerx, save_box.top + 14), center=True, offset=1)
            draw_text_outlined(surface, l2, fonts["small"], COL_CREAM, (save_box.centerx, save_box.top + 34), center=True, offset=1)

        self._draw_farm_sign_panel(surface, r["panel"])

        # Seletor de Modo de Jogo!
        draw_text_outlined(
            surface,
            "MODO DE JOGO",
            fonts["small"],
            COL_GOLD,
            (r["panel"].centerx, r["panel"].top + 16),
            center=True,
            offset=1,
        )
        mode_defs = [
            ("mode_campaign", "CAMPAIGN", "CAMPANHA", "História • 6 Fases x 5 Ondas + Chefes + Evoluções"),
            ("mode_infinite", "INFINITE", "INFINITO", "Chefes nas ondas 10, 20, 30 e a cada 15 depois + Espólios!"),
            ("mode_daily", "DAILY", "DIÁRIO", daily_summary or "Seed do Dia: Skin, Relíquia e Praga fixas para todos!"),
            ("mode_arcade", "ARCADE", "ARCADE", "Boss Rush clássico direto aos 6 Chefes — sem cartas!"),
        ]
        active_desc = ""
        for key, code, label, desc in mode_defs:
            is_sel = selected_mode == code
            if is_sel:
                active_desc = desc
            style = "gold" if is_sel else "wood"
            self._draw_joyful_button(
                surface,
                r[key],
                label,
                fonts["small"],
                max(0.35 if is_sel else 0.0, self.btn_hover[key]),
                style=style,
            )

        if selected_mode == "INFINITE":
            # Seletor interativo de Mapa do Modo Infinito (< MAPA: ... >)
            for bkey, sym in (("inf_map_prev", "<"), ("inf_map_next", ">")):
                br = r[bkey]
                bhov = self.btn_hover.get(bkey, 0.0)
                col_b = (236, 184, 48) if bhov > 0.35 else (62, 50, 74)
                pygame.draw.rect(surface, col_b, br, border_radius=5)
                pygame.draw.rect(surface, COL_GOLD, br, 1, border_radius=5)
                draw_text_outlined(surface, sym, fonts["small"], (24, 16, 10) if bhov > 0.35 else COL_GOLD, br.center, center=True, offset=1 if bhov <= 0.35 else 0)
            mp = r["inf_map_pill"]
            mp_bg = pygame.Surface((mp.width, mp.height), pygame.SRCALPHA)
            pygame.draw.rect(mp_bg, (22, 16, 32, 200), (0, 0, mp.width, mp.height), border_radius=6)
            surface.blit(mp_bg, mp.topleft)
            pygame.draw.rect(surface, (148, 120, 182), mp, 1, border_radius=6)
            draw_text_outlined(
                surface,
                f"MAPA INFINITO: {infinite_map_label}",
                fonts["small"],
                COL_GOLD,
                mp.center,
                center=True,
                offset=1,
            )
        else:
            desc_pill = pygame.Rect(r["panel"].left + 24, r["panel"].top + 74, r["panel"].width - 48, 22)
            dp_bg = pygame.Surface((desc_pill.width, desc_pill.height), pygame.SRCALPHA)
            pygame.draw.rect(dp_bg, (14, 10, 20, 150), (0, 0, desc_pill.width, desc_pill.height), border_radius=6)
            surface.blit(dp_bg, desc_pill.topleft)
            draw_text_outlined(
                surface,
                active_desc,
                fonts["small"],
                COL_CYAN if selected_mode == "DAILY" else COL_CREAM,
                desc_pill.center,
                center=True,
                offset=1,
            )

        # Botões principais (Nickname agora é definido uma vez no 1º acesso ou em Configurações)
        if has_save:
            self._draw_joyful_button(
                surface,
                r["continue_save"],
                "CONTINUAR",
                fonts["h2"],
                self.btn_hover["continue_save"],
                style="green",
                icon=self.icon_play,
                pulse=True,
                animations_enabled=animations_enabled,
            )
            self._draw_joyful_button(
                surface,
                r["play"],
                "NOVO JOGO",
                fonts["btn"],
                self.btn_hover["play"],
                style="gold",
            )
        else:
            self._draw_joyful_button(
                surface,
                r["play"],
                "JOGAR  (ENTER)",
                fonts["h2"],
                self.btn_hover["play"],
                style="green",
                icon=self.icon_play,
                pulse=True,
                animations_enabled=animations_enabled,
            )
        prep_lbl = prep_summary if prep_summary else "RELÍQUIA & PRAGA"
        self._draw_joyful_button(
            surface,
            r["run_prep"],
            prep_lbl,
            fonts["small"],
            self.btn_hover["run_prep"],
            style="cyan",
        )
        tr_done, tr_total = trophy_count
        self._draw_joyful_button(
            surface,
            r["trophies"],
            f"TROFÉUS ({tr_done}/{tr_total})",
            fonts["small"],
            self.btn_hover["trophies"],
            style="gold",
            icon=self.icon_trophy,
        )
        self._draw_joyful_button(
            surface,
            r["rank"],
            "RANKING",
            fonts["small"],
            self.btn_hover["rank"],
            style="gold",
            icon=self.icon_trophy,
        )
        self._draw_joyful_button(
            surface,
            r["help"],
            "COMO JOGAR",
            fonts["small"],
            self.btn_hover["help"],
            style="wood",
            icon=self.icon_book,
        )
        self._draw_joyful_button(
            surface,
            r["settings"],
            "CONFIG",
            fonts["small"],
            self.btn_hover["settings"],
            style="wood",
            icon=self.icon_gear,
        )
        self._draw_joyful_button(
            surface,
            r["meta_shop"],
            "MELHORIAS",
            fonts["small"],
            self.btn_hover["meta_shop"],
            style="cyan",
            icon=self.icon_spoils,
        )
        self._draw_joyful_button(
            surface,
            r["skins"],
            "SKINS",
            fonts["small"],
            self.btn_hover["skins"],
            style="gold",
            icon=self.icon_hat,
        )
        self._draw_joyful_button(
            surface,
            r["encyclopedia"],
            "FUSÕES",
            fonts["small"],
            self.btn_hover["encyclopedia"],
            style="green",
            icon=self.icon_book,
        )
        self._draw_joyful_button(
            surface,
            r["quit"],
            "SAIR",
            fonts["hud"],
            self.btn_hover["quit"],
            style="red",
        )

        # Feedback de voz / aviso (flutua acima da placa caso exista)
        if feedback_timer > 0 and feedback_text:
            fb_rect = pygame.Rect(self.width // 2 - 255, r["panel"].bottom + 6, 510, 32)
            pygame.draw.rect(surface, (34, 22, 16), fb_rect)
            pygame.draw.rect(surface, COL_GOLD, fb_rect, 2)
            draw_text_outlined(surface, feedback_text, fonts["small"], COL_GOLD, fb_rect.center, center=True, offset=1)
        else:
            # Rodapé discreto e útil sobre a terra
            draw_text_outlined(
                surface,
                "A/D: Mover  |  ESPAÇO: Pular  |  Mouse: Mirar 360° & Atirar  |  Scroll/Q: Planta  |  L: Linha Mira  |  F11: Tela Cheia",
                fonts["small"],
                COL_CREAM,
                (self.width // 2, self.height - 20),
                center=True,
                offset=1,
            )

        # Cursor mãozinha quando sobre botões
        hover_any = any(self.btn_hover[k] > 0.2 for k in self.btn_hover)
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)

    def _draw_mini_ribbon(self, surface, rect, best_score, font):
        pygame.draw.rect(surface, (20, 12, 8), rect.move(0, 4))
        pygame.draw.rect(surface, (52, 34, 22), rect)
        pygame.draw.rect(surface, COL_OUTLINE, rect, 3)
        pygame.draw.rect(surface, COL_WOOD_LIGHT, rect.inflate(-6, -6), 2)
        surface.blit(self.icon_trophy, (rect.left + 12, rect.centery - self.icon_trophy.get_height() // 2))
        draw_text_outlined(
            surface,
            f"RECORDE: {best_score}",
            font,
            COL_GOLD,
            (rect.left + 44, rect.centery - font.get_height() // 2),
            offset=1,
        )
