import math
import random
import pygame

from pixel_art import (
    COL_CYAN,
    COL_GOLD,
    COL_GREEN_LIGHT,
    COL_OUTLINE,
    COL_PURPLE,
    COL_RED_LIGHT,
    COL_WHITE,
    _render_pixel_grid,
    draw_text_outlined,
)


PLANT_ORDER = ("sunflower", "cactus", "carnivore", "mushroom", "graft")

PLANT_DEFS = {
    "graft": {
        "name": "Girassol × Pimenta",
        "short": "Sol-brasa",
        "accent": COL_RED_LIGHT,
        "desc": "Colha luz cedo ou espere uma faixa de fogo.",
        "particles": [COL_RED_LIGHT, COL_GOLD, COL_WHITE],
    },
    "sunflower": {
        "name": "Girassol Solar",
        "short": "Girassol",
        "accent": COL_GOLD,
        "desc": "Gera XP e recarrega o Super!",
        "particles": [COL_GOLD, COL_WHITE, COL_GREEN_LIGHT],
    },
    "cactus": {
        "name": "Cacto Sentinela",
        "short": "Cacto",
        "accent": COL_GREEN_LIGHT,
        "desc": "Dispara espinhos nos inimigos!",
        "particles": [COL_GREEN_LIGHT, COL_GOLD, COL_WHITE],
    },
    "carnivore": {
        "name": "Planta Carnívora",
        "short": "Carnívora",
        "accent": COL_PURPLE,
        "desc": "Engole tiros e morde pragas!",
        "particles": [COL_PURPLE, COL_RED_LIGHT, COL_GREEN_LIGHT],
    },
    "mushroom": {
        "name": "Cogumelo Trampolim",
        "short": "Cogumelo",
        "accent": COL_RED_LIGHT,
        "desc": "Super-pulo com onda de choque!",
        "particles": [COL_RED_LIGHT, COL_WHITE, COL_GOLD],
    },
}


def _make_bed_sprite(scale=3):
    grid = [
        "OOOOOOOOOOOOOOOOOOOOOO",
        "OWWWWWWWWWWWWWWWWWWWWO",
        "OWDDDDDDDDDDDDDDDDDDWO",
        "OWDSDDSDDSDDSDDSDDSDWO",
        "OWDDDDDDDDDDDDDDDDDDWO",
        "OOOOOOOOOOOOOOOOOOOOOO",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "W": (146, 84, 42),
            "D": (86, 50, 28),
            "S": (118, 72, 42),
        },
        scale=scale,
    )


def _make_seed_sprite(scale=3):
    grid = [
        "....OO....",
        "...OGGO...",
        "..OGWWGO..",
        ".OGGGGGGO.",
        ".OGGYYGGO.",
        ".OGGYYGGO.",
        "..OGGGGO..",
        "...OGGO...",
        "....OO....",
    ]
    return _render_pixel_grid(
        grid,
        {"O": COL_OUTLINE, "G": COL_GREEN_LIGHT, "W": COL_WHITE, "Y": COL_GOLD},
        scale=scale,
    )


def _make_water_sprite(scale=3):
    grid = [
        "....OO....",
        "...OCCO...",
        "...OCCO...",
        "..OCWWCO..",
        ".OCWCCCCO.",
        ".OCWCCCCO.",
        ".OCCCCCCCO"[0:10],
        "..OCCCCO..",
        "...OOOO...",
    ]
    return _render_pixel_grid(
        grid,
        {"O": COL_OUTLINE, "C": COL_CYAN, "W": COL_WHITE},
        scale=scale,
    )


def _make_spine_sprite(scale=3):
    grid = [
        "..OO..",
        ".OYYO.",
        ".OGGO.",
        "OGWWGO",
        "OGGGGO",
        ".OGGO.",
        "..OO..",
    ]
    return _render_pixel_grid(
        grid,
        {"O": COL_OUTLINE, "Y": COL_GOLD, "G": COL_GREEN_LIGHT, "W": COL_WHITE},
        scale=scale,
    )


def _make_sprout_sprite(accent, scale=3):
    grid = [
        "..........",
        "..OO..OO..",
        ".OGGOOGGO.",
        ".OGWGGWGO.",
        "..OOGGOO..",
        "....OG....",
        "....OG....",
        "...OOOO...",
    ]
    return _render_pixel_grid(
        grid,
        {"O": COL_OUTLINE, "G": COL_GREEN_LIGHT, "W": accent},
        scale=scale,
    )


def _make_sunflower_stage(stage, scale=3, graft=False):
    if stage == 0:
        return _make_sprout_sprite(COL_RED_LIGHT if graft else COL_GOLD, scale)
    if stage == 1:
        grid = [
            "...OOOO...",
            "..OYYYYO..",
            ".OYBBBBYO.",
            ".OYBWWBYO.",
            "..OYYYYO..",
            "....OG....",
            "..OOGGOO..",
            "...OGGO...",
            "....OG....",
            "...OOOO...",
        ]
    else:
        grid = [
            "..OO..OO..",
            ".OYYYYYYO.",
            "OYYBBBBYYO",
            "OYBBWWBBYO",
            "OYBBBBBBYO",
            "OYYBBBBYYO",
            ".OYYYYYYO.",
            "..OOOGOO..",
            ".OGGOGGGO.",
            "..OOOGOO..",
            "....OG....",
            "...OOOO...",
        ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_RED_LIGHT if graft else COL_GOLD,
            "B": COL_GOLD if graft else (146, 78, 28),
            "W": (255, 246, 178),
            "G": COL_GREEN_LIGHT,
        },
        scale=scale,
    )


def _make_cactus_stage(stage, scale=3):
    if stage == 0:
        return _make_sprout_sprite((168, 244, 118), scale)
    if stage == 1:
        grid = [
            "....OO....",
            "...OGGO...",
            ".OOGWGO...",
            "OGGOGGO...",
            ".OOOGGOO..",
            "...OGGOGGO",
            "...OGGOOO.",
            "...OGGO...",
            "...OOOO...",
        ]
    else:
        grid = [
            "...OOOO...",
            "..OGWWGO..",
            "OOOGGGGOOO",
            "OGGOGGOGGO",
            "OGGOGGOGGO",
            ".OOOGGOOO.",
            "...OGGO...",
            "..OGYYGO..",
            "...OGGO...",
            "...OOOO...",
        ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "G": (68, 178, 62),
            "W": (146, 236, 112),
            "Y": COL_GOLD,
        },
        scale=scale,
    )


def _make_carnivore_stage(stage, scale=3):
    if stage == 0:
        return _make_sprout_sprite(COL_PURPLE, scale)
    if stage == 1:
        grid = [
            "..OOOOOO..",
            ".OPRRRRPO.",
            "OPWWWWWWPO",
            ".OPRRRRPO.",
            "..OOGGOO..",
            "....OG....",
            "..OOGGOO..",
            "...OGGO...",
            "....OO....",
        ]
    else:
        grid = [
            ".OOOOOOOO.",
            "OPPRRRRPP0".replace("0", "O"),
            "ORWWWWWWRO",
            "ORRRRRRRRO",
            "ORWWWWWWRO",
            ".OPPPPPPO.",
            "..OOGGOO..",
            ".OGGOGGGO.",
            "....OG....",
            "...OOOO...",
        ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "P": COL_PURPLE,
            "R": (224, 52, 82),
            "W": COL_WHITE,
            "G": (78, 186, 68),
        },
        scale=scale,
    )


def _make_mushroom_stage(stage, scale=3):
    if stage == 0:
        return _make_sprout_sprite(COL_RED_LIGHT, scale)
    if stage == 1:
        grid = [
            "..OOOOOO..",
            ".ORRWWRRO.",
            "ORRRRRRRRO",
            ".OOOOOOOO.",
            "...OCCO...",
            "...OCCO...",
            "...OOOO...",
        ]
    else:
        grid = [
            "..OOOOOOOO..",
            ".ORRWWWRRWO.",
            "ORWWRRRRRWRO",
            "ORRRRRRRRRRO",
            ".OOOOOOOOOO.",
            "...OCCCCO...",
            "...OCWWCO...",
            "...OCCCCO...",
            "...OOOOOO...",
        ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "R": (226, 56, 62),
            "W": (255, 244, 224),
            "C": (236, 224, 198),
        },
        scale=scale,
    )


def load_garden_sprites():
    plants = {
        "graft": [_make_sunflower_stage(s, 3, True) for s in range(3)],
        "sunflower": [_make_sunflower_stage(s, 3) for s in range(3)],
        "cactus": [_make_cactus_stage(s, 3) for s in range(3)],
        "carnivore": [_make_carnivore_stage(s, 3) for s in range(3)],
        "mushroom": [_make_mushroom_stage(s, 3) for s in range(3)],
    }
    hud_icons = {pid: pygame.transform.scale(plants[pid][2], (24, 24)) for pid in PLANT_ORDER}
    return {
        "bed": _make_bed_sprite(scale=3),
        "seed": _make_seed_sprite(scale=3),
        "water": _make_water_sprite(scale=3),
        "spine": _make_spine_sprite(scale=3),
        "plants": plants,
        "hud_icons": hud_icons,
    }


class GardenDrop:
    """Semente de Cultivo ou Gota de Água derrubada por inimigos na arena."""

    def __init__(self, kind, x, y):
        self.kind = kind  # "seed" | "water"
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-2.0, 2.0)
        self.vy = random.uniform(-3.8, -1.8)
        self.age = 0.0

    def update(self, dt, ground_y, width, platforms=None):
        self.age += dt
        step = dt * 60.0
        prev_y = self.y
        self.x += self.vx * step
        self.x = max(50.0, min(float(width - 50), self.x))
        self.y += self.vy * step
        self.vy = min(3.8, self.vy + 0.16 * step)
        self.vx *= 0.96

        if platforms:
            for plat in platforms:
                if plat.rect.left - 8 <= self.x <= plat.rect.right + 8:
                    if self.vy >= 0 and prev_y <= plat.rect.top - 2 and self.y >= plat.rect.top - 10:
                        self.y = float(plat.rect.top - 10)
                        self.vy = 0.0
                        self.vx *= 0.85
                        return
                    if plat.rect.top <= self.y <= plat.rect.bottom:
                        self.y = float(plat.rect.top - 10)
                        self.vy = 0.0
                        self.vx *= 0.85
                        return

        if self.y > ground_y - 10:
            self.y = float(ground_y - 10)
            self.vy = 0.0
            self.vx *= 0.85


class CactusSpine:
    """Espinho disparado automaticamente pelo Cacto Sentinela."""

    def __init__(self, x, y, vx, vy, damage=12):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.damage = int(damage)
        self.age = 0.0
        self.angle = -math.degrees(math.atan2(vy, vx)) - 90.0

    def update(self, dt):
        self.age += dt
        step = dt * 60.0
        self.x += self.vx * step
        self.y += self.vy * step

    def get_rect(self, sprite):
        return sprite.get_rect(center=(int(self.x), int(self.y)))


class GardenBed:
    """Canteiro fértil da arena onde o jogador planta, rega e colhe aliados vivos."""

    def __init__(self, x, y, index=0):
        self.x = float(x)
        self.y = float(y)
        self.index = index
        self.plant_type = None
        self.growth = 0.0
        self.action_timer = 0.0
        self.bounce_cd = 0.0
        self.chomp_anim = 0.0
        self.flame = 0.
        self.pulse_phase = random.uniform(0.0, math.tau)

    @property
    def stage(self):
        if self.plant_type is None:
            return -1
        if self.growth >= 100.0:
            return 2
        if self.growth >= 40.0:
            return 1
        return 0

    @property
    def is_mature(self):
        return self.plant_type is not None and self.growth >= 100.0

    def plant(self, plant_type):
        if plant_type not in PLANT_DEFS:
            return False
        self.plant_type = plant_type
        self.growth = 0.0
        self.action_timer = 1.1
        self.bounce_cd = 0.0
        self.chomp_anim = 0.0
        return True

    def water(self, amount=35.0):
        if self.plant_type is None or self.is_mature:
            return False, False
        old_stage = self.stage
        self.growth = min(100.0, self.growth + float(amount))
        new_stage = self.stage
        return new_stage > old_stage, self.is_mature

    def pick_light(self):
        if self.plant_type!="graft" or self.stage!=1:
            return 0
        charge=int(self.growth*.4)
        self.plant_type=None
        self.growth=0.
        return charge

    def harvest(self):
        if not self.is_mature:
            return None
        ptype = self.plant_type
        self.plant_type = None
        self.growth = 0.0
        self.action_timer = 0.0
        self.bounce_cd = 0.0
        self.chomp_anim = 0.0
        return ptype

    def update(self, dt, growth_mult=1.0):
        self.flame=max(0.,self.flame-dt)
        self.pulse_phase += dt * 4.5
        if self.bounce_cd > 0:
            self.bounce_cd = max(0.0, self.bounce_cd - dt)
        if self.chomp_anim > 0:
            self.chomp_anim = max(0.0, self.chomp_anim - dt)
        if self.plant_type is None:
            return
        if self.growth < 100.0:
            self.growth = min(100.0, self.growth + 4.8 * growth_mult * dt)
        if self.action_timer > 0:
            self.action_timer = max(0.0, self.action_timer - dt)

    def draw(self, surface, sprites, font_small, t_now, prompt_text=None, prompt_col=COL_GOLD, animations_enabled=True):
        if self.flame:
            for dx in range(-360,361,18):
                h=int((34+14*math.sin(dx+t_now*14))*self.flame/.5)
                x,y=int(self.x+dx),int(self.y-24)
                pygame.draw.polygon(surface,COL_RED_LIGHT,[(x-10,y),(x+4,y-h),(x+10,y)])
                pygame.draw.polygon(surface,COL_GOLD,[(x-7,y),(x,y-h//2),(x+7,y)])
        bed_spr = sprites["bed"]
        bed_rect = bed_spr.get_rect(midbottom=(int(self.x), int(self.y)))
        surface.blit(bed_spr, bed_rect)

        top_y = bed_rect.top + 3
        if self.plant_type is not None:
            st = max(0, self.stage)
            p_spr = sprites["plants"][self.plant_type][st]
            accent = PLANT_DEFS[self.plant_type]["accent"]

            if self.is_mature:
                rad = int(24 + (math.sin(t_now * 6.5 + self.pulse_phase) * 4 if animations_enabled else 0))
                aura = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(aura, (*COL_GOLD, 64), (rad + 4, rad + 4), rad)
                pygame.draw.circle(aura, (*accent, 195), (rad + 4, rad + 4), rad, 2)
                surface.blit(aura, (int(self.x - rad - 4), int(top_y - 16 - rad - 4)))

            bob_y = int(math.sin(t_now * 4.2 + self.pulse_phase) * 2.0) if animations_enabled else 0
            if self.chomp_anim > 0:
                bob_y -= 4
            p_rect = p_spr.get_rect(midbottom=(int(self.x), int(top_y + bob_y)))
            surface.blit(p_spr, p_rect)

            if not self.is_mature:
                bw = 48
                bx = int(self.x - bw // 2)
                by = bed_rect.bottom + 3
                pygame.draw.rect(surface, COL_OUTLINE, (bx - 1, by - 1, bw + 2, 6))
                pygame.draw.rect(surface, (28, 22, 18), (bx, by, bw, 4))
                pygame.draw.rect(surface, accent, (bx, by, int(bw * (self.growth / 100.0)), 4))
            else:
                draw_text_outlined(
                    surface,
                    "MADURA!",
                    font_small,
                    COL_GOLD,
                    (int(self.x), p_rect.top - 10),
                    center=True,
                    offset=1,
                )

        if prompt_text:
            py = (bed_rect.top - 48) if self.plant_type is not None else (bed_rect.top - 18)
            draw_text_outlined(surface, prompt_text, font_small, prompt_col, (int(self.x), py), center=True, offset=1)


def make_garden_beds(world_w, ground_y, platforms):
    """Posiciona 3 Canteiros Férteis em superfícies planas seguras da arena."""
    xs = (
        int(round(384 * world_w / 1536.0)),
        int(round(734 * world_w / 1536.0)),
        int(round(1040 * world_w / 1536.0)),
    )
    beds = []
    for idx, bx in enumerate(xs):
        by = float(ground_y)
        for plat in platforms:
            if plat.rect.left + 20 <= bx <= plat.rect.right - 20:
                if plat.rect.top < by:
                    by = float(plat.rect.top)
        beds.append(GardenBed(bx, by, index=idx))
    return beds
