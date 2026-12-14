"""Animações de combate. As poses não alteram as caixas de colisão."""
import math
import pygame

from bosses import _make_white_flash
from shrine_ui import _make_merchant_portrait
from pixel_art import COL_GOLD, COL_OUTLINE, draw_text_outlined


def merchant_config():
    frames = []
    for i in range(2):
        frame = pygame.Surface((176, 160), pygame.SRCALPHA)
        for side in (-1, 1):
            for strand in range(5):
                pygame.draw.line(frame, (220, 151 + 16 * strand, 55),
                                 (88 + side * 40, 108),
                                 (88 + side * (75 + strand * 3), 78 + strand * 8 + i * 12), 5)
            pygame.draw.line(frame, COL_OUTLINE, (88, 109), (88 + side * 70, 95 + i * 10), 26)
            pygame.draw.line(frame, (104, 56, 145), (88, 109), (88 + side * 68, 95 + i * 10), 16)
        frame.blit(_make_merchant_portrait(8), (24, 4 + i * 4))
        for x, y in ((60, 20), (98, 12), (122, 30)):
            pygame.draw.rect(frame, (159, 65, 56), (x, y, 11, 8))
        for x in range(51, 126, 9):
            pygame.draw.line(frame, (231, 175, 67), (x, 124), (x + i * 6, 146 + x % 12), 5)
        frames.append(frame)
    coin = pygame.Surface((32, 32), pygame.SRCALPHA)
    for radius, color in ((16, COL_OUTLINE), (13, COL_GOLD), (10, (208, 117, 27))):
        pygame.draw.circle(coin, color, (16, 16), radius)
    pygame.draw.rect(coin, COL_GOLD, (13, 8, 6, 16))
    return dict(id="trapo", name="SEU TRAPO", map_name="Santuário à noite", hp=780,
                speed=165, attack_interval=1.05, reward=2600, pattern="trapo",
                accent=COL_GOLD, frames=frames, flash_frames=[_make_white_flash(f) for f in frames],
                proj_sprite=coin, proj_kind="carrot", voice="Seu Trapo!",
                boss_quote="Tudo na horta tem um preço… e o seu acabou de vencer!")


def draw_pose(world, sprite, rect, pattern, t, attack, recoil, rage, accent):
    # Antecipação nos 320 ms finais e recuo no disparo.
    charge = max(0, 1 - attack / .32)
    kick = max(0, (recoil - .07) / .09)
    beat = math.sin(t * 5)
    force = charge - kick
    squash = .07 * force
    angle = 0
    x, y = rect.center
    r = rect.width // 2
    if pattern == "carrot":
        squash *= 1.45
        for side in (-1, 1):
            for n in range(3):
                px = x + side * (r + 6 + n * 7)
                py = y + 12 - int(26 * charge) + 8 * n
                pygame.draw.line(world, accent, (px, py), (px, py + 6 + int(charge * 18)), 4)
    elif pattern == "broccoli":
        angle = beat * 3
        for n in range(8):
            a = n * math.pi / 4 + t
            pos = (x + int((r + 18 - charge * 16) * math.cos(a)), y + int(48 * math.sin(a)))
            pygame.draw.circle(world, (185, 239, 92), pos, 3 + int(4 * charge))
    elif pattern == "onion":
        angle = 7 * beat + 7 * force
        for side in (-1, 1):
            for n in range(3):
                f = (t * 1.6 + n / 3) % 1
                px, py = x + side * int(r * .48 + 44 * f), y + int(74 * f * f)
                pygame.draw.line(world, (114, 219, 255), (px, py), (px, py + 8), 5)
    elif pattern == "pepper":
        angle = -10 * force
        for side in (-1, 1):
            for n in range(4):
                px = x + side * (r - 16 + 8 * n)
                h = int(20 + 36 * charge + 13 * math.sin(t * 16 + n))
                pygame.draw.polygon(world, (255, 95 + 33 * n, 38),
                                    [(px - 8, y + 22), (px + 8, y + 22), (px, y - h)])
    elif pattern == "potato":
        squash *= 1.8
        angle = 11 * math.sin(t * 3) + kick * 25
        for n in range(6):
            px = x + (1 if n % 2 else -1) * (r + 5 + n * 3)
            py = rect.bottom - int(62 * ((t + n * .17) % 1)) - int(32 * charge)
            pygame.draw.rect(world, (189, 135, 85), (px, py, 9, 8))
    else:
        angle = beat * 5
        for n in range(6):
            a = n * math.pi / 3 + t * 1.7
            px = x + int((r + 24 - 14 * charge) * math.cos(a))
            py = y + int((rect.height / 2 + 12) * math.sin(a))
            if pattern == "trapo":
                pygame.draw.ellipse(world, COL_GOLD, (px, py, 6 + int(abs(beat) * 8), 16))
            else:
                pygame.draw.polygon(world, (212, 148, 255),
                                    [(px, py-11), (px+6, py), (px, py+11), (px-6, py)])
    if rage:
        angle *= 1.35
    pose = pygame.transform.scale(sprite, (int(rect.w * (1 + squash)), int(rect.h * (1 - squash))))
    if abs(angle) >= 1:
        pose = pygame.transform.rotate(pose, int(angle))
    world.blit(pose, pose.get_rect(center=rect.center))


class Register:
    """Uma compra por ciclo. Acertar a caixa durante a contagem cancela a compra."""
    offers = ("ESCUDO", "VELOCIDADE", "CURA")

    def __init__(self):
        self.cooldown = 2.5
        self.remaining = 0
        self.index = -1
        self.buff = 0
        self.rect = pygame.Rect(0, 0, 76, 56)

    def update(self, game, dt):
        if game._is_boss_enraged():
            self.remaining = self.buff = 0
            return
        self.buff = max(0, self.buff - dt)
        self.cooldown -= dt
        if self.cooldown <= 0:
            self.index = (self.index + 1) % 3
            self.cooldown = 7
            self.remaining = 2.4
            self.rect.center = (int(game.boss_x), int(game.boss_y_base + 134))
        if self.remaining > 0:
            self.remaining = max(0, self.remaining - dt)
            if not self.remaining:
                if self.index == 2:
                    game.boss_hp = min(game.boss_max_hp, game.boss_hp + int(game.boss_max_hp * .06))
                else:
                    self.buff = 3

    def draw(self, world, font, boss):
        if self.remaining:
            box = self.rect
            pygame.draw.rect(world, COL_OUTLINE, box)
            pygame.draw.rect(world, (158, 70, 54), box.inflate(-6, -6))
            pygame.draw.rect(world, COL_GOLD, (box.x+5, box.y+5, int(66*self.remaining/2.4), 6))
            for i in range(5):
                pygame.draw.rect(world, (255, 235, 179), (box.x+9+i*13, box.y+17, 7, 7))
            pygame.draw.rect(world, COL_OUTLINE, (box.x+6, box.y+30, 64, 20))
            draw_text_outlined(world, "ACERTE!", font, COL_GOLD, (box.centerx, box.y+40), center=True)
            draw_text_outlined(world, self.offers[self.index], font, COL_GOLD, (box.centerx, box.bottom + 13), center=True)
        elif self.buff:
            draw_text_outlined(world, self.offers[self.index], font, COL_GOLD, boss.midbottom, center=True)



def draw_emblem(surface, who, x, y, accent):
    from pixel_art import _render_pixel_grid
    colors = {"X": COL_OUTLINE, "A": accent, "W": (255, 237, 196), "G": (116, 196, 81),
              "R": (186, 57, 78), "S": (236, 158, 101), "H": (200, 183, 182)}
    if "VÓ ZU" in who:
        grid = [
            ".....XXXX.....", "....XHWWX.....", "...XXHHHHXX...", "..XWWWWWWWHX..",
            ".XWWWWHHHHWHX.", ".XHHHSSSSHHHX.", ".XHXXXXXXXXHX.", ".XSXWXSSXWXSX.",
            ".XSSXXSSXXSSX.", "..XSSSXXSSSX..", "...XXSSSSXX...", "..XRWXXXXWRX..",
            ".XRRRWWWWRRRX.", ".XXXXXXXXXXXX.",
        ]
    elif who == "CONDESSA BETERRABA":
        grid = [
            "..GG..GG..", "...GGGG...", ".XWWWWWWX.", "XRRRRRRRRX", "XRXXRRXXRX",
            "XRWXRRWXRX", ".XRRWWRRX.", "..XRRRRX..", ".WWXXXXWW.", "XRRRWWRRRX",
        ]
    elif who == "RÁDIO COCORICÓ":
        grid = ["..R.R...", ".RRRRR..", ".WWWWW..", ".WWWXW..", ".WWWWWSS",
                ".WWWWWR.", "XAAAXXX.", "XAXAXWX.", "XXXXXXX."]
    else:
        grid = [".......GGG", "GGG...GGGG", ".GGGG.GG..", "...GGG....", "....G.....",
                "....G.....", "...XXX....", "..XWAAX...", "..XAAAX...", "...XXX...."]
    image = _render_pixel_grid(grid, colors, 8)
    surface.blit(image, image.get_rect(center=(x, y)))


def draw_defeat(world, cfg, center, progress):
    """Os legumes se rendem. O mercador perde a palha e deixa cair o chapéu."""
    x, y = center
    frame = cfg["frames"][0]
    if cfg["id"] == "trapo":
        for n in range(40):
            angle = n * 2.4
            px = x + int(math.cos(angle) * (40 + 160 * progress))
            py = y + int(math.sin(angle) * 60 + (110 + 9 * (n % 13)) * progress ** 2)
            pygame.draw.line(world, COL_GOLD, (px, py), (px + 12, py + n % 12), 4)
        seed_y = y + int(220 * progress ** 2 - 75 * math.sin(math.pi * progress))
        pygame.draw.ellipse(world, (165, 65, 235), (x - 12, seed_y, 24, 32))
        pygame.draw.ellipse(world, (255, 193, 255), (x - 7, seed_y + 4, 8, 12))
        frame = frame.subsurface((24, 4, 128, 32))
        pose = pygame.transform.rotate(frame, -int(300 * progress))
        x += int(progress * 145)
    else:
        pose = pygame.transform.rotate(frame, int(18 * progress))
    pose.set_alpha(int(255 * min(1, 2 * (1 - progress))))
    world.blit(pose, pose.get_rect(center=(x, y + int(210 * progress ** 2))))


def draw_stall(world, font):
    """Banca do santuário no jardim noturno."""
    x = world.get_width() // 2
    y = world.get_height() - 340
    dark = (47, 27, 42)
    for side in (-1, 1):
        pygame.draw.rect(world, dark, (x + side * 196 - 12, y, 24, 270))
        pygame.draw.rect(world, (122, 72, 59), (x + side * 196 - 8, y, 8, 270))
    pygame.draw.rect(world, dark, (x-225, y+164, 450, 106))
    for n in range(12):
        pygame.draw.rect(world, (89, 54, 60), (x-216+n*36, y+177, 32, 84))
        color = (113, 60, 129) if n % 2 else (182, 132, 77)
        px = x-240+n*40
        pygame.draw.rect(world, color, (px, y, 40, 46))
        pygame.draw.circle(world, color, (px+20, y+46), 20)
    pygame.draw.rect(world, dark, (x-244, y-8, 488, 10))
    pygame.draw.rect(world, dark, (x-122, y+5, 244, 36))
    draw_text_outlined(world, "SANTUÁRIO  •  SEU TRAPO", font, COL_GOLD, (x, y+22), center=True)
