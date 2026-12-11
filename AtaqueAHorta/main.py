import datetime
import math
import os
import queue
import random
import sys
import threading

import pygame
try:
    import pyttsx3
except Exception:
    pyttsx3 = None

from bosses import (
    build_stage_maps,
    draw_arena_platforms,
    load_all_bosses,
    load_minion_sprites,
    load_themed_stage_enemies,
    make_arena_platforms,
    make_orbital_sprite,
    make_seed_shot_sprite,
    make_super_shot_sprite,
    make_tiny_xp_gem_sprite,
    make_xp_gem_sprite,
)
from comandos import (
    get_best_score,
    get_last_player_name,
    get_top_scores,
    nameInput,
    save_score,
    startDatabase,
)
from menu_scene import AnimatedMenuScene
from pixel_art import (
    COL_CREAM,
    COL_CYAN,
    COL_GOLD,
    COL_GREEN_LIGHT,
    COL_MUTED,
    COL_OUTLINE,
    COL_PURPLE,
    COL_RED,
    COL_RED_LIGHT,
    COL_WHITE,
    COL_WOOD_DARK,
    COL_WOOD_LIGHT,
    COL_WOOD_MID,
    RetroSFX,
    crop_and_scale,
    draw_pixel_button,
    draw_pixel_cloud,
    draw_pixel_sun,
    draw_text_outlined,
    draw_wooden_panel,
    make_clock_sprite,
    make_empty_heart_sprite,
    make_golden_carrot_sprite,
    make_heart_sprite,
    make_shield_sprite,
    make_speed_sprite,
    make_tomato_sprite,
)
from upgrades import (
    EVOLUTION_BY_ID,
    RARITY_STYLES,
    UPGRADE_BY_ID,
    PlayerBuild,
    UpgradeDraftUI,
)
from settings_ui import DEFAULT_SETTINGS, SettingsUI, load_settings, save_settings
from save_system import load_game_state, save_game_state
from player_sprites import get_skin_info, load_player_animations, make_skin_projectile_sprites
from skins_ui import SkinsUI
from meta_progression import (
    buy_meta_upgrade,
    calculate_run_spoils,
    get_meta_bonuses,
    infinite_wave_enemy_count,
    infinite_wave_max_concurrent,
    infinite_wave_sector,
    is_infinite_boss_wave,
    is_skin_unlocked,
    load_meta_progress,
    next_infinite_boss_wave,
    save_meta_progress,
    unlock_skin,
)
from meta_shop_ui import MetaShopUI


# --- Resolução de Caminhos (funciona no código-fonte e em .exe empacotado) ---
def get_app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def resource_path(relative_path):
    if getattr(sys, "frozen", False):
        base_path = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


os.chdir(get_app_dir())


# --- Voz assíncrona (não trava os 60 FPS do jogo) ---
class VoiceAnnouncer:
    def __init__(self):
        self.enabled = True
        self._queue = queue.Queue()
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()

    def _worker(self):
        if pyttsx3 is None:
            return
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 165)
            engine.setProperty("volume", 0.9)
        except Exception:
            return
        while True:
            msg = self._queue.get()
            if msg is None:
                break
            if not self.enabled:
                continue
            try:
                engine.say(msg)
                engine.runAndWait()
            except Exception:
                pass

    def say(self, text):
        if not self.enabled:
            return
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break
        self._queue.put(text)


# --- Efeitos Visuais: Partículas, Raios, Explosões, Rastros, Textos ---
class Particle:
    def __init__(self, x, y, vx, vy, color, size, life, gravity=0.22):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.gravity = gravity

    def update(self, dt):
        step = dt * 60.0
        self.x += self.vx * step
        self.y += self.vy * step
        self.vy += self.gravity * step
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        ratio = max(0.0, self.life / self.max_life)
        sz = max(2, int(self.size * (0.4 + 0.6 * ratio)))
        rect = pygame.Rect(int(self.x - sz // 2), int(self.y - sz // 2), sz, sz)
        pygame.draw.rect(surface, COL_OUTLINE, rect.inflate(2, 2))
        pygame.draw.rect(surface, self.color, rect)


class ShatterShard:
    """Fragmento de sprite de item que se esfarela e quica no chão."""

    def __init__(self, piece_surf, x, y, vx, vy, spin, ground_y, life=0.85):
        self.piece = piece_surf
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.angle = random.uniform(0.0, 360.0)
        self.spin = float(spin)
        self.ground_y = float(ground_y)
        self.life = float(life)
        self.max_life = float(life)

    def update(self, dt):
        step = dt * 60.0
        self.x += self.vx * step
        self.y += self.vy * step
        self.vy += 0.24 * step
        self.angle = (self.angle + self.spin * dt) % 360.0
        if self.y >= self.ground_y - 3.0:
            self.y = self.ground_y - 3.0
            if abs(self.vy) > 0.65:
                self.vy = -abs(self.vy) * 0.42
            else:
                self.vy = 0.0
            self.vx *= 0.68
            self.spin *= 0.60
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        ratio = max(0.0, self.life / self.max_life)
        scale = 0.35 + 0.65 * min(1.0, ratio / 0.45)
        rot = pygame.transform.rotozoom(self.piece, self.angle, scale)
        alpha = int(255 * min(1.0, ratio * 2.2))
        rot.set_alpha(alpha)
        surface.blit(rot, rot.get_rect(center=(int(self.x), int(self.y))))


class LightningBeam:
    """Raio elétrico em zigue-zague que cai do céu (sinergia Fúria de Zeus!)."""

    def __init__(self, target_x, target_y, life=0.22):
        self.life = life
        self.max_life = life
        self.points = []
        y = 58
        x = target_x + random.uniform(-28, 28)
        steps = 8
        for i in range(steps + 1):
            frac = i / steps
            py = y + (target_y - y) * frac
            px = target_x if i == steps else (x + (target_x - x) * frac + random.uniform(-22, 22))
            self.points.append((int(px), int(py)))

    def update(self, dt):
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0 or len(self.points) < 2:
            return
        pygame.draw.lines(surface, COL_CYAN, False, self.points, 7)
        pygame.draw.lines(surface, COL_GOLD, False, self.points, 4)
        pygame.draw.lines(surface, COL_WHITE, False, self.points, 2)


class ExplosionRing:
    """Onda de choque explosiva (sinergia Semente Explosiva / Dash Explosivo)."""

    def __init__(self, x, y, max_radius, color=(255, 168, 42), life=0.24):
        self.x = x
        self.y = y
        self.max_radius = max_radius
        self.color = color
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        prog = 1.0 - (self.life / self.max_life)
        rad = max(6, int(self.max_radius * prog))
        alpha = int(200 * (self.life / self.max_life))
        s = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha // 3), (rad + 4, rad + 4), rad)
        pygame.draw.circle(s, (*self.color, alpha), (rad + 4, rad + 4), rad, 4)
        surface.blit(s, (int(self.x - rad - 4), int(self.y - rad - 4)))


class FloatingText:
    def __init__(self, x, y, text, color, font, life=1.0, vy=-55):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.font = font
        self.life = life
        self.max_life = life
        self.vy = vy

    def update(self, dt):
        self.y += self.vy * dt
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = int(255 * min(1.0, (self.life / self.max_life) * 1.4))
        txt = self.font.render(self.text, True, self.color)
        out = self.font.render(self.text, True, COL_OUTLINE)
        w, h = txt.get_width() + 4, txt.get_height() + 4
        temp = pygame.Surface((w, h), pygame.SRCALPHA)
        for ox, oy in ((0, 1), (2, 1), (1, 0), (1, 2), (2, 2)):
            temp.blit(out, (ox, oy))
        temp.blit(txt, (1, 1))
        temp.set_alpha(alpha)
        surface.blit(temp, (int(self.x - w // 2), int(self.y - h // 2)))


class Afterimage:
    def __init__(self, sprite, midbottom, tint_color, life=0.22):
        self.sprite = sprite.copy()
        self.sprite.fill((*tint_color, 180), special_flags=pygame.BLEND_RGBA_MULT)
        self.midbottom = (int(midbottom[0]), int(midbottom[1]))
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = int(175 * max(0.0, self.life / self.max_life))
        self.sprite.set_alpha(alpha)
        surface.blit(self.sprite, self.sprite.get_rect(midbottom=self.midbottom))


# --- Tiros do Jogador (com Homing, Pierce, Ricochete, Crítico, Explosivo e Projéteis de Skin!) ---
class PlayerShot:
    def __init__(
        self,
        x,
        y,
        vx=0.0,
        vy=-14.0,
        damage=10,
        is_super=False,
        pierce=0,
        bounces=0,
        scale_bonus=1.0,
        homing_bonus=0.0,
        crit_bonus=0.0,
        splash_radius=0,
        slow_duration=0.0,
        knockback=0.0,
        spin_speed=0.0,
        trail_colors=None,
        prism_redirect=False,
    ):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.damage = damage
        self.is_super = is_super
        self.pierce_left = pierce
        self.bounces_left = bounces
        self.scale_bonus = scale_bonus
        self.homing_bonus = float(homing_bonus)
        self.crit_bonus = float(crit_bonus)
        self.splash_radius = int(splash_radius)
        self.slow_duration = float(slow_duration)
        self.knockback = float(knockback)
        self.spin_speed = float(spin_speed)
        self.trail_colors = trail_colors or [COL_GREEN_LIGHT, COL_WHITE]
        self.prism_redirect = bool(prism_redirect)
        self.angle = 0.0
        self.hit_ids = set()  # evita acertar o mesmo alvo várias vezes no mesmo frame
        self.age = 0.0

    def update(self, dt, width, homing_strength=0.0, target_pos=None):
        self.age += dt
        if self.spin_speed:
            self.angle = (self.angle + self.spin_speed * dt) % 360.0
        if homing_strength > 0 and target_pos is not None:
            tx, ty = target_pos
            dx = tx - self.x
            dy = ty - self.y
            dist = math.hypot(dx, dy)
            if dist > 4.0:
                speed = math.hypot(self.vx, self.vy)
                desired_vx = (dx / dist) * speed
                desired_vy = (dy / dist) * speed
                blend = min(1.0, homing_strength * dt)
                self.vx += (desired_vx - self.vx) * blend
                self.vy += (desired_vy - self.vy) * blend

        step = dt * 60.0
        self.x += self.vx * step
        self.y += self.vy * step

        # Ricochete nas laterais e teto (com redirecionamento imediato se tiver Prisma Teleguiado!)
        if self.bounces_left > 0:
            bounced = False
            if self.x < 14 and self.vx < 0:
                self.x = 14
                self.vx = -self.vx
                bounced = True
            elif self.x > width - 14 and self.vx > 0:
                self.x = width - 14
                self.vx = -self.vx
                bounced = True
            if self.y < 66 and self.vy < 0:
                self.y = 66
                self.vy = -self.vy
                bounced = True
            if bounced:
                self.bounces_left -= 1
                self.hit_ids.clear()
                if self.prism_redirect and target_pos is not None:
                    tx, ty = target_pos
                    dx, dy = tx - self.x, ty - self.y
                    dist = math.hypot(dx, dy)
                    if dist > 4.0:
                        spd = max(10.0, math.hypot(self.vx, self.vy))
                        self.vx = (dx / dist) * spd
                        self.vy = (dy / dist) * spd

    def get_rect(self, sprite):
        r = sprite.get_rect(center=(int(self.x), int(self.y)))
        if self.scale_bonus > 1.05:
            return r.inflate(int(r.width * 0.25), int(r.height * 0.25))
        return r


# --- Mini-Inimigos Temáticos de Wave (Campanha, Reforços de Boss e Infinito) ---
class MinionEnemy:
    def __init__(
        self,
        kind_idx,
        sprite,
        flash_sprite,
        x,
        y,
        hp,
        speed,
        fire_interval,
        archetype="floater",
        name="Inimigo",
        score_value=35,
        xp_gems=2,
    ):
        self.uid = id(self)
        self.kind_idx = kind_idx
        self.sprite = sprite
        self.flash_sprite = flash_sprite
        self.x = float(x)
        self.y = float(y)
        self.archetype = archetype
        self.name = name
        self.score_value = score_value
        self.xp_gems = xp_gems

        if archetype == "tank":
            self.target_y = float(random.randint(145, 225))
        elif archetype == "diver":
            self.target_y = float(random.randint(120, 185))
        else:
            self.target_y = float(random.randint(115, 275))

        self.hp = hp
        self.max_hp = hp
        self.base_speed = float(speed)
        self.vx = random.choice([-1, 1]) * speed
        self.phase = random.uniform(0, 6.28)
        self.fire_timer = random.uniform(0.9, max(1.1, fire_interval))
        self.fire_interval = fire_interval
        self.hit_flash = 0.0
        self.slow_timer = 0.0

        # Mecânica de mergulho para inimigos 'diver'
        self.dive_cooldown = random.uniform(2.6, 4.4)
        self.telegraph_timer = 0.0
        self.diving = False
        self.dive_vx = 0.0
        self.dive_vy = 0.0

    def update(self, dt, width, slow_factor, player_x=None, ground_y=674):
        if self.slow_timer > 0:
            self.slow_timer = max(0.0, self.slow_timer - dt)
        frost_mult = 0.65 if self.slow_timer > 0 else 1.0
        step_dt = dt * slow_factor * frost_mult
        self.phase += step_dt * (6.4 if self.archetype == "zigzag" else 4.2)
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        if self.archetype == "diver":
            if self.telegraph_timer > 0:
                self.telegraph_timer = max(0.0, self.telegraph_timer - step_dt)
                if self.telegraph_timer <= 0:
                    self.diving = True
                    tx = player_x if player_x is not None else self.x
                    ty = ground_y - 78
                    dx = tx - self.x
                    dy = max(120.0, ty - self.y)
                    dist = max(1.0, math.hypot(dx, dy))
                    spd = 360.0
                    self.dive_vx = (dx / dist) * spd
                    self.dive_vy = (dy / dist) * spd
                self.fire_timer -= step_dt
                return
            elif self.diving:
                self.x += self.dive_vx * step_dt
                self.y += self.dive_vy * step_dt
                self.x = max(44.0, min(width - 44.0, self.x))
                if self.y >= ground_y - 84:
                    self.y = float(ground_y - 84)
                    self.diving = False
                    self.dive_cooldown = random.uniform(3.2, 5.0)
                return
            else:
                self.dive_cooldown -= step_dt
                if self.dive_cooldown <= 0 and self.y >= self.target_y - 12:
                    self.telegraph_timer = 0.55

        if self.y < self.target_y:
            self.y += 175.0 * step_dt
        elif self.y > self.target_y + 22:
            self.y -= 210.0 * step_dt
        else:
            amp = 68.0 if self.archetype == "zigzag" else (16.0 if self.archetype == "tank" else 30.0)
            self.y += math.sin(self.phase) * amp * step_dt
            self.y = max(84.0, min(330.0, self.y))

        self.x += self.vx * step_dt
        if self.x < 100:
            self.x = 100
            self.vx = abs(self.vx)
        elif self.x > width - 100:
            self.x = width - 100
            self.vx = -abs(self.vx)
        self.fire_timer -= step_dt

    def get_rect(self):
        return self.sprite.get_rect(center=(int(self.x), int(self.y))).inflate(-4, -4)


# --- Cristal de XP (Seraph's Last Stand) ---
class XPGem:
    def __init__(self, x, y, value=14, tiny=False):
        self.x = float(x)
        self.y = float(y)
        self.tiny = tiny
        if tiny:
            self.vx = random.uniform(-1.1, 1.1)
            self.vy = random.uniform(-2.4, -1.3)
        else:
            self.vx = random.uniform(-2.2, 2.2)
            self.vy = random.uniform(-3.6, -1.2)
        self.value = value
        self.age = 0.0

    def update(self, dt, ground_y, platforms=None):
        self.age += dt
        step = dt * 60.0
        prev_y = self.y
        self.x += self.vx * step
        self.y += self.vy * step
        self.vy = min(3.4, self.vy + 0.14 * step)
        self.vx *= 0.96
        if platforms and self.vy >= 0:
            for plat in platforms:
                if plat.rect.left - 8 <= self.x <= plat.rect.right + 8:
                    if prev_y <= plat.rect.top - 4 and self.y >= plat.rect.top - 8:
                        self.y = float(plat.rect.top - 8)
                        self.vy = 0.0
                        self.vx *= 0.85
                        return
        if self.y > ground_y - 8:
            self.y = float(ground_y - 8)
            self.vy = 0.0
            self.vx *= 0.85


# --- Projéteis dos Bosses e Minions ---
class BossProjectile:
    def __init__(
        self,
        kind,
        sprite,
        x,
        y,
        vy,
        vx=0.0,
        warning_time=0.0,
        sway_amp=0.0,
        sway_speed=0.0,
        spin_speed=0.0,
        bounces=0,
        gravity=0.028,
        destructible=True,
    ):
        self.kind = kind
        self.sprite = sprite
        self.base_x = float(x)
        self.x = float(x)
        self.y = float(y)
        self.vy = float(vy)
        self.vx = float(vx)
        self.warning_time = warning_time
        self.sway_amp = sway_amp
        self.sway_speed = sway_speed
        self.spin_speed = spin_speed
        self.bounces = bounces
        self.gravity = gravity
        self.destructible = destructible
        self.age = 0.0
        self.angle = -math.degrees(math.atan2(vx, max(1.0, vy))) * 0.45
        self.dash_dodged = False

    def update(self, dt, slow_factor):
        if self.warning_time > 0:
            self.warning_time -= dt
            return
        step = dt * 60.0 * slow_factor
        self.age += dt * slow_factor
        self.base_x += self.vx * step
        if self.sway_amp > 0:
            self.x = self.base_x + math.sin(self.age * self.sway_speed) * self.sway_amp
        else:
            self.x = self.base_x
        self.y += self.vy * step
        self.vy += self.gravity * step
        if self.spin_speed != 0:
            self.angle = (self.angle + self.spin_speed * dt * slow_factor) % 360.0

    def get_rect(self):
        r = self.sprite.get_rect(center=(int(self.x), int(self.y)))
        if self.kind == "carrot":
            hb_w = max(12, r.width - 9)
            hb_h = max(24, r.height - 24)
            return pygame.Rect(r.centerx - hb_w // 2, r.top + 14, hb_w, hb_h)
        return r.inflate(-10, -10)


class SkyCollectible:
    def __init__(self, kind, x, y, vy):
        self.kind = kind
        self.base_x = float(x)
        self.x = float(x)
        self.y = float(y)
        self.vy = float(vy)
        self.age = random.uniform(0.0, 6.28)
        self.sway_amp = 18.0 if kind in ("golden", "heart", "shield", "speed", "clock") else 12.0
        self.sway_speed = 3.2 if kind == "golden" else 2.2

    def update(self, dt):
        self.age += dt
        self.y += self.vy * dt * 60.0
        self.x = self.base_x + math.sin(self.age * self.sway_speed) * self.sway_amp

    def get_rect(self, sprite):
        return sprite.get_rect(center=(int(self.x), int(self.y))).inflate(-4, -4)


# --- Jogo Principal ---
class AtaqueAHortaGame:
    WIDTH = 1280
    HEIGHT = 720
    GROUND_Y = 664
    BASE_MAX_LIVES = 5
    CAMPAIGN_WAVES_PER_STAGE = 5

    MODE_LABELS = {
        "CAMPAIGN": "CAMPANHA",
        "INFINITE": "INFINITO",
        "ARCADE": "ARCADE",
    }

    def __init__(self):
        pygame.init()
        startDatabase()

        self.settings = load_settings()

        info = pygame.display.Info()
        desk_w = info.current_w if info.current_w > 0 else 1280
        desk_h = info.current_h if info.current_h > 0 else 720
        if desk_w >= 1340 and desk_h >= 780:
            init_w, init_h = self.WIDTH, self.HEIGHT
        else:
            scale = min((desk_w - 60) / self.WIDTH, (desk_h - 80) / self.HEIGHT, 1.0)
            init_w = max(640, int(round(self.WIDTH * scale)))
            init_h = max(360, int(round(init_w * self.HEIGHT / self.WIDTH)))

        self.is_fullscreen = bool(self.settings.get("fullscreen", False))
        self.windowed_size = (init_w, init_h)
        if self.is_fullscreen:
            self.display = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.display = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        self.screen = pygame.Surface((self.WIDTH, self.HEIGHT))
        self.vp_x = 0
        self.vp_y = 0
        self.vp_w = init_w
        self.vp_h = init_h
        self._update_viewport()
        pygame.display.set_caption("Ataque à Horta - Roguelike")
        self.clock = pygame.time.Clock()

        for icone_candidato in ("recursos/gameIcon.png", "recursos/gameIcon.ico"):
            icone_path = resource_path(icone_candidato)
            if os.path.exists(icone_path):
                try:
                    pygame.display.set_icon(pygame.image.load(icone_path))
                    break
                except pygame.error:
                    pass

        # Fontes nítidas estilo arcade
        self.font_title = pygame.font.SysFont("consolas", 34, bold=True)
        self.font_h2 = pygame.font.SysFont("consolas", 24, bold=True)
        self.font_btn = pygame.font.SysFont("consolas", 21, bold=True)
        self.font_hud = pygame.font.SysFont("consolas", 19, bold=True)
        self.font_body = pygame.font.SysFont("segoeui", 17, bold=True)
        self.font_small = pygame.font.SysFont("segoeui", 14, bold=True)
        self.font_float = pygame.font.SysFont("consolas", 22, bold=True)
        self.font_banner = pygame.font.SysFont("consolas", 28, bold=True)
        self.font_key = pygame.font.SysFont("consolas", 13, bold=True)

        self.sfx = RetroSFX()
        self.voice = VoiceAnnouncer()
        self.audio_enabled = True
        self.music_loaded = False
        try:
            pygame.mixer.music.load(resource_path("recursos/gameMusic.mp3"))
            pygame.mixer.music.set_volume(0.40)
            self.music_loaded = True
        except Exception:
            self.music_loaded = False

        # Telas originais em resolução nativa (1000x700) para extrair logo e cerca sem distorção
        raw_start = pygame.image.load(resource_path("recursos/startScreen.png")).convert()
        raw_bg_game = pygame.image.load(resource_path("recursos/background.png")).convert()
        raw_die = pygame.image.load(resource_path("recursos/dieScreen.png")).convert()

        self.meta = load_meta_progress()
        self.raw_player = pygame.image.load(resource_path("recursos/mainChracter.png")).convert_alpha()
        saved_skin = get_skin_info(self.settings.get("player_skin", "classic"))["id"]
        self.player_skin_id = saved_skin if is_skin_unlocked(self.meta, saved_skin) else "classic"
        self.player_anims = load_player_animations(self.raw_player, scale=3, skin_id=self.player_skin_id)
        menu_player_anims = load_player_animations(self.raw_player, scale=4, skin_id=self.player_skin_id)
        self.skin_proj_sprites = make_skin_projectile_sprites(self.player_skin_id)
        self.player_img_right = self.player_anims["right"]["idle"][0]
        self.player_img_left = self.player_anims["left"]["idle"][0]

        raw_enemy = pygame.image.load(resource_path("recursos/enemy.png")).convert_alpha()
        raw_proj = pygame.image.load(resource_path("recursos/enemyProjetil.png")).convert_alpha()

        self.boss_configs = load_all_bosses(raw_enemy, raw_proj)
        self.minion_sprites = load_minion_sprites(raw_enemy)
        self.stage_enemies = load_themed_stage_enemies(raw_enemy)
        self.stage_maps = build_stage_maps(self.WIDTH, self.HEIGHT, raw_bg_game)
        self.platforms = make_arena_platforms(self.WIDTH, self.GROUND_Y)
        self.enemy_img = self.boss_configs[0]["frames"][0]
        self.proj_img = self.boss_configs[0]["proj_sprite"]

        # Monta tela de Game Over 1280x720 preservando o banner "VOCÊ PERDEU!" + cerca proporcional
        self.bg_die = pygame.Surface((self.WIDTH, self.HEIGHT))
        self.bg_die.fill((52, 134, 182))
        fence_y = self.HEIGHT - 144
        self.bg_die.blit(self.stage_maps[0].subsurface(pygame.Rect(0, fence_y, self.WIDTH, 144)), (0, fence_y))
        die_header = raw_die.subsurface(pygame.Rect(0, 0, raw_die.get_width(), 260))
        self.bg_die.blit(die_header, ((self.WIDTH - raw_die.get_width()) // 2, 0))

        self.seed_shot_img = make_seed_shot_sprite(scale=3)
        self.seed_shot_big_img = make_seed_shot_sprite(scale=4)
        self.super_shot_img = make_super_shot_sprite(scale=3)
        self.xp_gem_img = make_xp_gem_sprite(scale=3)
        self.xp_gem_tiny_img = make_tiny_xp_gem_sprite(scale=2)
        self.orbital_img = make_orbital_sprite(scale=3)

        self.collectible_sprites = {
            "tomato": make_tomato_sprite(scale=3),
            "golden": make_golden_carrot_sprite(scale=3),
            "heart": make_heart_sprite(scale=3),
            "shield": make_shield_sprite(scale=3),
            "speed": make_speed_sprite(scale=3),
            "clock": make_clock_sprite(scale=3),
        }
        self.hud_heart_full = make_heart_sprite(scale=2)
        self.hud_heart_empty = make_empty_heart_sprite(scale=2)
        self.hud_shield_icon = make_shield_sprite(scale=2)
        self.hud_speed_icon = make_speed_sprite(scale=2)
        self.hud_clock_icon = make_clock_sprite(scale=2)
        self.show_hitboxes = False

        # Menu animado + Draft de Cartas Roguelike
        self.menu_scene = AnimatedMenuScene(
            self.WIDTH,
            self.HEIGHT,
            raw_start,
            raw_bg_game,
            menu_player_anims["right"]["idle"][0],
            menu_player_anims["left"]["idle"][0],
            self.enemy_img,
            self.collectible_sprites["golden"],
            self.collectible_sprites["tomato"],
            player_anims=menu_player_anims,
        )
        self.menu_scene.skin_name = get_skin_info(self.player_skin_id)["name"]
        self.draft_ui = UpgradeDraftUI(self.WIDTH, self.HEIGHT)
        self.settings_ui = SettingsUI(self.WIDTH, self.HEIGHT)
        self.settings_draft = dict(self.settings)
        self.settings_return_state = "MENU"
        self.skins_ui = SkinsUI(self.raw_player, self.WIDTH, self.HEIGHT)
        self.skins_return_state = "MENU"
        self.meta_shop_ui = MetaShopUI(self.WIDTH, self.HEIGHT)
        self.meta_shop_return_state = "MENU"
        self.last_run_spoils = {"total": 0, "from_score": 0, "from_progress": 0, "bonus_mult": 1.0}
        self.menu_fonts = {
            "title": self.font_title,
            "h2": self.font_h2,
            "btn": self.font_btn,
            "hud": self.font_hud,
            "body": self.font_body,
            "small": self.font_small,
        }

        # Estado global / Hub
        self.state = "MENU"  # MENU, HOW_TO_PLAY, RANKING, SETTINGS, STORY_CUTSCENE, PLAYING, UPGRADE_DRAFT, PAUSED, GAME_OVER, VICTORY
        self.apply_settings(apply_display=False)
        self.selected_mode = "CAMPAIGN"  # CAMPAIGN, INFINITE, ARCADE
        self.player_name = get_last_player_name() or "Jogador"
        self.input_active = False
        self.voice_listening = False
        self.menu_feedback = ""
        self.menu_feedback_timer = 0.0
        self.best_score = get_best_score()
        self.save_summary = load_game_state()

        # Campanha, História, Transições e Save
        self.campaign_wave = 1
        self.campaign_phase = "WAVES"
        self.boss_add_timer = 5.0
        self.stage_exit_open = False
        self.transition_active = False
        self.transition_phase = "OUT"
        self.transition_alpha = 0.0
        self.transition_target_stage = 0
        self.story_title = ""
        self.story_lines = []
        self.story_speaker_sprite = None
        self.story_boss_name = ""
        self.story_map_name = ""
        self.pause_feedback = ""
        self.pause_feedback_timer = 0.0

        # Roguelike Build & Draft state
        self.build = PlayerBuild()
        self.draft_choices = []
        self.draft_title = "ESCOLHA SUA EVOLUÇÃO!"
        self.draft_subtitle = ""
        self.draft_rerolls = 1
        self.draft_after_callback = None

        # Cenário ambiente
        self.sun_angle = 0.0
        self.orbital_angle = 0.0
        self.clouds = [
            {"x": 110.0, "y": 118.0, "speed": 14.0, "scale": 1.1},
            {"x": 460.0, "y": 165.0, "speed": 9.0, "scale": 0.9},
            {"x": 790.0, "y": 135.0, "speed": 12.0, "scale": 1.0},
        ]
        self.ambient_motes = [
            {
                "x": random.uniform(20, self.WIDTH - 20),
                "y": random.uniform(95, 540),
                "vx": random.uniform(-12, 12),
                "vy": random.uniform(-22, -8),
                "phase": random.uniform(0, 6.28),
                "size": random.choice([3, 4, 5]),
            }
            for _ in range(24)
        ]

        self._init_run_state()

    # --- Gerenciamento de Janela Responsiva, Proporção e Tela Cheia ---
    def _update_viewport(self):
        win_w, win_h = self.display.get_size()
        win_w = max(1, win_w)
        win_h = max(1, win_h)
        mode = self.settings.get("aspect_mode", "16:9") if hasattr(self, "settings") else "16:9"
        if mode == "ESTENDER":
            self.vp_w = win_w
            self.vp_h = win_h
            self.vp_x = 0
            self.vp_y = 0
        elif mode == "4:3":
            target_ratio = 4.0 / 3.0
            if win_w / win_h >= target_ratio:
                self.vp_h = win_h
                self.vp_w = max(1, int(round(win_h * target_ratio)))
            else:
                self.vp_w = win_w
                self.vp_h = max(1, int(round(win_w / target_ratio)))
            self.vp_x = (win_w - self.vp_w) // 2
            self.vp_y = (win_h - self.vp_h) // 2
        else:
            scale = min(win_w / self.WIDTH, win_h / self.HEIGHT)
            self.vp_w = max(1, int(round(self.WIDTH * scale)))
            self.vp_h = max(1, int(round(self.HEIGHT * scale)))
            self.vp_x = (win_w - self.vp_w) // 2
            self.vp_y = (win_h - self.vp_h) // 2

    def to_virtual_pos(self, pos):
        vx = (pos[0] - self.vp_x) * self.WIDTH / max(1, self.vp_w)
        vy = (pos[1] - self.vp_y) * self.HEIGHT / max(1, self.vp_h)
        return (int(round(vx)), int(round(vy)))

    def get_virtual_mouse(self):
        return self.to_virtual_pos(pygame.mouse.get_pos())

    def toggle_fullscreen(self, sync_setting=True):
        self.is_fullscreen = not self.is_fullscreen
        if self.is_fullscreen:
            self.display = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.display = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        if sync_setting and hasattr(self, "settings"):
            self.settings["fullscreen"] = self.is_fullscreen
            save_settings(self.settings)
        self._update_viewport()

    def _present_frame(self):
        if self.settings.get("show_fps", False):
            fps_val = int(round(self.clock.get_fps()))
            fps_rect = pygame.Rect(self.WIDTH - 94, self.HEIGHT - 64, 82, 22)
            pygame.draw.rect(self.screen, (18, 12, 10), fps_rect)
            pygame.draw.rect(self.screen, COL_GOLD, fps_rect, 2)
            draw_text_outlined(self.screen, f"FPS: {fps_val}", self.font_small, COL_GOLD, fps_rect.center, center=True, offset=1)

        self.display.fill((14, 10, 8))
        if self.vp_w == self.WIDTH and self.vp_h == self.HEIGHT:
            self.display.blit(self.screen, (self.vp_x, self.vp_y))
        else:
            if self.settings.get("smooth_scale", False):
                scaled = pygame.transform.smoothscale(self.screen, (self.vp_w, self.vp_h))
            else:
                scaled = pygame.transform.scale(self.screen, (self.vp_w, self.vp_h))
            self.display.blit(scaled, (self.vp_x, self.vp_y))
        pygame.display.flip()

    def _should_play_music(self):
        return (
            self.music_loaded
            and bool(self.settings.get("audio_master", True))
            and bool(self.settings.get("music_enabled", True))
        )

    def apply_settings(self, apply_display=True):
        s = self.settings
        master = bool(s.get("audio_master", True))
        sfx_on = master and bool(s.get("sfx_enabled", True))
        mus_on = master and bool(s.get("music_enabled", True))
        voice_on = master and bool(s.get("voice_enabled", True))

        self.audio_enabled = master
        self.sfx.set_volume(s.get("sfx_volume", 80) / 100.0)
        self.sfx.enabled = sfx_on
        self.voice.enabled = voice_on

        if self.music_loaded:
            mus_vol = (s.get("music_volume", 75) / 100.0) * 0.68 if mus_on else 0.0
            try:
                pygame.mixer.music.set_volume(mus_vol)
            except Exception:
                pass
            in_match = self.state in ("PLAYING", "UPGRADE_DRAFT", "STORY_CUTSCENE")
            if mus_on and in_match:
                if not pygame.mixer.music.get_busy():
                    pygame.mixer.music.play(-1)
                else:
                    pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.pause()

        if apply_display:
            want_fs = bool(s.get("fullscreen", False))
            if want_fs != self.is_fullscreen:
                self.toggle_fullscreen(sync_setting=False)
            else:
                self._update_viewport()

    def open_settings(self, return_state="MENU"):
        self.settings_draft = dict(self.settings)
        self.settings_return_state = return_state
        self.state = "SETTINGS"

    def _save_and_apply_settings(self):
        self.settings = save_settings(self.settings_draft)
        self.apply_settings(apply_display=True)
        if self.settings_return_state == "MENU":
            self.menu_feedback = "Configurações gravadas e aplicadas!"
            self.menu_feedback_timer = 2.6
        self.state = self.settings_return_state

    def apply_player_skin(self, skin_id, persist=True):
        info = get_skin_info(skin_id)
        if not is_skin_unlocked(self.meta, info["id"]):
            info = get_skin_info("classic")
        self.player_skin_id = info["id"]
        self.player_anims = load_player_animations(self.raw_player, scale=3, skin_id=self.player_skin_id)
        menu_anims = load_player_animations(self.raw_player, scale=4, skin_id=self.player_skin_id)
        self.skin_proj_sprites = make_skin_projectile_sprites(self.player_skin_id)
        self.player_img_right = self.player_anims["right"]["idle"][0]
        self.player_img_left = self.player_anims["left"]["idle"][0]
        self.menu_scene.set_player_anims(menu_anims, skin_name=info["name"])
        if persist:
            self.settings["player_skin"] = self.player_skin_id
            self.settings = save_settings(self.settings)
        return info

    def open_skins(self, return_state="MENU"):
        self.skins_ui.open(self.player_skin_id)
        self.skins_return_state = return_state
        self.state = "SKINS"

    def open_meta_shop(self, return_state="MENU", run_spoils=0):
        self.meta_shop_ui.open(run_spoils_earned=run_spoils)
        self.meta_shop_return_state = return_state
        self.state = "META_SHOP"

    def is_roguelike_mode(self):
        return self.selected_mode in ("CAMPAIGN", "INFINITE")

    def _init_run_state(self, keep_score=False, next_loop=False):
        self.player_x = self.WIDTH / 2.0
        self.player_y = float(self.GROUND_Y)
        self.player_vx = 0.0
        self.player_vy = 0.0
        self.on_ground = True
        self.jumps_left = 2
        self.coyote_timer = 0.0
        self.drop_through_timer = 0.0
        self.facing_right = True
        self.walk_phase = 0.0
        self.anim_t = 0.0
        self.shoot_anim_timer = 0.0
        self.hurt_anim_timer = 0.0
        self.celebrate_timer = 0.0

        meta_b = get_meta_bonuses(self.meta)
        if not keep_score:
            self.max_lives = min(9, self.BASE_MAX_LIVES + meta_b["bonus_max_hp"])
            self.lives = self.max_lives
            self.score = 0
            self.loop_num = 1
            self.bosses_defeated = 0
            self.items_collected = 0
            self.carrots_dodged = 0
            self.best_combo = 1
            self.build.reset()
            self.xp = 0
            self.xp_level = 1
            self.xp_to_next = 135
            self.infinite_wave = 1
        else:
            self.lives = min(self.max_lives, self.lives + 1)
            if next_loop:
                self.loop_num += 1

        self.invuln_timer = 0.0
        self.has_shield = False
        self.speed_timer = 0.0
        self.speed_duration = 7.0
        self.slow_timer = 0.0
        self.slow_duration = 5.0

        self.dash_timer = 0.0
        self.dash_duration = 0.22
        self.dash_cooldown = 0.0
        self.dash_max_cooldown = round(2.0 * meta_b["dash_cd_mult"], 3)
        self.dash_dir = 1
        self.afterimages = []
        self.trail_tick = 0.0

        self.player_shots = []
        self.shoot_cooldown = 0.0
        self.auto_fire = False
        self.super_charge = min(100.0, meta_b["start_super_charge"])
        self.super_max = 100.0

        self.score_pop = 0.0
        self.streak = 0
        self.is_new_record = False
        self.last_saved_tag = ""

        self.projectiles = []
        self.minions = []
        self.xp_gems = []
        self.collectibles = []
        self.particles = []
        self.shatter_shards = []
        self.lightnings = []
        self.explosions = []
        self.floating_texts = []
        self.collectible_timer = 2.2
        self.shake_timer = 0.0
        self.shake_intensity = 0
        self.damage_flash = 0.0

        self.stage_clear_timer = 0.0
        self.wave_pending_spawns = 0
        self.wave_total_spawns = 1
        self.minion_spawn_timer = 0.0
        self.campaign_wave = 1
        self.campaign_phase = "WAVES"
        self.boss_add_timer = 5.2
        self.boss_max_hp = 1
        self.boss_hp = 0
        self.boss_alive = False
        self.boss_x = self.WIDTH / 2.0
        self.boss_y_base = 198.0
        self.boss_dir = 1
        self.boss_bob_t = 0.0
        self.boss_anim_t = 0.0
        self.boss_recoil = 0.0
        self.boss_hit_flash = 0.0
        self.boss_attack_timer = 1.1
        self.boss_pattern_step = 0
        self.boss_teleport_timer = 3.6
        self.stage_banner_timer = 0.0
        self.stage_banner_title = ""
        self.stage_banner_sub = ""
        self.stage_exit_open = False
        self.transition_active = False
        self.transition_phase = "OUT"
        self.transition_alpha = 0.0
        self.transition_target_stage = 0

        if self.selected_mode == "INFINITE":
            self._start_infinite_wave(1)
        elif self.selected_mode == "CAMPAIGN":
            self._start_campaign_stage(0, show_story=True)
        else:
            self.campaign_phase = "BOSS"
            self._load_stage(0)

    def _wrap_text(self, text, font, max_w):
        words = text.split()
        lines = []
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if font.size(cand)[0] <= max_w:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def _open_story_cutscene(self, stage_index):
        cfg = self.boss_configs[stage_index]
        self.story_title = cfg["chapter_title"]
        self.story_lines = self._wrap_text(cfg["story_intro"], self.font_body, 520)
        self.story_speaker_sprite = crop_and_scale(cfg["frames"][0], 112)
        self.story_boss_name = cfg["name"]
        self.story_map_name = cfg["map_name"]
        self.state = "STORY_CUTSCENE"

    def _start_campaign_stage(self, stage_index, show_story=True, keep_player_x=False):
        self.stage_index = stage_index % len(self.boss_configs)
        self.campaign_phase = "WAVES"
        self.stage_exit_open = False
        if not keep_player_x:
            self.player_x = self.WIDTH / 2.0
            self.player_y = float(self.GROUND_Y)
            self.player_vx = 0.0
            self.player_vy = 0.0
            self.on_ground = True
        self._start_campaign_wave(1)
        if show_story:
            self._open_story_cutscene(self.stage_index)

    def _start_campaign_wave(self, wave_num):
        self.campaign_wave = wave_num
        self.campaign_phase = "WAVES"
        self.stage_exit_open = False
        self.boss_alive = False
        self.boss_hp = 0
        self.projectiles.clear()
        self.player_shots.clear()
        self.minions.clear()

        cfg = self.boss_configs[self.stage_index]
        base_counts = {1: 4, 2: 6, 3: 7, 4: 9, 5: 10}
        cnt = base_counts.get(wave_num, 6) + self.stage_index + (wave_num == 5) * self.stage_index
        self.wave_pending_spawns = cnt
        self.wave_total_spawns = max(1, cnt)
        self.minion_spawn_timer = 0.35
        self.stage_banner_title = f"FASE {self.stage_index + 1}/6 — ONDA {wave_num}/{self.CAMPAIGN_WAVES_PER_STAGE}"
        self.stage_banner_sub = f"{cfg['map_name']}  •  Derrote {cnt} inimigos!"
        self.stage_banner_timer = 2.1

    def _load_stage(self, stage_index, announce=True):
        self.stage_index = stage_index % len(self.boss_configs)
        cfg = self.boss_configs[self.stage_index]
        scale_factor = 1.0 + (self.loop_num - 1) * 0.55
        if self.selected_mode == "INFINITE":
            sector = infinite_wave_sector(self.infinite_wave)
            scale_factor = (1.0 + sector * 0.24) * (1.0 + (self.loop_num - 1) * 0.45)
        self.campaign_phase = "BOSS"
        self.stage_exit_open = False
        self.boss_max_hp = int(cfg["hp"] * scale_factor)
        self.boss_hp = self.boss_max_hp
        self.boss_alive = True
        self.boss_x = self.WIDTH / 2.0
        self.boss_y_base = 198.0
        self.boss_dir = random.choice([-1, 1])
        self.boss_bob_t = 0.0
        self.boss_anim_t = 0.0
        self.boss_recoil = 0.0
        self.boss_hit_flash = 0.0
        self.boss_attack_timer = 1.1
        self.boss_add_timer = 5.2
        self.boss_pattern_step = 0
        self.boss_teleport_timer = 3.6

        self.projectiles.clear()
        self.player_shots.clear()
        self.minions.clear()

        if announce:
            if self.selected_mode == "INFINITE":
                boss_num = infinite_wave_sector(self.infinite_wave) + 1
                self.stage_banner_title = f"ONDA {self.infinite_wave} - CHEFE #{boss_num}: {cfg['name']}!"
                self.stage_banner_sub = f"Mapa: {cfg['map_name']}  •  Derrote para evoluir!"
            else:
                loop_tag = f" (LOOP {self.loop_num})" if self.loop_num > 1 else ""
                self.stage_banner_title = f"CHEFE DA FASE {self.stage_index + 1}/6: {cfg['name']}{loop_tag}"
                self.stage_banner_sub = cfg["boss_quote"]
            self.stage_banner_timer = 2.8

    def _start_infinite_wave(self, wave_num):
        self.infinite_wave = wave_num
        # Cadência Seraph's Last Stand: chefes nas ondas 10, 20, 30 e a cada 15 ondas depois (45, 60, 75...)
        sector = infinite_wave_sector(wave_num)
        theme_idx = sector % len(self.boss_configs)
        self.loop_num = 1 + (sector // len(self.boss_configs))
        self.stage_index = theme_idx
        self.projectiles.clear()
        self.player_shots.clear()
        self.minions.clear()

        if is_infinite_boss_wave(wave_num):
            # Onda de Chefe!
            self.wave_pending_spawns = 0
            self._load_stage(theme_idx, announce=True)
            self.voice.say(f"Onda {wave_num}! Chefe {self.current_boss()['name']}!")
        else:
            # Onda de Horda Acumulativa (5, 7, 10, 15, ... até centenas na Onda 50+!)
            self.boss_alive = False
            self.boss_hp = 0
            self.wave_pending_spawns = infinite_wave_enemy_count(wave_num)
            self.wave_total_spawns = max(1, self.wave_pending_spawns)
            self.minion_spawn_timer = 0.25
            cfg = self.boss_configs[theme_idx]
            nxt_boss = next_infinite_boss_wave(wave_num)
            self.stage_banner_title = f"ONDA {wave_num} - HORDA DE {self.wave_pending_spawns} INIMIGOS!"
            self.stage_banner_sub = (
                f"{cfg['map_name']}  •  Chefe na Onda {nxt_boss}!"
            )
            self.stage_banner_timer = 2.4

    def _open_upgrade_draft(self, title, subtitle, after_callback=None, guarantee_evo=False):
        meta_b = get_meta_bonuses(self.meta)
        choices = self.build.roll_choices(3, rare_luck_mult=meta_b["rare_luck_mult"], guarantee_evo=guarantee_evo)
        if not choices:
            if after_callback:
                after_callback()
            return
        self.draft_choices = choices
        self.draft_title = title
        self.draft_subtitle = subtitle
        self.draft_rerolls = 1 + meta_b["bonus_rerolls"]
        self.draft_after_callback = after_callback
        self.state = "UPGRADE_DRAFT"
        self.sfx.play("draft")

    def _select_upgrade(self, idx):
        if idx < 0 or idx >= len(self.draft_choices):
            return
        upg = self.draft_choices[idx]
        uid = upg["id"]
        is_evo = bool(upg.get("is_evolution", False))
        new_lv = self.build.add(uid)

        if is_evo:
            self.sfx.play("boss_defeat")
            self.shake_timer = max(self.shake_timer, 0.25)
            self.shake_intensity = max(self.shake_intensity, 6)
            self.spawn_burst(self.player_x, self.player_y - 68, [COL_GOLD, COL_RED_LIGHT, COL_WHITE], count=28, speed_max=6.8, size=6)
            self.floating_texts.append(
                FloatingText(self.player_x, self.player_y - 135, f">> FUSÃO: {upg['name'].upper()}! <<", COL_GOLD, self.font_float, life=1.5)
            )
        else:
            self.sfx.play("level_up")
            # Efeitos imediatos de certas evoluções
            if uid == "max_hp":
                self.max_lives = min(9, self.max_lives + 1)
                self.lives = min(self.max_lives, self.lives + 1)
            elif uid == "regen_shield" and not self.has_shield:
                self.has_shield = True

            self.floating_texts.append(
                FloatingText(self.player_x, self.player_y - 125, f"{upg['name'].upper()} NV.{new_lv}!", COL_GOLD, self.font_float)
            )
        cb = self.draft_after_callback
        self.draft_after_callback = None
        self.state = "PLAYING"
        if cb:
            cb()

    def current_boss(self):
        return self.boss_configs[self.stage_index]

    def toggle_audio(self):
        self.settings["audio_master"] = not bool(self.settings.get("audio_master", True))
        save_settings(self.settings)
        self.apply_settings(apply_display=False)

    def get_combo_multiplier(self):
        if self.streak >= 30:
            return 5
        if self.streak >= 20:
            return 4
        if self.streak >= 12:
            return 3
        if self.streak >= 5:
            return 2
        return 1

    def _go_to_menu(self):
        if self.music_loaded:
            pygame.mixer.music.stop()
        self.save_summary = load_game_state()
        self.state = "MENU"

    def save_current_game(self):
        data = {
            "player_name": self.player_name,
            "selected_mode": self.selected_mode,
            "stage_index": self.stage_index,
            "campaign_wave": self.campaign_wave,
            "campaign_phase": self.campaign_phase,
            "infinite_wave": self.infinite_wave,
            "loop_num": self.loop_num,
            "lives": self.lives,
            "max_lives": self.max_lives,
            "score": self.score,
            "xp": self.xp,
            "xp_level": self.xp_level,
            "xp_to_next": self.xp_to_next,
            "super_charge": round(self.super_charge, 1),
            "has_shield": self.has_shield,
            "bosses_defeated": self.bosses_defeated,
            "items_collected": self.items_collected,
            "carrots_dodged": self.carrots_dodged,
            "best_combo": self.best_combo,
            "boss_hp": self.boss_hp if self.boss_alive else 0,
            "build_levels": dict(self.build.levels),
            "evolutions": sorted(self.build.evolutions),
        }
        self.save_summary = save_game_state(data)
        self.pause_feedback = "JOGO SALVO COM SUCESSO!"
        self.pause_feedback_timer = 2.4
        self.sfx.play("draft")

    def continue_saved_game(self):
        data = load_game_state()
        if not data:
            self.save_summary = None
            self.menu_feedback = "Nenhum jogo salvo encontrado!"
            self.menu_feedback_timer = 2.8
            self.sfx.play("hit")
            return
        self.selected_mode = data["selected_mode"]
        self.player_name = (str(data.get("player_name", "Jogador")).strip() or "Jogador")[:16]
        self.state = "PLAYING"
        self._init_run_state(keep_score=False, next_loop=False)

        self.loop_num = max(1, int(data.get("loop_num", 1)))
        self.max_lives = max(1, min(8, int(data.get("max_lives", self.BASE_MAX_LIVES))))
        self.lives = max(1, min(self.max_lives, int(data.get("lives", self.max_lives))))
        self.score = max(0, int(data.get("score", 0)))
        self.xp = max(0, int(data.get("xp", 0)))
        self.xp_level = max(1, int(data.get("xp_level", 1)))
        self.xp_to_next = max(50, int(data.get("xp_to_next", 90)))
        self.super_charge = min(self.super_max, float(data.get("super_charge", 35.0)))
        self.has_shield = bool(data.get("has_shield", False))
        self.bosses_defeated = int(data.get("bosses_defeated", 0))
        self.items_collected = int(data.get("items_collected", 0))
        self.carrots_dodged = int(data.get("carrots_dodged", 0))
        self.best_combo = max(1, int(data.get("best_combo", 1)))

        self.build.reset()
        saved_lvls = data.get("build_levels", {})
        if isinstance(saved_lvls, dict):
            for uid, lv in saved_lvls.items():
                if uid in UPGRADE_BY_ID:
                    for _ in range(int(lv)):
                        self.build.add(uid)
        saved_evos = data.get("evolutions", [])
        if isinstance(saved_evos, list):
            for eid in saved_evos:
                if eid in EVOLUTION_BY_ID:
                    self.build.add(eid)

        st_idx = max(0, min(len(self.boss_configs) - 1, int(data.get("stage_index", 0))))
        if self.selected_mode == "INFINITE":
            iw = max(1, int(data.get("infinite_wave", 1)))
            self._start_infinite_wave(iw)
            if iw % 3 == 0 and int(data.get("boss_hp", 0)) > 0:
                self.boss_hp = min(self.boss_max_hp, int(data["boss_hp"]))
        elif self.selected_mode == "ARCADE":
            self._load_stage(st_idx, announce=True)
            if int(data.get("boss_hp", 0)) > 0:
                self.boss_hp = min(self.boss_max_hp, int(data["boss_hp"]))
        else:
            cw = max(1, min(self.CAMPAIGN_WAVES_PER_STAGE, int(data.get("campaign_wave", 1))))
            cph = data.get("campaign_phase", "WAVES")
            self.stage_index = st_idx
            self.campaign_wave = cw
            if cph == "BOSS":
                self._load_stage(st_idx, announce=True)
                if int(data.get("boss_hp", 0)) > 0:
                    self.boss_hp = min(self.boss_max_hp, int(data["boss_hp"]))
            elif cph == "EXIT" and st_idx < len(self.boss_configs) - 1:
                self.boss_alive = False
                self.boss_hp = 0
                self.minions.clear()
                self.projectiles.clear()
                self.campaign_phase = "EXIT"
                self.stage_exit_open = True
                self.stage_banner_title = "CAMINHO LIBERADO!"
                self.stage_banner_sub = self.boss_configs[st_idx]["story_outro"]
                self.stage_banner_timer = 3.2
            else:
                self._start_campaign_wave(cw)

        self.state = "PLAYING"
        self.best_score = get_best_score()
        self.sfx.play("level_up")
        if self._should_play_music():
            pygame.mixer.music.play(-1)

    def start_new_game(self, continue_loop=False):
        clean_name = self.player_name.strip()
        if not clean_name:
            self.menu_feedback = "Digite ou fale seu nickname antes de jogar!"
            self.menu_feedback_timer = 3.0
            self.sfx.play("hit")
            return
        self.player_name = clean_name[:16]
        self.state = "PLAYING"
        if continue_loop:
            self._init_run_state(keep_score=True, next_loop=True)
        else:
            self._init_run_state(keep_score=False, next_loop=False)
        self.best_score = get_best_score()
        self.sfx.play("level_up")
        if self.state == "PLAYING":
            if self.selected_mode == "INFINITE":
                self.voice.say(f"Sobrevivência infinita! Boa sorte, {self.player_name}!")
            else:
                self.voice.say(self.current_boss()["voice"])
        if self._should_play_music():
            pygame.mixer.music.play(-1)

    def start_voice_input(self):
        if self.voice_listening:
            return
        self.voice_listening = True
        self.menu_feedback = "Ouvindo... fale seu nome agora!"
        self.menu_feedback_timer = 8.0

        def _capture():
            nome_falado, erro = nameInput()
            self.voice_listening = False
            if nome_falado:
                self.player_name = nome_falado[:16]
                self.menu_feedback = f"Nickname definido: {self.player_name}"
                self.menu_feedback_timer = 3.0
                self.sfx.play("pickup")
            else:
                self.menu_feedback = erro or "Não foi possível reconhecer sua voz."
                self.menu_feedback_timer = 3.5

        threading.Thread(target=_capture, daemon=True).start()

    def _save_run_record(self):
        agora = datetime.datetime.now()
        data_hora = agora.strftime("%d/%m/%Y - (%H:%M:%S)")
        tag = self.MODE_LABELS.get(self.selected_mode, "CAMPANHA")
        saved_name = f"{self.player_name} [{tag}]"
        self.is_new_record = self.score > self.best_score and self.score > 0
        save_score(saved_name, self.score, data_hora)
        self.last_saved_tag = data_hora
        self.last_saved_name = saved_name
        self.best_score = max(self.best_score, self.score)

    def _award_run_spoils(self, victory=False):
        skin_proj = get_skin_info(self.player_skin_id)["projectile"]
        res = calculate_run_spoils(
            mode=self.selected_mode,
            score=self.score,
            bosses_defeated=self.bosses_defeated,
            infinite_wave=self.infinite_wave,
            stage_index=self.stage_index,
            campaign_wave=self.campaign_wave,
            victory=victory,
            meta=self.meta,
            skin_spoils_mult=skin_proj.get("spoils_mult", 1.0),
        )
        self.last_run_spoils = res
        gained = res["total"]
        self.meta["spoils"] = int(self.meta.get("spoils", 0)) + gained
        self.meta["total_spoils_earned"] = int(self.meta.get("total_spoils_earned", 0)) + gained
        self.meta["runs_played"] = int(self.meta.get("runs_played", 0)) + 1
        if self.selected_mode == "INFINITE":
            self.meta["best_infinite_wave"] = max(int(self.meta.get("best_infinite_wave", 0)), self.infinite_wave)
        self.meta = save_meta_progress(self.meta)

    def trigger_game_over(self):
        if self.music_loaded:
            pygame.mixer.music.stop()
        self.sfx.play("gameover")
        self._save_run_record()
        self._award_run_spoils(victory=False)
        self.state = "GAME_OVER"
        if self.is_new_record:
            self.voice.say(f"Novo recorde! {self.score} pontos!")
        else:
            self.voice.say(f"Fim de jogo! Você fez {self.score} pontos.")

    def trigger_victory(self):
        if self.music_loaded:
            pygame.mixer.music.stop()
        self.sfx.play("boss_defeat")
        self._save_run_record()
        self._award_run_spoils(victory=True)
        self.state = "VICTORY"
        self.voice.say(f"Vitória! Parabéns {self.player_name}, você salvou a horta com {self.score} pontos!")

    def spawn_burst(self, x, y, colors, count=14, speed_min=1.5, speed_max=5.5, size=6):
        if not self.settings.get("particles_enabled", True):
            return
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(speed_min, speed_max)
            self.particles.append(
                Particle(
                    x,
                    y,
                    math.cos(ang) * spd,
                    math.sin(ang) * spd - 1.4,
                    random.choice(colors),
                    random.randint(max(3, size - 2), size + 2),
                    random.uniform(0.32, 0.72),
                )
            )

    def add_score(self, base_points, x, y, label=None, color=COL_GOLD, apply_combo=True):
        mult = self.get_combo_multiplier() if apply_combo else 1
        gained = int(round(base_points * mult * self.build.score_mult))
        self.score += gained
        self.score_pop = 0.22
        if self.score > self.best_score:
            self.best_score = self.score
        txt = label if label else (f"+{gained} (x{mult})" if mult > 1 else f"+{gained}")
        self.floating_texts.append(FloatingText(x, y, txt, color, self.font_float))

    def add_super_charge(self, amount):
        was_full = self.super_charge >= self.super_max
        meta_mult = get_meta_bonuses(self.meta)["super_charge_mult"]
        self.super_charge = min(self.super_max, self.super_charge + amount * self.build.super_charge_mult * meta_mult)
        if not was_full and self.super_charge >= self.super_max:
            self.floating_texts.append(
                FloatingText(self.player_x, self.player_y - 128, "ESPECIAL PRONTO! [E]", COL_GOLD, self.font_float)
            )
            self.sfx.play("golden")

    def add_xp(self, amount):
        if not self.is_roguelike_mode() or self.transition_active or self.state != "PLAYING":
            return
        xp_mult = get_meta_bonuses(self.meta)["xp_mult"]
        self.xp += int(round(amount * xp_mult))
        if self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.xp_level += 1
            self.xp_to_next = int(self.xp_to_next * 1.28 + 65)
            has_evo_ready = bool(self.build.available_evolutions())
            title = f">> FUSÃO DISPONÍVEL! (NV. {self.xp_level}) <<" if has_evo_ready else f"SUBIU PARA O NÍVEL {self.xp_level}!"
            sub = (
                "Uma habilidade no NÍVEL MÁXIMO pode evoluir agora!"
                if has_evo_ready
                else "Escolha uma carta para montar sua build!"
            )
            self._open_upgrade_draft(title, sub, guarantee_evo=has_evo_ready)

    # --- Ataques dos 6 Bosses ---
    def _boss_fire_pattern(self):
        cfg = self.current_boss()
        pat = cfg["pattern"]
        spr = cfg["proj_sprite"]
        kind = cfg["proj_kind"]
        rage = self.boss_hp <= self.boss_max_hp * 0.5
        loop_spd = 1.0 + (self.loop_num - 1) * 0.16
        bx, by = self.boss_x, self.boss_y_base + 48
        self.boss_pattern_step += 1
        self.boss_recoil = 0.16

        if pat == "carrot":
            spd = (4.0 + (0.8 if rage else 0.0)) * loop_spd
            self.projectiles.append(BossProjectile(kind, spr, bx, by, spd))
            if rage or self.boss_pattern_step % 2 == 0:
                wx = random.randint(60, self.WIDTH - 60)
                vx = random.uniform(-1.2, 1.2) if rage else 0.0
                self.projectiles.append(BossProjectile(kind, spr, wx, 102, spd * 1.1, vx=vx, warning_time=0.45))
            self.spawn_burst(bx, by, [(244, 132, 34), COL_GREEN_LIGHT], count=6, speed_max=2.8, size=4)

        elif pat == "broccoli":
            spd = 3.8 * loop_spd
            angles = (-2.1, 0.0, 2.1) if not rage else (-2.6, -0.9, 0.9, 2.6)
            for vx in angles:
                self.projectiles.append(
                    BossProjectile(kind, spr, bx, by, spd, vx=vx, spin_speed=random.choice([-160, 160]))
                )
            if self.boss_pattern_step % 3 == 0:
                self.projectiles.append(
                    BossProjectile(kind, spr, self.player_x, 102, spd * 1.2, warning_time=0.45, spin_speed=200)
                )
            self.spawn_burst(bx, by, [(72, 192, 68), (132, 224, 96)], count=8, speed_max=3.2, size=4)

        elif pat == "onion":
            spd = (3.7 + (0.7 if rage else 0.0)) * loop_spd
            if self.boss_pattern_step % 3 == 0:
                gap_x = random.randint(170, self.WIDTH - 170)
                for rx in range(70, self.WIDTH - 60, 145):
                    if abs(rx - gap_x) < 95:
                        continue
                    self.projectiles.append(
                        BossProjectile(kind, spr, rx, 102, spd * 0.95, warning_time=0.5, sway_amp=14, sway_speed=4.2)
                    )
            else:
                count = 3 if rage else 2
                for i in range(count):
                    ox = bx + (i - (count - 1) / 2) * 58
                    self.projectiles.append(
                        BossProjectile(kind, spr, ox, by, spd, sway_amp=34.0, sway_speed=5.2, gravity=0.015)
                    )
            self.spawn_burst(bx, by, [COL_CYAN, (212, 134, 232)], count=8, speed_max=3.0, size=4)

        elif pat == "pepper":
            spd = (5.0 + (0.9 if rage else 0.0)) * loop_spd
            dx = self.player_x - bx
            dy = max(140.0, self.GROUND_Y - by)
            aim_vx = max(-4.2, min(4.2, (dx / dy) * spd * 1.25))
            self.projectiles.append(BossProjectile(kind, spr, bx, by, spd, vx=aim_vx, gravity=0.018))
            if rage:
                self.projectiles.append(BossProjectile(kind, spr, bx, by, spd * 0.95, vx=aim_vx - 1.5, gravity=0.018))
                self.projectiles.append(BossProjectile(kind, spr, bx, by, spd * 0.95, vx=aim_vx + 1.5, gravity=0.018))
            if self.boss_pattern_step % 2 == 0:
                mx = random.randint(70, self.WIDTH - 70)
                self.projectiles.append(BossProjectile(kind, spr, mx, 102, spd * 1.05, warning_time=0.45))
            self.spawn_burst(bx, by, [COL_RED, (255, 162, 32), COL_GOLD], count=10, speed_max=3.8, size=5)

        elif pat == "potato":
            spd = (4.2 + (0.7 if rage else 0.0)) * loop_spd
            if self.boss_pattern_step % 2 == 0:
                lanes = random.sample(range(90, self.WIDTH - 90, 130), k=4 if rage else 3)
                for lx in lanes:
                    self.projectiles.append(
                        BossProjectile(
                            kind, spr, lx, 102, spd, warning_time=0.48, spin_speed=random.choice([-220, 220]), bounces=1, gravity=0.045
                        )
                    )
            else:
                for vx in (-1.8, 0.0, 1.8):
                    self.projectiles.append(
                        BossProjectile(kind, spr, bx, by, spd * 0.95, vx=vx, spin_speed=200, bounces=1, gravity=0.045)
                    )
            self.spawn_burst(bx, by, [(216, 166, 94), COL_WOOD_DARK], count=9, speed_max=3.4, size=5)

        elif pat == "eggplant":
            spd = (4.5 + (0.8 if rage else 0.0)) * loop_spd
            mode = self.boss_pattern_step % 3
            if mode == 0:
                vxs = (-3.0, -1.5, 0.0, 1.5, 3.0) if rage else (-2.4, -0.8, 0.8, 2.4)
                for vx in vxs:
                    self.projectiles.append(
                        BossProjectile(kind, spr, bx, by, spd, vx=vx, spin_speed=180, gravity=0.02)
                    )
            elif mode == 1:
                for offset in (-85, 0, 85):
                    sx = max(60, min(self.WIDTH - 60, bx + offset))
                    self.projectiles.append(
                        BossProjectile(kind, spr, sx, by, spd * 0.9, sway_amp=38.0, sway_speed=5.6, gravity=0.014)
                    )
            else:
                dx = self.player_x - bx
                dy = max(140.0, self.GROUND_Y - by)
                aim_vx = max(-4.0, min(4.0, (dx / dy) * spd * 1.2))
                for dv in (-1.3, 0.0, 1.3):
                    self.projectiles.append(BossProjectile(kind, spr, bx, by, spd * 1.1, vx=aim_vx + dv, gravity=0.015))
            self.spawn_burst(bx, by, [COL_PURPLE, COL_GOLD, COL_CYAN], count=12, speed_max=4.0, size=5)

    def _spawn_stage_enemy(self, stage_idx, variant_idx=None, wave_num=1):
        pool = self.stage_enemies[stage_idx % len(self.stage_enemies)]
        if variant_idx is None:
            if wave_num <= 1:
                weights = [1.0, 0.0, 0.0]
            elif wave_num == 2:
                weights = [0.55, 0.45, 0.0]
            elif wave_num == 3:
                weights = [0.40, 0.35, 0.25]
            elif wave_num == 4:
                weights = [0.25, 0.45, 0.30]
            else:
                weights = [0.20, 0.40, 0.40]
            spec = random.choices(pool, weights=weights, k=1)[0]
        else:
            spec = pool[variant_idx % len(pool)]

        if self.selected_mode == "INFINITE":
            diff_scale = 1.0 + (self.infinite_wave - 1) * 0.045 + (self.loop_num - 1) * 0.30
            spd = min(255.0, (94.0 + self.infinite_wave * 2.2) * spec["speed_mult"])
            f_int = max(0.90, (2.30 - self.infinite_wave * 0.022) * spec["fire_mult"])
        else:
            diff_scale = 1.0 + stage_idx * 0.14 + (wave_num - 1) * 0.10 + (self.loop_num - 1) * 0.45
            spd = min(245.0, (92.0 + stage_idx * 8.0 + wave_num * 6.0) * spec["speed_mult"])
            f_int = max(0.95, (2.35 - stage_idx * 0.08 - wave_num * 0.05) * spec["fire_mult"])
        hp = int(round(26 * spec["hp_mult"] * diff_scale))
        x = random.randint(120, self.WIDTH - 120)
        self.minions.append(
            MinionEnemy(
                stage_idx,
                spec["sprite"],
                spec["flash_sprite"],
                x,
                74,
                hp,
                spd,
                f_int,
                archetype=spec["archetype"],
                name=spec["name"],
                score_value=spec["score"],
                xp_gems=spec["xp_gems"],
            )
        )

    def _spawn_minion(self):
        w = self.infinite_wave if self.selected_mode == "INFINITE" else self.campaign_wave
        self._spawn_stage_enemy(self.stage_index, variant_idx=None, wave_num=w)

    def _spawn_collectible(self):
        greed = self.build.lv("greed")
        weights = [
            ("tomato", 32),
            ("golden", 18 + greed * 10),
            ("shield", 7 if self.has_shield else 16),
            ("speed", 16),
            ("clock", 10),
            ("heart", 26 if self.lives < self.max_lives else 5),
        ]
        kinds, probs = zip(*weights)
        kind = random.choices(kinds, weights=probs, k=1)[0]
        x = random.randint(140, self.WIDTH - 140)
        vy = 2.5 if kind not in ("golden", "speed") else 3.0
        self.collectibles.append(SkyCollectible(kind, x, 92, vy))

    def _get_player_hitboxes(self, p_sprite):
        player_rect = p_sprite.get_rect(midbottom=(int(self.player_x), int(self.player_y)))
        danger_w = 26
        danger_h = 54
        danger_hitbox = pygame.Rect(
            player_rect.centerx - danger_w // 2,
            player_rect.bottom - 66,
            danger_w,
            danger_h,
        )
        pickup_hitbox = pygame.Rect(
            player_rect.centerx - 28,
            player_rect.bottom - 86,
            56,
            86,
        )
        return player_rect, danger_hitbox, pickup_hitbox

    def _get_current_player_sprite(self):
        pack = self.player_anims["right" if self.facing_right else "left"]
        if not self.settings.get("animations_enabled", True):
            return pack["idle"][0]
        if self.hurt_anim_timer > 0:
            return pack["hurt"]
        if self.dash_timer > 0:
            return pack["dash"]
        if self.celebrate_timer > 0:
            return pack["celebrate"][int(self.anim_t * 6.5) % 2]
        if not self.on_ground:
            return pack["jump"] if self.player_vy < 40 else pack["fall"]
        if abs(self.player_vx) > 35:
            if self.shoot_anim_timer > 0:
                return pack["shoot_walk"][int(self.anim_t * 9.0) % 2]
            rate = 13.0 if self.speed_timer > 0 else 9.5
            return pack["walk"][int(self.anim_t * rate) % 4]
        if self.shoot_anim_timer > 0:
            return pack["shoot_idle"]
        if (self.anim_t % 3.4) > 3.26:
            return pack["idle"][2]
        return pack["idle"][int(self.anim_t * 2.2) % 2]

    def _get_boss_rect(self):
        cfg = self.current_boss()
        frame_idx = int(self.boss_anim_t * 3.5) % len(cfg["frames"])
        spr = cfg["frames"][frame_idx]
        boss_y = self.boss_y_base + math.sin(self.boss_bob_t) * 8.0 - (self.boss_recoil * 38.0)
        return spr.get_rect(center=(int(self.boss_x), int(boss_y))), frame_idx

    def _get_orbital_positions(self):
        cnt = self.build.orbital_count
        if cnt <= 0:
            return []
        cx = self.player_x
        cy = self.player_y - 42
        rad = 68.0 if self.build.has_evo("evo_holy_bastion") else 58.0
        pts = []
        for i in range(cnt):
            ang = self.orbital_angle + (i * math.tau / cnt)
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        return pts

    def _nearest_target_pos(self, x, y):
        best = None
        best_d = 1e9
        if self.boss_alive:
            b_rect, _ = self._get_boss_rect()
            d = math.hypot(b_rect.centerx - x, b_rect.centery - y)
            best = b_rect.center
            best_d = d
        for m in self.minions:
            d = math.hypot(m.x - x, m.y - y)
            if d < best_d:
                best_d = d
                best = (m.x, m.y)
        return best

    def _trigger_jump(self):
        if self.on_ground or self.coyote_timer > 0:
            self.player_vy = -810.0
            self.on_ground = False
            self.coyote_timer = 0.0
            self.jumps_left = 1
            self.sfx.play("jump")
            self.spawn_burst(
                self.player_x, self.player_y - 4, [(210, 185, 145), COL_CREAM], count=7, speed_min=0.8, speed_max=3.0, size=4
            )
        elif self.jumps_left > 0:
            self.player_vy = -740.0
            self.jumps_left -= 1
            self.sfx.play("double_jump")
            self.spawn_burst(
                self.player_x, self.player_y - 6, [COL_WHITE, COL_GOLD, COL_CYAN], count=10, speed_min=1.2, speed_max=3.8, size=4
            )
            # Sinergia Salto Rajada (equilibrada!)
            js_lv = self.build.lv("jump_shot")
            if js_lv > 0:
                self._spawn_fan_shots(1 + js_lv, damage_mult=0.75)

    def _trigger_drop_through(self):
        if self.on_ground and self.player_y < self.GROUND_Y:
            self.drop_through_timer = 0.22
            self.on_ground = False
            self.coyote_timer = 0.0
            self.player_y += 4.0
            self.player_vy = 110.0

    def _trigger_dash(self, move_dir):
        if self.dash_cooldown > 0:
            return
        d_dir = move_dir if move_dir != 0 else (1 if self.facing_right else -1)
        self.dash_dir = d_dir
        self.facing_right = d_dir > 0
        self.dash_timer = self.dash_duration
        meta_b = get_meta_bonuses(self.meta)
        self.dash_max_cooldown = (1.0 if self.speed_timer > 0 else 2.0) * meta_b["dash_cd_mult"]
        self.dash_cooldown = self.dash_max_cooldown
        if not self.on_ground:
            self.player_vy = 0.0
        self.sfx.play("dash")
        self.spawn_burst(
            self.player_x, self.player_y - 8, [COL_CYAN, COL_WHITE, (220, 200, 160)], count=10, speed_min=1.2, speed_max=4.2, size=5
        )
        # Sinergia Dash Explosivo + Evolução Ceifa Vampírica!
        dn_lv = self.build.lv("dash_nova")
        if dn_lv > 0:
            crimson = self.build.has_evo("evo_crimson_harvest")
            rad = (165 if crimson else 75 + 20 * dn_lv)
            ring_col = (232, 46, 82) if crimson else COL_CYAN
            if self.settings.get("particles_enabled", True):
                self.explosions.append(ExplosionRing(self.player_x, self.player_y - 52, rad, color=ring_col))
            self._spawn_fan_shots(1 + dn_lv + (2 if crimson else 0), damage_mult=0.80)
            for p in self.projectiles[:]:
                if p.warning_time <= 0 and p.destructible and math.hypot(p.x - self.player_x, p.y - (self.player_y - 52)) <= rad:
                    self.projectiles.remove(p)
                    self.spawn_burst(p.x, p.y, [ring_col, COL_WHITE], count=5, size=4)
            if crimson:
                drain_dmg = max(12, int(self.build.shot_damage * 1.1))
                for m in self.minions[:]:
                    if math.hypot(m.x - self.player_x, m.y - (self.player_y - 52)) <= rad:
                        self._damage_minion(m, drain_dmg, m.x, m.y, from_proc=True)
                        self.build.hits_for_lifesteal += 3

    def _spawn_fan_shots(self, count, damage_mult=1.0, is_super=False):
        sx = self.player_x
        sy = self.player_y - 76
        meta_b = get_meta_bonuses(self.meta)
        skin_p = get_skin_info(self.player_skin_id)["projectile"]
        base_dmg = 18 if is_super else self.build.shot_damage
        dmg = max(1, int(round(base_dmg * damage_mult * meta_b["damage_mult"] * skin_p.get("damage_mult", 1.0))))
        pierce = self.build.pierce_count + skin_p.get("pierce_bonus", 0) + (1 if is_super else 0)
        bounces = self.build.bounce_count + skin_p.get("bounce_bonus", 0)
        scale_b = 1.0 + 0.12 * self.build.lv("heavy_caliber")
        spread_step = 1.45 if not is_super else 1.35
        spd_mult = skin_p.get("speed_mult", 1.0) * (1.22 if is_super else 1.0)
        prism_on = self.build.has_evo("evo_prism_seeker")
        for i in range(count):
            offset = i - (count - 1) / 2.0
            vx = offset * spread_step
            vy = (-15.5 if is_super else -14.5) * spd_mult
            self.player_shots.append(
                PlayerShot(
                    sx + offset * 6,
                    sy,
                    vx=vx,
                    vy=vy,
                    damage=dmg,
                    is_super=is_super,
                    pierce=pierce,
                    bounces=bounces,
                    scale_bonus=scale_b,
                    homing_bonus=skin_p.get("homing_bonus", 0.0),
                    crit_bonus=skin_p.get("crit_bonus", 0.0),
                    splash_radius=skin_p.get("splash_radius", 0),
                    slow_duration=skin_p.get("slow_duration", 0.0),
                    knockback=skin_p.get("knockback", 0.0),
                    spin_speed=skin_p.get("spin_speed", 0.0),
                    trail_colors=skin_p.get("colors", [COL_GREEN_LIGHT, COL_WHITE]),
                    prism_redirect=prism_on,
                )
            )

    def _fire_player_shot(self):
        if self.shoot_cooldown > 0:
            return
        meta_b = get_meta_bonuses(self.meta)
        skin_p = get_skin_info(self.player_skin_id)["projectile"]
        base_cd = 0.14 if self.speed_timer > 0 else 0.21
        self.shoot_cooldown = max(0.068, base_cd * self.build.fire_interval_mult * meta_b["fire_interval_mult"])
        self.shoot_anim_timer = 0.20
        self.build.shot_volley_counter += 1
        turbo_volley = self.build.has_evo("evo_gatling_storm") and (self.build.shot_volley_counter % 4 == 0)
        self._spawn_fan_shots(
            self.build.shot_count,
            damage_mult=1.20 if turbo_volley else 1.0,
            is_super=turbo_volley,
        )
        self.sfx.play("shoot")
        muzzle_cols = [COL_GOLD, COL_WHITE] if turbo_volley else skin_p.get("colors", [COL_GREEN_LIGHT, COL_WHITE])
        self.spawn_burst(
            self.player_x,
            self.player_y - 68,
            muzzle_cols,
            count=5 if turbo_volley else 3,
            speed_min=0.8,
            speed_max=2.6,
            size=3,
        )

    def _fire_super_attack(self):
        if self.super_charge < self.super_max:
            return
        self.super_charge = 0.0
        self.shoot_anim_timer = 0.32
        total = 7 + self.build.super_extra_shots
        self._spawn_fan_shots(total, damage_mult=1.0, is_super=True)
        self.shake_timer = 0.22
        self.shake_intensity = 6
        self.sfx.play("super_shot")
        self.spawn_burst(self.player_x, self.player_y - 98, [COL_GOLD, COL_WHITE, COL_GREEN_LIGHT], count=24, speed_max=6.5, size=6)
        self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, "SUPER CHUVA DE SEMENTES!", COL_GOLD, self.font_float))

    def _trigger_hit_synergies(self, hit_x, hit_y, is_crit, is_super):
        # 1. Seiva Vampírica (Lifesteal balanceado + Ceifa Vampírica!)
        needed_ls = self.build.lifesteal_hits_needed
        if needed_ls > 0:
            self.build.hits_for_lifesteal += 1
            if self.build.hits_for_lifesteal >= needed_ls:
                self.build.hits_for_lifesteal = 0
                if self.lives < self.max_lives:
                    self.lives += 1
                    self.sfx.play("powerup")
                    self.floating_texts.append(
                        FloatingText(self.player_x, self.player_y - 122, "SEIVA +1 VIDA!", COL_RED_LIGHT, self.font_float)
                    )

        # 2. Semente Explosiva (AoE balanceado) + Evolução Cometa Supernova!
        exp_r = self.build.explosive_radius
        if exp_r > 0:
            supernova = self.build.has_evo("evo_nova_comet")
            ring_col = (255, 92, 48) if (supernova and is_crit) else (255, 142, 36)
            eff_r = int(exp_r * 1.2) if (supernova and is_crit) else exp_r
            if self.settings.get("particles_enabled", True):
                self.explosions.append(ExplosionRing(hit_x, hit_y, eff_r, color=ring_col))
            self.sfx.play("explosion")
            splash_mult = 0.58 if supernova else 0.35
            splash_dmg = max(5, int(self.build.shot_damage * splash_mult))
            for m in self.minions[:]:
                if math.hypot(m.x - hit_x, m.y - hit_y) <= eff_r:
                    self._damage_minion(m, splash_dmg, m.x, m.y, from_proc=True)
            # Apenas a evolução Cometa Supernova apaga projéteis inimigos com a explosão!
            if supernova:
                for p in self.projectiles[:]:
                    if p.warning_time <= 0 and p.destructible and math.hypot(p.x - hit_x, p.y - hit_y) <= eff_r * 0.75:
                        self.projectiles.remove(p)
                        self.spawn_burst(p.x, p.y, [COL_GOLD, (255, 110, 48)], count=4, size=3)

        # 3. Fúria de Zeus (Raio balanceado com cooldown interno + Evolução Ira do Olimpo!)
        l_n = self.build.lightning_every_n
        if l_n > 0:
            self.build.hits_for_lightning += 1
            if self.build.hits_for_lightning >= l_n and self.build.lightning_cooldown <= 0:
                self.build.hits_for_lightning = 0
                self._cast_lightning()

    def _cast_lightning(self):
        dmg = self.build.lightning_damage
        olympus = self.build.has_evo("evo_thunder_lord")
        self.build.lightning_cooldown = 0.25 if olympus else 0.38
        targets = []
        if self.boss_alive:
            b_rect, _ = self._get_boss_rect()
            targets.append(("boss", None, b_rect.centerx, b_rect.centery))
        if self.minions:
            max_extra = 3 if olympus else 1
            pool = list(self.minions)
            random.shuffle(pool)
            for m in pool:
                if len(targets) >= max_extra:
                    break
                targets.append(("minion", m, m.x, m.y))

        for kind, obj, tx, ty in targets:
            if kind == "boss":
                self._damage_boss(dmg, tx, ty, is_super=False, from_proc=True)
            elif obj in self.minions:
                self._damage_minion(obj, dmg, tx, ty, from_proc=True)
            self.lightnings.append(LightningBeam(tx, ty))
            lbl = f"OLIMPO -{dmg}!" if olympus else f"RAIO -{dmg}!"
            self.floating_texts.append(FloatingText(tx, ty - 24, lbl, COL_GOLD if olympus else COL_CYAN, self.font_hud, life=0.6))
        if targets:
            if olympus:
                self.add_super_charge(5.5)
            self.sfx.play("lightning")
            self.shake_timer = max(self.shake_timer, 0.10)
            self.shake_intensity = max(self.shake_intensity, 4)

    def _damage_boss(self, dmg, hit_x, hit_y, is_super=False, from_proc=False, extra_crit=0.0):
        if not self.boss_alive:
            return
        crit_p = min(0.78, self.build.crit_chance + get_meta_bonuses(self.meta)["bonus_crit"] + extra_crit)
        is_crit = (not from_proc) and (random.random() < crit_p)
        final_dmg = int(round(dmg * self.build.crit_mult)) if is_crit else dmg
        self.boss_hp = max(0, self.boss_hp - final_dmg)
        self.boss_hit_flash = 0.08
        self.boss_recoil = max(self.boss_recoil, 0.07)
        if not from_proc:
            self.sfx.play("boss_hit")
            self.add_super_charge(2.0 if not is_super else 0.0)
        self.spawn_burst(
            hit_x,
            hit_y,
            [COL_GOLD, COL_WHITE, self.current_boss()["accent"]],
            count=12 if (is_crit or is_super) else 6,
            speed_max=4.6,
            size=6 if (is_crit or is_super) else 4,
        )
        if is_crit:
            self.floating_texts.append(FloatingText(hit_x, hit_y - 12, f"CRÍTICO -{final_dmg}!", COL_GOLD, self.font_float, life=0.7))
        elif is_super:
            self.floating_texts.append(FloatingText(hit_x, hit_y, f"-{final_dmg}!", COL_GOLD, self.font_hud, life=0.55, vy=-45))

        # Solta um cristalzinho de XP com cadência equilibrada em modo roguelike
        if self.is_roguelike_mode() and not from_proc and random.random() < 0.08:
            self.xp_gems.append(XPGem(hit_x, hit_y, value=8))

        if not from_proc:
            self._trigger_hit_synergies(hit_x, hit_y, is_crit, is_super)

        if self.boss_hp <= 0:
            self._on_boss_defeated()

    def _damage_minion(self, minion, dmg, hit_x, hit_y, is_super=False, from_proc=False, extra_crit=0.0):
        if minion not in self.minions:
            return
        crit_p = min(0.78, self.build.crit_chance + get_meta_bonuses(self.meta)["bonus_crit"] + extra_crit)
        is_crit = (not from_proc) and (random.random() < crit_p)
        final_dmg = int(round(dmg * self.build.crit_mult)) if is_crit else dmg
        minion.hp -= final_dmg
        minion.hit_flash = 0.08
        if not from_proc:
            if minion.hp > 0:
                self.sfx.play("boss_hit")
            self.add_super_charge(1.8 if not is_super else 0.0)
        self.spawn_burst(hit_x, hit_y, [COL_GOLD, COL_WHITE, COL_GREEN_LIGHT], count=6, speed_max=3.8, size=4)
        if is_crit:
            self.floating_texts.append(FloatingText(hit_x, hit_y - 10, f"CRIT -{final_dmg}!", COL_GOLD, self.font_hud, life=0.55))
        if not from_proc:
            self._trigger_hit_synergies(hit_x, hit_y, is_crit, is_super)

        if minion.hp <= 0 and minion in self.minions:
            self.minions.remove(minion)
            self.sfx.play("enemy_kill")
            self.streak += 1
            self.best_combo = max(self.best_combo, self.get_combo_multiplier())
            self.add_score(minion.score_value, minion.x, minion.y, color=COL_GREEN_LIGHT)
            self.spawn_burst(minion.x, minion.y, [COL_GOLD, COL_GREEN_LIGHT, COL_WHITE], count=14, size=5)
            # Dropa cristais de XP equilibrados (sem poluir em hordas gigantes!)
            if self.selected_mode == "INFINITE" and self.infinite_wave >= 10:
                self.xp_gems.append(XPGem(minion.x, minion.y, value=9))
            else:
                for _ in range(max(1, minion.xp_gems)):
                    self.xp_gems.append(XPGem(minion.x, minion.y, value=10))
            # Horda viva: ao matar no Infinito, reforços entram imediatamente para manter o enxame!
            if self.selected_mode == "INFINITE" and self.wave_pending_spawns > 0:
                self.minion_spawn_timer = min(self.minion_spawn_timer, 0.14)

    def _on_boss_defeated(self):
        cfg = self.current_boss()
        self.boss_alive = False
        self.celebrate_timer = 1.8
        self.bosses_defeated += 1
        self.shake_timer = 0.45
        self.shake_intensity = 12
        self.sfx.play("boss_defeat")

        self.spawn_burst(
            self.boss_x, self.boss_y_base, [cfg["accent"], COL_GOLD, COL_WHITE, COL_GREEN_LIGHT], count=48, speed_max=8.5, size=8
        )
        for p in self.projectiles:
            self.spawn_burst(p.x, p.y, [COL_GOLD, COL_WHITE], count=5, speed_max=3.5, size=4)
        self.projectiles.clear()
        for m in self.minions:
            self.spawn_burst(m.x, m.y, [cfg["accent"], COL_WHITE], count=10, size=4)
            self.xp_gems.append(XPGem(m.x, m.y, value=16))
        self.minions.clear()

        reward = cfg["reward"] * self.loop_num
        self.add_score(reward, self.boss_x, self.boss_y_base, label=f"CHEFE DERROTADO! +{reward}", color=COL_GOLD, apply_combo=False)
        if self.lives < self.max_lives:
            self.lives += 1
            self.floating_texts.append(
                FloatingText(self.player_x, self.player_y - 125, "+1 VIDA BÔNUS!", COL_RED_LIGHT, self.font_float)
            )

        self.stage_clear_timer = 1.6
        if self.selected_mode == "INFINITE":
            self.stage_banner_title = f"CHEFE {cfg['name']} DERROTADO!"
            self.stage_banner_sub = f"Prepare-se para escolher sua evolução -> Onda {self.infinite_wave + 1}!"
            self.stage_banner_timer = 2.0
        elif self.stage_index < len(self.boss_configs) - 1:
            nxt = self.boss_configs[self.stage_index + 1]
            self.stage_banner_title = f"{cfg['name']} DERROTADO!"
            sub_extra = "Evolução antes da próxima fase!" if self.is_roguelike_mode() else f"Próximo: {nxt['name']}"
            self.stage_banner_sub = f"{sub_extra} ({nxt['map_name']})"
            self.stage_banner_timer = 2.0
        else:
            self.stage_banner_title = "LORDE BERINJELA DERROTADO!"
            self.stage_banner_sub = "VOCÊ SALVOU TODA A HORTA!"
            self.stage_banner_timer = 2.2

    def update_ambient(self, dt):
        orb_spd = 5.2 if self.build.has_evo("evo_holy_bastion") else 3.6
        self.orbital_angle = (self.orbital_angle + orb_spd * dt) % math.tau
        if self.build.lightning_cooldown > 0:
            self.build.lightning_cooldown = max(0.0, self.build.lightning_cooldown - dt)
        if not self.settings.get("animations_enabled", True):
            return
        self.sun_angle = (self.sun_angle + 24.0 * dt) % 360.0
        for c in self.clouds:
            c["x"] += c["speed"] * dt
            if c["x"] > self.WIDTH + 70:
                c["x"] = -70.0
        for m in self.ambient_motes:
            m["x"] += (m["vx"] + math.sin(self.sun_angle * 0.08 + m["phase"]) * 12.0) * dt
            m["y"] += m["vy"] * dt
            if m["y"] < 70:
                m["y"] = 530.0
                m["x"] = random.uniform(20, self.WIDTH - 20)
            elif m["y"] > 540:
                m["y"] = 72.0
            if m["x"] < -10:
                m["x"] = self.WIDTH + 10.0
            elif m["x"] > self.WIDTH + 10:
                m["x"] = -10.0

    def draw_stage_ambient(self, surface):
        idx = self.stage_index
        particles_on = self.settings.get("particles_enabled", True)
        if idx == 0:
            draw_pixel_sun(surface, (self.WIDTH - 78, 128), 32, self.sun_angle)
            for c in self.clouds:
                draw_pixel_cloud(surface, c["x"], c["y"], c["scale"])
            if particles_on:
                for m in self.ambient_motes[:14]:
                    pygame.draw.rect(surface, (255, 248, 196), (int(m["x"]), int(m["y"]), max(2, m["size"] - 1), max(2, m["size"] - 1)))
        elif idx == 1:
            if particles_on:
                for m in self.ambient_motes:
                    pygame.draw.rect(surface, (164, 242, 148), (int(m["x"]), int(m["y"]), m["size"], m["size"]))
        elif idx == 2:
            for c in self.clouds:
                draw_pixel_cloud(surface, c["x"], c["y"], c["scale"])
        elif idx == 3:
            if particles_on:
                for m in self.ambient_motes:
                    col = COL_GOLD if (int(m["phase"] * 10) % 2 == 0) else (255, 118, 36)
                    pygame.draw.rect(surface, col, (int(m["x"]), int(m["y"]), m["size"], m["size"]))
        elif idx == 4:
            if particles_on:
                for m in self.ambient_motes:
                    pygame.draw.rect(surface, (242, 214, 142), (int(m["x"]), int(m["y"]), max(2, m["size"] - 1), max(2, m["size"] - 1)))
        elif idx == 5:
            if particles_on:
                t = (pygame.time.get_ticks() / 1000.0) if self.settings.get("animations_enabled", True) else 0.0
                for m in self.ambient_motes:
                    glow = int(120 + 110 * abs(math.sin(t * 3.0 + m["phase"])))
                    ff = pygame.Surface((12, 12), pygame.SRCALPHA)
                    pygame.draw.circle(ff, (216, 255, 122, glow), (6, 6), 5)
                    pygame.draw.rect(ff, (255, 255, 210), (5, 5, 2, 2))
                    surface.blit(ff, (int(m["x"]) - 6, int(m["y"]) - 6))

    # --- Loop Principal da Gameplay ---
    def update_playing(self, dt):
        self.update_ambient(dt)

        # Timers gerais
        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)
        if self.speed_timer > 0:
            self.speed_timer = max(0.0, self.speed_timer - dt)
        if self.slow_timer > 0:
            self.slow_timer = max(0.0, self.slow_timer - dt)
        if self.dash_timer > 0:
            self.dash_timer = max(0.0, self.dash_timer - dt)
        if self.dash_cooldown > 0:
            self.dash_cooldown = max(0.0, self.dash_cooldown - dt)
        if self.drop_through_timer > 0:
            self.drop_through_timer = max(0.0, self.drop_through_timer - dt)
        if self.shoot_cooldown > 0:
            self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)
        if self.score_pop > 0:
            self.score_pop = max(0.0, self.score_pop - dt)
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
        if self.damage_flash > 0:
            self.damage_flash = max(0.0, self.damage_flash - dt)
        if self.stage_banner_timer > 0:
            self.stage_banner_timer = max(0.0, self.stage_banner_timer - dt)
        if self.boss_recoil > 0:
            self.boss_recoil = max(0.0, self.boss_recoil - dt)
        if self.boss_hit_flash > 0:
            self.boss_hit_flash = max(0.0, self.boss_hit_flash - dt)
        if self.settings.get("animations_enabled", True):
            self.anim_t += dt
        if self.shoot_anim_timer > 0:
            self.shoot_anim_timer = max(0.0, self.shoot_anim_timer - dt)
        if self.hurt_anim_timer > 0:
            self.hurt_anim_timer = max(0.0, self.hurt_anim_timer - dt)
        if self.celebrate_timer > 0:
            self.celebrate_timer = max(0.0, self.celebrate_timer - dt)

        # Sinergia Égide Regenerativa (gera escudo automático!)
        regen_int = self.build.regen_shield_interval
        if regen_int > 0 and not self.has_shield:
            self.build.regen_shield_timer += dt
            if self.build.regen_shield_timer >= regen_int:
                self.build.regen_shield_timer = 0.0
                self.has_shield = True
                self.sfx.play("powerup")
                self.floating_texts.append(
                    FloatingText(self.player_x, self.player_y - 122, "ÉGIDE REGENERADA!", COL_CYAN, self.font_float)
                )

        # Transição suave de fade ao avançar de fase
        if self.transition_active:
            if self.settings.get("animations_enabled", True):
                self.walk_phase += dt * 16.0
            self.facing_right = True
            self.player_x = min(self.WIDTH - 40, self.player_x + 210.0 * dt)
            if self.transition_phase == "OUT":
                self.transition_alpha = min(255.0, self.transition_alpha + 340.0 * dt)
                if self.transition_alpha >= 255.0:
                    if self.selected_mode == "CAMPAIGN":
                        self._start_campaign_stage(self.transition_target_stage, show_story=False, keep_player_x=True)
                    else:
                        self._load_stage(self.transition_target_stage, announce=True)
                    self.player_x = 110.0
                    self.player_y = float(self.GROUND_Y)
                    self.player_vx = 0.0
                    self.player_vy = 0.0
                    self.on_ground = True
                    self.transition_phase = "IN"
            else:
                self.transition_alpha = max(0.0, self.transition_alpha - 340.0 * dt)
                if self.transition_alpha <= 0.0:
                    self.transition_active = False
                    self.walk_phase = 0.0
                    self.sfx.play("level_up")
                    if self.selected_mode == "CAMPAIGN":
                        self._open_story_cutscene(self.stage_index)
                    else:
                        self.voice.say(self.current_boss()["voice"])
            return

        # Lógica de progressão por Modo
        if self.selected_mode == "INFINITE":
            if not is_infinite_boss_wave(self.infinite_wave):
                # Horda acumulativa: inimigos vêm em ondas crescentes e entram rápido enquanto você mata!
                if self.wave_pending_spawns > 0:
                    self.minion_spawn_timer -= dt
                    max_on_inf = infinite_wave_max_concurrent(self.infinite_wave)
                    if self.minion_spawn_timer <= 0 and len(self.minions) < max_on_inf:
                        batch = 1 if self.infinite_wave < 8 else (2 if self.infinite_wave < 22 else 3)
                        spawned = 0
                        while spawned < batch and self.wave_pending_spawns > 0 and len(self.minions) < max_on_inf:
                            self._spawn_minion()
                            self.wave_pending_spawns -= 1
                            spawned += 1
                        self.minion_spawn_timer = max(0.14, 0.92 - self.infinite_wave * 0.022)
                elif not self.minions:
                    # Fluxo equilibrado: XP gera level-ups contínuos; draft bônus a cada 3 ondas ou quando há Fusão pronta!
                    next_w = self.infinite_wave + 1
                    evo_ready = bool(self.build.available_evolutions())
                    should_draft = evo_ready or (self.infinite_wave % 3 == 0) or is_infinite_boss_wave(next_w)
                    if should_draft:
                        nxt_lbl = (
                            f"FUSÃO PRONTA! Evolua antes da Onda {next_w}!"
                            if evo_ready
                            else (
                                f"ATENÇÃO: CHEFE NA ONDA {next_w}! Prepare seu build!"
                                if is_infinite_boss_wave(next_w)
                                else f"Escolha uma carta tática antes da Onda {next_w}!"
                            )
                        )
                        self._open_upgrade_draft(
                            f"ONDA {self.infinite_wave} CONCLUÍDA!",
                            nxt_lbl,
                            after_callback=lambda w=next_w: self._start_infinite_wave(w),
                            guarantee_evo=evo_ready,
                        )
                        return
                    else:
                        self.sfx.play("level_up")
                        self._start_infinite_wave(next_w)
                        return
            else:
                # Onda de Chefe no Infinito -> Baú do Chefe (prioriza Fusões!)
                if not self.boss_alive:
                    self.stage_clear_timer -= dt
                    if self.stage_clear_timer <= 0:
                        next_w = self.infinite_wave + 1
                        self._open_upgrade_draft(
                            ">> BAÚ DO CHEFE! <<",
                            f"Escolha sua evolução antes da Onda {next_w}!",
                            after_callback=lambda w=next_w: self._start_infinite_wave(w),
                            guarantee_evo=True,
                        )
                        return
        elif self.selected_mode == "CAMPAIGN":
            if self.campaign_phase == "WAVES":
                if self.wave_pending_spawns > 0:
                    self.minion_spawn_timer -= dt
                    max_on = 3 if self.campaign_wave == 1 else (4 if self.campaign_wave <= 3 else 5)
                    if self.minion_spawn_timer <= 0 and len(self.minions) < max_on:
                        self._spawn_minion()
                        self.wave_pending_spawns -= 1
                        self.minion_spawn_timer = max(0.42, 1.25 - self.campaign_wave * 0.11 - self.stage_index * 0.05)
                elif not self.minions:
                    if self.stage_clear_timer <= 0:
                        self.stage_clear_timer = 1.1
                    else:
                        self.stage_clear_timer -= dt
                        if self.stage_clear_timer <= 0:
                            if self.campaign_wave < self.CAMPAIGN_WAVES_PER_STAGE:
                                self._start_campaign_wave(self.campaign_wave + 1)
                            else:
                                self._load_stage(self.stage_index, announce=True)
                                self.sfx.play("level_up")
                                self.voice.say(self.current_boss()["voice"])
            elif self.campaign_phase == "BOSS" and not self.boss_alive:
                self.stage_clear_timer -= dt
                if self.stage_clear_timer <= 0:
                    if self.stage_index < len(self.boss_configs) - 1:
                        nxt_idx = self.stage_index + 1

                        def _open_exit(cur_i=self.stage_index):
                            self.campaign_phase = "EXIT"
                            self.stage_exit_open = True
                            cfg_done = self.boss_configs[cur_i]
                            self.stage_banner_title = f"{cfg_done['name']} DERROTADO!"
                            self.stage_banner_sub = cfg_done["story_outro"]
                            self.stage_banner_timer = 4.0

                        self._open_upgrade_draft(
                            f"FASE {self.stage_index + 1} VENCIDA! ESCOLHA SUA EVOLUÇÃO",
                            f"Avance para: {self.boss_configs[nxt_idx]['map_name']}",
                            after_callback=_open_exit,
                        )
                        return
                    else:
                        self.trigger_victory()
                        return
            elif self.stage_exit_open and self.player_x >= self.WIDTH - 70:
                walk_fade = max(0.0, min(0.58, (self.player_x - (self.WIDTH - 340)) / 270.0))
                self.stage_exit_open = False
                self.transition_active = True
                self.transition_phase = "OUT"
                self.transition_alpha = max(walk_fade * 255.0, 110.0)
                self.transition_target_stage = self.stage_index + 1
                self.sfx.play("level_up")
                return
        else:
            # Arcade Puro (Boss Rush clássico)
            if self.campaign_phase == "BOSS" and not self.boss_alive:
                self.stage_clear_timer -= dt
                if self.stage_clear_timer <= 0:
                    if self.stage_index < len(self.boss_configs) - 1:
                        self.campaign_phase = "EXIT"
                        self.stage_exit_open = True
                        self.stage_banner_title = f"{self.current_boss()['name']} DERROTADO!"
                        self.stage_banner_sub = "Siga a seta à direita para a próxima batalha!"
                        self.stage_banner_timer = 3.2
                    else:
                        self.trigger_victory()
                        return
            elif self.stage_exit_open and self.player_x >= self.WIDTH - 70:
                self.stage_exit_open = False
                self.transition_active = True
                self.transition_phase = "OUT"
                self.transition_alpha = 110.0
                self.transition_target_stage = self.stage_index + 1
                self.sfx.play("level_up")
                return

        slow_factor = 0.45 if self.slow_timer > 0 else 1.0

        # Controles do jogador
        keys = pygame.key.get_pressed()
        mouse_btns = pygame.mouse.get_pressed()
        move_dir = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_dir -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_dir += 1

        if (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or keys[pygame.K_x]) and self.dash_cooldown <= 0:
            self._trigger_dash(move_dir)

        can_shoot = self.boss_alive or bool(self.minions) or (self.wave_pending_spawns > 0)
        if can_shoot and (self.auto_fire or keys[pygame.K_z] or keys[pygame.K_j] or keys[pygame.K_f] or mouse_btns[0]):
            self._fire_player_shot()

        if can_shoot and (keys[pygame.K_e] or keys[pygame.K_c] or mouse_btns[2]):
            self._fire_super_attack()

        p_sprite_curr = self._get_current_player_sprite()
        self.trail_tick += dt

        if self.dash_timer > 0:
            dash_speed = 1120.0 if self.speed_timer > 0 else 960.0
            self.player_vx = self.dash_dir * dash_speed
            self.player_vy = 0.0
            self.facing_right = self.dash_dir > 0
            if self.trail_tick >= 0.03:
                self.trail_tick = 0.0
                if self.settings.get("particles_enabled", True):
                    self.afterimages.append(Afterimage(p_sprite_curr, (self.player_x, self.player_y), COL_CYAN, life=0.22))
            if self.settings.get("particles_enabled", True) and random.random() < 0.65:
                self.particles.append(
                    Particle(self.player_x, self.player_y - 12, -self.dash_dir * 2.4, -0.6, COL_CYAN, 5, 0.24, gravity=0.05)
                )
        else:
            base_move_speed = (760.0 if self.speed_timer > 0 else 530.0) * get_meta_bonuses(self.meta)["move_speed_mult"]
            target_vx = move_dir * base_move_speed
            accel = (28.0 if self.speed_timer > 0 else 22.0) * dt
            self.player_vx += (target_vx - self.player_vx) * min(1.0, accel)
            if move_dir != 0:
                self.facing_right = move_dir > 0
            if self.speed_timer > 0 and abs(self.player_vx) > 220 and self.trail_tick >= 0.055:
                self.trail_tick = 0.0
                if self.settings.get("particles_enabled", True):
                    self.afterimages.append(Afterimage(p_sprite_curr, (self.player_x, self.player_y), COL_GOLD, life=0.18))

        self.player_x += self.player_vx * dt
        half_w = self.player_img_right.get_width() // 2
        self.player_x = max(half_w + 10, min(self.WIDTH - half_w - 10, self.player_x))

        # Checa se saiu da borda da plataforma onde estava apoiado
        if self.on_ground and self.player_y < self.GROUND_Y:
            still_supported = any(
                abs(plat.rect.top - self.player_y) <= 2
                and (plat.rect.left - 16 <= self.player_x <= plat.rect.right + 16)
                for plat in self.platforms
            )
            if not still_supported:
                self.on_ground = False

        if self.dash_timer <= 0:
            if self.on_ground:
                self.coyote_timer = 0.08
            else:
                self.coyote_timer = max(0.0, self.coyote_timer - dt)
                prev_y = self.player_y
                self.player_vy += 1850.0 * dt
                self.player_y += self.player_vy * dt

                landed_platform = False
                if self.player_vy >= 0 and self.drop_through_timer <= 0:
                    for plat in self.platforms:
                        if (
                            (plat.rect.left - 16 <= self.player_x <= plat.rect.right + 16)
                            and prev_y <= plat.rect.top + 8
                            and self.player_y >= plat.rect.top
                        ):
                            if self.player_vy > 220:
                                self.spawn_burst(
                                    self.player_x, plat.rect.top - 2, [(180, 146, 108), (225, 208, 175)], count=5, speed_min=0.6, speed_max=2.4, size=4
                                )
                            self.player_y = float(plat.rect.top)
                            self.player_vy = 0.0
                            self.on_ground = True
                            self.jumps_left = 2
                            landed_platform = True
                            break

                if not landed_platform and self.player_y >= self.GROUND_Y:
                    if self.player_vy > 220:
                        self.spawn_burst(
                            self.player_x, self.GROUND_Y - 2, [(180, 146, 108), (225, 208, 175)], count=5, speed_min=0.6, speed_max=2.4, size=4
                        )
                    self.player_y = float(self.GROUND_Y)
                    self.player_vy = 0.0
                    self.on_ground = True
                    self.jumps_left = 2

        if self.settings.get("animations_enabled", True) and abs(self.player_vx) > 35 and self.on_ground:
            self.walk_phase += dt * (22.0 if self.speed_timer > 0 else 16.0)
        else:
            self.walk_phase = 0.0

        # IA do Boss
        if self.boss_alive:
            cfg = self.current_boss()
            rage = self.boss_hp <= self.boss_max_hp * 0.5
            rage_mult = 1.32 if rage else 1.0
            loop_mult = 1.0 + (self.loop_num - 1) * 0.14
            boss_spd = cfg["speed"] * rage_mult * loop_mult * slow_factor
            self.boss_x += self.boss_dir * boss_spd * dt

            boss_rect, _ = self._get_boss_rect()
            boss_half = boss_rect.width // 2 + 110
            if self.boss_x <= boss_half:
                self.boss_x = boss_half
                self.boss_dir = 1
            elif self.boss_x >= self.WIDTH - boss_half:
                self.boss_x = self.WIDTH - boss_half
                self.boss_dir = -1

            if self.settings.get("animations_enabled", True):
                self.boss_bob_t += dt * (5.2 if rage else 3.6)
                self.boss_anim_t += dt * (1.8 if rage else 1.0)

            if cfg["pattern"] == "eggplant" and rage:
                self.boss_teleport_timer -= dt * slow_factor
                if self.boss_teleport_timer <= 0:
                    self.boss_teleport_timer = random.uniform(3.4, 4.8)
                    self.spawn_burst(self.boss_x, self.boss_y_base, [COL_PURPLE, COL_CYAN], count=16, size=6)
                    self.boss_x = random.randint(130, self.WIDTH - 130)
                    self.spawn_burst(self.boss_x, self.boss_y_base, [COL_PURPLE, COL_GOLD], count=16, size=6)

            self.boss_attack_timer -= dt * slow_factor
            if self.boss_attack_timer <= 0:
                self._boss_fire_pattern()
                interval = cfg["attack_interval"] / (rage_mult * loop_mult)
                self.boss_attack_timer = max(0.42, interval * random.uniform(0.88, 1.12))

            # Reforços de inimigos da fase durante a batalha contra o chefe!
            self.boss_add_timer -= dt * slow_factor
            if self.boss_add_timer <= 0:
                max_adds = 3 if (rage or self.stage_index >= 3) else 2
                if len(self.minions) < max_adds:
                    idx_pool = [0, 1] if not rage else [0, 1, 2]
                    weights = [0.60, 0.40] if not rage else [0.35, 0.40, 0.25]
                    pick_idx = random.choices(idx_pool, weights=weights, k=1)[0]
                    w_lvl = max(2, self.campaign_wave if self.selected_mode == "CAMPAIGN" else self.infinite_wave)
                    self._spawn_stage_enemy(self.stage_index, variant_idx=pick_idx, wave_num=w_lvl)
                    self.floating_texts.append(
                        FloatingText(self.boss_x, self.boss_y_base + 54, "REFORÇO!", cfg["accent"], self.font_small, life=0.9)
                    )
                base_add = max(4.2, 8.0 - self.stage_index * 0.45)
                self.boss_add_timer = base_add * (0.76 if rage else 1.0)

        p_sprite = self._get_current_player_sprite()
        _player_rect, danger_hitbox, pickup_hitbox = self._get_player_hitboxes(p_sprite)

        # Atualiza Inimigos Temáticos de Wave (Campanha, Infinito e Reforços)
        for m in self.minions[:]:
            m.update(dt, self.WIDTH, slow_factor, player_x=self.player_x, ground_y=self.GROUND_Y)
            if m.diving and danger_hitbox.colliderect(m.get_rect()):
                m.diving = False
                m.dive_cooldown = 3.2
                if self.dash_timer > 0:
                    self.streak += 1
                    self.add_score(25, self.player_x, self.player_y - 115, label="ESQUIVA! +25", color=COL_CYAN)
                    self.sfx.play("perfect_dodge")
                elif self.has_shield:
                    self.has_shield = False
                    self.invuln_timer = 0.9
                    self.shake_timer = 0.18
                    self.shake_intensity = 6
                    self.sfx.play("shield_break")
                    self.spawn_burst(self.player_x, self.player_y - 52, [COL_CYAN, COL_WHITE], count=18, size=5)
                    self.floating_texts.append(FloatingText(self.player_x, self.player_y - 115, "ESCUDO BLOQUEOU!", COL_CYAN, self.font_float))
                elif self.invuln_timer <= 0:
                    self.lives -= 1
                    self.hurt_anim_timer = 0.36
                    self.streak = 0
                    self.invuln_timer = 1.6
                    self.shake_timer = 0.30
                    self.shake_intensity = 10
                    self.damage_flash = 0.35
                    self.sfx.play("hit")
                    self.spawn_burst(self.player_x, self.player_y - 52, [COL_RED, COL_GOLD], count=18, size=5)
                    self.floating_texts.append(FloatingText(self.player_x, self.player_y - 115, "-1 VIDA!", COL_RED_LIGHT, self.font_float))
                    if self.lives <= 0:
                        self.trigger_game_over()
                        return

            if m.fire_timer <= 0:
                crowd_mult = 1.0 + max(0, len(self.minions) - 5) * 0.16
                m.fire_timer = m.fire_interval * crowd_mult * random.uniform(0.85, 1.2)
                max_enemy_proj = min(22, 10 + (self.infinite_wave // 4 if self.selected_mode == "INFINITE" else 2))
                if len(self.projectiles) >= max_enemy_proj:
                    continue
                cfg = self.boss_configs[m.kind_idx]
                dx = self.player_x - m.x
                dy = max(140.0, self.player_y - m.y)
                w_spd = min(1.8, (self.infinite_wave if self.selected_mode == "INFINITE" else (self.campaign_wave + self.stage_index * 2)) * 0.12)
                spd = 3.6 + w_spd
                vx = max(-2.4, min(2.4, (dx / dy) * spd * 0.7))
                bounces = 1 if cfg["pattern"] == "potato" else 0
                if m.archetype == "tank":
                    for dv in (-1.3, 0.0, 1.3):
                        self.projectiles.append(
                            BossProjectile(cfg["proj_kind"], cfg["proj_sprite"], m.x, m.y + 20, spd * 0.92, vx=vx + dv, bounces=bounces, gravity=0.018)
                        )
                else:
                    self.projectiles.append(
                        BossProjectile(cfg["proj_kind"], cfg["proj_sprite"], m.x, m.y + 20, spd, vx=vx, bounces=bounces, gravity=0.015)
                    )

        # Spawn de coletáveis & poderes do céu
        self.collectible_timer -= dt
        if self.collectible_timer <= 0:
            if len(self.collectibles) < 3 and can_shoot:
                self._spawn_collectible()
            base_c = max(1.5, 2.8 - self.build.lv("greed") * 0.45)
            self.collectible_timer = random.uniform(base_c * 0.85, base_c * 1.35)

        boss_rect, _ = self._get_boss_rect()
        boss_hitbox = boss_rect.inflate(-8, -8)

        # Guardiões Orbitais (destroem projéteis inimigos e causam dano em minions!)
        orbital_pts = self._get_orbital_positions()
        if orbital_pts:
            for ox, oy in orbital_pts:
                orb_rect = pygame.Rect(int(ox - 16), int(oy - 16), 32, 32)
                for p in self.projectiles[:]:
                    if p.warning_time <= 0 and orb_rect.colliderect(p.get_rect()):
                        self.projectiles.remove(p)
                        self.spawn_burst(p.x, p.y, [COL_CYAN, COL_WHITE], count=6, size=4)
                        self.add_score(5, p.x, p.y, color=COL_CYAN)
                for m in self.minions[:]:
                    if orb_rect.colliderect(m.get_rect()):
                        self._damage_minion(m, self.build.orbital_damage, m.x, m.y, from_proc=True)

        # Atualiza rastros, raios, explosões
        for img in self.afterimages[:]:
            img.update(dt)
            if img.life <= 0:
                self.afterimages.remove(img)
        for lb in self.lightnings[:]:
            lb.update(dt)
            if lb.life <= 0:
                self.lightnings.remove(lb)
        for ex in self.explosions[:]:
            ex.update(dt)
            if ex.life <= 0:
                self.explosions.remove(ex)

        # Atualiza tiros do jogador (com Homing, Pierce, Bounce e Efeitos Especiais de Skin!)
        base_homing = self.build.homing_strength
        for shot in self.player_shots[:]:
            eff_homing = base_homing + shot.homing_bonus
            tpos = self._nearest_target_pos(shot.x, shot.y) if eff_homing > 0 else None
            shot.update(dt, self.WIDTH, homing_strength=eff_homing, target_pos=tpos)
            if shot.y < 52 or shot.y > self.HEIGHT + 20 or shot.x < -30 or shot.x > self.WIDTH + 30 or shot.age > 3.5:
                self.player_shots.remove(shot)
                continue

            spr = (
                self.skin_proj_sprites["super"]
                if shot.is_super
                else (self.skin_proj_sprites["big"] if shot.scale_bonus > 1.15 else self.skin_proj_sprites["normal"])
            )
            s_rect = shot.get_rect(spr)

            # Evolução Lança Solar (ou Perfurante Nv.2+) destrói projéteis inimigos pequenos no caminho!
            if self.build.has_evo("evo_plasma_lance") or self.build.lv("pierce") >= 2:
                for p in self.projectiles[:]:
                    if p.warning_time <= 0 and p.destructible and s_rect.colliderect(p.get_rect()):
                        self.projectiles.remove(p)
                        self.spawn_burst(p.x, p.y, [COL_GOLD, COL_WHITE] if self.build.has_evo("evo_plasma_lance") else shot.trail_colors, count=4, size=3)

            consumed = False
            if self.boss_alive and ("boss" not in shot.hit_ids) and s_rect.colliderect(boss_hitbox):
                shot.hit_ids.add("boss")
                self._damage_boss(shot.damage, shot.x, shot.y, is_super=shot.is_super, extra_crit=shot.crit_bonus)
                if shot.splash_radius > 0:
                    if self.settings.get("particles_enabled", True):
                        self.explosions.append(ExplosionRing(shot.x, shot.y, shot.splash_radius, color=COL_PURPLE))
                    splash_dmg = max(5, int(shot.damage * 0.5))
                    for m_sp in self.minions[:]:
                        if math.hypot(m_sp.x - shot.x, m_sp.y - shot.y) <= shot.splash_radius:
                            self._damage_minion(m_sp, splash_dmg, m_sp.x, m_sp.y, from_proc=True)
                if shot.pierce_left > 0:
                    shot.pierce_left -= 1
                else:
                    consumed = True

            if not consumed:
                for m in self.minions[:]:
                    if m.uid not in shot.hit_ids and s_rect.colliderect(m.get_rect()):
                        shot.hit_ids.add(m.uid)
                        if shot.slow_duration > 0:
                            m.slow_timer = max(m.slow_timer, shot.slow_duration)
                        if shot.knockback > 0 and not m.diving:
                            m.y = max(92.0, m.y - shot.knockback)
                        self._damage_minion(m, shot.damage, shot.x, shot.y, is_super=shot.is_super, extra_crit=shot.crit_bonus)
                        if shot.splash_radius > 0:
                            if self.settings.get("particles_enabled", True):
                                self.explosions.append(ExplosionRing(shot.x, shot.y, shot.splash_radius, color=COL_PURPLE))
                            splash_dmg = max(5, int(shot.damage * 0.5))
                            for m_sp in self.minions[:]:
                                if m_sp.uid != m.uid and math.hypot(m_sp.x - shot.x, m_sp.y - shot.y) <= shot.splash_radius:
                                    self._damage_minion(m_sp, splash_dmg, m_sp.x, m_sp.y, from_proc=True)
                        if shot.pierce_left > 0:
                            shot.pierce_left -= 1
                        else:
                            consumed = True
                            break

            if consumed and shot in self.player_shots:
                self.player_shots.remove(shot)

        # Atualiza projéteis inimigos
        for proj in self.projectiles[:]:
            proj.update(dt, slow_factor)
            if proj.warning_time > 0:
                continue

            if self.settings.get("particles_enabled", True) and proj.kind == "pepper" and random.random() < 0.45:
                self.particles.append(Particle(proj.x, proj.y - 8, random.uniform(-0.6, 0.6), -1.0, (255, 168, 42), 4, 0.25, gravity=0.0))
            elif self.settings.get("particles_enabled", True) and proj.kind == "eggplant" and random.random() < 0.35:
                self.particles.append(Particle(proj.x, proj.y, random.uniform(-0.5, 0.5), -0.6, COL_PURPLE, 4, 0.28, gravity=0.0))

            if proj.x < 24 or proj.x > self.WIDTH - 24:
                proj.vx *= -1
                proj.base_x = max(24, min(self.WIDTH - 24, proj.base_x))

            if proj.y > self.GROUND_Y + 6:
                if proj.bounces > 0:
                    proj.bounces -= 1
                    proj.y = self.GROUND_Y + 4
                    proj.vy = -abs(proj.vy) * 0.62
                    if abs(proj.vx) < 0.8:
                        proj.vx = random.choice([-2.6, 2.6])
                    self.spawn_burst(proj.x, self.GROUND_Y, [(160, 110, 62), (210, 170, 110)], count=6, size=4)
                    continue

                self.projectiles.remove(proj)
                self.carrots_dodged += 1
                self.streak += 1
                self.best_combo = max(self.best_combo, self.get_combo_multiplier())
                self.add_super_charge(3.0)
                self.add_score(10, proj.x, self.GROUND_Y - 26, color=COL_CREAM)
                self.sfx.play("dodge")
                self.spawn_burst(proj.x, self.GROUND_Y, [(126, 72, 32), (82, 148, 44)], count=5, speed_min=0.8, speed_max=2.6, size=4)
                continue

            if danger_hitbox.colliderect(proj.get_rect()):
                if self.dash_timer > 0:
                    if not proj.dash_dodged:
                        proj.dash_dodged = True
                        self.streak += 2
                        self.best_combo = max(self.best_combo, self.get_combo_multiplier())
                        self.add_super_charge(16.0)
                        self.add_score(30, self.player_x, self.player_y - 120, label="ESQUIVA! +30", color=COL_CYAN)
                        self.sfx.play("perfect_dodge")
                        self.spawn_burst(proj.x, proj.y, [COL_CYAN, COL_WHITE], count=12, size=5)
                    continue

                self.projectiles.remove(proj)
                if self.has_shield:
                    self.has_shield = False
                    self.invuln_timer = 0.9
                    self.shake_timer = 0.18
                    self.shake_intensity = 6
                    self.sfx.play("shield_break")
                    self.spawn_burst(self.player_x, self.player_y - 52, [COL_CYAN, COL_WHITE, (130, 230, 255)], count=22, size=6)
                    self.floating_texts.append(FloatingText(self.player_x, self.player_y - 115, "ESCUDO BLOQUEOU!", COL_CYAN, self.font_float))
                elif self.invuln_timer <= 0:
                    self.lives -= 1
                    self.hurt_anim_timer = 0.36
                    self.streak = 0
                    self.invuln_timer = 1.6
                    self.shake_timer = 0.30
                    self.shake_intensity = 10
                    self.damage_flash = 0.35
                    self.sfx.play("hit")
                    self.spawn_burst(self.player_x, self.player_y - 52, [COL_RED, COL_GOLD, (255, 130, 40)], count=22, size=6)
                    self.floating_texts.append(FloatingText(self.player_x, self.player_y - 115, "-1 VIDA!", COL_RED_LIGHT, self.font_float))
                    if self.lives <= 0:
                        self.trigger_game_over()
                        return

        # Atualiza cristais de XP (com Ímã + suporte às plataformas!)
        mag_r = max(130, self.build.magnet_radius)
        for gem in self.xp_gems[:]:
            gem.update(dt, self.GROUND_Y, self.platforms)
            dx = self.player_x - gem.x
            dy = (self.player_y - 48) - gem.y
            dist = math.hypot(dx, dy)
            if dist < mag_r and dist > 1.0:
                pull = 460.0 + self.build.lv("magnet") * 180.0
                gem.x += (dx / dist) * pull * dt
                gem.y += (dy / dist) * pull * dt
            if pickup_hitbox.collidepoint(int(gem.x), int(gem.y)) or dist < 34:
                self.xp_gems.remove(gem)
                self.sfx.play("xp")
                if gem.tiny and self.is_roguelike_mode():
                    self.floating_texts.append(
                        FloatingText(gem.x, gem.y - 12, "+1 XP", (164, 224, 218), self.font_small, life=0.65, vy=-36)
                    )
                self.add_xp(gem.value)
                if self.state != "PLAYING":
                    return
            elif gem.age > 9.0:
                self.xp_gems.remove(gem)

        # Atualiza coletáveis do céu (com Ímã!)
        for item in self.collectibles[:]:
            item.update(dt)
            if self.build.magnet_radius > 0:
                dx = self.player_x - item.x
                dy = (self.player_y - 48) - item.y
                dist = math.hypot(dx, dy)
                if dist < self.build.magnet_radius and dist > 1.0:
                    pull = 320.0 + self.build.lv("magnet") * 110.0
                    item.base_x += (dx / dist) * pull * dt
                    item.x = item.base_x
                    item.y += (dy / dist) * pull * dt

            if self.settings.get("particles_enabled", True) and item.kind in ("golden", "speed") and random.random() < 0.35:
                spark_col = COL_GOLD if item.kind == "golden" else (255, 240, 120)
                self.particles.append(
                    Particle(item.x + random.uniform(-12, 12), item.y + random.uniform(-12, 12), random.uniform(-0.6, 0.6), random.uniform(-1.0, 0.2), spark_col, 4, 0.38, gravity=0.02)
                )

            if item.y >= self.GROUND_Y - 10:
                self.collectibles.remove(item)
                self._shatter_collectible(item)
                continue

            spr = self.collectible_sprites[item.kind]
            if pickup_hitbox.colliderect(item.get_rect(spr)):
                self.collectibles.remove(item)
                self.items_collected += 1
                self._apply_collectible(item)
                if self.state != "PLAYING":
                    return

        for sh in self.shatter_shards[:]:
            sh.update(dt)
            if sh.life <= 0:
                self.shatter_shards.remove(sh)
        for p in self.particles[:]:
            p.update(dt)
            if p.life <= 0:
                self.particles.remove(p)
        for ft in self.floating_texts[:]:
            ft.update(dt)
            if ft.life <= 0:
                self.floating_texts.remove(ft)

    def _shatter_collectible(self, item):
        cx = float(item.x)
        cy = float(self.GROUND_Y - 14)
        spr = self.collectible_sprites[item.kind]
        if self.settings.get("animations_enabled", True):
            sw, sh = spr.get_size()
            cols, rows = 4, 4
            for r in range(rows):
                y0, y1 = (r * sh) // rows, ((r + 1) * sh) // rows
                if y1 <= y0:
                    continue
                for c in range(cols):
                    x0, x1 = (c * sw) // cols, ((c + 1) * sw) // cols
                    if x1 <= x0:
                        continue
                    sub = spr.subsurface(pygame.Rect(x0, y0, x1 - x0, y1 - y0)).copy()
                    if sub.get_bounding_rect().width > 0:
                        sx = cx + (x0 + x1) * 0.5 - sw * 0.5
                        sy = cy + (y0 + y1) * 0.5 - sh * 0.5
                        vx = (c - 1.5) * 1.15 + random.uniform(-0.8, 0.8)
                        vy = random.uniform(-4.4, -1.6)
                        spin = random.uniform(-340.0, 340.0)
                        life = random.uniform(0.65, 1.05)
                        self.shatter_shards.append(ShatterShard(sub, sx, sy, vx, vy, spin, self.GROUND_Y, life=life))
        if self.settings.get("particles_enabled", True):
            self.spawn_burst(
                cx,
                self.GROUND_Y - 4,
                [(154, 118, 86), (206, 186, 152), (186, 224, 218)],
                count=6,
                speed_min=0.7,
                speed_max=2.6,
                size=3,
            )
        self.sfx.play("crumble")
        self.xp_gems.append(XPGem(cx, self.GROUND_Y - 10, value=1, tiny=True))

    def _apply_collectible(self, item):
        x, y = item.x, item.y - 18
        if item.kind == "tomato":
            self.streak += 2
            self.best_combo = max(self.best_combo, self.get_combo_multiplier())
            self.add_super_charge(15.0)
            self.add_score(25, x, y, color=COL_RED_LIGHT)
            self.sfx.play("pickup")
            self.spawn_burst(x, y, [COL_RED, COL_RED_LIGHT, COL_GREEN_LIGHT], count=12, size=5)
            self.add_xp(10)
        elif item.kind == "golden":
            self.streak += 3
            self.best_combo = max(self.best_combo, self.get_combo_multiplier())
            self.add_super_charge(24.0)
            self.add_score(50, x, y, color=COL_GOLD)
            self.sfx.play("golden")
            self.spawn_burst(x, y, [COL_GOLD, COL_WHITE, (255, 240, 120)], count=24, speed_max=6.0, size=6)
            self.add_xp(18)
        elif item.kind == "heart":
            if self.lives < self.max_lives:
                self.lives += 1
                self.floating_texts.append(FloatingText(x, y, "+1 VIDA!", COL_RED_LIGHT, self.font_float))
            else:
                self.add_score(40, x, y, color=COL_RED_LIGHT)
            self.sfx.play("powerup")
            self.spawn_burst(x, y, [COL_RED, (255, 160, 175), COL_WHITE], count=16, size=5)
        elif item.kind == "shield":
            if self.has_shield:
                self.add_score(40, x, y, label="ESCUDO +40!", color=COL_CYAN)
            else:
                self.has_shield = True
                self.add_score(15, x, y, label="ESCUDO ATIVO!", color=COL_CYAN)
            self.sfx.play("powerup")
            self.spawn_burst(x, y, [COL_CYAN, COL_WHITE, (90, 180, 255)], count=18, size=5)
        elif item.kind == "speed":
            self.speed_timer = self.speed_duration
            self.dash_cooldown = min(self.dash_cooldown, 0.4)
            self.add_score(15, x, y, label="TURBO VELOCIDADE!", color=COL_GOLD)
            self.sfx.play("speed")
            self.spawn_burst(x, y, [COL_GOLD, (255, 160, 32), COL_WHITE], count=20, size=5)
        elif item.kind == "clock":
            self.slow_timer = self.slow_duration
            self.add_score(15, x, y, label="CÂMERA LENTA!", color=COL_PURPLE)
            self.sfx.play("powerup")
            self.spawn_burst(x, y, [COL_PURPLE, COL_CYAN, COL_WHITE], count=18, size=5)

    # --- Desenho da Gameplay + Boss + Minions + Sinergias + HUD ---
    def draw_gameplay(self, target_surface):
        ox, oy = 0, 0
        if self.shake_timer > 0 and self.settings.get("screen_shake", True):
            ox = random.randint(-self.shake_intensity, self.shake_intensity)
            oy = random.randint(-self.shake_intensity, self.shake_intensity)

        world = pygame.Surface((self.WIDTH, self.HEIGHT))
        world.blit(self.stage_maps[self.stage_index], (0, 0))
        self.draw_stage_ambient(world)
        draw_arena_platforms(world, self.platforms, self.stage_index, self.GROUND_Y, show_hitboxes=self.show_hitboxes)

        if self.slow_timer > 0:
            tint = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
            tint.fill((95, 165, 255, 42))
            world.blit(tint, (0, 0))

        anim_on = self.settings.get("animations_enabled", True)
        t_now = (pygame.time.get_ticks() / 1000.0) if anim_on else 0.0

        # Boss
        if self.boss_alive:
            cfg = self.current_boss()
            boss_rect, frame_idx = self._get_boss_rect()
            if self.boss_hp <= self.boss_max_hp * 0.5:
                rad = int(max(boss_rect.width, boss_rect.height) * 0.56 + math.sin(t_now * 10.0) * 5)
                aura = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(aura, (255, 56, 36, 68), (rad + 4, rad + 4), rad)
                pygame.draw.circle(aura, (255, 130, 52, 160), (rad + 4, rad + 4), rad, 3)
                world.blit(aura, (boss_rect.centerx - rad - 4, boss_rect.centery - rad - 4))
            boss_spr = cfg["flash_frames"][frame_idx] if self.boss_hit_flash > 0 else cfg["frames"][frame_idx]
            world.blit(boss_spr, boss_rect)

        # Minions temáticos (com efeito visual de gelo quando congelados!)
        for m in self.minions:
            spr = m.flash_sprite if m.hit_flash > 0 else m.sprite
            if m.slow_timer > 0 and m.hit_flash <= 0:
                spr = spr.copy()
                spr.fill((155, 224, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
            mr = spr.get_rect(center=(int(m.x), int(m.y)))
            world.blit(spr, mr)
            if m.telegraph_timer > 0 and int(t_now * 20) % 2 == 0:
                pygame.draw.circle(world, COL_RED, (int(m.x), mr.top - 16), 10)
                draw_text_outlined(world, "!", self.font_small, COL_WHITE, (int(m.x), mr.top - 16), center=True, offset=1)
            # Mini barra de HP acima do minion ferido
            if m.hp < m.max_hp:
                bw = 38
                bx = int(m.x - bw // 2)
                by = mr.top - 8
                pygame.draw.rect(world, COL_OUTLINE, (bx - 1, by - 1, bw + 2, 6))
                pygame.draw.rect(world, COL_RED, (bx, by, int(bw * max(0, m.hp / m.max_hp)), 4))

        # Cristais de XP (normais e +1 XP fraco de item esfarelado)
        for gem in self.xp_gems:
            g_img = self.xp_gem_tiny_img if gem.tiny else self.xp_gem_img
            world.blit(g_img, g_img.get_rect(center=(int(gem.x), int(gem.y))))

        # Tiros do jogador (sprite exclusivo da skin + rotação para lâminas/estrelas/orbes!)
        for shot in self.player_shots:
            spr = (
                self.skin_proj_sprites["super"]
                if shot.is_super
                else (self.skin_proj_sprites["big"] if shot.scale_bonus > 1.15 else self.skin_proj_sprites["normal"])
            )
            if shot.spin_speed:
                spr = pygame.transform.rotate(spr, shot.angle)
            world.blit(spr, spr.get_rect(center=(int(shot.x), int(shot.y))))

        # Coletáveis com aura
        aura_colors = {
            "golden": (255, 224, 72, 95),
            "tomato": (255, 92, 72, 65),
            "heart": (255, 82, 118, 85),
            "shield": (72, 212, 248, 95),
            "speed": (255, 198, 42, 105),
            "clock": (182, 122, 255, 95),
        }
        for item in self.collectibles:
            spr = self.collectible_sprites[item.kind]
            pulse = int(26 + math.sin(t_now * 7.0 + item.age) * 5)
            aura = pygame.Surface((pulse * 2 + 4, pulse * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(aura, aura_colors[item.kind], (pulse + 2, pulse + 2), pulse)
            world.blit(aura, (int(item.x - pulse - 2), int(item.y - pulse - 2)))
            world.blit(spr, spr.get_rect(center=(int(item.x), int(item.y))))

        # Projéteis inimigos
        for proj in self.projectiles:
            if proj.warning_time > 0:
                if int(t_now * 18) % 2 == 0:
                    wx = int(proj.x)
                    pygame.draw.circle(world, COL_OUTLINE, (wx, 108), 16)
                    pygame.draw.circle(world, COL_RED, (wx, 108), 13)
                    draw_text_outlined(world, "!", self.font_btn, COL_WHITE, (wx, 108), center=True, offset=1)
            else:
                spr = proj.sprite
                if abs(proj.angle) > 1.5:
                    spr = pygame.transform.rotate(proj.sprite, proj.angle)
                world.blit(spr, spr.get_rect(center=(int(proj.x), int(proj.y))))

        # Sombra projetada na superfície logo abaixo do jogador (plataforma ou chão)
        shadow_y = float(self.GROUND_Y)
        for plat in self.platforms:
            if (plat.rect.left - 16 <= self.player_x <= plat.rect.right + 16) and plat.rect.top >= self.player_y - 2:
                if plat.rect.top < shadow_y:
                    shadow_y = float(plat.rect.top)
        height_air = max(0.0, shadow_y - self.player_y)
        sh_scale = max(0.35, 1.0 - height_air / 260.0)
        sh_w, sh_h = max(14, int(60 * sh_scale)), max(6, int(18 * sh_scale))
        shadow_surf = pygame.Surface((sh_w, sh_h), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (20, 14, 10, int(115 * sh_scale)), (0, 0, sh_w, sh_h))
        world.blit(shadow_surf, (int(self.player_x - sh_w // 2), int(shadow_y - sh_h // 2)))

        for img in self.afterimages:
            img.draw(world)

        # Jogador
        show_player = True
        if self.invuln_timer > 0 and self.dash_timer <= 0:
            show_player = (int(self.invuln_timer * 14) % 2) == 0
        p_sprite = self._get_current_player_sprite()
        if show_player:
            p_rect = p_sprite.get_rect(midbottom=(int(self.player_x), int(self.player_y)))
            if self.dash_timer > 0:
                dash_spr = p_sprite.copy()
                dash_spr.fill((190, 248, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
                world.blit(dash_spr, p_rect)
            else:
                world.blit(p_sprite, p_rect)

            if self.speed_timer > 0:
                pygame.draw.ellipse(world, COL_GOLD, (p_rect.left - 4, int(self.player_y) - 10, p_rect.width + 8, 16), 2)

            if self.has_shield:
                rad = int(42 + math.sin(t_now * 6.0) * 2.5)
                shield_surf = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(shield_surf, (72, 212, 248, 48), (rad + 4, rad + 4), rad)
                pygame.draw.circle(shield_surf, (130, 238, 255, 220), (rad + 4, rad + 4), rad, 3)
                world.blit(shield_surf, (p_rect.centerx - rad - 4, int(self.player_y) - 44 - rad - 4))

        # Guardiões Orbitais girando ao redor do jogador! (Dourados se Bastião Sagrado!)
        holy_orb = self.build.has_evo("evo_holy_bastion")
        for ox_p, oy_p in self._get_orbital_positions():
            if holy_orb:
                pygame.draw.circle(world, COL_GOLD, (int(ox_p), int(oy_p)), 16, 2)
            world.blit(self.orbital_img, self.orbital_img.get_rect(center=(int(ox_p), int(oy_p))))

        # Raios & Explosões & Partículas & Textos
        for ex in self.explosions:
            ex.draw(world)
        for lb in self.lightnings:
            lb.draw(world)
        for sh in self.shatter_shards:
            sh.draw(world)
        for p in self.particles:
            p.draw(world)
        for ft in self.floating_texts:
            ft.draw(world)

        if self.show_hitboxes:
            _, d_hb, p_hb = self._get_player_hitboxes(p_sprite)
            pygame.draw.rect(world, (60, 240, 90), p_hb, 2)
            pygame.draw.rect(world, (255, 50, 50), d_hb, 2)
            if self.boss_alive:
                b_rect, _ = self._get_boss_rect()
                pygame.draw.rect(world, (255, 200, 40), b_rect.inflate(-8, -8), 2)
            for proj in self.projectiles:
                if proj.warning_time <= 0:
                    pygame.draw.rect(world, (255, 60, 60), proj.get_rect(), 2)

        if self.damage_flash > 0:
            fl = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
            fl.fill((220, 40, 30, int(110 * (self.damage_flash / 0.35))))
            world.blit(fl, (0, 0))

        if self.stage_banner_timer > 0:
            alpha_f = min(1.0, self.stage_banner_timer * 1.4)
            bw, bh = 780, 78
            fade_w = 160
            banner = pygame.Surface((bw, bh), pygame.SRCALPHA)
            for bx in range(0, bw, 4):
                if bx < fade_w:
                    frac = bx / float(fade_w)
                elif bx >= bw - fade_w:
                    frac = (bw - bx) / float(fade_w)
                else:
                    frac = 1.0
                a = int(172 * frac * alpha_f)
                if a > 0:
                    pygame.draw.rect(banner, (22, 14, 10, a), (bx, 0, 4, bh))

            line_a = int(230 * alpha_f)
            acc = self.current_boss()["accent"]
            line_col = (acc[0], acc[1], acc[2], line_a)
            gold_col = (COL_GOLD[0], COL_GOLD[1], COL_GOLD[2], line_a)
            pygame.draw.line(banner, line_col, (fade_w, 2), (bw - fade_w, 2), 2)
            pygame.draw.line(banner, line_col, (fade_w, bh - 3), (bw - fade_w, bh - 3), 2)
            for dx, dy in ((fade_w - 3, 0), (bw - fade_w - 3, 0), (fade_w - 3, bh - 5), (bw - fade_w - 3, bh - 5)):
                pygame.draw.rect(banner, gold_col, (dx, dy, 6, 6))

            title_surf = self.font_banner.render(self.stage_banner_title, True, COL_GOLD)
            title_out = self.font_banner.render(self.stage_banner_title, True, COL_OUTLINE)
            sub_surf = self.font_body.render(self.stage_banner_sub, True, COL_CREAM)
            sub_out = self.font_body.render(self.stage_banner_sub, True, COL_OUTLINE)

            tx = (bw - title_surf.get_width()) // 2
            sx = (bw - sub_surf.get_width()) // 2
            title_surf.set_alpha(int(255 * alpha_f))
            title_out.set_alpha(int(255 * alpha_f))
            sub_surf.set_alpha(int(255 * alpha_f))
            sub_out.set_alpha(int(255 * alpha_f))
            for ox_t, oy_t in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                banner.blit(title_out, (tx + ox_t, 12 + oy_t))
            banner.blit(title_surf, (tx, 12))
            for ox_t, oy_t in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                banner.blit(sub_out, (sx + ox_t, 45 + oy_t))
            banner.blit(sub_surf, (sx, 45))
            world.blit(banner, (self.WIDTH // 2 - bw // 2, 290))

        # Seta gigante "AVANCE ->" + brilho de portal + fade progressivo ao caminhar
        if self.stage_exit_open and not self.transition_active:
            portal = pygame.Surface((72, self.HEIGHT - 56), pygame.SRCALPHA)
            for px in range(72):
                pa = int(95 * (px / 72.0))
                pygame.draw.line(portal, (255, 214, 72, pa), (px, 0), (px, portal.get_height()))
            world.blit(portal, (self.WIDTH - 72, 56))

            bob_x = int(math.sin(t_now * 6.0) * 10.0) if anim_on else 0
            ax = self.WIDTH - 142 + bob_x
            ay = 420
            lbl_box = pygame.Rect(ax - 58, ay - 62, 116, 30)
            pygame.draw.rect(world, (34, 22, 14), lbl_box)
            pygame.draw.rect(world, COL_GOLD, lbl_box, 2)
            draw_text_outlined(world, "AVANCE ->", self.font_hud, COL_GOLD, lbl_box.center, center=True, offset=1)

            arrow_pts = [
                (ax - 36, ay - 14),
                (ax + 8, ay - 14),
                (ax + 8, ay - 28),
                (ax + 44, ay),
                (ax + 8, ay + 28),
                (ax + 8, ay + 14),
                (ax - 36, ay + 14),
            ]
            pygame.draw.polygon(world, COL_OUTLINE, [(x + 3, y + 3) for x, y in arrow_pts])
            pygame.draw.polygon(world, COL_GOLD, arrow_pts)
            pygame.draw.polygon(world, COL_OUTLINE, arrow_pts, 3)

            if self.player_x > self.WIDTH - 340:
                walk_fade = min(0.58, max(0.0, (self.player_x - (self.WIDTH - 340)) / 270.0))
                if walk_fade > 0.01:
                    wf = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
                    wf.fill((0, 0, 0, int(walk_fade * 255)))
                    world.blit(wf, (0, 0))

        target_surface.blit(world, (ox, oy))
        self.draw_hud(target_surface)

        if self.transition_active and self.transition_alpha > 1.0:
            fade_s = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
            fade_s.fill((0, 0, 0, int(min(255, max(0, self.transition_alpha)))))
            target_surface.blit(fade_s, (0, 0))
            if self.transition_alpha >= 120:
                nxt_name = self.boss_configs[self.transition_target_stage]["map_name"]
                draw_text_outlined(
                    target_surface,
                    f"AVANÇANDO PARA: {nxt_name.upper()}...",
                    self.font_h2,
                    COL_GOLD,
                    (self.WIDTH // 2, self.HEIGHT // 2),
                    center=True,
                )

    def draw_hud(self, surface):
        bar_h = 56
        bar = pygame.Surface((self.WIDTH, bar_h), pygame.SRCALPHA)
        bar.fill((26, 18, 14, 224))
        surface.blit(bar, (0, 0))
        pygame.draw.line(surface, COL_WOOD_MID, (0, bar_h - 3), (self.WIDTH, bar_h - 3), 3)
        pygame.draw.line(surface, COL_OUTLINE, (0, bar_h), (self.WIDTH, bar_h), 2)

        # Esquerda: Corações (dinâmico até 8 com Coração Titânico!) + Nome
        hx = 12
        spacing = 28 if self.max_lives <= 5 else 24
        for i in range(self.max_lives):
            icon = self.hud_heart_full if i < self.lives else self.hud_heart_empty
            surface.blit(icon, (hx + i * spacing, 17))
        name_x = hx + self.max_lives * spacing + 8
        if name_x < 320:
            draw_text_outlined(surface, self.player_name.upper()[:9], self.font_hud, COL_CREAM, (name_x, 17), offset=1)

        # Centro: Fase / Onda + Combo
        stage_rect = pygame.Rect(self.WIDTH // 2 - 144, 9, 288, 36)
        pygame.draw.rect(surface, (42, 28, 18), stage_rect)
        pygame.draw.rect(surface, (78, 52, 34), (stage_rect.left + 2, stage_rect.top + 2, stage_rect.width - 4, 4))
        pygame.draw.rect(surface, self.current_boss()["accent"], stage_rect, 2)
        if self.selected_mode == "INFINITE":
            if is_infinite_boss_wave(self.infinite_wave):
                center_lbl = f"ONDA {self.infinite_wave}  •  CHEFE!"
            else:
                center_lbl = f"ONDA {self.infinite_wave}  •  CHEFE NA {next_infinite_boss_wave(self.infinite_wave)}"
        elif self.selected_mode == "CAMPAIGN":
            if self.campaign_phase == "WAVES":
                center_lbl = f"FASE {self.stage_index + 1}/6  •  ONDA {self.campaign_wave}/5"
            elif self.campaign_phase == "EXIT":
                center_lbl = f"FASE {self.stage_index + 1}/6  •  AVANCE ->"
            else:
                center_lbl = f"FASE {self.stage_index + 1}/6  •  CHEFE!"
        else:
            center_lbl = f"FASE {self.stage_index + 1} / 6"
        draw_text_outlined(surface, center_lbl, self.font_hud, COL_GOLD, stage_rect.center, center=True, offset=1)

        mult = self.get_combo_multiplier()
        if mult > 1:
            combo_rect = pygame.Rect(stage_rect.right + 10, 12, 96, 30)
            pygame.draw.rect(surface, (164, 52, 22), combo_rect)
            pygame.draw.rect(surface, COL_GOLD, combo_rect, 2)
            draw_text_outlined(surface, f"COMBO x{mult}", self.font_small, COL_GOLD, combo_rect.center, center=True, offset=1)

        # Direita: Pontuação, Recorde e Atalhos
        score_font = self.font_h2 if self.score_pop > 0 else self.font_hud
        score_col = COL_GOLD if self.score_pop > 0 else COL_WHITE
        draw_text_outlined(surface, f"PONTOS: {self.score}", score_font, score_col, (self.WIDTH - 285, 8), offset=1)
        draw_text_outlined(surface, f"RECORDE: {self.best_score}", self.font_small, COL_MUTED, (self.WIDTH - 285, 32), offset=1)

        audio_lbl = "[M] SOM" if self.audio_enabled else "[M] MUDO"
        audio_col = COL_GREEN_LIGHT if self.audio_enabled else COL_RED_LIGHT
        draw_text_outlined(surface, audio_lbl, self.font_small, audio_col, (self.WIDTH - 108, 8), offset=1)
        draw_text_outlined(surface, "[P/ESC] PAUSA", self.font_small, COL_MUTED, (self.WIDTH - 108, 30), offset=1)

        # Barra de XP fina logo abaixo da barra superior (nos modos Roguelike!)
        top_offset = bar_h + 8
        if self.is_roguelike_mode():
            xp_h = 8
            pygame.draw.rect(surface, (16, 20, 24), (0, bar_h, self.WIDTH, xp_h))
            xp_ratio = min(1.0, self.xp / max(1, self.xp_to_next))
            pygame.draw.rect(surface, (62, 226, 186), (0, bar_h, int(self.WIDTH * xp_ratio), xp_h - 1))
            top_offset = bar_h + xp_h + 6

        # Barra de Vida do Boss ou Progresso da Onda
        if self.boss_alive:
            cfg = self.current_boss()
            hp_box = pygame.Rect(self.WIDTH // 2 - 225, top_offset, 450, 26)
            pygame.draw.rect(surface, (24, 16, 14), hp_box)
            ratio = max(0.0, self.boss_hp / max(1, self.boss_max_hp))
            rage = ratio <= 0.5
            fill_col = COL_RED if rage else cfg["accent"]
            pygame.draw.rect(surface, fill_col, (hp_box.left + 3, hp_box.top + 3, int((hp_box.width - 6) * ratio), hp_box.height - 6))
            pygame.draw.rect(surface, COL_GOLD if rage else COL_WOOD_LIGHT, hp_box, 2)
            rage_txt = " [FÚRIA!]" if rage else ""
            draw_text_outlined(
                surface, f"{cfg['name']}{rage_txt}   {self.boss_hp}/{self.boss_max_hp}", self.font_small, COL_WHITE, hp_box.center, center=True, offset=1
            )
        elif self.selected_mode == "INFINITE" or (self.selected_mode == "CAMPAIGN" and self.campaign_phase == "WAVES"):
            rem = self.wave_pending_spawns + len(self.minions)
            total_w = max(1, self.wave_total_spawns, rem)
            prog = max(0.0, min(1.0, (total_w - rem) / float(total_w)))
            wave_box = pygame.Rect(self.WIDTH // 2 - 190, top_offset, 380, 24)
            pygame.draw.rect(surface, (22, 16, 12), wave_box)
            fill_w = int((wave_box.width - 4) * prog)
            if fill_w > 0:
                pygame.draw.rect(surface, (46, 148, 58), (wave_box.left + 2, wave_box.top + 2, fill_w, wave_box.height - 4))
                pygame.draw.rect(surface, (92, 206, 98), (wave_box.left + 2, wave_box.top + 2, fill_w, 3))
            pygame.draw.rect(surface, COL_GREEN_LIGHT, wave_box, 2)
            tag_w = f"ONDA {self.campaign_wave}/{self.CAMPAIGN_WAVES_PER_STAGE}" if self.selected_mode == "CAMPAIGN" else f"ONDA {self.infinite_wave}"
            draw_text_outlined(
                surface, f"{tag_w}  •  RESTAM {rem} INIMIGOS", self.font_small, COL_CREAM, wave_box.center, center=True, offset=1
            )

        # Indicadores de power-ups ativos (esquerda)
        py_pill = top_offset + 2
        if self.is_roguelike_mode() and self.build.total_upgrades() > 0:
            up_pill = pygame.Rect(14, py_pill, 166, 26)
            pygame.draw.rect(surface, (34, 24, 44), up_pill)
            pygame.draw.rect(surface, COL_GOLD, up_pill, 2)
            draw_text_outlined(
                surface, f"NV.{self.xp_level} • {self.build.total_upgrades()} EVOLUÇÕES", self.font_small, COL_GOLD, up_pill.center, center=True, offset=1
            )
            py_pill += 32

        if self.has_shield:
            pill = pygame.Rect(14, py_pill, 166, 28)
            pygame.draw.rect(surface, (20, 48, 66), pill)
            pygame.draw.rect(surface, COL_CYAN, pill, 2)
            surface.blit(self.hud_shield_icon, (pill.left + 6, pill.top + 2))
            draw_text_outlined(surface, "ESCUDO ATIVO", self.font_small, COL_CYAN, (pill.left + 36, pill.top + 4), offset=1)
            py_pill += 34

        if self.speed_timer > 0:
            pill = pygame.Rect(14, py_pill, 166, 28)
            pygame.draw.rect(surface, (62, 42, 12), pill)
            ratio = self.speed_timer / self.speed_duration
            pygame.draw.rect(surface, (218, 146, 20), (pill.left + 2, pill.top + 2, int((pill.width - 4) * ratio), pill.height - 4))
            pygame.draw.rect(surface, COL_GOLD, pill, 2)
            surface.blit(self.hud_speed_icon, (pill.left + 6, pill.top + 2))
            draw_text_outlined(surface, f"TURBO {self.speed_timer:.1f}s", self.font_small, COL_WHITE, (pill.left + 36, pill.top + 4), offset=1)
            py_pill += 34

        if self.slow_timer > 0:
            pill = pygame.Rect(14, py_pill, 166, 28)
            pygame.draw.rect(surface, (42, 24, 66), pill)
            ratio = self.slow_timer / self.slow_duration
            pygame.draw.rect(surface, (132, 74, 204), (pill.left + 2, pill.top + 2, int((pill.width - 4) * ratio), pill.height - 4))
            pygame.draw.rect(surface, COL_PURPLE, pill, 2)
            surface.blit(self.hud_clock_icon, (pill.left + 6, pill.top + 3))
            draw_text_outlined(surface, f"LENTO {self.slow_timer:.1f}s", self.font_small, COL_WHITE, (pill.left + 36, pill.top + 4), offset=1)

        # Rodapé escuro semitransparente ancorando barras e teclas
        foot = pygame.Surface((self.WIDTH, 38), pygame.SRCALPHA)
        foot.fill((20, 14, 10, 178))
        surface.blit(foot, (0, self.HEIGHT - 38))
        pygame.draw.line(surface, COL_WOOD_MID, (0, self.HEIGHT - 38), (self.WIDTH, self.HEIGHT - 38), 2)

        # Barra de Dash (inferior esquerda)
        dash_box = pygame.Rect(16, self.HEIGHT - 30, 198, 22)
        pygame.draw.rect(surface, (26, 18, 14), dash_box)
        ready_ratio = 1.0 if self.dash_cooldown <= 0 else max(0.0, 1.0 - self.dash_cooldown / max(0.1, self.dash_max_cooldown))
        if self.dash_timer > 0:
            fill_col, dash_txt = COL_CYAN, "ESQUIVANDO!"
        elif ready_ratio >= 1.0:
            fill_col, dash_txt = COL_GREEN_LIGHT, "DASH PRONTO [SHIFT]"
        else:
            fill_col = COL_GOLD if self.speed_timer > 0 else COL_WOOD_LIGHT
            dash_txt = f"DASH {self.dash_cooldown:.1f}s"
        fill_dw = int((dash_box.width - 4) * ready_ratio)
        if fill_dw > 0:
            pygame.draw.rect(surface, fill_col, (dash_box.left + 2, dash_box.top + 2, fill_dw, dash_box.height - 4))
            hi = tuple(min(255, c + 38) for c in fill_col)
            pygame.draw.rect(surface, hi, (dash_box.left + 2, dash_box.top + 2, fill_dw, 4))
        pygame.draw.rect(surface, COL_OUTLINE, dash_box, 2)
        draw_text_outlined(surface, dash_txt, self.font_small, COL_WHITE, dash_box.center, center=True, offset=1)

        # Barra de Super Ataque (inferior direita)
        sup_box = pygame.Rect(self.WIDTH - 226, self.HEIGHT - 30, 210, 22)
        pygame.draw.rect(surface, (26, 18, 14), sup_box)
        sup_ratio = min(1.0, self.super_charge / self.super_max)
        sup_ready = sup_ratio >= 1.0
        pulse_col = (255, 232, 92) if (sup_ready and (pygame.time.get_ticks() // 220) % 2 == 0) else COL_GOLD
        sup_fill = pulse_col if sup_ready else (196, 128, 24)
        fill_sw = int((sup_box.width - 4) * sup_ratio)
        if fill_sw > 0:
            pygame.draw.rect(surface, sup_fill, (sup_box.left + 2, sup_box.top + 2, fill_sw, sup_box.height - 4))
            hi_s = tuple(min(255, c + 36) for c in sup_fill)
            pygame.draw.rect(surface, hi_s, (sup_box.left + 2, sup_box.top + 2, fill_sw, 4))
        pygame.draw.rect(surface, COL_GOLD if sup_ready else COL_OUTLINE, sup_box, 2)
        sup_txt = "SUPER PRONTO [E]!" if sup_ready else f"SUPER {int(sup_ratio * 100)}%"
        draw_text_outlined(surface, sup_txt, self.font_small, COL_WHITE, sup_box.center, center=True, offset=1)

        self._draw_keycap_hints(surface, self.WIDTH // 2, self.HEIGHT - 19)

    def _draw_keycap_hints(self, surface, center_x, cy):
        hints = [
            ("ESPAÇO", "Pular (x2)", False),
            ("S/↓", "Descer", False),
            ("Z / CLIQUE", "Atirar", False),
            ("T", "Auto ON" if self.auto_fire else "Auto", self.auto_fire),
            ("F11", "Tela Cheia", False),
        ]
        items = []
        total_w = 0
        gap = 16
        for idx, (key_txt, lbl_txt, active) in enumerate(hints):
            ks = self.font_key.render(key_txt, True, COL_GOLD if active else COL_CREAM)
            ls = self.font_small.render(lbl_txt, True, COL_GOLD if active else (218, 210, 194))
            cap_w = ks.get_width() + 12
            item_w = cap_w + 6 + ls.get_width()
            items.append((key_txt, lbl_txt, active, ks, ls, cap_w, item_w))
            total_w += item_w + (gap if idx < len(hints) - 1 else 0)

        x = center_x - total_w // 2
        for key_txt, lbl_txt, active, ks, ls, cap_w, item_w in items:
            cap_rect = pygame.Rect(x, cy - 10, cap_w, 20)
            pygame.draw.rect(surface, (48, 34, 24), cap_rect)
            pygame.draw.rect(surface, (82, 60, 42), (cap_rect.left + 1, cap_rect.top + 1, cap_rect.width - 2, 3))
            pygame.draw.rect(surface, COL_GOLD if active else COL_WOOD_LIGHT, cap_rect, 1)
            surface.blit(ks, (cap_rect.centerx - ks.get_width() // 2, cap_rect.centery - ks.get_height() // 2))
            draw_text_outlined(
                surface,
                lbl_txt,
                self.font_small,
                COL_GOLD if active else (228, 220, 206),
                (cap_rect.right + 6, cy - ls.get_height() // 2),
                offset=1,
            )
            x += item_w + gap

    # --- Menu Principal (HUB Animado + Seletor de Modos) ---
    def _menu_rects(self):
        return self.menu_scene.get_rects(has_save=self.save_summary is not None)

    def draw_menu(self):
        self.menu_scene.draw(
            self.screen,
            self.player_name,
            self.best_score,
            self.input_active,
            self.voice_listening,
            self.audio_enabled,
            self.menu_feedback,
            self.menu_feedback_timer,
            self.menu_fonts,
            selected_mode=self.selected_mode,
            is_fullscreen=self.is_fullscreen,
            animations_enabled=self.settings.get("animations_enabled", True),
            particles_enabled=self.settings.get("particles_enabled", True),
            save_info=self.save_summary,
            spoils_balance=self.meta.get("spoils", 0),
        )

    def _story_btn_rect(self):
        panel = pygame.Rect(self.WIDTH // 2 - 390, self.HEIGHT // 2 - 180, 780, 360)
        return panel, pygame.Rect(panel.centerx - 155, panel.bottom - 62, 310, 44)

    def draw_story_cutscene(self):
        self.screen.blit(self.stage_maps[self.stage_index], (0, 0))
        self.draw_stage_ambient(self.screen)
        draw_arena_platforms(self.screen, self.platforms, self.stage_index, self.GROUND_Y)
        hero_r = self.player_img_right.get_rect(midbottom=(150, self.GROUND_Y))
        self.screen.blit(self.player_img_right, hero_r)

        dim = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        dim.fill((10, 8, 14, 178))
        self.screen.blit(dim, (0, 0))

        panel, btn = self._story_btn_rect()
        mouse = self.get_virtual_mouse()
        draw_wooden_panel(self.screen, panel, bg_alpha=246, border_color=self.current_boss()["accent"])
        draw_text_outlined(self.screen, self.story_title, self.font_title, COL_GOLD, (panel.centerx, panel.top + 38), center=True)

        portrait_box = pygame.Rect(panel.left + 32, panel.top + 86, 152, 168)
        pygame.draw.rect(self.screen, (24, 16, 14), portrait_box)
        pygame.draw.rect(self.screen, self.current_boss()["accent"], portrait_box, 3)
        if self.story_speaker_sprite is not None:
            spr = self.story_speaker_sprite
            self.screen.blit(spr, spr.get_rect(center=(portrait_box.centerx, portrait_box.centery - 10)))
        draw_text_outlined(self.screen, self.story_boss_name, self.font_small, COL_GOLD, (portrait_box.centerx, portrait_box.bottom - 16), center=True, offset=1)

        tx = portrait_box.right + 26
        ty = panel.top + 92
        draw_text_outlined(self.screen, f"CENÁRIO: {self.story_map_name.upper()}", self.font_hud, COL_GREEN_LIGHT, (tx, ty), offset=1)
        ty += 34
        for line in self.story_lines[:4]:
            draw_text_outlined(self.screen, line, self.font_body, COL_CREAM, (tx, ty), offset=1)
            ty += 28

        obj_box = pygame.Rect(tx, panel.bottom - 118, panel.right - 32 - tx, 36)
        pygame.draw.rect(self.screen, (28, 20, 14), obj_box)
        pygame.draw.rect(self.screen, COL_WOOD_LIGHT, obj_box, 2)
        draw_text_outlined(
            self.screen,
            "OBJETIVO: Vença 5 ondas de inimigos e derrote o Chefe!",
            self.font_small,
            COL_GOLD,
            obj_box.center,
            center=True,
            offset=1,
        )

        draw_pixel_button(self.screen, btn, "INICIAR FASE  [ESPAÇO]", self.font_btn, hovered=btn.collidepoint(mouse), style="green")
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if btn.collidepoint(mouse) else pygame.SYSTEM_CURSOR_ARROW)

    def _draw_menu_backdrop_dimmed(self):
        self.screen.blit(self.menu_scene.backdrop, (0, 0))
        self.menu_scene._draw_sun_with_beams(self.screen)
        for c in self.menu_scene.far_clouds:
            draw_pixel_cloud(self.screen, c["x"], c["y"], c["scale"])
        self.menu_scene._draw_windmill_blades(self.screen)
        for c in self.menu_scene.near_clouds:
            draw_pixel_cloud(self.screen, c["x"], c["y"], c["scale"])
        self.menu_scene._draw_flowers_and_butterflies(self.screen)
        dim = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        dim.fill((14, 10, 8, 175))
        self.screen.blit(dim, (0, 0))

    # --- Modal: Como Jogar ---
    def draw_how_to_play(self):
        self._draw_menu_backdrop_dimmed()

        panel = pygame.Rect(self.WIDTH // 2 - 435, self.HEIGHT // 2 - 312, 870, 624)
        draw_wooden_panel(self.screen, panel, bg_alpha=244)
        draw_text_outlined(self.screen, "COMO JOGAR - ROGUELIKE DA HORTA", self.font_title, COL_GOLD, (self.WIDTH // 2, panel.top + 40), center=True)

        lx = panel.left + 32
        draw_text_outlined(self.screen, "CONTROLES & MODOS", self.font_h2, COL_GREEN_LIGHT, (lx, panel.top + 76))
        controles = [
            "A / D ou Setas       -> Mover personagem",
            "ESPAÇO / W / ↑       -> Pulo e Pulo Duplo!",
            "S ou Seta Baixo (↓)  -> Descer de plataforma",
            "Clique Esq / Z / J   -> Atirar (T: Auto-Tiro)",
            "E / C / Clique Dir   -> Super Chuva de Sementes!",
            "SHIFT ou X           -> Dash (chão e no ar!)",
            "1 / 2 / 3            -> Escolher carta Roguelike",
            "F11: Tela Cheia | ESC/P: Pausa | M: Som | F3: Hitbox",
        ]
        for i, line in enumerate(controles):
            draw_text_outlined(self.screen, line, self.font_small, COL_CREAM, (lx, panel.top + 108 + i * 23), offset=1)

        draw_text_outlined(self.screen, "OS 6 CHEFÕES (EM ORDEM):", self.font_hud, COL_GOLD, (lx, panel.top + 302), offset=1)
        for idx, cfg in enumerate(self.boss_configs):
            bx = lx + (idx % 3) * 134
            by = panel.top + 332 + (idx // 3) * 88
            box = pygame.Rect(bx, by, 126, 80)
            pygame.draw.rect(self.screen, (22, 16, 12), box)
            pygame.draw.rect(self.screen, cfg["accent"], box, 2)
            mini = crop_and_scale(cfg["frames"][0], 42)
            self.screen.blit(mini, mini.get_rect(center=(box.centerx, box.top + 28)))
            short_name = cfg["name"].split()[-1] if idx > 0 else "CENOURA"
            draw_text_outlined(self.screen, f"{idx + 1}. {short_name}", self.font_small, COL_CREAM, (box.centerx, box.bottom - 13), center=True, offset=1)

        rx = panel.left + 462
        draw_text_outlined(self.screen, "ITENS, PODERES & EVOLUÇÕES", self.font_h2, COL_GOLD, (rx, panel.top + 76))
        guide_items = [
            (self.xp_gem_img, "Cristais de XP", "Enchem a barra para escolher 1 de 3 cartas!", (72, 236, 198)),
            (self.collectible_sprites["tomato"], "Tomate da Horta", "+25 pts, Combo, XP e Super.", COL_RED_LIGHT),
            (crop_and_scale(self.collectible_sprites["golden"], 34), "Cenoura Dourada", "+50 pts, grande Combo e XP!", COL_GOLD),
            (self.collectible_sprites["heart"], "Coração", "Recupera +1 vida (até o máx).", (255, 130, 150)),
            (self.collectible_sprites["shield"], "Escudo Mágico", "Bloqueia o próximo impacto.", COL_CYAN),
            (self.collectible_sprites["speed"], "Raio Turbo", "+Velocidade e tiro rápido (7s)!", COL_GOLD),
            (self.collectible_sprites["clock"], "Relógio", "Câmera lenta por 5s!", COL_PURPLE),
        ]
        for i, (spr, title, desc, col) in enumerate(guide_items):
            iy = panel.top + 114 + i * 56
            box = pygame.Rect(rx, iy, 46, 46)
            pygame.draw.rect(self.screen, (20, 15, 12), box)
            pygame.draw.rect(self.screen, COL_WOOD_LIGHT, box, 2)
            self.screen.blit(spr, spr.get_rect(center=box.center))
            draw_text_outlined(self.screen, title, self.font_body, col, (rx + 56, iy + 1), offset=1)
            draw_text_outlined(self.screen, desc, self.font_small, COL_CREAM, (rx + 56, iy + 23), offset=1)

        back_btn = pygame.Rect(self.WIDTH // 2 - 120, panel.bottom - 60, 240, 44)
        mouse = self.get_virtual_mouse()
        draw_pixel_button(self.screen, back_btn, "VOLTAR AO MENU", self.font_btn, hovered=back_btn.collidepoint(mouse), style="green")
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if back_btn.collidepoint(mouse) else pygame.SYSTEM_CURSOR_ARROW)
        return back_btn

    # --- Modal: Ranking Top 8 ---
    def draw_ranking(self):
        self._draw_menu_backdrop_dimmed()

        panel = pygame.Rect(self.WIDTH // 2 - 390, self.HEIGHT // 2 - 296, 780, 592)
        draw_wooden_panel(self.screen, panel, bg_alpha=242)
        draw_text_outlined(self.screen, "RANKING - MELHORES PONTUAÇÕES", self.font_title, COL_GOLD, (self.WIDTH // 2, panel.top + 48), center=True)

        top = get_top_scores(limit=8)
        if not top:
            draw_text_outlined(self.screen, "Nenhuma pontuação registrada ainda!", self.font_h2, COL_CREAM, (self.WIDTH // 2, panel.centery), center=True)
        else:
            header_y = panel.top + 94
            draw_text_outlined(self.screen, "POS", self.font_hud, COL_MUTED, (panel.left + 38, header_y), offset=1)
            draw_text_outlined(self.screen, "JOGADOR / MODO", self.font_hud, COL_MUTED, (panel.left + 110, header_y), offset=1)
            draw_text_outlined(self.screen, "PONTOS", self.font_hud, COL_MUTED, (panel.left + 425, header_y), offset=1)
            draw_text_outlined(self.screen, "DATA / HORA", self.font_hud, COL_MUTED, (panel.left + 545, header_y), offset=1)
            pygame.draw.line(self.screen, COL_WOOD_LIGHT, (panel.left + 32, header_y + 28), (panel.right - 32, header_y + 28), 2)

            medal_colors = [COL_GOLD, (218, 224, 232), (222, 146, 82)]
            for idx, reg in enumerate(top):
                ry = header_y + 42 + idx * 46
                row_rect = pygame.Rect(panel.left + 32, ry - 4, panel.width - 64, 38)
                bg = (46, 34, 24) if idx % 2 == 0 else (34, 24, 18)
                pygame.draw.rect(self.screen, bg, row_rect)
                col = medal_colors[idx] if idx < 3 else COL_CREAM
                draw_text_outlined(self.screen, f"#{idx + 1}", self.font_hud, col, (panel.left + 44, ry + 4), offset=1)
                draw_text_outlined(self.screen, reg["nome"][:25], self.font_body, col, (panel.left + 110, ry + 4), offset=1)
                draw_text_outlined(self.screen, str(reg["pontuacao"]), self.font_hud, COL_GOLD if idx == 0 else COL_WHITE, (panel.left + 425, ry + 4), offset=1)
                draw_text_outlined(self.screen, reg["data_hora"], self.font_small, COL_MUTED, (panel.left + 545, ry + 7), offset=1)

        back_btn = pygame.Rect(self.WIDTH // 2 - 120, panel.bottom - 68, 240, 46)
        mouse = self.get_virtual_mouse()
        draw_pixel_button(self.screen, back_btn, "VOLTAR AO MENU", self.font_btn, hovered=back_btn.collidepoint(mouse), style="green")
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if back_btn.collidepoint(mouse) else pygame.SYSTEM_CURSOR_ARROW)
        return back_btn

    # --- Overlay de Pausa (mostra seu Build Roguelike ativo + Salvar!) ---
    def _pause_rects(self):
        panel = pygame.Rect(self.WIDTH // 2 - 230, self.HEIGHT // 2 - 252, 460, 504)
        return {
            "panel": panel,
            "resume": pygame.Rect(panel.centerx - 160, panel.top + 82, 320, 40),
            "save": pygame.Rect(panel.centerx - 160, panel.top + 130, 320, 40),
            "skins": pygame.Rect(panel.centerx - 160, panel.top + 178, 154, 40),
            "settings": pygame.Rect(panel.centerx + 6, panel.top + 178, 154, 40),
            "fullscreen": pygame.Rect(panel.centerx - 160, panel.top + 226, 320, 40),
            "restart": pygame.Rect(panel.centerx - 160, panel.top + 274, 320, 40),
            "menu": pygame.Rect(panel.centerx - 160, panel.top + 322, 320, 40),
        }

    def draw_pause(self):
        self.draw_gameplay(self.screen)
        dim = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        dim.fill((10, 8, 6, 165))
        self.screen.blit(dim, (0, 0))

        r = self._pause_rects()
        mouse = self.get_virtual_mouse()
        draw_wooden_panel(self.screen, r["panel"], bg_alpha=244)
        draw_text_outlined(self.screen, "JOGO PAUSADO", self.font_title, COL_GOLD, (r["panel"].centerx, r["panel"].top + 34), center=True)
        if self.pause_feedback_timer > 0 and self.pause_feedback:
            draw_text_outlined(self.screen, self.pause_feedback, self.font_small, COL_GREEN_LIGHT, (r["panel"].centerx, r["panel"].top + 62), center=True, offset=1)

        draw_pixel_button(self.screen, r["resume"], "CONTINUAR", self.font_btn, hovered=r["resume"].collidepoint(mouse), style="green")
        draw_pixel_button(self.screen, r["save"], "SALVAR JOGO", self.font_btn, hovered=r["save"].collidepoint(mouse), style="gold")
        draw_pixel_button(self.screen, r["skins"], "SKINS", self.font_btn, hovered=r["skins"].collidepoint(mouse), style="gold")
        draw_pixel_button(self.screen, r["settings"], "CONFIG", self.font_btn, hovered=r["settings"].collidepoint(mouse), style="wood")
        fs_txt = "MODO JANELA (F11)" if self.is_fullscreen else "TELA CHEIA (F11)"
        draw_pixel_button(self.screen, r["fullscreen"], fs_txt, self.font_btn, hovered=r["fullscreen"].collidepoint(mouse), style="cyan")
        draw_pixel_button(self.screen, r["restart"], "REINICIAR", self.font_btn, hovered=r["restart"].collidepoint(mouse), style="wood")
        draw_pixel_button(self.screen, r["menu"], "VOLTAR AO MENU", self.font_btn, hovered=r["menu"].collidepoint(mouse), style="red")

        # Exibe resumo do build + Fusões ativas + dica de próxima receita!
        if self.build.levels or self.build.evolutions:
            if self.build.evolutions:
                evo_names = "  •  ".join(EVOLUTION_BY_ID[e]["name"].upper() for e in sorted(self.build.evolutions)[:2])
                draw_text_outlined(self.screen, f"FUSÕES: {evo_names}", self.font_small, COL_GOLD, (r["panel"].centerx, r["panel"].top + 378), center=True, offset=1)
                base_y = r["panel"].top + 402
            else:
                draw_text_outlined(self.screen, "SEU BUILD ATIVO:", self.font_small, COL_GOLD, (r["panel"].centerx, r["panel"].top + 378), center=True, offset=1)
                base_y = r["panel"].top + 402
            tags = [
                f"{UPGRADE_BY_ID[u]['name']} {lv}/{UPGRADE_BY_ID[u]['max_level']}"
                for u, lv in list(self.build.levels.items())[:4]
            ]
            line1 = " • ".join(tags[:2])
            line2 = " • ".join(tags[2:4])
            if line1:
                draw_text_outlined(self.screen, line1, self.font_small, COL_CREAM, (r["panel"].centerx, base_y), center=True, offset=1)
            if line2:
                draw_text_outlined(self.screen, line2, self.font_small, COL_CREAM, (r["panel"].centerx, base_y + 20), center=True, offset=1)
            hints = self.build.near_evolution_hints()
            if hints:
                top_h = hints[0]
                h_txt = (
                    f"FUSÃO PRONTA: {top_h['evo']['name'].upper()}!"
                    if top_h["ready"]
                    else f"PRÓX. FUSÃO: {top_h['primary_txt']} + {top_h['partner_txt']}"
                )
                draw_text_outlined(
                    self.screen,
                    h_txt,
                    self.font_small,
                    COL_GREEN_LIGHT if top_h["ready"] else (238, 198, 122),
                    (r["panel"].centerx, r["panel"].top + 452),
                    center=True,
                    offset=1,
                )
        else:
            draw_text_outlined(
                self.screen,
                f"Modo: {self.MODE_LABELS[self.selected_mode]}",
                self.font_small,
                COL_MUTED,
                (r["panel"].centerx, r["panel"].top + 404),
                center=True,
                offset=1,
            )

        hover_any = any(r[k].collidepoint(mouse) for k in ("resume", "save", "skins", "settings", "fullscreen", "restart", "menu"))
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)

    # --- Tela de Game Over ---
    def _gameover_rects(self):
        panel = pygame.Rect(self.WIDTH // 2 - 350, 194, 700, 386)
        y_btn = 594
        return {
            "panel": panel,
            "restart": pygame.Rect(self.WIDTH // 2 - 350, y_btn, 212, 52),
            "meta_shop": pygame.Rect(self.WIDTH // 2 - 126, y_btn, 218, 52),
            "menu": pygame.Rect(self.WIDTH // 2 + 104, y_btn, 120, 52),
            "quit": pygame.Rect(self.WIDTH // 2 + 234, y_btn, 116, 52),
        }

    def draw_gameover(self):
        self.screen.blit(self.bg_die, (0, 0))
        r = self._gameover_rects()
        mouse = self.get_virtual_mouse()
        draw_wooden_panel(self.screen, r["panel"], bg_alpha=238)

        score_y = r["panel"].top + 34
        draw_text_outlined(self.screen, f"PONTUAÇÃO FINAL: {self.score}", self.font_title, COL_GOLD, (r["panel"].centerx, score_y), center=True)
        if self.is_new_record:
            draw_text_outlined(self.screen, ">> NOVO RECORDE DA HORTA! <<", self.font_small, COL_GREEN_LIGHT, (r["panel"].centerx, score_y + 28), center=True, offset=1)

        # Banner de Espólios ganhos na partida!
        sp_gained = int(self.last_run_spoils.get("total", 0))
        sp_total = int(self.meta.get("spoils", 0))
        sp_bar = pygame.Rect(r["panel"].left + 28, r["panel"].top + 74, r["panel"].width - 56, 30)
        pygame.draw.rect(self.screen, (42, 30, 16), sp_bar)
        pygame.draw.rect(self.screen, COL_GOLD, sp_bar, 2)
        draw_text_outlined(
            self.screen,
            f"ESPÓLIOS DA RUN: +{sp_gained}   |   SALDO TOTAL: {sp_total}  (Gaste em MELHORIAS!)",
            self.font_small,
            COL_GOLD,
            sp_bar.center,
            center=True,
            offset=1,
        )

        stats_y = r["panel"].top + 114
        progress_lbl = f"Onda: {self.infinite_wave}" if self.selected_mode == "INFINITE" else f"Fase: {self.stage_index + 1}/6"
        stats = [
            f"Modo: {self.MODE_LABELS[self.selected_mode]}",
            progress_lbl,
            f"Chefes: {self.bosses_defeated}",
            f"Evoluções: {self.build.total_upgrades()}",
        ]
        stat_w = (r["panel"].width - 56) // 4
        for i, st in enumerate(stats):
            box = pygame.Rect(r["panel"].left + 28 + i * stat_w + 4, stats_y, stat_w - 8, 34)
            pygame.draw.rect(self.screen, (20, 14, 10), box)
            pygame.draw.rect(self.screen, COL_WOOD_MID, box, 2)
            draw_text_outlined(self.screen, st, self.font_small, COL_CREAM, box.center, center=True, offset=1)

        self._draw_top5_table(r["panel"], stats_y + 46)

        draw_pixel_button(self.screen, r["restart"], "JOGAR DE NOVO", self.font_hud, hovered=r["restart"].collidepoint(mouse), style="green")
        draw_pixel_button(self.screen, r["meta_shop"], "MELHORIAS (+UP)", self.font_hud, hovered=r["meta_shop"].collidepoint(mouse), style="gold")
        draw_pixel_button(self.screen, r["menu"], "MENU", self.font_hud, hovered=r["menu"].collidepoint(mouse), style="wood")
        draw_pixel_button(self.screen, r["quit"], "SAIR", self.font_hud, hovered=r["quit"].collidepoint(mouse), style="red")

        hover_any = any(r[k].collidepoint(mouse) for k in ("restart", "meta_shop", "menu", "quit"))
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)

    # --- Tela de Vitória (Campanha / Arcade) ---
    def _victory_rects(self):
        panel = pygame.Rect(self.WIDTH // 2 - 350, 120, 700, 452)
        y_btn = 590
        return {
            "panel": panel,
            "loop": pygame.Rect(self.WIDTH // 2 - 350, y_btn, 212, 52),
            "meta_shop": pygame.Rect(self.WIDTH // 2 - 126, y_btn, 212, 52),
            "restart": pygame.Rect(self.WIDTH // 2 + 98, y_btn, 140, 52),
            "menu": pygame.Rect(self.WIDTH // 2 + 248, y_btn, 102, 52),
        }

    def draw_victory(self):
        self.screen.blit(self.stage_maps[5], (0, 0))
        self.draw_stage_ambient(self.screen)
        dim = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        dim.fill((12, 8, 22, 130))
        self.screen.blit(dim, (0, 0))

        draw_text_outlined(self.screen, ">> VITÓRIA! A HORTA ESTÁ SALVA! <<", self.font_title, COL_GOLD, (self.WIDTH // 2, 68), center=True)

        r = self._victory_rects()
        mouse = self.get_virtual_mouse()
        draw_wooden_panel(self.screen, r["panel"], bg_alpha=240, border_color=COL_GOLD)

        draw_text_outlined(
            self.screen,
            f"PARABÉNS, {self.player_name.upper()}!  PONTOS: {self.score}",
            self.font_h2,
            COL_GREEN_LIGHT,
            (r["panel"].centerx, r["panel"].top + 36),
            center=True,
        )
        draw_text_outlined(
            self.screen,
            f"6 Chefes vencidos (Loop {self.loop_num}) • {self.build.total_upgrades()} Evoluções!",
            self.font_body,
            COL_CREAM,
            (r["panel"].centerx, r["panel"].top + 68),
            center=True,
            offset=1,
        )

        # Banner de Espólios ganhos na vitória!
        sp_gained = int(self.last_run_spoils.get("total", 0))
        sp_total = int(self.meta.get("spoils", 0))
        sp_bar = pygame.Rect(r["panel"].left + 28, r["panel"].top + 92, r["panel"].width - 56, 30)
        pygame.draw.rect(self.screen, (42, 30, 16), sp_bar)
        pygame.draw.rect(self.screen, COL_GOLD, sp_bar, 2)
        draw_text_outlined(
            self.screen,
            f"ESPÓLIOS DA VITÓRIA: +{sp_gained}   |   SALDO TOTAL: {sp_total}",
            self.font_small,
            COL_GOLD,
            sp_bar.center,
            center=True,
            offset=1,
        )

        for idx, cfg in enumerate(self.boss_configs):
            mini = crop_and_scale(cfg["frames"][0], 38)
            mx = r["panel"].left + 76 + idx * 108
            self.screen.blit(mini, mini.get_rect(center=(mx, r["panel"].top + 150)))

        self._draw_top5_table(r["panel"], r["panel"].top + 186)

        draw_pixel_button(self.screen, r["loop"], f"LOOP {self.loop_num + 1}", self.font_hud, hovered=r["loop"].collidepoint(mouse), style="green")
        draw_pixel_button(self.screen, r["meta_shop"], "MELHORIAS (+UP)", self.font_hud, hovered=r["meta_shop"].collidepoint(mouse), style="gold")
        draw_pixel_button(self.screen, r["restart"], "REINICIAR", self.font_hud, hovered=r["restart"].collidepoint(mouse), style="wood")
        draw_pixel_button(self.screen, r["menu"], "MENU", self.font_hud, hovered=r["menu"].collidepoint(mouse), style="wood")

        hover_any = any(r[k].collidepoint(mouse) for k in ("loop", "meta_shop", "restart", "menu"))
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)

    def _draw_top5_table(self, panel, title_y):
        draw_text_outlined(self.screen, "TOP 5 RECORDES", self.font_hud, COL_GOLD, (panel.centerx, title_y), center=True, offset=1)
        top5 = get_top_scores(limit=5)
        for idx, reg in enumerate(top5):
            ry = title_y + 22 + idx * 36
            is_this_run = reg["data_hora"] == self.last_saved_tag
            row = pygame.Rect(panel.left + 28, ry, panel.width - 56, 30)
            pygame.draw.rect(self.screen, (66, 48, 22) if is_this_run else (34, 24, 18), row)
            if is_this_run:
                pygame.draw.rect(self.screen, COL_GOLD, row, 2)
            col = COL_GOLD if is_this_run else COL_CREAM
            draw_text_outlined(self.screen, f"#{idx + 1}  {reg['nome'][:22]}", self.font_small, col, (row.left + 10, row.top + 5), offset=1)
            draw_text_outlined(self.screen, f"{reg['pontuacao']} pts", self.font_hud, COL_GOLD if idx == 0 or is_this_run else COL_WHITE, (row.left + 325, row.top + 4), offset=1)
            draw_text_outlined(self.screen, reg["data_hora"], self.font_small, COL_MUTED, (row.right - 175, row.top + 5), offset=1)

    # --- Loop Principal ---
    def run(self):
        while True:
            dt = min(self.clock.tick(60) / 1000.0, 0.05)

            if self.menu_feedback_timer > 0:
                self.menu_feedback_timer = max(0.0, self.menu_feedback_timer - dt)
            if self.pause_feedback_timer > 0:
                self.pause_feedback_timer = max(0.0, self.pause_feedback_timer - dt)

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif evento.type == pygame.VIDEORESIZE:
                    if not self.is_fullscreen:
                        self.windowed_size = (max(640, evento.w), max(360, evento.h))
                        self.display = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
                        self._update_viewport()
                    continue
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_F11 or (
                        evento.key == pygame.K_RETURN and (evento.mod & pygame.KMOD_ALT)
                    ):
                        self.toggle_fullscreen()
                        continue

                if self.state == "MENU":
                    self._handle_menu_event(evento)
                elif self.state in ("HOW_TO_PLAY", "RANKING"):
                    self._handle_modal_event(evento)
                elif self.state == "SETTINGS":
                    self._handle_settings_event(evento)
                elif self.state == "SKINS":
                    self._handle_skins_event(evento)
                elif self.state == "META_SHOP":
                    self._handle_meta_shop_event(evento)
                elif self.state == "STORY_CUTSCENE":
                    self._handle_story_event(evento)
                elif self.state == "PLAYING":
                    self._handle_playing_event(evento)
                elif self.state == "UPGRADE_DRAFT":
                    self._handle_draft_event(evento)
                elif self.state == "PAUSED":
                    self._handle_pause_event(evento)
                elif self.state == "GAME_OVER":
                    self._handle_gameover_event(evento)
                elif self.state == "VICTORY":
                    self._handle_victory_event(evento)

            vmouse = self.get_virtual_mouse()
            anim_on = self.settings.get("animations_enabled", True)
            has_save = self.save_summary is not None
            if self.state == "MENU":
                self.menu_scene.update(dt, vmouse, self.sfx, animations_enabled=anim_on, has_save=has_save)
                self.draw_menu()
            elif self.state == "HOW_TO_PLAY":
                self.menu_scene.update(dt, (-100, -100), animations_enabled=anim_on, has_save=has_save)
                self.draw_how_to_play()
            elif self.state == "RANKING":
                self.menu_scene.update(dt, (-100, -100), animations_enabled=anim_on, has_save=has_save)
                self.draw_ranking()
            elif self.state == "SETTINGS":
                if self.settings_return_state == "PAUSED":
                    self.draw_gameplay(self.screen)
                else:
                    self.menu_scene.update(dt, (-100, -100), animations_enabled=anim_on, has_save=has_save)
                    self._draw_menu_backdrop_dimmed()
                self.settings_ui.draw(self.screen, self.settings_draft, self.menu_fonts, mouse_pos=vmouse)
            elif self.state == "SKINS":
                self.skins_ui.update(dt)
                if self.skins_return_state == "PAUSED":
                    self.draw_gameplay(self.screen)
                elif self.skins_return_state == "GAME_OVER":
                    self.screen.blit(self.bg_die, (0, 0))
                elif self.skins_return_state == "VICTORY":
                    self.screen.blit(self.stage_maps[5], (0, 0))
                else:
                    self.menu_scene.update(dt, (-100, -100), animations_enabled=anim_on, has_save=has_save)
                    self._draw_menu_backdrop_dimmed()
                self.skins_ui.draw(
                    self.screen,
                    self.menu_fonts,
                    self.meta,
                    mouse_pos=vmouse,
                    animations_enabled=anim_on,
                    allow_shop_jump=(self.skins_return_state != "PAUSED"),
                )
            elif self.state == "META_SHOP":
                self.meta_shop_ui.update(dt)
                if self.meta_shop_return_state == "GAME_OVER":
                    self.screen.blit(self.bg_die, (0, 0))
                elif self.meta_shop_return_state == "VICTORY":
                    self.screen.blit(self.stage_maps[5], (0, 0))
                else:
                    self.menu_scene.update(dt, (-100, -100), animations_enabled=anim_on, has_save=has_save)
                    self._draw_menu_backdrop_dimmed()
                self.meta_shop_ui.draw(self.screen, self.menu_fonts, self.meta, mouse_pos=vmouse)
            elif self.state == "STORY_CUTSCENE":
                self.update_ambient(dt)
                self.draw_story_cutscene()
            elif self.state == "PLAYING":
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                self.update_playing(dt)
                if self.state == "PLAYING":
                    self.draw_gameplay(self.screen)
            elif self.state == "UPGRADE_DRAFT":
                self.draft_ui.update(dt, self.draft_choices, vmouse)
                self.draw_gameplay(self.screen)
                self.draft_ui.draw(
                    self.screen,
                    self.draft_choices,
                    self.build,
                    self.draft_title,
                    self.draft_subtitle,
                    self.draft_rerolls,
                    self.menu_fonts,
                    mouse_pos=vmouse,
                    animations_enabled=anim_on,
                )
            elif self.state == "PAUSED":
                self.draw_pause()
            elif self.state == "GAME_OVER":
                self.draw_gameover()
            elif self.state == "VICTORY":
                self.update_ambient(dt)
                self.draw_victory()

            self._present_frame()

    def _handle_menu_event(self, evento):
        r = self._menu_rects()
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            self.input_active = r["input"].collidepoint(pos)
            if r["fullscreen"].collidepoint(pos):
                self.sfx.play("click")
                self.toggle_fullscreen()
            elif r["mode_campaign"].collidepoint(pos):
                self.selected_mode = "CAMPAIGN"
                self.sfx.play("click")
            elif r["mode_infinite"].collidepoint(pos):
                self.selected_mode = "INFINITE"
                self.sfx.play("click")
            elif r["mode_arcade"].collidepoint(pos):
                self.selected_mode = "ARCADE"
                self.sfx.play("click")
            elif r["voice"].collidepoint(pos) and not self.voice_listening:
                self.sfx.play("click")
                self.start_voice_input()
            elif r["continue_save"].width > 0 and r["continue_save"].collidepoint(pos):
                self.sfx.play("click")
                self.continue_saved_game()
            elif r["play"].collidepoint(pos):
                self.sfx.play("click")
                self.start_new_game()
            elif r["rank"].collidepoint(pos):
                self.sfx.play("click")
                self.state = "RANKING"
            elif r["help"].collidepoint(pos):
                self.sfx.play("click")
                self.state = "HOW_TO_PLAY"
            elif r["settings"].collidepoint(pos):
                self.sfx.play("click")
                self.open_settings("MENU")
            elif r["meta_shop"].collidepoint(pos):
                self.sfx.play("click")
                self.open_meta_shop("MENU")
            elif r["skins"].collidepoint(pos) or r["hero_skin"].collidepoint(pos):
                self.sfx.play("click")
                self.open_skins("MENU")
            elif r["quit"].collidepoint(pos):
                pygame.quit()
                sys.exit()
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_RETURN:
                self.start_new_game()
            elif evento.key == pygame.K_BACKSPACE:
                self.input_active = True
                self.player_name = self.player_name[:-1]
            elif evento.key == pygame.K_ESCAPE:
                self.input_active = False
            elif evento.key == pygame.K_m and not self.input_active:
                self.toggle_audio()
                self.sfx.play("click")
            elif evento.unicode and evento.unicode.isprintable():
                if self.input_active or evento.unicode.isalnum() or evento.unicode in " _-":
                    self.input_active = True
                    if len(self.player_name) < 16:
                        self.player_name += evento.unicode

    def _handle_modal_event(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
            self.sfx.play("click")
            self.state = "MENU"
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            back_btn = pygame.Rect(self.WIDTH // 2 - 120, self.HEIGHT // 2 + 216, 240, 62)
            if back_btn.collidepoint(pos):
                self.sfx.play("click")
                self.state = "MENU"

    def _handle_draft_event(self, evento):
        rects = self.draft_ui.get_card_rects(len(self.draft_choices))
        rr = self.draft_ui.get_reroll_rect()
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            for i, rect in enumerate(rects):
                if rect.collidepoint(pos):
                    self._select_upgrade(i)
                    return
            if self.draft_rerolls > 0 and rr.collidepoint(pos):
                self.draft_rerolls -= 1
                self.draft_choices = self.build.roll_choices(3, rare_luck_mult=get_meta_bonuses(self.meta)["rare_luck_mult"])
                self.sfx.play("click")
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_1 and len(self.draft_choices) >= 1:
                self._select_upgrade(0)
            elif evento.key == pygame.K_2 and len(self.draft_choices) >= 2:
                self._select_upgrade(1)
            elif evento.key == pygame.K_3 and len(self.draft_choices) >= 3:
                self._select_upgrade(2)
            elif evento.key == pygame.K_r and self.draft_rerolls > 0:
                self.draft_rerolls -= 1
                self.draft_choices = self.build.roll_choices(3, rare_luck_mult=get_meta_bonuses(self.meta)["rare_luck_mult"])
                self.sfx.play("click")

    def _handle_playing_event(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                self._trigger_jump()
            elif evento.key in (pygame.K_s, pygame.K_DOWN):
                self._trigger_drop_through()
            elif evento.key == pygame.K_t:
                self.auto_fire = not self.auto_fire
                self.sfx.play("click")
                msg = "AUTO-TIRO LIGADO!" if self.auto_fire else "AUTO-TIRO DESLIGADO"
                self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, msg, COL_GOLD, self.font_hud))
            elif evento.key in (pygame.K_ESCAPE, pygame.K_p):
                self.state = "PAUSED"
                if self.music_loaded:
                    pygame.mixer.music.pause()
                self.sfx.play("click")
            elif evento.key == pygame.K_m:
                self.toggle_audio()
            elif evento.key == pygame.K_F3:
                self.show_hitboxes = not self.show_hitboxes
        elif evento.type == pygame.KEYUP:
            if evento.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP) and self.player_vy < -180.0:
                self.player_vy *= 0.52

    def _handle_settings_event(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                self.sfx.play("click")
                self.state = self.settings_return_state
            elif evento.key == pygame.K_RETURN:
                self.sfx.play("draft")
                self._save_and_apply_settings()
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            action = self.settings_ui.handle_click(pos, self.settings_draft, self.sfx)
            if action == "save":
                self._save_and_apply_settings()
            elif action == "cancel":
                self.state = self.settings_return_state

    def _handle_skins_event(self, evento):
        vpos = self.to_virtual_pos(evento.pos) if evento.type == pygame.MOUSEBUTTONDOWN else None
        allow_shop = self.skins_return_state != "PAUSED"
        action, sid = self.skins_ui.handle_event(
            evento,
            self.meta,
            virtual_pos=vpos,
            sfx=self.sfx,
            allow_shop_jump=allow_shop,
        )
        if action == "unlock" and sid:
            ok, msg = unlock_skin(self.meta, sid)
            if ok:
                self.meta = save_meta_progress(self.meta)
                info = self.apply_player_skin(sid, persist=True)
                self.skins_ui.equipped_id = info["id"]
                self.skins_ui.set_feedback(f"'{info['name']}' desbloqueada e equipada!", COL_GREEN_LIGHT, 2.8)
            else:
                self.skins_ui.set_feedback(msg, COL_RED_LIGHT, 2.4)
        elif action == "equip" and sid:
            info = self.apply_player_skin(sid, persist=True)
            if self.skins_return_state == "MENU":
                self.menu_feedback = f"Skin '{info['name']}' equipada!"
                self.menu_feedback_timer = 2.6
            elif self.skins_return_state == "PAUSED":
                self.pause_feedback = f"Skin '{info['name']}' equipada!"
                self.pause_feedback_timer = 2.4
            self.state = self.skins_return_state
        elif action == "open_shop" and allow_shop:
            self.open_meta_shop(return_state=self.skins_return_state)
        elif action == "close":
            self.state = self.skins_return_state

    def _handle_meta_shop_event(self, evento):
        vpos = self.to_virtual_pos(evento.pos) if evento.type == pygame.MOUSEBUTTONDOWN else None
        action, uid = self.meta_shop_ui.handle_event(evento, self.meta, virtual_pos=vpos, sfx=self.sfx)
        if action == "buy" and uid:
            ok, msg = buy_meta_upgrade(self.meta, uid)
            if ok:
                self.meta = save_meta_progress(self.meta)
                self.meta_shop_ui.set_feedback(f"Melhoria adquirida: {msg}", COL_GREEN_LIGHT, 2.6)
            else:
                self.meta_shop_ui.set_feedback(msg, COL_RED_LIGHT, 2.4)
        elif action == "open_skins":
            self.open_skins(return_state=self.meta_shop_return_state)
        elif action == "close":
            self.state = self.meta_shop_return_state

    def _handle_story_event(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
            self.sfx.play("level_up")
            self.state = "PLAYING"
            cfg = self.current_boss()
            self.voice.say(f"{cfg['map_name']}! Onda 1 de {self.CAMPAIGN_WAVES_PER_STAGE}!")
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            panel, _btn = self._story_btn_rect()
            if panel.collidepoint(pos):
                self.sfx.play("level_up")
                self.state = "PLAYING"
                cfg = self.current_boss()
                self.voice.say(f"{cfg['map_name']}! Onda 1 de {self.CAMPAIGN_WAVES_PER_STAGE}!")

    def _handle_pause_event(self, evento):
        r = self._pause_rects()
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_ESCAPE, pygame.K_p):
                self.state = "PLAYING"
                if self._should_play_music():
                    pygame.mixer.music.unpause()
                self.sfx.play("click")
            elif evento.key == pygame.K_m:
                self.toggle_audio()
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            if r["resume"].collidepoint(pos):
                self.state = "PLAYING"
                if self._should_play_music():
                    pygame.mixer.music.unpause()
                self.sfx.play("click")
            elif r["save"].collidepoint(pos):
                self.save_current_game()
            elif r["restart"].collidepoint(pos):
                self.sfx.play("click")
                self.start_new_game()
            elif r["skins"].collidepoint(pos):
                self.sfx.play("click")
                self.open_skins("PAUSED")
            elif r["settings"].collidepoint(pos):
                self.sfx.play("click")
                self.open_settings("PAUSED")
            elif r["fullscreen"].collidepoint(pos):
                self.sfx.play("click")
                self.toggle_fullscreen()
            elif r["menu"].collidepoint(pos):
                self.sfx.play("click")
                self._go_to_menu()

    def _handle_gameover_event(self, evento):
        r = self._gameover_rects()
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_RETURN:
                self.sfx.play("click")
                self.start_new_game()
            elif evento.key == pygame.K_ESCAPE:
                self.sfx.play("click")
                self._go_to_menu()
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            if r["restart"].collidepoint(pos):
                self.sfx.play("click")
                self.start_new_game()
            elif r["meta_shop"].collidepoint(pos):
                self.sfx.play("click")
                self.open_meta_shop("GAME_OVER", run_spoils=self.last_run_spoils.get("total", 0))
            elif r["menu"].collidepoint(pos):
                self.sfx.play("click")
                self._go_to_menu()
            elif r["quit"].collidepoint(pos):
                pygame.quit()
                sys.exit()

    def _handle_victory_event(self, evento):
        r = self._victory_rects()
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_RETURN:
                self.sfx.play("click")
                self.start_new_game(continue_loop=True)
            elif evento.key == pygame.K_ESCAPE:
                self.sfx.play("click")
                self._go_to_menu()
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            if r["loop"].collidepoint(pos):
                self.sfx.play("click")
                self.start_new_game(continue_loop=True)
            elif r["meta_shop"].collidepoint(pos):
                self.sfx.play("click")
                self.open_meta_shop("VICTORY", run_spoils=self.last_run_spoils.get("total", 0))
            elif r["restart"].collidepoint(pos):
                self.sfx.play("click")
                self.start_new_game(continue_loop=False)
            elif r["menu"].collidepoint(pos):
                self.sfx.play("click")
                self._go_to_menu()


if __name__ == "__main__":
    game = AtaqueAHortaGame()
    game.run()
