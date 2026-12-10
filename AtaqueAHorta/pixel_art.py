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
    """Sintetiza efeitos sonoros retrô em memória sem depender de arquivos extras."""

    def __init__(self):
        self.enabled = True
        self.volume = 0.8
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                return
            self.sounds["pickup"] = self._build_arpeggio([(523, 0.06), (659, 0.06), (784, 0.09)], 0.28)
            self.sounds["golden"] = self._build_arpeggio(
                [(659, 0.055), (784, 0.055), (1046, 0.06), (1318, 0.12)], 0.32
            )
            self.sounds["powerup"] = self._build_arpeggio(
                [(440, 0.06), (554, 0.06), (659, 0.06), (880, 0.14)], 0.30
            )
            self.sounds["dodge"] = self._build_tone(420, 0.045, 0.10, wave="triangle")
            self.sounds["hit"] = self._build_slide(220, 75, 0.22, 0.35, wave="square")
            self.sounds["shield_break"] = self._build_slide(680, 260, 0.18, 0.28, wave="triangle")
            self.sounds["level_up"] = self._build_arpeggio(
                [(523, 0.07), (659, 0.07), (784, 0.07), (1046, 0.18)], 0.32
            )
            self.sounds["click"] = self._build_tone(640, 0.035, 0.16, wave="square")
            self.sounds["hover"] = self._build_tone(520, 0.022, 0.07, wave="triangle")
            self.sounds["dash"] = self._build_slide(340, 620, 0.08, 0.16, wave="triangle")
            self.sounds["jump"] = self._build_slide(240, 560, 0.10, 0.18, wave="square")
            self.sounds["double_jump"] = self._build_slide(380, 780, 0.10, 0.18, wave="square")
            self.sounds["perfect_dodge"] = self._build_arpeggio([(784, 0.045), (1175, 0.08)], 0.24)
            self.sounds["speed"] = self._build_arpeggio([(587, 0.045), (784, 0.045), (1046, 0.045), (1396, 0.10)], 0.28)
            self.sounds["shoot"] = self._build_slide(660, 420, 0.045, 0.12, wave="square")
            self.sounds["boss_hit"] = self._build_slide(300, 180, 0.04, 0.14, wave="triangle")
            self.sounds["super_shot"] = self._build_arpeggio([(523, 0.04), (784, 0.04), (1046, 0.05), (1568, 0.12)], 0.30)
            self.sounds["boss_defeat"] = self._build_arpeggio(
                [(523, 0.08), (659, 0.08), (784, 0.08), (1046, 0.10), (1318, 0.22)], 0.34
            )
            self.sounds["lightning"] = self._build_slide(1400, 180, 0.16, 0.26, wave="square")
            self.sounds["explosion"] = self._build_slide(190, 55, 0.14, 0.24, wave="square")
            self.sounds["xp"] = self._build_tone(880, 0.032, 0.11, wave="triangle")
            self.sounds["draft"] = self._build_arpeggio([(440, 0.06), (659, 0.06), (880, 0.14)], 0.28)
            self.sounds["crumble"] = self._build_arpeggio([(260, 0.03), (175, 0.035), (115, 0.055)], 0.17)
            self.sounds["gameover"] = self._build_arpeggio(
                [(392, 0.12), (349, 0.12), (311, 0.14), (261, 0.28)], 0.30
            )
            self.set_volume(self.volume)
        except Exception:
            self.sounds = {}

    def set_volume(self, volume):
        self.volume = max(0.0, min(1.0, float(volume)))
        for snd in self.sounds.values():
            try:
                snd.set_volume(self.volume)
            except Exception:
                pass

    def _build_samples(self, freq_fn, duration, volume, wave="square"):
        freq_hz, _fmt, channels = pygame.mixer.get_init()
        n = int(freq_hz * duration)
        buf = array.array("h")
        amp = int(32767 * volume)
        phase = 0.0
        for i in range(n):
            t = i / freq_hz
            f = freq_fn(t, duration)
            phase += 2.0 * math.pi * f / freq_hz
            if wave == "square":
                val = 1.0 if math.sin(phase) >= 0 else -1.0
            elif wave == "triangle":
                val = (2.0 / math.pi) * math.asin(math.sin(phase))
            else:
                val = math.sin(phase)
            # Envelope suave para evitar cliques
            env = min(1.0, i / max(1, int(freq_hz * 0.008)), (n - i) / max(1, int(freq_hz * 0.02)))
            sample = int(amp * val * env)
            if channels == 2:
                buf.append(sample)
                buf.append(sample)
            else:
                buf.append(sample)
        return buf

    def _build_tone(self, freq, duration, volume, wave="square"):
        buf = self._build_samples(lambda t, d: freq, duration, volume, wave)
        return pygame.mixer.Sound(buffer=buf)

    def _build_slide(self, f_start, f_end, duration, volume, wave="square"):
        buf = self._build_samples(
            lambda t, d: f_start + (f_end - f_start) * (t / max(d, 0.001)),
            duration,
            volume,
            wave,
        )
        return pygame.mixer.Sound(buffer=buf)

    def _build_arpeggio(self, notes, volume):
        full = array.array("h")
        for freq, dur in notes:
            full.extend(self._build_samples(lambda t, d, f=freq: f, dur, volume, wave="square"))
        return pygame.mixer.Sound(buffer=full)

    def play(self, name):
        if not self.enabled:
            return
        snd = self.sounds.get(name)
        if snd:
            try:
                snd.play()
            except Exception:
                pass
