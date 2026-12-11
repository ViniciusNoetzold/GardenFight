import math
import random
import pygame

from pixel_art import COL_CYAN, COL_GOLD, COL_GREEN_LIGHT, COL_OUTLINE, COL_PURPLE, COL_RED, COL_RED_LIGHT, COL_WHITE, _render_pixel_grid


def _make_flash(surf):
    fl = surf.copy()
    w, h = fl.get_size()
    fl.lock()
    for y in range(h):
        for x in range(w):
            _r, _g, _b, a = fl.get_at((x, y))
            if a > 40:
                fl.set_at((x, y), (255, 255, 255, a))
    fl.unlock()
    return fl


def make_ground_enemy_sprites():
    """Sprites pixel-art exclusivos para os 4 novos inimigos terrestres corpo-a-corpo."""
    # 1. Lesma Ácida (verde-limão tóxico com antenas brilhantes)
    slug_grid = [
        ".........O..O...",
        "........OYOOYO..",
        ".........OGGO...",
        ".....OOOOOGGGO..",
        "...OOGGLLGGWGO..",
        "..OGGLLPPGGKGO..",
        ".OGGLLPPGGGGGO..",
        "OGGGGGGGGGGGGGO.",
        "OLLLLLLLLLLLLLO.",
        ".OOOOOOOOOOOOO..",
    ]
    slug_pal = {
        "O": COL_OUTLINE,
        "G": (88, 212, 64),
        "L": (162, 248, 92),
        "P": (168, 86, 232),
        "Y": (244, 255, 118),
        "W": COL_WHITE,
        "K": (24, 16, 24),
    }
    slug = _render_pixel_grid(slug_grid, slug_pal, 4)

    # 2. Gafanhoto Saltador (esmeralda + dourado com pernas de mola)
    hop_grid = [
        "..........OO..O.",
        ".........OYOOYO.",
        "....OOO..OGGGO..",
        "...OGGGOOGWKGO..",
        "..OGLLGGGGGGGO..",
        ".OGGOGGLLGGGGO..",
        "OGGO.OOGGGGOO...",
        "OGO...OG..OGO...",
        "OO...OO....OO...",
    ]
    hop_pal = {
        "O": COL_OUTLINE,
        "G": (56, 178, 72),
        "L": (132, 236, 98),
        "Y": COL_GOLD,
        "W": COL_WHITE,
        "K": (24, 16, 20),
    }
    hopper = _render_pixel_grid(hop_grid, hop_pal, 4)

    # 3. Formiga Explosiva (vermelho-carmesim com abdômen incandescente)
    ant_grid = [
        "..OOOO..........",
        ".OFFFFO...OOO...",
        "OFFWWFFO.ORRO...",
        "OFFYYFFOORWKRO..",
        ".OFFFFOORRRRRO..",
        "..OOOO..OOROO...",
        "....OO.OO.OO....",
        "...OO..OO..OO...",
    ]
    ant_pal = {
        "O": COL_OUTLINE,
        "R": (198, 42, 38),
        "F": (255, 124, 34),
        "Y": COL_GOLD,
        "W": (255, 250, 204),
        "K": (24, 14, 14),
    }
    boom_ant = _render_pixel_grid(ant_grid, ant_pal, 4)

    # 4. Tatu-Bola Blindado (esfera metálica segmentada que rola rápido)
    bug_grid = [
        "...OOOOOO...",
        "..OMMMMMMO..",
        ".OMWWMMMMDO.",
        "OMMMOOMMMMDO",
        "OMMMOOMMMMDO",
        "ODDDMMMMDDDO",
        ".ODDDDDDDDO.",
        "..ODDDDDDO..",
        "...OOOOOO...",
    ]
    bug_pal = {
        "O": COL_OUTLINE,
        "M": (122, 148, 178),
        "D": (74, 92, 118),
        "W": (214, 232, 248),
    }
    pill_bug = _render_pixel_grid(bug_grid, bug_pal, 4)

    return {
        "acid_slug": slug,
        "acid_slug_flash": _make_flash(slug),
        "hopper": hopper,
        "hopper_flash": _make_flash(hopper),
        "boom_ant": boom_ant,
        "boom_ant_flash": _make_flash(boom_ant),
        "pill_bug": pill_bug,
        "pill_bug_flash": _make_flash(pill_bug),
    }


GROUND_ENEMY_SPECS = {
    "acid_slug": {
        "name": "Lesma Ácida",
        "hp_mult": 1.05,
        "speed_mult": 0.72,
        "score": 45,
        "xp_gems": 2,
    },
    "hopper": {
        "name": "Gafanhoto Saltador",
        "hp_mult": 0.90,
        "speed_mult": 1.05,
        "score": 50,
        "xp_gems": 2,
    },
    "boom_ant": {
        "name": "Formiga Explosiva",
        "hp_mult": 0.78,
        "speed_mult": 1.24,
        "score": 55,
        "xp_gems": 2,
    },
    "pill_bug": {
        "name": "Tatu-Bola",
        "hp_mult": 1.25,
        "speed_mult": 1.38,
        "score": 60,
        "xp_gems": 3,
    },
}


class HazardZone:
    """Zona de perigo temporária na arena (poça ácida, chão em chamas, espinhos de raiz ou pilar arcano)."""

    def __init__(self, kind, x, y, width=110, height=26, duration=4.0, telegraph=0.0):
        self.kind = kind  # "acid" | "fire" | "root_spike" | "arcane_pillar"
        self.x = float(x)
        self.y = float(y)  # base/chão da zona
        self.width = int(width)
        self.height = int(height)
        self.duration = float(duration)
        self.telegraph = float(telegraph)
        self.t = 0.0

    def update(self, dt):
        self.t += dt
        if self.telegraph > 0:
            self.telegraph = max(0.0, self.telegraph - dt)
        else:
            self.duration = max(0.0, self.duration - dt)

    @property
    def expired(self):
        return self.telegraph <= 0 and self.duration <= 0

    @property
    def is_damaging(self):
        return self.telegraph <= 0 and self.duration > 0

    def get_rect(self):
        if self.kind == "arcane_pillar":
            return pygame.Rect(int(self.x - self.width // 2), 56, self.width, int(self.y - 56))
        if self.kind == "root_spike":
            return pygame.Rect(int(self.x - self.width // 2), int(self.y - self.height), self.width, self.height)
        return pygame.Rect(int(self.x - self.width // 2), int(self.y - self.height), self.width, self.height)

    def draw(self, surface, t_now):
        if self.telegraph > 0:
            # Aviso telegrafado piscante antes de ativar!
            blink = int(t_now * 16) % 2 == 0
            col = COL_PURPLE if self.kind == "arcane_pillar" else (COL_RED_LIGHT if blink else COL_GOLD)
            if self.kind == "arcane_pillar":
                s = pygame.Surface((self.width, int(self.y - 56)), pygame.SRCALPHA)
                s.fill((176, 92, 248, 52 if blink else 26))
                surface.blit(s, (int(self.x - self.width // 2), 56))
                pygame.draw.rect(surface, col, (int(self.x - self.width // 2), 56, self.width, int(self.y - 56)), 2)
            else:
                r = pygame.Rect(int(self.x - self.width // 2), int(self.y - 16), self.width, 16)
                pygame.draw.rect(surface, col, r, 2, border_radius=4)
                pygame.draw.circle(surface, COL_RED, (int(self.x), int(self.y - 30)), 10)
            return

        alpha = int(min(220, max(50, (self.duration / 0.6) * 220))) if self.duration < 0.6 else 220
        if self.kind == "acid":
            r = self.get_rect()
            s = pygame.Surface((r.width + 4, r.height + 10), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (42, 168, 48, int(alpha * 0.85)), (2, 6, r.width, r.height))
            pygame.draw.ellipse(s, (158, 250, 86, alpha), (8, 8, max(8, r.width - 12), max(6, r.height - 6)))
            # Bolhinhas ácidas subindo
            for k in range(3):
                bx = 14 + int(((k * 37 + self.t * 24) % max(12, r.width - 24)))
                by = 8 - int((self.t * 18 + k * 5) % 8)
                pygame.draw.circle(s, (224, 255, 148, alpha), (bx, by), 3)
            surface.blit(s, (r.left - 2, r.top - 6))
        elif self.kind == "fire":
            r = self.get_rect()
            s = pygame.Surface((r.width + 4, r.height + 24), pygame.SRCALPHA)
            pygame.draw.rect(s, (238, 64, 24, int(alpha * 0.85)), (2, 20, r.width, r.height), border_radius=6)
            for fx in range(6, r.width - 6, 14):
                fh = 12 + int(abs(math.sin(t_now * 14.0 + fx)) * 14)
                pts = [(fx, 24), (fx + 7, 24 - fh), (fx + 14, 24)]
                pygame.draw.polygon(s, (255, 146, 36, alpha), pts)
                pts2 = [(fx + 3, 24), (fx + 7, 24 - fh // 2), (fx + 11, 24)]
                pygame.draw.polygon(s, (255, 236, 112, alpha), pts2)
            surface.blit(s, (r.left - 2, r.top - 20))
        elif self.kind == "root_spike":
            r = self.get_rect()
            pts = [
                (r.left + 6, r.bottom),
                (r.centerx, r.top),
                (r.right - 6, r.bottom),
            ]
            pygame.draw.polygon(surface, COL_OUTLINE, [(r.left + 2, r.bottom), (r.centerx, r.top - 4), (r.right - 2, r.bottom)])
            pygame.draw.polygon(surface, (146, 86, 42), pts)
            pygame.draw.polygon(surface, (236, 134, 42), [(r.left + 12, r.bottom), (r.centerx, r.top + 8), (r.right - 12, r.bottom)])
        elif self.kind == "arcane_pillar":
            r = self.get_rect()
            s = pygame.Surface((r.width + 8, r.height), pygame.SRCALPHA)
            pygame.draw.rect(s, (152, 68, 244, int(alpha * 0.72)), (0, 0, r.width + 8, r.height))
            pygame.draw.rect(s, (236, 198, 255, alpha), (r.width // 4 + 4, 0, max(6, r.width // 2), r.height))
            surface.blit(s, (r.left - 4, r.top))
