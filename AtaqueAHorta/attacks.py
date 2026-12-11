import math
import random
import pygame

from pixel_art import (
    COL_CYAN,
    COL_GOLD,
    COL_GREEN_LIGHT,
    COL_OUTLINE,
    COL_PURPLE,
    COL_RED,
    COL_RED_LIGHT,
    COL_WHITE,
    _render_pixel_grid,
)


def _make_scythe_sprite(prism=False):
    grid = [
        "...OOOOOO...",
        "..OCWWWWWO..",
        ".OCCWOOOWWO.",
        ".OCO....OWO.",
        "........OYO.",
        ".......OYO..",
        "......OYO...",
        ".....OYO....",
        "....OOO.....",
    ]
    if prism:
        pal = {"O": COL_OUTLINE, "C": COL_CYAN, "W": COL_WHITE, "Y": (255, 136, 248)}
    else:
        pal = {"O": COL_OUTLINE, "C": COL_GREEN_LIGHT, "W": COL_WHITE, "Y": COL_GOLD}
    return _render_pixel_grid(grid, pal, scale=3)


class ScytheBoomerang:
    """Foice Bumerangue que corta inimigos na ida e retorna girando até o jogador."""

    _SPRITE_NORMAL = None
    _SPRITE_PRISM = None

    def __init__(self, x, y, vx, vy, radius=24.0, damage=16, prism=False, max_age=3.2):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.radius = float(radius)
        self.damage = int(damage)
        self.prism = bool(prism)
        self.age = 0.0
        self.max_age = float(max_age)
        self.spin = random.uniform(0.0, 360.0)
        self.hit_cd = {}
        self.done = False

        if ScytheBoomerang._SPRITE_NORMAL is None:
            ScytheBoomerang._SPRITE_NORMAL = _make_scythe_sprite(prism=False)
            ScytheBoomerang._SPRITE_PRISM = _make_scythe_sprite(prism=True)

    def update(self, dt, player_x, player_y, world_w, world_h):
        self.age += dt
        self.spin = (self.spin + dt * (780.0 if self.prism else 620.0)) % 360.0

        # Decrementa cooldown de acerto por alvo para poder acertar na ida e na volta
        for k in list(self.hit_cd.keys()):
            self.hit_cd[k] -= dt
            if self.hit_cd[k] <= 0.0:
                del self.hit_cd[k]

        if self.age < 0.42:
            # Desacelera suavemente no arco de ida
            drag = max(0.0, 1.0 - 1.55 * dt)
            self.vx *= drag
            self.vy *= drag
        else:
            # Puxa de volta em direção ao jogador
            tx = float(player_x)
            ty = float(player_y - 46.0)
            dx = tx - self.x
            dy = ty - self.y
            dist = max(1.0, math.hypot(dx, dy))
            pull = 1650.0 if self.prism else 1350.0
            self.vx += (dx / dist) * pull * dt
            self.vy += (dy / dist) * pull * dt
            spd = math.hypot(self.vx, self.vy)
            max_spd = 720.0 if self.prism else 600.0
            if spd > max_spd:
                self.vx = (self.vx / spd) * max_spd
                self.vy = (self.vy / spd) * max_spd
            if self.age > 0.68 and dist < 44.0:
                self.done = True

        self.x += self.vx * dt
        self.y += self.vy * dt

        if self.prism:
            if self.x < 32.0:
                self.x = 32.0
                self.vx = abs(self.vx)
            elif self.x > world_w - 32.0:
                self.x = float(world_w - 32.0)
                self.vx = -abs(self.vx)
            if self.y < 60.0:
                self.y = 60.0
                self.vy = abs(self.vy)
            elif self.y > world_h - 48.0:
                self.y = float(world_h - 48.0)
                self.vy = -abs(self.vy)
        elif self.age > self.max_age:
            self.done = True

    def can_hit(self, target_obj):
        return id(target_obj) not in self.hit_cd

    def mark_hit(self, target_obj):
        self.hit_cd[id(target_obj)] = 0.22 if self.prism else 0.28

    def draw(self, surface):
        base = ScytheBoomerang._SPRITE_PRISM if self.prism else ScytheBoomerang._SPRITE_NORMAL
        scale_f = max(0.85, self.radius / 24.0)
        if abs(scale_f - 1.0) > 0.08:
            bw, bh = base.get_size()
            base = pygame.transform.scale(base, (max(18, int(bw * scale_f)), max(18, int(bh * scale_f))))
        rot = pygame.transform.rotate(base, self.spin)
        if self.prism:
            rad = int(self.radius + 4)
            aura = pygame.Surface((rad * 2 + 4, rad * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(aura, (*COL_CYAN, 70), (rad + 2, rad + 2), rad, 2)
            surface.blit(aura, (int(self.x - rad - 2), int(self.y - rad - 2)))
        surface.blit(rot, rot.get_rect(center=(int(self.x), int(self.y))))


class VineWhipSlash:
    """Chicote de Cipó com golpe em arco (ou 360° Carmesim) que apaga projéteis próximos."""

    def __init__(self, player_x, player_y, direction=1, reach=155.0, height=74.0, damage=18, crimson=False, duration=0.28):
        self.px = float(player_x)
        self.py = float(player_y - 48.0)
        self.direction = 0 if crimson else (1 if direction >= 0 else -1)
        self.reach = float(reach)
        self.height = float(height)
        self.damage = int(damage)
        self.crimson = bool(crimson)
        self.duration = float(duration)
        self.age = 0.0
        self.hit_ids = set()
        self.done = False

    def update(self, dt, player_x, player_y):
        self.age += dt
        self.px = float(player_x)
        self.py = float(player_y - 48.0)
        if self.age >= self.duration:
            self.done = True

    def get_hitbox(self):
        if self.direction == 0:
            r = int(self.reach)
            h = int(max(self.height * 1.45, self.reach * 0.92))
            return pygame.Rect(int(self.px - r), int(self.py - h // 2), r * 2, h)
        r = int(self.reach)
        h = int(self.height)
        if self.direction > 0:
            return pygame.Rect(int(self.px - 16), int(self.py - h // 2), r + 16, h)
        return pygame.Rect(int(self.px - r), int(self.py - h // 2), r + 16, h)

    def can_hit(self, target_obj):
        return id(target_obj) not in self.hit_ids

    def mark_hit(self, target_obj):
        self.hit_ids.add(id(target_obj))

    def draw(self, surface):
        u = min(1.0, self.age / max(0.05, self.duration))
        alpha = int(235 * (1.0 - u * 0.72))
        hb = self.get_hitbox()
        s = pygame.Surface((max(8, hb.width), max(8, hb.height)), pygame.SRCALPHA)
        cy = hb.height // 2
        if self.direction == 0:
            outer_c = (*COL_RED_LIGHT, alpha)
            inner_c = (*COL_GOLD, min(255, alpha + 20))
            pts_top = []
            pts_bot = []
            for i in range(13):
                t = i / 12.0
                ang = -math.pi * 0.85 + t * math.pi * 1.70
                rx = hb.width // 2 + math.cos(ang) * (self.reach * (0.65 + 0.35 * u))
                ry = cy + math.sin(ang) * (hb.height * 0.44)
                pts_top.append((rx, ry))
                pts_bot.append((hb.width - rx, ry))
            if len(pts_top) >= 2:
                pygame.draw.lines(s, COL_OUTLINE, False, pts_top, 11)
                pygame.draw.lines(s, outer_c, False, pts_top, 7)
                pygame.draw.lines(s, inner_c, False, pts_top, 3)
        else:
            ox = 16 if self.direction > 0 else hb.width - 16
            pts = []
            prog = min(1.0, u * 1.45)
            for i in range(10):
                frac = (i / 9.0) * prog
                dx = self.direction * self.reach * frac
                wave = math.sin(frac * math.pi * 2.2) * (self.height * 0.24)
                pts.append((ox + dx, cy + wave))
            if len(pts) >= 2:
                pygame.draw.lines(s, COL_OUTLINE, False, pts, 11)
                pygame.draw.lines(s, (*COL_GREEN_LIGHT, alpha), False, pts, 7)
                pygame.draw.lines(s, (*COL_GOLD, alpha), False, pts, 2)
                for px_i, py_i in pts[2::2]:
                    pygame.draw.circle(s, (*COL_RED_LIGHT, alpha), (int(px_i), int(py_i)), 4)
        surface.blit(s, hb.topleft)


class SporeCloud:
    """Nuvem tóxica de Esporos que aplica dano contínuo e lentidão em área."""

    def __init__(self, x, y, radius=68.0, damage=7, meteor_toxic=False, duration=4.4):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-14.0, 14.0)
        self.vy = random.uniform(-8.0, 6.0)
        self.radius = float(radius)
        self.damage = int(damage)
        self.meteor_toxic = bool(meteor_toxic)
        self.duration = float(duration)
        self.age = 0.0
        self.tick_timer = 0.14
        self.tick_ready = False
        self.phase = random.uniform(0.0, math.tau)
        self.done = False

    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.tick_timer -= dt
        self.tick_ready = False
        if self.tick_timer <= 0.0:
            self.tick_timer = 0.36 if self.meteor_toxic else 0.42
            self.tick_ready = True
        if self.age >= self.duration:
            self.done = True

    def draw(self, surface, t_now=0.0):
        fade = 1.0
        if self.duration - self.age < 0.7:
            fade = max(0.0, (self.duration - self.age) / 0.7)
        elif self.age < 0.25:
            fade = max(0.15, self.age / 0.25)

        r = int(self.radius)
        surf = pygame.Surface((r * 2 + 12, r * 2 + 12), pygame.SRCALPHA)
        cx, cy = r + 6, r + 6
        if self.meteor_toxic:
            base_c = (182, 72, 232)
            rim_c = COL_GOLD
            bub_c = (158, 246, 98)
        else:
            base_c = (146, 72, 212)
            rim_c = COL_GREEN_LIGHT
            bub_c = (176, 242, 114)

        pygame.draw.circle(surf, (*base_c, int(68 * fade)), (cx, cy), r)
        pygame.draw.circle(surf, (*rim_c, int(135 * fade)), (cx, cy), r, 2)
        for i in range(5):
            ang = self.phase + t_now * 1.8 + i * (math.tau / 5.0)
            dist = r * 0.48
            bx = int(cx + math.cos(ang) * dist)
            by = int(cy + math.sin(ang) * dist * 0.75)
            br = max(6, int(r * (0.24 + 0.05 * math.sin(t_now * 4.0 + i))))
            pygame.draw.circle(surf, (*bub_c, int(82 * fade)), (bx, by), br)
        surface.blit(surf, (int(self.x - cx), int(self.y - cy)))
