import array
import math
import pygame

# --- Paleta coerente com a pixel-art original da horta ---
COL_OUTLINE = (27, 20, 16)
COL_WOOD_DARK = (92, 46, 13)
COL_WOOD_MID = (156, 78, 25)
COL_WOOD_LIGHT = (212, 118, 42)
COL_PANEL_BG = (32, 24, 20, 220)
COL_CREAM = (252, 244, 217)
COL_GOLD = (248, 204, 48)
COL_GOLD_DARK = (196, 134, 18)
COL_GREEN = (74, 168, 50)
COL_GREEN_LIGHT = (118, 208, 72)
COL_GREEN_DARK = (42, 108, 30)
COL_RED = (224, 62, 45)
COL_RED_LIGHT = (248, 112, 92)
COL_RED_DARK = (146, 28, 22)
COL_CYAN = (72, 212, 248)
COL_CYAN_DARK = (26, 124, 168)
COL_PURPLE = (164, 92, 214)
COL_WHITE = (255, 255, 255)
COL_MUTED = (198, 190, 172)


def crop_and_scale(surface, target_height):
    """Recorta margens transparentes preservando o estilo pixel-art e a proporção."""
    bbox = surface.get_bounding_rect()
    if bbox.width == 0 or bbox.height == 0:
        return surface
    cropped = surface.subsurface(bbox).copy()
    aspect = cropped.get_width() / cropped.get_height()
    target_width = max(1, int(round(target_height * aspect)))
    return pygame.transform.scale(cropped, (target_width, target_height))


def _render_pixel_grid(grid, palette, scale=4):
    """Desenha uma sprite pixel-art a partir de um mapa ASCII com bordas nítidas."""
    rows = len(grid)
    cols = len(grid[0])
    surf = pygame.Surface((cols * scale, rows * scale), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            color = palette.get(ch)
            if color:
                pygame.draw.rect(surf, color, (x * scale, y * scale, scale, scale))
    return surf


def make_golden_carrot_sprite(scale=4):
    """Cenoura Dourada brilhante (+50 pts)."""
    grid = [
        "....OO..OO....",
        "...OGGOOGGO...",
        "...OGGOGGGO...",
        "....OOOGOO....",
        "...OYYYYYYO...",
        "..OYWWYYYYDO..",
        "..OYWYYYYYDO..",
        "..OYYYYYYDDO..",
        "...OYYYYDDO...",
        "...OYYYYDO....",
        "....OYYDDO....",
        "....OYYDO.....",
        ".....OYO......",
        "......O.......",
    ]
    pal = {
        "O": COL_OUTLINE,
        "G": (106, 224, 82),
        "Y": (255, 216, 56),
        "W": (255, 252, 200),
        "D": (214, 142, 16),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_tomato_sprite(scale=4):
    """Tomate suculento da horta (+25 pts + combo)."""
    grid = [
        ".....OOO......",
        "....OGGGO.....",
        "..OOGGGGGGOO..",
        ".OORROGORRROO.",
        ".ORWWRRRRRRDO.",
        "ORWWRRRRRRRDDO",
        "ORWRRRRRRRRDDO",
        "ORRRRRRRRRRDDO",
        "ORRRRRRRRRRDDO",
        ".ORRRRRRRRDDO.",
        ".ORRRRRRRDDO..",
        "..OORRRRRDO...",
        "....OOOOOO....",
    ]
    pal = {
        "O": COL_OUTLINE,
        "G": (68, 178, 52),
        "R": (232, 54, 44),
        "W": (255, 178, 164),
        "D": (164, 24, 24),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_heart_sprite(scale=3):
    """Coração pixel-art (+1 vida / HUD)."""
    grid = [
        "..OOO...OOO..",
        ".ORRRROORRRRO",
        "ORWWRRRORRRRRO",
        "ORWRRRRRRRRRDO",
        "ORRRRRRRRRRDDO",
        ".ORRRRRRRRDDO.",
        "..ORRRRRRDDO..",
        "...ORRRRDDO...",
        "....ORRDDO....",
        ".....ORDO.....",
        "......OO......",
    ]
    pal = {
        "O": COL_OUTLINE,
        "R": (236, 48, 68),
        "W": (255, 196, 204),
        "D": (166, 20, 42),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_empty_heart_sprite(scale=3):
    """Coração vazio para o HUD."""
    grid = [
        "..OOO...OOO..",
        ".OEEEEOOEEEEO",
        "OEEEEEEOEEEEEO",
        "OEEEEEEEEEEEEO",
        "OEEEEEEEEEEEEO",
        ".OEEEEEEEEEEO.",
        "..OEEEEEEEEO..",
        "...OEEEEEEO...",
        "....OEEEEO....",
        ".....OEEO.....",
        "......OO......",
    ]
    pal = {
        "O": COL_OUTLINE,
        "E": (76, 62, 62),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_shield_sprite(scale=4):
    """Escudo mágico da horta (absorve 1 impacto)."""
    grid = [
        "....OOOOOO....",
        "..OOBBBBBBOO..",
        ".OBBWWBBBBDBO.",
        ".OBWBBBBBBDBO.",
        ".OBBBBBBBBDBO.",
        ".OBBBBWWBBDBO.",
        "..OBBBWWBDBO..",
        "..OBBBBBDBO...",
        "...OBBBBDO....",
        "....OBBDO.....",
        ".....OBO......",
        "......O.......",
    ]
    pal = {
        "O": COL_OUTLINE,
        "B": (68, 202, 248),
        "W": (222, 250, 255),
        "D": (26, 118, 172),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_clock_sprite(scale=4):
    """Relógio de orvalho (câmera lenta por 5s)."""
    grid = [
        "....OOOOOO....",
        ".....OYYO.....",
        "...OOYYYYOO...",
        "..OYWWWWWWYO..",
        ".OYWWWOOWWWYO.",
        ".OYWWWWOWWWYO.",
        ".OYWWWWOOOWYO.",
        ".OYWWWWWWWWYO.",
        "..OYWWWWWWYO..",
        "...OOYYYYOO...",
        ".....OOOO.....",
    ]
    pal = {
        "O": COL_OUTLINE,
        "Y": (176, 118, 240),
        "W": (244, 248, 255),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_speed_sprite(scale=4):
    """Raio Turbo pixel-art (aumenta velocidade + reduz recarga do Dash)."""
    grid = [
        "......OOOOO...",
        ".....OYYYYO...",
        "....OYWWYO....",
        "...OYWWYO.....",
        "..OYYYYYYOO...",
        ".OYWWYYYYYDO..",
        "..OOOOYYDDO...",
        ".....OYYDO....",
        "....OYYDO.....",
        "...OYYDO......",
        "..OYYO........",
        "..OOO.........",
    ]
    pal = {
        "O": COL_OUTLINE,
        "Y": (255, 214, 38),
        "W": (255, 254, 216),
        "D": (242, 126, 20),
    }
    return _render_pixel_grid(grid, pal, scale)


def make_chest_sprite(scale=3, opened=False):
    """Baú do Tesouro pixel-art 14x12 (fechado ou aberto brilhando ouro)."""
    if opened:
        grid = [
            "..OOOOOOOOOO..",
            ".OYYMMMMMMYYO.",
            ".OYMYYYYYYMYO.",
            ".OYYYYYYYYYYO.",
            "OOOWWWWWWWWOOO",
            "OYYWWWWWWWWYYO",
            "OYYYYYYYYYYYYO",
            "OMYYOYYYYOYYMO",
            "OMYYOOYYOOYYMO",
            "OMMMMMMMMMMMMO",
            ".ODDDDDDDDDDO.",
            ".OOOOOOOOOOOO.",
        ]
    else:
        grid = [
            "..............",
            "..OOOOOOOOOO..",
            ".OYYMMMMMMYYO.",
            ".OYMMMMMMMMYO.",
            "OOYYYYYYYYYYOO",
            "OMMMMMYYMMMMMO",
            "OMMMMYWWYMMMMO",
            "OYYYYOYYOYYYYO",
            "OMMMMMYYMMMMMO",
            "OMMMMMMMMMMMMO",
            ".ODDDDDDDDDDO.",
            ".OOOOOOOOOOOO.",
        ]
    pal = {
        "O": COL_OUTLINE,
        "M": (166, 86, 32),
        "D": (106, 52, 18),
        "Y": COL_GOLD,
        "W": (255, 250, 205),
    }
    return _render_pixel_grid(grid, pal, scale)


def draw_pixel_sun(surface, center, radius, angle):
    """Desenha um sol em estilo pixel-art girando suavemente no céu."""
    cx, cy = int(center[0]), int(center[1])
    rays = 8
    for i in range(rays):
        rad = math.radians(i * 360 / rays + angle)
        rx = int(cx + math.cos(rad) * (radius + 16))
        ry = int(cy + math.sin(rad) * (radius + 16))
        pygame.draw.rect(surface, COL_OUTLINE, (rx - 6, ry - 6, 12, 12))
        pygame.draw.rect(surface, (255, 224, 68), (rx - 4, ry - 4, 8, 8))

    # Corpo quadrado-arredondado estilo pixel
    pygame.draw.circle(surface, COL_OUTLINE, (cx, cy), radius + 4)
    pygame.draw.circle(surface, (248, 196, 36), (cx, cy), radius)
    pygame.draw.circle(surface, (255, 232, 92), (cx - 6, cy - 6), max(6, radius - 12))


def draw_pixel_cloud(surface, x, y, scale=1.0):
    """Desenha uma nuvem em blocos pixel-art suaves."""
    ix, iy = int(x), int(y)
    s = scale
    blocks = [
        (-28, 4, 56, 18),
        (-20, -6, 36, 16),
        (-4, -12, 24, 16),
        (10, -2, 22, 16),
    ]
    # Sombra inferior sutil
    for bx, by, bw, bh in blocks:
        pygame.draw.rect(
            surface,
            (214, 234, 246),
            (int(ix + bx * s), int(iy + (by + 4) * s), int(bw * s), int(bh * s)),
        )
    # Corpo branco
    for bx, by, bw, bh in blocks:
        pygame.draw.rect(
            surface,
            (248, 252, 255),
            (int(ix + bx * s), int(iy + by * s), int(bw * s), int(bh * s)),
        )


def draw_wooden_panel(surface, rect, bg_alpha=225, border_color=COL_WOOD_MID):
    """Desenha um painel estilo placa de madeira/pixel-art coerente com a cerca."""
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    panel.fill((28, 20, 16, bg_alpha))
    surface.blit(panel, rect.topleft)

    # Moldura em 3 camadas estilo 16-bit
    pygame.draw.rect(surface, COL_OUTLINE, rect, 4)
    inner1 = rect.inflate(-6, -6)
    pygame.draw.rect(surface, border_color, inner1, 4)
    inner2 = rect.inflate(-12, -12)
    pygame.draw.rect(surface, COL_WOOD_LIGHT, inner2, 2)

    # Preguinhos nos cantos
    for cx, cy in (
        (rect.left + 10, rect.top + 10),
        (rect.right - 14, rect.top + 10),
        (rect.left + 10, rect.bottom - 14),
        (rect.right - 14, rect.bottom - 14),
    ):
        pygame.draw.rect(surface, COL_OUTLINE, (cx, cy, 4, 4))


def draw_pixel_button(surface, rect, text, font, hovered=False, style="green", disabled=False):
    """Botão estilo arcade/pixel-art com sombra e efeito hover."""
    styles = {
        "green": (COL_GREEN, COL_GREEN_LIGHT, COL_GREEN_DARK, COL_WHITE),
        "gold": (COL_GOLD, (255, 228, 108), COL_GOLD_DARK, COL_OUTLINE),
        "red": (COL_RED, COL_RED_LIGHT, COL_RED_DARK, COL_WHITE),
        "wood": (COL_WOOD_MID, COL_WOOD_LIGHT, COL_WOOD_DARK, COL_CREAM),
        "cyan": ((42, 162, 206), COL_CYAN, COL_CYAN_DARK, COL_WHITE),
    }
    base, light, dark, text_col = styles.get(style, styles["green"])
    if disabled:
        base, light, dark, text_col = (90, 86, 82), (110, 106, 102), (56, 54, 52), (180, 176, 170)

    fill_col = light if (hovered and not disabled) else base
    draw_rect = rect.move(0, -2) if (hovered and not disabled) else rect

    # Sombra projetada
    shadow_rect = rect.move(0, 4)
    pygame.draw.rect(surface, COL_OUTLINE, shadow_rect)

    # Corpo + borda pixelada
    pygame.draw.rect(surface, fill_col, draw_rect)
    # Brilho superior e sombra interna inferior
    pygame.draw.rect(surface, light, (draw_rect.left + 3, draw_rect.top + 3, draw_rect.width - 6, 4))
    pygame.draw.rect(surface, dark, (draw_rect.left + 3, draw_rect.bottom - 7, draw_rect.width - 6, 4))
    pygame.draw.rect(surface, COL_OUTLINE, draw_rect, 3)

    # Texto com sombra leve
    txt_shadow = font.render(text, True, COL_OUTLINE)
    txt_surf = font.render(text, True, text_col)
    tx = draw_rect.centerx - txt_surf.get_width() // 2
    ty = draw_rect.centery - txt_surf.get_height() // 2
    if text_col != COL_OUTLINE:
        surface.blit(txt_shadow, (tx + 2, ty + 2))
    surface.blit(txt_surf, (tx, ty))


def draw_text_outlined(surface, text, font, color, pos, center=False, outline=COL_OUTLINE, offset=2):
    """Renderiza texto com contorno nítido para leitura perfeita sobre o céu."""
    txt = font.render(text, True, color)
    out = font.render(text, True, outline)
    x, y = pos
    if center:
        x -= txt.get_width() // 2
        y -= txt.get_height() // 2
    for ox, oy in ((-offset, 0), (offset, 0), (0, -offset), (0, offset), (offset, offset)):
        surface.blit(out, (x + ox, y + oy))
    surface.blit(txt, (x, y))
    return pygame.Rect(x, y, txt.get_width(), txt.get_height())


class RetroSFX:
    """Sintetiza efeitos sonoros suaves e orgânicos em memória (sem bips estridentes)."""

    # Cooldown mínimo (ms) para sons frequentes nunca virarem metralhadora irritante
    MIN_INTERVAL_MS = {
        "shoot": 75,
        "boss_hit": 75,
        "enemy_kill": 80,
        "xp": 70,
        "dodge": 130,
        "explosion": 105,
        "lightning": 135,
        "crumble": 120,
        "hover": 55,
        "chest_tick": 42,
        "water": 100,
        "bounce_shroom": 160,
        "shoot_leaf": 55,
        "shoot_ice": 55,
        "shoot_arcane": 55,
        "shoot_star": 55,
        "shoot_corn": 55,
        "armor_clang": 90,
        "heal_pulse": 90,
        "warn_ice": 280,
        "warn_acid": 280,
        "warn_fire": 280,
        "warn_root_spike": 280,
        "warn_arcane_pillar": 280,
        "warn_projectile": 250,
        "warn_sweep": 260,
    }

    def __init__(self):
        self.enabled = True
        self.volume = 0.8
        self.sounds = {}  # name -> pygame.Sound ou lista de variações [Sound, ...]
        self._last_play_ms = {}
        self._var_cursor = {}
        self._dynamic_mode = None
        self._dynamic_channel = None
        self._perc_boss = None
        self._perc_fever = None
        try:
            if not pygame.mixer.get_init():
                return

            # --- Sons de combate frequentes: suaves, quentes, baixinhos e com variações de pitch ---
            # Tiro: "thwip / pop" macio de semente (zero onda quadrada estridente!)
            self.sounds["shoot"] = [
                self._build_soft_pop(310, 128, 0.042, 0.085, noise_mix=0.22, cutoff=0.26),
                self._build_soft_pop(340, 140, 0.040, 0.082, noise_mix=0.20, cutoff=0.28),
                self._build_soft_pop(285, 118, 0.044, 0.085, noise_mix=0.24, cutoff=0.24),
            ]
            # Acerto em inimigo/chefe: "thud" abafado e satisfatório
            self.sounds["boss_hit"] = [
                self._build_soft_pop(195, 86, 0.048, 0.095, noise_mix=0.18, cutoff=0.22),
                self._build_soft_pop(215, 94, 0.046, 0.090, noise_mix=0.16, cutoff=0.24),
                self._build_soft_pop(178, 78, 0.050, 0.095, noise_mix=0.20, cutoff=0.20),
            ]
            # Morte de inimigo: "bloop" orgânico suave (tipo fruta/bolha)
            self.sounds["enemy_kill"] = [
                self._build_soft_pop(240, 440, 0.068, 0.115, noise_mix=0.10, cutoff=0.30),
                self._build_soft_pop(270, 495, 0.065, 0.112, noise_mix=0.10, cutoff=0.30),
                self._build_soft_pop(220, 405, 0.070, 0.115, noise_mix=0.10, cutoff=0.28),
            ]
            # Cristal de XP: gotinha/marimba pentatônica delicada que sobe suavemente
            self.sounds["xp"] = [
                self._build_marimba_note(523.25, 0.055, 0.068),
                self._build_marimba_note(587.33, 0.055, 0.068),
                self._build_marimba_note(659.25, 0.055, 0.068),
                self._build_marimba_note(783.99, 0.055, 0.068),
            ]
            # Projétil inimigo batendo no chão: "puf" terroso super discreto (sem bip!)
            self.sounds["dodge"] = [
                self._build_soft_pop(122, 62, 0.045, 0.058, noise_mix=0.45, cutoff=0.14),
                self._build_soft_pop(108, 56, 0.048, 0.055, noise_mix=0.48, cutoff=0.13),
            ]

            # --- Movimento e UI: toque de madeira e vento suave ---
            self.sounds["click"] = self._build_soft_pop(420, 230, 0.032, 0.11, noise_mix=0.12, cutoff=0.28)
            self.sounds["hover"] = self._build_marimba_note(440, 0.024, 0.045)
            self.sounds["jump"] = self._build_soft_pop(230, 470, 0.095, 0.125, noise_mix=0.05, cutoff=0.32)
            self.sounds["double_jump"] = self._build_soft_pop(330, 620, 0.095, 0.125, noise_mix=0.05, cutoff=0.34)
            self.sounds["dash"] = self._build_whoosh(0.10, 0.13, f_start=260, f_end=520)
            self.sounds["perfect_dodge"] = self._build_melody([(587.33, 0.045), (880.0, 0.085)], 0.16)

            # --- Impactos & Poderes: encorpados e musicais (sem distorção aguda) ---
            self.sounds["hit"] = self._build_soft_pop(175, 58, 0.20, 0.24, noise_mix=0.35, cutoff=0.18)
            self.sounds["shield_break"] = self._build_soft_pop(540, 190, 0.16, 0.19, noise_mix=0.22, cutoff=0.28)
            self.sounds["explosion"] = self._build_soft_pop(118, 38, 0.15, 0.18, noise_mix=0.55, cutoff=0.14)
            self.sounds["lightning"] = self._build_whoosh(0.15, 0.18, f_start=720, f_end=150, rumble=True)
            self.sounds["crumble"] = self._build_soft_pop(160, 74, 0.075, 0.08, noise_mix=0.50, cutoff=0.16)

            # --- Coletáveis e Fanfarras (timbre quente de marimba/flauta 16-bit) ---
            self.sounds["pickup"] = self._build_melody([(523.25, 0.05), (659.25, 0.05), (783.99, 0.085)], 0.17)
            self.sounds["golden"] = self._build_melody(
                [(587.33, 0.048), (783.99, 0.048), (987.77, 0.055), (1174.66, 0.11)], 0.19
            )
            self.sounds["powerup"] = self._build_melody(
                [(440.0, 0.055), (554.37, 0.055), (659.25, 0.055), (880.0, 0.12)], 0.18
            )
            self.sounds["speed"] = self._build_melody(
                [(523.25, 0.042), (659.25, 0.042), (783.99, 0.042), (1046.5, 0.095)], 0.17
            )
            self.sounds["super_shot"] = self._build_melody(
                [(392.0, 0.04), (587.33, 0.04), (783.99, 0.05), (1046.5, 0.12)], 0.20
            )
            self.sounds["level_up"] = self._build_melody(
                [(523.25, 0.06), (659.25, 0.06), (783.99, 0.065), (1046.5, 0.16)], 0.21
            )
            self.sounds["draft"] = self._build_melody([(440.0, 0.055), (587.33, 0.055), (880.0, 0.12)], 0.17)
            self.sounds["boss_defeat"] = self._build_melody(
                [(523.25, 0.075), (659.25, 0.075), (783.99, 0.075), (1046.5, 0.095), (1318.5, 0.22)], 0.24
            )
            self.sounds["gameover"] = self._build_melody(
                [(392.0, 0.11), (349.23, 0.11), (311.13, 0.13), (261.63, 0.26)], 0.21
            )
            # --- Fase 1 v3.1: Baús, Roleta, Jackpot, Febre da Horta e Elites ---
            self.sounds["chest_drop"] = self._build_melody([(329.63, 0.045), (523.25, 0.055), (783.99, 0.09)], 0.18)
            self.sounds["chest_tick"] = self._build_marimba_note(740.0, 0.025, 0.08)
            self.sounds["chest_open"] = self._build_melody(
                [(523.25, 0.055), (659.25, 0.055), (783.99, 0.065), (1046.5, 0.14)], 0.21
            )
            self.sounds["jackpot"] = self._build_melody(
                [(523.25, 0.05), (659.25, 0.05), (783.99, 0.05), (1046.5, 0.06), (1318.51, 0.07), (1567.98, 0.20)], 0.23
            )
            self.sounds["fever_on"] = self._build_melody(
                [(523.25, 0.05), (659.25, 0.05), (783.99, 0.055), (1046.5, 0.16)], 0.22
            )
            self.sounds["elite_spawn"] = self._build_melody([(220.0, 0.08), (185.0, 0.14)], 0.19)
            # --- Fase 2 v3.2: Canteiros Vivos (Jardinagem de Combate) ---
            self.sounds["plant"] = self._build_melody([(261.63, 0.045), (392.0, 0.075)], 0.16)
            self.sounds["water"] = self._build_melody([(587.33, 0.035), (783.99, 0.04), (987.77, 0.06)], 0.14)
            self.sounds["harvest"] = self._build_melody(
                [(523.25, 0.05), (659.25, 0.05), (783.99, 0.055), (1046.5, 0.065), (1318.51, 0.14)], 0.22
            )
            self.sounds["bounce_shroom"] = self._build_soft_pop(180, 620, 0.14, 0.19, noise_mix=0.06, cutoff=0.32)
            # --- Fase 3 & Passo 4: Sons distintos por Arma, Harpa de Cura, Eventos & Biomas ---
            self.sounds["shoot_leaf"] = self._build_soft_pop(460, 740, 0.055, 0.11, noise_mix=0.22, cutoff=0.36)
            self.sounds["shoot_knife"] = self._build_soft_pop(1450, 520, 0.052, 0.12, noise_mix=0.58, cutoff=0.62)
            self.sounds["shoot_pistol"] = self._build_soft_pop(920, 140, 0.062, 0.16, noise_mix=0.68, cutoff=0.52)
            self.sounds["shoot_rake"] = self._build_soft_pop(310, 520, 0.072, 0.12, noise_mix=0.28, cutoff=0.30)
            self.sounds["shoot_plasma"] = self._build_soft_pop(1680, 420, 0.068, 0.12, noise_mix=0.12, cutoff=0.55)
            self.sounds["shoot_ice"] = self._build_melody([(1318.51, 0.022), (1760.0, 0.036)], 0.10)
            self.sounds["shoot_arcane"] = self._build_melody([(587.33, 0.025), (880.0, 0.04)], 0.10)
            self.sounds["shoot_star"] = self._build_marimba_note(987.77, 0.048, 0.10)
            self.sounds["shoot_corn"] = self._build_soft_pop(260, 440, 0.06, 0.11, noise_mix=0.14, cutoff=0.25)
            self.sounds["ult_heal_harp"] = self._build_melody(
                [(523.25, 0.055), (659.25, 0.055), (783.99, 0.055), (987.77, 0.055), (1046.5, 0.065), (1318.51, 0.16)], 0.21
            )
            self.sounds["event_start"] = self._build_melody(
                [(392.0, 0.06), (493.88, 0.06), (587.33, 0.06), (783.99, 0.16)], 0.21
            )
            self.sounds["warn_acid"] = self._build_melody([(700,.045),(440,.055),(260,.085)],.27)
            self.sounds["warn_fire"] = self._build_soft_pop(215,1100,.19,.28,noise_mix=.56,cutoff=.50)
            self.sounds["warn_root_spike"] = self._build_melody([(150,.07),(150,.11)],.32)
            self.sounds["warn_arcane_pillar"] = self._build_melody([(370,.055),(587,.055),(370,.13)],.25)
            self.sounds["warn_projectile"] = self._build_soft_pop(1160,570,.11,.27,noise_mix=.50,cutoff=.64)
            self.sounds["warn_ice"] = self._build_melody([(988,.06),(1318,.09),(988,.1)],.22)
            self.sounds["warn_sweep"] = self._build_melody([(230,.095),(480,.14)],.28)
            self.sounds["mole_warn"] = self._build_soft_pop(150, 90, 0.11, 0.16, noise_mix=0.45, cutoff=0.18)
            self.sounds["heal_pulse"] = self._build_melody([(523.25, 0.04), (659.25, 0.04), (783.99, 0.08)], 0.13)
            self.sounds["armor_clang"] = self._build_soft_pop(820, 460, 0.075, 0.15, noise_mix=0.28, cutoff=0.42)
            self._perc_boss = self._build_percussion_loop(150, "boss")
            self._perc_boss_rage = self._build_percussion_loop(184, "boss_rage")
            self._perc_fever = self._build_percussion_loop(164, "fever")
            self._biome_loops = [self._build_biome_ambience(i) for i in range(6)]
            self._biome_channel = None
            self._biome_idx = None
            self.set_volume(self.volume)
        except Exception:
            self.sounds = {}

    def set_volume(self, volume):
        self.volume = max(0.0, min(1.0, float(volume)))
        eff = self.volume * 0.85
        for item in self.sounds.values():
            targets = item if isinstance(item, list) else [item]
            for snd in targets:
                try:
                    snd.set_volume(eff)
                except Exception:
                    pass
        if self._dynamic_channel is not None:
            try:
                if self.enabled:
                    self._dynamic_channel.set_volume(self.volume * 0.26)
                else:
                    self._dynamic_channel.stop()
                    self._dynamic_mode = None
            except Exception:
                pass
        if getattr(self, "_biome_channel", None) is not None:
            try:
                if self.enabled:
                    self._biome_channel.set_volume(self.volume * 0.13)
                else:
                    self._biome_channel.stop()
                    self._biome_idx = None
            except Exception:
                pass

    def _build_percussion_loop(self, bpm, style="boss"):
        """Sintetiza loop curto de percussão dinâmica para Chefe ou Febre da Horta."""
        freq_hz, _fmt, _ch = pygame.mixer.get_init()
        beat_dur = 60.0 / max(80, bpm)
        total_beats = 4
        n_total = max(1, int(freq_hz * beat_dur * total_beats))
        samples = [0.0] * n_total
        step_n = max(1, n_total // 8)
        seed = 9187 if style == "boss" else 4219
        for step in range(8):
            start_i = step * step_n
            is_kick = (step % 2 == 0) if style == "boss" else (step in (0, 3, 4))
            hit_len = min(int(freq_hz * 0.11), n_total - start_i)
            lp = 0.0
            for j in range(hit_len):
                u = j / float(max(1, hit_len))
                if is_kick:
                    f = (118.0 - 72.0 * u) if style == "boss" else (142.0 - 64.0 * u)
                    val = math.sin(2.0 * math.pi * f * (j / freq_hz)) * math.exp(-5.5 * u) * 0.52
                else:
                    seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
                    noise = (seed / 0xFFFFFFFF) * 2.0 - 1.0
                    lp += 0.35 * (noise - lp)
                    pulse = 0.25 * math.sin(2.0 * math.pi * (587.33 if style == "fever" else 293.66) * (j / freq_hz))
                    val = (noise - lp * 0.65 + pulse * (0.6 if style == "fever" else 0.15)) * math.exp(-9.0 * u) * 0.28
                samples[start_i + j] += val
        return pygame.mixer.Sound(buffer=self._pack_mono(samples))

    def _build_biome_ambience(self, stage_idx):
        """Sintetiza som ambiente leve e temático (1.8s em loop suave) para cada um dos 6 biomas."""
        freq_hz, _fmt, _ch = pygame.mixer.get_init()
        dur = 1.8
        n_total = max(1, int(freq_hz * dur))
        samples = [0.0] * n_total
        seed = 1337 + stage_idx * 7919
        lp = 0.0
        # Frequência base sutil por bioma (vento, estufa, crepúsculo, vulcão, caverna, noite)
        drone_hz = (220.0, 293.66, 196.0, 72.0, 146.83, 246.94)[stage_idx % 6]
        cutoff = (0.04, 0.07, 0.05, 0.025, 0.035, 0.06)[stage_idx % 6]
        for i in range(n_total):
            t = i / float(freq_hz)
            u = i / float(n_total)
            env = math.sin(u * math.pi)
            seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
            noise = (seed / 0xFFFFFFFF) * 2.0 - 1.0
            lp += cutoff * (noise - lp)
            pad = math.sin(2.0 * math.pi * drone_hz * t) * 0.14 * env
            chirp = 0.0
            if stage_idx == 0 and 0.35 < u < 0.43:
                chirp = math.sin(2.0 * math.pi * (1650.0 + 450.0 * math.sin(t * 45.0)) * t) * 0.18 * math.sin(((u - 0.35) / 0.08) * math.pi)
            elif stage_idx == 5 and (0.20 < u < 0.25 or 0.65 < u < 0.70):
                chirp = math.sin(2.0 * math.pi * 2400.0 * t) * 0.10
            samples[i] = (lp * 0.42 + pad + chirp) * 0.45
        return pygame.mixer.Sound(buffer=self._pack_mono(samples))

    def set_biome_ambience(self, stage_idx):
        """Ativa/alterna som ambiente suave do bioma (0..5 ou None para silenciar)."""
        target = stage_idx if (self.enabled and stage_idx is not None and 0 <= stage_idx < 6) else None
        if target == getattr(self, "_biome_idx", None):
            return
        self._biome_idx = target
        try:
            if not pygame.mixer.get_init() or pygame.mixer.get_num_channels() < 8:
                return
            ch = pygame.mixer.Channel(6)
            self._biome_channel = ch
            if target is None or not getattr(self, "_biome_loops", None):
                ch.stop()
                return
            ch.set_volume(self.volume * 0.13)
            ch.play(self._biome_loops[target], loops=-1)
        except Exception:
            pass

    def set_dynamic_layer(self, mode):
        """Ativa/alterna camada rítmica ('boss', 'boss_rage', 'fever' ou None) sem interromper a música principal."""
        target = mode if (self.enabled and mode in ("boss", "boss_rage", "fever")) else None
        if target == self._dynamic_mode:
            return
        self._dynamic_mode = target
        try:
            if not pygame.mixer.get_init() or pygame.mixer.get_num_channels() < 8:
                return
            ch = pygame.mixer.Channel(7)
            self._dynamic_channel = ch
            if target is None:
                ch.stop()
                return
            if target == "boss_rage":
                snd = getattr(self, "_perc_boss_rage", self._perc_boss)
            elif target == "boss":
                snd = self._perc_boss
            else:
                snd = self._perc_fever
            if snd is None:
                ch.stop()
                return
            ch.set_volume(self.volume * (0.31 if target == "boss_rage" else 0.26))
            ch.play(snd, loops=-1)
        except Exception:
            pass

    def _pack_mono(self, samples_float):
        _freq_hz, _fmt, channels = pygame.mixer.get_init()
        buf = array.array("h")
        for s in samples_float:
            clamped = max(-0.98, min(0.98, s))
            v = int(32767 * clamped)
            if channels == 2:
                buf.append(v)
                buf.append(v)
            else:
                buf.append(v)
        return buf

    def _build_soft_pop(self, f_start, f_end, duration, volume, noise_mix=0.15, cutoff=0.25):
        """Sintetiza um pop/thud suave com seno quente + ruído filtrado passa-baixa e decay exponencial."""
        freq_hz, _fmt, _ch = pygame.mixer.get_init()
        n = max(1, int(freq_hz * duration))
        phase = 0.0
        lp = 0.0
        seed = int((f_start * 13 + f_end * 7) * 100) & 0xFFFF
        out = []
        atk_n = max(1, int(freq_hz * 0.004))
        for i in range(n):
            u = i / float(n)
            # Curva exponencial de pitch (muito mais natural que linear!)
            f = f_start * ((f_end / max(1.0, f_start)) ** u)
            phase += 2.0 * math.pi * f / freq_hz
            tone = 0.82 * math.sin(phase) + 0.18 * math.sin(phase * 2.0)
            # Gerador determinístico rápido de ruído filtrado
            seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
            noise = ((seed / 0xFFFFFFFF) * 2.0 - 1.0)
            lp += cutoff * (noise - lp)
            raw = (1.0 - noise_mix) * tone + noise_mix * lp
            # Envelope: ataque instantâneo macio + decay exponencial natural
            atk = min(1.0, i / float(atk_n))
            dec = math.exp(-4.6 * u) * (1.0 - u ** 4)
            out.append(raw * atk * dec * volume)
        return pygame.mixer.Sound(buffer=self._pack_mono(out))

    def _build_whoosh(self, duration, volume, f_start=260, f_end=520, rumble=False):
        """Sintetiza um whoosh de vento/raio macio sem aspereza."""
        freq_hz, _fmt, _ch = pygame.mixer.get_init()
        n = max(1, int(freq_hz * duration))
        phase = 0.0
        lp1 = 0.0
        lp2 = 0.0
        seed = int((f_start + f_end) * 31) & 0xFFFF
        out = []
        for i in range(n):
            u = i / float(n)
            f = f_start + (f_end - f_start) * u
            phase += 2.0 * math.pi * f / freq_hz
            seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
            noise = ((seed / 0xFFFFFFFF) * 2.0 - 1.0)
            c = 0.24 if not rumble else 0.16
            lp1 += c * (noise - lp1)
            lp2 += (c * 0.65) * (lp1 - lp2)
            body = math.sin(phase) * (0.45 if rumble else 0.28)
            env = math.sin(math.pi * u) ** 0.7 * math.exp(-2.2 * u)
            out.append((lp2 * 0.85 + body) * env * volume)
        return pygame.mixer.Sound(buffer=self._pack_mono(out))

    def _build_marimba_samples(self, freq, duration, volume):
        """Nota musical suave estilo marimba/kalimba (combina perfeitamente com a música de fundo)."""
        freq_hz, _fmt, _ch = pygame.mixer.get_init()
        n = max(1, int(freq_hz * duration))
        phase = 0.0
        atk_n = max(1, int(freq_hz * 0.005))
        out = []
        for i in range(n):
            u = i / float(n)
            phase += 2.0 * math.pi * freq / freq_hz
            # Fundamental quente + 2º harmônico suave que decai mais rápido
            val = 0.80 * math.sin(phase) + 0.16 * math.sin(phase * 2.0) * math.exp(-6.0 * u) + 0.04 * math.sin(phase * 3.0) * math.exp(-9.0 * u)
            atk = min(1.0, i / float(atk_n))
            dec = math.exp(-3.4 * u) * (1.0 - u ** 3)
            out.append(val * atk * dec * volume)
        return out

    def _build_marimba_note(self, freq, duration, volume):
        return pygame.mixer.Sound(buffer=self._pack_mono(self._build_marimba_samples(freq, duration, volume)))

    def _build_melody(self, notes, volume):
        full = []
        for freq, dur in notes:
            full.extend(self._build_marimba_samples(freq, dur, volume))
        return pygame.mixer.Sound(buffer=self._pack_mono(full))

    def play(self, name):
        if not self.enabled:
            return
        item = self.sounds.get(name)
        if not item:
            return
        min_gap = self.MIN_INTERVAL_MS.get(name, 0)
        if min_gap > 0:
            now_ms = pygame.time.get_ticks()
            if (now_ms - self._last_play_ms.get(name, -9999)) < min_gap:
                return
            self._last_play_ms[name] = now_ms

        if isinstance(item, list):
            idx = self._var_cursor.get(name, 0) % len(item)
            self._var_cursor[name] = idx + 1
            snd = item[idx]
        else:
            snd = item
        try:
            if name.startswith("warn_"):
                for index in (2,3):
                    channel = pygame.mixer.Channel(index)
                    if not channel.get_busy():
                        channel.play(snd)
                        return
            snd.play()
        except Exception:
            pass
