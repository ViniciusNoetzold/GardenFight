from collections import deque
import ctypes
import datetime
import math
import os
import queue
import random
import sys
import threading

# Ativa DPI awareness no Windows para evitar tela cheia embaçada em escalas 125%/150%
if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

import pygame
import danger_cues
import k7_training
try:
    import pyttsx3
except Exception:
    pyttsx3 = None

from story_menu import StoryMenu
from garden_quest import Quest, MINI_WAVES, available, award
from quest_art import make_cast, KINDS, paint_arena
import revolt
import village
from bosses import _make_white_flash
from campaign_map import CampaignMap, WAVES, phase_label, phase_number
from dialogue_voice import DialogueVoice
import dialogue_stage
import biomes
import enemy_life
import hero_motion
from campaign_path import CampaignPath, DESTINATIONS
import arena_collision
import movement
import living_garden
import wind_records
from campaign_music import CampaignMusic
import campaign_cinema as cinema
import harvest_weather
import world_trophies
from boss_duel import Duel
import phase_stars as stars
import match_hud
import herbarium
import orchard
import orchard_art
from campaign_fx import Register, draw_defeat, draw_pose, draw_stall, merchant_config
from story_data import SCENES, FURY
from ambient_life import StageAmbientLife
from ground_enemies import GROUND_ENEMY_SPECS, HazardZone, make_ground_enemy_sprites
from shrine_ui import ShrineEventUI, roll_shrine_offers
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
    make_chest_sprite,
    make_empty_heart_sprite,
    make_golden_carrot_sprite,
    make_heart_sprite,
    make_shield_sprite,
    make_speed_sprite,
    make_tomato_sprite,
)
from upgrades import (
    ALL_CARDS_BY_ID,
    EVOLUTION_BY_ID,
    RARITY_STYLES,
    UPGRADE_BY_ID,
    PlayerBuild,
    UpgradeDraftUI,
)
from settings_ui import (
    DEFAULT_SETTINGS,
    INFINITE_MAP_LABELS,
    INFINITE_MAP_MODES,
    SettingsUI,
    get_clipboard_text,
    load_settings,
    save_settings,
)
from save_system import clear_save_game, load_game_state, save_game_state
from player_sprites import get_skin_info, load_player_animations, make_skin_projectile_sprites, make_skin_weapon_sprite
from skins_ui import SkinsUI, draw_crosshair_style
from meta_progression import (
    MASTER_UNLOCK_CODE,
    add_meta_stat,
    add_play_time,
    buy_meta_upgrade,
    calculate_run_spoils,
    check_and_unlock_easter_egg_skin,
    get_meta_bonuses,
    grant_instant_spoils,
    infinite_wave_enemy_count,
    infinite_wave_max_concurrent,
    infinite_wave_sector,
    is_infinite_boss_wave,
    is_secret_skin,
    is_skin_unlocked,
    load_meta_progress,
    next_infinite_boss_wave,
    record_bestiary_kill,
    record_daily_run,
    record_evolution_discovered,
    record_skin_best_wave,
    save_meta_progress,
    unlock_everything_master,
    unlock_skin,
)
from meta_shop_ui import MetaShopUI
from chest_ui import ArenaChest, ChestRouletteUI
from encyclopedia_ui import EncyclopediaUI
from attacks import ScytheBoomerang, SporeCloud, VineWhipSlash
from events_hazards import (
    EVENT_DEFS,
    DynamicEventManager,
    StealthMole,
    load_special_enemy_sprites,
)
from garden_beds import (
    CactusSpine,
    GardenDrop,
    PLANT_DEFS,
    PLANT_ORDER,
    load_garden_sprites,
    make_garden_beds,
)
from replay_systems import (
    ACHIEVEMENT_DEFS,
    PLAGUE_BY_ID,
    RELIC_BY_ID,
    RunPrepUI,
    compute_plague_summary,
    evaluate_achievements,
    get_daily_challenge,
)
from gamepad_support import GamepadManager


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


# --- Assistente de voz desativado (removido a pedido do usuário) ---
class VoiceAnnouncer:
    def __init__(self):
        self.enabled = False

    def say(self, text):
        return


# --- Efeitos Visuais: Partículas, Raios, Explosões, Rastros, Textos ---
class Particle:
    def __init__(self, x, y, vx, vy, color, size, life, gravity=0.22, shape="rect", sway=0.0, phase=0.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.gravity = gravity
        self.shape = shape
        self.sway = sway
        self.phase = phase

    def update(self, dt):
        step = dt * 60.0
        if self.shape == "leaf":
            self.phase += dt * 9.5
            self.x += (self.vx + math.sin(self.phase) * self.sway) * step
        else:
            self.x += self.vx * step
        self.y += self.vy * step
        self.vy += self.gravity * step
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        ratio = max(0.0, self.life / self.max_life)
        sz = max(2, int(self.size * (0.4 + 0.6 * ratio)))
        if self.shape == "leaf":
            tilt = int(round(math.sin(self.phase) * 2.0))
            ix, iy = int(self.x), int(self.y)
            r1 = pygame.Rect(ix - sz // 2, iy - 2 + tilt, sz + 2, max(3, sz // 2 + 1))
            r2 = pygame.Rect(ix - sz // 4 + 2, iy - tilt, max(3, sz // 2 + 1), max(3, sz // 2))
            pygame.draw.rect(surface, COL_OUTLINE, r1.inflate(2, 2))
            pygame.draw.rect(surface, self.color, r1)
            pygame.draw.rect(surface, self.color, r2)
            return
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
    def __init__(self, x, y, text, color, font, life=1.0, vy=-55, vx=0.0, pop_scale=1.0):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.font = font
        self.life = life
        self.max_life = life
        self.vy = vy
        self.vx = vx
        self.pop_scale = float(pop_scale)

    def update(self, dt):
        self.x += self.vx * dt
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
        if self.pop_scale > 1.02:
            age = max(0.0, self.max_life - self.life)
            if age < 0.14:
                cur_s = self.pop_scale - (self.pop_scale - 1.0) * (age / 0.14)
                nw = max(4, int(round(w * cur_s)))
                nh = max(4, int(round(h * cur_s)))
                temp = pygame.transform.scale(temp, (nw, nh))
                w, h = nw, nh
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
        boomerang=False,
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
        self.boomerang = bool(boomerang)
        self.returning = False
        self.angle = 0.0
        self.hit_ids = set()  # evita acertar o mesmo alvo várias vezes no mesmo frame
        self.age = 0.0

    def update(self, dt, width, homing_strength=0.0, target_pos=None, return_pos=None, ground_y=996):
        self.age += dt
        if self.spin_speed:
            self.angle = (self.angle + self.spin_speed * dt) % 360.0
        if self.boomerang:
            if not self.returning and self.age >= 0.42:
                self.returning = True
                self.hit_ids.clear()  # permite acertar de novo na volta!
            if self.returning and return_pos is not None:
                rx, ry = return_pos
                dx, dy = rx - self.x, ry - self.y
                dist = math.hypot(dx, dy)
                if dist > 6.0:
                    spd = max(13.5, math.hypot(self.vx, self.vy))
                    desired_vx = (dx / dist) * spd
                    desired_vy = (dy / dist) * spd
                    blend = min(1.0, 9.5 * dt)
                    self.vx += (desired_vx - self.vx) * blend
                    self.vy += (desired_vy - self.vy) * blend
            elif not self.returning:
                # Desacelera na direção do lançamento antes de voltar!
                self.vx *= max(0.0, 1.0 - 1.5 * dt)
                self.vy *= max(0.0, 1.0 - 1.5 * dt)
        elif homing_strength > 0 and target_pos is not None:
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

        # Ricochete nas laterais, teto e chão (com redirecionamento imediato se tiver Prisma Teleguiado!)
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
            elif self.y > ground_y - 12 and self.vy > 0:
                self.y = ground_y - 12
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
        is_elite=False,
        elite_mod=None,
        elite_split_child=False,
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
        self.is_elite = bool(is_elite)
        self.elite_mod = elite_mod
        self.elite_split_child = bool(elite_split_child)
        self.species = self.wing_frame = None
        self.age = self.hurt = self.after_shot = 0.
        self.bloom_left = None
        self.bloom_used = False

        if archetype == "tank":
            self.target_y = float(random.randint(155, 255))
        elif archetype == "diver":
            self.target_y = float(random.randint(130, 210))
        else:
            self.target_y = float(random.randint(130, 315))

        self.hp = hp
        self.max_hp = hp
        self.base_speed = float(speed)
        self.vx = random.choice([-1, 1]) * speed
        self.phase = random.uniform(0, 6.28)
        self.fire_timer = random.uniform(0.9, max(1.1, fire_interval))
        self.fire_interval = fire_interval
        self.hit_flash = 0.0
        self.slow_timer = 0.0
        self.heal_timer = random.uniform(2.6, 3.8)

        # Mecânica de mergulho ('diver') e perseguição corpo-a-corpo com bote ('chaser')
        self.dive_cooldown = random.uniform(2.6, 4.4)
        self.telegraph_timer = 0.0
        self.diving = False
        self.dive_vx = 0.0
        self.dive_vy = 0.0
        self.melee_cd = 0.0
        self.lunge_cd = random.uniform(1.0, 2.0)
        self.lunge_telegraph = 0.0
        self.lunge_timer = 0.0
        self.lunge_vx = 0.0
        self.lunge_vy = 0.0
        self.vy = 0.0
        self.facing_right = True
        self.roll_angle = 0.0
        self.acid_timer = random.uniform(1.6, 2.6)
        self.detonate_ready = False

    def is_ground_melee(self):
        return self.archetype in ("chaser", "acid_slug", "hopper", "boom_ant", "pill_bug")

    def update(self, dt, width, slow_factor, player_x=None, player_y=None, ground_y=674):
        self.age += dt
        self.hurt = max(0.,self.hurt-dt)
        self.after_shot = max(0.,self.after_shot-dt*slow_factor)
        if self.slow_timer > 0:
            self.slow_timer = max(0.0, self.slow_timer - dt)
        if self.melee_cd > 0:
            self.melee_cd = max(0.0, self.melee_cd - dt)
        frost_mult = 0.65 if self.slow_timer > 0 else 1.0
        step_dt = dt * slow_factor * frost_mult
        self.phase += step_dt * (7.2 if self.is_ground_melee() else (6.4 if self.archetype == "zigzag" else 4.2))
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        if self.is_ground_melee():
            tx = player_x if player_x is not None else width * 0.5
            ty = (player_y - 34.0) if player_y is not None else (ground_y - 34.0)
            dx = tx - self.x
            dy = ty - self.y
            dist = max(1.0, math.hypot(dx, dy))
            chase_spd = max(130.0, min(285.0, self.base_speed * 1.12))
            self.facing_right = dx >= 0
            self.fire_timer = 999.0

            if self.archetype == "acid_slug":
                # Lesma Ácida: rasteja no chão/blocos deixando poças de ácido atrás de si!
                self.x += (1.0 if dx >= 0 else -1.0) * chase_spd * 0.68 * step_dt
                self.y += (ground_y - 22.0 - self.y) * min(1.0, 10.0 * step_dt)
                self.acid_timer -= step_dt
            elif self.archetype == "hopper":
                # Gafanhoto Saltador: pula em arcos altos até os fardos de feno atrás do jogador!
                if self.lunge_cd > 0:
                    self.lunge_cd = max(0.0, self.lunge_cd - step_dt)
                if self.lunge_telegraph > 0:
                    self.lunge_telegraph = max(0.0, self.lunge_telegraph - step_dt)
                    if self.lunge_telegraph <= 0:
                        self.vy = -760.0
                        self.lunge_vx = max(-380.0, min(380.0, dx * 1.35))
                        self.lunge_cd = 1.65
                elif self.y < ground_y - 24.0 or self.vy < 0:
                    self.vy += 1650.0 * step_dt
                    self.x += self.lunge_vx * step_dt
                    self.y += self.vy * step_dt
                    if self.y >= ground_y - 22.0 and self.vy > 0:
                        self.y = float(ground_y - 22.0)
                        self.vy = 0.0
                else:
                    self.y = float(ground_y - 22.0)
                    if self.lunge_cd <= 0:
                        self.lunge_telegraph = 0.34
            elif self.archetype == "boom_ant":
                # Formiga Explosiva: corre até o jogador, pisca o pavio (!) e detona em área!
                if self.lunge_telegraph > 0:
                    self.lunge_telegraph = max(0.0, self.lunge_telegraph - step_dt)
                    if self.lunge_telegraph <= 0:
                        self.detonate_ready = True
                else:
                    self.x += (1.0 if dx >= 0 else -1.0) * chase_spd * 1.18 * step_dt
                    self.y += (ground_y - 20.0 - self.y) * min(1.0, 12.0 * step_dt)
                    if dist < 125.0:
                        self.lunge_telegraph = 0.45
            elif self.archetype == "pill_bug":
                # Tatu-Bola: carrega giro e rola em alta velocidade pelo chão quicando nas bordas!
                if self.lunge_cd > 0:
                    self.lunge_cd = max(0.0, self.lunge_cd - step_dt)
                if self.lunge_telegraph > 0:
                    self.lunge_telegraph = max(0.0, self.lunge_telegraph - step_dt)
                    self.roll_angle = (self.roll_angle + 900.0 * step_dt) % 360.0
                    if self.lunge_telegraph <= 0:
                        self.lunge_timer = 1.15
                        self.lunge_vx = (1.0 if dx >= 0 else -1.0) * max(360.0, chase_spd * 1.75)
                        self.lunge_cd = 1.8
                elif self.lunge_timer > 0:
                    self.lunge_timer = max(0.0, self.lunge_timer - step_dt)
                    self.x += self.lunge_vx * step_dt
                    self.roll_angle = (self.roll_angle - (1 if self.lunge_vx >= 0 else -1) * 720.0 * step_dt) % 360.0
                    if self.x <= 42.0:
                        self.lunge_vx = abs(self.lunge_vx)
                    elif self.x >= width - 42.0:
                        self.lunge_vx = -abs(self.lunge_vx)
                else:
                    self.x += (1.0 if dx >= 0 else -1.0) * chase_spd * 0.45 * step_dt
                    self.roll_angle = (self.roll_angle - (1 if dx >= 0 else -1) * 260.0 * step_dt) % 360.0
                    if self.lunge_cd <= 0:
                        self.lunge_telegraph = 0.36
                self.y += (ground_y - 22.0 - self.y) * min(1.0, 12.0 * step_dt)
            else:
                if self.lunge_cd > 0:
                    self.lunge_cd = max(0.0, self.lunge_cd - step_dt)
                if self.lunge_telegraph > 0:
                    self.lunge_telegraph = max(0.0, self.lunge_telegraph - step_dt)
                    self.x -= (dx / dist) * 35.0 * step_dt
                    if self.lunge_telegraph <= 0:
                        self.lunge_timer = 0.30
                        lunge_spd = chase_spd * 1.95
                        self.lunge_vx = (dx / dist) * lunge_spd
                        self.lunge_vy = (dy / dist) * lunge_spd
                        self.lunge_cd = 2.3
                elif self.lunge_timer > 0:
                    self.lunge_timer = max(0.0, self.lunge_timer - step_dt)
                    self.x += self.lunge_vx * step_dt
                    self.y += self.lunge_vy * step_dt
                elif self.melee_cd > 0:
                    self.x -= (dx / dist) * chase_spd * 0.55 * step_dt
                    self.y -= (dy / dist) * chase_spd * 0.35 * step_dt
                else:
                    if dist < 265.0 and self.lunge_cd <= 0:
                        self.lunge_telegraph = 0.38
                    else:
                        self.x += (dx / dist) * chase_spd * step_dt
                        self.y += (dy / dist) * chase_spd * step_dt + math.sin(self.phase) * 32.0 * step_dt
            self.x = max(36.0, min(width - 36.0, self.x))
            self.y = max(92.0, min(ground_y - 20.0, self.y))
            return

        if self.archetype == "diver":
            if self.telegraph_timer > 0:
                self.telegraph_timer = max(0.0, self.telegraph_timer - step_dt)
                if self.telegraph_timer <= 0:
                    self.diving = True
                    dx, dy = self.dive_target[0]-self.x, self.dive_target[1]-self.y
                    self.dive_duration = max(.1, math.hypot(dx,dy)/425)
                    self.dive_vx = dx/self.dive_duration
                    self.dive_vy = dy/self.dive_duration
                return
            if self.diving:
                if self.dive_duration <= 0:
                    self.diving = False
                    self.dive_cooldown = random.uniform(3.2, 5.0)
                else:
                    duration = min(step_dt,self.dive_duration)
                    self.x += self.dive_vx*duration
                    self.y += self.dive_vy*duration
                    self.dive_duration -= duration
                    return
            self.dive_cooldown -= step_dt
            if self.dive_cooldown <= 0 and abs(self.y-self.target_y)<28:
                tx = player_x if player_x is not None else self.x
                ty = player_y if player_y is not None else ground_y
                self.dive_target = (max(44,min(width-44,tx)), max(self.y+90,ty-44))
                self.telegraph_timer = .68
                self.fire_timer = max(.6,self.fire_timer)
                return

        if self.y < self.target_y:
            self.y += 175.0 * step_dt
        elif self.y > self.target_y + 22:
            self.y -= 210.0 * step_dt
        else:
            amp = 68.0 if self.archetype == "zigzag" else (16.0 if self.archetype == "tank" else 30.0)
            self.y += math.sin(self.phase) * amp * step_dt
            self.y = max(84.0, min(375.0, self.y))

        self.x += enemy_life.drift(self,player_x if player_x is not None else width/2) * step_dt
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
        if platforms:
            for plat in platforms:
                if plat.rect.left - 8 <= self.x <= plat.rect.right + 8:
                    if self.vy >= 0 and prev_y <= plat.rect.top - 2 and self.y >= plat.rect.top - 8:
                        self.y = float(plat.rect.top - 8)
                        self.vy = 0.0
                        self.vx *= 0.85
                        return
                    if plat.rect.top <= self.y <= plat.rect.bottom:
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
        self.warning_lead = warning_time
        self.warned = False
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
    WORLD_W = 1920
    WORLD_H = 1080
    GROUND_Y = 996
    BASE_MAX_LIVES = 5
    CAMPAIGN_WAVES_PER_STAGE = 5

    MODE_LABELS = {
        "CAMPAIGN": "CAMPANHA",
        "INFINITE": "INFINITO",
        "DAILY": "DIÁRIO",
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
        self.hud_layer = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        self._native_world_frame = False
        self._native_world_offset = (0, 0)
        self.vp_x = 0
        self.vp_y = 0
        self.vp_w = init_w
        self.vp_h = init_h
        self._update_viewport()
        pygame.display.set_caption("Ataque à Horta - Roguelike")
        try:
            pygame.mouse.set_visible(False)
        except Exception:
            pass
        self.cursor_pointer, self.cursor_crosshair = self._make_pixel_cursors()
        self.crosshair_kick = 0.0
        self.weapon_recoil = 0.0
        self.muzzle_flash_timer = 0.0
        self.aim_line_btn_rect = match_hud.AIM
        self.clock = pygame.time.Clock()

        for icone_candidato in ("recursos/gameIcon.png", "recursos/gameIcon.ico"):
            icone_path = resource_path(icone_candidato)
            if os.path.exists(icone_path):
                try:
                    raw_icon = pygame.image.load(icone_path).convert_alpha()
                    if raw_icon.get_width() > 64 or raw_icon.get_height() > 64:
                        raw_icon = pygame.transform.smoothscale(raw_icon, (64, 64))
                    pygame.display.set_icon(raw_icon)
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
        self.dialogue_voice = DialogueVoice()
        self.campaign_map = CampaignMap()
        self.audio_enabled = True
        self.music = CampaignMusic(resource_path)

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
        self.skin_weapon_sprites = make_skin_weapon_sprite(self.player_skin_id)
        self.player_img_right = self.player_anims["right"]["idle"][0]
        self.player_img_left = self.player_anims["left"]["idle"][0]

        raw_enemy = pygame.image.load(resource_path("recursos/enemy.png")).convert_alpha()
        raw_proj = pygame.image.load(resource_path("recursos/enemyProjetil.png")).convert_alpha()

        self.boss_configs = load_all_bosses(raw_enemy, raw_proj)
        self.minion_sprites = load_minion_sprites(raw_enemy)
        self.stage_enemies = load_themed_stage_enemies(raw_enemy)
        self.arena_surface = pygame.Surface((self.WORLD_W, self.WORLD_H))
        self.world_surface = self.arena_surface
        self.corridor_surface = None
        self.stage_maps = build_stage_maps(self.WORLD_W, self.WORLD_H, raw_bg_game)
        biomes.decorate(self.stage_maps)
        self.arena_platforms = make_arena_platforms(self.WORLD_W, self.GROUND_Y)
        self.platforms = self.arena_platforms
        self.walkway = None
        self.victory_bg = pygame.transform.scale(self.stage_maps[5], (self.WIDTH, self.HEIGHT))
        self.enemy_img = self.boss_configs[0]["frames"][0]
        self.proj_img = self.boss_configs[0]["proj_sprite"]

        # Monta tela de Game Over 1280x720 preservando o banner "VOCÊ PERDEU!" + cerca proporcional
        self.bg_die = pygame.Surface((self.WIDTH, self.HEIGHT))
        self.bg_die.fill((52, 134, 182))
        src_fence_h = int(round(self.WORLD_H * 0.195))
        fence_strip = pygame.transform.scale(
            self.stage_maps[0].subsurface(pygame.Rect(0, self.WORLD_H - src_fence_h, self.WORLD_W, src_fence_h)),
            (self.WIDTH, 144),
        )
        self.bg_die.blit(fence_strip, (0, self.HEIGHT - 144))
        die_header = raw_die.subsurface(pygame.Rect(0, 0, raw_die.get_width(), 260))
        self.bg_die.blit(die_header, ((self.WIDTH - raw_die.get_width()) // 2, 0))

        self.seed_shot_img = make_seed_shot_sprite(scale=3)
        self.seed_shot_big_img = make_seed_shot_sprite(scale=4)
        self.super_shot_img = make_super_shot_sprite(scale=3)
        self.xp_gem_img = make_xp_gem_sprite(scale=3)
        self.xp_gem_tiny_img = make_tiny_xp_gem_sprite(scale=2)
        self.orbital_img = make_orbital_sprite(scale=3)
        self.chest_img = make_chest_sprite(scale=3, opened=False)
        self.garden_sprites = load_garden_sprites()
        self.special_enemy_sprites = load_special_enemy_sprites()
        self.ground_enemy_sprites = make_ground_enemy_sprites()
        self.event_mgr = DynamicEventManager()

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
        self.glitch_flash = 0.0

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
        self.inventory = None
        self.draft_keyboard = False
        self.draft_ui = UpgradeDraftUI(self.WIDTH, self.HEIGHT)
        self.settings_ui = SettingsUI(self.WIDTH, self.HEIGHT)
        self.settings_draft = dict(self.settings)
        self.settings_return_state = "MENU"
        self.skins_ui = SkinsUI(self.raw_player, self.WIDTH, self.HEIGHT)
        self.skins_return_state = "MENU"
        self.meta_shop_ui = MetaShopUI(self.WIDTH, self.HEIGHT)
        self.meta_shop_return_state = "MENU"
        self.chest_ui = ChestRouletteUI(self.WIDTH, self.HEIGHT)
        self.encyclopedia_ui = EncyclopediaUI(self.WIDTH, self.HEIGHT)
        self.encyclopedia_return_state = "MENU"
        bestiary_sprs = {}
        for bcfg in self.boss_configs:
            bestiary_sprs[f"boss_{bcfg['pattern']}"] = bcfg["frames"][0]
        bestiary_sprs["mole"] = self.special_enemy_sprites["mole"]
        bestiary_sprs["healer_bee"] = self.special_enemy_sprites["healer_bee"]
        bestiary_sprs["armored_beetle"] = self.special_enemy_sprites["armored_beetle"]
        if self.stage_enemies and len(self.stage_enemies[0]) >= 3:
            bestiary_sprs["floater"] = self.stage_enemies[0][0]["sprite"]
            bestiary_sprs["diver"] = self.stage_enemies[0][1]["sprite"]
            bestiary_sprs["tank"] = self.stage_enemies[0][2]["sprite"]
        self.encyclopedia_ui.set_bestiary_sprites(bestiary_sprs)
        self.gamepad = GamepadManager()
        self.dps_events = deque()
        self.current_dps = 0.0
        self.peak_dps = 0.0
        self.run_elapsed_seconds = 0.0
        self.draft_focus_idx = 0
        self.run_prep_ui = RunPrepUI(self.WIDTH, self.HEIGHT)
        self.shrine_ui = ShrineEventUI(self.WIDTH, self.HEIGHT)
        self.extra_elite_next_wave = 0
        self.run_prep_return_state = "MENU"
        self.active_relic_id = "none"
        self.active_plague_levels = {}
        self.plague_summary = compute_plague_summary({})
        self.daily_info = None
        self.saved_normal_skin_id = None
        self.ach_toasts = []
        self.boss_took_damage = False
        self.flawless_boss_this_run = False
        self.run_fusions_count = 0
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
        self.state = "MENU"  # NICK_SETUP, MENU, HOW_TO_PLAY, RANKING, SETTINGS, STORY_CUTSCENE, PLAYING, UPGRADE_DRAFT, PAUSED, GAME_OVER, VICTORY
        self.apply_settings(apply_display=False)
        self.selected_mode = "CAMPAIGN"  # CAMPAIGN, INFINITE, ARCADE
        saved_nick = str(self.settings.get("player_name", "") or "").strip()
        if not saved_nick:
            legacy_nick = (get_last_player_name() or "").strip()
            if legacy_nick:
                saved_nick = legacy_nick[:16]
                self.settings["player_name"] = saved_nick
                self.settings = save_settings(self.settings)
        self.player_name = saved_nick
        if self.player_name.strip().upper() == MASTER_UNLOCK_CODE:
            unlock_everything_master(self.meta, [a["id"] for a in ACHIEVEMENT_DEFS], list(EVOLUTION_BY_ID.keys()))
            self.meta = save_meta_progress(self.meta)
        self.nick_setup_draft = ""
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
        self.story_portraits = {}
        self.merchant = merchant_config()
        self.cast = make_cast(self.boss_configs, self.font_small)
        self.cast["orchard"] = orchard_art.boss(self.boss_configs[0])
        self.encyclopedia_ui.set_bestiary_sprites({
            **{k: revolt.bug(i) for i,k in enumerate(revolt.IDS)},
            **{k: orchard_art.critter(i) for i,k in enumerate(("apple","silk","clockwork"))},
            "boss_orchard": self.cast["orchard"]["frames"][0]})
        self.story_lines = []
        self.font_dialogue = pygame.font.SysFont("segoeui", 22, bold=True)
        self.pause_feedback = ""
        self.pause_feedback_timer = 0.0
        self.pause_confirm_give_up = False
        self.pause_confirm_menu = False
        self.last_run_gave_up = False
        self.after_training = None
        self._vignette_cache = {}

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
            {"x": 140.0, "y": 140.0, "speed": 15.0, "scale": 1.15},
            {"x": 580.0, "y": 210.0, "speed": 10.0, "scale": 0.95},
            {"x": 1060.0, "y": 165.0, "speed": 13.0, "scale": 1.05},
            {"x": 1520.0, "y": 235.0, "speed": 11.0, "scale": 0.9},
            {"x": 340.0, "y": 395.0, "speed": 7.5, "scale": 0.85},
            {"x": 1240.0, "y": 430.0, "speed": 6.5, "scale": 0.8},
        ]
        self.ambient_motes = [
            {
                "x": random.uniform(20, self.WORLD_W - 20),
                "y": random.uniform(95, self.GROUND_Y - 110),
                "vx": random.uniform(-12, 12),
                "vy": random.uniform(-22, -8),
                "phase": random.uniform(0, 6.28),
                "size": random.choice([3, 4, 5]),
            }
            for _ in range(28)
        ]
        self.ambient_life = StageAmbientLife(self.WORLD_W, self.WORLD_H)

        self.story_menu = StoryMenu(self)
        stars.migrate(self,self.story_menu.data)
        self._init_run_state(show_story=False)
        self.state = "MENU" if self.player_name else "NICK_SETUP"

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
        try:
            pygame.mouse.set_visible(False)
        except Exception:
            pass
        self._update_viewport()

    def _make_pixel_cursors(self):
        """Gera cursores pixel-art próprios (ponteiro dourado para menus + mira para combate)."""
        from pixel_art import _render_pixel_grid
        ptr_grid = [
            "OO........",
            "OWO.......",
            "OWYO......",
            "OWYYO.....",
            "OWYYYO....",
            "OWYYYYO...",
            "OWYYYYYO..",
            "OWYYDDYYO.",
            "OWYYOOOOOO",
            "OWYOYO....",
            "OWO.OYO...",
            "OO...OYO..",
            "......OO..",
        ]
        ptr_pal = {
            "O": COL_OUTLINE,
            "W": (255, 252, 224),
            "Y": COL_GOLD,
            "D": (196, 134, 34),
        }
        pointer = _render_pixel_grid(ptr_grid, ptr_pal, 3)

        aim_grid = [
            "....OO....",
            "....OY....",
            "..OOYYOO..",
            ".OY....YO.",
            "OY..WW..YO",
            "OY..WW..YO",
            ".OY....YO.",
            "..OOYYOO..",
            "....OY....",
            "....OO....",
        ]
        aim_pal = {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "W": COL_GREEN_LIGHT,
        }
        crosshair = _render_pixel_grid(aim_grid, aim_pal, 3)
        return pointer, crosshair

    def _get_camera_transform(self):
        """Retorna (zoom, cam_rect_in_world, dst_rect_in_virtual_screen) conforme o Zoom nas Configurações."""
        z = max(85, min(140, int(self.settings.get("camera_zoom", 100)))) / 100.0
        base_width = self.arena_surface.get_width()
        cw = round(base_width / max(1.,z))
        ch = round(self.WORLD_H / max(1.,z))
        if self.walkway:
            path = self.walkway
            center = path.camera_x + base_width/2
            if self.player_x > path.exit_x - 230:
                blend = min(1.,max(0.,1-(path.exit_x-self.player_x)/230))
                center += (self.player_x-center)*blend
        else:
            center = self.player_x
        cx = max(0,min(self.WORLD_W-cw,round(center-cw/2)))
        cy = max(0,min(self.WORLD_H-ch,round(self.player_y-95-ch/2)))
        dw = round(self.WIDTH * min(1.,z))
        dh = round(self.HEIGHT * min(1.,z))
        return z, pygame.Rect(cx,cy,cw,ch), pygame.Rect((self.WIDTH-dw)//2,(self.HEIGHT-dh)//2,dw,dh)

    def get_aim_world_pos(self):
        mx, my = self.get_virtual_mouse()
        _, camera, display = self._get_camera_transform()
        return (camera.left + (mx-display.left)*camera.width/display.width,
                camera.top + (my-display.top)*camera.height/display.height)

    def _draw_hotline_crosshair(self, surface, mx, my):
        """Renderiza o estilo de mira escolhido na tela de Personagens."""
        style = self.settings.get("crosshair_style", "hotline")
        draw_crosshair_style(surface, style, mx, my, kick=getattr(self, "crosshair_kick", 0.0))
        if self.player_skin_id == "debug_stickman":
            # Hitbox wireframe + coordenadas em tempo real ao redor da mira!
            t = pygame.time.get_ticks() / 1000.0
            pulse = 18 + int(round(math.sin(t * 14.0) * 2.0))
            box = pygame.Rect(int(mx - pulse), int(my - pulse), pulse * 2, pulse * 2)
            pygame.draw.rect(surface, (72, 255, 118), box, 1)
            # Cantoneiras magenta de debug
            c_len = 5
            mc = (255, 56, 224)
            pygame.draw.line(surface, mc, (box.left - 2, box.top - 2), (box.left + c_len, box.top - 2), 2)
            pygame.draw.line(surface, mc, (box.left - 2, box.top - 2), (box.left - 2, box.top + c_len), 2)
            pygame.draw.line(surface, mc, (box.right + 1, box.bottom + 1), (box.right - c_len, box.bottom + 1), 2)
            pygame.draw.line(surface, mc, (box.right + 1, box.bottom + 1), (box.right + 1, box.bottom - c_len), 2)
            wx, wy = self.get_aim_world_pos()
            coord_txt = f"[{int(wx)},{int(wy)}]"
            draw_text_outlined(surface, coord_txt, self.font_small, (72, 255, 118), (int(mx), box.bottom + 11), center=True, offset=1)

    def _draw_player_weapon(self, world):
        """Desenha a arma exclusiva do personagem girando 360° na direção da mira, com recuo e muzzle flash!"""
        wpack = getattr(self, "skin_weapon_sprites", None)
        if not wpack:
            return
        sx = self.player_x
        sy = self.player_y - 40.0
        ax, ay = self.get_aim_world_pos()
        ang = math.atan2(ay - sy, ax - sx)
        aim_left = math.cos(ang) < 0
        base_spr = wpack["left"] if aim_left else wpack["right"]
        rot_spr = pygame.transform.rotate(base_spr, -math.degrees(ang))
        recoil_px = self.weapon_recoil * 9.0
        reach = 22.0 - recoil_px
        ux, uy = math.cos(ang), math.sin(ang)
        px_v, py_v = -uy, ux

        offsets = [(px_v * 11.0, py_v * 11.0), (-px_v * 11.0, -py_v * 11.0)] if wpack.get("dual") else [(0.0, 0.0)]
        for ox, oy in offsets:
            wx = sx + ox + ux * reach
            wy = sy + oy + uy * reach
            world.blit(rot_spr, rot_spr.get_rect(center=(int(wx), int(wy))))
            if self.muzzle_flash_timer > 0:
                tip_x = int(sx + ox + ux * (reach + 18.0))
                tip_y = int(sy + oy + uy * (reach + 18.0))
                fl_r = int(8 + 6 * (self.muzzle_flash_timer / 0.075))
                pygame.draw.circle(world, COL_GOLD, (tip_x, tip_y), fl_r)
                pygame.draw.circle(world, COL_WHITE, (tip_x, tip_y), max(3, fl_r // 2))

    def _draw_aim_line(self, world):
        """Desenha linha de mira tracejada animada do herói até o cursor no mundo."""
        if not self.settings.get("show_aim_line", True):
            return
        sx = self.player_x
        sy = self.player_y - 54.0
        tx, ty = self.get_aim_world_pos()
        dx = tx - sx
        dy = ty - sy
        dist = math.hypot(dx, dy)
        if dist < 24.0:
            return
        ux, uy = dx / dist, dy / dist
        t = pygame.time.get_ticks() / 1000.0
        dash_len = 16.0
        step = 30.0
        offset = (t * 95.0) % step
        line_surf = pygame.Surface((self.WORLD_W, self.WORLD_H), pygame.SRCALPHA)
        d = 26.0 + offset
        while d < dist - 14.0:
            d2 = min(d + dash_len, dist - 10.0)
            p1 = (int(sx + ux * d), int(sy + uy * d))
            p2 = (int(sx + ux * d2), int(sy + uy * d2))
            pygame.draw.line(line_surf, (255, 96, 178, 120), p1, p2, 5)
            pygame.draw.line(line_surf, (255, 244, 180, 210), p1, p2, 2)
            d += step
        world.blit(line_surf, (0, 0))

    def _draw_custom_cursor(self, surface):
        if getattr(self, "gamepad", None) and self.gamepad.using_gamepad:
            return
        mx, my = self.get_virtual_mouse()
        if mx < 0 or my < 0 or mx > self.WIDTH or my > self.HEIGHT:
            return
        if self.state == "PLAYING" and not any(rect.collidepoint(mx,my) for rect in match_hud.buttons(self)):
            self._draw_hotline_crosshair(surface, mx, my)
        else:
            surface.blit(self.cursor_pointer, (mx - 1, my - 1))

    def _present_frame(self):
        native_play = (
            self._native_world_frame
            and self.state == "PLAYING"
            and self.vp_w > self.WIDTH
            and self.vp_h > self.HEIGHT
        )
        self._native_world_frame = False
        target_hud = self.hud_layer if native_play else self.screen

        if self.settings.get("show_fps", False) and self.state!="PLAYING":
            fps_val = int(round(self.clock.get_fps()))
            fps_y = self.HEIGHT - 34
            fps_rect = pygame.Rect(self.WIDTH - 96, fps_y, 84, 24)
            bg_f = pygame.Surface((fps_rect.width, fps_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(bg_f, (18, 16, 22, 210), (0, 0, fps_rect.width, fps_rect.height), border_radius=5)
            target_hud.blit(bg_f, fps_rect.topleft)
            pygame.draw.rect(target_hud, (118, 198, 142), fps_rect, 1, border_radius=5)
            draw_text_outlined(target_hud, f"FPS {fps_val}", self.font_small, COL_GREEN_LIGHT, fps_rect.center, center=True, offset=1)

        self._draw_custom_cursor(target_hud)

        self.display.fill((14, 10, 8))
        if native_play:
            # Renderização nítida nativa 1920x1080 sem downscale->upscale borrado em Tela Cheia (com suporte a Zoom)!
            ox, oy = self._native_world_offset
            sx_o = int(round(ox * self.vp_w / float(self.WIDTH)))
            sy_o = int(round(oy * self.vp_h / float(self.HEIGHT)))
            z, cam_r, _ = self._get_camera_transform()
            src_world = self.world_surface.subsurface(cam_r)
            if z < 1.0:
                dw = max(640, int(round(self.vp_w * z)))
                dh = max(360, int(round(self.vp_h * z)))
                dx = self.vp_x + (self.vp_w - dw) // 2 + sx_o
                dy = self.vp_y + (self.vp_h - dh) // 2 + sy_o
                w_scaled = pygame.transform.smoothscale(src_world, (dw, dh)) if self.settings.get("smooth_scale", False) else pygame.transform.scale(src_world, (dw, dh))
                self.display.blit(w_scaled, (dx, dy))
            elif src_world.get_width() == self.vp_w and src_world.get_height() == self.vp_h:
                self.display.blit(src_world, (self.vp_x + sx_o, self.vp_y + sy_o))
            else:
                w_scaled = pygame.transform.smoothscale(src_world, (self.vp_w, self.vp_h)) if self.settings.get("smooth_scale", False) else pygame.transform.scale(src_world, (self.vp_w, self.vp_h))
                self.display.blit(w_scaled, (self.vp_x + sx_o, self.vp_y + sy_o))
            hud_scaled = pygame.transform.scale(self.hud_layer, (self.vp_w, self.vp_h))
            self.display.blit(hud_scaled, (self.vp_x, self.vp_y))
        elif self.vp_w == self.WIDTH and self.vp_h == self.HEIGHT:
            self.display.blit(self.screen, (self.vp_x, self.vp_y))
        else:
            if self.settings.get("smooth_scale", False):
                scaled = pygame.transform.smoothscale(self.screen, (self.vp_w, self.vp_h))
            else:
                scaled = pygame.transform.scale(self.screen, (self.vp_w, self.vp_h))
            self.display.blit(scaled, (self.vp_x, self.vp_y))
        pygame.display.flip()

    @property
    def track(self):
        return self.music.track

    def _sync_campaign_music(self, dt=0.0):
        self.music.sync(self, dt)

    def apply_settings(self, apply_display=True):
        s = self.settings
        master = bool(s.get("audio_master", True))
        sfx_on = master and bool(s.get("sfx_enabled", True))
        voice_on = master and bool(s.get("voice_enabled", True))

        self.audio_enabled = master
        self.sfx.set_volume(s.get("sfx_volume", 80) / 100.0)
        self.sfx.enabled = sfx_on
        self.voice.enabled = voice_on

        self._sync_campaign_music()

        if apply_display:
            want_fs = bool(s.get("fullscreen", False))
            if want_fs != self.is_fullscreen:
                self.toggle_fullscreen(sync_setting=False)
            else:
                self._update_viewport()

    def open_settings(self, return_state="MENU"):
        self.settings_draft = dict(self.settings)
        self.settings_draft["player_name"] = self.player_name
        self.settings_ui.editing_nick = False
        self.settings_return_state = return_state
        self.state = "SETTINGS"

    def _check_master_unlock_nickname(self, nick):
        if str(nick or "").strip().upper() == MASTER_UNLOCK_CODE:
            unlock_everything_master(self.meta, [a["id"] for a in ACHIEVEMENT_DEFS], list(EVOLUTION_BY_ID.keys()))
            self.meta = save_meta_progress(self.meta)
            self.sfx.play("jackpot")
            self.ach_toasts.append({
                "ach": {"name": "MODO DEUS [0xFF] ATIVADO!", "desc": "100% Skins, Troféus, Fusões, Melhorias e Espólios!"},
                "timer": 5.5,
            })
            self.menu_feedback = "MODO DEUS ATIVADO! 100% DO JOGO DESBLOQUEADO!"
            self.menu_feedback_timer = 5.0
            return True
        return False

    def _save_and_apply_settings(self):
        self.settings_ui.editing_nick = False
        new_nick = str(self.settings_draft.get("player_name", "") or "").strip()[:16]
        if new_nick:
            self.player_name = new_nick
            self.settings_draft["player_name"] = new_nick
        self.settings = save_settings(self.settings_draft)
        self.apply_settings(apply_display=True)
        unlocked_all = self._check_master_unlock_nickname(self.player_name)
        if self.settings_return_state == "MENU" and not unlocked_all:
            self.menu_feedback = "Configurações gravadas e aplicadas!"
            self.menu_feedback_timer = 2.6
        self.state = self.settings_return_state

    def apply_player_skin(self, skin_id, persist=True, allow_locked=False):
        info = get_skin_info(skin_id)
        if not allow_locked and not is_skin_unlocked(self.meta, info["id"]):
            info = get_skin_info("classic")
        self.player_skin_id = info["id"]
        self.player_anims = load_player_animations(self.raw_player, scale=3, skin_id=self.player_skin_id)
        menu_anims = load_player_animations(self.raw_player, scale=4, skin_id=self.player_skin_id)
        self.skin_proj_sprites = make_skin_projectile_sprites(self.player_skin_id)
        self.skin_weapon_sprites = make_skin_weapon_sprite(self.player_skin_id)
        self.player_img_right = self.player_anims["right"]["idle"][0]
        self.player_img_left = self.player_anims["left"]["idle"][0]
        self.menu_scene.set_player_anims(menu_anims, skin_name=info["name"])
        if persist:
            self.settings["player_skin"] = self.player_skin_id
            self.settings = save_settings(self.settings)
        return info

    def _restore_daily_skin(self):
        if self.saved_normal_skin_id is not None:
            orig = self.saved_normal_skin_id
            self.saved_normal_skin_id = None
            self.apply_player_skin(orig, persist=False)

    def open_skins(self, return_state="MENU"):
        self.skins_ui.open(self.player_skin_id, crosshair_style=self.settings.get("crosshair_style", "hotline"))
        self.skins_return_state = return_state
        self.state = "SKINS"

    def open_meta_shop(self, return_state="MENU", run_spoils=0):
        self.meta_shop_ui.open(run_spoils_earned=run_spoils)
        self.meta_shop_return_state = return_state
        self.state = "META_SHOP"

    def open_encyclopedia(self, return_state="MENU", tab="FUSIONS"):
        build_ref = self.build if return_state == "PAUSED" else None
        self.encyclopedia_ui.open(tab=tab, build=build_ref)
        self.encyclopedia_return_state = return_state
        self.state = "ENCYCLOPEDIA"

    def open_run_prep(self, return_state="MENU"):
        self.run_prep_return_state = return_state
        self.state = "RUN_PREP"

    def is_roguelike_mode(self):
        return self.selected_mode in ("CAMPAIGN", "INFINITE", "DAILY")

    def is_infinite_like(self):
        return self.selected_mode in ("INFINITE", "DAILY")

    def _max_jumps(self):
        air_bonus = self.build.lv("air_jump") + (1 if self.active_relic_id == "spring_boots" else 0)
        return 1 + min(3, air_bonus)

    def _is_boss_enraged(self):
        return self.boss_hp <= self.boss_max_hp * self.plague_summary.get("boss_rage_hp_ratio", 0.5)

    def _relic_spoils_mult(self):
        return 1.45 if self.active_relic_id == "dark_scarecrow" else 1.0

    def _total_spoils_mult(self):
        return (
            get_meta_bonuses(self.meta)["spoils_mult"]
            * self.event_mgr.spoils_mult
            * self.plague_summary.get("spoils_mult", 1.0)
            * self._relic_spoils_mult()
        )

    def _check_achievements(self, victory=False, plague_boss_cleared=0):
        run_ctx = {
            "infinite_wave": self.infinite_wave if self.is_infinite_like() else 0,
            "flawless_boss": self.flawless_boss_this_run,
            "run_fusions": self.run_fusions_count,
            "campaign_victory": bool(victory and self.selected_mode == "CAMPAIGN" and not self.quest.route),
            "plague_boss_cleared": int(plague_boss_cleared),
        }
        newly = evaluate_achievements(self.meta, run_ctx)
        easter_new = check_and_unlock_easter_egg_skin(self.meta, len(ACHIEVEMENT_DEFS))
        if newly or easter_new:
            self.meta = save_meta_progress(self.meta)
            for ach in newly:
                self.ach_toasts.append({"ach": ach, "timer": 4.2})
            if easter_new:
                self.ach_toasts.append({
                    "ach": {"name": "EASTER EGG: ENTITY_0x00", "desc": "100% Skins + 100% Troféus!"},
                    "timer": 5.5,
                })
            self.sfx.play("jackpot")
        return newly

    def _find_safe_floor_y(self, x, half_w=16):
        best_y = float(self.GROUND_Y)
        for plat in self.platforms:
            if getattr(plat, "solid", True):
                if plat.rect.left - half_w <= x <= plat.rect.right + half_w:
                    if plat.rect.top < best_y:
                        best_y = float(plat.rect.top)
        return best_y

    def _init_run_state(self, keep_score=False, next_loop=False, show_story=True):
        self.walkway = None
        self.world_surface = self.arena_surface
        self.WORLD_W = self.arena_surface.get_width()
        self.platforms = self.arena_platforms
        self.hit_stars = []
        self.echo_ready = 0
        self.cold_until = 0
        self.seal_used = False
        self.final_form = None
        self.form_cycle = 0
        self.brand = (None,0)
        self.attempt = self.star_result = None
        self.wind_time = 0.
        self.quest = Quest()
        self.duel = None
        self.path_pending = False
        self.run_replay = False
        self.retry_entry = None
        self.map_seed = random.getrandbits(30)
        self.map_event = None
        self.no_dash_contract = False
        self.trail = None
        self.autosave_timer = 12
        self.register = None
        self.pending_post = None
        self.world_attempt = self.world_result = None
        self.weather = harvest_weather.Weather()
        self.entrance_time = None
        self.rage_time = 0.
        self.fury_elapsed = None
        self.dialogue_voice.stop()
        if not keep_score:
            if self.selected_mode == "DAILY":
                self.daily_info = get_daily_challenge()
                random.seed(self.daily_info["seed_int"])
                self.active_relic_id = self.daily_info["relic_id"]
                self.active_plague_levels = dict(self.daily_info["plague_levels"])
                if self.saved_normal_skin_id is None:
                    self.saved_normal_skin_id = self.player_skin_id
                self.apply_player_skin(self.daily_info["skin_id"], persist=False, allow_locked=True)
            else:
                self._restore_daily_skin()
                self.daily_info = None
                if self.is_roguelike_mode():
                    eq = self.meta.get("equipped_relic", "none")
                    self.active_relic_id = eq if eq in RELIC_BY_ID else "none"
                    self.active_plague_levels = dict(self.meta.get("plague_levels", {}))
                else:
                    self.active_relic_id = "none"
                    self.active_plague_levels = {}
            self.plague_summary = compute_plague_summary(self.active_plague_levels if self.is_roguelike_mode() else {})
            self.boss_took_damage = False
            self.flawless_boss_this_run = False
            self.run_fusions_count = 0
            self.dps_events.clear()
            self.current_dps = 0.0
            self.peak_dps = 0.0
            self.run_elapsed_seconds = 0.0

        self.player_x = self.WORLD_W / 2.0
        self.player_y = self._find_safe_floor_y(self.player_x)
        self.player_vx = 0.0
        self.player_vy = 0.0
        self.on_ground = True
        self.jumps_left = self._max_jumps()
        self.coyote_timer = 0.0
        self.drop_through_timer = 0.0
        self.facing_right = True
        self.walk_phase = 0.0
        self.anim_t = 0.0
        self.motion = hero_motion.Motion()
        self.shoot_anim_timer = 0.0
        self.hurt_anim_timer = 0.0
        self.celebrate_timer = 0.0

        meta_b = get_meta_bonuses(self.meta)
        if not keep_score:
            hp_base = self.BASE_MAX_LIVES + meta_b["bonus_max_hp"] - self.plague_summary.get("max_hp_penalty", 0)
            if self.active_relic_id == "glass_scythe":
                hp_base -= 2
            self.max_lives = max(2, min(9, hp_base))
            self.lives = self.max_lives
            self.score = 0
            self.loop_num = 1
            self.bosses_defeated = 0
            self.items_collected = 0
            self.carrots_dodged = 0
            self.best_combo = 1
            self.build.reset()
            self.build.has_relic_air_jump = self.active_relic_id == "spring_boots"
            self.xp = 0
            self.xp_level = 1
            self.xp_to_next = 160 if self.selected_mode == 'CAMPAIGN' else 180
            self.infinite_wave = 1
        else:
            self.lives = min(self.max_lives, self.lives + 1)
            if next_loop:
                self.loop_num += 1

        self.invuln_timer = 0.0
        self.has_shield = (not keep_score) and (self.active_relic_id == "dew_chalice")
        self.speed_timer = 0.0
        self.speed_duration = 7.0
        self.slow_timer = 0.0
        self.slow_duration = 5.0

        self.dash_timer = 0.0
        self._reset_combat_inputs()
        self.dash_duration = movement.DASH_DURATION
        self.dash_cooldown = 0.0
        self.dash_max_cooldown = round(2.0 * meta_b["dash_cd_mult"] * self.build.dash_cd_mult, 3)
        self.dash_dir = 1
        self.afterimages = []
        self.trail_tick = 0.0

        self.player_shots = []
        self.scythes = []
        self.whip_slashes = []
        self.spore_clouds = []
        self.scythe_timer = 0.6
        self.whip_timer = 0.5
        self.spore_timer = 1.0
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
        self.fallen = []
        self.xp_gems = []
        self.collectibles = []
        self.particles = []
        self.shatter_shards = []
        self.lightnings = []
        self.explosions = []
        self.ult_effects = []
        self.hazard_zones = []
        self.boss_phase2_announced = False
        self.boss_phase2_timer = 2.2
        self.boss_wind_dir = 0
        self.boss_wind_timer = 0.0
        self.boss_clone_pos = None
        self.floating_texts = []
        self.collectible_timer = 2.2
        self.shake_timer = 0.0
        self.shake_intensity = 0
        self.damage_flash = 0.0
        self.glitch_flash = 0.0
        self.hitstop_timer = 0.0
        self.arena_chests = []
        self.moles = []
        self.mole_spawn_timer = 5.5
        self.event_mgr.reset()
        self.wave_elites_pending = 0
        self.combo_fever_active = False
        self.fever_charge_timer = 0.0
        self.used_double_jump_or_fastfall = False
        self.garden_beds = make_garden_beds(self.WORLD_W, self.GROUND_Y, self.platforms)
        self.garden_drops = []
        self.cactus_spines = []
        self.auto_water_timer = 0.0
        self.garden_auto_cd = 0.0
        if not keep_score:
            self.run_bonus_spoils = 0
            self.run_elites_killed = 0
            self.run_chests_opened = 0
            self.elites_since_chest = 0
            self.bosses_since_chest = 0
            self.pause_confirm_give_up = False
            self.last_run_gave_up = False
            self.garden_seeds = (4 if self.active_relic_id == "alchemist_pouch" else 1) if self.is_roguelike_mode() else 0
            self.garden_water = (3 if self.active_relic_id == "alchemist_pouch" else 0) if self.is_roguelike_mode() else 0
            village.bonus(self)
            from island_stories import bonus
            bonus(self)
            self.selected_plant_idx = 0
            self.vortex_xp_bank = 0
            if self.is_roguelike_mode() and self.active_relic_id == "chaos_seed":
                epic_pool = [u for u in UPGRADE_BY_ID.values() if u["rarity"] == "ÉPICO" and self.build.can_pick_base(u["id"])]
                if epic_pool:
                    pick_ep = random.choice(epic_pool)
                    self.build.add(pick_ep["id"])
                    self.floating_texts.append(
                        FloatingText(self.player_x, self.player_y - 130, f"CAOS: {pick_ep['name'].upper()}!", COL_PURPLE, self.font_float, life=1.8)
                    )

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
        self.boss_x = self.WORLD_W / 2.0
        self.boss_y_base = 220.0
        self.boss_dir = 1
        self.boss_bob_t = 0.0
        self.boss_anim_t = 0.0
        self.boss_recoil = 0.0
        self.boss_hit_flash = 0.0
        self.boss_attack_timer = 1.1
        self.boss_phase2_announced = False
        self.boss_phase2_timer = 2.0
        self.boss_wind_dir = 0
        self.boss_wind_timer = 0.0
        self.boss_clone_pos = None
        self.hazard_zones = []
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

        if self.is_infinite_like():
            self._start_infinite_wave(1)
        elif self.selected_mode == "CAMPAIGN":
            self._start_campaign_stage(0, show_story=show_story)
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
        self._scene("prologue" if stage_index == 0 else f"intro{stage_index + 1}")

    def _scene(self, key):
        self.scene_key = key
        self.scene_line = 0
        self.state = "STORY_CUTSCENE"
        self._show_line()
        incoming = key.startswith(("pre","mini")) or key in ("zero_pre","orchard_pre","melon_pre")
        if self.campaign_phase=="BOSS" and self.boss_alive and incoming:
            self.retry_entry = dict(self._run_data(),scene=key,line=0)
        self.checkpoint()

    def _show_line(self):
        who, text = SCENES[self.scene_key][self.scene_line]
        if self.world_result and not self.scene_line:
            i,rank,*_=self.world_result
            if self.scene_key==f"post{i+1}":
                text=world_trophies.REACTIONS[i][int(rank in ("B","C"))]+" "+text
        self.story_lines = self._wrap_text(text.replace("{NOME}", self.player_name or "Defensor"), self.font_dialogue, 880)
        self.story_speaker = who
        self.dialogue_voice.begin(who, "".join(self.story_lines))
        self.story_elapsed = 0
        self.story_speed = 60 if text.isupper() else 40
        self.story_length = sum(map(len, self.story_lines))
        dialogue_stage.prepare(self)

    def _portrait(self, who):
        if who=="K-7" and self.scene_key.startswith("orchard_"):
            return orchard_art.young_seven()
        if who == "VÔ TONICO":
            return dialogue_stage.tonico()
        if who == "DEFENSOR":
            return crop_and_scale(self.player_img_right, 110)
        if who not in self.story_portraits:
            skins = {"DETETIVE ALECRIM": "detective", "MESTRE HORTELINO": "wizard",
                     "XERIFE MANDACARU": "cowboy", "SARGENTO GEADA": "winter_parka",
                     "DRA. RAIZA": "explorer", "CAVALEIRO ABÓBORA": "pumpkin_knight",
                     "K-7": "cyber_gardener"}
            if who in skins:
                frames = load_player_animations(self.raw_player, scale=3, skin_id=skins[who])
                self.story_portraits[who] = crop_and_scale(frames["right"]["idle"][0], 110)
            else:
                for cfg in [*self.boss_configs, self.merchant, *self.cast.values()]:
                    if cfg["name"] == who:
                        self.story_portraits[who] = crop_and_scale(cfg["frames"][0], 104)
                        break
        return self.story_portraits.get(who)

    def _finish_scene(self, skip=False):
        self.dialogue_voice.stop()
        key = self.scene_key
        village.record_scene(self,key)
        if key=="orchard_end" and self.meta["orchard_tapes"]==3:
            self._scene("orchard_song")
            return
        if key in ("orchard_end","orchard_song"):
            self.meta["orchard_clear"]=True
            self.meta=save_meta_progress(self.meta)
            self.story_menu.write(self,dict(self._run_data(),complete=True))
            self.trigger_victory()
            return
        if key.startswith("won"):
            if key == "won3":
                award(self, "pumpkin_knight")
            self.quest.fight = None
            self._enter_walkway("wave")
            return
        if key == "zero_end":
            self._scene("true_end")
            return
        if key in ("true_end", "melon_end"):
            self.meta["true_end" if key == "true_end" else "champion"] = True
            award(self, *(("cyber_gardener", "debug_stickman") if key == "true_end" else ()))
            self.trigger_victory()
            return
        rewards = {"prologue": "straw_farmer", "post2": "wizard", "post3": "cowboy",
                   "post4": "winter_parka", "post5": "explorer", "fair": "royal_lord"}
        skin = rewards.get(key)
        if skin and not is_skin_unlocked(self.meta, skin):
            self.meta.setdefault("unlocked_skins", ["classic"]).append(skin)
            self.meta = save_meta_progress(self.meta)
            self.stage_banner_title = "VISUAL DESBLOQUEADO"
            self.stage_banner_sub = get_skin_info(skin)["name"]
            self.stage_banner_timer = 2.4
        if key == "coop":
            self._scene("hint1")
            return
        if key in ("post1","post2","post3","post4","post5"):
            # A próxima horta já fica acessível mesmo antes de atravessar a saída.
            self.story_menu.unlock_world(self)
        if key == "post6":
            self._enter_walkway("trapo")
            return
        following = {"prologue": "intro1", "post7": "fair", "fair": "signal"}
        if key in following:
            self._scene(following[key])
        elif key == "signal":
            self.meta["campaign_clear"] = True
            award(self, *(("scarecrow_legend",) if len(self.meta["pages"])==6 else ()))
            self.trigger_victory()
        else:
            self.state = "PLAYING"
            if (not skip and self.boss_alive and self.settings.get("animations_enabled", True)
                    and (key.startswith(("pre","mini")) or key in ("zero_pre","melon_pre","orchard_pre"))):
                self.entrance_time = 0.
            if key.startswith("intro"):
                self.voice.say(f"{self.current_boss()['map_name']}! Onda 1 de {self.CAMPAIGN_WAVES_PER_STAGE}!")
            elif key.startswith("pre"):
                if self.register:
                    self.stage_banner_title = "SEU TRAPO"
                    self.stage_banner_sub = "Acerte o caixa para cancelar a compra!"
                    self.stage_banner_timer = 2.2
                self.voice.say(self.current_boss()["name"])

    def enter_challenge(self, route):
        if not available(self.meta, route):
            return
        saved = self.story_menu.data.get(route)
        if saved and not saved.get("after"):
            self.continue_saved_game(saved)
        else:
            self.start_challenge(route)

    def start_challenge(self, route, replay=False):
        if not available(self.meta, route):
            return
        self.selected_mode = "CAMPAIGN"
        self._init_run_state(show_story=False)
        self.run_replay = replay
        self.quest.set_route(self, route)
        self.attempt = None
        self.event_mgr.reset()
        self.lives = self.max_lives = max(self.max_lives, 7)
        if route=="orchard":
            self._start_campaign_stage(0,show_story=False)
            self._scene("orchard_intro")
        elif route == "zero":
            self._start_campaign_stage(0, show_story=False)
            self._scene("zero_intro")
        else:
            self.quest.start(self, "melon")
            self._scene("melon_pre")
        self._sync_campaign_music()

    def _start_campaign_stage(self, stage_index, show_story=True, keep_player_x=False):
        self.stage_index = stage_index % len(self.boss_configs)
        self.campaign_phase = "WAVES"
        self.stage_exit_open = False
        self.arena_chests.clear()
        if not keep_player_x:
            self.player_x = self.WORLD_W / 2.0
            self.player_y = self._find_safe_floor_y(self.player_x)
            self.player_vx = 0.0
            self.player_vy = 0.0
            self.on_ground = True
        self._start_campaign_wave(1, record=False)
        if show_story or keep_player_x or self.quest.route=="zero":
            self.checkpoint(entry=True)
        if show_story:
            self._open_story_cutscene(self.stage_index)

    def _place_walker(self, x):
        self.player_x = x
        self.player_y = self._find_safe_floor_y(x)
        self.player_vx = self.player_vy = 0.
        self.on_ground = True
        self.jumps_left = self._max_jumps()
        self.dash_timer = self.drop_through_timer = 0.
        self._reset_combat_inputs()

    def _enter_walkway(self, destination, saved=None, site=None, ordered=False, secret=False):
        if destination=="boss" and self.quest.route=="zero" and saved is None:
            destination = "annex"
        _, previous_camera, _ = self._get_camera_transform()
        path = self.walkway = CampaignPath(self,destination,saved,site,ordered,secret)
        self.WORLD_W = path.width
        if self.corridor_surface is None:
            self.corridor_surface = pygame.Surface((path.width,self.WORLD_H))
        self.world_surface = self.corridor_surface
        self.platforms = path.platforms
        self.campaign_phase = "TRAVEL"
        self.state = "PLAYING"
        self.stage_exit_open = self.boss_alive = False
        self.boss_hp = 0
        self.world_attempt = self.world_result = None
        self.duel = self.register = None
        self.final_form = None
        self.boss_wind_timer = 0.
        self.quest.fight = self.quest.mission = self.quest.battle = None
        self.quest.notice_time = 0.
        self.wave_pending_spawns = self.wave_elites_pending = 0
        for group in (self.minions, self.moles, self.projectiles, self.player_shots,
                      self.hazard_zones, self.scythes, self.whip_slashes, self.spore_clouds,
                      self.collectibles, self.arena_chests, self.fallen):
            group.clear()
        self.event_mgr.reset()
        self.stage_banner_timer = 0.
        x = saved.get("x", CampaignPath.START) if saved else CampaignPath.START if site else self.player_x
        if saved or site:
            if path.sectors:
                x = min(x,path.combat_limit(self))
            self._place_walker(max(CampaignPath.START, min(path.exit_x - 25, x)))
        if not saved:
            path.camera_x = 0 if site or destination=="annex" else previous_camera.centerx - path.section/2
        self.retry_entry = self._run_data()
        if saved is None:
            self.checkpoint(entry=destination=="annex")

    def _spawn_path_patrol(self,index,x,species,saved_hp,elite=False,elite_mod="blindado"):
        spec = GROUND_ENEMY_SPECS[species]
        depth = 6 if self.quest.route == "zero" else self.stage_index
        hp = max(12, round((31 + 7 * depth + 3 * self.campaign_wave) * spec["hp_mult"]))
        if self.walkway and self.walkway.long_path:
            hp = round(hp * 1.4)
        if elite:
            hp = round(hp * (2.6 if elite_mod=="blindado" else 3.0))
        speed = (122 + depth * 8)*(1.35 if elite and elite_mod=="veloz" else 1)
        enemy = MinionEnemy(self.stage_index, self.ground_enemy_sprites[species],
                            self.ground_enemy_sprites[f"{species}_flash"], x,
                            self._find_safe_floor_y(x) - 23, hp, speed, 999.,
                            archetype=species, name=spec["name"], score_value=spec["score"], xp_gems=1,
                            is_elite=elite, elite_mod=elite_mod if elite else None)
        enemy.species = species
        enemy.patrol = index
        if saved_hp is not None:
            enemy.hp = max(1, min(hp, saved_hp))
        self.minions.append(enemy)

    def _fire_bridge_bolt(self, x, high):
        cfg = self.current_boss()
        y = self.GROUND_Y-(124 if high else 30)
        self.projectiles.append(BossProjectile(cfg["proj_kind"],cfg["proj_sprite"],x,y,0.,
                                               vx=-10.4,warning_time=.85,gravity=0.,destructible=False))

    def _finish_walkway(self):
        path = self.walkway
        destination = path.destination
        self.walkway = None
        self.platforms = self.arena_platforms
        self.world_surface = self.arena_surface
        self.WORLD_W = path.section
        self.player_x -= path.arrival
        self.xp_gems.clear()
        self.garden_drops.clear()
        self.fallen.clear()
        self.projectiles.clear()
        self.player_shots.clear()
        self.hazard_zones.clear()
        self.sfx.play("level_up")
        if destination == "site":
            trail = self.trail
            self._start_campaign_wave(self.campaign_wave, record=False)
            self.trail = trail
            if trail == "trial":
                self.wave_elites_pending += 2
            self.star_result = None
            if self.campaign_wave == 3 and self.stage_index == 0:
                self._scene("coop")
            elif self.campaign_wave == 3 and f"hint{self.stage_index+1}" in SCENES:
                self._scene(f"hint{self.stage_index+1}")
            else:
                self.checkpoint()
        elif destination == "wave":
            next_wave = self.campaign_wave + 1
            fork = not self.quest.route and next_wave in (3, 5)
            self._start_campaign_wave(next_wave, record=not fork)
            if fork:
                self.story_menu.crossroads(self)
            elif self.quest.route == "orchard" and next_wave in (3, 5):
                self.lives = min(self.max_lives, self.lives + 1)
                self._scene(orchard.SCENES[orchard.phase(self)])
            elif self.quest.route == "zero" and next_wave == 3:
                self._scene("zero_hint")
        elif destination == "mini":
            self.quest.start(self, KINDS[self.stage_index])
            self._scene(f"mini{self.stage_index + 1}")
        elif destination == "world":
            self._start_campaign_stage(self.stage_index + 1,keep_player_x=True)
        elif destination == "trapo":
            self._load_stage(5, announce=False, merchant=True)
            self.stage_banner_timer = 0
            self._scene("pre7")
        elif path.gate_enabled:
            self._enter_walkway("annex")
        elif destination in ("boss", "annex"):
            if self.quest.route in ("orchard", "zero"):
                self.quest.start(self, self.quest.route)
                self._scene(f"{self.quest.route}_pre")
            else:
                self._load_stage(self.stage_index, announce=False)
                self.stage_banner_timer = 0
                self._scene(f"pre{self.stage_index + 1}")

    def _start_campaign_wave(self, wave_num, record=True):
        self._reset_combat_inputs()
        self.dash_timer = 0.
        self.campaign_wave = wave_num
        self.seal_used = False
        if wave_num in (1, 3, 5):
            self.attempt = stars.Attempt(self)
            self.trail = None
        self.stage_clear_timer = 0
        self.world_attempt=self.world_result=None
        self.duel = None
        self.quest.wave(self, wave_num)
        self.campaign_phase = "WAVES"
        self.stage_exit_open = False
        self.boss_alive = False
        self.boss_hp = 0
        self.projectiles.clear()
        self.player_shots.clear()
        self.minions.clear()
        self.fallen.clear()
        self.moles.clear()
        self.scythes.clear()
        self.whip_slashes.clear()
        self.spore_clouds.clear()

        cfg = self.boss_configs[self.stage_index]
        # O Canteiro Zero reinicia a build e já tem a varredura de K-7.
        if self.quest.route == "orchard":
            cnt = (9,12,15,18,22)[wave_num-1]
        elif self.quest.route == "zero":
            cnt = (10, 13, 16, 20, 24)[wave_num - 1]
        else:
            cnt = (7, 10, 12, 15, 18)[wave_num - 1] + 2 * self.stage_index
            if wave_num == 5:
                cnt += self.stage_index // 2
        self.wave_pending_spawns = cnt
        self.wave_total_spawns = max(1, cnt)
        self.wave_progress = 0.0
        self.hazard_zones.clear()
        self.wave_elites_pending = 1 if wave_num >= 4 else 0
        self.minion_spawn_timer = 0.35
        ev_cfg = self.event_mgr.maybe_trigger_for_wave(
            wave_num,
            is_boss=False,
            mode=self.selected_mode,
            stage_index=self.stage_index,
            force_storm=self.plague_summary.get("event_storm", False),
        )
        if self.quest.route=="orchard":
            orchard.begin_wave(self)
        elif self.quest.route == "zero":
            self.event_mgr.reset()
            self.stage_banner_title = phase_label(6, wave_num).upper()
            self.stage_banner_sub = "K-7  •  Aguarde a varredura" if wave_num == 5 else "CANTEIRO ZERO"
            self.stage_banner_timer = 2.4
        elif ev_cfg:
            self.sfx.play("event_start")
            self.stage_banner_title = f"EVENTO: {ev_cfg['name']}!"
            self.stage_banner_sub = ev_cfg["banner_sub"]
            self.stage_banner_timer = 3.0
        else:
            self.stage_banner_title = phase_label(self.stage_index, wave_num).upper()
            self.stage_banner_sub = f"{cfg['map_name']}  •  Derrote {cnt} inimigos!"
            self.stage_banner_timer = 2.1

        self.retry_entry = self._run_data()
        if record:
            self.checkpoint(entry=True)

    def _update_phase_hazards(self, dt):
        if self.quest.battle:
            self.quest.battle.update(self,dt)

    def _load_stage(self, stage_index, announce=True, merchant=False):
        self.stage_index = stage_index % len(self.boss_configs)
        self.rage_time = 0.
        self.register = Register() if merchant else None
        cfg = self.current_boss()
        scale_factor = (1.10 + self.stage_index * 0.18) * (1.0 + (self.loop_num - 1) * 0.65)
        if self.is_infinite_like():
            sector = infinite_wave_sector(self.infinite_wave)
            scale_factor = (1.25 + sector * 0.65 + (sector ** 1.5) * 0.25) * (1.0 + (self.loop_num - 1) * 0.65)
        self.campaign_phase = "BOSS"
        self.quest.battle = None
        self.quest.mission = "fog" if self.quest.fight == "shiitake" else None
        self.quest.crates.clear()
        self.stage_exit_open = False
        boss_hp_m = self.plague_summary.get("boss_hp_mult", 1.0) * (1.25 if self.active_relic_id == "dark_scarecrow" else 1.0)
        if self.selected_mode == "CAMPAIGN" and not self.quest.route:
            scale_factor *= 1.05 + self.stage_index * .045
        self.world_result = None
        self.world_attempt = world_trophies.Attempt() if world_trophies.eligible(self) else None
        self.duel = Duel(self,cfg["id"]) if self.selected_mode=="CAMPAIGN" else None
        self.boss_max_hp = int(cfg["hp"] * scale_factor * boss_hp_m)
        if self.duel:
            base = 1050 if cfg["id"]=="zero" else self.boss_max_hp
            reserve = 380 if self.duel.mini else 920
            self.boss_max_hp = round(base*self.duel.multiplier*1.55 + reserve)
        self.boss_hp = self.boss_max_hp
        self.final_form = None
        self.form_cycle = 0
        self.brand = (None,0)
        self.boss_took_damage = False
        self.boss_alive = True
        self.boss_x = self.WORLD_W / 2.0
        self.boss_y_base = 220.0
        self.boss_dir = random.choice([-1, 1])
        self.boss_bob_t = 0.0
        self.boss_anim_t = 0.0
        self.boss_recoil = 0.0
        self.boss_hit_flash = 0.0
        self.boss_attack_timer = 0.95
        self.boss_phase2_announced = False
        self.boss_phase2_timer = 2.0
        self.boss_wind_dir = 0
        self.boss_wind_timer = 0.0
        self.boss_clone_pos = None
        self.hazard_zones = []
        self.boss_add_timer = 4.2
        self.boss_pattern_step = 0
        self.boss_teleport_timer = 3.6

        self.projectiles.clear()
        self.player_shots.clear()
        self.minions.clear()
        self.fallen.clear()
        self.moles.clear()
        self.scythes.clear()
        self.whip_slashes.clear()
        self.spore_clouds.clear()

        if announce:
            if self.is_infinite_like():
                boss_num = infinite_wave_sector(self.infinite_wave) + 1
                self.stage_banner_title = f"ONDA {self.infinite_wave} - CHEFE #{boss_num}: {cfg['name']}!"
                self.stage_banner_sub = f"Mapa: {cfg['map_name']}  •  Derrote para evoluir!"
            else:
                loop_tag = f" (LOOP {self.loop_num})" if self.loop_num > 1 else ""
                self.stage_banner_title = f"CHEFE DA FASE {self.stage_index + 1}/6: {cfg['name']}{loop_tag}"
                self.stage_banner_sub = cfg["boss_quote"]
            if self.register:
                self.stage_banner_title = "SEU TRAPO"
                self.stage_banner_sub = "Acerte o caixa para cancelar a compra!"
            self.stage_banner_timer = 2.8

    def _start_infinite_wave(self, wave_num):
        self.infinite_wave = wave_num
        # Cadência Seraph's Last Stand: chefes nas ondas 10, 20, 30 e a cada 15 ondas depois (45, 60, 75...)
        sector = infinite_wave_sector(wave_num)
        if self.selected_mode == "INFINITE":
            inf_map = self.settings.get("infinite_map_mode", "rotate5")
            if inf_map == "rotate5":
                theme_idx = ((max(1, int(wave_num)) - 1) // 5) % len(self.boss_configs)
            else:
                try:
                    theme_idx = int(inf_map) % len(self.boss_configs)
                except (TypeError, ValueError):
                    theme_idx = sector % len(self.boss_configs)
        else:
            theme_idx = sector % len(self.boss_configs)
        self.loop_num = 1 + (sector // len(self.boss_configs))
        self.stage_index = theme_idx
        self.projectiles.clear()
        self.player_shots.clear()
        self.minions.clear()
        self.fallen.clear()
        self.moles.clear()
        self.scythes.clear()
        self.whip_slashes.clear()
        self.spore_clouds.clear()

        if is_infinite_boss_wave(wave_num):
            # Onda de Chefe!
            self.wave_pending_spawns = 0
            self.wave_elites_pending = 0
            self._load_stage(theme_idx, announce=True)
            self.voice.say(f"Onda {wave_num}! Chefe {self.current_boss()['name']}!")
        else:
            # Onda de Horda Acumulativa (5, 7, 10, 15, ... até centenas na Onda 50+!)
            self.boss_alive = False
            self.boss_hp = 0
            self.wave_pending_spawns = infinite_wave_enemy_count(wave_num)
            self.wave_total_spawns = max(1, self.wave_pending_spawns)
            self.wave_elites_pending = (
                (1 if wave_num < 12 else (2 if wave_num < 24 else 3)) if wave_num >= 4 else 0
            ) + self.extra_elite_next_wave
            self.extra_elite_next_wave = 0
            # A cada 5 ondas (5, 15, 25...), aparece o Espantalho Mercador com ofertas táticas!
            if wave_num >= 5 and wave_num % 10 == 5 and self.state == "PLAYING":
                self._open_shrine_event()
            self.minion_spawn_timer = 0.25
            cfg = self.boss_configs[theme_idx]
            nxt_boss = next_infinite_boss_wave(wave_num)
            ev_cfg = self.event_mgr.maybe_trigger_for_wave(
                wave_num,
                is_boss=False,
                mode=self.selected_mode,
                stage_index=theme_idx,
                force_storm=self.plague_summary.get("event_storm", False),
            )
            if ev_cfg:
                self.sfx.play("event_start")
                self.stage_banner_title = f"EVENTO: {ev_cfg['name']}!"
                self.stage_banner_sub = ev_cfg["banner_sub"]
                self.stage_banner_timer = 3.2
            else:
                self.stage_banner_title = f"ONDA {wave_num} - HORDA DE {self.wave_pending_spawns} INIMIGOS!"
                self.stage_banner_sub = (
                    f"{cfg['map_name']}  •  Chefe na Onda {nxt_boss}!"
                )
                self.stage_banner_timer = 2.4

    def _open_upgrade_draft(self, title, subtitle, after_callback=None, guarantee_evo=False, restored=None):
        meta_b = get_meta_bonuses(self.meta)
        choices = []
        if restored:
            choices = [ALL_CARDS_BY_ID[k] for k in restored["draft"][:3]
                       if k in ALL_CARDS_BY_ID and not ALL_CARDS_BY_ID[k].get("is_evolution")]
        if not choices:
            choices = self.build.roll_choices(3, rare_luck_mult=meta_b["rare_luck_mult"], guarantee_evo=guarantee_evo)
        if not choices:
            if after_callback:
                after_callback()
            return
        self.draft_ready = pygame.time.get_ticks() + 380
        self.draft_wait_release = pygame.mouse.get_pressed()[0]
        self.draft_pressed = None
        self.draft_keyboard = False
        self.draft_ui.hover_vals = [0.0]*3
        self.draft_ui.discovered = set(self.meta["discovered_evolutions"])
        self.draft_choices = choices
        self.draft_title = title
        self.draft_subtitle = subtitle
        self.draft_rerolls = 0 if self.active_relic_id == "chaos_seed" else (1 + meta_b["bonus_rerolls"])
        if restored:
            self.draft_rerolls = restored.get("rerolls", self.draft_rerolls)
        self.draft_focus_idx = 0
        self.draft_after_callback = after_callback
        self.state = "UPGRADE_DRAFT"
        self.sfx.play("draft")
        self.checkpoint()

    def _select_upgrade(self, idx):
        if idx < 0 or idx >= len(self.draft_choices):
            return
        upg = self.draft_choices[idx]
        uid = upg["id"]
        if upg.get("is_bonus"):
            if uid == "bonus_heal":
                if self.lives < self.max_lives:
                    self.lives += 1
                self.has_shield = True
                self.sfx.play("level_up")
                self.floating_texts.append(
                    FloatingText(self.player_x, self.player_y - 125, "POÇÃO DA HORTA! +VIDA & ESCUDO!", COL_GREEN_LIGHT, self.font_float)
                )
            elif uid == "bonus_spoils":
                sp = int(upg.get("spoils_extra", 25))
                grant_instant_spoils(self.meta, sp)
                self.run_bonus_spoils += sp
                self.meta = save_meta_progress(self.meta)
                self.sfx.play("golden")
                self.floating_texts.append(
                    FloatingText(self.player_x, self.player_y - 125, f"+{sp} ESPÓLIOS!", COL_GOLD, self.font_float)
                )
            elif uid == "bonus_super":
                self.super_charge = self.super_max
                self.add_score(400, self.player_x, self.player_y - 100, label="+400 ENERGIA SOLAR!", color=COL_GOLD, apply_combo=False)
                self.sfx.play("level_up")
                self.floating_texts.append(
                    FloatingText(self.player_x, self.player_y - 128, "ESPECIAL 100%!", COL_GOLD, self.font_float)
                )
            cb = self.draft_after_callback
            self.draft_after_callback = None
            self.state = "PLAYING"
            if cb:
                cb()
            self.checkpoint()
            return

        is_evo = bool(upg.get("is_evolution", False))
        new_lv = self.build.add(uid)

        if is_evo:
            record_evolution_discovered(self.meta, uid)
            add_meta_stat(self.meta, "evolutions_forged", 1)
            self.meta = save_meta_progress(self.meta)
            self.sfx.play("boss_defeat")
            self.shake_timer = max(self.shake_timer, 0.25)
            self.shake_intensity = max(self.shake_intensity, 6)
            self.spawn_burst(self.player_x, self.player_y - 68, [COL_GOLD, COL_RED_LIGHT, COL_WHITE], count=28, speed_max=6.8, size=6)
            self.floating_texts.append(
                FloatingText(self.player_x, self.player_y - 135, f">> FUSÃO: {upg['name'].upper()}! <<", COL_GOLD, self.font_float, life=1.5, pop_scale=1.35)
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
        if self.campaign_phase == "EXIT" and self.selected_mode == "CAMPAIGN":
            self.story_menu.unlock_world(self)
        self.checkpoint()

    def current_boss(self):
        if self.quest.fight:
            return self.cast[self.quest.fight]
        if self.quest.route in ("zero","orchard"):
            return self.cast[self.quest.route]
        if self.register is not None:
            return self.merchant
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

    def _go_to_campaign_map(self):
        if self.pending_post:
            scene = self.pending_post
            self.pending_post = None
            self._scene(scene)
        self.checkpoint()
        self.dialogue_voice.stop()
        self.sfx.set_dynamic_layer(None)
        self.sfx.set_biome_ambience(None)
        self.pause_confirm_menu = self.pause_confirm_give_up = False
        self.story_menu.open(self)
        if self.quest.route=="orchard":
            self.story_menu.orchard = orchard.phase(self)
        self._sync_campaign_music()
        self.sfx.play("click")

    def _go_to_menu(self):
        if self.state == "PAUSED":
            self.checkpoint()
        self.music.stop()
        self.sfx.set_dynamic_layer(None)
        self._restore_daily_skin()
        self.save_summary = load_game_state()
        self.state = "MENU"

    def checkpoint(self, entry=False):
        if self.selected_mode != "CAMPAIGN" or self.lives <= 0 or self.pending_post:
            return
        data = self._run_data()
        if self.retry_entry:
            data["retry_entry"] = self.retry_entry
        if self.state == "STORY_CUTSCENE":
            data["scene"] = self.scene_key
            data["line"] = self.scene_line
        if self.campaign_phase=="BOSS" and not self.boss_alive:
            scene = getattr(self,"scene_key","")
            ending = (scene.startswith(("post","won","zero_end","melon_end","orchard_end","orchard_song"))
                      or scene in ("fair","signal","true_end"))
            if self.state=="STORY_CUTSCENE" and ending:
                data["after"] = scene
            elif ending:
                data["boss_defeated"] = True
            else:
                return
        if (self.state == "UPGRADE_DRAFT" or (self.inventory and self.inventory.return_state == "UPGRADE_DRAFT")) and not self.draft_after_callback:
            data["draft"] = [choice["id"] for choice in self.draft_choices]
            data["rerolls"] = self.draft_rerolls
        self.story_menu.write(self, data, entry)

    def _run_data(self):
        return {
            "player_name": self.player_name,
            "selected_mode": self.selected_mode,
            "stage_index": self.stage_index,
            "campaign_wave": self.campaign_wave,
            "campaign_phase": self.campaign_phase,
            "no_dash_contract": self.no_dash_contract,
            "walkway": self.walkway.dump(self) if self.walkway else None,
            "merchant": self.register is not None,
            "attempt": self.attempt.dump() if self.attempt else None,
            "path_pending": self.path_pending,
            "replay": self.run_replay,
            "player_x": round(self.player_x,1),
            "register_state": {
                "remaining":self.register.remaining, "cooldown":self.register.cooldown,
                "buff":self.register.buff, "index":self.register.index, "center":self.register.rect.center,
            } if self.register else None,
            "chests": [
                {"x":round(chest.x,1),"boss":chest.is_boss,"exit":bool(chest.after_callback)}
                for chest in self.arena_chests if self.selected_mode=="CAMPAIGN"
            ],
            "map_seed": self.map_seed, "map_event": self.map_event,
            "trail": self.trail,
            "wave_size": self.wave_total_spawns,
            "remaining": self.wave_pending_spawns + sum(getattr(m,"rebel",-1)<4 for m in self.minions),
            "seal_used": self.seal_used,
            "seal_hp": next((m.hp for m in self.minions if getattr(m,"rebel",-1)>=4),0),
            "elites_left": self.wave_elites_pending + sum(m.is_elite for m in self.minions),
            "mission_left": self.quest.remaining,
            "battle": self.quest.battle.dump() if self.quest.battle else None,
            "guide": getattr(self.quest,"guide",0),
            "crates": [box.centerx for box in self.quest.crates],
            "route": self.quest.route,
            "orchard_chest": self.quest.chest_claimed,
            "orchard_nodes": self.quest.nodes, "orchard_passage": self.quest.passage,
            "fight": self.quest.fight,
            "comfort": self.quest.comfort,
            "pilot": self.quest.pilot,
            "pieces": {str(m.piece): m.hp for m in self.minions if hasattr(m, "piece")},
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
            "run_bonus_spoils": self.run_bonus_spoils,
            "run_elites_killed": self.run_elites_killed,
            "run_chests_opened": self.run_chests_opened,
            "elites_since_chest": self.elites_since_chest,
            "bosses_since_chest": self.bosses_since_chest,
            "world_attempt":self.world_attempt.dump() if self.world_attempt else None,
            "world_result":self.world_result if self.pending_post or not self.boss_alive else None,
            "weather":self.weather.dump(),
            "boss_hp": self.boss_hp if self.boss_alive else 0,
            "build_levels": dict(self.build.levels),
            "consumed_upgrades": sorted(self.build.consumed_upgrades),
            "evolutions": sorted(self.build.evolutions),
            "garden_seeds": self.garden_seeds,
            "garden_water": self.garden_water,
            "selected_plant_idx": self.selected_plant_idx,
            "active_relic_id": self.active_relic_id,
            "active_plague_levels": dict(self.active_plague_levels),
            "garden_beds": [
                {"plant_type": b.plant_type, "growth": round(b.growth, 2)}
                for b in self.garden_beds
            ],
        }

    def save_current_game(self):
        self.checkpoint()
        if not self.run_replay and self.quest.route!="orchard":
            self.save_summary = save_game_state(self._run_data())
        self.pause_feedback = "JOGO SALVO COM SUCESSO!"
        self.pause_feedback_timer = 2.4
        self.sfx.play("draft")

    def continue_saved_game(self, data=None):
        if data is None:
            data = load_game_state()
        if data and data.get("route") and not available(self.meta,data["route"]):
            self.story_menu.open(self)
            from continuations import focus
            self.story_menu.extra=focus(self.meta)
            return
        if not data:
            self.save_summary = None
            self.menu_feedback = "Nenhum jogo salvo encontrado!"
            self.menu_feedback_timer = 2.8
            self.sfx.play("hit")
            return
        self.selected_mode = data.get("selected_mode","CAMPAIGN")
        self.player_name = (str(data.get("player_name", "Jogador")).strip() or "Jogador")[:16]
        self.state = "PLAYING"
        self._init_run_state(keep_score=False, next_loop=False, show_story=False)

        self.weather=harvest_weather.Weather(data.get("weather"))
        self.no_dash_contract = data.get("no_dash_contract") is True
        self.run_replay = bool(data.get("replay") or data.get("replay_boss"))
        self.map_seed = data.get("map_seed", self.map_seed)
        self.map_event = data.get("map_event")
        self.loop_num = max(1, int(data.get("loop_num", 1)))
        self.max_lives = max(1, min(9, int(data.get("max_lives", self.BASE_MAX_LIVES))))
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
        self.run_bonus_spoils = max(0, int(data.get("run_bonus_spoils", 0)))
        self.run_elites_killed = max(0, int(data.get("run_elites_killed", 0)))
        self.run_chests_opened = max(0, int(data.get("run_chests_opened", 0)))
        self.elites_since_chest = max(0, int(data.get("elites_since_chest", 0)))
        self.bosses_since_chest = max(0, int(data.get("bosses_since_chest", 0)))
        self.garden_seeds = max(0, min(9, int(data.get("garden_seeds", 1 if self.is_roguelike_mode() else 0))))
        self.garden_water = max(0, min(9, int(data.get("garden_water", 0))))
        self.selected_plant_idx = int(data.get("selected_plant_idx", 0)) % len(PLANT_ORDER)
        saved_beds = data.get("garden_beds", [])
        if isinstance(saved_beds, list):
            for idx, b_data in enumerate(saved_beds[: len(self.garden_beds)]):
                if isinstance(b_data, dict):
                    pt = b_data.get("plant_type")
                    if pt in PLANT_DEFS:
                        self.garden_beds[idx].plant(pt)
                        self.garden_beds[idx].growth = max(0.0, min(100.0, float(b_data.get("growth", 0.0))))

        self.build.reset()
        self.build.has_relic_air_jump = self.active_relic_id == "spring_boots"
        saved_lvls = data.get("build_levels", {})
        if isinstance(saved_lvls, dict):
            for uid, lv in saved_lvls.items():
                if uid in UPGRADE_BY_ID:
                    self.build.levels[uid] = max(1, min(UPGRADE_BY_ID[uid]["max_level"], int(lv)))
        saved_consumed = data.get("consumed_upgrades", [])
        if isinstance(saved_consumed, list):
            for cid in saved_consumed:
                if cid in UPGRADE_BY_ID:
                    self.build.consumed_upgrades.add(cid)
                    self.build.levels.pop(cid, None)
        saved_evos = data.get("evolutions", [])
        if isinstance(saved_evos, list):
            for eid in saved_evos:
                if eid in EVOLUTION_BY_ID:
                    self.build.add(eid)

        st_idx = max(0, min(len(self.boss_configs) - 1, int(data.get("stage_index", 0))))
        if data.get("active_relic_id") in RELIC_BY_ID:
            self.active_relic_id = data["active_relic_id"]
            self.build.has_relic_air_jump = self.active_relic_id == "spring_boots"
        if isinstance(data.get("active_plague_levels"), dict):
            self.active_plague_levels = dict(data["active_plague_levels"])
            self.plague_summary = compute_plague_summary(self.active_plague_levels if self.is_roguelike_mode() else {})
        if self.is_infinite_like():
            iw = max(1, int(data.get("infinite_wave", 1)))
            self._start_infinite_wave(iw)
            if is_infinite_boss_wave(iw) and int(data.get("boss_hp", 0)) > 0:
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
            route = data.get("route")
            fight = data.get("fight")
            if available(self.meta, route):
                self.quest.set_route(self, route)
            walkway = data.get("walkway")
            if cph == "TRAVEL" and isinstance(walkway, dict) and walkway.get("destination") in DESTINATIONS:
                self.trail = data.get("trail")
                self._enter_walkway(walkway["destination"], walkway)
            elif self.quest.route and fight == self.quest.route:
                self.quest.start(self, fight)
                self.boss_hp = max(1, min(self.boss_max_hp, int(data.get("boss_hp", 1))))
                if fight == "zero" and data.get("comfort"):
                    self.quest.special_damage(self, self.boss_hp)
                if fight == "melon" and cph == "SLICES":
                    self.boss_alive = False
                    self.quest.split = True
                    self.campaign_phase = "SLICES"
                    self.spawn_slices(data.get("pieces", {}))
            elif cph == "BOSS" and fight == KINDS[st_idx]:
                self.quest.start(self, fight)
                self.quest.pilot = bool(data.get("pilot"))
                self.boss_hp = max(1, min(self.boss_max_hp, int(data.get("boss_hp", 1))))
            elif cph == "BOSS":
                self._load_stage(st_idx, announce=True, merchant=st_idx == 5 and data.get("merchant", False))
                if self.world_attempt and not data.get("replay_boss"):
                    self.world_attempt=world_trophies.Attempt(data.get("world_attempt"))
                if not data.get("replay_boss") and int(data.get("boss_hp", 0)) > 0:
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
                self._start_campaign_wave(cw, record=False)
                self.trail = data.get("trail")
                self.seal_used = bool(data.get("seal_used"))
                if self.seal_used and data.get("seal_hp",0)>0 and cw in (3,5) and not self.quest.route:
                    revolt.spawn(self,MinionEnemy,4 if cw==3 else 5,data["seal_hp"])
                self.wave_pending_spawns = max(0,int(data.get("remaining",self.wave_pending_spawns)))
                size = data.get("wave_size")
                if type(size) is int and self.wave_pending_spawns <= size <= 100 and size:
                    self.wave_total_spawns = size
                self.wave_elites_pending = max(0,int(data.get("elites_left",self.wave_elites_pending)))
                if self.quest.route=="orchard":
                    total=len(orchard.GATES[orchard.phase(self)])
                    self.quest.nodes=max(0,min(total,int(data.get("orchard_nodes",0))))
                    self.quest.orchard_blocked=bool(cw%2 and self.quest.nodes<total)
                    self.quest.passage=bool(data.get("orchard_passage"))
                    self.quest.chest_claimed=bool(data.get("orchard_chest"))
                if self.quest.battle:
                    self.quest.battle.restore(data.get("battle"))
                self.quest.remaining = data.get("mission_left",self.quest.remaining)
                self.quest.guide = data.get("guide",self.quest.guide)
                if "crates" in data:
                    self.quest.crates = [b for b in self.quest.crates if b.centerx in data["crates"]]

        self.state = "PLAYING"
        if self.selected_mode == "CAMPAIGN":
            if not self.walkway and "player_x" in data:
                self._place_walker(max(38,min(self.WORLD_W-38,float(data["player_x"]))))
            register = data.get("register_state")
            if self.register and isinstance(register,dict):
                self.register.remaining = max(0.,float(register.get("remaining",0.)))
                self.register.cooldown = max(0.,float(register.get("cooldown",2.5)))
                self.register.buff = max(0.,float(register.get("buff",0.)))
                self.register.index = max(-1,min(2,int(register.get("index",-1))))
                self.register.rect.center = register.get("center",self.register.rect.center)
            for item in data.get("chests",[]):
                x = max(90,min(self.WORLD_W-90,float(item["x"])))
                callback = (lambda:self._enter_walkway("world")) if item.get("exit") else None
                chest = ArenaChest(x,self._find_safe_floor_y(x),is_boss=item.get("boss",False),after_callback=callback)
                chest.landed = True
                self.arena_chests.append(chest)
            if isinstance(data.get("retry_entry"),dict):
                self.retry_entry = data["retry_entry"]
            if data.get("boss_defeated"):
                self.boss_alive = False
                self.duel = None
                self.stage_clear_timer = .6
            self.attempt = None
            if self.quest.route not in ("melon","orchard"):
                self.attempt = stars.Attempt(self,eligible=bool(data.get("fresh_phase")))
                if data.get("replay_boss"):
                    self.attempt.finished = True
                elif not data.get("fresh_phase"):
                    self.attempt.restore(data.get("attempt"))
            scene = data.get("after") or data.get("scene")
            result=data.get("world_result")
            if (isinstance(result,(tuple,list)) and len(result)==6 and result[0]==st_idx
                    and scene==f"post{st_idx+1}" and result[1] in ("S","A","B","C")
                    and all(type(n) is int and n>=0 for n in result[3:])):
                self.world_result=tuple(result)
            if data.get("path_pending"):
                self.story_menu.crossroads(self)
            elif scene in SCENES:
                if data.get("after"):
                    self.boss_alive = False
                    self.stage_clear_timer = .6
                self.scene_key = scene
                self.scene_line = min(len(SCENES[scene])-1, max(0, int(data.get("line", 0))))
                self.state = "STORY_CUTSCENE"
                self._show_line()
            elif data.get("draft"):
                self._open_upgrade_draft(f"SUBIU PARA O NÍVEL {self.xp_level}!", "Escolha uma carta", restored=data)
        self.best_score = get_best_score()
        self.sfx.play("level_up")
        self._sync_campaign_music()

    def _retry_campaign_section(self):
        entry = self.retry_entry
        if entry is None:
            entry = self._run_data()
            for key in ("remaining","elites_left","mission_left","guide","crates","battle","chests",
                        "seal_used","seal_hp","attempt"):
                entry.pop(key,None)
            if self.campaign_phase=="BOSS":
                entry["boss_hp"] = self.boss_max_hp
        self.continue_saved_game(dict(entry,lives=entry["max_lives"],replay=self.run_replay,
                                      retry_entry=entry,fresh_phase=self.campaign_phase=="WAVES"))
        self.checkpoint()

    def start_new_game(self, continue_loop=False):
        if self.state=="VICTORY" and self.quest.route=="orchard" and continue_loop:
            self.story_menu.open(self)
            self.story_menu.orchard=2
            return
        if self.selected_mode == "CAMPAIGN" and self.state == "MENU":
            self.story_menu.open(self)
            return
        if self.selected_mode=="CAMPAIGN" and self.state in ("GAME_OVER","PAUSED") and not continue_loop:
            self._retry_campaign_section()
            return
        if self.quest.route and self.state=="VICTORY" and not continue_loop:
            phase = phase_number(self.campaign_wave)-1
            if self.quest.route=="orchard" and self.state!="VICTORY":
                start=self.story_menu.data.get("orchard_starts",{}).get(str(phase))
                if start:
                    self.continue_saved_game(start)
                    return
            saved = self.story_menu.data.get("zero_starts",{}).get(str(phase))
            if self.quest.route=="zero" and saved and self.state!="VICTORY":
                self.continue_saved_game(dict(saved,fresh_phase=True))
            else:
                self.start_challenge(self.quest.route)
            return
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
            if self.selected_mode == "DAILY":
                self.voice.say(f"Desafio Diário! Boa sorte, {self.player_name}!")
            elif self.selected_mode == "INFINITE":
                self.voice.say(f"Sobrevivência infinita! Boa sorte, {self.player_name}!")
            else:
                self.voice.say(self.current_boss()["voice"])
        self._sync_campaign_music()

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
        extra_sp_m = self.plague_summary.get("spoils_mult", 1.0) * self._relic_spoils_mult()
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
            extra_spoils_mult=extra_sp_m,
        )
        self.last_run_spoils = res
        gained = res["total"]
        self.meta["spoils"] = int(self.meta.get("spoils", 0)) + gained
        self.meta["total_spoils_earned"] = int(self.meta.get("total_spoils_earned", 0)) + gained
        self.meta["runs_played"] = int(self.meta.get("runs_played", 0)) + 1
        add_play_time(self.meta, self.run_elapsed_seconds)
        self.run_elapsed_seconds = 0.0
        if self.is_infinite_like():
            record_skin_best_wave(self.meta, self.player_skin_id, self.infinite_wave)
        if self.selected_mode == "INFINITE":
            self.meta["best_infinite_wave"] = max(int(self.meta.get("best_infinite_wave", 0)), self.infinite_wave)
        elif self.selected_mode == "DAILY" and self.daily_info:
            _nb, d_bonus = record_daily_run(self.meta, self.daily_info["date_str"], self.score, self.infinite_wave)
            if d_bonus > 0:
                res["total"] += d_bonus
                self.last_run_spoils = res
        self.meta = save_meta_progress(self.meta)

    def trigger_game_over(self, gave_up=False):
        self.music.stop()
        self.sfx.set_dynamic_layer(None)
        self.sfx.set_biome_ambience(None)
        self.after_training = None
        self.last_run_gave_up = bool(gave_up)
        self.pause_confirm_give_up = False
        if not self.run_replay and (not self.quest.route or (self.save_summary or {}).get("route")==self.quest.route):
            clear_save_game()
            self.save_summary = None
        self.sfx.play("gameover")
        self._save_run_record()
        self._award_run_spoils(victory=False)
        self._check_achievements(victory=False)
        self._restore_daily_skin()
        self.state = "GAME_OVER"
        if self.is_new_record:
            self.voice.say(f"Novo recorde! {self.score} pontos!")
        elif gave_up:
            self.voice.say(f"Retirada tática! Você garantiu {self.score} pontos.")
        else:
            self.voice.say(f"Fim de jogo! Você fez {self.score} pontos.")

    def trigger_victory(self):
        self.music.stop()
        self.sfx.set_dynamic_layer(None)
        self.sfx.set_biome_ambience(None)
        self.last_run_gave_up = False
        if not self.run_replay and (not self.quest.route or (self.save_summary or {}).get("route")==self.quest.route):
            clear_save_game()
            self.save_summary = None
        self.sfx.play("boss_defeat")
        self._save_run_record()
        self._award_run_spoils(victory=True)
        self._check_achievements(victory=True)
        self._restore_daily_skin()
        self.state = "VICTORY"
        self.voice.say(f"Vitória! Parabéns {self.player_name}, você salvou a horta com {self.score} pontos!")

    def spawn_burst(self, x, y, colors, count=14, speed_min=1.5, speed_max=5.5, size=6):
        if not self.settings.get("particles_enabled", True):
            return
        q = self.settings.get("graphics_quality", "high")
        q_mult = {"low": 0.45, "medium": 0.85, "high": 1.0, "ultra": 1.4}.get(q, 1.0)
        q_cap = {"low": 90, "medium": 170, "high": 220, "ultra": 320}.get(q, 220)
        eff_count = max(1, int(round(count * q_mult)))
        for _ in range(eff_count):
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
        if len(self.particles) > q_cap:
            del self.particles[: len(self.particles) - q_cap]

    def _get_vignette_surface(self, strength):
        key = int(strength)
        surf = self._vignette_cache.get(key)
        if surf is not None:
            return surf
        # Gera vinheta radial sedosa em baixa resolução e faz smoothscale uma única vez (zero faixas/banding!)
        sw, sh = 160, 90
        small = pygame.Surface((sw, sh), pygame.SRCALPHA)
        cx, cy = sw * 0.5, sh * 0.5
        for y in range(sh):
            dy = (y - cy) / cy
            dy2 = dy * dy
            for x in range(sw):
                dx = (x - cx) / cx
                dist = math.sqrt(dx * dx + dy2)
                if dist > 0.62:
                    t_v = min(1.0, (dist - 0.62) / 0.78)
                    a = int(strength * (t_v * t_v))
                    if a > 0:
                        small.set_at((x, y), (8, 6, 16, a))
        surf = pygame.transform.smoothscale(small, (self.WORLD_W, self.WORLD_H))
        self._vignette_cache[key] = surf
        return surf

    def _draw_graphics_quality_fx(self, world, t_now):
        """Efeitos visuais atmosféricos controlados pela Qualidade Gráfica (BAIXO / MÉDIO / ALTO / ULTRA)."""
        q = self.settings.get("graphics_quality", "high")
        if q in ("low", "medium"):
            return
        is_ultra = q == "ultra"
        # Paleta de iluminação atmosférica por bioma
        biome_rays = [
            (255, 240, 168),  # 0: Horta Ensolarada (raios dourados)
            (255, 198, 126),  # 1: Entardecer (âmbar quente)
            (158, 186, 255),  # 2: Noite Lunar (luar azulado)
            (178, 134, 255),  # 3: Caverna / Místico (violeta)
            (255, 132, 84),   # 4: Vulcão / Estufa Quente (brasa)
            (132, 238, 255),  # 5: Reino Cristalino (aurora ciano)
        ]
        ray_col = biome_rays[self.stage_index % len(biome_rays)]

        # 1. Feixes de luz (God Rays) suaves descendo do topo
        ray_surf = pygame.Surface((self.WORLD_W, self.WORLD_H), pygame.SRCALPHA)
        ray_count = 5 if is_ultra else 3
        ray_alpha = 26 if is_ultra else 16
        for i in range(ray_count):
            base_x = int((self.WORLD_W / (ray_count + 1)) * (i + 1) + math.sin(t_now * 0.45 + i * 1.7) * 48)
            w_top = 62 if is_ultra else 48
            w_bot = 165 if is_ultra else 125
            pts = [
                (base_x - w_top // 2, 0),
                (base_x + w_top // 2, 0),
                (base_x + 110 + w_bot // 2, self.GROUND_Y),
                (base_x + 110 - w_bot // 2, self.GROUND_Y),
            ]
            pygame.draw.polygon(ray_surf, (*ray_col, ray_alpha), pts)
        if is_ultra:
            # Brilho sutil de horizonte no ULTRA
            hz = pygame.Surface((self.WORLD_W, 110), pygame.SRCALPHA)
            for hy in range(110):
                ha = int(28 * (1.0 - hy / 110.0))
                pygame.draw.line(hz, (*ray_col, ha), (0, 109 - hy), (self.WORLD_W, 109 - hy))
            ray_surf.blit(hz, (0, max(0, self.GROUND_Y - 110)))
        world.blit(ray_surf, (0, 0))

        # 2. Pólen / Vagalumes atmosféricos em paralaxe
        mote_count = 30 if is_ultra else 14
        for i in range(mote_count):
            mx = int((i * 97 + t_now * (14 + (i % 5) * 6) + math.sin(t_now * 1.2 + i) * 28) % self.WORLD_W)
            my = int(84 + ((i * 53 + math.cos(t_now * 0.9 + i * 1.3) * 32) % max(100, self.GROUND_Y - 110)))
            tw = 0.45 + 0.55 * abs(math.sin(t_now * 2.2 + i * 0.8))
            mr = 3 if (is_ultra and i % 3 == 0) else 2
            ms = pygame.Surface((mr * 4, mr * 4), pygame.SRCALPHA)
            pygame.draw.circle(ms, (*ray_col, int(90 * tw)), (mr * 2, mr * 2), mr * 2)
            pygame.draw.circle(ms, (255, 255, 240, int(190 * tw)), (mr * 2, mr * 2), max(1, mr - 1))
            world.blit(ms, (mx - mr * 2, my - mr * 2))

        # 3. Bloom / Halo luminoso suave em projéteis, gemas e coletáveis (exclusivo ULTRA)
        if is_ultra:
            bloom = pygame.Surface((self.WORLD_W, self.WORLD_H), pygame.SRCALPHA)
            for ps in self.player_shots[:32]:
                pcol = ps.trail_colors[0] if getattr(ps, "trail_colors", None) else ray_col
                pygame.draw.circle(bloom, (*pcol, 42), (int(ps.x), int(ps.y)), 18)
            for gem in self.xp_gems[:24]:
                pygame.draw.circle(bloom, (84, 245, 255, 38), (int(gem.x), int(gem.y)), 15)
            for col_it in self.collectibles[:12]:
                pygame.draw.circle(bloom, (255, 224, 96, 44), (int(col_it.x), int(col_it.y)), 22)
            world.blit(bloom, (0, 0))

        # 4. Vinheta cinematográfica suave (em cache p/ manter 60 FPS)
        vig_strength = 92 if is_ultra else 54
        world.blit(self._get_vignette_surface(vig_strength), (0, 0))

    def _trigger_hitstop(self, duration):
        if self.settings.get("animations_enabled", True) and self.settings.get("duel_pause",True):
            self.hitstop_timer = max(self.hitstop_timer, min(0.045, float(duration)))

    def _spawn_damage_number(self, x, y, dmg, is_crit=False, tag=None, color=COL_WHITE):
        if tag or is_crit:
            txt = f"{tag} -{dmg}!" if tag else f"CRÍTICO -{dmg}!"
            col = COL_GOLD if is_crit and not tag else color
            font = self.font_h2 if tag else self.font_float
            self.floating_texts.append(
                FloatingText(
                    x,
                    y - 12,
                    txt,
                    col,
                    font,
                    life=0.72,
                    vy=-62,
                    vx=random.uniform(-22, 22),
                    pop_scale=1.35,
                )
            )
        elif len(self.floating_texts) < 34:
            self.floating_texts.append(
                FloatingText(
                    x + random.uniform(-10, 10),
                    y - 8,
                    f"-{dmg}",
                    color,
                    self.font_small,
                    life=0.38,
                    vy=-44,
                    vx=random.uniform(-18, 18),
                )
            )

    def _spawn_dash_leaves(self, direction, count=4):
        if not self.settings.get("particles_enabled", True):
            return
        leaf_cols = ((82, 198, 62), (134, 232, 82), (242, 208, 64))
        for _ in range(count):
            self.particles.append(
                Particle(
                    self.player_x + random.uniform(-12, 12),
                    self.player_y - random.uniform(18, 56),
                    -direction * random.uniform(1.4, 3.4),
                    random.uniform(-1.8, -0.2),
                    random.choice(leaf_cols),
                    random.randint(5, 7),
                    random.uniform(0.36, 0.62),
                    gravity=0.06,
                    shape="leaf",
                    sway=0.75,
                    phase=random.uniform(0.0, math.tau),
                )
            )
        if len(self.particles) > 200:
            del self.particles[: len(self.particles) - 200]

    def _spawn_landing_dust(self, y_surf, fall_vy):
        self.motion.land = .16 if fall_vy>420 else .09
        if not self.settings.get("particles_enabled", True) or fall_vy <= 180:
            return
        dust_cols = ((188, 154, 114), (225, 208, 175), (160, 126, 90))
        cnt = 3 if fall_vy > 420 else 2
        for side in (-1, 1):
            for _ in range(cnt):
                self.particles.append(
                    Particle(
                        self.player_x + side * random.uniform(4, 14),
                        y_surf - 3,
                        side * random.uniform(1.4, 3.3),
                        random.uniform(-1.3, -0.35),
                        random.choice(dust_cols),
                        random.randint(4, 6),
                        random.uniform(0.24, 0.42),
                        gravity=0.08,
                    )
                )
        if len(self.particles) > 200:
            del self.particles[: len(self.particles) - 200]

    def _open_chest_roulette(self, chest):
        if chest in self.arena_chests:
            self.arena_chests.remove(chest)
        skin_proj = get_skin_info(self.player_skin_id)["projectile"]
        extra_sp_m = self.plague_summary.get("spoils_mult", 1.0) * self._relic_spoils_mult()
        rewards, spoils_bonus = self.chest_ui.roll_rewards(
            self.build,
            self.meta,
            is_boss=chest.is_boss,
            skin_spoils_mult=skin_proj.get("spoils_mult", 1.0) * self.event_mgr.spoils_mult * extra_sp_m,
        )
        self.chest_ui.open(rewards, spoils_bonus, is_boss=chest.is_boss, after_callback=chest.after_callback)
        self.state = "CHEST_ROULETTE"
        self.sfx.play("draft")

    def _apply_chest_rewards(self):
        if self.chest_ui.applied:
            return
        self.chest_ui.applied = True
        if self.quest.route=="orchard":
            self.quest.chest_claimed=True
        if self.active_relic_id=="brass_key":
            self.has_shield=True
            self.add_super_charge(25)
            self.quest.say("Chave de Latão  •  Escudo e carga da Ultimate",2.5)
        rewards = self.chest_ui.rewards
        extra_sp = 0
        evo_forged = False

        for rew in rewards:
            if rew.get("is_bonus"):
                extra_sp += int(rew.get("spoils_extra", 35))
                continue
            uid = rew["id"]
            self.build.add(uid)
            if rew.get("is_evolution"):
                evo_forged = True
                self.run_fusions_count += 1
                record_evolution_discovered(self.meta, uid)
                add_meta_stat(self.meta, "evolutions_forged", 1)
            elif uid == "max_hp":
                self.max_lives = min(9, self.max_lives + 1)
                self.lives = min(self.max_lives, self.lives + 1)
            elif uid == "regen_shield" and not self.has_shield:
                self.has_shield = True

        if extra_sp > 0:
            self.chest_ui.spoils_bonus += extra_sp
        total_sp = int(self.chest_ui.spoils_bonus)
        grant_instant_spoils(self.meta, total_sp)
        self.run_bonus_spoils += total_sp
        self.run_chests_opened += 1
        add_meta_stat(self.meta, "chests_opened", 1)
        if len(rewards) >= 3:
            add_meta_stat(self.meta, "jackpots", 1)
        self.meta = save_meta_progress(self.meta)
        self._check_achievements()

        if len(rewards) >= 2 or evo_forged:
            self.sfx.play("jackpot")
            self.shake_timer = max(self.shake_timer, 0.25)
            self.shake_intensity = max(self.shake_intensity, 6)
            if evo_forged:
                self.spawn_burst(self.player_x, self.player_y - 68, [COL_GOLD, COL_GREEN_LIGHT, COL_WHITE], count=26, speed_max=6.5, size=6)
                self.floating_texts.append(
                    FloatingText(self.player_x, self.player_y - 135, "FUSÃO FORJADA! +1 ESPAÇO LIBERADO!", COL_GOLD, self.font_float, life=1.6, pop_scale=1.3)
                )
        else:
            self.sfx.play("chest_open")

    def add_score(self, base_points, x, y, label=None, color=COL_GOLD, apply_combo=True):
        mult = self.get_combo_multiplier() if apply_combo else 1
        fever_mult = 1.25 if self.combo_fever_active else 1.0
        plague_m = self.plague_summary.get("score_mult", 1.0)
        gained = int(round(base_points * mult * self.build.score_mult * fever_mult * plague_m))
        self.score += gained
        if self.attempt and not self.walkway:
            self.attempt.count("score",gained)
        self.score_pop = 0.22
        if self.score > self.best_score:
            self.best_score = self.score
        txt = label if label else (f"+{gained} (x{mult})" if mult > 1 else f"+{gained}")
        self.floating_texts.append(FloatingText(x, y, txt, color, self.font_float))

    def add_super_charge(self, amount):
        was_full = self.super_charge >= self.super_max
        meta_mult = get_meta_bonuses(self.meta)["super_charge_mult"]
        if self.selected_mode=="CAMPAIGN" and stars.total(self)>=6:
            meta_mult *= 1.08
        self.super_charge = min(self.super_max, self.super_charge + amount * self.build.super_charge_mult * meta_mult)
        if not was_full and self.super_charge >= self.super_max:
            self.floating_texts.append(
                FloatingText(self.player_x, self.player_y - 128, "ESPECIAL PRONTO! [E]", COL_GOLD, self.font_float)
            )
            self.sfx.play("golden")

    def _crystal_relics(self):
        self.dash_cooldown = max(0, self.dash_cooldown - self.build.crystal_refund)
        if self.build.lv("dew"):
            self.add_super_charge(self.build.lv("dew"))
        if not self.build.has_evo("evo_rain"):
            return
        x, y = self.player_x, self.player_y - 45
        self.projectiles[:] = [p for p in self.projectiles if p.warning_time > 0 or
                               not p.destructible or math.hypot(p.x - x, p.y - y) > 115]
        if self.settings.get("particles_enabled", True):
            self.explosions.append(ExplosionRing(x, y, 115, color=COL_CYAN, life=.22))

    def add_xp(self, amount):
        if not self.is_roguelike_mode() or self.transition_active or self.state != "PLAYING":
            return
        xp_mult = get_meta_bonuses(self.meta)["xp_mult"] * (0.85 if self.active_relic_id == "dew_chalice" else 1.0)
        if self.selected_mode=="CAMPAIGN" and stars.total(self)>=30:
            xp_mult *= 1.08
        if self.campaign_phase == "WAVES":
            xp_mult *= {"wild":1.5,"trial":2}.get(self.trail,1)
        gained_xp = int(round(amount * xp_mult * self.event_mgr.xp_mult))
        self.xp += gained_xp
        # Sinergia Chapéu de Palha (Colheita Farta): XP carrega +20% mais Ultimate!
        if self.player_skin_id == "straw_farmer":
            self.add_super_charge(max(0.4, gained_xp * 0.08))
        if self.build.has_evo("evo_fortune_vortex"):
            self.vortex_xp_bank += gained_xp
            if self.vortex_xp_bank >= 55:
                packs = self.vortex_xp_bank // 55
                self.vortex_xp_bank %= 55
                sp_gain = packs * 2
                grant_instant_spoils(self.meta, sp_gain)
                self.run_bonus_spoils += sp_gain
                self.meta = save_meta_progress(self.meta)
                self.floating_texts.append(
                    FloatingText(self.player_x, self.player_y - 118, f"+{sp_gain} ESPÓLIOS (VÓRTICE)!", COL_GOLD, self.font_hud, life=0.9)
                )
        if self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.xp_level += 1
            self.motion.level = .9
            if self.selected_mode == "CAMPAIGN":
                self.xp_to_next = int(self.xp_to_next * 1.30 + 85)
            else:
                self.xp_to_next = int(self.xp_to_next * 1.38 + 95)
            has_evo_ready = bool(self.build.available_evolutions())
            title = f"SUBIU PARA O NÍVEL {self.xp_level}!"
            sub = (
                "FUSÃO PRONTA! Abra um BAÚ para fundir! Escolha uma carta:"
                if has_evo_ready
                else "Escolha uma carta para montar sua build!"
            )
            self._open_upgrade_draft(title, sub)

    # --- Ataques dos 6 Bosses ---
    def spawn_slices(self, lives=None):
        self.minions.clear()
        spr = self.quest.slice_sprite
        for i in range(3):
            hp = self.boss_max_hp // 6 if lives is None else lives.get(str(i), 0)
            if hp > 0:
                m = MinionEnemy(0, spr, _make_white_flash(spr), 460+i*490, 310, hp, 0, 2,
                                archetype="slice", name="Fatia", score_value=450)
                m.piece = i
                self.minions.append(m)

    def seed_fan(self, x, y, count):
        seed = pygame.Surface((20, 32), pygame.SRCALPHA)
        pygame.draw.ellipse(seed, COL_GOLD, seed.get_rect())
        pygame.draw.ellipse(seed, COL_OUTLINE, seed.get_rect().inflate(-5, -5))
        for i in range(count):
            self.projectiles.append(BossProjectile("carrot", seed, x, y, 5, vx=(i-(count-1)/2)*1.6))

    def _boss_fire_pattern(self):
        cfg = self.current_boss()
        pat = cfg["pattern"]
        spr = cfg["proj_sprite"]
        kind = cfg["proj_kind"]
        rage = self._is_boss_enraged()
        loop_spd = 1.0 + (self.loop_num - 1) * 0.16
        bx, by = self.boss_x, self.boss_y_base + 48
        if self.quest.fight:
            if self.quest.comfort or self.quest.hidden:
                return
            if pat=="orchard":
                orchard.boss_fire(self,BossProjectile)
                return
            if pat == "melon":
                if self.quest.dash or int(self.quest.clock / 1.7)%4 == 2:
                    return
                if self.boss_pattern_step % 2:
                    self.hazard_zones.append(HazardZone("root_spike", self.player_x, self.GROUND_Y,
                                                       width=330, height=92, duration=1.4, telegraph=.85))
                else:
                    self.seed_fan(bx, by, 7)
                self.boss_pattern_step += 1
                return
            if pat == "zero":
                index = self.boss_pattern_step % 3 + (3 if rage else 0)
            else:
                index = (0, 1, 2, 3, 4, 1)[self.stage_index]
            echo = self.boss_configs[index]
            pat, spr, kind = echo["pattern"], echo["proj_sprite"], echo["proj_kind"]
            if self.quest.fight == "zero":
                spr = spr.copy()
                spr.fill((142, 35, 232, 0), special_flags=pygame.BLEND_RGB_ADD)
        if self.register:
            if rage:
                echo = self.boss_configs[self.boss_pattern_step % len(self.boss_configs)]
                pat, spr, kind = echo["pattern"], echo["proj_sprite"], echo["proj_kind"]
            else:
                pat = "broccoli"
        self.boss_pattern_step += 1
        self.boss_recoil = 0.16

        if pat == "carrot":
            spd = (4.0 + (0.8 if rage else 0.0)) * loop_spd
            self.projectiles.append(BossProjectile(kind, spr, bx, by, spd))
            if rage or self.boss_pattern_step % 2 == 0:
                if self.duel and self.boss_pattern_step%4==2:
                    wx = max(60,min(self.WORLD_W-60,self.player_x+self.player_vx*.35))
                    vx = 0.
                else:
                    wx = random.randint(60, self.WORLD_W - 60)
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
                gap_x = random.randint(170, self.WORLD_W - 170)
                for rx in range(70, self.WORLD_W - 60, 145):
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
                mx = random.randint(70, self.WORLD_W - 70)
                self.projectiles.append(BossProjectile(kind, spr, mx, 102, spd * 1.05, warning_time=0.45))
            self.spawn_burst(bx, by, [COL_RED, (255, 162, 32), COL_GOLD], count=10, speed_max=3.8, size=5)

        elif pat == "potato":
            spd = (4.2 + (0.7 if rage else 0.0)) * loop_spd
            if self.boss_pattern_step % 2 == 0:
                lanes = random.sample(range(90, self.WORLD_W - 90, 130), k=4 if rage else 3)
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
                    sx = max(60, min(self.WORLD_W - 60, bx + offset))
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

    def _spawn_stage_enemy(
        self,
        stage_idx,
        variant_idx=None,
        wave_num=1,
        force_elite=False,
        elite_mod_override=None,
        split_pos=None,
        split_hp=None,
    ):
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

        if self.is_infinite_like():
            w0 = max(0, self.infinite_wave - 1)
            diff_scale = (1.0 + w0 * 0.14 + (w0 ** 1.45) * 0.025) * (1.0 + (self.loop_num - 1) * 0.55)
            spd = min(310.0, (100.0 + self.infinite_wave * 3.2) * spec["speed_mult"])
            f_int = max(0.62, (2.15 - self.infinite_wave * 0.032) * spec["fire_mult"])
        else:
            diff_scale = 1.0 + stage_idx * 0.22 + (wave_num - 1) * 0.14 + (self.loop_num - 1) * 0.55
            spd = min(285.0, (98.0 + stage_idx * 10.0 + wave_num * 7.0) * spec["speed_mult"])
            f_int = max(0.75, (2.20 - stage_idx * 0.09 - wave_num * 0.06) * spec["fire_mult"])

        spr = spec["sprite"]
        flash_spr = spec["flash_sprite"]
        hp_plague = self.plague_summary.get("enemy_hp_mult", 1.0) * (1.25 if self.active_relic_id == "dark_scarecrow" else 1.0)
        hp = int(round(26 * spec["hp_mult"] * diff_scale * hp_plague))
        spd *= self.plague_summary.get("enemy_speed_mult", 1.0)
        f_int /= max(0.5, self.plague_summary.get("enemy_fire_mult", 1.0))
        score_val = spec["score"]
        xp_cnt = spec["xp_gems"]
        archetype = spec["archetype"]
        e_name = spec["name"]
        is_elite = False
        elite_mod = None
        is_split_child = False

        # Fase 3: novos arquétipos táticos (Abelha Curandeira e Besouro Blindado)
        eligible_special = (
            variant_idx is None
            and split_pos is None
            and not force_elite
            and (
                (self.is_infinite_like() and self.infinite_wave >= 3)
                or (self.selected_mode == "CAMPAIGN" and stage_idx >= 1)
            )
        )
        if eligible_special:
            r_spec = random.random()
            healer_cnt = sum(1 for m_ex in self.minions if m_ex.archetype == "healer_bee")
            if healer_cnt < 2 and r_spec < 0.14:
                archetype = "healer_bee"
                e_name = "Abelha Curandeira"
                spr = self.special_enemy_sprites["healer_bee"]
                flash_spr = self.special_enemy_sprites["healer_bee_flash"]
                hp = int(round(hp * 1.15))
                score_val += 25
            elif r_spec < 0.30 and not (
                self.quest.battle and stage_idx == 2 and
                (r_spec >= .24 or any(m.archetype=="armored_beetle" for m in self.minions))
            ):
                archetype = "armored_beetle"
                e_name = "Besouro Blindado"
                spr = self.special_enemy_sprites["armored_beetle"]
                flash_spr = self.special_enemy_sprites["armored_beetle_flash"]
                hp = int(round(hp * (1.25 if self.quest.battle and stage_idx==2 else 1.45)))
                spd *= 0.88
                score_val += 30

        if split_pos is not None:
            x, y = float(split_pos[0]), float(split_pos[1])
            hp = max(10, int(split_hp or max(12, hp // 2)))
            spd *= 1.15
            score_val = max(15, score_val // 2)
            xp_cnt = 1
            is_split_child = True
            nw = max(18, int(round(spr.get_width() * 0.85)))
            nh = max(18, int(round(spr.get_height() * 0.85)))
            spr = pygame.transform.scale(spr, (nw, nh))
            flash_spr = pygame.transform.scale(flash_spr, (nw, nh))
        else:
            # ~38% dos inimigos de onda são 1 dos 4 inimigos terrestres exclusivos (nunca atiram!)
            if archetype not in ("healer_bee", "armored_beetle", "tank") and random.random() < 0.38:
                g_kind = random.choice(("acid_slug", "hopper", "boom_ant", "pill_bug"))
                gs = GROUND_ENEMY_SPECS[g_kind]
                archetype = g_kind
                e_name = gs["name"]
                spr = self.ground_enemy_sprites[g_kind]
                flash_spr = self.ground_enemy_sprites[f"{g_kind}_flash"]
                side_left = random.random() < 0.5
                x = 54.0 if side_left else float(self.WORLD_W - 54)
                y = float(self.GROUND_Y - 22)
                f_int = 999.0
                hp = max(12, int(round(hp * gs["hp_mult"])))
                spd *= gs["speed_mult"]
                score_val = gs["score"]
                xp_cnt = gs["xp_gems"]
            else:
                x = random.randint(120, self.WORLD_W - 120)
                y = 74
            if force_elite:
                is_elite = True
            elif self.wave_elites_pending > 0 and (
                self.wave_pending_spawns <= self.wave_elites_pending or random.random() < (0.25 + self.plague_summary.get("elite_bonus_chance", 0.0))
            ):
                is_elite = True
                self.wave_elites_pending -= 1
            elif self.is_roguelike_mode() and self.plague_summary.get("elite_bonus_chance", 0.0) > 0 and random.random() < (0.14 * self.plague_summary["elite_bonus_chance"] / 0.30):
                is_elite = True

            if is_elite:
                elite_mod = elite_mod_override or random.choice(enemy_life.MODS)
                nw = max(24, int(round(spr.get_width() * 1.32)))
                nh = max(24, int(round(spr.get_height() * 1.32)))
                spr = pygame.transform.scale(spr, (nw, nh))
                flash_spr = pygame.transform.scale(flash_spr, (nw, nh))
                hp = int(round(hp * 3.4 * (1.45 if elite_mod == "blindado" else 1.0)))
                f_int *= 0.80
                if elite_mod == "veloz":
                    spd *= 1.45
                    f_int *= 0.78
                score_val = spec["score"] * 3
                xp_cnt = max(3, spec["xp_gems"] + 2)
                self.sfx.play("elite_spawn")
                message, color = {
                    "guardião": ("GUARDIÃO • Protege aliados próximos", enemy_life.GUARD),
                    "florido": ("FLORIDO • Cura-se uma vez", enemy_life.BLOOM),
                }.get(elite_mod, (f"ELITE {elite_mod.upper()}!", COL_PURPLE))
                self.floating_texts.append(
                    FloatingText(max(275,min(self.WORLD_W-275,x)), 215, message, color,
                                 self.font_float, life=1.7, vy=-31, pop_scale=1.15)
                )

        enemy = MinionEnemy(
            stage_idx,
            spr,
            flash_spr,
            x,
            y,
            hp,
            spd,
            f_int,
            archetype=archetype,
            name=e_name,
            score_value=score_val,
            xp_gems=xp_cnt,
            is_elite=is_elite,
            elite_mod=elite_mod,
            elite_split_child=is_split_child,
        )
        enemy.species = spec["id"] if archetype == spec["archetype"] else archetype
        enemy.wing_frame = enemy_life.wings(enemy)
        self.minions.append(enemy)
        return enemy

    def _garden_action(self):
        if self.walkway:
            control = self.walkway.controls(self)
            if control:
                first = next((i for i, (_, enabled) in enumerate(control[1]) if enabled), None)
                if first is not None:
                    self.walkway.interact(self,first)
            return
        if self.quest.battle and self.quest.battle.interact(self):
            return
        if not revolt.summon(self, MinionEnemy):
            self._interact_garden_bed()

    def _spawn_minion(self):
        if self.quest.route=="orchard":
            orchard.spawn(self,MinionEnemy)
            return
        w = self.infinite_wave if self.is_infinite_like() else self.campaign_wave
        if revolt.enlist(self,MinionEnemy,w):
            return
        biome = self.stage_index
        if self.quest.route == "zero":
            biome = random.randrange(6) if w >= 3 else 0
        if self.selected_mode == "CAMPAIGN" and not self.quest.route and biome == 5 and phase_number(w) == 3:
            biome = (self.wave_total_spawns - self.wave_pending_spawns) % len(self.stage_enemies)
        variant = None
        if self.selected_mode == "CAMPAIGN" and not self.quest.route:
            if biome == 5 and phase_number(w) == 1 and self.wave_pending_spawns % 2 == 0:
                variant = 1
        enemy = self._spawn_stage_enemy(biome, variant_idx=variant, wave_num=w)
        if self.selected_mode == "CAMPAIGN":
            depth = self.stage_index * 3 + phase_number(w) - 1
            if self.quest.route:
                depth = 18 + phase_number(w)-1
            scale = 1 + depth * .018 + max(0,depth-8)*.006
            enemy.hp = enemy.max_hp = round(enemy.max_hp * scale)
            enemy.fire_interval /= 1 + depth * .009
        if self.selected_mode == "CAMPAIGN" and self.stage_index == 4 and phase_number(w) == 2 and not enemy.is_elite:
            enemy.elite_mod = "blindado"
        if self.selected_mode == "CAMPAIGN" and self.stage_index == 2 and phase_number(w) == 1:
            enemy.vx *= 1.12
            enemy.base_speed *= 1.12

    def _spawn_collectible(self):
        greed = self.build.lv("greed")
        if self.event_mgr.is_active("golden_rain"):
            weights = [
                ("tomato", 40),
                ("golden", 38 + greed * 10),
                ("shield", 4 if self.has_shield else 8),
                ("speed", 10),
                ("clock", 4),
                ("heart", 12 if self.lives < self.max_lives else 4),
            ]
        else:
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
        x = random.randint(140, self.WORLD_W - 140)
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
        return self.motion.sprite(self,pack)

    @property
    def boss_y(self):
        """Altura atual compartilhada pelo desenho, colisões e especiais."""
        return self.boss_y_base + math.sin(self.boss_bob_t) * 8.0 - self.boss_recoil * 38.0

    def _get_boss_rect(self):
        cfg = self.current_boss()
        frame_idx = int(self.boss_anim_t * 3.5) % len(cfg["frames"])
        spr = self.quest.pilot_sprite if self.quest.pilot else cfg["frames"][frame_idx]
        return spr.get_rect(center=(int(self.boss_x), int(self.boss_y))), frame_idx

    def _get_orbital_positions(self):
        cnt = self.build.orbital_count
        if cnt <= 0:
            return []
        cx = self.player_x
        cy = self.player_y - 42
        rad = 70.0 if self.build.has_evo("evo_thunder_lord") else 58.0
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

    def _reset_combat_inputs(self):
        self.dash_spent = self.dash_buffer = self.jump_buffer = 0.
        self.coyote_timer = self.counter_timer = self.takeoff = 0.
        self.perfect_used = False

    def _trigger_jump(self):
        if self.takeoff:
            return
        if self.dash_timer > 0 or not (self.on_ground or self.coyote_timer > 0 or self.jumps_left):
            self.jump_buffer = .12
            return
        self.jump_buffer = 0.
        j_mult = self.build.jump_vel_mult
        if self.on_ground or self.coyote_timer > 0:
            self.player_vy = -810.0 * j_mult
            self.on_ground = False
            self.coyote_timer = 0.0
            self.jumps_left = self._max_jumps() - 1
            self.sfx.play("jump")
            self.spawn_burst(
                self.player_x, self.player_y - 4, [(210, 185, 145), COL_CREAM], count=7, speed_min=0.8, speed_max=3.0, size=4
            )
        elif self.jumps_left > 0:
            self.player_vy = -740.0 * j_mult
            self.jumps_left -= 1
            self.sfx.play("double_jump")
            self.spawn_burst(
                self.player_x, self.player_y - 6, [COL_WHITE, COL_GOLD, COL_CYAN], count=10, speed_min=1.2, speed_max=3.8, size=4
            )
            # Sinergia Salto Rajada (equilibrada!)
            js_lv = self.build.lv("jump_shot")
            if js_lv > 0:
                self._spawn_fan_shots(1 + js_lv, damage_mult=0.75)
            if self.build.has_evo("evo_acrobat_meteor"):
                self.used_double_jump_or_fastfall = True
                if self.settings.get("particles_enabled", True):
                    self.explosions.append(ExplosionRing(self.player_x, self.player_y - 40, 135, color=COL_GOLD, life=0.26))
                for p in self.projectiles[:]:
                    if p.warning_time <= 0 and p.destructible and math.hypot(p.x - self.player_x, p.y - (self.player_y - 40)) <= 135:
                        self.projectiles.remove(p)
                        self.spawn_burst(p.x, p.y, [COL_GOLD, COL_WHITE], count=4, size=3)

        # Um dash solicitado no mesmo quadro não deve apagar o impulso.
        self.takeoff = self.player_vy

    def _trigger_drop_through(self):
        self.takeoff = self.jump_buffer = 0.
        if not self.on_ground:
            self.player_vy = max(self.player_vy, 680.0)
            self.used_double_jump_or_fastfall = True

    def _trigger_meteor_landing(self, land_y):
        if not self.build.has_evo("evo_acrobat_meteor") or not self.used_double_jump_or_fastfall:
            self.used_double_jump_or_fastfall = False
            return
        self.used_double_jump_or_fastfall = False
        rad = 185.0 * self.build.area_mult
        if self.settings.get("particles_enabled", True):
            self.explosions.append(ExplosionRing(self.player_x, land_y - 10, rad, color=(255, 134, 42), life=0.32))
        self.shake_timer = max(self.shake_timer, 0.18)
        self.shake_intensity = max(self.shake_intensity, 7)
        self.sfx.play("explosion")
        for p in self.projectiles[:]:
            if p.warning_time <= 0 and p.destructible and math.hypot(p.x - self.player_x, p.y - (land_y - 16)) <= rad:
                self.projectiles.remove(p)
                self.spawn_burst(p.x, p.y, [COL_GOLD, (255, 134, 42)], count=5, size=4)
        dmg = max(18, int(round(self.build.shot_damage * 1.6)))
        for m in self.minions[:]:
            if math.hypot(m.x - self.player_x, m.y - (land_y - 20)) <= rad:
                self._damage_minion(m, dmg, m.x, m.y, from_proc=True)
        if self.boss_alive:
            b_rect, _ = self._get_boss_rect()
            if math.hypot(b_rect.centerx - self.player_x, b_rect.centery - (land_y - 20)) <= rad + 60:
                self._damage_boss(dmg, b_rect.centerx, b_rect.centery, from_proc=True)
        if len(self.spore_clouds) < 7:
            sp_dmg = max(8, int(round(10 * (1.0 + 0.14 * self.build.lv("heavy_caliber")) * get_meta_bonuses(self.meta)["damage_mult"])))
            self.spore_clouds.append(
                SporeCloud(self.player_x, land_y - 36, radius=96.0 * self.build.area_mult, damage=sp_dmg, meteor_toxic=True, duration=4.6)
            )
        self.floating_texts.append(
            FloatingText(self.player_x, land_y - 98, "METEORO TÓXICO!", (255, 152, 62), self.font_h2, life=0.75, pop_scale=1.35)
        )

    def _nearest_garden_bed(self, max_dx=165, max_dy=110):
        if not self.is_roguelike_mode():
            return None
        best = None
        best_d = 1e9
        for bed in self.garden_beds:
            dx = abs(self.player_x - bed.x)
            dy = abs(self.player_y - bed.y)
            if dx <= max_dx and dy <= max_dy:
                d = dx + dy
                if d < best_d:
                    best_d = d
                    best = bed
        return best

    def _harvest_garden_bed(self, bed):
        ptype = bed.harvest()
        if not ptype:
            return False
        p_info = PLANT_DEFS[ptype]
        self.sfx.play("harvest")
        self._trigger_hitstop(0.030)
        self.shake_timer = max(self.shake_timer, 0.24)
        self.shake_intensity = max(self.shake_intensity, 8)
        if self.settings.get("particles_enabled", True):
            self.explosions.append(ExplosionRing(bed.x, bed.y - 24, 230, color=COL_GOLD, life=0.35))
        self.spawn_burst(bed.x, bed.y - 22, p_info["particles"] + [COL_GOLD], count=26, speed_max=6.8, size=6)

        sp = max(
            1,
            int(
                round(
                    random.randint(10, 18)
                    * self.build.garden_harvest_spoils_mult
                    * self._total_spoils_mult()
                )
            ),
        )
        grant_instant_spoils(self.meta, sp)
        self.run_bonus_spoils += sp
        add_meta_stat(self.meta, "plants_harvested", 1)
        self.meta = save_meta_progress(self.meta)
        self._check_achievements()

        if self.build.has_evo("evo_eden_bloom"):
            self.garden_seeds = min(9, self.garden_seeds + 1)
            self.spawn_burst(bed.x, bed.y - 38, [COL_GOLD, COL_GREEN_LIGHT, COL_WHITE], count=14, speed_max=5.2, size=5)
            self.floating_texts.append(
                FloatingText(bed.x, bed.y - 110, "+1 SEMENTE (ÉDEN)!", COL_GREEN_LIGHT, self.font_small, life=1.1)
            )

        if self.lives < self.max_lives:
            self.lives += 1
            self.floating_texts.append(
                FloatingText(bed.x, bed.y - 84, f"COLHEITA! +1 VIDA +{sp} ESP!", COL_GOLD, self.font_float, life=1.4, pop_scale=1.3)
            )
        else:
            self.add_score(150, bed.x, bed.y - 60, label=f"COLHEITA! +{sp} ESPÓLIOS!", color=COL_GOLD)
            self.add_super_charge(25.0)

        rad = 230.0
        for p in self.projectiles[:]:
            if p.warning_time <= 0 and p.destructible and math.hypot(p.x - bed.x, p.y - (bed.y - 24)) <= rad:
                self.projectiles.remove(p)
                self.spawn_burst(p.x, p.y, [COL_GOLD, COL_WHITE], count=4, size=3)

        aoe_dmg = max(20, int(round(35 * self.build.garden_power_mult)))
        for m in self.minions[:]:
            if math.hypot(m.x - bed.x, m.y - (bed.y - 24)) <= rad:
                self._damage_minion(m, aoe_dmg, m.x, m.y, from_proc=True)
        if self.boss_alive:
            b_rect, _ = self._get_boss_rect()
            if math.hypot(b_rect.centerx - bed.x, b_rect.centery - (bed.y - 24)) <= rad + 60:
                self._damage_boss(aoe_dmg, b_rect.centerx, b_rect.centery, from_proc=True)
        return True

    def _interact_garden_bed(self, bed=None, silent_no_seeds=False):
        if not self.is_roguelike_mode():
            return False
        if bed is None:
            bed = self._nearest_garden_bed()
        if bed is None:
            return False
        if not silent_no_seeds and bed.plant_type=="graft" and bed.stage==1:
            charge=bed.pick_light()
            self.add_super_charge(charge)
            self.garden_auto_cd=.6
            self.sfx.play("pickup")
            self.floating_texts.append(FloatingText(bed.x,bed.y-60,f"+{charge} ULTIMATE",COL_GOLD,self.font_small))
            return True
        if bed.is_mature:
            self.garden_auto_cd = 0.35
            return self._harvest_garden_bed(bed)
        if bed.plant_type is None:
            if self.garden_seeds <= 0:
                if not silent_no_seeds:
                    self.floating_texts.append(
                        FloatingText(bed.x, bed.y - 46, "SEM SEMENTES!", COL_RED_LIGHT, self.font_small, life=0.8)
                    )
                return False
            self.garden_seeds -= 1
            self.garden_auto_cd = 0.45
            ptype = PLANT_ORDER[self.selected_plant_idx % len(PLANT_ORDER)]
            bed.plant(ptype)
            self.sfx.play("plant")
            self.spawn_burst(bed.x, bed.y - 12, PLANT_DEFS[ptype]["particles"], count=14, size=5)
            add_meta_stat(self.meta, "plants_grown", 1)
            self.meta = save_meta_progress(self.meta)
            self.floating_texts.append(
                FloatingText(bed.x, bed.y - 54, f"PLANTOU {PLANT_DEFS[ptype]['short'].upper()}!", PLANT_DEFS[ptype]["accent"], self.font_hud, life=1.0)
            )
            return True
        if self.garden_water > 0:
            self.garden_water -= 1
            self.garden_auto_cd = 0.40
            _new_stg, now_mat = bed.water(40.0)
            self.sfx.play("water")
            self.spawn_burst(bed.x, bed.y - 20, [COL_CYAN, COL_WHITE], count=12, size=4)
            lbl = "PLANTA MADURA!" if now_mat else "REGADO! +40%"
            self.floating_texts.append(FloatingText(bed.x, bed.y - 54, lbl, COL_GOLD if now_mat else COL_CYAN, self.font_hud, life=0.95))
            return True
        return False

    def _trigger_thorns_burst(self, lv_t):
        if lv_t <= 0:
            return
        rad = int(round((145 + 22 * lv_t) * self.build.area_mult))
        dmg = max(14, int(round((22 + 10 * lv_t) * self.build.area_mult)))
        if self.settings.get("particles_enabled", True):
            self.explosions.append(ExplosionRing(self.player_x, self.player_y - 46, rad, color=COL_GREEN_LIGHT, life=0.28))
        for p in self.projectiles[:]:
            if p.warning_time <= 0 and p.destructible and math.hypot(p.x - self.player_x, p.y - (self.player_y - 46)) <= rad * 0.85:
                self.projectiles.remove(p)
                self.spawn_burst(p.x, p.y, [COL_GREEN_LIGHT, COL_GOLD], count=4, size=3)
        for m in self.minions[:]:
            if math.hypot(m.x - self.player_x, m.y - (self.player_y - 46)) <= rad:
                self._damage_minion(m, dmg, m.x, m.y, from_proc=True)
        if self.boss_alive:
            b_rect, _ = self._get_boss_rect()
            if math.hypot(b_rect.centerx - self.player_x, b_rect.centery - (self.player_y - 46)) <= rad + 50:
                self._damage_boss(dmg, b_rect.centerx, b_rect.centery, from_proc=True)

    def _apply_player_hit(self, source=None):
        """Processa escudo, bloqueio da Armadura de Espinhos ou dano ao jogador. Retorna True se morreu."""
        lv_t = self.build.lv("thorns_armor")
        if self.has_shield:
            self.has_shield = False
            self.invuln_timer = 0.9 + self.build.thorns_invuln_bonus
            self.shake_timer = 0.18
            self.shake_intensity = 6
            self.sfx.play("shield_break")
            self.spawn_burst(self.player_x, self.player_y - 52, [COL_CYAN, COL_WHITE, (130, 230, 255)], count=20, size=5)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 115, "ESCUDO BLOQUEOU!", COL_CYAN, self.font_float))
            self._trigger_thorns_burst(lv_t)
            return False
        if self.invuln_timer > 0:
            return False
        if lv_t > 0 and random.random() < self.build.thorns_block_chance:
            self.invuln_timer = 1.0 + self.build.thorns_invuln_bonus
            self.shake_timer = 0.18
            self.shake_intensity = 6
            self.sfx.play("shield_break")
            self.spawn_burst(self.player_x, self.player_y - 52, [COL_GREEN_LIGHT, COL_GOLD, COL_WHITE], count=18, size=5)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, "ESPINHOS! BLOQUEADO!", COL_GREEN_LIGHT, self.font_float))
            self._trigger_thorns_burst(lv_t)
            return False

        self.lives -= 1
        if self.world_attempt and self.boss_alive:
            self.world_attempt.hits+=1
        if self.duel:
            self.duel.stats.hits+=1
            if self.lives<=0:
                self.duel.stats.finish(self,self.duel.phase)
        if self.attempt and not self.walkway:
            self.attempt.clean = False
        if self.campaign_phase == "BOSS":
            self.boss_took_damage = True
        self.hurt_anim_timer = 0.36
        self.streak = 0
        self.combo_fever_active = False
        self.fever_charge_timer = 0.0
        self.invuln_timer = 1.6 + self.build.thorns_invuln_bonus
        self.shake_timer = 0.30
        self.shake_intensity = 10
        self.damage_flash = 0.35
        self.sfx.play("hit")
        if self.player_skin_id == "debug_stickman":
            self.glitch_flash = 0.52
            self.spawn_burst(self.player_x, self.player_y - 52, [(72, 255, 118), (255, 48, 220), (0, 240, 255)], count=24, size=5)
            err_pool = ["Err0", "Bug", "0101010", "F4t4l", "NULL_PTR", "0xDEAD", "SEGFAULT"]
            err_cols = [(72, 255, 118), (255, 48, 220), (0, 240, 255), (255, 72, 92)]
            for idx_e, err_txt in enumerate(random.sample(err_pool, 4)):
                ex = self.player_x + random.uniform(-68, 68)
                ey = self.player_y - 78 - idx_e * 22 + random.uniform(-10, 10)
                self.floating_texts.append(FloatingText(ex, ey, err_txt, err_cols[idx_e % len(err_cols)], self.font_float))
        else:
            self.spawn_burst(self.player_x, self.player_y - 52, [COL_RED, COL_GOLD, (255, 130, 40)], count=20, size=6)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 115, "-1 VIDA!", COL_RED_LIGHT, self.font_float))
        self._trigger_thorns_burst(lv_t)
        if self.lives <= 0:
            k7_training.record(self, source)
            self.trigger_game_over()
            return True
        return False

    def _update_new_attacks(self, dt, boss_hitbox, can_attack=True):
        meta_dmg = get_meta_bonuses(self.meta)["damage_mult"] * (1.35 if self.active_relic_id == "glass_scythe" else 1.0)
        heavy_mult = 1.0 + 0.14 * self.build.lv("heavy_caliber")
        area_m = self.build.area_mult

        # 1. Foice Bumerangue (+ Ciclone Prismático)
        sc_int = self.build.scythe_interval
        if can_attack and sc_int > 0:
            self.scythe_timer -= dt
            if self.scythe_timer <= 0:
                self.scythe_timer = sc_int
                prism = self.build.has_evo("evo_prism_seeker")
                lv_sc = self.build.lv("scythe_boomerang")
                cnt = 3 if prism else (2 if lv_sc >= 4 else 1)
                tpos = self._nearest_target_pos(self.player_x, self.player_y - 46)
                if tpos:
                    dx = tpos[0] - self.player_x
                    dy = tpos[1] - (self.player_y - 46)
                    base_ang = math.atan2(dy, dx)
                else:
                    base_ang = -0.35 if self.facing_right else (-math.pi + 0.35)
                sc_dmg = max(8, int(round((14 + 4 * (lv_sc - 1)) * (1.35 if prism else 1.0) * heavy_mult * meta_dmg)))
                sc_rad = 24.0 * area_m * (1.22 if prism else 1.0)
                spd = 580.0 if prism else 490.0
                for i in range(cnt):
                    ang = base_ang + (i - (cnt - 1) / 2.0) * 0.42
                    self.scythes.append(
                        ScytheBoomerang(
                            self.player_x,
                            self.player_y - 46,
                            math.cos(ang) * spd,
                            math.sin(ang) * spd,
                            radius=sc_rad,
                            damage=sc_dmg,
                            prism=prism,
                        )
                    )
                self.sfx.play("shoot")

        for sc in self.scythes[:]:
            sc.update(dt, self.player_x, self.player_y, self.WORLD_W, self.GROUND_Y)
            if sc.prism:
                for p in self.projectiles[:]:
                    if p.warning_time <= 0 and p.destructible and math.hypot(p.x - sc.x, p.y - sc.y) <= sc.radius + 10:
                        self.projectiles.remove(p)
                        self.spawn_burst(p.x, p.y, [COL_CYAN, COL_WHITE], count=3, size=3)
            if self.boss_alive and sc.can_hit("boss") and boss_hitbox.collidepoint(int(sc.x), int(sc.y)):
                sc.mark_hit("boss")
                self._damage_boss(sc.damage, sc.x, sc.y, from_proc=True)
            for m in self.minions[:]:
                if sc.can_hit(m) and math.hypot(m.x - sc.x, m.y - sc.y) <= sc.radius + max(18, m.sprite.get_width() * 0.4):
                    sc.mark_hit(m)
                    self._damage_minion(m, sc.damage, m.x, m.y, from_proc=True, armor_pierce=True)
            for ml in self.moles[:]:
                if ml.state == "EMERGED" and sc.can_hit(ml) and math.hypot(ml.x - sc.x, (ml.ground_y - 20) - sc.y) <= sc.radius + 22:
                    sc.mark_hit(ml)
                    self._damage_mole(ml, sc.damage, ml.x, ml.ground_y - 24, from_proc=True)
            if sc.done and sc in self.scythes:
                self.scythes.remove(sc)

        # 2. Chicote de Cipó (+ Ceifa Carmesim 360°)
        wh_int = self.build.whip_interval
        if can_attack and wh_int > 0:
            self.whip_timer -= dt
            if self.whip_timer <= 0:
                self.whip_timer = wh_int
                crimson = self.build.has_evo("evo_crimson_harvest")
                lv_w = self.build.lv("vine_whip")
                reach = (195.0 if crimson else 135.0 + 16.0 * (lv_w - 1)) * area_m
                wh_h = (145.0 if crimson else 68.0 + 8.0 * (lv_w - 1)) * area_m
                wh_dmg = max(10, int(round((16 + 5 * (lv_w - 1)) * (1.40 if crimson else 1.0) * heavy_mult * meta_dmg)))
                if crimson:
                    self.whip_slashes.append(
                        VineWhipSlash(self.player_x, self.player_y, direction=0, reach=reach, height=wh_h, damage=wh_dmg, crimson=True)
                    )
                elif lv_w >= 3:
                    self.whip_slashes.append(
                        VineWhipSlash(self.player_x, self.player_y, direction=1, reach=reach, height=wh_h, damage=wh_dmg)
                    )
                    self.whip_slashes.append(
                        VineWhipSlash(self.player_x, self.player_y, direction=-1, reach=reach, height=wh_h, damage=wh_dmg)
                    )
                else:
                    front = 1 if self.facing_right else -1
                    shots = [p.get_rect() for p in self.projectiles if p.warning_time <= 0 and p.destructible]
                    targets = [m.get_rect() for m in self.minions]
                    if self.boss_alive:
                        targets.append(boss_hitbox)
                    def priority(slash):
                        area = slash.get_hitbox()
                        return area.collidelist(shots) >= 0, len(area.collidelistall(targets))
                    sides = (VineWhipSlash(self.player_x, self.player_y, direction=d,
                                           reach=reach, height=wh_h, damage=wh_dmg) for d in (front, -front))
                    self.whip_slashes.append(max(sides, key=priority))
                self.sfx.play("dash")

        for wh in self.whip_slashes[:]:
            wh.update(dt, self.player_x, self.player_y)
            hb = wh.get_hitbox()
            for p in self.projectiles[:]:
                if p.warning_time <= 0 and p.destructible and hb.colliderect(p.get_rect()):
                    self.projectiles.remove(p)
                    self.spawn_burst(p.x, p.y, [COL_RED_LIGHT if wh.crimson else COL_GREEN_LIGHT, COL_WHITE], count=4, size=3)
            if self.boss_alive and wh.can_hit("boss") and hb.colliderect(boss_hitbox):
                wh.mark_hit("boss")
                self._damage_boss(wh.damage, boss_hitbox.centerx, boss_hitbox.centery, from_proc=True)
                if wh.crimson:
                    self.build.hits_for_lifesteal += 2
            for m in self.minions[:]:
                if wh.can_hit(m) and hb.colliderect(m.get_rect()):
                    wh.mark_hit(m)
                    if not m.diving:
                        push = -18.0 if m.x < self.player_x else 18.0
                        m.x = max(60.0, min(float(self.WORLD_W - 60), m.x + push))
                    self._damage_minion(m, wh.damage, m.x, m.y, from_proc=True, armor_pierce=True)
                    if wh.crimson:
                        self.build.hits_for_lifesteal += 2
            for ml in self.moles[:]:
                if ml.state == "EMERGED" and wh.can_hit(ml) and hb.colliderect(ml.get_rect()):
                    wh.mark_hit(ml)
                    self._damage_mole(ml, wh.damage, ml.x, ml.ground_y - 24, from_proc=True)
                    if wh.crimson:
                        self.build.hits_for_lifesteal += 2
            if wh.done and wh in self.whip_slashes:
                self.whip_slashes.remove(wh)

        # 3. Nuvem de Esporos (+ Cataclismo Tóxico)
        sp_int = self.build.spore_interval
        if can_attack and sp_int > 0:
            self.spore_timer -= dt
            if self.spore_timer <= 0:
                self.spore_timer = sp_int
                if len(self.spore_clouds) < 6:
                    m_toxic = self.build.has_evo("evo_acrobat_meteor")
                    lv_sp = self.build.lv("spore_cloud")
                    tpos = self._nearest_target_pos(self.player_x, self.player_y - 46)
                    sx = tpos[0] if tpos else (self.player_x + (130 if self.facing_right else -130))
                    sy = tpos[1] if tpos else (self.player_y - 80)
                    sp_r = (92.0 if m_toxic else 60.0 + 8.0 * (lv_sp - 1)) * area_m
                    # Só troca o alvo mais próximo se a nuvem pegar mais inimigos.
                    if len(self.minions) > 1 and tpos:
                        def coverage(pos):
                            return sum((m.x-pos[0])**2 + (m.y-pos[1])**2 <= (sp_r+18)**2 for m in self.minions)
                        group = max(((m.x,m.y) for m in self.minions), key=coverage)
                        if coverage(group) > max(1,coverage(tpos)):
                            sx,sy = group
                    sp_d = max(5, int(round((6 + 3 * (lv_sp - 1)) * (1.45 if m_toxic else 1.0) * heavy_mult * meta_dmg)))
                    self.spore_clouds.append(
                        SporeCloud(
                            max(80.0, min(float(self.WORLD_W - 80), sx)),
                            max(110.0, min(float(self.GROUND_Y - 28), sy)),
                            radius=sp_r,
                            damage=sp_d,
                            meteor_toxic=m_toxic,
                        )
                    )

        for sp in self.spore_clouds[:]:
            sp.update(dt)
            if sp.tick_ready:
                for m in self.minions[:]:
                    if math.hypot(m.x - sp.x, m.y - sp.y) <= sp.radius + 18:
                        m.slow_timer = max(m.slow_timer, 0.75)
                        self._damage_minion(m, sp.damage, m.x, m.y, from_proc=True, armor_pierce=True)
                for ml in self.moles[:]:
                    if ml.state == "EMERGED" and math.hypot(ml.x - sp.x, (ml.ground_y - 20) - sp.y) <= sp.radius + 22:
                        ml.slow_timer = max(ml.slow_timer, 0.75)
                        self._damage_mole(ml, sp.damage, ml.x, ml.ground_y - 24, from_proc=True)
                if self.boss_alive and math.hypot(boss_hitbox.centerx - sp.x, boss_hitbox.centery - sp.y) <= sp.radius + 46:
                    self._damage_boss(sp.damage, boss_hitbox.centerx, boss_hitbox.centery, from_proc=True)
            if sp.done and sp in self.spore_clouds:
                self.spore_clouds.remove(sp)

    def _open_shrine_event(self, after_callback=None):
        can_blood = self.max_lives > 2
        has_upg = any(self.build.can_pick_base(uid) for uid in self.build.levels)
        offers = roll_shrine_offers(can_blood=can_blood, has_upgradable=has_upg)
        self.shrine_ui.open(offers, after_callback=after_callback)
        self.state = "SHRINE_EVENT"
        self.sfx.play("chest_drop")

    def _apply_shrine_offer(self, offer_id):
        if offer_id == "blood_pact":
            self.max_lives = max(2, self.max_lives - 1)
            self.lives = min(self.lives, self.max_lives)
            self.add_super_charge(25.0)
            choices = self.build.roll_choices(1, rare_luck_mult=2.2)
            if choices:
                self.build.add(choices[0]["id"])
                self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, f"PACTO: +{choices[0]['name'].upper()}!", COL_PURPLE, self.font_hud, life=1.5))
        elif offer_id == "combo_alchemy":
            self.streak = int(self.streak * 0.6)
            upgradables = [uid for uid in self.build.levels if self.build.can_pick_base(uid)]
            if upgradables:
                pick = random.choice(upgradables)
                self.build.add(pick)
                self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, f"ALQUIMIA: {UPGRADE_BY_ID[pick]['name'].upper()} +1!", COL_GOLD, self.font_hud, life=1.5))
        elif offer_id == "greedy_harvest":
            grant_instant_spoils(self.meta, 45)
            self.run_bonus_spoils += 45
            self.meta = save_meta_progress(self.meta)
            self.garden_seeds += 2
            self.garden_water += 2
            self.extra_elite_next_wave += 1
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, "+45 ESPÓLIOS +2 SEM/ÁGUA!", COL_GOLD, self.font_hud, life=1.5))
        elif offer_id == "dew_blessing":
            self.score = int(self.score * 0.8)
            self.lives = self.max_lives
            self.has_shield = True
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, "VIDA CHEIA + ESCUDO!", COL_CYAN, self.font_hud, life=1.5))
        elif offer_id == "quick_forge":
            self.lives = max(1, self.lives - 1)
            self.draft_rerolls += 1
            self.super_charge = self.super_max
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, "+1 REROLL + ULTIMATE 100%!", COL_RED_LIGHT, self.font_hud, life=1.5))
        elif offer_id == "forbidden_garden":
            if self.has_shield:
                self.has_shield = False
            else:
                self.score = int(self.score * 0.9)
            self.garden_water += 2
            for b in self.garden_beds:
                if b.plant_type is None:
                    b.plant("sunflower")
                    b.growth = 100.0
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, "GIRASSÓIS MADUROS PLANTADOS!", COL_GREEN_LIGHT, self.font_hud, life=1.5))
        self.sfx.play("level_up")

    def _handle_shrine_event(self, evento):
        action, oid = self.shrine_ui.handle_event(evento, self.to_virtual_pos, sfx=self.sfx)
        if action == "pick" and oid:
            self._apply_shrine_offer(oid)
            cb = self.shrine_ui.after_callback
            self.shrine_ui.after_callback = None
            self.state = "PLAYING"
            if cb:
                cb()
        elif action == "skip":
            cb = self.shrine_ui.after_callback
            self.shrine_ui.after_callback = None
            self.state = "PLAYING"
            if cb:
                cb()

    def _perfect_dodge(self):
        if self.perfect_used or self.dash_timer <= 0 or self.dash_duration - self.dash_timer >= .1 - 1e-8:
            return
        self.perfect_used = True
        if self.world_attempt and self.boss_alive:
            self.world_attempt.perfect+=1
            if self.settings.get("animations_enabled",True):
                self.world_attempt.slow=.22
        if self.weather.live(self,5):
            self.add_super_charge(15)
        self.dash_cooldown = max(0., self.dash_cooldown - .30)
        self.counter_timer = 1.4
        self.floating_texts.append(FloatingText(self.player_x, self.player_y - 158,
                                   "ESQUIVA PERFEITA!", COL_GOLD, self.font_small, life=.85))
        if self.settings.get("particles_enabled", True):
            self.explosions.append(ExplosionRing(self.player_x, self.player_y - 40, 76, color=COL_CYAN, life=.24))

    def _trigger_dash(self, move_dir):
        if self.dash_timer > 0:
            return
        if self.dash_cooldown > 0:
            if self.dash_cooldown <= .10:
                self.dash_buffer = .10
            return
        if self.no_dash_contract and not self.walkway:
            self.no_dash_contract = False
            self.floating_texts.append(FloatingText(self.player_x,self.player_y-110,"Contrato perdido",COL_GOLD,self.font_small))
        self.dash_buffer = self.dash_spent = 0.
        self.perfect_used = False
        d_dir = move_dir if move_dir != 0 else (1 if self.facing_right else -1)
        self.dash_dir = d_dir
        self.facing_right = d_dir > 0
        meta_b = get_meta_bonuses(self.meta)
        self.dash_max_cooldown = (1.0 if self.speed_timer > 0 else 2.0) * meta_b["dash_cd_mult"] * self.build.dash_cd_mult
        if self.selected_mode=="CAMPAIGN" and stars.total(self)>=15:
            self.dash_max_cooldown *= .94
        self.dash_cooldown = self.dash_max_cooldown
        if self.build.dash_charge:
            self.add_super_charge(self.build.dash_charge)
            if self.settings.get("particles_enabled", True):
                self.spawn_burst(self.player_x, self.player_y - 42, [COL_GOLD, COL_CREAM], count=7, size=4)
        if not self.on_ground:
            self.player_vy = 0.0
        self.sfx.play("dash")
        if self.player_skin_id == "debug_stickman":
            # Glitch Teleport Dash (TP instantâneo com rastros RGB!)
            old_x, old_y = self.player_x, self.player_y
            half_w = self.player_img_right.get_width() // 2
            right = self.WORLD_W-half_w-12
            if self.walkway and self.walkway.sectors and not self.walkway.ready(self):
                right = min(right,self.walkway.combat_limit(self))
            new_x = max(half_w+12,min(right,old_x+d_dir*260.0))
            p_spr = self._get_current_player_sprite()
            if self.settings.get("particles_enabled", True):
                rgb_cols = [(0, 240, 255), (255, 48, 220), (72, 255, 118)]
                for step_i, col_g in enumerate(rgb_cols):
                    frac = step_i / 3.0
                    gx = old_x + (new_x - old_x) * frac
                    gy = old_y + random.uniform(-6, 6)
                    self.afterimages.append(Afterimage(p_spr, (gx, gy), col_g, life=0.28))
            self.player_x = new_x
            if self.quest.battle:
                self.quest.battle.dash(self,old_x,new_x)
            safe_y = self._find_safe_floor_y(self.player_x)
            if self.player_y > safe_y:
                self.player_y = safe_y
                self.player_vy = 0.0
                self.on_ground = True
            self.dash_timer = 0.0
            self.invuln_timer = max(self.invuln_timer, 0.30)
            self.glitch_flash = max(self.glitch_flash, 0.16)
            self.spawn_burst(old_x, old_y - 44, [(0, 240, 255), (255, 48, 220)], count=8, size=4)
            self.spawn_burst(self.player_x, self.player_y - 44, [(72, 255, 118), COL_WHITE], count=10, size=4)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 102, "TP::0xFF", (0, 240, 255), self.font_small))
        else:
            self.dash_timer = self.dash_duration
            self.spawn_burst(
                self.player_x, self.player_y - 8, [COL_CYAN, COL_WHITE, (220, 200, 160)], count=10, speed_min=1.2, speed_max=4.2, size=5
            )
            self._spawn_dash_leaves(d_dir, count=6)
        self.cold_until = self.run_elapsed_seconds + 1.2
        # Sinergia Cavaleiro Abóbora (Brasa Espectral): Dash libera onda de fogo!
        if self.player_skin_id == "pumpkin_knight":
            f_rad = 105
            self.explosions.append(ExplosionRing(self.player_x, self.player_y - 44, f_rad, color=(255, 128, 34), life=0.28))
            for m in self.minions[:]:
                if math.hypot(m.x - self.player_x, m.y - (self.player_y - 44)) <= f_rad:
                    self._damage_minion(m, max(14, int(self.build.shot_damage * 1.1)), m.x, m.y, from_proc=True)
        # Sinergia Dash Explosivo + Evolução Ceifa Carmesim!
        dn_lv = self.build.lv("dash_nova")
        if dn_lv > 0:
            crimson = self.build.has_evo("evo_crimson_harvest")
            rad = int(round((165 if crimson else 75 + 20 * dn_lv) * self.build.area_mult))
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

    def _spawn_fan_shots(self, count, damage_mult=1.0, is_super=False, counter=False):
        sx = self.player_x
        sy = self.player_y - 54
        meta_b = get_meta_bonuses(self.meta)
        skin_p = get_skin_info(self.player_skin_id)["projectile"]
        base_dmg = 18 if is_super else self.build.shot_damage
        relic_dmg = 1.35 if self.active_relic_id == "glass_scythe" else 1.0
        dmg = max(1, int(round(base_dmg * damage_mult * meta_b["damage_mult"] * relic_dmg * skin_p.get("damage_mult", 1.0))))
        pierce = self.build.pierce_count + skin_p.get("pierce_bonus", 0) + int(is_super) + int(counter)
        bounces = self.build.bounce_count + skin_p.get("bounce_bonus", 0)
        scale_b = (1.0 + 0.12 * self.build.lv("heavy_caliber")) * (1.0 + 0.08 * self.build.lv("area_lens"))
        spd_mult = skin_p.get("speed_mult", 1.0) * (1.22 if is_super else 1.0)
        if self.selected_mode=="CAMPAIGN" and stars.total(self)>=45:
            spd_mult *= 1.06
        shot_spd = (16.0 if is_super else 15.0) * spd_mult
        prism_on = self.build.has_evo("evo_prism_seeker")
        is_boom = bool(skin_p.get("boomerang", False))
        dual_guns = bool(skin_p.get("dual_guns", False)) and not is_super
        eff_count = count + (int(skin_p.get("extra_shots", 0)) if not is_super else 0)

        # Mira livre 360° estilo Cuphead na direção do cursor!
        aim_wx, aim_wy = self.get_aim_world_pos()
        dx_a = aim_wx - sx
        dy_a = aim_wy - sy
        if math.hypot(dx_a, dy_a) < 8.0:
            base_angle = -math.pi * 0.5
        else:
            base_angle = math.atan2(dy_a, dx_a)
            self.facing_right = dx_a >= 0

        perp_x = -math.sin(base_angle)
        perp_y = math.cos(base_angle)
        origins = [(sx + perp_x * 16, sy + perp_y * 16), (sx - perp_x * 16, sy - perp_y * 16)] if dual_guns else [(sx, sy)]
        ang_step = 0.085 if dual_guns else 0.11
        self.crosshair_kick = min(1.0, self.crosshair_kick + 0.55)
        self.weapon_recoil = min(1.0, self.weapon_recoil + 0.85)
        self.muzzle_flash_timer = 0.075

        for ox, oy in origins:
            for i in range(eff_count):
                offset = i - (eff_count - 1) / 2.0
                ang = base_angle + offset * ang_step
                vx = math.cos(ang) * shot_spd
                vy = math.sin(ang) * shot_spd
                self.player_shots.append(
                    PlayerShot(
                        ox + perp_x * offset * 5,
                        oy + perp_y * offset * 5,
                        vx=vx,
                        vy=vy,
                        damage=dmg,
                        is_super=is_super,
                        pierce=pierce,
                        bounces=bounces,
                        scale_bonus=scale_b,
                        homing_bonus=skin_p.get("homing_bonus", 0.0),
                        crit_bonus=skin_p.get("crit_bonus", 0.0) + (0.35 if (self.player_skin_id == "detective" and self.build.shot_volley_counter % 5 == 0) else 0.0),
                        splash_radius=skin_p.get("splash_radius", 0),
                        slow_duration=skin_p.get("slow_duration", 0.0),
                        knockback=skin_p.get("knockback", 0.0),
                        spin_speed=skin_p.get("spin_speed", 0.0),
                        trail_colors=skin_p.get("colors", [COL_GREEN_LIGHT, COL_WHITE]),
                        prism_redirect=prism_on,
                        boomerang=is_boom,
                    )
                )

    def _fire_player_shot(self):
        if self.shoot_cooldown > 0:
            return
        meta_b = get_meta_bonuses(self.meta)
        skin_p = get_skin_info(self.player_skin_id)["projectile"]
        base_cd = 0.14 if self.speed_timer > 0 else 0.21
        fever_cd = (1.0 / 1.20) if self.combo_fever_active else 1.0
        relic_cd = (1.0 / 0.85) if self.active_relic_id == "alchemist_pouch" else 1.0
        skin_cd = 1.0 / max(0.5, float(skin_p.get("fire_rate_mult", 1.0)))
        # Sinergia Jardineiro Cyber (Overclock Neon): Combo x3+ acelera cadência em +15%!
        cyber_cd = (1.0 / 1.15) if (self.player_skin_id == "cyber_gardener" and self.get_combo_multiplier() >= 3) else 1.0
        self.shoot_cooldown = max(0.052, base_cd * self.build.fire_interval_mult * meta_b["fire_interval_mult"] * fever_cd * relic_cd * skin_cd * cyber_cd)
        self.shoot_anim_timer = 0.20
        self.build.shot_volley_counter += 1
        turbo_volley = self.build.has_evo("evo_gatling_storm") and (self.build.shot_volley_counter % 4 == 0)
        counter = self.counter_timer > 0
        self.counter_timer = 0.
        self._spawn_fan_shots(
            self.build.shot_count,
            damage_mult=(1.20 if turbo_volley else 1.0) * ((2. if self.world_attempt else 1.35) if counter else 1.0),
            counter=counter,
            is_super=turbo_volley,
        )
        skin_sfx_map = {
            "explorer": "shoot_knife",
            "winter_parka": "shoot_ice",
            "wizard": "shoot_arcane",
            "cowboy": "shoot_pistol",
            "detective": "shoot_pistol",
            "royal_lord": "shoot_star",
            "straw_farmer": "shoot_rake",
            "scarecrow_legend": "shoot_rake",
            "pumpkin_knight": "shoot_corn",
            "cyber_gardener": "shoot_plasma",
            "debug_stickman": "shoot_plasma",
        }
        shoot_key = skin_sfx_map.get(self.player_skin_id, "shoot")
        self.sfx.play(shoot_key if shoot_key in self.sfx.sounds else "shoot")
        muzzle_cols = [COL_GOLD, COL_WHITE] if turbo_volley else skin_p.get("colors", [COL_GREEN_LIGHT, COL_WHITE])
        if skin_p.get("dual_guns", False):
            for mx in (self.player_x - 18, self.player_x + 18):
                self.spawn_burst(mx, self.player_y - 64, muzzle_cols, count=3, speed_min=0.9, speed_max=2.8, size=3)
        else:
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
        if self.attempt and not self.walkway:
            self.attempt.count("super")
        self.super_charge = 0.0
        self.shoot_anim_timer = 0.34
        self.motion.cast = .62
        if self.build.cast_guard:
            self.invuln_timer = max(self.invuln_timer, self.build.cast_guard)
            if self.settings.get("particles_enabled", True):
                self.explosions.append(ExplosionRing(self.player_x, self.player_y - 45, 82, color=(255,145,210), life=.38))
        if self.build.has_evo("evo_beacon"):
            self.dash_cooldown = 0
            self._spawn_fan_shots(8, is_super=True)
        self.shake_timer = 0.26
        self.shake_intensity = 7
        self.sfx.play("super_shot")

        skin_info = get_skin_info(self.player_skin_id)
        ult = skin_info.get("ultimate", {"id": "heal_aura", "name": "Bênção da Horta", "color": COL_GOLD})
        uid = ult.get("id", "heal_aura")
        ucol = ult.get("color", COL_GOLD)
        uname = ult.get("name", "SUPER").upper()
        meta_b = get_meta_bonuses(self.meta)
        relic_dmg = 1.35 if self.active_relic_id == "glass_scythe" else 1.0
        base_ult_dmg = max(24, int(round((22 + self.build.shot_damage * 1.4) * meta_b["damage_mult"] * relic_dmg)))
        extra_s = self.build.super_extra_shots

        if uid == "heal_aura":
            # Clássico: BÊNÇÃO DA HORTA — harpa/sino suave + cura em área!
            self.sfx.play("ult_heal_harp")
            healed = 0
            if self.lives < self.max_lives:
                old_hp = self.lives
                self.lives = min(self.max_lives, self.lives + 2)
                healed = self.lives - old_hp
            else:
                self.has_shield = True
            if healed > 0 and self.player_skin_id == "classic":
                self.add_super_charge(15.0)
            self.invuln_timer = max(self.invuln_timer, 1.5)
            # Limpa projéteis inimigos próximos e empurra/causa dano em área
            aura_rad = 360.0
            for p in self.projectiles[:]:
                if math.hypot(p.x - self.player_x, p.y - (self.player_y - 45)) <= aura_rad:
                    self.projectiles.remove(p)
                    self.spawn_burst(p.x, p.y, [COL_GREEN_LIGHT, COL_GOLD, COL_WHITE], count=4, size=3)
            for m in self.minions[:]:
                d = math.hypot(m.x - self.player_x, m.y - (self.player_y - 45))
                if d <= aura_rad:
                    m.y = max(92.0, m.y - 75.0)
                    self._damage_minion(m, int(base_ult_dmg * 1.25), m.x, m.y, is_super=True, armor_pierce=True)
            if self.boss_alive and math.hypot(self.boss_x - self.player_x, self.boss_y - self.player_y) <= aura_rad + 120:
                self._damage_boss(int(base_ult_dmg * 1.4), self.boss_x, self.boss_y, is_super=True)
            self.ult_effects.append({
                "type": "heal_aura",
                "x": self.player_x,
                "y": self.player_y - 44,
                "t": 0.0,
                "dur": 1.45,
                "rad": aura_rad,
                "color": ucol,
            })
            self.explosions.append(ExplosionRing(self.player_x, self.player_y - 44, int(aura_rad), color=COL_GREEN_LIGHT, life=0.55))
            self.explosions.append(ExplosionRing(self.player_x, self.player_y - 44, int(aura_rad * 0.65), color=COL_GOLD, life=0.45))
            self.spawn_burst(self.player_x, self.player_y - 52, [COL_GREEN_LIGHT, COL_GOLD, COL_WHITE], count=34, speed_max=6.8, size=6)
            tag = f"BÊNÇÃO DA HORTA! +{healed} VIDA!" if healed > 0 else "BÊNÇÃO DA HORTA! +ESCUDO!"
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, tag, COL_GREEN_LIGHT, self.font_float))

        elif uid == "rake_storm":
            # Chapéu de Palha: 12 ancinhos bumerangue gigantes + puxa todo XP da arena
            total = 12 + extra_s
            for i in range(total):
                ang = -math.pi * 0.92 + (math.pi * 0.84) * (i / max(1, total - 1))
                vx = math.cos(ang) * 14.5
                vy = math.sin(ang) * 14.5
                self.player_shots.append(
                    PlayerShot(
                        self.player_x, self.player_y - 68, vx=vx, vy=vy,
                        damage=int(base_ult_dmg * 1.15), is_super=True, pierce=4, scale_bonus=1.45,
                        spin_speed=780.0, trail_colors=[COL_GOLD, COL_WHITE], boomerang=True,
                    )
                )
            for g in self.xp_gems:
                g.magnetized = True
            self.spawn_burst(self.player_x, self.player_y - 76, [COL_GOLD, COL_WHITE], count=26, speed_max=6.5, size=5)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

        elif uid == "dagger_barrage":
            # Explorador: 18 facas teleguiadas perfurantes
            total = 18 + extra_s * 2
            for i in range(total):
                off = i - (total - 1) / 2.0
                self.player_shots.append(
                    PlayerShot(
                        self.player_x + off * 4, self.player_y - 72,
                        vx=off * 1.15, vy=-15.8 - abs(off) * 0.15,
                        damage=int(base_ult_dmg * 0.72), is_super=True, pierce=2,
                        homing_bonus=8.0, crit_bonus=0.30, spin_speed=840.0,
                        trail_colors=[COL_GREEN_LIGHT, COL_WHITE],
                    )
                )
            self.spawn_burst(self.player_x, self.player_y - 76, [COL_GREEN_LIGHT, COL_WHITE], count=24, speed_max=6.2, size=5)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

        elif uid == "blizzard":
            # Casaco de Inverno: congela toda a horda + chuva de 16 lanças de gelo do céu
            for m in self.minions:
                m.slow_timer = max(m.slow_timer, 3.5)
            total = 16 + extra_s * 2
            for i in range(total):
                rx = random.uniform(60, self.WORLD_W - 60)
                ry = random.uniform(68, 120)
                self.player_shots.append(
                    PlayerShot(
                        rx, ry, vx=random.uniform(-1.5, 1.5), vy=13.5,
                        damage=int(base_ult_dmg * 1.1), is_super=True, pierce=3,
                        slow_duration=3.5, scale_bonus=1.3,
                        trail_colors=[COL_CYAN, COL_WHITE],
                    )
                )
            self.ult_effects.append({"type": "blizzard", "t": 0.0, "dur": 1.6, "color": ucol})
            self.spawn_burst(self.player_x, self.player_y - 76, [COL_CYAN, COL_WHITE], count=28, speed_max=7.0, size=5)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

        elif uid == "case_closed":
            # Detetive: marca até 10 alvos com raios críticos certeiros (3x dano!)
            targets = list(self.minions[:10])
            for m in targets:
                self.lightnings.append(LightningBeam(m.x, m.y))
                self.explosions.append(ExplosionRing(m.x, m.y, 68, color=COL_GOLD, life=0.35))
                self._damage_minion(m, int(base_ult_dmg * 2.4), m.x, m.y, is_super=True, extra_crit=1.0, armor_pierce=True)
            if self.boss_alive:
                self.lightnings.append(LightningBeam(self.boss_x, self.boss_y))
                self.explosions.append(ExplosionRing(self.boss_x, self.boss_y, 96, color=COL_GOLD, life=0.4))
                self._damage_boss(int(base_ult_dmg * 2.8), self.boss_x, self.boss_y, is_super=True, extra_crit=1.0)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

        elif uid == "high_noon":
            # Xerife da Horta: 16 balas douradas com +3 ricochetes pela arena!
            total = 16 + extra_s * 2
            for i in range(total):
                off = i - (total - 1) / 2.0
                self.player_shots.append(
                    PlayerShot(
                        self.player_x + (18 if i % 2 else -18), self.player_y - 68,
                        vx=off * 1.55, vy=-17.5,
                        damage=int(base_ult_dmg * 0.95), is_super=True, bounces=3 + self.build.bounce_count,
                        crit_bonus=0.25, trail_colors=[COL_GOLD, (255, 146, 56)],
                    )
                )
            self.spawn_burst(self.player_x, self.player_y - 76, [COL_GOLD, COL_WHITE], count=26, speed_max=7.2, size=5)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

        elif uid == "arcane_vortex":
            # Mago Botânico: vórtice violeta gigante no centro puxando inimigos e detonando em cadeia!
            vx_c = self.boss_x if self.boss_alive else self.WORLD_W * 0.5
            vy_c = self.boss_y if self.boss_alive else self.GROUND_Y * 0.42
            self.ult_effects.append({
                "type": "vortex",
                "x": vx_c,
                "y": vy_c,
                "t": 0.0,
                "dur": 2.4,
                "tick": 0.0,
                "dmg": int(base_ult_dmg * 0.85),
                "color": ucol,
            })
            self.explosions.append(ExplosionRing(vx_c, vy_c, 160, color=COL_PURPLE, life=0.5))
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

        elif uid == "royal_decree":
            # Lorde da Horta: 8 pilares de luz dourada pela arena + 3s invulnerabilidade!
            self.invuln_timer = max(self.invuln_timer, 3.0)
            pillars = 8
            step_x = self.WORLD_W / float(pillars + 1)
            for i in range(pillars):
                px = step_x * (i + 1)
                self.ult_effects.append({
                    "type": "pillar",
                    "x": px,
                    "t": 0.0,
                    "dur": 0.95,
                    "color": ucol,
                })
                for m in self.minions[:]:
                    if abs(m.x - px) <= 95:
                        self._damage_minion(m, int(base_ult_dmg * 2.1), m.x, m.y, is_super=True, armor_pierce=True)
                if self.boss_alive and abs(self.boss_x - px) <= 120:
                    self._damage_boss(int(base_ult_dmg * 1.4), self.boss_x, self.boss_y, is_super=True)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}! +3s IMUNE!", ucol, self.font_float))

        elif uid == "harvest_curse":
            # Espantalho Lendário: 14 corvos flamejantes teleguiados + drena 1 HP + slow global
            if self.lives < self.max_lives:
                self.lives = min(self.max_lives, self.lives + 1)
            for m in self.minions:
                m.slow_timer = max(m.slow_timer, 2.5)
            total = 14 + extra_s * 2
            for i in range(total):
                ang = (2.0 * math.pi * i) / total
                self.player_shots.append(
                    PlayerShot(
                        self.player_x, self.player_y - 68,
                        vx=math.cos(ang) * 12.5, vy=math.sin(ang) * 12.5 - 4.0,
                        damage=int(base_ult_dmg * 1.05), is_super=True, pierce=2,
                        homing_bonus=6.5, splash_radius=54,
                        trail_colors=[COL_GOLD, (248, 92, 42)],
                    )
                )
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

        elif uid == "pumpkin_meteor":
            # Cavaleiro Abóbora: 10 abóboras meteóricas gigantes chovendo do céu
            total = 10 + extra_s
            for i in range(total):
                rx = random.uniform(80, self.WORLD_W - 80)
                self.player_shots.append(
                    PlayerShot(
                        rx, 66.0 + random.uniform(0, 35),
                        vx=random.uniform(-2.0, 2.0), vy=12.5,
                        damage=int(base_ult_dmg * 1.55), is_super=True, pierce=2,
                        bounces=1, splash_radius=95, scale_bonus=1.55, spin_speed=520.0,
                        trail_colors=[(255, 134, 34), COL_GOLD],
                    )
                )
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

        elif uid == "orbital_overload":
            # Jardineiro Cyber: 14 raios orbitais ciano + limpa projéteis inimigos
            self.projectiles.clear()
            targets = list(self.minions[:14])
            for m in targets:
                self.lightnings.append(LightningBeam(m.x, m.y))
                self.explosions.append(ExplosionRing(m.x, m.y, 76, color=COL_CYAN, life=0.35))
                self._damage_minion(m, int(base_ult_dmg * 2.0), m.x, m.y, is_super=True, armor_pierce=True)
            if self.boss_alive:
                for ox in (-36, 0, 36):
                    self.lightnings.append(LightningBeam(self.boss_x + ox, self.boss_y))
                self._damage_boss(int(base_ult_dmg * 2.5), self.boss_x, self.boss_y, is_super=True)
            self.spawn_burst(self.player_x, self.player_y - 76, [COL_CYAN, COL_WHITE], count=30, speed_max=7.5, size=5)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

        elif uid == "system_wipe":
            # ENTITY_0x00: SYSTEM.KILL_ALL() — explosão de glitch que limpa a tela e mata TUDO, inclusive Chefes!
            self.projectiles.clear()
            self.hazard_zones.clear()
            self.boss_clone_pos = None
            self.boss_wind_timer = 0.0
            for m in self.minions[:]:
                self.explosions.append(ExplosionRing(m.x, m.y, 70, color=(72, 255, 118), life=0.32))
                kill_dmg = max(999999, int(getattr(m, "hp", 999)) + 99999)
                self._damage_minion(m, kill_dmg, m.x, m.y, is_super=True, armor_pierce=True)
            for ml in self.moles[:]:
                self.explosions.append(ExplosionRing(*ml.get_rect().center, 58, color=(255, 48, 220), life=0.28))
                self.moles.remove(ml)
                record_bestiary_kill(self.meta,"mole",1)
                self.score += 150
            if self.boss_alive:
                for ox_b in (-48, 0, 48):
                    self.lightnings.append(LightningBeam(self.boss_x + ox_b, self.boss_y))
                self.explosions.append(ExplosionRing(self.boss_x, self.boss_y, 160, color=(255, 48, 220), life=0.45))
                self._damage_boss(int(self.boss_hp) + 99999, self.boss_x, self.boss_y, is_super=True)
            self.glitch_flash = 0.85
            self.shake_timer = 0.45
            self.shake_intensity = 12
            self.ult_effects.append({"type": "system_wipe", "t": 0.0, "dur": 1.1})
            self.spawn_burst(self.player_x, self.player_y - 60, [(72, 255, 118), (255, 48, 220), (0, 240, 255)], count=45, speed_max=9.0, size=5)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, "SYSTEM.KILL_ALL() // 0x00", (72, 255, 118), self.font_float))
            for idx_w, wtxt in enumerate(["0101010", "PURGED", "0xDEAD", "NULL"]):
                self.floating_texts.append(
                    FloatingText(self.WORLD_W * (0.2 + 0.2 * idx_w), 210 + (idx_w % 2) * 70, wtxt, (255, 48, 220) if idx_w % 2 else (0, 240, 255), self.font_float)
                )

        else:
            total = 7 + extra_s
            self._spawn_fan_shots(total, damage_mult=1.0, is_super=True)
            self.spawn_burst(self.player_x, self.player_y - 98, [COL_GOLD, COL_WHITE, COL_GREEN_LIGHT], count=24, speed_max=6.5, size=6)
            self.floating_texts.append(FloatingText(self.player_x, self.player_y - 118, f"{uname}!", ucol, self.font_float))

    def _update_ult_effects(self, dt):
        for ef in self.ult_effects[:]:
            ef["t"] += dt
            if ef["t"] >= ef["dur"]:
                self.ult_effects.remove(ef)
                continue
            et = ef["type"]
            if et == "heal_aura":
                # Mantém a aura acompanhando o jogador e solta partículas de cura subindo
                ef["x"] = self.player_x
                ef["y"] = self.player_y - 44
                if random.random() < 0.55 and self.settings.get("particles_enabled", True):
                    ang = random.uniform(0, 6.28)
                    dist = random.uniform(14, ef["rad"] * min(1.0, ef["t"] / 0.55))
                    px = ef["x"] + math.cos(ang) * dist
                    py = ef["y"] + math.sin(ang) * dist * 0.55
                    self.particles.append(Particle(px, py, random.uniform(-0.6, 0.6), random.uniform(-3.8, -1.6), random.choice([COL_GREEN_LIGHT, COL_GOLD, COL_WHITE]), size=4, life=0.45))
            elif et == "vortex":
                vx_c, vy_c = ef["x"], ef["y"]
                for m in self.minions:
                    dx, dy = vx_c - m.x, vy_c - m.y
                    d = math.hypot(dx, dy)
                    if 18 < d < 460:
                        pull = 340.0 * dt
                        m.x += (dx / d) * pull
                        m.y += (dy / d) * pull
                ef["tick"] += dt
                if ef["tick"] >= 0.35:
                    ef["tick"] = 0.0
                    self.explosions.append(ExplosionRing(vx_c, vy_c, 150, color=COL_PURPLE, life=0.32))
                    for m in self.minions[:]:
                        if math.hypot(m.x - vx_c, m.y - vy_c) <= 175:
                            self._damage_minion(m, ef["dmg"], m.x, m.y, is_super=True, armor_pierce=True)
                    if self.boss_alive and math.hypot(self.boss_x - vx_c, self.boss_y - vy_c) <= 210:
                        self._damage_boss(ef["dmg"], self.boss_x, self.boss_y, is_super=True)

    def _draw_ult_effects(self, surface):
        for ef in self.ult_effects:
            p = max(0.0, min(1.0, ef["t"] / max(0.01, ef["dur"])))
            et = ef["type"]
            if et == "heal_aura":
                cx, cy = int(ef["x"]), int(ef["y"])
                max_r = int(ef["rad"])
                cur_r = int(max_r * min(1.0, p * 2.1))
                alpha = int(170 * (1.0 - p))
                if cur_r > 8 and alpha > 6:
                    aura = pygame.Surface((cur_r * 2 + 8, cur_r * 2 + 8), pygame.SRCALPHA)
                    ac = (cur_r + 4, cur_r + 4)
                    pygame.draw.circle(aura, (88, 236, 118, max(0, alpha // 3)), ac, cur_r)
                    pygame.draw.circle(aura, (124, 255, 138, alpha), ac, cur_r, 4)
                    r2 = max(6, int(cur_r * 0.68))
                    pygame.draw.circle(aura, (255, 224, 88, alpha), ac, r2, 3)
                    # Cruz de cura pulsante acima do herói
                    plus_s = 14
                    pygame.draw.rect(aura, (240, 255, 220, alpha), (ac[0] - 3, ac[1] - plus_s, 6, plus_s * 2))
                    pygame.draw.rect(aura, (240, 255, 220, alpha), (ac[0] - plus_s, ac[1] - 3, plus_s * 2, 6))
                    surface.blit(aura, (cx - cur_r - 4, cy - cur_r - 4))
            elif et == "vortex":
                cx, cy = int(ef["x"]), int(ef["y"])
                rad = int(135 * (1.0 - 0.25 * p) + math.sin(ef["t"] * 12.0) * 10)
                alpha = int(190 * (1.0 - p * 0.6))
                if rad > 10 and alpha > 8:
                    vs = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
                    vc = (rad + 4, rad + 4)
                    pygame.draw.circle(vs, (132, 64, 224, alpha // 3), vc, rad)
                    pygame.draw.circle(vs, (196, 134, 255, alpha), vc, rad, 4)
                    pygame.draw.circle(vs, (126, 250, 178, alpha), vc, max(8, rad // 2), 3)
                    surface.blit(vs, (cx - rad - 4, cy - rad - 4))
            elif et == "pillar":
                px = int(ef["x"])
                w = int(68 * (1.0 - p * 0.65))
                alpha = int(200 * (1.0 - p))
                if w > 4 and alpha > 8:
                    ps = pygame.Surface((w + 16, self.GROUND_Y), pygame.SRCALPHA)
                    pygame.draw.rect(ps, (255, 218, 78, alpha // 2), (0, 56, w + 16, self.GROUND_Y - 56))
                    pygame.draw.rect(ps, (255, 252, 220, alpha), (8, 56, w, self.GROUND_Y - 56))
                    surface.blit(ps, (px - (w + 16) // 2, 0))
            elif et == "blizzard":
                alpha = int(68 * (1.0 - p))
                if alpha > 4:
                    bs = pygame.Surface((self.WORLD_W, self.WORLD_H), pygame.SRCALPHA)
                    bs.fill((120, 224, 255, alpha))
                    surface.blit(bs, (0, 0))
            elif et == "system_wipe":
                alpha = int(170 * (1.0 - p))
                if alpha > 6:
                    ws = pygame.Surface((self.WORLD_W, self.WORLD_H), pygame.SRCALPHA)
                    ws.fill((18, 255, 108, max(0, alpha // 3)))
                    rad_w = int(self.WORLD_W * p * 1.15)
                    pygame.draw.circle(ws, (72, 255, 118, alpha), (int(self.player_x), int(self.player_y - 44)), max(12, rad_w), 6)
                    pygame.draw.circle(ws, (255, 48, 220, alpha), (int(self.player_x), int(self.player_y - 44)), max(8, int(rad_w * 0.72)), 4)
                    for gy in range(0, self.WORLD_H, 28):
                        if ((gy // 28) + int(ef["t"] * 24)) % 3 == 0:
                            pygame.draw.rect(ws, (0, 240, 255, max(0, alpha // 2)), (0, gy, self.WORLD_W, 5))
                    surface.blit(ws, (0, 0))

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

        # 2. Bomba de Pimenta (AoE) + Evolução Lança Supernova!
        exp_r = self.build.explosive_radius
        if exp_r > 0:
            supernova = self.build.has_evo("evo_plasma_lance")
            ring_col = (255, 92, 48) if (supernova and is_crit) else (255, 142, 36)
            eff_r = int(exp_r * 1.2) if (supernova and is_crit) else exp_r
            if self.settings.get("particles_enabled", True):
                self.explosions.append(ExplosionRing(hit_x, hit_y, eff_r, color=ring_col))
            self.sfx.play("explosion")
            if supernova and is_crit:
                self._trigger_hitstop(0.028)
                self.floating_texts.append(
                    FloatingText(hit_x, hit_y - 26, "SUPERNOVA!", (255, 118, 68), self.font_h2, life=0.75, vy=-62, pop_scale=1.4)
                )
            splash_mult = 0.58 if supernova else 0.35
            splash_dmg = max(5, int(self.build.shot_damage * splash_mult))
            for m in self.minions[:]:
                if math.hypot(m.x - hit_x, m.y - hit_y) <= eff_r:
                    self._damage_minion(m, splash_dmg, m.x, m.y, from_proc=True)
            # Apenas a evolução Lança Supernova apaga projéteis inimigos com a explosão!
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
                self._damage_boss(dmg, tx, ty, is_super=False, from_proc=True, element="spark")
            elif obj in self.minions:
                self._damage_minion(obj, dmg, tx, ty, from_proc=True, element="spark")
            self.lightnings.append(LightningBeam(tx, ty))
            lbl = f"OLIMPO -{dmg}!" if olympus else f"RAIO -{dmg}!"
            self.floating_texts.append(FloatingText(tx, ty - 24, lbl, COL_GOLD if olympus else COL_CYAN, self.font_hud, life=0.6))
        if targets:
            if olympus:
                self.add_super_charge(5.5)
            self.sfx.play("lightning")
            self.shake_timer = max(self.shake_timer, 0.10)
            self.shake_intensity = max(self.shake_intensity, 4)

    def _record_dps(self, dmg):
        if dmg <= 0:
            return
        now_s = pygame.time.get_ticks() / 1000.0
        self.dps_events.append((now_s, float(dmg)))
        cutoff = now_s - 3.0
        while self.dps_events and self.dps_events[0][0] < cutoff:
            self.dps_events.popleft()
        total_d = sum(v for _t, v in self.dps_events)
        self.current_dps = total_d / 3.0
        if self.current_dps > self.peak_dps:
            self.peak_dps = self.current_dps

    def _damage_boss(self, dmg, hit_x, hit_y, is_super=False, from_proc=False, extra_crit=0.0, element=None):
        if not self.boss_alive:
            return
        crit_p = min(0.78, self.build.crit_chance + get_meta_bonuses(self.meta)["bonus_crit"] + (0.10 if self.active_relic_id == "glass_scythe" else 0.0) + extra_crit)
        is_crit = (not from_proc) and (random.random() < crit_p)
        final_dmg = int(round(dmg * self.build.crit_mult)) if is_crit else dmg
        if self.duel and self.duel.exposed:
            if self.world_attempt:
                self.world_attempt.connected=True
            final_dmg = round(final_dmg*1.65)
        if self.register and self.register.buff and self.register.index == 0:
            final_dmg = max(1, final_dmg // 2)
        if self.quest.fight:
            final_dmg = self.quest.special_damage(self, final_dmg)
            if not final_dmg:
                return
        final_dmg = revolt.impact(self,self,final_dmg,hit_x,hit_y,is_crit,element)
        if self.attempt and self.duel and self.duel.exposed:
            self.attempt.count("opening",min(final_dmg,self.boss_hp))
        self._record_dps(final_dmg)
        self.boss_hp = max(0, self.boss_hp - final_dmg)
        self.boss_hit_flash = 0.08
        self.boss_recoil = max(self.boss_recoil, 0.07)
        if not from_proc:
            self.sfx.play("boss_hit")
            self.add_super_charge((3. if self.weather.live(self,3) else 2.) if not is_super else 0.)
            if self.world_attempt and (is_super or is_crit) and self.settings.get("duel_pause",True):
                self._trigger_hitstop(.032)
        self.spawn_burst(
            hit_x,
            hit_y,
            [COL_GOLD, COL_WHITE, self.current_boss()["accent"]],
            count=12 if (is_crit or is_super) else 6,
            speed_max=4.6,
            size=6 if (is_crit or is_super) else 4,
        )
        if is_crit:
            self._spawn_damage_number(hit_x, hit_y, final_dmg, is_crit=True)
            self.shake_timer = max(self.shake_timer, 0.065)
            self.shake_intensity = max(self.shake_intensity, 3)
        elif is_super:
            self._spawn_damage_number(hit_x, hit_y, final_dmg, tag="SUPER", color=COL_GOLD)
        elif not from_proc:
            self._spawn_damage_number(hit_x, hit_y, final_dmg, color=COL_WHITE)

        # Solta um cristalzinho de XP com cadência equilibrada em modo roguelike
        if self.is_roguelike_mode() and not from_proc and random.random() < 0.08:
            self.xp_gems.append(XPGem(hit_x, hit_y, value=8))

        if not from_proc:
            self._trigger_hit_synergies(hit_x, hit_y, is_crit, is_super)

        if self.boss_alive and self.boss_hp <= 0:
            self._on_boss_defeated()

    def _damage_minion(self, minion, dmg, hit_x, hit_y, is_super=False, from_proc=False, extra_crit=0.0, armor_pierce=False, element=None):
        if minion not in self.minions:
            return
        crit_p = min(0.78, self.build.crit_chance + get_meta_bonuses(self.meta)["bonus_crit"] + (0.10 if self.active_relic_id == "glass_scythe" else 0.0) + extra_crit)
        is_crit = (not from_proc) and (random.random() < crit_p)
        final_dmg = int(round(dmg * self.build.crit_mult)) if is_crit else dmg
        # Sinergias de Dano: Casaco de Inverno (+25% em congelados) & Espantalho (+20% em alvos próximos)
        if self.player_skin_id == "winter_parka" and minion.slow_timer > 0:
            final_dmg = int(round(final_dmg * 1.25))
        elif self.player_skin_id == "scarecrow_legend" and math.hypot(minion.x - self.player_x, minion.y - self.player_y) <= 210.0:
            final_dmg = int(round(final_dmg * 1.20))
        armored_hit = False
        if (self.quest.mission == "armor" and not (is_super or armor_pierce or from_proc)
                and (self.player_x-minion.x)*minion.vx > 0):
            self.quest.say("Armadura! Ataque pelas costas ou use o especial.", 1.3)
            return
        if (not (is_super or armor_pierce) and enemy_life.protected(minion,self.minions)):
            final_dmg = max(1,round(final_dmg*.75))
        if minion.elite_mod == "blindado" and not is_crit:
            final_dmg = max(1, int(round(final_dmg * 0.68)))
        if minion.archetype == "armored_beetle" and not (armor_pierce or is_crit or is_super or from_proc):
            # Na Horta do Poente, derrubar os alvos expõe a patrulha blindada.
            battle = self.quest.battle
            progress = battle.step / len(battle.positions) if battle and battle.kind == "shot" else 0.
            final_dmg = max(2, round(final_dmg * (.35 + .40 * progress)))
            armored_hit = True
        if self.duel and self.duel.exposed and hasattr(minion,"piece"):
            final_dmg = round(final_dmg*1.3)
        final_dmg = revolt.impact(self,minion,final_dmg,hit_x,hit_y,is_crit,element)
        minion.hp -= final_dmg
        self._record_dps(final_dmg)
        minion.hit_flash = 0.08
        minion.hurt = .19
        if not from_proc:
            if minion.hp > 0:
                self.sfx.play("armor_clang" if armored_hit else "boss_hit")
            self.add_super_charge((2.8 if self.weather.live(self,3) else 1.8) if not is_super else 0.0)
        self.spawn_burst(hit_x, hit_y, [(180, 210, 240), COL_WHITE] if armored_hit else [COL_GOLD, COL_WHITE, COL_GREEN_LIGHT], count=6, speed_max=3.8, size=4)
        if is_crit:
            self._spawn_damage_number(hit_x, hit_y, final_dmg, is_crit=True)
            self.shake_timer = max(self.shake_timer, 0.06)
            self.shake_intensity = max(self.shake_intensity, 3)
            # Sinergias de Crítico: Explorador (+1.5s Turbo) e Xerife (+1 bala ricocheteadora!)
            if self.player_skin_id == "explorer":
                self.speed_timer = max(self.speed_timer, 1.5)
            elif self.player_skin_id == "cowboy" and not from_proc:
                ang_r = random.uniform(-math.pi, 0.0)
                self.player_shots.append(
                    PlayerShot(hit_x, hit_y, vx=math.cos(ang_r) * 16.0, vy=math.sin(ang_r) * 16.0, damage=max(8, int(final_dmg * 0.6)), bounces=2, trail_colors=[COL_GOLD, (255, 146, 56)])
                )
        elif armored_hit:
            self._spawn_damage_number(hit_x, hit_y, final_dmg, tag="EXPOSTO" if progress == 1 else "BLINDADO", color=COL_GOLD if progress == 1 else (170, 206, 244))
        elif minion.slow_timer > 0 and not from_proc:
            self._spawn_damage_number(hit_x, hit_y, final_dmg, color=COL_CYAN)
        elif not from_proc:
            self._spawn_damage_number(hit_x, hit_y, final_dmg, color=COL_CREAM)
        if not from_proc:
            self._trigger_hit_synergies(hit_x, hit_y, is_crit, is_super)

        if minion.hp <= 0 and minion in self.minions:
            self.minions.remove(minion)
            enemy_life.defeated(self,minion)
            if self.attempt and not self.walkway and not self.on_ground:
                self.attempt.count("air")
            self.sfx.play("enemy_kill")
            self.streak += 1
            self.best_combo = max(self.best_combo, self.get_combo_multiplier())
            sc_val = int(round(minion.score_value * 1.20)) if self.player_skin_id == "royal_lord" else minion.score_value
            self.add_score(sc_val, minion.x, minion.y, color=COL_GREEN_LIGHT)
            self.spawn_burst(minion.x, minion.y, [COL_GOLD, COL_GREEN_LIGHT, COL_WHITE], count=14, size=5)
            add_meta_stat(self.meta, "enemies_killed", 1)
            key = minion.species if hasattr(minion,"rebel") or hasattr(minion,"orchard_kind") else minion.archetype
            revolt.record(self,key)
            if minion.elite_mod in revolt.IDS[6:]:
                revolt.record(self,minion.elite_mod)
            if key in ("abbess","bell"):
                self.arena_chests.append(ArenaChest(minion.x,minion.y,is_boss=True))
            if key=="coin":
                grant_instant_spoils(self.meta,12)
                self.run_bonus_spoils+=12
                self.meta=save_meta_progress(self.meta)
                self.floating_texts.append(FloatingText(minion.x,minion.y-60,"+12 ESPÓLIOS",COL_GOLD,self.font_small))

            if minion.is_elite:
                self._trigger_hitstop(0.032)
                self.shake_timer = max(self.shake_timer, 0.16)
                self.shake_intensity = max(self.shake_intensity, 6)
                self.run_elites_killed += 1
                add_meta_stat(self.meta, "elites_killed", 1)
                cur_w = (
                    self.infinite_wave
                    if self.is_infinite_like()
                    else (self.stage_index * 5 + self.campaign_wave)
                )
                sp_amt = max(1, int(round((6 + min(8, cur_w // 4)) * self._total_spoils_mult())))
                grant_instant_spoils(self.meta, sp_amt)
                self.run_bonus_spoils += sp_amt
                self.meta = save_meta_progress(self.meta)
                self.floating_texts.append(
                    FloatingText(minion.x, minion.y - 34, f"+{sp_amt} ESPÓLIOS!", COL_GOLD, self.font_float, life=1.25, pop_scale=1.25)
                )
                if self.is_roguelike_mode() and not self.walkway:
                    has_evo_ready = bool(self.build.available_evolutions())
                    drop_chance = 0.20 + (0.10 if has_evo_ready else 0.0) + self.elites_since_chest * 0.06
                    if self.elites_since_chest >= 5 or random.random() < drop_chance:
                        self.arena_chests.append(ArenaChest(minion.x, minion.y, is_boss=False))
                        self.elites_since_chest = 0
                        self.sfx.play("chest_drop")
                    else:
                        self.elites_since_chest += 1
                if minion.elite_mod == "divisor" and not minion.elite_split_child:
                    child_hp = max(10, int(round(minion.max_hp * 0.35)))
                    for offset_x in (-28, 28):
                        cx = max(90.0, min(float(self.WORLD_W - 90), minion.x + offset_x))
                        self._spawn_stage_enemy(
                            minion.kind_idx,
                            variant_idx=0,
                            wave_num=max(1, cur_w),
                            split_pos=(cx, minion.y),
                            split_hp=child_hp,
                        )

            # Dropa cristais de XP equilibrados (sem poluir em hordas gigantes!)
            if self.is_infinite_like() and self.infinite_wave >= 10:
                self.xp_gems.append(XPGem(minion.x, minion.y, value=9))
            else:
                for _ in range(max(1, minion.xp_gems)):
                    self.xp_gems.append(XPGem(minion.x, minion.y, value=10))
            # Drops de Jardinagem (Sementes de Cultivo e Gotas de Água!)
            if self.is_roguelike_mode() and not minion.elite_split_child:
                if minion.is_elite:
                    self.garden_drops.append(GardenDrop("seed", minion.x - 14, minion.y))
                    self.garden_drops.append(GardenDrop("water", minion.x + 14, minion.y))
                else:
                    no_plants = all(b.plant_type is None for b in self.garden_beds)
                    if self.garden_seeds == 0 and no_plants:
                        self.garden_drops.append(GardenDrop("seed", minion.x, minion.y))
                    else:
                        r_drop = random.random()
                        if r_drop < 0.16:
                            self.garden_drops.append(GardenDrop("seed", minion.x, minion.y))
                        elif r_drop < 0.38:
                            self.garden_drops.append(GardenDrop("water", minion.x, minion.y))
            if self.is_infinite_like() and self.wave_pending_spawns > 0:
                self.minion_spawn_timer = min(self.minion_spawn_timer, 0.14)
            if not self.wave_pending_spawns or minion.is_elite or self.meta.get("stats", {}).get("enemies_killed", 0) in (25, 250, 2000):
                self._check_achievements()

    def _damage_mole(self, mole, dmg, hit_x, hit_y, is_super=False, from_proc=False, extra_crit=0.0):
        if mole not in self.moles or mole.state != "EMERGED":
            return
        crit_p = min(0.78, self.build.crit_chance + get_meta_bonuses(self.meta)["bonus_crit"] + (0.10 if self.active_relic_id == "glass_scythe" else 0.0) + extra_crit)
        is_crit = (not from_proc) and (random.random() < crit_p)
        final_dmg = int(round(dmg * self.build.crit_mult)) if is_crit else dmg
        mole.hp -= final_dmg
        self._record_dps(final_dmg)
        mole.hit_flash = 0.08
        if not from_proc:
            if mole.hp > 0:
                self.sfx.play("boss_hit")
            self.add_super_charge(1.8 if not is_super else 0.0)
            self._trigger_hit_synergies(hit_x, hit_y, is_crit, is_super)
        self.spawn_burst(hit_x, hit_y, [COL_GOLD, COL_WHITE, (164, 108, 62)], count=6, speed_max=3.8, size=4)
        if is_crit:
            self._spawn_damage_number(hit_x, hit_y, final_dmg, is_crit=True)
        elif not from_proc:
            self._spawn_damage_number(hit_x, hit_y, final_dmg, color=COL_CREAM)

        if mole.hp <= 0 and mole in self.moles:
            self.moles.remove(mole)
            self.sfx.play("enemy_kill")
            self.streak += 1
            self.best_combo = max(self.best_combo, self.get_combo_multiplier())
            self.add_score(mole.score_value, mole.x, mole.ground_y - 36, color=COL_GREEN_LIGHT)
            self.spawn_burst(mole.x, mole.ground_y - 24, [COL_GOLD, COL_GREEN_LIGHT, COL_WHITE], count=14, size=5)
            add_meta_stat(self.meta, "enemies_killed", 1)
            record_bestiary_kill(self.meta, "mole", 1)
            for _ in range(mole.xp_gems):
                self.xp_gems.append(XPGem(mole.x, mole.ground_y - 22, value=11))

    def _update_boss_phase2(self, dt, cfg):
        """Mecânicas exclusivas de 2ª Fase (50% HP — Fúria) para cada um dos 6 Chefes!"""
        pat = cfg["pattern"]
        if not self.boss_phase2_announced:
            self.boss_phase2_announced = True
            self.boss_phase2_timer = 1.6
            self.shake_timer = max(self.shake_timer, 0.35)
            self.shake_intensity = max(self.shake_intensity, 9)
            self.sfx.play("elite_spawn")
            p2_names = {
                "carrot": "FASE 2: BROTOS SUBTERRÂNEOS!",
                "broccoli": "FASE 2: ESPOROS TÓXICOS NA ARENA!",
                "onion": "FASE 2: VENDAVAL DE LÁGRIMAS!",
                "pepper": "FASE 2: CHÃO EM CHAMAS!",
                "potato": "FASE 2: TERREMOTO DA HORTA!",
                "eggplant": "FASE 2: PILARES ARCANOS & CLONE SOMBRIO!",
            }
            self.stage_banner_title = f"{cfg['name']} — FÚRIA!"
            self.stage_banner_sub = p2_names.get(pat, "ATAQUES INTENSIFICADOS!")
            if self.selected_mode == "CAMPAIGN":
                self.stage_banner_title = p2_names.get(pat, "FÚRIA: ECOS DE PALHA!")
                self.stage_banner_sub = FURY[6 if self.register else self.stage_index]
                self.dialogue_voice.begin(cfg["name"], self.stage_banner_sub)
                self.fury_elapsed = 0
            self.stage_banner_timer = 2.8
            self.spawn_burst(self.boss_x, self.boss_y_base, [COL_RED_LIGHT, COL_GOLD, cfg["accent"]], count=28, speed_max=7.2, size=6)


        revolt.transform(self,pat)
        self.boss_phase2_timer -= dt
        if self.boss_phase2_timer > 0 or (self.duel and self.duel.state!="wait"):
            return
        self.boss_phase2_timer = 3.6 if pat != "potato" else 4.0
        if self.final_form:
            revolt.cast(self,BossProjectile)
            return

        if pat == "carrot":
            for off in (-150, 0, 150):
                rx = max(90, min(self.WORLD_W - 90, self.player_x + off))
                self.hazard_zones.append(HazardZone("root_spike", rx, self.GROUND_Y, width=54, height=84, duration=1.2, telegraph=0.75))
        elif pat == "broccoli":
            for _ in range(2):
                rx = random.randint(180, self.WORLD_W - 180)
                self.hazard_zones.append(HazardZone("acid", rx, self.GROUND_Y, width=165, height=24, duration=4.4, telegraph=0.55))
        elif pat == "onion":
            self.boss_wind_dir = random.choice((-1, 1))
            self.boss_wind_timer = 2.6
            dir_txt = "VENTO PARA DIREITA >>>" if self.boss_wind_dir > 0 else "<<< VENTO PARA ESQUERDA"
            self.floating_texts.append(FloatingText(self.WORLD_W * 0.5, 220, dir_txt, COL_CYAN, self.font_hud, life=1.4))
        elif pat == "pepper":
            for _ in range(3):
                rx = random.randint(150, self.WORLD_W - 150)
                self.hazard_zones.append(HazardZone("fire", rx, self.GROUND_Y, width=185, height=28, duration=4.2, telegraph=0.65))
        elif pat == "potato":
            self.shake_timer = max(self.shake_timer, 0.45)
            self.shake_intensity = max(self.shake_intensity, 10)
            for _ in range(5):
                rx = random.randint(100, self.WORLD_W - 100)
                self.projectiles.append(
                    BossProjectile(cfg["proj_kind"], cfg["proj_sprite"], rx, 88, 5.0, vx=random.uniform(-1.0, 1.0), bounces=1, gravity=0.05, warning_time=0.45)
                )
        elif pat == "eggplant":
            self.boss_clone_pos = (self.WORLD_W - self.boss_x, self.boss_y_base)
            for off in (-180, 180):
                px = max(120, min(self.WORLD_W - 120, self.player_x + off))
                self.hazard_zones.append(HazardZone("arcane_pillar", px, self.GROUND_Y, width=68, height=self.GROUND_Y, duration=1.1, telegraph=0.85))
            cx_cl, cy_cl = self.boss_clone_pos
            for vx_c in (-2.0, 0.0, 2.0):
                self.projectiles.append(BossProjectile(cfg["proj_kind"], cfg["proj_sprite"], cx_cl, cy_cl + 40, 4.4, vx=vx_c))

    def _on_boss_defeated(self):
        if self.world_attempt and self.boss_alive and world_trophies.eligible(self):
            self.world_result=self.world_attempt.finish(self)
        self.world_attempt=None
        if self.duel:
            self.duel.stats.finish(self,self.duel.phase)
        # A última fase do jardim real inclui o duelo de Seu Trapo.
        if self.attempt and (self.stage_index!=5 or self.register or self.quest.fight):
            self.attempt.finish(self)
        self.duel = None
        cfg = self.current_boss()
        self.boss_alive = False
        if self.quest.fight:
            if self.quest.fight=="orchard":
                revolt.record(self,"boss_orchard")
            self.pending_post = self.quest.route + "_end" if self.quest.route else f"won{self.stage_index+1}"
            self.quest.comfort = self.quest.split = self.quest.pilot = False
            self.stage_clear_timer = 1.6
            self.celebrate_timer = 1.2
            self.sfx.play("boss_defeat")
            self.projectiles.clear()
            self.minions.clear()
            self.hazard_zones.clear()
            self.add_score(cfg["reward"], self.boss_x, self.boss_y, color=COL_GOLD)
            self.lives = min(self.max_lives, self.lives + 1)
            self.bosses_defeated += 1
            return
        if self.selected_mode == "CAMPAIGN":
            self.pending_post = "post7" if self.register else f"post{self.stage_index + 1}"
        self.celebrate_timer = 1.8
        self.bosses_defeated += 1
        if not self.boss_took_damage:
            self.flawless_boss_this_run = True
        heat_now = int(self.plague_summary.get("heat_level", 0))
        if heat_now > int(self.meta.get("best_plague_cleared", 0)):
            self.meta["best_plague_cleared"] = heat_now
        self._trigger_hitstop(0.045)
        add_meta_stat(self.meta, "bosses_killed", 1)
        record_bestiary_kill(self.meta, f"boss_{cfg['pattern']}", 1)
        self.meta = save_meta_progress(self.meta)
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
            heal_amt = 2 if self.active_relic_id == "dew_chalice" else 1
            self.lives = min(self.max_lives, self.lives + heal_amt)
            self.floating_texts.append(
                FloatingText(self.player_x, self.player_y - 125, f"+{heal_amt} VIDA BÔNUS!", COL_RED_LIGHT, self.font_float)
            )

        self.stage_clear_timer = 1.6
        spoils_mult = self._total_spoils_mult()
        has_evo_ready = bool(self.build.available_evolutions())
        boss_chest_chance = 0.45 + (0.20 if has_evo_ready else 0.0)
        drop_boss_chest = self.is_roguelike_mode() and (
            self.bosses_since_chest >= 1 or random.random() < boss_chest_chance
        )
        if self.is_infinite_like():
            next_w = self.infinite_wave + 1
            if drop_boss_chest:
                self.bosses_since_chest = 0
                self.elites_since_chest = 0
                self.arena_chests.append(
                    ArenaChest(
                        self.boss_x,
                        min(self.boss_y_base, self.GROUND_Y - 120),
                        is_boss=True,
                        after_callback=lambda w=next_w: self._start_infinite_wave(w),
                    )
                )
                self.sfx.play("chest_drop")
                self.stage_banner_title = f"CHEFE {cfg['name']} DERROTADO!"
                self.stage_banner_sub = "PEGUE O BAÚ DO CHEFE NA ARENA!"
                self.stage_banner_timer = 3.0
            else:
                self.bosses_since_chest += 1
                sp_boss = max(1, int(round(random.randint(18, 28) * spoils_mult)))
                grant_instant_spoils(self.meta, sp_boss)
                self.run_bonus_spoils += sp_boss
                self.meta = save_meta_progress(self.meta)
                self.floating_texts.append(
                    FloatingText(self.boss_x, min(self.boss_y_base, self.GROUND_Y - 120), f"+{sp_boss} ESPÓLIOS!", COL_GOLD, self.font_float, life=1.4, pop_scale=1.3)
                )
                self.stage_banner_title = f"CHEFE {cfg['name']} DERROTADO!"
                self.stage_banner_sub = f"Recompensa tática antes da Onda {next_w}!"
                self.stage_banner_timer = 2.4
        elif self.stage_index < len(self.boss_configs) - 1:
            if self.is_roguelike_mode():
                def _open_exit():
                    self._enter_walkway("world")

                if drop_boss_chest:
                    self.bosses_since_chest = 0
                    self.elites_since_chest = 0
                    self.arena_chests.append(
                        ArenaChest(
                            self.boss_x,
                            min(self.boss_y_base, self.GROUND_Y - 120),
                            is_boss=True,
                            after_callback=_open_exit,
                        )
                    )
                    self.sfx.play("chest_drop")
                    self.stage_banner_title = f"{cfg['name']} DERROTADO!"
                    self.stage_banner_sub = "PEGUE O BAÚ DO CHEFE PARA EVOLUIR!"
                    self.stage_banner_timer = 3.0
                else:
                    self.bosses_since_chest += 1
                    sp_boss = max(1, int(round(random.randint(16, 24) * spoils_mult)))
                    grant_instant_spoils(self.meta, sp_boss)
                    self.run_bonus_spoils += sp_boss
                    self.meta = save_meta_progress(self.meta)
                    self.floating_texts.append(
                        FloatingText(self.boss_x, min(self.boss_y_base, self.GROUND_Y - 120), f"+{sp_boss} ESPÓLIOS!", COL_GOLD, self.font_float, life=1.4, pop_scale=1.3)
                    )
                    self.stage_banner_title = f"{cfg['name']} DERROTADO!"
                    self.stage_banner_sub = "Prepare-se para escolher sua melhoria!"
                    self.stage_banner_timer = 2.0
            else:
                nxt = self.boss_configs[self.stage_index + 1]
                self.stage_banner_title = f"{cfg['name']} DERROTADO!"
                self.stage_banner_sub = f"Próximo: {nxt['name']} ({nxt['map_name']})"
                self.stage_banner_timer = 2.0
        else:
            self.stage_banner_title = f"{cfg['name']} DERROTADO!"
            self.stage_banner_sub = "Quem vendeu o adubo?" if self.pending_post == "post6" else "VOCÊ SALVOU TODA A HORTA!"
            self.stage_banner_timer = 2.2
        self._check_achievements(plague_boss_cleared=heat_now)

    def update_ambient(self, dt):
        orb_spd = 5.4 if self.build.has_evo("evo_thunder_lord") else 3.6
        self.orbital_angle = (self.orbital_angle + orb_spd * dt) % math.tau
        if self.build.lightning_cooldown > 0:
            self.build.lightning_cooldown = max(0.0, self.build.lightning_cooldown - dt)
        if not self.settings.get("animations_enabled", True):
            return
        self.sun_angle = (self.sun_angle + 24.0 * dt) % 360.0
        for c in self.clouds:
            c["x"] += c["speed"] * dt
            if c["x"] > self.WORLD_W + 70:
                c["x"] = -70.0
        for m in self.ambient_motes:
            m["x"] += (m["vx"] + math.sin(self.sun_angle * 0.08 + m["phase"]) * 12.0) * dt
            m["y"] += m["vy"] * dt
            if m["y"] < 70:
                m["y"] = float(self.GROUND_Y - 120)
                m["x"] = random.uniform(20, self.WORLD_W - 20)
            elif m["y"] > self.GROUND_Y - 110:
                m["y"] = 72.0
            if m["x"] < -10:
                m["x"] = self.WORLD_W + 10.0
            elif m["x"] > self.WORLD_W + 10:
                m["x"] = -10.0
        self.ambient_life.update(dt, self.stage_index)

    def _landscape(self, stage, ending=False, world=None):
        if world is None:
            world = self.world_surface
        route = None if ending else self.quest.route
        if route=="orchard":
            orchard_art.paint(self,world,orchard.phase(self))
            return
        if route == "zero":
            paint_arena(self, world, self.quest)
            biomes.memory(self, world)
            return
        world.blit(self.stage_maps[stage], (0, 0))
        if stage == self.stage_index:
            self.draw_stage_ambient(world)
        if route:
            paint_arena(self, world, self.quest)
        else:
            biomes.weather(self, world, stage)

    def draw_stage_ambient(self, surface):
        idx = self.stage_index
        particles_on = self.settings.get("particles_enabled", True)
        self.ambient_life.draw(surface, idx)
        if idx == 0:
            draw_pixel_sun(surface, (surface.get_width() - 88, 134), 34, self.sun_angle)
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
        if self.entrance_time is not None:
            self.entrance_time += dt
            if self.entrance_time >= cinema.DURATION or not self.settings.get("animations_enabled",True):
                self.entrance_time = None
            return
        if self.world_attempt and self.world_attempt.slow>0:
            slow=min(dt,self.world_attempt.slow)
            self.world_attempt.slow-=slow
            dt-=slow*.55
        self.update_ambient(dt)

        if self.hitstop_timer > 0:
            self.hitstop_timer = max(0.0, self.hitstop_timer - dt)
            if self.shake_timer > 0:
                self.shake_timer = max(0.0, self.shake_timer - dt * 0.5)
            return

        if self.wind_time > 0:
            self.wind_time = max(0.,self.wind_time-dt)
            if self.fury_elapsed is None:
                self.dialogue_voice.update(5.-self.wind_time,30,self.settings)
        self.motion.update(self,dt)
        if self.fallen:
            enemy_life.update_fallen(self,dt)
        if self.fury_elapsed is not None:
            self.fury_elapsed += dt
            self.dialogue_voice.update(self.fury_elapsed, 36, self.settings)
            if self.fury_elapsed >= 2 or self.pending_post:
                self.fury_elapsed = None
                self.dialogue_voice.stop()
        if self.pending_post:
            self.celebrate_timer = max(0., self.celebrate_timer-dt)
            self.stage_banner_timer = 0
            self.stage_clear_timer -= dt
            self.shake_timer = max(0, self.shake_timer - dt)
            if self.stage_clear_timer <= .8 or not self.settings.get("animations_enabled", True):
                key = self.pending_post
                self.pending_post = None
                self._scene(key)
            return

        if self.selected_mode == "CAMPAIGN" and not self.transition_active:
            self.autosave_timer -= dt
            if self.autosave_timer <= 0:
                self.autosave_timer = 12
                self.checkpoint()
            if not self.walkway:
                self.quest.update(self, dt)
            if self.state != "PLAYING":
                return
            if self.quest.split and not self.minions:
                self._on_boss_defeated()
                return

        # Timers gerais
        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)
        if self.speed_timer > 0:
            self.speed_timer = max(0.0, self.speed_timer - dt)
        if self.slow_timer > 0:
            self.slow_timer = max(0.0, self.slow_timer - dt)
        if self.dash_timer > 0:
            # O último trecho ainda protege nas colisões do quadro em que foi percorrido.
            self.dash_timer -= self.dash_spent
            if self.dash_timer < 1e-8:
                self.dash_timer = self.player_vx = 0.
        self.dash_spent = 0.
        self.counter_timer = max(0., self.counter_timer - dt)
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
        if self.glitch_flash > 0:
            self.glitch_flash = max(0.0, self.glitch_flash - dt)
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
            self.player_x = min(self.WORLD_W - 40, self.player_x + 210.0 * dt)
            if self.transition_phase == "OUT":
                self.transition_alpha = min(255.0, self.transition_alpha + 340.0 * dt)
                if self.transition_alpha >= 255.0:
                    if self.selected_mode == "CAMPAIGN":
                        self._start_campaign_stage(self.transition_target_stage, show_story=False, keep_player_x=True)
                    else:
                        self._load_stage(self.transition_target_stage, announce=True)
                    self.player_x = 110.0
                    self.player_y = self._find_safe_floor_y(self.player_x)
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
        if self.get_combo_multiplier() >= 5:
            if not self.combo_fever_active:
                self.fever_charge_timer += dt
                if self.fever_charge_timer >= 3.0:
                    self.combo_fever_active = True
                    self.fever_charge_timer = 3.0
                    self.sfx.play("fever_on")
                    if self.settings.get("particles_enabled", True):
                        self.explosions.append(ExplosionRing(self.player_x, self.player_y - 52, 110, color=COL_GOLD, life=0.35))
                    self.floating_texts.append(
                        FloatingText(self.player_x, self.player_y - 134, ">> FEBRE DA HORTA! <<", COL_GOLD, self.font_h2, life=1.35, pop_scale=1.35)
                    )
                    add_meta_stat(self.meta, "fever_activations", 1)
                    self.meta = save_meta_progress(self.meta)
            elif self.settings.get("particles_enabled", True) and random.random() < 0.35:
                self.particles.append(
                    Particle(
                        self.player_x + random.uniform(-24, 24),
                        self.player_y - random.uniform(12, 72),
                        random.uniform(-0.6, 0.6),
                        random.uniform(-1.8, -0.6),
                        random.choice((COL_GOLD, (255, 236, 118), (255, 168, 48))),
                        random.randint(3, 5),
                        0.36,
                        gravity=-0.02,
                    )
                )
        else:
            self.fever_charge_timer = max(0.0, self.fever_charge_timer - dt * 1.5)

        if self.is_infinite_like():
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
                    if self.arena_chests:
                        self._open_chest_roulette(self.arena_chests[0])
                        return
                    # Fluxo equilibrado: XP gera level-ups; draft bônus a cada 5 ondas ou antes de Chefe!
                    next_w = self.infinite_wave + 1
                    self._check_achievements()
                    evo_ready = bool(self.build.available_evolutions())
                    should_draft = (self.infinite_wave % 5 == 0) or is_infinite_boss_wave(next_w)
                    if should_draft:
                        nxt_lbl = (
                            f"ATENÇÃO: CHEFE NA ONDA {next_w}! Prepare seu build!"
                            if is_infinite_boss_wave(next_w)
                            else (
                                f"Fusão pronta para o próximo BAÚ! Escolha para a Onda {next_w}:"
                                if evo_ready
                                else f"Escolha uma carta tática antes da Onda {next_w}!"
                            )
                        )
                        self._open_upgrade_draft(
                            f"ONDA {self.infinite_wave} CONCLUÍDA!",
                            nxt_lbl,
                            after_callback=lambda w=next_w: self._start_infinite_wave(w),
                        )
                        return
                    else:
                        self.sfx.play("level_up")
                        self._start_infinite_wave(next_w)
                        return
            else:
                # Onda de Chefe no Infinito -> se dropou Baú, ele abre acima; se não, draft tático pós-chefe!
                if not self.boss_alive and not self.arena_chests:
                    self.stage_clear_timer -= dt
                    if self.stage_clear_timer <= 0:
                        next_w = self.infinite_wave + 1
                        self._open_upgrade_draft(
                            "CHEFE DERROTADO!",
                            f"Escolha uma melhoria tática antes da Onda {next_w}!",
                            after_callback=lambda w=next_w: self._start_infinite_wave(w),
                        )
                        return
        elif self.selected_mode == "CAMPAIGN":
            if self.walkway:
                self.walkway.update(self,dt)
                if self.player_x >= self.walkway.exit_x and self.walkway.ready(self):
                    self._finish_walkway()
                    return
            elif self.campaign_phase == "WAVES":
                remaining = self.wave_pending_spawns + len(self.minions)
                self._update_phase_hazards(dt)
                # Os filhos de elites não fazem o marcador recuar.
                self.wave_progress = max(self.wave_progress, 1 - remaining / self.wave_total_spawns)
                if self.wave_pending_spawns > 0:
                    self.minion_spawn_timer -= dt
                    max_on = 3 if self.campaign_wave == 1 else (4 if self.campaign_wave <= 3 else 5)
                    if not self.quest.route and self.stage_index in (0,2,5):
                        cap = {0:3, 2:3, 5:4}[self.stage_index]
                        max_on = min(max_on,cap)
                    if self.minion_spawn_timer <= 0 and len(self.minions) < max_on:
                        self._spawn_minion()
                        self.wave_pending_spawns -= 1
                        if (self.campaign_wave >= 4 and not self.quest.route
                                and self.wave_pending_spawns == self.wave_total_spawns // 2):
                            self.wave_elites_pending += 1
                        # Ritmo por bioma. A última onda da Horta prepara para a Cenoura.
                        world = 2*orchard.phase(self) if self.quest.route=="orchard" else (6 if self.quest.route=="zero" else self.stage_index)
                        tempo = (1.24,1.18,1.12,1.07,1.02,.98,.95)[world]
                        if not self.quest.route and self.stage_index==0 and self.campaign_wave>=4:
                            tempo += .18
                        self.minion_spawn_timer = max(.54, tempo - self.campaign_wave * .09)
                elif (not self.minions and not self.quest.blocked
                      and not (self.quest.battle and self.quest.battle.blocked)):
                    if self.no_dash_contract:
                        self.no_dash_contract = False
                        self.arena_chests.append(ArenaChest(self.player_x,self.player_y))
                    if self.arena_chests:
                        self._open_chest_roulette(self.arena_chests[0])
                        return
                    if self.quest.route=="orchard" and self.campaign_wave%2 and not self.quest.chest_claimed:
                        self._open_chest_roulette(ArenaChest(self.player_x,self.player_y))
                        return
                    if self.stage_clear_timer <= 0:
                        phase_end = self.campaign_wave == WAVES[phase_number(self.campaign_wave) - 1][-1]
                        self.stage_clear_timer = 1.1 if phase_end else .65
                        if phase_end:
                            self.stage_banner_title = "FASE CONCLUÍDA!"
                            if self.campaign_wave < self.CAMPAIGN_WAVES_PER_STAGE:
                                self.stage_banner_sub = orchard.TITLES[orchard.phase(self)+1] if self.quest.route=="orchard" else phase_label(6 if self.quest.route else self.stage_index, self.campaign_wave + 1)
                            else:
                                self.stage_banner_sub = self.current_boss()["name"]
                            self.stage_banner_timer = 1.1
                    else:
                        self.stage_clear_timer -= dt
                        if self.stage_clear_timer <= 0:
                            if not self.quest.route and self.campaign_wave == MINI_WAVES[self.stage_index]:
                                destination = "mini"
                            elif self.campaign_wave < self.CAMPAIGN_WAVES_PER_STAGE:
                                destination = "wave"
                                if self.campaign_wave + 1 in (3, 5) and self.attempt:
                                    self.attempt.finish(self)
                            else:
                                destination = "boss"
                            self._enter_walkway(destination)
                            return
            elif self.campaign_phase == "BOSS" and not self.boss_alive:
                if self.stage_index < len(self.boss_configs) - 1:
                    if not self.arena_chests:
                        self.stage_clear_timer -= dt
                        if self.stage_clear_timer <= 0:
                            nxt_idx = self.stage_index + 1

                            def _open_exit():
                                self._enter_walkway("world")

                            self._open_upgrade_draft(
                                f"FASE {self.stage_index + 1} VENCIDA! ESCOLHA SUA EVOLUÇÃO",
                                f"Avance para: {self.boss_configs[nxt_idx]['map_name']}",
                                after_callback=_open_exit,
                            )
                            return
                else:
                    self.stage_clear_timer -= dt
                    if self.stage_clear_timer <= 0:
                        self.trigger_victory()
                        return
            elif self.stage_exit_open:
                self._enter_walkway("world")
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
            elif self.stage_exit_open and self.player_x >= self.WORLD_W - 76:
                self.stage_exit_open = False
                self.transition_active = True
                self.transition_phase = "OUT"
                self.transition_alpha = 110.0
                self.transition_target_stage = self.stage_index + 1
                self.sfx.play("level_up")
                return

        slow_factor = 0.45 if self.slow_timer > 0 else 1.0

        self.weather.tick(self,dt)
        self.run_elapsed_seconds += dt
        now_dps = pygame.time.get_ticks() / 1000.0
        while self.dps_events and self.dps_events[0][0] < now_dps - 3.0:
            self.dps_events.popleft()
        self.current_dps = sum(v for _t, v in self.dps_events) / 3.0

        # Controles do jogador (Teclado + Mouse + Gamepad)
        keys = pygame.key.get_pressed()
        mouse_btns = pygame.mouse.get_pressed()
        gp = self.gamepad.get_combat_state()
        move_dir = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_dir -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_dir += 1
        if move_dir == 0 and gp["move_dir"] != 0:
            move_dir = gp["move_dir"]

        if gp["fastfall_edge"]:
            self._trigger_drop_through()

        held = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or keys[pygame.K_x]
        if gp["dash_edge"] or ((held or self.dash_buffer > 0) and self.dash_cooldown <= 1e-8):
            if self.dash_cooldown <= 1e-8:
                self.dash_cooldown = 0.
            self._trigger_dash(move_dir)
        self.dash_buffer = max(0., self.dash_buffer - dt)
        if self.dash_timer <= 0:
            if self.jump_buffer > 0 and (self.on_ground or self.coyote_timer > 0 or self.jumps_left):
                self._trigger_jump()
            self.jump_buffer = max(0., self.jump_buffer - dt)
            if self.takeoff:
                self.player_vy, self.takeoff = self.takeoff, 0.

        battle_target = self.quest.battle and self.quest.battle.blocked and self.quest.battle.kind=="shot"
        can_shoot = not self.quest.comfort and (self.walkway is not None or self.boss_alive
                     or bool(self.minions) or self.wave_pending_spawns > 0 or bool(self.quest.crates) or battle_target)
        mouse_fire = mouse_btns[0] and not any(
            rect.collidepoint(self.get_virtual_mouse()) for rect in match_hud.buttons(self)
        )
        if can_shoot and (self.auto_fire or keys[pygame.K_z] or keys[pygame.K_j] or mouse_fire or gp["shoot_held"]):
            self._fire_player_shot()

        if can_shoot and (keys[pygame.K_e] or keys[pygame.K_c] or mouse_btns[2]):
            self._fire_super_attack()

        p_sprite_curr = self._get_current_player_sprite()
        self.trail_tick += dt

        if self.dash_timer > 0:
            self.dash_spent = min(dt, self.dash_timer)
            dash_speed = 1240.0 if self.speed_timer > 0 else movement.DASH_SPEED
            self.player_vx = self.dash_dir * dash_speed
            self.player_vy = 0.0
            self.facing_right = self.dash_dir > 0
            if self.trail_tick >= 0.03:
                self.trail_tick = 0.0
                if self.settings.get("particles_enabled", True):
                    self.afterimages.append(Afterimage(p_sprite_curr, (self.player_x, self.player_y), COL_CYAN, life=0.22))
                    self._spawn_dash_leaves(self.dash_dir, count=1)
            if self.settings.get("particles_enabled", True) and random.random() < 0.65:
                self.particles.append(
                    Particle(self.player_x, self.player_y - 12, -self.dash_dir * 2.4, -0.6, COL_CYAN, 5, 0.24, gravity=0.05)
                )
        else:
            fever_spd = 1.15 if self.combo_fever_active else 1.0
            air_relic = 1.15 if (self.active_relic_id == "spring_boots" and not self.on_ground) else 1.0
            skin_spd = 1.22 if self.player_skin_id == "debug_stickman" else 1.0
            base_move_speed = (640.0 if self.speed_timer > 0 else movement.RUN_SPEED) * get_meta_bonuses(self.meta)["move_speed_mult"] * self.build.move_speed_mult * fever_spd * air_relic * skin_spd
            if self.selected_mode=="CAMPAIGN" and stars.total(self)>=54:
                base_move_speed *= 1.05
            target_vx = move_dir * base_move_speed
            self.player_vx = movement.steer(self.player_vx, target_vx, dt, self.speed_timer > 0)
            if move_dir != 0:
                self.facing_right = move_dir > 0
            if self.speed_timer > 0 and abs(self.player_vx) > 220 and self.trail_tick >= 0.055:
                self.trail_tick = 0.0
                if self.settings.get("particles_enabled", True):
                    self.afterimages.append(Afterimage(p_sprite_curr, (self.player_x, self.player_y), COL_GOLD, life=0.18))

        # --- Colisão Sólida em X e Y contra os blocos apoiados no chão ---
        solid = [p.rect for p in self.platforms if p.solid]
        half_w = self.player_img_right.get_width() // 2
        limit_x = self.WORLD_W - half_w - 10
        if self.walkway and not self.walkway.ready(self):
            path = self.walkway
            limit_x = path.site_x + 115 if path.site and not path.resolved else path.exit_x - 62
            if path.sectors:
                limit_x = path.combat_limit(self)
        min_x = half_w+10
        self.player_x,self.player_y = arena_collision.clear_overlap(
            self.player_x,self.player_y,solid,min_x,limit_x,self.GROUND_Y)
        wind = 0
        if self.boss_wind_timer > 0:
            self.boss_wind_timer = max(0.,self.boss_wind_timer-dt)
            if self.dash_timer <= 0:
                wind = self.boss_wind_dir*210
        target_x = max(min_x,min(limit_x,self.player_x+(self.player_vx+wind)*(self.dash_spent or dt)))
        previous_x = self.player_x
        self.player_x = arena_collision.horizontal(previous_x,target_x,self.player_y,solid)
        if self.dash_timer>0 and self.quest.battle:
            self.quest.battle.dash(self,previous_x,self.player_x)
        if self.player_x != target_x:
            self.player_vx = self.dash_timer = 0.
        if self.walkway:
            path = self.walkway
            target = max(0., self.player_x-path.section/2)
            rate = 20 if self.player_x > path.exit_x-320 else 8
            path.camera_x += (target-path.camera_x)*min(1.,rate*dt)

        if self.walkway and self.walkway.trail and self.player_vy >= 0:
            solid.extend(self.walkway.trail.support(self.player_y))

        # Checa se saiu da borda do bloco onde estava apoiado
        if self.on_ground and self.player_y < self.GROUND_Y:
            still_supported = any(
                abs(block.top-self.player_y)<=2
                and block.left-arena_collision.HALF_WIDTH < self.player_x < block.right+arena_collision.HALF_WIDTH
                for block in solid
            )
            if not still_supported:
                self.on_ground = False
                self.jumps_left = self._max_jumps() - 1
                self.coyote_timer = .11 if self.dash_timer <= 0 else 0.

        if self.dash_timer <= 0:
            if self.on_ground:
                self.coyote_timer = 0.11
            else:
                self.coyote_timer = max(0.0, self.coyote_timer - dt)
                prev_y = self.player_y
                self.player_vy += 1850.0 * dt
                self.player_y += self.player_vy * dt

                landed_platform = False
                contact = arena_collision.vertical(self.player_x,prev_y,self.player_y,solid)
                if contact is not None:
                    self.player_y = float(contact)
                    if self.player_vy >= 0:
                        fall_spd = self.player_vy
                        if fall_spd>180:
                            self._spawn_landing_dust(contact,fall_spd)
                        self.on_ground = landed_platform = True
                        self.jumps_left = self._max_jumps()
                        if fall_spd>320:
                            self._trigger_meteor_landing(contact)
                        else:
                            self.used_double_jump_or_fastfall = False
                    self.player_vy = 0.

                if not landed_platform and self.player_y >= self.GROUND_Y:
                    fall_spd = self.player_vy
                    if fall_spd > 180:
                        self._spawn_landing_dust(self.GROUND_Y, fall_spd)
                    self.player_y = float(self.GROUND_Y)
                    self.player_vy = 0.0
                    self.on_ground = True
                    self.jumps_left = self._max_jumps()
                    if fall_spd > 320:
                        self._trigger_meteor_landing(self.GROUND_Y)
                    else:
                        self.used_double_jump_or_fastfall = False

        if self.settings.get("animations_enabled", True) and abs(self.player_vx) > 35 and self.on_ground:
            self.walk_phase += dt * (22.0 if self.speed_timer > 0 else 16.0)
        else:
            self.walk_phase = 0.0

        # IA do Boss
        if self.boss_alive:
            cfg = self.current_boss()
            rage = self._is_boss_enraged()
            self.rage_time = self.rage_time + dt if rage else 0.
            rage_mult = 1.40 if rage else 1.0
            loop_mult = 1.0 + (self.loop_num - 1) * 0.14
            boss_spd = cfg["speed"] * rage_mult * loop_mult * slow_factor
            if self.register:
                self.register.update(self, dt * slow_factor)
                if self.register.buff and self.register.index == 1:
                    boss_spd *= 1.6
            if not self.quest.comfort:
                self.boss_x += self.boss_dir * boss_spd * dt

            boss_rect, _ = self._get_boss_rect()
            boss_half = boss_rect.width // 2 + 110
            if self.boss_x <= boss_half:
                self.boss_x = boss_half
                self.boss_dir = 1
            elif self.boss_x >= self.WORLD_W - boss_half:
                self.boss_x = self.WORLD_W - boss_half
                self.boss_dir = -1

            if self.settings.get("animations_enabled", True):
                self.boss_bob_t += dt * (5.2 if rage else 3.6)
                self.boss_anim_t += dt * (1.8 if rage else 1.0)

            if cfg["pattern"] == "eggplant" and rage:
                self.boss_teleport_timer -= dt * slow_factor
                if self.boss_teleport_timer <= 0:
                    self.boss_teleport_timer = random.uniform(3.4, 4.8)
                    self.spawn_burst(self.boss_x, self.boss_y_base, [COL_PURPLE, COL_CYAN], count=16, size=6)
                    self.boss_x = random.randint(140, self.WORLD_W - 140)
                    self.spawn_burst(self.boss_x, self.boss_y_base, [COL_PURPLE, COL_GOLD], count=16, size=6)

            if self.quest.fight:
                self.quest.move(self, dt if self.quest.comfort else dt * slow_factor)
                if self.state != "PLAYING" or not self.boss_alive:
                    return
                if self.quest.fight == "zero" and rage and not self.boss_phase2_announced:
                    self.boss_phase2_announced = True
                    self.quest.say("c4rr3g4nd0 m3m0ri4s… R4IZ3S. F0G0. C0R04.")
            elif rage:
                self._update_boss_phase2(dt * slow_factor, cfg)
            else:
                self.boss_clone_pos = None

            self.boss_attack_timer -= dt * slow_factor
            if self.boss_attack_timer <= 0 and not (self.duel and self.duel.exposed):
                if self.duel:
                    self.duel.stats.attacks+=1
                self._boss_fire_pattern()
                interval = cfg["attack_interval"] / (rage_mult * loop_mult)
                if self.duel:
                    interval *= (.92,.88,.82)[self.duel.phase]
                self.boss_attack_timer = max(0.42, interval * random.uniform(0.88, 1.12))

            # Reforços de inimigos da fase durante a batalha contra o chefe!
            self.boss_add_timer -= dt * slow_factor
            if self.boss_add_timer <= 0 and (not self.duel or self.duel.state=="wait"):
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

        # Atualiza Eventos Dinâmicos e Percussão Dinâmica (Fase 3 v3.3)
        ev_sig = self.event_mgr.update(dt)
        if ev_sig == "DIVER_BURST" and can_shoot and len(self.minions) < 26:
            w_lv = self.infinite_wave if self.is_infinite_like() else self.campaign_wave
            for _ in range(2):
                dv = self._spawn_stage_enemy(self.stage_index, variant_idx=1, wave_num=max(1, w_lv))
                if dv is not None and dv.archetype == "diver":
                    dv.dive_cooldown = 0.55
        elif ev_sig == "ENDED":
            self.floating_texts.append(
                FloatingText(self.player_x, self.player_y - 128, "EVENTO ENCERRADO!", COL_CREAM, self.font_small, life=1.0)
            )
        dyn_mode = (
            ("boss_rage" if self._is_boss_enraged() else "boss")
            if self.boss_alive
            else ("fever" if (self.combo_fever_active or self.event_mgr.is_active("garden_eclipse")) else None)
        )
        self.sfx.set_dynamic_layer(None if self.selected_mode == "CAMPAIGN" and (self.boss_alive or self.quest.split or not self.quest.route) else dyn_mode)
        self.sfx.set_biome_ambience(self.stage_index)

        p_sprite = self._get_current_player_sprite()
        _player_rect, danger_hitbox, pickup_hitbox = self._get_player_hitboxes(p_sprite)

        if self.duel:
            was_open,phase=self.duel.exposed,self.duel.phase
            self.duel.stats.time+=dt
            self.duel.update(self,dt if self.duel.state in ("warn","strike") else dt*slow_factor,danger_hitbox)
            if self.world_attempt and self.duel:
                self.world_attempt.tick(self,dt,was_open,phase)
            if self.state != "PLAYING":
                return

        # Atualiza Zonas de Perigo na Arena (Poça Ácida, Chão em Chamas, Raízes, Pilares Arcanos)
        for hz in self.hazard_zones[:]:
            hz.update(dt,self.sfx)
            if hz.expired:
                self.hazard_zones.remove(hz)
                continue
            if hz.is_damaging and danger_hitbox.colliderect(hz.get_rect()):
                if self.dash_timer > 0:
                    self._perfect_dodge()
                elif self._apply_player_hit(hz):
                    return

        # Atualiza Inimigos Temáticos de Wave (Campanha, Infinito, Terrestres, Curandeira, Blindado e Reforços)
        ev_spd_m = self.event_mgr.enemy_speed_mult
        ev_fire_m = self.event_mgr.enemy_fire_mult
        for m in self.minions[:]:
            if hasattr(m, "piece"):
                self.quest.update_slice(self, m, dt)
                if self.state != "PLAYING":
                    return
                continue
            m_ground_y = self._find_safe_floor_y(m.x, half_w=20)
            m.update(dt, self.WORLD_W, slow_factor * ev_spd_m, player_x=self.player_x, player_y=self.player_y, ground_y=m_ground_y)
            revolt.elite(self,m,dt*slow_factor,BossProjectile)
            if enemy_life.grow(m,dt*slow_factor):
                self.sfx.play("heal_pulse")
                self.floating_texts.append(FloatingText(m.x,m.y-52,"FLORESCEU!",enemy_life.BLOOM,self.font_small))
            if m.archetype == "healer_bee":
                m.heal_timer -= dt * slow_factor
                if m.heal_timer <= 0:
                    m.heal_timer = 3.6
                    healed_any = False
                    for ally in self.minions:
                        if ally is not m and ally.hp < ally.max_hp and math.hypot(ally.x - m.x, ally.y - m.y) <= 240.0:
                            heal_amt = max(8, int(round(ally.max_hp * 0.18)))
                            ally.hp = min(ally.max_hp, ally.hp + heal_amt)
                            healed_any = True
                            self.spawn_burst(ally.x, ally.y, [COL_GREEN_LIGHT, COL_WHITE], count=5, size=3)
                    if healed_any:
                        self.sfx.play("heal_pulse")
                        if self.settings.get("particles_enabled", True):
                            self.explosions.append(ExplosionRing(m.x, m.y, 240, color=COL_GREEN_LIGHT, life=0.28))
                        self.floating_texts.append(
                            FloatingText(m.x, m.y - 26, "+CURA!", COL_GREEN_LIGHT, self.font_small, life=0.8)
                        )
            if m.archetype == "acid_slug" and m.acid_timer <= 0:
                m.acid_timer = random.uniform(2.2, 3.2)
                if len(self.hazard_zones) < 10:
                    self.hazard_zones.append(HazardZone("acid", m.x, m_ground_y, width=105, height=20, duration=4.2, telegraph=.48))
            elif m.archetype == "boom_ant" and m.detonate_ready:
                self.minions.remove(m)
                self.sfx.play("bomb")
                self.explosions.append(ExplosionRing(m.x, m.y, 130, color=(255, 118, 34), life=0.35))
                self.spawn_burst(m.x, m.y, [(255, 124, 34), COL_GOLD, COL_RED_LIGHT], count=20, speed_max=6.5, size=5)
                if math.hypot(self.player_x - m.x, (self.player_y - 40) - m.y) <= 125.0:
                    if self.dash_timer > 0:
                        self._perfect_dodge()
                        self.streak += 1
                        self.add_score(30, self.player_x, self.player_y - 115, label="ESQUIVA! +30", color=COL_CYAN)
                        self.sfx.play("perfect_dodge")
                    elif self._apply_player_hit():
                        return
                continue

            if (m.diving or (m.is_ground_melee() and m.melee_cd <= 0)) and danger_hitbox.colliderect(m.get_rect()):
                if m.diving:
                    m.diving = False
                    m.dive_cooldown = 3.2
                if m.is_ground_melee():
                    m.melee_cd = 1.05
                if self.dash_timer > 0:
                    self._perfect_dodge()
                    self.streak += 1
                    self.add_score(25, self.player_x, self.player_y - 115, label="ESQUIVA! +25", color=COL_CYAN)
                    self.sfx.play("perfect_dodge")
                elif self._apply_player_hit():
                    return

            if (not m.is_ground_melee()) and m.fire_timer <= 0:
                crowd_mult = 1.0 + max(0, len(self.minions) - 5) * 0.16
                m.fire_timer = (m.fire_interval / max(0.5, ev_fire_m)) * crowd_mult * random.uniform(0.85, 1.2)
                extra_sh = int(self.plague_summary.get("enemy_extra_shots", 0))
                max_enemy_proj = min(28, 10 + extra_sh * 3 + (self.infinite_wave // 4 if self.is_infinite_like() else 2))
                if len(self.projectiles) >= max_enemy_proj:
                    continue
                m.after_shot = .38
                if hasattr(m,"rebel"):
                    revolt.shoot(self,m,BossProjectile)
                    continue
                if hasattr(m,"orchard_kind"):
                    orchard.shoot(self,m,BossProjectile)
                    continue
                cfg = self.boss_configs[m.kind_idx]
                dx = self.player_x - m.x
                dy = max(140.0, self.player_y - m.y)
                w_spd = min(1.8, (self.infinite_wave if self.is_infinite_like() else (self.campaign_wave + self.stage_index * 2)) * 0.12)
                spd = 3.6 + w_spd
                vx = max(-2.4, min(2.4, (dx / dy) * spd * 0.7))
                bounces = 1 if cfg["pattern"] == "potato" else 0
                if m.archetype == "tank":
                    for dv in (-1.3, 0.0, 1.3):
                        self.projectiles.append(
                            BossProjectile(cfg["proj_kind"], cfg["proj_sprite"], m.x, m.y + 20, spd * 0.92, vx=vx + dv, bounces=bounces, gravity=0.018)
                        )
                else:
                    shot_offsets = [0.0] if extra_sh <= 0 else ([0.0, -1.0, 1.0] if extra_sh >= 2 else [-0.55, 0.55])
                    for dv in shot_offsets:
                        self.projectiles.append(
                            BossProjectile(cfg["proj_kind"], cfg["proj_sprite"], m.x, m.y + 20, spd, vx=vx + dv, bounces=bounces, gravity=0.015)
                        )

        # Toupeiras Furtivas (aparecem na terra/blocos com aviso '!' para incentivar mobilidade!)
        mole_eligible = not self.walkway and self.is_roguelike_mode() and can_shoot and (
            (self.is_infinite_like() and self.infinite_wave >= 3)
            or (self.selected_mode == "CAMPAIGN" and self.stage_index >= 1)
        )
        if mole_eligible and (self.minions or self.boss_alive):
            self.mole_spawn_timer -= dt
            if self.mole_spawn_timer <= 0:
                self.mole_spawn_timer = random.uniform(6.2, 9.2)
                if len(self.moles) < 2:
                    mx = max(110.0, min(float(self.WORLD_W - 110), self.player_x + random.uniform(-125.0, 125.0)))
                    mgy = self._find_safe_floor_y(mx, half_w=20)
                    base_hp = 34 + (self.infinite_wave * 3 if self.is_infinite_like() else self.stage_index * 12)
                    self.moles.append(StealthMole(mx, mgy, hp=base_hp))
                    self.sfx.play("mole_warn")
        for ml in self.moles[:]:
            ml.update(dt, slow_factor)
            if ml.state == "EMERGED" and danger_hitbox.colliderect(ml.get_rect()):
                if self.dash_timer > 0:
                    if ml.dash_dodged:
                        continue
                    ml.dash_dodged = True
                    self._perfect_dodge()
                    self.streak += 1
                    self.add_score(20, self.player_x, self.player_y - 115, label="ESQUIVA! +20", color=COL_CYAN)
                    self.sfx.play("perfect_dodge")
                elif self._apply_player_hit():
                    return
            if ml.done and ml in self.moles:
                self.moles.remove(ml)

        # Spawn de coletáveis & poderes do céu (Chuva de Tomates Dourados aumenta frequência!)
        self.collectible_timer -= dt
        if self.collectible_timer <= 0:
            is_gold_rain = self.event_mgr.is_active("golden_rain")
            cap_c = 7 if is_gold_rain else 3
            if not self.walkway and len(self.collectibles) < cap_c and can_shoot:
                self._spawn_collectible()
            base_c = 0.55 if is_gold_rain else max(1.5, 2.8 - self.build.lv("greed") * 0.45)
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

        self._update_new_attacks(dt, boss_hitbox, can_attack=can_shoot)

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

        if self.crosshair_kick > 0:
            self.crosshair_kick = max(0.0, self.crosshair_kick - dt * 5.2)
        if self.weapon_recoil > 0:
            self.weapon_recoil = max(0.0, self.weapon_recoil - dt * 7.5)
        if self.muzzle_flash_timer > 0:
            self.muzzle_flash_timer = max(0.0, self.muzzle_flash_timer - dt)
        self._update_ult_effects(dt)

        # Atualiza tiros do jogador (com Mira 360°, Homing, Pierce, Bounce, Boomerang e Efeitos Especiais de Skin!)
        base_homing = self.build.homing_strength
        p_ret = (self.player_x, self.player_y - 46)
        for shot in self.player_shots[:]:
            if not hasattr(shot,"element"):
                shot.element = revolt.element(self,shot)
            eff_homing = base_homing + shot.homing_bonus
            tpos = self._nearest_target_pos(shot.x, shot.y) if eff_homing > 0 else None
            shot.update(dt, self.WORLD_W, homing_strength=eff_homing, target_pos=tpos, return_pos=p_ret, ground_y=self.GROUND_Y)
            caught_boom = shot.boomerang and shot.returning and math.hypot(shot.x - p_ret[0], shot.y - p_ret[1]) <= 28
            hit_ground = (not shot.boomerang) and shot.bounces_left <= 0 and shot.y > self.GROUND_Y + 6
            if caught_boom or hit_ground or shot.y < 52 or shot.y > self.WORLD_H + 20 or shot.x < -30 or shot.x > self.WORLD_W + 30 or shot.age > 3.5:
                self.player_shots.remove(shot)
                continue

            spr = (
                self.skin_proj_sprites["super"]
                if shot.is_super
                else (self.skin_proj_sprites["big"] if shot.scale_bonus > 1.15 else self.skin_proj_sprites["normal"])
            )
            s_rect = shot.get_rect(spr)
            wind_records.strike(self,s_rect)
            if self.quest.battle and self.quest.battle.hit(self,s_rect):
                self.player_shots.remove(shot)
                continue
            if self.walkway and self.walkway.trail and self.walkway.trail.hit(self, s_rect):
                self.player_shots.remove(shot)
                continue
            if self.walkway and self.walkway.hit_fixture(self,s_rect):
                self.player_shots.remove(shot)
                continue
            for crate in self.quest.crates[:]:
                if crate.colliderect(s_rect):
                    self.quest.break_crate(self, crate)
            if self.boss_alive and self.register and self.register.remaining and s_rect.colliderect(self.register.rect):
                self.register.remaining = 0
                self.spawn_burst(*self.register.rect.center, [COL_GOLD, COL_WHITE])
                self.player_shots.remove(shot)
                continue

            # Evolução Lança Solar (ou Perfurante Nv.2+) destrói projéteis inimigos pequenos no caminho!
            if self.build.has_evo("evo_plasma_lance") or self.build.lv("pierce") >= 2:
                for p in self.projectiles[:]:
                    if p.warning_time <= 0 and p.destructible and s_rect.colliderect(p.get_rect()):
                        self.projectiles.remove(p)
                        self.spawn_burst(p.x, p.y, [COL_GOLD, COL_WHITE] if self.build.has_evo("evo_plasma_lance") else shot.trail_colors, count=4, size=3)

            consumed = False
            if self.boss_alive and ("boss" not in shot.hit_ids) and s_rect.colliderect(boss_hitbox):
                shot.hit_ids.add("boss")
                self._damage_boss(shot.damage, shot.x, shot.y, is_super=shot.is_super, extra_crit=shot.crit_bonus, element=shot.element)
                if shot.splash_radius > 0:
                    if self.settings.get("particles_enabled", True):
                        self.explosions.append(ExplosionRing(shot.x, shot.y, shot.splash_radius, color=COL_PURPLE))
                    if self.player_skin_id == "wizard" and self.dash_cooldown > 0:
                        self.dash_cooldown = max(0.0, self.dash_cooldown - 0.25)
                    splash_dmg = max(5, int(shot.damage * 0.5))
                    for m_sp in self.minions[:]:
                        if math.hypot(m_sp.x - shot.x, m_sp.y - shot.y) <= shot.splash_radius:
                            self._damage_minion(m_sp, splash_dmg, m_sp.x, m_sp.y, from_proc=True)
                if shot.pierce_left > 0:
                    shot.pierce_left -= 1
                else:
                    consumed = True

            if not consumed:
                ap_shot = (
                    shot.pierce_left > 0
                    or shot.bounces_left > 0
                    or self.build.lv("pierce") >= 1
                    or self.build.lv("bounce_shots") >= 1
                )
                for m in self.minions[:]:
                    if m.uid not in shot.hit_ids and s_rect.colliderect(m.get_rect()):
                        shot.hit_ids.add(m.uid)
                        if shot.slow_duration > 0:
                            m.slow_timer = max(m.slow_timer, shot.slow_duration)
                        if shot.knockback > 0 and not m.diving:
                            m.y = max(92.0, m.y - shot.knockback)
                        self._damage_minion(
                            m, shot.damage, shot.x, shot.y, is_super=shot.is_super, extra_crit=shot.crit_bonus, armor_pierce=ap_shot, element=shot.element
                        )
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
                if not consumed:
                    for ml in self.moles[:]:
                        if ml.state == "EMERGED" and ml.uid not in shot.hit_ids and s_rect.colliderect(ml.get_rect()):
                            shot.hit_ids.add(ml.uid)
                            self._damage_mole(ml, shot.damage, shot.x, shot.y, is_super=shot.is_super, extra_crit=shot.crit_bonus)
                            if shot.pierce_left > 0:
                                shot.pierce_left -= 1
                            else:
                                consumed = True
                                break

            if consumed and shot in self.player_shots:
                self.player_shots.remove(shot)

        # Atualiza projéteis inimigos
        for proj in self.projectiles[:]:
            if proj.warning_time>0 and not proj.warned:
                proj.warned = True
                self.sfx.play(danger_cues.SOUNDS["projectile"])
            proj.update(dt, slow_factor)
            if proj.warning_time > 0:
                continue

            if self.settings.get("particles_enabled", True) and proj.kind == "pepper" and random.random() < 0.45:
                self.particles.append(Particle(proj.x, proj.y - 8, random.uniform(-0.6, 0.6), -1.0, (255, 168, 42), 4, 0.25, gravity=0.0))
            elif self.settings.get("particles_enabled", True) and proj.kind == "eggplant" and random.random() < 0.35:
                self.particles.append(Particle(proj.x, proj.y, random.uniform(-0.5, 0.5), -0.6, COL_PURPLE, 4, 0.28, gravity=0.0))

            if proj.x < 24 or proj.x > self.WORLD_W - 24:
                proj.vx *= -1
                proj.base_x = max(24, min(self.WORLD_W - 24, proj.base_x))

            proj_rect = proj.get_rect()
            hit_plat = None
            for plat in self.platforms:
                if getattr(plat, "solid", True) and proj_rect.colliderect(plat.rect):
                    hit_plat = plat
                    break
            if hit_plat is not None:
                if proj.bounces > 0:
                    proj.bounces -= 1
                    proj.y = float(hit_plat.rect.top - max(4, proj_rect.height // 2))
                    proj.vy = -abs(proj.vy) * 0.62
                    if abs(proj.vx) < 0.8:
                        proj.vx = random.choice([-2.6, 2.6])
                    self.spawn_burst(proj.x, hit_plat.rect.top, [(160, 110, 62), (210, 170, 110)], count=6, size=4)
                    continue
                self.projectiles.remove(proj)
                self.carrots_dodged += 1
                self.streak += 1
                self.best_combo = max(self.best_combo, self.get_combo_multiplier())
                self.add_super_charge(3.0)
                self.add_score(10, proj.x, hit_plat.rect.top - 22, color=COL_CREAM)
                self.sfx.play("dodge")
                self.spawn_burst(proj.x, hit_plat.rect.top, [(126, 72, 32), (82, 148, 44)], count=5, speed_min=0.8, speed_max=2.6, size=4)
                continue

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
                        self._perfect_dodge()
                        if self.attempt and not self.walkway:
                            self.attempt.count("dodge")
                        self.streak += 2
                        self.best_combo = max(self.best_combo, self.get_combo_multiplier())
                        self.add_super_charge(16.0)
                        self.add_score(30, self.player_x, self.player_y - 120, label="ESQUIVA! +30", color=COL_CYAN)
                        self.sfx.play("perfect_dodge")
                        self.spawn_burst(proj.x, proj.y, [COL_CYAN, COL_WHITE], count=12, size=5)
                    continue

                self.projectiles.remove(proj)
                if self._apply_player_hit(dict(kind="projectile", lead=proj.warning_lead or .65,
                                               width=proj_rect.w,height=proj_rect.h,
                                               vx=proj.vx,vy=proj.vy)):
                    return

        # Atualiza Canteiros Vivos, Drops de Jardinagem e Espinhos de Cacto
        if self.is_roguelike_mode():
            if self.garden_auto_cd > 0:
                self.garden_auto_cd = max(0.0, self.garden_auto_cd - dt)
            # Auto-plantar, auto-regar e auto-colher ao passar sobre o canteiro (sem precisar apertar F!)
            if self.garden_auto_cd <= 0 and self.dash_timer <= 0:
                touch_bed = self._nearest_garden_bed(max_dx=64, max_dy=54)
                if touch_bed is not None:
                    if (
                        (touch_bed.is_mature and touch_bed.plant_type!="graft")
                        or (touch_bed.plant_type is None and self.garden_seeds > 0)
                        or (touch_bed.plant_type is not None and touch_bed.plant_type!="graft" and not touch_bed.is_mature and self.garden_water > 0)
                    ):
                        self._interact_garden_bed(bed=touch_bed, silent_no_seeds=True)

            aw_int = self.build.auto_water_interval
            if aw_int > 0:
                self.auto_water_timer += dt
                if self.auto_water_timer >= aw_int:
                    self.auto_water_timer = 0.0
                    watered_any = False
                    for bed in self.garden_beds:
                        if bed.plant_type is not None and not bed.is_mature:
                            bed.water(22.0)
                            self.spawn_burst(bed.x, bed.y - 18, [COL_CYAN, COL_WHITE], count=7, size=4)
                            watered_any = True
                    if watered_any:
                        self.sfx.play("water")
                    elif self.garden_seeds < 3:
                        self.garden_seeds += 1
                        self.floating_texts.append(
                            FloatingText(self.player_x, self.player_y - 100, "+1 SEMENTE (REGA)!", COL_GREEN_LIGHT, self.font_small, life=0.9)
                        )

            g_mult = self.build.garden_growth_mult * (1.35 if self.active_relic_id == "alchemist_pouch" else 1.0)
            p_mult = self.build.garden_power_mult
            r_mult = self.build.garden_range_mult

            for bed in self.garden_beds:
                bed.update(dt, growth_mult=g_mult)
                if bed.plant_type is None:
                    continue

                if bed.plant_type == "mushroom" and bed.bounce_cd <= 0:
                    if (
                        abs(self.player_x - bed.x) <= 38
                        and abs(self.player_y - (bed.y - 14)) <= 30
                        and self.player_vy >= 0
                        and self.dash_timer <= 0
                    ):
                        self.player_vy = -1060.0
                        self.on_ground = False
                        self.jumps_left = self._max_jumps()
                        bed.bounce_cd = 0.45
                        bed.chomp_anim = 0.25
                        self.sfx.play("bounce_shroom")
                        rad = (130.0 + 35.0 * bed.stage) * r_mult
                        if self.settings.get("particles_enabled", True):
                            self.explosions.append(ExplosionRing(bed.x, bed.y - 18, rad, color=COL_RED_LIGHT, life=0.28))
                        for p in self.projectiles[:]:
                            if p.warning_time <= 0 and p.destructible and math.hypot(p.x - bed.x, p.y - (bed.y - 18)) <= rad:
                                self.projectiles.remove(p)
                                self.spawn_burst(p.x, p.y, [COL_RED_LIGHT, COL_WHITE], count=4, size=3)
                        sh_dmg = max(10, int(round((16 + 8 * bed.stage) * p_mult)))
                        for m in self.minions[:]:
                            if math.hypot(m.x - bed.x, m.y - (bed.y - 18)) <= rad:
                                self._damage_minion(m, sh_dmg, m.x, m.y, from_proc=True)
                        self.floating_texts.append(
                            FloatingText(bed.x, bed.y - 54, "BOING!", COL_RED_LIGHT, self.font_hud, life=0.65, pop_scale=1.25)
                        )
                        continue

                if not can_shoot or bed.action_timer > 0:
                    continue

                if bed.plant_type == "graft" and bed.is_mature:
                    bed.action_timer=3.4
                    bed.flame=.5
                    damage=max(1,round(24*p_mult))
                    for target in self.minions[:]:
                        if abs(target.x-bed.x)<=360 and abs(target.y-(bed.y-42))<=68:
                            self._damage_minion(target,damage,target.x,target.y,from_proc=True,element="fire")
                    for mole in self.moles[:]:
                        if abs(mole.x-bed.x)<=360:
                            self._damage_mole(mole,damage,mole.x,bed.y-24,from_proc=True)
                elif bed.plant_type == "sunflower":
                    bed.action_timer = {0: 4.2, 1: 3.2, 2: 2.4}.get(bed.stage, 2.4)
                    cnt_g = 2 if bed.stage >= 2 else 1
                    for _ in range(cnt_g):
                        self.xp_gems.append(XPGem(bed.x + random.uniform(-12, 12), bed.y - 34, value=12))
                    self.add_super_charge((4.5 + 2.5 * bed.stage) * p_mult)
                    self.spawn_burst(bed.x, bed.y - 34, [COL_GOLD, COL_WHITE], count=6, size=3)
                elif bed.plant_type == "cactus":
                    tpos = self._nearest_target_pos(bed.x, bed.y - 30)
                    if tpos is not None:
                        bed.action_timer = {0: 1.6, 1: 1.15, 2: 0.8}.get(bed.stage, 0.8)
                        dx = tpos[0] - bed.x
                        dy = tpos[1] - (bed.y - 28)
                        dist = max(1.0, math.hypot(dx, dy))
                        spd = 13.5
                        sp_dmg = max(6, int(round((10 + 7 * bed.stage) * p_mult)))
                        self.cactus_spines.append(CactusSpine(bed.x, bed.y - 28, (dx / dist) * spd, (dy / dist) * spd, damage=sp_dmg))
                        bed.chomp_anim = 0.14
                elif bed.plant_type == "carnivore":
                    rad = (95.0 + 30.0 * bed.stage) * r_mult
                    eaten = 0
                    max_eat = 1 + bed.stage
                    for p in self.projectiles[:]:
                        if p.warning_time <= 0 and p.destructible and math.hypot(p.x - bed.x, p.y - (bed.y - 24)) <= rad:
                            self.projectiles.remove(p)
                            self.spawn_burst(p.x, p.y, [COL_PURPLE, COL_GREEN_LIGHT], count=6, size=4)
                            eaten += 1
                            if eaten >= max_eat:
                                break
                    bitten = False
                    bite_dmg = max(12, int(round((22 + 13 * bed.stage) * p_mult)))
                    for m in self.minions[:]:
                        if math.hypot(m.x - bed.x, m.y - (bed.y - 24)) <= rad:
                            self._damage_minion(m, bite_dmg, m.x, m.y, from_proc=True)
                            bitten = True
                            break
                    if eaten > 0 or bitten:
                        bed.action_timer = {0: 1.6, 1: 1.1, 2: 0.7}.get(bed.stage, 0.7)
                        bed.chomp_anim = 0.24
                        self.floating_texts.append(
                            FloatingText(bed.x, bed.y - 54, "NHAC!", COL_PURPLE, self.font_small, life=0.6)
                        )

            spine_spr = self.garden_sprites["spine"]
            for sp in self.cactus_spines[:]:
                sp.update(dt)
                if sp.x < -30 or sp.x > self.WORLD_W + 30 or sp.y < 40 or sp.y > self.WORLD_H + 20 or sp.age > 2.6:
                    self.cactus_spines.remove(sp)
                    continue
                sp_rect = sp.get_rect(spine_spr)
                hit_done = False
                if self.boss_alive and sp_rect.colliderect(boss_hitbox):
                    self._damage_boss(sp.damage, sp.x, sp.y, from_proc=True)
                    hit_done = True
                if not hit_done:
                    for m in self.minions[:]:
                        if sp_rect.colliderect(m.get_rect()):
                            self._damage_minion(m, sp.damage, sp.x, sp.y, from_proc=True)
                            hit_done = True
                            break
                if hit_done and sp in self.cactus_spines:
                    self.cactus_spines.remove(sp)

            mag_r = max(130, self.build.magnet_radius)
            for gd in self.garden_drops[:]:
                gd.update(dt, self.GROUND_Y, self.WORLD_W, self.platforms)
                dx = self.player_x - gd.x
                dy = (self.player_y - 46) - gd.y
                dist = math.hypot(dx, dy)
                if dist < mag_r and dist > 1.0:
                    pull = 420.0 + self.build.lv("magnet") * 160.0
                    gd.x += (dx / dist) * pull * dt
                    gd.y += (dy / dist) * pull * dt
                if pickup_hitbox.collidepoint(int(gd.x), int(gd.y)) or dist < 34:
                    self.garden_drops.remove(gd)
                    if gd.kind == "seed":
                        self.garden_seeds = min(9, self.garden_seeds + 1)
                        self.sfx.play("pickup")
                        self.floating_texts.append(FloatingText(gd.x, gd.y - 16, "+1 SEMENTE!", COL_GREEN_LIGHT, self.font_hud, life=0.9))
                    else:
                        growing = [b for b in self.garden_beds if b.plant_type is not None and not b.is_mature]
                        if growing:
                            target_bed = min(growing, key=lambda b: b.growth)
                            _ns, now_m = target_bed.water(35.0)
                            self.sfx.play("water")
                            self.spawn_burst(target_bed.x, target_bed.y - 18, [COL_CYAN, COL_WHITE], count=10, size=4)
                            lbl = "PLANTA MADURA!" if now_m else "REGA +35%!"
                            self.floating_texts.append(FloatingText(target_bed.x, target_bed.y - 54, lbl, COL_GOLD if now_m else COL_CYAN, self.font_small, life=0.85))
                        else:
                            self.garden_water = min(9, self.garden_water + 1)
                            self.sfx.play("water")
                            self.floating_texts.append(FloatingText(gd.x, gd.y - 16, "+1 ÁGUA!", COL_CYAN, self.font_hud, life=0.85))
                elif gd.age > 11.0:
                    self.garden_drops.remove(gd)

        # Atualiza Baús da Arena (Elites e Chefes!)
        for chest in self.arena_chests[:]:
            chest.update(dt, self.GROUND_Y, self.WORLD_W, self.platforms)
            dist_c = math.hypot(self.player_x - chest.x, (self.player_y - 44) - (chest.y - 20))
            if pickup_hitbox.colliderect(chest.get_rect()) or dist_c < 54:
                self._open_chest_roulette(chest)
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
                self._crystal_relics()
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

            surf_y = self._find_safe_floor_y(item.x, half_w=8)
            if item.y >= surf_y - 10:
                self.collectibles.remove(item)
                self._shatter_collectible(item, surface_y=surf_y)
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

    def _shatter_collectible(self, item, surface_y=None):
        gy = float(surface_y if surface_y is not None else self.GROUND_Y)
        cx = float(item.x)
        cy = float(gy - 14)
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
                        self.shatter_shards.append(ShatterShard(sub, sx, sy, vx, vy, spin, gy, life=life))
        if self.settings.get("particles_enabled", True):
            self.spawn_burst(
                cx,
                gy - 4,
                [(154, 118, 86), (206, 186, 152), (186, 224, 218)],
                count=6,
                speed_min=0.7,
                speed_max=2.6,
                size=3,
            )
        self.sfx.play("crumble")
        self.xp_gems.append(XPGem(cx, gy - 10, value=1, tiny=True))

    def _apply_collectible(self, item):
        self.motion.pickup = .38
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

        world = self.world_surface
        if self.walkway:
            path = self.walkway
            self._landscape(self.stage_index,world=self.arena_surface)
            world.blit(self.arena_surface,(0,0))
            if not hasattr(path,"passage_backdrop"):
                background = self.arena_surface if self.quest.route else self.stage_maps[self.stage_index]
                path.passage_backdrop = pygame.transform.flip(background,True,False)
            world.blit(path.passage_backdrop,(path.section,0))
            if path.destination=="world":
                self._landscape(self.stage_index+1,world=self.arena_surface)
            world.blit(self.arena_surface,(path.arrival,0))
        else:
            self._landscape(self.stage_index)
        if not self.quest.route:
            if self.walkway:
                for x in (0,path.section,path.arrival):
                    if path.camera_x-400 < x+path.section and x < path.camera_x+path.section+400:
                        stage=self.stage_index+int(x==path.arrival and path.destination=="world")
                        living_garden.paint(self,world.subsurface((x,0,path.section,self.WORLD_H)),stage,x)
            else:
                living_garden.paint(self,world,self.stage_index,0)
                wind_records.draw(self,world)
                self.weather.draw(self,world)
        if self.register:
            draw_stall(world, self.font_h2)
        debug = self.show_hitboxes or self.player_skin_id == "debug_stickman"
        if self.walkway:
            self.walkway.draw_floor(self, world)
            self.walkway.draw_gate(self, world)
        if self.quest.route=="orchard":
            orchard_art.floor(world,self.platforms,orchard.phase(self),debug)
        else:
            draw_arena_platforms(world,self.platforms,self.stage_index,self.GROUND_Y,show_hitboxes=debug)
            if self.walkway and self.walkway.trail:
                self.walkway.trail.draw(self, world)

        if self.entrance_time is not None:
            self._native_world_frame = False
            pygame.transform.scale(world,(self.WIDTH,self.HEIGHT),target_surface)
            cinema.entrance(self,target_surface,self.entrance_time)
            return
        anim_on = self.settings.get("animations_enabled", True)
        if (anim_on and self.selected_mode=="CAMPAIGN" and not self.quest.comfort
                and (self.boss_alive or self.quest.split)):
            cinema.atmosphere(self,world,self.music.beat)
        t_now = (pygame.time.get_ticks() / 1000.0) if anim_on else 0.0

        if self.is_roguelike_mode():
            near_bed = self._nearest_garden_bed()
            for bed in self.garden_beds:
                p_txt = None
                p_col = COL_GOLD
                if bed is near_bed:
                    if bed.plant_type=="graft":
                        key="RB" if self.gamepad.using_gamepad else "F"
                        p_txt=("LUZ • AGUARDE" if bed.stage==0 else
                               f"[{key}] +{int(bed.growth*.4)} ULT OU ESPERE FOGO" if bed.stage==1 else
                               f"FOGO • [{key}] COLHER")
                    elif bed.is_mature:
                        p_txt = "COLHER! (PASSE / DIR)"
                        p_col = COL_GOLD
                    elif bed.plant_type is None:
                        if self.garden_seeds > 0:
                            p_txt = f"PLANTAR {PLANT_DEFS[PLANT_ORDER[self.selected_plant_idx]]['short'].upper()} (PASSE)"
                            p_col = COL_GREEN_LIGHT
                        else:
                            p_txt = "SEM SEMENTES"
                            p_col = COL_MUTED
                    elif self.garden_water > 0:
                        p_txt = "REGAR! (PASSE / DIR)"
                        p_col = COL_CYAN
                bed.draw(world, self.garden_sprites, self.font_small, t_now, prompt_text=p_txt, prompt_col=p_col, animations_enabled=anim_on)

        if self.slow_timer > 0:
            tint = pygame.Surface((self.WORLD_W, self.WORLD_H), pygame.SRCALPHA)
            tint.fill((95, 165, 255, 42))
            world.blit(tint, (0, 0))

        self.event_mgr.draw_world_overlay(world, self.WORLD_W, self.WORLD_H, t_now, anim_on)

        if self.duel and not self.quest.comfort and self.duel.state!="warn":
            self.duel.draw(world)

        # Zonas de Perigo da Arena (Poça Ácida, Chão em Chamas, Espinhos, Pilares Arcanos)
        for hz in self.hazard_zones:
            if hz.is_damaging:
                hz.draw(world,t_now)

        # Vento lateral visível da Fase 2 do Barão Cebola
        if self.boss_wind_timer > 0 and self.boss_wind_dir != 0:
            w_off = int((t_now * 680.0 * self.boss_wind_dir) % 320)
            for wy in range(140, self.GROUND_Y - 40, 120):
                for wx in range(-160, self.WORLD_W + 160, 320):
                    px = wx + w_off
                    pygame.draw.line(world, (220, 246, 255), (px, wy), (px + 75 * self.boss_wind_dir, wy), 2)

        if self.pending_post and anim_on:
            progress = min(1, max(0, (1.6 - self.stage_clear_timer) / .8))
            defeat = draw_defeat if self.register else cinema.surrender
            defeat(world, self.current_boss(), (int(self.boss_x), int(self.boss_y_base)), progress)

        # Boss (+ Clone Sombrio do Lorde Berinjela na Fase 2!)
        if self.selected_mode == "CAMPAIGN" and not self.walkway:
            self.quest.draw_world(self, world)
        if self.boss_alive and not self.quest.comfort:
            cfg = self.current_boss()
            boss_rect, frame_idx = self._get_boss_rect()
            if self.world_attempt:
                harvest_weather.regalia(self,world,boss_rect,t_now)
            if self.boss_clone_pos is not None:
                cl_spr = cfg["frames"][frame_idx].copy()
                cl_spr.set_alpha(150)
                world.blit(cl_spr, cl_spr.get_rect(center=(int(self.boss_clone_pos[0]), int(self.boss_clone_pos[1]))))
            if self._is_boss_enraged() and self.selected_mode=="CAMPAIGN" and anim_on:
                if not self.quest.hidden:
                    cinema.fury(world,cfg,boss_rect,self.music.beat,self.rage_time)
            elif self._is_boss_enraged():
                rad = int(max(boss_rect.width, boss_rect.height) * 0.56 + math.sin(t_now * 10.0) * 5)
                aura = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(aura, (255, 56, 36, 68), (rad + 4, rad + 4), rad)
                pygame.draw.circle(aura, (255, 130, 52, 160), (rad + 4, rad + 4), rad, 3)
                world.blit(aura, (boss_rect.centerx - rad - 4, boss_rect.centery - rad - 4))
            if self.final_form and not self.quest.hidden:
                revolt.regalia(world,boss_rect,self.final_form,t_now if anim_on else 0)
            boss_spr = cfg["flash_frames"][frame_idx] if self.boss_hit_flash > 0 else cfg["frames"][frame_idx]
            if anim_on and self.selected_mode=="CAMPAIGN" and self._is_boss_enraged() and self.boss_hit_flash<=0:
                boss_spr = cinema.charged_sprite(boss_spr,cfg["accent"],self.music.beat)
            if self.quest.hidden:
                pygame.draw.ellipse(world, COL_GOLD, (boss_rect.centerx-60, self.GROUND_Y-14, 120, 14))
            elif self.quest.pilot:
                world.blit(self.quest.pilot_sprite, boss_rect)
            elif self.quest.fight == "melon" and self.quest.dash and anim_on:
                rolled = pygame.transform.rotate(boss_spr, int(self.quest.clock*440))
                world.blit(rolled, rolled.get_rect(center=boss_rect.center))
            elif self.settings.get("animations_enabled", True):
                if self.register and self._is_boss_enraged() and self.boss_attack_timer < .6:
                    echo = self.boss_configs[self.boss_pattern_step % len(self.boss_configs)]
                    ghost = crop_and_scale(echo["frames"][0], 80)
                    ghost.set_alpha(165)
                    world.blit(ghost, ghost.get_rect(center=(boss_rect.centerx, boss_rect.bottom + 32)))
                draw_pose(world, boss_spr, boss_rect, cfg["pattern"], self.boss_anim_t,
                          self.boss_attack_timer, self.boss_recoil, self._is_boss_enraged(), cfg["accent"])
            else:
                world.blit(boss_spr, boss_rect)
            if self.register:
                self.register.draw(world, self.font_small, boss_rect)

        # Minions temáticos (com aura de Elite e efeito visual de gelo!)
        elite_colors = {
            "veloz": COL_GOLD,
            "blindado": COL_CYAN,
            "divisor": COL_PURPLE,
            "guardião": enemy_life.GUARD,
            "florido": enemy_life.BLOOM,
            "eco": revolt.COLORS[6], "sismico": revolt.COLORS[7],
        }
        if anim_on:
            enemy_life.draw_fallen(self,world)
        for m in self.minions:
            spr = m.flash_sprite if m.hit_flash > 0 else m.sprite
            if self.quest.route == "zero" and not self.quest.fight:
                if self.campaign_wave == 5 and self.quest.time % 3 > .85:
                    spr = pygame.mask.from_surface(spr).to_surface(setcolor=COL_OUTLINE, unsetcolor=(0,0,0,0))
                    pygame.draw.rect(spr, COL_CYAN, spr.get_rect(), 2)
                elif self.campaign_wave <= 2 and anim_on and int(t_now*5)%2:
                    spr = m.flash_sprite
            if anim_on and not (self.quest.route=="zero" and self.campaign_wave==5):
                spr = enemy_life.pose(m,spr)
            if m.archetype == "pill_bug" and abs(m.roll_angle) > 1.0:
                spr = pygame.transform.rotate(spr, m.roll_angle)
            elif m.is_ground_melee() and not m.facing_right:
                spr = pygame.transform.flip(spr, True, False)
            if m.slow_timer > 0 and m.hit_flash <= 0:
                spr = spr.copy()
                spr.fill((155, 224, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
            mr = spr.get_rect(center=(int(m.x), int(m.y)))
            if m.is_elite:
                ecol = elite_colors.get(m.elite_mod, COL_GOLD)
                erad = int(max(mr.width, mr.height) * 0.62 + (math.sin(t_now * 9.0 + m.phase) * 4 if anim_on else 0))
                eaura = pygame.Surface((erad * 2 + 8, erad * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(eaura, (*ecol, 64), (erad + 4, erad + 4), erad)
                pygame.draw.circle(eaura, (*ecol, 210), (erad + 4, erad + 4), erad, 3)
                world.blit(eaura, (mr.centerx - erad - 4, mr.centery - erad - 4))
            enemy_life.signals(self,world,m,mr,anim_on)
            world.blit(spr, mr)
            # Telegrafia clara: perseguidor carregando bote (!) ou inimigo do céu prestes a atirar!
            if m.lunge_telegraph > 0 or m.telegraph_timer>0:
                pulse_r = int(max(mr.width, mr.height) * 0.56 + math.sin(t_now * 28.0) * 4)
                pygame.draw.circle(world, (255, 72, 42), mr.center, pulse_r, 3)
                pygame.draw.circle(world, COL_RED, (int(m.x), mr.top - 16), 10)
                draw_text_outlined(world, "!", self.font_hud, COL_WHITE, (int(m.x), mr.top - 16), center=True, offset=1)
            elif (not m.is_ground_melee()) and 0.0 < m.fire_timer <= 0.42:
                prog = 1.0 - (m.fire_timer / 0.42)
                r_ch = max(4, int(13 - prog * 7))
                cy_ch = mr.bottom + 3
                pygame.draw.circle(world, COL_OUTLINE, (int(m.x), cy_ch), r_ch + 2, 2)
                pygame.draw.circle(world, COL_GOLD if prog < 0.65 else COL_RED_LIGHT, (int(m.x), cy_ch), r_ch, 2)
            # Mini barra de HP acima do minion ferido ou Elite
            secret = getattr(m,"rebel",-1) in (4,5)
            if m.hp < m.max_hp or m.is_elite or secret:
                bw = 130 if secret else 54 if m.is_elite else 38
                bx = int(m.x - bw // 2)
                by = mr.top - 8
                pygame.draw.rect(world, COL_OUTLINE, (bx - 1, by - 1, bw + 2, 6))
                fill_c = elite_colors.get(m.elite_mod, COL_GOLD) if m.is_elite else COL_RED
                pygame.draw.rect(world, fill_c, (bx, by, int(bw * max(0, m.hp / m.max_hp)), 4))
            if m.is_elite:
                ecol = elite_colors.get(m.elite_mod, COL_GOLD)
                etag = f"[{(m.elite_mod or 'ELITE').upper()}]"
                label_y = mr.top - (44 if m.lunge_telegraph>0 or m.telegraph_timer>0 else 24)
                if label_y<115:
                    label_y = mr.bottom+32
                draw_text_outlined(world, etag, self.font_hud, ecol, (int(m.x), label_y), center=True, offset=2)

        # Toupeiras Furtivas na terra/blocos
        revolt.draw(self,world)
        for ml in self.moles:
            ml.draw(world, self.special_enemy_sprites, self.font_btn, t_now)

        # Baús da Arena e Drops/Espinhos de Jardinagem
        for chest in self.arena_chests:
            chest.draw(world, self.chest_img, self.font_small, t_now, animations_enabled=anim_on)

        if self.is_roguelike_mode():
            for gd in self.garden_drops:
                spr = self.garden_sprites[gd.kind]
                world.blit(spr, spr.get_rect(center=(int(gd.x), int(gd.y))))
            spine_spr = self.garden_sprites["spine"]
            for sp in self.cactus_spines:
                rot_sp = pygame.transform.rotate(spine_spr, sp.angle)
                world.blit(rot_sp, rot_sp.get_rect(center=(int(sp.x), int(sp.y))))

        # Cristais de XP (normais e +1 XP fraco de item esfarelado)
        for gem in self.xp_gems:
            g_img = self.xp_gem_tiny_img if gem.tiny else self.xp_gem_img
            world.blit(g_img, g_img.get_rect(center=(int(gem.x), int(gem.y))))

        eff_opacity = max(20, min(100, int(self.settings.get("effects_opacity", 100))))
        colorblind = bool(self.settings.get("colorblind_mode", False))
        fx_surf = pygame.Surface((self.WORLD_W, self.WORLD_H), pygame.SRCALPHA) if eff_opacity < 100 else world

        # Nuvens tóxicas de Esporos (desenha atrás dos ataques principais)
        for sp in self.spore_clouds:
            sp.draw(fx_surf, t_now)

        # Tiros do jogador, Foices e Chicotes (sprite exclusivo da skin + rotação para lâminas/estrelas/orbes!)
        for shot in self.player_shots:
            spr = (
                self.skin_proj_sprites["super"]
                if shot.is_super
                else (self.skin_proj_sprites["big"] if shot.scale_bonus > 1.15 else self.skin_proj_sprites["normal"])
            )
            if getattr(shot,"element",None) and self.settings.get("particles_enabled",True):
                c = revolt.COLORS[2 if shot.element=="ice" else 1]
                pygame.draw.circle(world,c,(round(shot.x),round(shot.y)),spr.get_width()//2+4,3)
            if shot.spin_speed:
                spr = pygame.transform.rotate(spr, shot.angle)
            if colorblind:
                pygame.draw.circle(world, (64, 212, 255), (int(shot.x), int(shot.y)), max(10, spr.get_width() // 2 + 2), 2)
            world.blit(spr, spr.get_rect(center=(int(shot.x), int(shot.y))))
        for sc in self.scythes:
            if colorblind:
                pygame.draw.circle(world, (64, 212, 255), (int(sc.x), int(sc.y)), int(sc.radius + 3), 2)
            sc.draw(world)
        for wh in self.whip_slashes:
            wh.draw(fx_surf)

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
                continue
            spr = proj.sprite
            if abs(proj.angle) > 1.5:
                spr = pygame.transform.rotate(proj.sprite, proj.angle)
            if colorblind:
                r_cb = max(12, max(spr.get_width(), spr.get_height()) // 2 + 3)
                pygame.draw.circle(world, COL_OUTLINE, (int(proj.x), int(proj.y)), r_cb + 2, 3)
                pygame.draw.circle(world, (255, 168, 24), (int(proj.x), int(proj.y)), r_cb, 3)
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
            img.draw(fx_surf)

        # Jogador
        show_player = True
        if self.invuln_timer > 0 and self.dash_timer <= 0:
            show_player = (int(self.invuln_timer * 14) % 2) == 0
        p_sprite = self._get_current_player_sprite()
        if anim_on and self.celebrate_timer>0:
            show_player = True
        if show_player:
            if anim_on:
                self.motion.draw(self,world)
            p_rect = p_sprite.get_rect(midbottom=(int(self.player_x), int(self.player_y)))
            if self.combo_fever_active:
                frad = int(48 + (math.sin(t_now * 9.0) * 4 if anim_on else 0))
                faura = pygame.Surface((frad * 2 + 8, frad * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(faura, (255, 212, 54, 58), (frad + 4, frad + 4), frad)
                pygame.draw.circle(faura, (255, 236, 118, 215), (frad + 4, frad + 4), frad, 3)
                world.blit(faura, (p_rect.centerx - frad - 4, int(self.player_y) - 44 - frad - 4))
            if self.dash_timer > 0:
                world_trophies.trail(self,world,self.player_x,self.player_y-45,self.dash_dir,t_now)
                dash_spr = p_sprite.copy()
                dash_spr.fill((190, 248, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
                world.blit(dash_spr, p_rect)
            else:
                world.blit(p_sprite, p_rect)
                if not anim_on or not (self.celebrate_timer or self.motion.cast>.29 or
                                       self.motion.rest>=4 or (self.motion.pickup and not self.shoot_anim_timer)):
                    self._draw_player_weapon(world)

            if self.speed_timer > 0:
                pygame.draw.ellipse(world, COL_GOLD, (p_rect.left - 4, int(self.player_y) - 10, p_rect.width + 8, 16), 2)

            if self.has_shield:
                rad = int(42 + math.sin(t_now * 6.0) * 2.5)
                shield_surf = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(shield_surf, (72, 212, 248, 48), (rad + 4, rad + 4), rad)
                pygame.draw.circle(shield_surf, (130, 238, 255, 220), (rad + 4, rad + 4), rad, 3)
                world.blit(shield_surf, (p_rect.centerx - rad - 4, int(self.player_y) - 44 - rad - 4))

        # Guardiões Orbitais girando ao redor do jogador! (Dourados com Égide do Olimpo!)
        holy_orb = self.build.has_evo("evo_thunder_lord")
        for ox_p, oy_p in self._get_orbital_positions():
            if holy_orb:
                pygame.draw.circle(world, COL_GOLD, (int(ox_p), int(oy_p)), 16, 2)
            world.blit(self.orbital_img, self.orbital_img.get_rect(center=(int(ox_p), int(oy_p))))

        # Linha de Mira opcional (botão [L] ou clique no botão do HUD)
        self._draw_aim_line(world)

        # Efeitos de Ultimate, Raios, Explosões & Partículas & Textos
        self._draw_ult_effects(fx_surf)
        for ex in self.explosions:
            ex.draw(fx_surf)
        for lb in self.lightnings:
            lb.draw(fx_surf)
        for sh in self.shatter_shards:
            sh.draw(fx_surf)
        for p in self.particles:
            p.draw(fx_surf)
        if fx_surf is not world:
            fx_surf.set_alpha(int(round(255 * (eff_opacity / 100.0))))
            world.blit(fx_surf, (0, 0))
        clean_txt = self.settings.get("combat_text_mode", "full") == "clean"
        for ft in self.floating_texts:
            if clean_txt and not self._is_important_floating_text(ft.text):
                continue
            ft.draw(world)

        self._draw_graphics_quality_fx(world, t_now)
        if self.quest.mission in ("fog","dark"):
            self.quest.draw_visibility(self,world)

        if self.duel and not self.quest.comfort and self.duel.state=="warn":
            self.duel.draw(world)
        for hz in self.hazard_zones:
            if hz.telegraph>0:
                hz.draw(world,t_now)
        for proj in self.projectiles:
            if proj.warning_time>0:
                center = (round(proj.x),max(150,round(proj.y)-20))
                vertical = abs(proj.vy)>abs(proj.vx)
                velocity = proj.vy if vertical else proj.vx
                danger_cues.badge(world,"projectile",center,proj.warning_time/proj.warning_lead,
                                  -1 if velocity<0 else 1,vertical)

        if self.show_hitboxes or self.player_skin_id == "debug_stickman":
            _, d_hb, p_hb = self._get_player_hitboxes(p_sprite)
            pygame.draw.rect(world, (60, 255, 110), p_hb, 2)
            pygame.draw.rect(world, (255, 50, 80), d_hb, 2)
            if self.boss_alive:
                b_rect, _ = self._get_boss_rect()
                pygame.draw.rect(world, (255, 200, 40), b_rect.inflate(-8, -8), 2)
            for proj in self.projectiles:
                if proj.warning_time <= 0:
                    pygame.draw.rect(world, (255, 60, 60), proj.get_rect(), 2)
            for m in self.minions:
                pygame.draw.rect(world, (255, 90, 210), m.get_rect(), 2)
            for ml in self.moles:
                pygame.draw.rect(world, (255, 170, 50), ml.get_rect(), 2)
            if self.player_skin_id == "debug_stickman":
                for ps in self.player_shots:
                    r_ps = pygame.Rect(int(ps.x - 10), int(ps.y - 10), 20, 20)
                    pygame.draw.rect(world, (0, 240, 255), r_ps, 1)

        # Seta gigante "AVANCE ->" + brilho de portal + fade progressivo ao caminhar
        if self.stage_exit_open and not self.transition_active:
            portal = pygame.Surface((72, self.WORLD_H - 56), pygame.SRCALPHA)
            for px in range(72):
                pa = int(95 * (px / 72.0))
                pygame.draw.line(portal, (255, 214, 72, pa), (px, 0), (px, portal.get_height()))
            world.blit(portal, (self.WORLD_W - 72, 56))

            bob_x = int(math.sin(t_now * 6.0) * 10.0) if anim_on else 0
            ax = self.WORLD_W - 165 + bob_x
            ay = 430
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

            if self.player_x > self.WORLD_W - 340:
                walk_fade = min(0.58, max(0.0, (self.player_x - (self.WORLD_W - 340)) / 270.0))
                if walk_fade > 0.01:
                    wf = pygame.Surface((self.WORLD_W, self.WORLD_H), pygame.SRCALPHA)
                    wf.fill((0, 0, 0, int(walk_fade * 255)))
                    world.blit(wf, (0, 0))

        use_native_fs = (
            target_surface is self.screen
            and self.state == "PLAYING"
            and self.vp_w > self.WIDTH
            and self.vp_h > self.HEIGHT
        )
        if use_native_fs:
            self._native_world_frame = True
            self._native_world_offset = (ox, oy)
            self.hud_layer.fill((0, 0, 0, 0))
            overlay_target = self.hud_layer
        else:
            self._native_world_frame = False
            z, cam_r, dst_r = self._get_camera_transform()
            src_world = world.subsurface(cam_r)
            if self.settings.get("smooth_scale", False):
                scaled_world = pygame.transform.smoothscale(src_world, (dst_r.width, dst_r.height))
            else:
                scaled_world = pygame.transform.scale(src_world, (dst_r.width, dst_r.height))
            if ox != 0 or oy != 0 or z < 1.0:
                target_surface.fill((14, 10, 8))
            target_surface.blit(scaled_world, (dst_r.left + ox, dst_r.top + oy))
            overlay_target = target_surface

        if self.damage_flash > 0:
            fl = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
            fl.fill((220, 40, 30, int(110 * (self.damage_flash / 0.35))))
            overlay_target.blit(fl, (0, 0))
        if self.glitch_flash > 0:
            gf = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
            intensity = min(1.0, self.glitch_flash / 0.50)
            for _ in range(10):
                gy = random.randint(0, self.HEIGHT - 12)
                gh = random.randint(3, 14)
                gx = random.randint(0, self.WIDTH // 2)
                gw = random.randint(140, self.WIDTH - gx)
                gcol = random.choice([(72, 255, 118), (255, 48, 220), (0, 240, 255)])
                pygame.draw.rect(gf, (*gcol, int(130 * intensity)), (gx, gy, gw, gh))
            overlay_target.blit(gf, (0, 0))

        if self.stage_banner_timer > 0:
            alpha_f = min(1.0, self.stage_banner_timer * 1.4)
            title_surf = self.font_hud.render(self.stage_banner_title, True, COL_GOLD)
            title_out = self.font_hud.render(self.stage_banner_title, True, COL_OUTLINE)
            sub_surf = self.font_small.render(self.stage_banner_sub, True, COL_CREAM)
            sub_out = self.font_small.render(self.stage_banner_sub, True, COL_OUTLINE)

            fade_w = 64
            content_w = max(title_surf.get_width(), sub_surf.get_width())
            bw = max(340, min(560, content_w + fade_w * 2 + 28))
            bh = 48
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
            for dx, dy in ((fade_w - 2, 0), (bw - fade_w - 2, 0), (fade_w - 2, bh - 4), (bw - fade_w - 2, bh - 4)):
                pygame.draw.rect(banner, gold_col, (dx, dy, 4, 4))

            tx = (bw - title_surf.get_width()) // 2
            sx = (bw - sub_surf.get_width()) // 2
            title_surf.set_alpha(int(255 * alpha_f))
            title_out.set_alpha(int(255 * alpha_f))
            sub_surf.set_alpha(int(255 * alpha_f))
            sub_out.set_alpha(int(255 * alpha_f))
            for ox_t, oy_t in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                banner.blit(title_out, (tx + ox_t, 6 + oy_t))
            banner.blit(title_surf, (tx, 6))
            for ox_t, oy_t in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                banner.blit(sub_out, (sx + ox_t, 27 + oy_t))
            banner.blit(sub_surf, (sx, 27))
            banner_y = 222 if self.boss_alive and self.selected_mode == "CAMPAIGN" else 148
            overlay_target.blit(banner, (self.WIDTH // 2 - bw // 2, banner_y))

        if not self.quest.comfort:
            self.draw_hud(overlay_target)
            if self.walkway:
                self.walkway.draw_controls(self,overlay_target)
            self._draw_ach_toasts(overlay_target)
        if self.selected_mode == "CAMPAIGN" and not self.walkway:
            self.quest.hud(self, overlay_target)
            wind_records.banner(self,overlay_target)
            self.weather.hud(self,overlay_target)
            if self.attempt and not self.quest.comfort:
                self.attempt.hud(self,overlay_target)

        if self.transition_active and self.transition_alpha > 1.0:
            fade_s = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
            fade_s.fill((0, 0, 0, int(min(255, max(0, self.transition_alpha)))))
            overlay_target.blit(fade_s, (0, 0))
            if self.transition_alpha >= 120 and self.selected_mode=="CAMPAIGN" and anim_on:
                cinema.passage(self,overlay_target)
            elif self.transition_alpha >= 120:
                nxt_name = self.boss_configs[self.transition_target_stage]["map_name"]
                draw_text_outlined(
                    overlay_target,
                    f"AVANÇANDO PARA: {nxt_name.upper()}...",
                    self.font_h2,
                    COL_GOLD,
                    (self.WIDTH // 2, self.HEIGHT // 2),
                    center=True,
                )

    def draw_hud(self, surface):
        match_hud.header(self,surface)
        match_hud.footer(self,surface)

    # --- Menu Principal (HUB Animado + Seletor de Modos) ---
    def _menu_save(self):
        manual = self.save_summary
        campaign = self.story_menu.data.get("last")
        if campaign and (self.selected_mode=="CAMPAIGN" or not manual or manual.get("selected_mode")=="CAMPAIGN"):
            return campaign
        return manual

    def _menu_rects(self):
        return self.menu_scene.get_rects(has_save=self._menu_save() is not None)

    def _is_important_floating_text(self, txt):
        """No modo Texto Clean, mostra apenas números de dano e mensagens importantes de combate."""
        s = str(txt or "").strip()
        if not s:
            return False
        su = s.upper()
        # Números de dano puros ou críticos (ex: "42", "128!", "999 CRIT")
        core = su.replace("!", "").replace("CRIT", "").replace("CRÍTICO", "").replace("-", "").strip()
        if core.isdigit() and not su.startswith("+"):
            return True
        keep_tokens = (
            "VIDA", "CURA", "BLOQUE", "CHEFE", "FÚRIA", "FURIA", "SUPER", "ULT",
            "FUSÃO", "FUSAO", "EVOLU", "NÍVEL", "NIVEL", "ONDA", "CRÍT", "CRIT",
            "CONGEL", "VENENO", "SYSTEM", "ERR0", "BUG", "F4T4L", "0101010",
            "NULL_PTR", "0XDEAD", "SEGFAULT", "PURGED", "MODO DEUS", "DESBLOQ",
        )
        return any(tok in su for tok in keep_tokens)

    def _draw_ach_toasts(self, surface):
        if not self.ach_toasts:
            return
        for idx, entry in enumerate(self.ach_toasts[:3]):
            ach = entry["ach"]
            box = pygame.Rect(self.WIDTH - 356, 68 + idx * 66, 342, 58)
            pygame.draw.rect(surface, (36, 26, 16), box)
            pygame.draw.rect(surface, COL_OUTLINE, box, 3)
            pygame.draw.rect(surface, COL_GOLD, box.inflate(-4, -4), 2)
            rew_sp = int(ach.get("reward_spoils", 0) or 0)
            if rew_sp > 0 or ach.get("reward_skin"):
                draw_text_outlined(surface, "TROFÉU DESBLOQUEADO!", self.font_small, COL_GOLD, (box.left + 12, box.top + 6), offset=1)
                rew = f"+{rew_sp} ESP." + (" +SKIN!" if ach.get("reward_skin") else "")
                draw_text_outlined(surface, f"{ach['name'][:22]} ({rew})", self.font_small, COL_CREAM, (box.left + 12, box.top + 28), offset=1)
            else:
                draw_text_outlined(surface, str(ach.get("name", "DESBLOQUEADO!"))[:30], self.font_small, COL_GOLD, (box.left + 12, box.top + 6), offset=1)
                draw_text_outlined(surface, str(ach.get("desc", ""))[:36], self.font_small, COL_CREAM, (box.left + 12, box.top + 28), offset=1)

    def draw_menu(self):
        eq_relic = self.meta.get("equipped_relic", "none")
        rel_cfg = RELIC_BY_ID.get(eq_relic, RELIC_BY_ID["none"])
        ps = compute_plague_summary(self.meta.get("plague_levels", {}))
        heat = ps["heat_level"]
        if eq_relic != "none" and heat > 0:
            prep_summary = f"{rel_cfg['name'][:18]} • PRAGA {heat}"
        elif eq_relic != "none":
            prep_summary = f"RELÍQUIA: {rel_cfg['name'][:24]}"
        elif heat > 0:
            prep_summary = f"RELÍQUIA & PRAGA (NV.{heat})"
        else:
            prep_summary = "RELÍQUIA & PRAGA"

        ach_done = len(self.meta.get("achievements", []))
        ach_tot = len(ACHIEVEMENT_DEFS)

        dc = get_daily_challenge()
        d_skin = get_skin_info(dc["skin_id"])["name"]
        d_rel = RELIC_BY_ID.get(dc["relic_id"], {}).get("name", "Relíquia")
        d_heat = dc["plague_summary"]["heat_level"]
        d_rec = self.meta.get("daily_records", {}).get(dc["date_str"], {})
        d_best = f" • Melhor: {d_rec.get('best_score', 0)}" if d_rec.get("attempts", 0) > 0 else " • +100 Esp."
        daily_summary = f"{d_skin}   •   {d_rel}   •   Praga {d_heat}{d_best}"
        last = self.story_menu.data.get("last")
        if last:
            phase = phase_number(last["campaign_wave"])
            summary = f"Fase {last['stage_index']+1}-{phase}   •   {stars.total(self)}/63 estrelas"
        else:
            summary = "7 mundos   •   21 fases   •   63 estrelas"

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
            save_info=self._menu_save(),
            spoils_balance=self.meta.get("spoils", 0),
            prep_summary=prep_summary,
            trophy_count=(ach_done, ach_tot),
            daily_summary=daily_summary,
            campaign_summary=summary,
            infinite_map_label=INFINITE_MAP_LABELS.get(
                self.settings.get("infinite_map_mode", "rotate5"), "ROTATIVO (5 ONDAS)"
            ),
        )
        self._draw_ach_toasts(self.screen)

    def _draw_diary_shortcut(self):
        box = pygame.Rect(16, 10, 212, 36)
        draw_pixel_button(self.screen, box, "DIÁRIO E DESAFIOS [J]", self.font_small,
                          hovered=box.collidepoint(self.get_virtual_mouse()), style="gold")

    def _diary_shortcut(self, event):
        return ((event.type == pygame.KEYDOWN and event.key == pygame.K_j)
                or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                    and pygame.Rect(16, 10, 212, 36).collidepoint(self.to_virtual_pos(event.pos))))

    def _story_btn_rect(self):
        panel = pygame.Rect(154, 430, 972, 272)
        return panel, pygame.Rect(panel.right - 288, panel.bottom - 68, 260, 44)

    def draw_story_cutscene(self):
        key = self.scene_key
        stage = 0 if key in ("fair","true_end") else self.stage_index
        world = self.world_surface
        self._landscape(stage, ending=key=="true_end")
        if key in ("pre7", "post7"):
            draw_stall(world, self.font_h2)
        offset = dialogue_stage.FLOOR - round(self.GROUND_Y * self.HEIGHT / self.WORLD_H)
        self.screen.fill((26,18,29))
        self.screen.blit(pygame.transform.scale(world, (self.WIDTH, self.HEIGHT)), (0, offset))
        dim = pygame.Surface((self.WIDTH, self.HEIGHT + offset), pygame.SRCALPHA)
        dim.fill((10,8,14,68))
        self.screen.blit(dim,(0,0))
        if key in orchard.SIDE:
            self.screen.blit(orchard_art.hideout(key=="orchard_tunnel"),(0,0))
        dialogue_stage.draw(self)
        panel, btn = self._story_btn_rect()
        if key.startswith(("won","post","zero_end","zero_hint")) and key!="post6":
            stars.result_bar(self,self.screen,38)
        world_trophies.result(self)
        mouse = self.get_virtual_mouse()
        accent = COL_GOLD if self.story_speaker.startswith("RÁDIO") else self.current_boss()["accent"]
        draw_wooden_panel(self.screen, panel, bg_alpha=255, border_color=accent)
        titles = {"prologue": "Férias na Roça", "fair": "O Tratado da Feira", "signal": "Sinal 0x00",
                  "pre7": "Tudo na horta tem um preço", "post7": "Os três remendos"}
        if self.quest.route:
            titles[key] = "Fim verdadeiro" if key == "true_end" else self.current_boss()["map_name"]
        if self.quest.route=="orchard":
            titles[key]={"orchard_loft":"O sótão das latas","orchard_tunnel":"O túnel seco","orchard_song":"Sete notas","orchard_end":"Seis e um"}.get(key,orchard.TITLES[orchard.phase(self)])
        title = titles.get(key, f"{stage + 1}  /  {self.current_boss()['map_name']}")
        x, y = panel.x+40, panel.y+40
        draw_text_outlined(self.screen, self.story_speaker, self.font_h2, COL_GREEN_LIGHT, (x,panel.y+20))
        subtitle = f"{title.upper()}    •    {self.scene_line+1} / {len(SCENES[key])}"
        draw_text_outlined(self.screen, subtitle, self.font_small, COL_GOLD,
                           (panel.right-40-self.font_small.size(subtitle)[0],panel.y+30))
        pygame.draw.line(self.screen, accent, (x,panel.y+58), (panel.right-40,panel.y+58), 2)
        remaining = self._visible_letters()
        for line in self.story_lines:
            y += 32
            if remaining <= 0:
                break
            draw_text_outlined(self.screen, line[:remaining], self.font_dialogue, COL_CREAM, (x, y))
            remaining -= len(line)
        skip = self._skip_rect(panel)
        draw_pixel_button(self.screen, skip, "PULAR CENA  [ESC]", self.font_body, hovered=skip.collidepoint(mouse))
        action = "MOSTRAR" if self._visible_letters() < self.story_length else "AVANÇAR"
        draw_pixel_button(self.screen, btn, action + "  [ESPAÇO]", self.font_btn, hovered=btn.collidepoint(mouse), style="green")
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if panel.collidepoint(mouse) else pygame.SYSTEM_CURSOR_ARROW)

    def _skip_rect(self, panel):
        return pygame.Rect(panel.x + 30, panel.bottom - 68, 202, 44)

    def _visible_letters(self):
        if not self.settings.get("animations_enabled", True):
            return self.story_length
        return int(self.story_elapsed * self.story_speed)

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
            "ESPAÇO / W / ↑       -> Pular (+3 no ar c/ Botas Aladas!)",
            "S / ↓                -> Queda rápida no ar",
            "Mouse + Clique Esq   -> Mira Livre 360° e Atirar (T: Auto)",
            "L (ou botão HUD)     -> Ligar/Desligar Linha de Mira",
            "Passar / Dir / F     -> Auto-plantar, regar e colher!",
            "Scroll / Q           -> Trocar planta (Girassol/Cacto...)",
            "E / C                -> Ultimate exclusivo do personagem!",
            "SHIFT ou X           -> Dash (chão e ar) | F11: Tela Cheia",
        ]
        for i, line in enumerate(controles):
            draw_text_outlined(self.screen, line, self.font_small, COL_CREAM, (lx, panel.top + 106 + i * 21), offset=1)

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

    # --- Overlay de Pausa (sem troca de personagem durante a partida!) ---
    def _pause_rects(self):
        panel = pygame.Rect(210, 108, 410, 504)
        return {
            "panel": panel,
            "book": pygame.Rect(panel.centerx - 160, panel.top + 380, 320, 40),
            "resume": pygame.Rect(panel.centerx - 160, panel.top + 82, 320, 40),
            "save": pygame.Rect(panel.centerx - 160, panel.top + 130, 320, 40),
            "encyclopedia": pygame.Rect(panel.centerx - 160, panel.top + 178, 156, 40),
            "settings": pygame.Rect(panel.centerx + 4, panel.top + 178, 156, 40),
            "fullscreen": pygame.Rect(panel.centerx - 160, panel.top + 226, 320, 40),
            "restart": pygame.Rect(panel.centerx - 160, panel.top + 274, 156, 40),
            "give_up": pygame.Rect(panel.centerx + 4, panel.top + 274, 156, 40),
            "menu": pygame.Rect(panel.centerx - 160, panel.top + 322,
                                156 if self.selected_mode=="CAMPAIGN" else 320,40),
            "map": pygame.Rect(panel.centerx + 4, panel.top + 322, 156,40),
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
            fb_col = COL_GOLD if self.pause_confirm_give_up else COL_GREEN_LIGHT
            draw_text_outlined(self.screen, self.pause_feedback, self.font_small, fb_col, (r["panel"].centerx, r["panel"].top + 62), center=True, offset=1)

        draw_pixel_button(self.screen, r["resume"], "CONTINUAR", self.font_btn, hovered=r["resume"].collidepoint(mouse), style="green")
        draw_pixel_button(self.screen, r["save"], "SALVAR JOGO", self.font_btn, hovered=r["save"].collidepoint(mouse), style="gold")
        draw_pixel_button(self.screen, r["encyclopedia"], "FUSÕES", self.font_btn, hovered=r["encyclopedia"].collidepoint(mouse), style="cyan")
        draw_pixel_button(self.screen, r["settings"], "CONFIG", self.font_btn, hovered=r["settings"].collidepoint(mouse), style="wood")
        fs_txt = "MODO JANELA (F11)" if self.is_fullscreen else "TELA CHEIA (F11)"
        draw_pixel_button(self.screen, r["fullscreen"], fs_txt, self.font_btn, hovered=r["fullscreen"].collidepoint(mouse), style="cyan")
        restart = "REJOGAR TRECHO" if self.selected_mode=="CAMPAIGN" else "REINICIAR"
        draw_pixel_button(self.screen,r["restart"],restart,self.font_btn,hovered=r["restart"].collidepoint(mouse),style="wood")
        gu_txt = "CONFIRMAR?" if self.pause_confirm_give_up else "DESISTIR"
        draw_pixel_button(self.screen, r["give_up"], gu_txt, self.font_btn, hovered=(not self.pause_confirm_menu and r["give_up"].collidepoint(mouse)), style="red")
        if self.selected_mode=="CAMPAIGN":
            draw_pixel_button(self.screen,r["map"],"VOLTAR AO MAPA",self.font_body,
                              hovered=r["map"].collidepoint(mouse),style="cyan")
        draw_pixel_button(self.screen, r["menu"], "VOLTAR AO MENU", self.font_body, hovered=(not self.pause_confirm_menu and r["menu"].collidepoint(mouse)), style="wood")

        if self.is_roguelike_mode():
            draw_pixel_button(self.screen, r["book"], "INVENTÁRIO [I]", self.font_btn,
                              hovered=r["book"].collidepoint(mouse), style="gold")
        match_hud.pause_details(self, self.screen, r["panel"])

        hover_any = (self.is_roguelike_mode() and r["book"].collidepoint(mouse)) or any(r[k].collidepoint(mouse) for k in ("resume", "save", "encyclopedia", "settings", "fullscreen", "restart", "give_up", "menu"))
        if self.selected_mode=="CAMPAIGN":
            hover_any |= r["map"].collidepoint(mouse)
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)

    # --- Tela de Game Over ---
        if self.pause_confirm_menu:
            ov = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
            ov.fill((8, 6, 12, 185))
            self.screen.blit(ov, (0, 0))
            cr = self._pause_confirm_menu_rects()
            draw_wooden_panel(self.screen, cr["box"], bg_alpha=250)
            draw_text_outlined(self.screen, "VOLTAR AO MENU?", self.font_h2, COL_GOLD, (cr["box"].centerx, cr["box"].top + 36), center=True)
            draw_text_outlined(self.screen, "Tem certeza que deseja sair desta partida?", self.font_hud, COL_WHITE, (cr["box"].centerx, cr["box"].top + 78), center=True, offset=1)
            draw_text_outlined(self.screen, "A campanha será salva automaticamente." if self.selected_mode == "CAMPAIGN" else "Progresso não salvo será perdido.", self.font_small, COL_MUTED, (cr["box"].centerx, cr["box"].top + 104), center=True, offset=1)
            draw_pixel_button(self.screen, cr["yes"], "SIM, VOLTAR", self.font_btn, hovered=cr["yes"].collidepoint(mouse), style="red")
            draw_pixel_button(self.screen, cr["no"], "CANCELAR", self.font_btn, hovered=cr["no"].collidepoint(mouse), style="green")

    def _pause_confirm_menu_rects(self):
        bw, bh = 470, 198
        box = pygame.Rect((self.WIDTH - bw) // 2, (self.HEIGHT - bh) // 2, bw, bh)
        yes_btn = pygame.Rect(box.left + 32, box.bottom - 62, 192, 42)
        no_btn = pygame.Rect(box.right - 224, box.bottom - 62, 192, 42)
        return {"box": box, "yes": yes_btn, "no": no_btn}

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
        if self.after_training:
            self.after_training.draw(self)
            return
        self.screen.blit(self.bg_die, (0, 0))
        r = self._gameover_rects()
        mouse = self.get_virtual_mouse()
        draw_wooden_panel(self.screen, r["panel"], bg_alpha=238)

        score_y = r["panel"].top + 34
        draw_text_outlined(self.screen, f"PONTUAÇÃO FINAL: {self.score}", self.font_title, COL_GOLD, (r["panel"].centerx, score_y), center=True)
        if self.is_new_record:
            draw_text_outlined(self.screen, ">> NOVO RECORDE DA HORTA! <<", self.font_small, COL_GREEN_LIGHT, (r["panel"].centerx, score_y + 28), center=True, offset=1)
        elif self.last_run_gave_up:
            draw_text_outlined(self.screen, "RETIRADA TÁTICA — ESPÓLIOS GARANTIDOS!", self.font_small, COL_CYAN, (r["panel"].centerx, score_y + 28), center=True, offset=1)

        # Banner de Espólios ganhos na partida!
        sp_gained = int(self.last_run_spoils.get("total", 0)) + int(self.run_bonus_spoils)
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
        progress_lbl = f"Onda: {self.infinite_wave}" if self.is_infinite_like() else f"Fase: {self.stage_index + 1}/6"
        if self.quest.route=="orchard":
            progress_lbl=f"Pomar {orchard.phase(self)+1}/3"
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
        if not self.last_run_gave_up and self.meta.get("last_danger"):
            kind=self.meta["last_danger"]["kind"]
            rect=k7_training.AFTER
            draw_pixel_button(self.screen,rect,"Treinar com K-7   •   "+k7_training.LESSONS[kind][0]+"   [K]",
                              self.font_body,hovered=rect.collidepoint(mouse),style="green")
            if rect.collidepoint(mouse):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
        self._draw_ach_toasts(self.screen)

    # --- Tela de Vitória (Campanha / Arcade) ---
    def _victory_rects(self):
        panel = pygame.Rect(self.WIDTH // 2 - 350, 120, 700, 452)
        y_btn = 590
        return {
            "panel": panel,
            "extras": pygame.Rect(self.WIDTH // 2 - 186, y_btn+63, 372, 45),
            "loop": pygame.Rect(self.WIDTH // 2 - 350, y_btn, 212, 52),
            "meta_shop": pygame.Rect(self.WIDTH // 2 - 126, y_btn, 212, 52),
            "restart": pygame.Rect(self.WIDTH // 2 + 98, y_btn, 140, 52),
            "menu": pygame.Rect(self.WIDTH // 2 + 248, y_btn, 102, 52),
        }

    def draw_victory(self):
        if self.quest.route=="orchard":
            pygame.transform.scale(orchard_art.background(2),self.screen.get_size(),self.screen)
        else:
            self.screen.blit(self.victory_bg, (0, 0))
            self.draw_stage_ambient(self.screen)
        dim = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        dim.fill((12, 8, 22, 130))
        self.screen.blit(dim, (0, 0))

        draw_text_outlined(self.screen, "O POMAR DESPERTOU!" if self.quest.route=="orchard" else ">> VITÓRIA! A HORTA ESTÁ SALVA! <<", self.font_title, COL_GOLD, (self.WIDTH // 2, 68), center=True)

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
            ("Chave de Latão  •  O Lado B disponível em Extras" if self.quest.route=="orchard" else
             "Fim verdadeiro  •  Melancião disponível em Extras" if self.quest.route == "zero" else
             "Faixa de Campeão  •  Pomar disponível em Extras" if self.quest.route == "melon" else
             f"{self.bosses_defeated} chefes e mini-chefes  •  {self.build.total_upgrades()} evoluções"),
            self.font_body,
            COL_CREAM,
            (r["panel"].centerx, r["panel"].top + 68),
            center=True,
            offset=1,
        )

        # Banner de Espólios ganhos na vitória!
        sp_gained = int(self.last_run_spoils.get("total", 0)) + int(self.run_bonus_spoils)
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

        defeated = [*self.boss_configs, self.merchant] if self.register else self.boss_configs
        if self.quest.route:
            defeated = [self.current_boss()]
        for idx, cfg in enumerate(defeated):
            mini = crop_and_scale(cfg["frames"][0], 38)
            mx = r["panel"].left + (2 * idx + 1) * r["panel"].width // (2 * len(defeated))
            self.screen.blit(mini, mini.get_rect(center=(mx, r["panel"].top + 150)))

        self._draw_top5_table(r["panel"], r["panel"].top + 186)

        draw_pixel_button(self.screen, r["loop"], "MAPA DO POMAR" if self.quest.route=="orchard" else f"LOOP {self.loop_num + 1}", self.font_hud, hovered=r["loop"].collidepoint(mouse), style="green")
        draw_pixel_button(self.screen, r["meta_shop"], "MELHORIAS (+UP)", self.font_hud, hovered=r["meta_shop"].collidepoint(mouse), style="gold")
        draw_pixel_button(self.screen, r["restart"], "REINICIAR", self.font_hud, hovered=r["restart"].collidepoint(mouse), style="wood")
        draw_pixel_button(self.screen, r["menu"], "MENU", self.font_hud, hovered=r["menu"].collidepoint(mouse), style="wood")

        if self.selected_mode=="CAMPAIGN" and self.meta["campaign_clear"]:
            draw_pixel_button(self.screen,r["extras"],"CONTINUAÇÕES   [9]",self.font_body,
                              hovered=r["extras"].collidepoint(mouse),style="green")
        hover_any = any(r[k].collidepoint(mouse) for k in ("loop", "meta_shop", "restart", "menu"))
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)
        self._draw_ach_toasts(self.screen)
        self._draw_diary_shortcut()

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
        previous=None
        fade=0.
        curtain=pygame.Surface(self.screen.get_size())
        curtain.fill((28,18,40))
        while True:
            dt = min(self.clock.tick(60) / 1000.0, 0.05)

            if self.menu_feedback_timer > 0:
                self.menu_feedback_timer = max(0.0, self.menu_feedback_timer - dt)
            if self.pause_feedback_timer > 0:
                self.pause_feedback_timer = max(0.0, self.pause_feedback_timer - dt)
            for t_item in self.ach_toasts[:]:
                t_item["timer"] -= dt
                if t_item["timer"] <= 0:
                    self.ach_toasts.remove(t_item)

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    if self.state in ("PLAYING","PAUSED","STORY_CUTSCENE","UPGRADE_DRAFT","INVENTORY"):
                        self.checkpoint()
                    pygame.quit()
                    sys.exit()
                elif evento.type == pygame.VIDEORESIZE:
                    if not self.is_fullscreen:
                        self.windowed_size = (max(640, evento.w), max(360, evento.h))
                        self.display = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
                        self._update_viewport()
                    continue
                elif evento.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                    gp_msg = self.gamepad.handle_device_event(evento)
                    if gp_msg:
                        self.menu_feedback = gp_msg
                        self.menu_feedback_timer = 2.6
                    continue
                elif evento.type == pygame.JOYBUTTONDOWN:
                    if self.state == "PLAYING":
                        act = self.gamepad.map_combat_button(evento.button)
                        if self.entrance_time is not None and act != "PAUSE":
                            if act == "JUMP":
                                self.entrance_time = None
                            continue
                        if act == "JUMP":
                            self._trigger_jump()
                        elif act == "DASH":
                            gp_now = self.gamepad.get_combat_state()
                            self._trigger_dash(gp_now["move_dir"])
                        elif act == "SUPER":
                            if not self.walkway or not self.walkway.interact(self,2):
                                self._fire_super_attack()
                        elif act == "GARDEN_ACT":
                            self._garden_action()
                        elif act == "CYCLE_PLANT" and self.is_roguelike_mode():
                            if self.walkway and self.walkway.controls(self):
                                self.walkway.interact(self,1)
                            else:
                                self.selected_plant_idx = (self.selected_plant_idx + 1) % len(PLANT_ORDER)
                                self.sfx.play("click")
                        elif act == "TOGGLE_AUTO":
                            self.auto_fire = not self.auto_fire
                            self.sfx.play("click")
                        elif act == "PAUSE":
                            self.pause_confirm_give_up = False
                            self.state = "PAUSED"
                            self.music.pause()
                            self.sfx.set_dynamic_layer(None)
                            self.sfx.play("click")
                        continue
                    mapped = self.gamepad.map_ui_button(evento.button, self.state)
                    if mapped == "CONFIRM_CLICK" and self.state == "MENU":
                        mapped = pygame.K_RETURN
                    if mapped=="TAB_PREV" and self.state=="STORY_MAP" and not self.story_menu.village:
                        mapped=pygame.K_g
                    if mapped in ("TAB_PREV", "TAB_NEXT"):
                        if self.state == "MENU":
                            modes = ("CAMPAIGN", "INFINITE", "DAILY", "ARCADE")
                            mi = modes.index(self.selected_mode) if self.selected_mode in modes else 0
                            self.selected_mode = modes[(mi + (1 if mapped == "TAB_NEXT" else -1)) % len(modes)]
                            self.sfx.play("click")
                            continue
                        mapped = pygame.K_TAB
                    if isinstance(mapped, int):
                        evento = pygame.event.Event(pygame.KEYDOWN, {"key": mapped, "mod": 0, "unicode": ""})
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_F11 or (
                        evento.key == pygame.K_RETURN and (evento.mod & pygame.KMOD_ALT)
                    ):
                        self.toggle_fullscreen()
                        continue

                if self.state == "INVENTORY":
                    self.inventory.event(self, evento)
                elif self.state == "NICK_SETUP":
                    self._handle_nick_setup_event(evento)
                elif self.state == "MENU":
                    self._handle_menu_event(evento)
                elif self.state == "STORY_MAP":
                    self.story_menu.event(self, evento)
                elif self.state in ("HOW_TO_PLAY", "RANKING"):
                    self._handle_modal_event(evento)
                elif self.state == "SETTINGS":
                    self._handle_settings_event(evento)
                elif self.state == "SKINS":
                    self._handle_skins_event(evento)
                elif self.state == "META_SHOP":
                    self._handle_meta_shop_event(evento)
                elif self.state == "ENCYCLOPEDIA":
                    self._handle_encyclopedia_event(evento)
                elif self.state == "RUN_PREP":
                    self._handle_run_prep_event(evento)
                elif self.state == "CHEST_ROULETTE":
                    self._handle_chest_event(evento)
                elif self.state == "SHRINE_EVENT":
                    self._handle_shrine_event(evento)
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
            if self.state != "PLAYING" and self.gamepad.is_connected():
                for nav_k in self.gamepad.poll_ui_navigation(dt):
                    syn_ev = pygame.event.Event(pygame.KEYDOWN, {"key": nav_k, "mod": 0, "unicode": ""})
                    if self.state == "INVENTORY":
                        self.inventory.event(self, syn_ev)
                    elif self.state == "GAME_OVER" and self.after_training:
                        self._handle_gameover_event(syn_ev)
                    elif self.state == "STORY_MAP":
                        self.story_menu.event(self, syn_ev)
                    elif self.state == "UPGRADE_DRAFT":
                        self._handle_draft_event(syn_ev)
                    elif self.state == "SKINS":
                        self._handle_skins_event(syn_ev)
                    elif self.state == "ENCYCLOPEDIA":
                        self._handle_encyclopedia_event(syn_ev)
                    elif self.state == "RUN_PREP":
                        self._handle_run_prep_event(syn_ev)
                    elif self.state == "MENU":
                        self._handle_menu_event(syn_ev)
            if self.state == "STORY_MAP":
                self.story_menu.update(self, dt)
            if self.state=="GAME_OVER" and self.after_training:
                self.after_training.update(self,dt)
            self._sync_campaign_music(dt)
            anim_on = self.settings.get("animations_enabled", True)
            has_save = self._menu_save() is not None
            if self.state == "NICK_SETUP":
                self.menu_scene.update(dt, (-100, -100), animations_enabled=anim_on, has_save=has_save)
                self.draw_nick_setup()
            elif self.state == "MENU":
                self.menu_scene.mode = self.selected_mode
                self.menu_scene.update(dt, vmouse, self.sfx, animations_enabled=anim_on, has_save=has_save)
                self.draw_menu()
            elif self.state == "STORY_MAP":
                self.story_menu.draw(self)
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
                    self.screen.blit(self.victory_bg, (0, 0))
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
                    self.screen.blit(self.victory_bg, (0, 0))
                else:
                    self.menu_scene.update(dt, (-100, -100), animations_enabled=anim_on, has_save=has_save)
                    self._draw_menu_backdrop_dimmed()
                self.meta_shop_ui.draw(self.screen, self.menu_fonts, self.meta, mouse_pos=vmouse)
            elif self.state == "ENCYCLOPEDIA":
                if self.encyclopedia_return_state == "PAUSED":
                    self.draw_gameplay(self.screen)
                    dim = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
                    dim.fill((10, 8, 6, 165))
                    self.screen.blit(dim, (0, 0))
                else:
                    self.menu_scene.update(dt, (-100, -100), animations_enabled=anim_on, has_save=has_save)
                    self._draw_menu_backdrop_dimmed()
                run_info = None
                if self.encyclopedia_return_state == "PAUSED":
                    prog = (
                        f"Onda {self.infinite_wave}"
                        if self.is_infinite_like()
                        else f"Fase {self.stage_index + 1}/6"
                    )
                    run_info = {
                        "progress": prog,
                        "best_combo": self.best_combo,
                        "elites": self.run_elites_killed,
                        "chests": self.run_chests_opened,
                        "upgrades": self.build.total_upgrades(),
                    }
                self.encyclopedia_ui.draw(
                    self.screen,
                    self.menu_fonts,
                    self.meta,
                    build=self.build if self.encyclopedia_return_state == "PAUSED" else None,
                    run_info=run_info,
                    mouse_pos=vmouse,
                )
            elif self.state == "RUN_PREP":
                self.menu_scene.update(dt, (-100, -100), animations_enabled=anim_on, has_save=has_save)
                self._draw_menu_backdrop_dimmed()
                self.run_prep_ui.draw(self.screen, self.menu_fonts, self.meta, mouse_pos=vmouse, skin=self.player_skin_id)
            elif self.state == "CHEST_ROULETTE":
                res = self.chest_ui.update(dt, sfx=self.sfx)
                if res == "JUST_REVEALED":
                    self._apply_chest_rewards()
                self.draw_gameplay(self.screen)
                self.chest_ui.draw(self.screen, self.menu_fonts, mouse_pos=vmouse, animations_enabled=anim_on)
            elif self.state == "SHRINE_EVENT":
                self.draw_gameplay(self.screen)
                self.shrine_ui.draw(self.screen, self.menu_fonts, mouse_pos=vmouse)
            elif self.state == "STORY_CUTSCENE":
                self.update_ambient(dt)
                self.story_elapsed += dt
                self.reaction_time += dt
                self.dialogue_voice.update(self.story_elapsed, self.story_speed, self.settings)
                self.draw_story_cutscene()
            elif self.state == "PLAYING":
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                self.update_playing(dt)
                if self.state == "PLAYING":
                    self.draw_gameplay(self.screen)
            elif self.state == "UPGRADE_DRAFT":
                eff_mouse = vmouse
                if (self.draft_keyboard or self.gamepad.using_gamepad) and self.draft_choices:
                    d_rects = self.draft_ui.get_card_rects(len(self.draft_choices))
                    idx_f = max(0, min(len(d_rects) - 1, self.draft_focus_idx))
                    eff_mouse = d_rects[idx_f].center
                if self.draft_wait_release and not pygame.mouse.get_pressed()[0]:
                    self.draft_wait_release = False
                if self.draft_wait_release or pygame.time.get_ticks() < self.draft_ready:
                    eff_mouse = (-100,-100)
                self.draft_ui.update(dt, self.draft_choices, eff_mouse)
                self.draw_gameplay(self.screen)
                self.draft_ui.draw(
                    self.screen,
                    self.draft_choices,
                    self.build,
                    self.draft_title,
                    "Solte o botão de tiro e clique na carta desejada." if self.draft_wait_release else self.draft_subtitle,
                    self.draft_rerolls,
                    self.menu_fonts,
                    mouse_pos=eff_mouse,
                    max_lives=self.max_lives,
                    animations_enabled=anim_on,
                )
            elif self.state == "INVENTORY":
                self.inventory.draw(self)
            elif self.state == "PAUSED":
                self.draw_pause()
            elif self.state == "GAME_OVER":
                self.draw_gameover()
            elif self.state == "VICTORY":
                self.update_ambient(dt)
                self.draw_victory()

            # Escurecimento curto, sem congelar controles nem cobrir ataques em andamento.
            location=self.state
            if location=="STORY_MAP":
                v=self.story_menu.village
                location="map" if not v else "well" if v.expedition else "table" if v.home else "square"
            regions=("map","well","table","square")
            if previous!=location:
                fade=.16 if location in regions or (previous in regions and location=="PLAYING") else 0.
                previous=location
            if fade and anim_on:
                curtain.set_alpha(round(118*fade/.16))
                self.screen.blit(curtain,(0,0))
            fade=max(0.,fade-dt)
            self._present_frame()

    def _handle_menu_event(self, evento):
        menu = self.menu_scene
        menu.mode = self.selected_mode
        keys = menu.destinations(self._menu_save() is not None)
        action = None
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            action = next((k for k,box in self._menu_rects().items()
                           if k!="panel" and box.collidepoint(pos)),None)
            menu.focus = None
        elif evento.type == pygame.KEYDOWN:
            key = evento.key
            if key in (pygame.K_LEFT,pygame.K_RIGHT,pygame.K_UP,pygame.K_DOWN,pygame.K_TAB):
                step = -1 if key in (pygame.K_UP,pygame.K_LEFT) else 1
                if key in (pygame.K_LEFT,pygame.K_RIGHT) and not menu.page:
                    if menu.focus=="inf_map_pill":
                        action = "inf_map_next" if step==1 else "inf_map_prev"
                    else:
                        mode = menu.MODES[(menu.MODES.index(self.selected_mode)+step)%4]
                        action = "mode_"+mode.lower()
                else:
                    index = keys.index(menu.focus) if menu.focus in keys else (-1 if menu.page and step>0 else 0)
                    menu.focus = keys[(index+step)%len(keys)]
                    self.sfx.play("hover")
                    return
            elif key in (pygame.K_RETURN,pygame.K_SPACE):
                action = menu.focus if menu.focus in keys else keys[0]
            elif key==pygame.K_ESCAPE:
                action = "back" if menu.page else "extras"
            elif key==pygame.K_m:
                self.toggle_audio()
                return
            elif key==pygame.K_j:
                action = "diary"
        if not action:
            return
        self.sfx.play("click")
        if action in menu.GROUPS or action=="back":
            previous = menu.page
            menu.switch_page(None if action=="back" else action)
            if evento.type==pygame.KEYDOWN:
                menu.focus = previous if action=="back" else menu.GROUPS[action][0]
        elif action.startswith("mode_"):
            self.selected_mode = menu.mode = action[5:].upper()
            menu.focus = None
            if action=="mode_campaign" and evento.type==pygame.MOUSEBUTTONDOWN:
                self.story_menu.open(self)
        elif action.startswith("inf_map_"):
            current = self.settings.get("infinite_map_mode","rotate5")
            idx = INFINITE_MAP_MODES.index(current) if current in INFINITE_MAP_MODES else 0
            step = -1 if action=="inf_map_prev" else 1
            self.settings["infinite_map_mode"] = INFINITE_MAP_MODES[(idx+step)%len(INFINITE_MAP_MODES)]
            self.settings = save_settings(self.settings)
        elif action=="fullscreen":
            self.toggle_fullscreen()
        elif action=="diary":
            self.open_encyclopedia("MENU","DIARY")
        elif action=="run_prep":
            self.open_run_prep("MENU")
        elif action=="trophies":
            self.open_encyclopedia("MENU",tab="TROPHIES")
        elif action=="continue_save":
            menu.focus = None
            self.continue_saved_game(self._menu_save())
        elif action=="play":
            menu.focus = None
            self.start_new_game()
        elif action=="rank":
            self.state = "RANKING"
        elif action=="help":
            self.state = "HOW_TO_PLAY"
        elif action=="settings":
            self.open_settings("MENU")
        elif action=="meta_shop":
            self.open_meta_shop("MENU")
        elif action in ("skins","hero_skin"):
            self.open_skins("MENU")
        elif action=="encyclopedia":
            self.open_encyclopedia("MENU")
        elif action=="quit":
            pygame.quit()
            sys.exit()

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

    def _open_inventory(self):
        self.inventory = herbarium.Inventory(self)
        self.state = "INVENTORY"
        self.music.pause()
        self.sfx.set_dynamic_layer(None)
        self.sfx.play("click")

    def _handle_draft_event(self, evento):
        if evento.type == pygame.MOUSEMOTION:
            self.draft_keyboard = False
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_i, pygame.K_TAB):
                self._open_inventory()
                return
            if evento.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d):
                self.draft_keyboard = True
        rects = self.draft_ui.get_card_rects(len(self.draft_choices))
        rr = self.draft_ui.get_reroll_rect()
        if evento.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP) and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            target = next((i for i, rect in enumerate(rects) if rect.collidepoint(pos)), None)
            if rr.collidepoint(pos) and self.draft_rerolls > 0:
                target = "reroll"
            elif herbarium.BOOK.collidepoint(pos):
                target = "book"
            if evento.type == pygame.MOUSEBUTTONDOWN:
                self.draft_pressed = None
                now = pygame.time.get_ticks()
                if not self.draft_wait_release and now >= self.draft_ready:
                    self.draft_pressed = target
                else:
                    self.draft_ready = max(self.draft_ready, now + 180)
                return
            pressed = self.draft_pressed
            self.draft_wait_release = False
            self.draft_pressed = None
            if pressed is None or pressed != target:
                return
            if target == "book":
                self._open_inventory()
            elif target == "reroll":
                self.draft_rerolls -= 1
                self.draft_choices = self.build.roll_choices(3, rare_luck_mult=get_meta_bonuses(self.meta)["rare_luck_mult"])
                self.checkpoint()
                self.sfx.play("click")
            else:
                self._select_upgrade(target)
        elif evento.type == pygame.KEYDOWN:
            if pygame.time.get_ticks() < self.draft_ready:
                return
            if evento.key == pygame.K_1 and len(self.draft_choices) >= 1:
                self._select_upgrade(0)
            elif evento.key == pygame.K_2 and len(self.draft_choices) >= 2:
                self._select_upgrade(1)
            elif evento.key == pygame.K_3 and len(self.draft_choices) >= 3:
                self._select_upgrade(2)
            elif evento.key in (pygame.K_LEFT, pygame.K_a) and self.draft_choices:
                self.draft_focus_idx = (self.draft_focus_idx - 1) % len(self.draft_choices)
                self.sfx.play("click")
            elif evento.key in (pygame.K_RIGHT, pygame.K_d) and self.draft_choices:
                self.draft_focus_idx = (self.draft_focus_idx + 1) % len(self.draft_choices)
                self.sfx.play("click")
            elif evento.key in (pygame.K_RETURN, pygame.K_SPACE) and self.draft_choices:
                self._select_upgrade(max(0, min(len(self.draft_choices) - 1, self.draft_focus_idx)))
            elif evento.key == pygame.K_r and self.draft_rerolls > 0:
                self.draft_rerolls -= 1
                self.draft_choices = self.build.roll_choices(3, rare_luck_mult=get_meta_bonuses(self.meta)["rare_luck_mult"])
                self.checkpoint()
                self.sfx.play("click")

    def _handle_playing_event(self, evento):
        if (self.selected_mode=="CAMPAIGN" and evento.type==pygame.MOUSEBUTTONDOWN
                and evento.button==1 and match_hud.MAP.collidepoint(self.to_virtual_pos(evento.pos))):
            self._go_to_campaign_map()
            return
        if self.entrance_time is not None:
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                self.entrance_time = None
                return
            if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_SPACE,pygame.K_RETURN):
                self.entrance_time = None
                return
            if evento.type != pygame.KEYDOWN or evento.key not in (pygame.K_ESCAPE,pygame.K_p,pygame.K_m):
                return
        if evento.type == pygame.KEYDOWN:
            if self.walkway and evento.key in (pygame.K_1,pygame.K_2,pygame.K_3):
                self.walkway.interact(self,evento.key-pygame.K_1)
                return
            if evento.key in (pygame.K_i, pygame.K_TAB) and self.is_roguelike_mode():
                self._open_inventory()
            elif evento.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_x):
                if self.dash_cooldown <= .10:
                    self.dash_buffer = .10
            elif evento.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                self._trigger_jump()
            elif evento.key in (pygame.K_s, pygame.K_DOWN):
                self._trigger_drop_through()
            elif evento.key == pygame.K_f:
                self._garden_action()
            elif evento.key == pygame.K_q and self.is_roguelike_mode():
                self.selected_plant_idx = (self.selected_plant_idx + 1) % len(PLANT_ORDER)
                ptype = PLANT_ORDER[self.selected_plant_idx]
                self.sfx.play("click")
                self.floating_texts.append(
                    FloatingText(self.player_x, self.player_y - 122, f"PLANTA: {PLANT_DEFS[ptype]['name'].upper()}", PLANT_DEFS[ptype]["accent"], self.font_hud, life=0.85)
                )
            elif evento.key == pygame.K_l:
                self.settings["show_aim_line"] = not self.settings.get("show_aim_line", True)
                save_settings(self.settings)
                self.sfx.play("click")
                msg = "LINHA DE MIRA LIGADA!" if self.settings["show_aim_line"] else "LINHA DE MIRA DESLIGADA"
                self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, msg, COL_CYAN, self.font_hud))
            elif evento.key == pygame.K_t:
                self.auto_fire = not self.auto_fire
                self.sfx.play("click")
                msg = "AUTO-TIRO LIGADO!" if self.auto_fire else "AUTO-TIRO DESLIGADO"
                self.floating_texts.append(FloatingText(self.player_x, self.player_y - 122, msg, COL_GOLD, self.font_hud))
            elif evento.key in (pygame.K_ESCAPE, pygame.K_p):
                self.pause_confirm_give_up = False
                self.sfx.set_dynamic_layer(None)
                self.sfx.set_biome_ambience(None)
                self.state = "PAUSED"
                self.music.pause()
                self.sfx.play("click")
            elif evento.key == pygame.K_m:
                self.toggle_audio()
            elif evento.key == pygame.K_F3:
                self.show_hitboxes = not self.show_hitboxes
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1 and self.walkway:
                control = self.walkway.controls(self)
                if control:
                    pos = self.to_virtual_pos(evento.pos)
                    for i, button in enumerate(self.walkway.buttons(len(control[1]))):
                        if button.collidepoint(pos):
                            self.walkway.interact(self,i)
                            return
            if evento.button == 1 and match_hud.PAUSE.collidepoint(self.to_virtual_pos(evento.pos)):
                self._handle_playing_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE))
                return
            if evento.button == 1 and self.aim_line_btn_rect.collidepoint(self.to_virtual_pos(evento.pos)):
                self.settings["show_aim_line"] = not self.settings.get("show_aim_line", True)
                save_settings(self.settings)
                self.sfx.play("click")
                return
            if evento.button == 3 and self.is_roguelike_mode():
                # Botão Direito do Mouse: planta/rega/colhe o canteiro mais próximo à distância!
                self._interact_garden_bed()
            elif evento.button in (4, 5) and self.is_roguelike_mode():
                # Scroll do Mouse: alterna rapidamente a planta selecionada!
                step = 1 if evento.button == 4 else -1
                self.selected_plant_idx = (self.selected_plant_idx + step) % len(PLANT_ORDER)
                ptype = PLANT_ORDER[self.selected_plant_idx]
                self.sfx.play("click")
                self.floating_texts.append(
                    FloatingText(self.player_x, self.player_y - 122, f"PLANTA: {PLANT_DEFS[ptype]['name'].upper()}", PLANT_DEFS[ptype]["accent"], self.font_hud, life=0.85)
                )
        elif evento.type == pygame.MOUSEWHEEL and self.is_roguelike_mode():
            if evento.y != 0:
                step = 1 if evento.y > 0 else -1
                self.selected_plant_idx = (self.selected_plant_idx + step) % len(PLANT_ORDER)
                ptype = PLANT_ORDER[self.selected_plant_idx]
                self.sfx.play("click")
                self.floating_texts.append(
                    FloatingText(self.player_x, self.player_y - 122, f"PLANTA: {PLANT_DEFS[ptype]['name'].upper()}", PLANT_DEFS[ptype]["accent"], self.font_hud, life=0.85)
                )
        elif evento.type == pygame.KEYUP:
            if evento.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP) and self.player_vy < -180.0:
                self.player_vy *= 0.52
                self.takeoff *= .52

    def _nick_setup_rects(self):
        panel = pygame.Rect(self.WIDTH // 2 - 260, self.HEIGHT // 2 - 140, 520, 280)
        return {
            "panel": panel,
            "input": pygame.Rect(panel.left + 44, panel.top + 118, panel.width - 88, 46),
            "confirm": pygame.Rect(panel.centerx - 130, panel.bottom - 68, 260, 44),
        }

    def draw_nick_setup(self):
        self._draw_menu_backdrop_dimmed()
        r = self._nick_setup_rects()
        mouse = self.get_virtual_mouse()
        draw_wooden_panel(self.screen, r["panel"], bg_alpha=248, border_color=COL_GOLD)
        draw_text_outlined(self.screen, "BEM-VINDO À HORTA!", self.font_title, COL_GOLD, (r["panel"].centerx, r["panel"].top + 38), center=True)
        draw_text_outlined(self.screen, "Escolha seu Nickname (você pode mudar depois em Configurações)", self.font_small, COL_CREAM, (r["panel"].centerx, r["panel"].top + 78), center=True, offset=1)
        pygame.draw.rect(self.screen, (22, 16, 18), r["input"], border_radius=6)
        pygame.draw.rect(self.screen, COL_GOLD, r["input"], 2, border_radius=6)
        caret = "|" if (pygame.time.get_ticks() // 450) % 2 == 0 else ""
        disp = (self.nick_setup_draft + caret) if self.nick_setup_draft else "Digite seu nickname..." + caret
        draw_text_outlined(self.screen, disp, self.font_h2, COL_WHITE if self.nick_setup_draft else COL_MUTED, r["input"].center, center=True, offset=1)
        draw_pixel_button(self.screen, r["confirm"], "CONFIRMAR  [ENTER]", self.font_btn, hovered=r["confirm"].collidepoint(mouse), style="green")

    def _confirm_nick_setup(self):
        chosen = self.nick_setup_draft.strip()[:16] or "Jogador"
        self.player_name = chosen
        self.settings["player_name"] = chosen
        self.settings = save_settings(self.settings)
        if not self._check_master_unlock_nickname(chosen):
            self.sfx.play("level_up")
        self.state = "MENU"

    def _handle_nick_setup_event(self, evento):
        r = self._nick_setup_rects()
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_RETURN:
                self._confirm_nick_setup()
            elif evento.key == pygame.K_BACKSPACE:
                if (evento.mod & pygame.KMOD_CTRL) or (pygame.key.get_mods() & pygame.KMOD_CTRL):
                    self.nick_setup_draft = ""
                else:
                    self.nick_setup_draft = self.nick_setup_draft[:-1]
            elif evento.key == pygame.K_DELETE:
                self.nick_setup_draft = ""
            elif (
                (evento.key == pygame.K_v and ((evento.mod & pygame.KMOD_CTRL) or (pygame.key.get_mods() & pygame.KMOD_CTRL)))
                or evento.unicode == "\x16"
            ):
                pasted = "".join(c for c in get_clipboard_text().strip() if c.isprintable())
                if pasted:
                    if len(self.nick_setup_draft) + len(pasted) > 16 and len(pasted) >= 4:
                        self.nick_setup_draft = pasted[:16]
                    else:
                        self.nick_setup_draft = (self.nick_setup_draft + pasted)[:16]
            elif evento.unicode and evento.unicode.isprintable() and len(self.nick_setup_draft) < 16:
                self.nick_setup_draft += evento.unicode
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if r["confirm"].collidepoint(self.to_virtual_pos(evento.pos)):
                self._confirm_nick_setup()

    def _handle_settings_event(self, evento):
        if evento.type == pygame.KEYDOWN:
            if self.settings_ui.handle_key(evento, self.settings_draft):
                return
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
        if action == "crosshair" and sid:
            self.settings["crosshair_style"] = sid
            self.settings = save_settings(self.settings)
        elif action == "unlock" and sid:
            ok, msg = unlock_skin(self.meta, sid)
            if ok:
                easter_new = check_and_unlock_easter_egg_skin(self.meta, len(ACHIEVEMENT_DEFS))
                self.meta = save_meta_progress(self.meta)
                info = self.apply_player_skin(sid, persist=True)
                self.skins_ui.equipped_id = info["id"]
                if easter_new:
                    self.sfx.play("jackpot")
                    self.skins_ui.set_feedback("EASTER EGG [0x00] ENTITY DESBLOQUEADO!", (72, 255, 118), 4.0)
                else:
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

    def _close_chest_roulette(self):
        if not self.chest_ui.applied:
            self._apply_chest_rewards()
        cb = self.chest_ui.after_callback
        self.chest_ui.after_callback = None
        self.state = "PLAYING"
        self.sfx.play("click")
        if cb:
            cb()
        if self.campaign_phase == "EXIT" and self.selected_mode == "CAMPAIGN":
            self.story_menu.unlock_world(self)
        self.checkpoint()

    def _handle_chest_event(self, evento):
        res = self.chest_ui.handle_event(evento, self.to_virtual_pos)
        if res == "JUST_REVEALED":
            self._apply_chest_rewards()
        elif res == "CLOSE":
            self._close_chest_roulette()

    def _handle_encyclopedia_event(self, evento):
        res = self.encyclopedia_ui.handle_event(evento, self.to_virtual_pos, sfx=self.sfx)
        if res == "CLOSE":
            self.state = self.encyclopedia_return_state
        elif res in ("zero", "melon") and self.encyclopedia_return_state != "PAUSED":
            self.enter_challenge(res)

    def _handle_run_prep_event(self, evento):
        res = self.run_prep_ui.handle_event(evento, self.to_virtual_pos, self.meta, sfx=self.sfx)
        if res == "CHANGED":
            self.meta = save_meta_progress(self.meta)
        elif res == "CLOSE":
            self.meta = save_meta_progress(self.meta)
            self.state = self.run_prep_return_state

    def _handle_story_event(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
            skip = evento.key == pygame.K_ESCAPE
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            panel, _ = self._story_btn_rect()
            if not panel.collidepoint(pos):
                return
            skip = self._skip_rect(panel).collidepoint(pos)
        else:
            return
        if not skip and self._visible_letters() < self.story_length:
            self.dialogue_voice.stop()
            self.dialogue_voice.index = self.story_length
            self.story_elapsed = self.story_length / self.story_speed + .01
            return
        self.sfx.play("click")
        if skip or self.scene_line + 1 == len(SCENES[self.scene_key]):
            self._finish_scene(skip=skip)
        else:
            self.scene_line += 1
            self._show_line()

    def _handle_pause_event(self, evento):
        if self.pause_confirm_menu:
            cr = self._pause_confirm_menu_rects()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self.pause_confirm_menu = False
                    self.sfx.play("click")
                elif evento.key == pygame.K_RETURN:
                    self.pause_confirm_menu = False
                    self.sfx.play("click")
                    self._go_to_menu()
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos = self.to_virtual_pos(evento.pos)
                if cr["yes"].collidepoint(pos):
                    self.pause_confirm_menu = False
                    self.sfx.play("click")
                    self._go_to_menu()
                elif cr["no"].collidepoint(pos) or not cr["box"].collidepoint(pos):
                    self.pause_confirm_menu = False
                    self.sfx.play("click")
            return

        r = self._pause_rects()
        if self.is_roguelike_mode() and (
            (evento.type == pygame.KEYDOWN and evento.key in (pygame.K_i, pygame.K_TAB)) or
            (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and r["book"].collidepoint(self.to_virtual_pos(evento.pos)))
        ):
            self._open_inventory()
            return
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_ESCAPE, pygame.K_p):
                self.pause_confirm_give_up = False
                self.pause_confirm_menu = False
                self.state = "PLAYING"
                self._sync_campaign_music()
                self.sfx.play("click")
            elif evento.key == pygame.K_m:
                self.toggle_audio()
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = self.to_virtual_pos(evento.pos)
            if r["give_up"].collidepoint(pos):
                if not self.pause_confirm_give_up:
                    self.pause_confirm_give_up = True
                    self.pause_feedback = "Clique em CONFIRMAR? para encerrar e ganhar seus Espólios!"
                    self.pause_feedback_timer = 4.0
                    self.sfx.play("click")
                else:
                    self.pause_confirm_give_up = False
                    self.trigger_game_over(gave_up=True)
                return
            self.pause_confirm_give_up = False
            if r["resume"].collidepoint(pos):
                self.state = "PLAYING"
                self._sync_campaign_music()
                self.sfx.play("click")
            elif r["save"].collidepoint(pos):
                self.save_current_game()
            elif r["restart"].collidepoint(pos):
                self.sfx.play("click")
                self.start_new_game()
            elif r["encyclopedia"].collidepoint(pos):
                self.sfx.play("click")
                self.open_encyclopedia("PAUSED")
            elif r["settings"].collidepoint(pos):
                self.sfx.play("click")
                self.open_settings("PAUSED")
            elif r["fullscreen"].collidepoint(pos):
                self.sfx.play("click")
                self.toggle_fullscreen()
            elif self.selected_mode=="CAMPAIGN" and r["map"].collidepoint(pos):
                self._go_to_campaign_map()
            elif r["menu"].collidepoint(pos):
                self.pause_confirm_menu = True
                self.sfx.play("click")

    def _handle_gameover_event(self, evento):
        if self.after_training:
            if self.after_training.event(self,evento):
                self.after_training=None
            return
        if not self.last_run_gave_up and self.meta.get("last_danger") and (
                (evento.type==pygame.KEYDOWN and evento.key==pygame.K_k) or
                (evento.type==pygame.MOUSEBUTTONDOWN and evento.button==1 and
                 k7_training.AFTER.collidepoint(self.to_virtual_pos(evento.pos)))):
            self.after_training=k7_training.Training(self)
            return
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
        if self.selected_mode=="CAMPAIGN" and self.meta["campaign_clear"] and (
                (evento.type==pygame.KEYDOWN and evento.key==pygame.K_9)
                or (evento.type==pygame.MOUSEBUTTONDOWN and evento.button==1 and
                    self._victory_rects()["extras"].collidepoint(self.to_virtual_pos(evento.pos)))):
            from continuations import focus
            self.story_menu.open(self)
            self.story_menu.extra=focus(self.meta)
            return
        if self._diary_shortcut(evento):
            self.open_encyclopedia("VICTORY", "DIARY")
            return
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
    if "--check-village" in sys.argv:
        # Teste de empacotamento isolado do perfil local.
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            os.chdir(folder)
            try:
                os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
                pygame.mouse.set_cursor=lambda *args: None
                game=AtaqueAHortaGame()
                game.story_menu.open(game)
                game.story_menu.event(game,pygame.event.Event(pygame.KEYDOWN,key=pygame.K_v))
                assert game.story_menu.village
                for i in range(4):
                    game.story_menu.village.select(i)
                    game.story_menu.update(game,12)
                    game.story_menu.draw(game)
                game.story_menu.event(game,pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE))
                game._init_run_state(show_story=False)
                game.state="PLAYING"
                game._start_campaign_wave(2,False)
                game._spawn_minion()
                game.draw_gameplay(game.screen)
                game._enter_walkway("wave")
                game._place_walker(game.walkway.section+60)
                assert game.walkway.interact(game)
                game.draw_gameplay(game.screen)
            finally:
                pygame.quit()
                os.chdir(get_app_dir())
    else:
        game = AtaqueAHortaGame()
        game.run()
