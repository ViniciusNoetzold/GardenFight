"""Missões, encontros de campanha e desafios independentes do pós-jogo."""
import math
import orchard
import random
import pygame

from bosses import _make_white_flash
from battle_objectives import BattleObjective
from campaign_map import phase_number
from ground_enemies import HazardZone
from meta_progression import save_meta_progress
from pixel_art import COL_CREAM, COL_GOLD, COL_OUTLINE, draw_text_outlined, crop_and_scale
from quest_art import KINDS, PALETTE, PILOT, SLICE, sprite

MINI_WAVES = (4, 2, 4, 2, 4, 4)
CLUES = ("A palha no lacre veio do santuário.", "Esporos roxos até no recibo!",
         "Os Moranga também foram enganados.", "S.T. não é Sargento Geada.",
         "O selo foi escavado por encomenda.", "O fornecedor ficou com a terra!")


def available(meta, route):
    if route=="orchard":
        return True
    return meta["campaign_clear"] and (
        (route == "zero" and len(meta["pages"]) == 6)
        or (route == "melon" and len(meta["proofs"]) == 18))


def award(g, *skins):
    for skin in skins:
        if skin not in g.meta["unlocked_skins"]:
            g.meta["unlocked_skins"].append(skin)
    g.meta = save_meta_progress(g.meta)


class Quest:
    def __init__(self):
        self.route = self.fight = None
        self.orchard_blocked = self.passage = False
        self.nodes = 0
        self.chest_claimed = False
        self.time = self.clock = self.hold = 0
        self.dash = 0
        self.comfort = self.split = self.pilot = False
        self.guard = self.hidden = False
        self.mission = None
        self.battle = None
        self.remaining = 0
        self.items = []
        self.crates = []
        self.notice = ""
        self.notice_time = 0
        self.negative = None
        self.pilot_sprite = sprite(PILOT, 10)
        self.slice_sprite = sprite(SLICE, 9)

    def set_route(self, g, route):
        self.route = route
        if route == "zero":
            self.negative = pygame.Surface(g.stage_maps[0].get_size())
            self.negative.fill((255, 255, 255))
            self.negative.blit(g.stage_maps[0], (0, 0), special_flags=pygame.BLEND_RGB_SUB)

    def say(self, message, seconds=3):
        self.notice = message
        self.notice_time = seconds

    def wave(self, g, wave):
        self.fight = None
        self.dash = 0
        self.pilot = False
        self.clock = 0
        self.items.clear()
        self.crates.clear()
        self.guard = self.hidden = False
        self.mission = None
        self.remaining = 0
        self.battle = None
        if self.route:
            if self.route == "zero":
                self.battle = BattleObjective(g,wave,None)
            return
        world = g.stage_index + 1
        phase = phase_number(wave)
        proof = 3 * (world-1) + phase
        if proof not in g.meta["proofs"]:
            self.items.append(("proofs", proof, (420, 1480, 620)[phase-1]))
        if phase >= 2 and world not in g.meta["pages"]:
            self.items.append(("pages", world, 182 if world%2 else 1720))
        self.mission = {(2, 1): "fog", (5, 1): "dark", (5, 2): "armor",
                        (1, 2): "coop", (2, 2): "escort", (2, 3): "survive",
                        (4, 2): "ice", (4, 3): "crates", (6, 2): "ally"}.get((world, phase))
        self.remaining = {"coop": 4, "survive": 90, "escort": 14, "ice": 12}.get(self.mission, 0)
        self.battle = BattleObjective(g,wave,self.mission)
        self.cooldown = 4
        self.guide = 240 if wave == 3 else 960
        if self.mission == "crates":
            self.crates = [pygame.Rect(x-40, g._find_safe_floor_y(x)-80, 80, 80) for x in (260, 925, 1610)]

    def collect(self, g):
        for kind, number, x in self.items[:]:
            y = g._find_safe_floor_y(x)
            if abs(g.player_x-x) > 64 or abs(g.player_y-y) > 110:
                continue
            self.items.remove((kind, number, x))
            if number in g.meta[kind]:
                continue
            g.meta[kind].append(number)
            g.sfx.play("level_up")
            if kind == "pages":
                self.say(f"Diário do Vô Tonico  •  {len(g.meta[kind])}/6")
            else:
                idx = (number-1)//3
                complete = all(i in g.meta[kind] for i in range(3*idx+1, 3*idx+4))
                self.say(f"Alecrim: {CLUES[idx]}" if complete else f"Prova do Detetive  •  {len(g.meta[kind])}/18")
            skins = []
            if len(g.meta["proofs"]) == 18:
                skins.append("detective")
            if available(g.meta, "zero"):
                skins.append("scarecrow_legend")
            award(g, *skins)

    def update(self, g, dt):
        self.time += dt
        self.clock += dt
        self.notice_time = max(0, self.notice_time - dt)
        if self.route=="orchard":
            orchard.update(g,dt)
            return
        if not self.route and not self.fight and not g.register:
            self.collect(g)
        if self.route == "zero" and not self.fight:
            if g.campaign_wave < 3 and self.clock > 3:
                self.clock = 0
                for m in g.minions:
                    if not m.is_ground_melee():
                        m.x = random.randint(160, g.WORLD_W-160)
            return
        if self.fight:
            return
        if g.campaign_phase != "WAVES" or not self.mission:
            return
        self.cooldown -= dt
        if self.mission in ("escort", "ice"):
            if abs(g.player_x - self.guide) < 180:
                self.remaining = max(0, self.remaining-dt)
                self.guide = min(1680, self.guide + dt*(52 if self.mission == "escort" else 60))
        elif self.mission == "survive":
            self.remaining = max(0, self.remaining - dt)
        elif self.mission == "ally" and self.cooldown <= 0 and g.minions:
            self.cooldown = 2.6
            m = min(g.minions, key=lambda enemy: enemy.x)
            g._damage_minion(m, 65, m.x, m.y, from_proc=True)
            g.spawn_burst(m.x, m.y, [COL_GOLD, PALETTE["O"]])
        elif self.mission == "coop" and self.cooldown <= 0:
            self.cooldown = 5
            if g.minions and abs(g.player_x-420) > 245:
                self.remaining -= 1
                self.say("O galinheiro foi atingido!", 1.6)
                if self.remaining <= 0:
                    self.remaining = 4
                    g._apply_player_hit()
        for crate in self.crates[:]:
            if crate.inflate(30, 40).collidepoint(g.player_x, g.player_y-30):
                self.break_crate(g, crate)
        if self.blocked and not g.wave_pending_spawns and len(g.minions) < 3 and self.cooldown <= 0:
            self.cooldown = 3
            g._spawn_minion()

    @property
    def blocked(self):
        return self.orchard_blocked or bool(self.crates) or (self.mission in ("escort", "ice", "survive") and self.remaining > 0)

    def break_crate(self, g, crate):
        self.crates.remove(crate)
        g.spawn_burst(*crate.center, [PALETTE["M"], COL_GOLD])
        g.sfx.play("crumble")

    def start(self, g, kind):
        self.fight = kind
        self.clock = 0
        self.guard = self.hidden = False
        self.mission = None
        self.battle = None
        self.crates.clear()
        self.cooldown = 0
        self.target = g.player_x
        self.rest_x = g.WORLD_W*.72
        self.guard = self.hidden = False
        self.dash = 0
        self.last_beat = -1
        self.notice_time = 0
        g._load_stage(g.stage_index, announce=False)
        g.stage_banner_timer = 0
        g.boss_add_timer = float("inf")
        g.boss_x = g.WORLD_W * .72
        g.wave_pending_spawns = 0
        g.event_mgr.reset()
        if kind in KINDS[:6]:
            g.boss_y_base = 590
        if kind == "melon":
            g.boss_y_base = 360
        g.invuln_timer = max(g.invuln_timer, 1.2)

    def special_damage(self, g, damage):
        if self.comfort or self.hidden or self.split:
            return 0
        if self.guard and (g.player_x-g.boss_x)*g.boss_dir >= 0:
            self.say("Escudo! Passe para o outro lado.", .8)
            return 0
        if self.fight == "zero" and g.boss_hp-damage <= g.boss_max_hp*.15:
            self.comfort = True
            g.boss_x = g.WORLD_W/2
            g.boss_y_base = g._find_safe_floor_y(g.boss_x)-52
            g.projectiles.clear()
            g.minions.clear()
            g.moles.clear()
            g.hazard_zones.clear()
            g.stage_banner_timer = 0
            self.clock = 0
            self.cooldown = 2
            self.last_pos = g.player_x
            return g.boss_hp-1
        if self.fight == "melon" and g.boss_hp-damage <= g.boss_max_hp//2:
            self.split = True
            self.dash = 0
            g.boss_alive = False
            g.campaign_phase = "SLICES"
            g.projectiles.clear()
            g.spawn_slices()
            self.say("Pode me fatiar, moleque. Eu já fui fatiado pela vida.", 4)
            return g.boss_hp - g.boss_max_hp//2
        if self.fight == "chili" and not self.pilot and g.boss_hp-damage <= g.boss_max_hp//2:
            self.pilot = True
            self.say("MEU TANQUE! VOCÊ FEZ MOLHO DO MEU TANQUE!")
            g.spawn_burst(g.boss_x, g.boss_y, [PALETTE["R"], PALETTE["O"]], count=32)
            return g.boss_hp - g.boss_max_hp//2
        return damage

    def move(self, g, dt):
        k = self.fight
        if self.comfort:
            self.cooldown -= dt
            near = abs(g.player_x-g.boss_x) < 108 and abs(g.player_y-g.boss_y_base-52) < 55
            still = abs(g.player_x-self.last_pos) < 1 and abs(g.player_vx) < 12 and g.on_ground
            self.last_pos = g.player_x
            self.hold = self.hold + dt if near and still else 0
            if self.cooldown <= 0:
                self.cooldown = 2.6
                x = random.choice((350, 650, 1270, 1570))
                g.hazard_zones.append(HazardZone("arcane_pillar", x, g.GROUND_Y, width=88,
                                                 height=g.GROUND_Y, duration=1.4, telegraph=.9))
            if self.hold >= 5:
                g.boss_hp = 0
                g._on_boss_defeated()
            return
        t = self.clock
        x = g.boss_x
        self.cooldown -= dt
        if k == "orchard":
            g.boss_y_base = 305 + math.sin(t*1.8)*95
            if g._is_boss_enraged() and not g.boss_phase2_announced:
                g.boss_phase2_announced = True
                self.say("Seis badaladas  •  O pêndulo acelerou!", 2.5)
            return
        if k == "zero":
            g.boss_y_base = 300 + math.sin(t*3)*80
            if self.cooldown <= 0:
                self.cooldown = 3.5
                g.boss_x = random.randint(260, 1660)
                g.spawn_burst(g.boss_x, g.boss_y, [PALETTE["C"], PALETTE["M"]])
        elif k == "radish":
            g.boss_y_base = 580 + 160*math.sin(t*4)
            if self.cooldown <= 0:
                self.cooldown = 5
                if len(g.minions) < 3:
                    g._spawn_stage_enemy(0, variant_idx=0, wave_num=2)
                g.boss_dir = 1 if x < 420 else -1
        elif k == "shiitake":
            u = t%3.8
            if u < 1:
                self.target = g.player_x
            if 1 <= u < 2.6:
                g.boss_x += (self.target-x)*min(1, dt*6)
            g.boss_y_base = 905 - 630*math.sin(math.pi*min(1, u/2.6))
        elif k in ("knight", "countess", "melon"):
            beat = int(t / 1.7)
            if self.last_beat != beat:
                self.last_beat = beat
                if k == "countess" and beat%3 != 2:
                    g.hazard_zones.append(HazardZone("acid", x, g.GROUND_Y, width=190, height=24,
                                                     duration=4.1, telegraph=.65))
                if (k == "countess" and beat%3 != 2) or (k == "knight" and beat%2 == 1) or (k == "melon" and beat%4 == 1):
                    g.boss_dir = 1 if x < g.player_x else -1
                    self.dash = 1.35 if k == "melon" else .85
            self.dash = max(0, self.dash-dt)
            self.guard = k == "knight" and self.dash > 0
            if self.dash:
                g.boss_x = min(1720, max(200, x+g.boss_dir*dt*1050))
                g.boss_y_base = g.GROUND_Y - (105 if k == "melon" else 64)
            else:
                g.boss_y_base = 560 + math.sin(t*3)*58 if k != "melon" else (880 if beat%4 == 2 else 405)
                if (k == "countess" and beat%3 == 2) or (k == "melon" and beat%4 == 2):
                    g.boss_x = self.rest_x
            if self.dash or (k == "countess" and beat%3 != 2) or (k == "melon" and beat%4 != 2):
                self.rest_x = g.boss_x
        elif k == "chili":
            g.boss_y_base = 660 + math.sin(t*3)*100
            if self.pilot and self.cooldown <= 0:
                self.cooldown = 2.8
                g.hazard_zones.append(HazardZone("fire", x, g.GROUND_Y, width=245, height=120,
                                                 duration=1.7, telegraph=.8))
        elif k == "yam":
            self.hidden = t%5 < 1.5
            if self.hidden:
                g.boss_x += (g.player_x-x)*min(1, dt*3)
                g.boss_y_base = 984
            else:
                g.boss_y_base = 610 + 230*max(0, 2.5-t%5)
        if not self.hidden and g.invuln_timer <= 0 and g.dash_timer <= 0 and g._get_boss_rect()[0].collidepoint(g.player_x, g.player_y-46):
            g._apply_player_hit()

    def update_slice(self, g, m, dt):
        t = self.clock
        m.hit_flash = max(0, m.hit_flash-dt)
        if m.piece == 0:
            m.x = 960 + 800*math.sin(t*1.15)
            m.y = g.GROUND_Y-48
        elif m.piece == 1:
            m.x = 960 + 490*math.sin(t*.84)
            m.y = 255
            m.fire_timer -= dt
            if m.fire_timer <= 0:
                m.fire_timer = 1.75
                g.seed_fan(m.x, m.y, 3)
        else:
            m.x = 960 + 710*math.cos(t*1.37)
            m.y = 910 - 590*abs(math.sin(t*2))
        if g.invuln_timer <= 0 and g.dash_timer <= 0 and m.get_rect().collidepoint(g.player_x, g.player_y-45):
            g._apply_player_hit()

    def draw_visibility(self, g, world):
        if not hasattr(self,"veil"):
            self.veil = pygame.Surface(world.get_size(), pygame.SRCALPHA)
        if self.mission == "dark":
            self.veil.fill((8, 6, 20, 184))
            center = (int(g.player_x), int(g.player_y-135))
            for radius, alpha in ((535,138), (460,100), (395,57), (322,0)):
                pygame.draw.circle(self.veil,(8,6,20,alpha),center,radius)
        else:
            self.veil.fill((160, 214, 129, 47))
            for i in range(12):
                t = self.time if g.settings.get("animations_enabled",True) else 0
                x = int(i*178 + t*50)%2180 - 130
                pygame.draw.ellipse(self.veil,(183,225,150,85),(x,170+(i*123)%600,305,95))
        world.blit(self.veil,(0,0))

    def draw_world(self, g, world):
        if self.route=="orchard":
            orchard.draw(g,world)
            return
        if g.campaign_phase=="WAVES" and self.battle:
            self.battle.draw(g,world)
        def label(text, x, y):
            draw_text_outlined(world, text, g.font_hud, COL_GOLD, (int(x), int(y)), center=True)
        if not self.fight and not g.register:
            for kind, number, x in self.items:
                y = int(g._find_safe_floor_y(x))-48
                if g.settings.get("animations_enabled", True):
                    y += int(5*math.sin(self.time*4))
                page = kind == "pages"
                label(("DIÁRIO " if page else "PROVA ")+str(number), x, y-50)
                pygame.draw.rect(world, COL_OUTLINE, (x-24,y-30,48,60))
                pygame.draw.rect(world, COL_CREAM if page else PALETTE["M"], (x-20,y-26,40,52))
                if page:
                    for j in range(4):
                        pygame.draw.rect(world, PALETTE["B"], (x-13,y-14+j*9,26,3))
                else:
                    pygame.draw.polygon(world, COL_GOLD, [(x,y-16),(x+14,y),(x,y+16),(x-14,y)])
            for box in self.crates:
                pygame.draw.rect(world, PALETTE["V"], box)
                pygame.draw.rect(world, COL_GOLD, box, 5)
                label("S.T.", *box.center)
            if self.mission == "coop":
                x, y = 420, int(g._find_safe_floor_y(420))
                pygame.draw.rect(world, PALETTE["B"], (x-66,y-108,132,108))
                pygame.draw.polygon(world, PALETTE["R"], [(x-85,y-108),(x,y-164),(x+85,y-108)])
                pygame.draw.circle(world, COL_CREAM, (x,y-56), 26)
                pygame.draw.circle(world, PALETTE["R"], (x,y-84), 10)
                pygame.draw.rect(world, COL_OUTLINE, (x+6,y-67,6,6))
                label(f"GALINHEIRO  {self.remaining}/4", x, y-186)
            if self.mission in ("escort","ice","ally"):
                who = {"escort":"MESTRE HORTELINO","ice":"SARGENTO GEADA","ally":"CAVALEIRO ABÓBORA"}[self.mission]
                x = int(self.guide) if self.mission != "ally" else 148
                y = int(g._find_safe_floor_y(x))
                pygame.draw.line(world, PALETTE["C"], (x-180,y-4),(x+180,y-4), 8)
                spr = g._portrait(who)
                world.blit(spr, spr.get_rect(midbottom=(x,y)))
                label(who, x, y-140)
        if self.fight == "shiitake" and self.clock%3.8 < 2.6:
            pygame.draw.ellipse(world, (88, 38, 68), (self.target-80,g.GROUND_Y-18,160,17))
            for shift in (-310,310):
                ghost = g.current_boss()["frames"][0].copy()
                ghost.fill(PALETTE["B"], (20,90,80,10))
                world.blit(ghost, ghost.get_rect(center=((g.boss_x+shift)%g.WORLD_W,g.boss_y)))
        if self.guard:
            pygame.draw.rect(world, COL_GOLD, (g.boss_x+g.boss_dir*72-8,g.boss_y-65,16,130))
        if self.comfort:
            for zone in g.hazard_zones:
                rect = zone.get_rect()
                pygame.draw.rect(world, (16,9,21), (rect.centerx-35, g.GROUND_Y-64,70,64))
                label("01001101",rect.centerx,g.GROUND_Y-90)
            x, y = int(g.boss_x), int(g.boss_y_base)
            pygame.draw.circle(world, PALETTE["M"], (x,y), 96, 4)
            pygame.draw.rect(world, COL_CREAM, (x-5,y-26,10,52))
            pygame.draw.arc(world, PALETTE["C"], (x-96,y-96,192,192), 0, math.tau*self.hold/5, 9)

    def hud(self, g, surface):
        if self.comfort:
            draw_text_outlined(surface, "HP = ??    // TODO: f1m", g.font_h2, PALETTE["C"], (640,60), center=True)
            draw_text_outlined(surface, f"Fique parado perto da semente   {self.hold:.1f} / 5 s",
                               g.font_hud, COL_CREAM, (640,110), center=True)
            return
        if self.route == "orchard":
            return
        active = g.campaign_phase == "WAVES" and (
            self.mission == "ally" or self.remaining > 0 or bool(self.crates)
        )
        hint = {
            "coop": "Defenda o galinheiro",
            "escort": "Acompanhe Hortelino",
            "survive": "Sobreviva até o fim da contagem",
            "ice": "Siga Geada no gelo",
            "crates": "Toque ou acerte as caixas",
            "ally": "O Cavaleiro protege o lado esquerdo",
        }.get(self.mission) if active else None
        if g.campaign_phase=="WAVES" and self.battle and self.battle.blocked:
            battle = self.battle
            line = f"{battle.hint}   {battle.step}/{len(battle.positions)}"
            if battle.kind=="hold":
                line = f"{battle.hint}   {battle.held:.1f}/{battle.hold_time:.1f} s"
            self._toast(g,surface,line,1.,small=True,pos=(16,134))
        if hint and self.clock >= 3.6:
            counter = None
            if self.mission in ("escort", "ice", "survive"):
                counter = f"{math.ceil(self.remaining)} s"
            elif self.mission == "crates":
                counter = f"Caixas  {3 - len(self.crates)}/3"
            elif self.mission == "coop":
                counter = f"Galinheiro  {self.remaining}/4"
            if counter:
                self._toast(g, surface, counter, 1., small=True)
        if self.notice_time > 0:
            self._toast(g, surface, self.notice, min(1., self.notice_time/.65))
        elif hint and self.clock < 3.6:
            self._toast(g, surface, hint, min(1., (3.6-self.clock)/.65))

    @staticmethod
    def _toast(g, surface, text, opacity, small=False, pos=None):
        font = g.font_small if small else g.font_body
        width = font.size(text)[0] + (16 if small else 32)
        height = 24 if small else 34
        toast = pygame.Surface((width,height), pygame.SRCALPHA)
        box = toast.get_rect()
        pygame.draw.rect(toast, (25,20,30,238), box, border_radius=6)
        pygame.draw.rect(toast, COL_GOLD, box, 1, border_radius=6)
        draw_text_outlined(toast, text, font, COL_CREAM, box.center, center=True, offset=1)
        toast.set_alpha(round(255*opacity))
        surface.blit(toast,pos or ((16,104) if small else (16,73)))
