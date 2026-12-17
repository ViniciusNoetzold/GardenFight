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
    draw_text_outlined,
)


def _make_white_flash(surf):
    flash = surf.copy()
    w, h = flash.get_size()
    flash.lock()
    for y in range(h):
        for x in range(w):
            r, g, b, a = flash.get_at((x, y))
            if a > 20:
                flash.set_at((x, y), (255, 255, 255, a))
    flash.unlock()
    return flash


EVENT_DEFS = {
    "rime": dict(id="rime",name="GEADA AZUL",short_bonus="GELO • HORDA LENTA",
                 banner_sub="Tiros de gelo e pragas lentas. Detone as marcas com raios!",
                 duration=16.,accent=(117,225,255),enemy_speed_mult=.72,enemy_fire_mult=1.12,xp_mult=1.15,spoils_mult=1.),
    "embers": dict(id="embers",name="FULIGEM RUBRA",short_bonus="FOGO • DASH GELA",
                   banner_sub="Tiros de fogo! Use o dash e atire para provocar choque térmico.",
                   duration=18.,accent=(255,144,85),enemy_speed_mult=1.1,enemy_fire_mult=1.,xp_mult=1.,spoils_mult=1.3),
    "golden_rain": {
        "id": "golden_rain",
        "name": "CHUVA DE TOMATES DOURADOS",
        "short_bonus": "+ITENS DO CÉU! HORDA VELOZ",
        "banner_sub": "Itens chovem do céu enquanto a horda acelera!",
        "duration": 15.0,
        "accent": COL_GOLD,
        "enemy_speed_mult": 1.22,
        "enemy_fire_mult": 1.0,
        "xp_mult": 1.0,
        "spoils_mult": 1.0,
    },
    "garden_eclipse": {
        "id": "garden_eclipse",
        "name": "ECLIPSE DA HORTA",
        "short_bonus": "2x XP & 2x ESPÓLIOS!",
        "banner_sub": "Inimigos furiosos! Mas XP e Espólios em DOBRO!",
        "duration": 20.0,
        "accent": COL_PURPLE,
        "enemy_speed_mult": 1.25,
        "enemy_fire_mult": 1.25,
        "xp_mult": 2.0,
        "spoils_mult": 2.0,
    },
    "diver_frenzy": {
        "id": "diver_frenzy",
        "name": "FRENESI DE MERGULHADORES",
        "short_bonus": "+25% XP/ESP • ATAQUES RASANTES!",
        "banner_sub": "Enxame de mergulhadores! Fique atento às linhas !",
        "duration": 14.0,
        "accent": COL_RED_LIGHT,
        "enemy_speed_mult": 1.18,
        "enemy_fire_mult": 1.0,
        "xp_mult": 1.25,
        "spoils_mult": 1.25,
    },
}


class DynamicEventManager:
    """Gerencia Eventos Surpresa dinâmicos durante as ondas (Fase 3 v3.3)."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.active_id = None
        self.timer = 0.0
        self.duration = 0.0
        self.waves_since_event = 0
        self.action_timer = 0.0
        self.last_event_id = None

    def is_active(self, eid=None):
        if self.active_id is None:
            return False
        if eid is None:
            return True
        return self.active_id == eid

    def current(self):
        return EVENT_DEFS.get(self.active_id)

    def start_event(self, eid):
        cfg = EVENT_DEFS.get(eid)
        if not cfg:
            return None
        self.active_id = eid
        self.last_event_id = eid
        self.duration = float(cfg["duration"])
        self.timer = float(cfg["duration"])
        self.waves_since_event = 0
        self.action_timer = 1.4 if eid == "diver_frenzy" else 0.0
        return cfg

    def maybe_trigger_for_wave(self, wave_num, is_boss=False, mode="INFINITE", stage_index=0, force_storm=False):
        """Avalia se dispara um Evento Surpresa ao iniciar uma onda normal."""
        if is_boss or self.active_id is not None:
            return None
        inf_like = mode in ("INFINITE", "DAILY")
        eligible = (inf_like and (wave_num >= 2 if force_storm else wave_num >= 3)) or (
            mode == "CAMPAIGN" and (force_storm or stage_index >= 1 or wave_num >= 4)
        )
        if not eligible:
            return None

        self.waves_since_event += 1
        chance = 0.88 if force_storm else (0.42 if inf_like else 0.35)
        if force_storm or self.waves_since_event >= 3 or random.random() < chance:
            pool = [k for k in EVENT_DEFS if k != self.last_event_id] or list(EVENT_DEFS.keys())
            pick = random.choice(pool)
            return self.start_event(pick)
        return None

    def update(self, dt):
        if self.active_id is None:
            return None
        self.timer -= dt
        sig = None
        if self.active_id == "diver_frenzy":
            self.action_timer -= dt
            if self.action_timer <= 0.0:
                self.action_timer = 3.1
                sig = "DIVER_BURST"
        if self.timer <= 0.0:
            self.active_id = None
            self.timer = 0.0
            self.duration = 0.0
            return "ENDED"
        return sig

    @property
    def xp_mult(self):
        cfg = self.current()
        return cfg["xp_mult"] if cfg else 1.0

    @property
    def spoils_mult(self):
        cfg = self.current()
        return cfg["spoils_mult"] if cfg else 1.0

    @property
    def enemy_speed_mult(self):
        cfg = self.current()
        return cfg["enemy_speed_mult"] if cfg else 1.0

    @property
    def enemy_fire_mult(self):
        cfg = self.current()
        return cfg["enemy_fire_mult"] if cfg else 1.0

    def draw_world_overlay(self, world, world_w, world_h, t_now, animations_enabled=True):
        if self.active_id is None:
            return
        if self.active_id == "golden_rain":
            veil = pygame.Surface((world_w, world_h), pygame.SRCALPHA)
            a = 30 + (int(math.sin(t_now * 4.0) * 10) if animations_enabled else 0)
            veil.fill((255, 208, 64, a))
            world.blit(veil, (0, 0))
            for i in range(4):
                rx = int(((i * 380 + t_now * 45) % (world_w + 180)) - 90)
                beam = pygame.Surface((90, world_h), pygame.SRCALPHA)
                pygame.draw.polygon(beam, (255, 240, 140, 26), [(10, 0), (80, 0), (50, world_h), (0, world_h)])
                world.blit(beam, (rx, 0))
        elif self.active_id == "garden_eclipse":
            veil = pygame.Surface((world_w, world_h), pygame.SRCALPHA)
            veil.fill((24, 12, 46, 108))
            world.blit(veil, (0, 0))
            # Lua escura cobrindo o sol em (WORLD_W - 88, 134)
            sx, sy = world_w - 88, 134
            glow_r = 66 + (int(math.sin(t_now * 5.0) * 4) if animations_enabled else 0)
            corona = pygame.Surface((glow_r * 2 + 8, glow_r * 2 + 8), pygame.SRCALPHA)
            pygame.draw.circle(corona, (186, 86, 255, 92), (glow_r + 4, glow_r + 4), glow_r)
            pygame.draw.circle(corona, (255, 206, 88, 150), (glow_r + 4, glow_r + 4), 40, 3)
            world.blit(corona, (sx - glow_r - 4, sy - glow_r - 4))
            pygame.draw.circle(world, (22, 14, 34), (sx, sy), 34)
            pygame.draw.circle(world, COL_GOLD, (sx, sy), 35, 2)
        elif self.active_id == "diver_frenzy":
            vig = pygame.Surface((world_w, world_h), pygame.SRCALPHA)
            a = 38 + (int(abs(math.sin(t_now * 6.0)) * 28) if animations_enabled else 16)
            pygame.draw.rect(vig, (230, 44, 58, a), (0, 0, world_w, world_h), 18)
            world.blit(vig, (0, 0))

    def draw_hud_banner(self, surface, width, top_y, font_small, t_now):
        cfg = self.current()
        if not cfg:
            return
        txt = f"{cfg['name']} ({self.timer:.1f}s) • {cfg['short_bonus']}"
        tw, _ = font_small.size(txt)
        bw = min(width - 40, max(430, tw + 34))
        bh = 26
        box = pygame.Rect(width // 2 - bw // 2, top_y, bw, bh)
        bg = (48, 34, 14) if self.active_id == "golden_rain" else ((36, 18, 52) if self.active_id == "garden_eclipse" else (54, 18, 24))
        pygame.draw.rect(surface, bg, box)
        ratio = max(0.0, min(1.0, self.timer / max(0.1, self.duration)))
        fill_w = int((box.width - 4) * ratio)
        if fill_w > 0:
            pygame.draw.rect(surface, cfg["accent"], (box.left + 2, box.bottom - 5, fill_w, 3))
        pygame.draw.rect(surface, COL_OUTLINE, box, 2)
        pygame.draw.rect(surface, cfg["accent"], box.inflate(-2, -2), 1)
        draw_text_outlined(surface, txt, font_small, cfg["accent"], (box.centerx, box.centery - 2), center=True, offset=1)


def load_special_enemy_sprites():
    """Gera os sprites pixel-art da Toupeira Furtiva, Abelha Curandeira e Besouro Blindado."""
    mole_mound_grid = [
        "....OOOOOO....",
        "..OOBBBBBBOO..",
        ".OBBDDDBBBBBO.",
        "OBBDDDDDDDDDBO",
        "OOOOOOOOOOOOOO",
    ]
    mole_mound = _render_pixel_grid(
        mole_mound_grid,
        {"O": COL_OUTLINE, "B": (128, 76, 38), "D": (84, 48, 22)},
        scale=3,
    )

    mole_grid = [
        "..OOOOOOOO..",
        ".OBBBBBBBBO.",
        "OBBWOBBOWBBO",
        "OBBPPPPPPBBO",
        "OBBWWPPWWBBO",
        ".OBBBBBBBBO.",
        ".OODDDDDDOO.",
        "OOOOOOOOOOOO",
    ]
    mole = _render_pixel_grid(
        mole_grid,
        {"O": COL_OUTLINE, "B": (132, 82, 46), "D": (86, 52, 28), "W": COL_WHITE, "P": (236, 128, 146)},
        scale=4,
    )

    bee_grid = [
        ".OO......OO.",
        "OWWO....OWWO",
        ".OOWOOOOOWO.",
        "..OGYYYYGO..",
        ".OYOYYYYOYO.",
        "OYYOGGGGOYYO",
        ".OYYOOOOYYO.",
        "..OYYOOYYO..",
        "....OOOO....",
    ]
    healer_bee = _render_pixel_grid(
        bee_grid,
        {"O": COL_OUTLINE, "W": (222, 248, 255), "G": COL_GREEN_LIGHT, "Y": COL_GOLD},
        scale=4,
    )

    beetle_grid = [
        "..O......O..",
        ".OAO....OAO.",
        "..OAAAAAAO..",
        ".OAAWWWWAAO.",
        "OAASSSSSSAOO",
        "OAASSWWSSAAO",
        "OAAASSSSAAAO",
        ".OAAAAAAAAO.",
        "..OOOOOOOO..",
    ]
    armored_beetle = _render_pixel_grid(
        beetle_grid,
        {"O": COL_OUTLINE, "A": (74, 96, 128), "S": (124, 152, 194), "W": (214, 232, 252)},
        scale=4,
    )

    return {
        "mole_mound": mole_mound,
        "mole": mole,
        "mole_flash": _make_white_flash(mole),
        "healer_bee": healer_bee,
        "healer_bee_flash": _make_white_flash(healer_bee),
        "armored_beetle": armored_beetle,
        "armored_beetle_flash": _make_white_flash(armored_beetle),
    }


class StealthMole:
    """Toupeira Furtiva: avisa no chão/bloco com '!' e emerge para surpreender quem fica parado."""

    def __init__(self, x, ground_y, hp=38, score_value=55):
        self.uid = id(self)
        self.x = float(x)
        self.ground_y = float(ground_y)
        self.hp = int(hp)
        self.max_hp = int(hp)
        self.score_value = int(score_value)
        self.xp_gems = 2
        self.dash_dodged = False
        self.state = "WARNING"  # WARNING -> EMERGED -> BURROWING
        self.state_timer = 0.95
        self.hit_flash = 0.0
        self.slow_timer = 0.0
        self.pop_ratio = 0.0
        self.done = False

    def update(self, dt, slow_factor=1.0):
        if self.slow_timer > 0:
            self.slow_timer = max(0.0, self.slow_timer - dt)
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)
        step = dt * slow_factor * (0.68 if self.slow_timer > 0 else 1.0)
        self.state_timer -= step

        if self.state == "WARNING":
            if self.state_timer <= 0:
                self.state = "EMERGED"
                self.state_timer = 2.35
                self.pop_ratio = 0.25
        elif self.state == "EMERGED":
            self.pop_ratio = min(1.0, self.pop_ratio + dt * 7.5)
            if self.state_timer <= 0:
                self.state = "BURROWING"
                self.state_timer = 0.28
        elif self.state == "BURROWING":
            self.pop_ratio = max(0.0, self.pop_ratio - dt * 5.0)
            if self.state_timer <= 0:
                self.done = True

    def get_rect(self):
        h = max(18, int(36 * self.pop_ratio))
        return pygame.Rect(int(self.x - 20), int(self.ground_y - h - 6), 40, h)

    def draw(self, world, sprites, font_btn, t_now):
        mound = sprites["mole_mound"]
        shake_x = int(math.sin(t_now * 36.0) * 3) if self.state == "WARNING" else 0
        mound_rect = mound.get_rect(midbottom=(int(self.x + shake_x), int(self.ground_y + 2)))

        if self.state == "WARNING":
            world.blit(mound, mound_rect)
            pulse = 1.0 + 0.15 * math.sin(t_now * 16.0)
            r_warn = int(14 * pulse)
            wx, wy = int(self.x), int(self.ground_y - 42)
            pygame.draw.circle(world, COL_OUTLINE, (wx, wy), r_warn + 2)
            pygame.draw.circle(world, COL_RED, (wx, wy), r_warn)
            draw_text_outlined(world, "!", font_btn, COL_WHITE, (wx, wy), center=True, offset=1)
        else:
            spr = sprites["mole_flash"] if self.hit_flash > 0 else sprites["mole"]
            lift = int(spr.get_height() * self.pop_ratio)
            mole_r = spr.get_rect(midbottom=(int(self.x), int(self.ground_y - lift + 26)))
            world.blit(spr, mole_r)
            world.blit(mound, mound_rect)
            if self.hp < self.max_hp:
                bw = 38
                bx = int(self.x - bw // 2)
                by = mole_r.top - 8
                pygame.draw.rect(world, COL_OUTLINE, (bx - 1, by - 1, bw + 2, 6))
                pygame.draw.rect(world, COL_RED, (bx, by, int(bw * max(0.0, self.hp / max(1, self.max_hp))), 4))
