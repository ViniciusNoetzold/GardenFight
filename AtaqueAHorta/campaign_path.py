"""Travessias curtas da campanha que reaproveitam física e combate da arena."""
import random

import pygame

from bosses import ArenaPlatform
from pixel_art import COL_CREAM, COL_GOLD, COL_OUTLINE, draw_pixel_button, draw_text_outlined
from ground_enemies import HazardZone
from trail_events import BONUSES, ORDERED_STOPS, draw_site, grant, offer, site_name


# Um trecho por posição. Solo contínuo, com degraus alcançáveis com o pulo normal.
TILES = (
    ((20, 104, 58),),
    ((15, 88, 43), (103, 108, 90)),
    ((20, 105, 106), (125, 82, 55)),
    ((10, 83, 63), (127, 83, 63)),
    ((35, 153, 76),),
)
THEMES = (
    ("Caminho dos Canteiros", (231, 188, 85), (87, 56, 37), ("hopper", "acid_slug")),
    ("Corredor das Trepadeiras", (127, 224, 139), (41, 75, 51), ("acid_slug", "hopper")),
    ("Estrada do Poente", (251, 168, 100), (100, 51, 57), ("hopper", "boom_ant")),
    ("Passagem de Basalto", (255, 121, 64), (63, 34, 48), ("boom_ant", "pill_bug")),
    ("Galeria das Raízes", (133, 231, 211), (72, 51, 58), ("pill_bug", "acid_slug")),
    ("Alameda Real", (199, 162, 250), (58, 39, 86), ("pill_bug", "hopper")),
)
SPECIAL = {
    "zero": ("Circuito das Memórias", (172, 153, 255), (43, 25, 67), ("hopper", "boom_ant")),
    "orchard": ("Trilha do Pomar", (238, 203, 113), (85, 61, 38), ("acid_slug", "hopper")),
}
DESTINATIONS = ("wave", "mini", "boss", "world", "trapo", "site", "annex")
ANNEXES = (
    "Comportas do Galinheiro", "Viveiro das Trepadeiras", "Ponte do Poente",
    "Forja das Brasas", "Galeria das Raízes", "Pátio das Lanternas", "Núcleo de Sincronia",
)
# Os índices originais continuam apontando para a mesma patrulha em saves antigos.
ANNEX_POSTS = (
    (480,780,1290,1580,1710), (430,685,1180,1490,1680,1810),
    (460,735,1240,1520,1740,1840), (360,620,915,1190,1475,1750,1270,1865),
    (500,790,1180,1530,1830,850,1765), (430,650,1080,1330,1600,1790,1870),
    (430,655,1050,1300,1600,1800,1870),
)
ANNEX_SECTORS = (
    ((0,1),(2,3,4)), ((0,1),(2,3,4,5)), ((0,1),(2,3,4,5)),
    ((0,1),(2,3,6),(4,5,7)), ((0,1,5),(2,3,4,6)),
    ((0,1),(2,3),(4,5,6)), ((0,1),(2,3),(4,5,6)),
)
ANNEX_PATROLS = (
    (("hopper","pill_bug"), (), "blindado"),
    (("acid_slug","hopper"), (3,), "florido"),
    (("boom_ant","hopper"), (5,), "veloz"),
    (("boom_ant","hopper"), (2,5), "veloz"),
    (("pill_bug","acid_slug"), (0,4), "blindado"),
    (("pill_bug","hopper"), (2,5), "blindado"),
    (("hopper","boom_ant"), (2,5), "veloz"),
)
ANNEX_HINTS = (
    "Limpe o setor e abra a comporta", "Salte até o viveiro elevado",
    "Limpe o setor e mire no contrapeso", "Salte sobre as chamas e derrote a patrulha",
    "Use as plataformas para evitar o ácido", "Acenda a lanterna e vença os guardas",
    "Fique no terminal até sincronizar",
)
ANNEX_OBJECTIVES = {0:"comporta",1:"viveiro",2:"contrapeso",5:"lanterna",6:"terminal"}
ANNEX_ACTIONS = {0:"Girar manivela",5:"Acender lanterna"}


class CampaignPath:
    START = 125

    def __init__(self, game, destination, saved=None, site=None, ordered=False, secret=False):
        self.section = game.arena_surface.get_width()
        self.arrival = self.section * 2
        self.width = self.section * 3
        self.ordered = bool(saved.get("ordered")) if saved else ordered
        self.secret = bool(saved.get("secret")) if saved else secret
        initial = tuple(saved["site"]) if saved and saved.get("site") else site
        self.sites = []
        if initial:
            fork = initial[0]
            choices = ORDERED_STOPS[fork-1] if self.ordered else (initial[1],)
            self.sites = [(fork,choice) for choice in choices]
            if self.ordered and self.secret and fork==2:
                self.sites.append((2,3))
        self.positions = ([self.section+x for x in (225,630,1063,1480,1810)][:len(self.sites)]
                          if self.ordered else [self.section+1040] if self.sites else [])
        index = saved.get("stop", int(bool(saved.get("resolved")))) if saved else 0
        self.stop = max(0,min(len(self.sites),int(index)))
        self.collected = bool(saved and saved.get("collected"))
        self.camera_x = float(saved.get("camera_x", 0)) if saved else 0.
        self.destination = destination
        self.title, self.accent, self.soil, self.species = SPECIAL.get(
            game.quest.route, THEMES[game.stage_index]
        )
        route_index = {"zero": 7, "orchard": 8}.get(game.quest.route, game.stage_index)
        seed = (int(game.map_seed) * 131 + route_index * 41 + game.campaign_wave * 7
                + DESTINATIONS.index(destination))
        rng = random.Random(seed)
        self.exit_x = self.arrival + self.section / 2
        if self.site:
            self.title = site_name(game,self.site)
        self.annex_id = (6 if game.quest.route=="zero" else game.stage_index) if destination=="annex" else None
        if self.annex_id is not None:
            self.title = ANNEXES[self.annex_id]
            self.species = ANNEX_PATROLS[self.annex_id][0]
            if self.annex_id == 3:
                self.accent,self.soil = (244,138,67),(86,39,52)
            elif self.annex_id == 4:
                self.accent,self.soil = (157,194,119),(51,52,40)
        self.platforms = [ArenaPlatform(p.rect.copy(), p.kind, p.solid) for p in game.arena_platforms]
        self.platforms += [ArenaPlatform(p.rect.move(self.arrival,0), p.kind, p.solid)
                           for p in game.arena_platforms]
        for i in range(6):
            left = self.section + 150 + i * 247
            if any(abs(left+100-x)<185 for x in self.positions):
                continue
            if i in (1, 4) and rng.randrange(3) == 0 and self.annex_id not in (1,2,6):
                continue
            tiles = rng.choice(TILES)
            if self.annex_id in (1,2,6):
                tiles = ((18,115,55+i%3*13),)
            elif self.annex_id == 4:
                tiles = ((0,82,42),(117,88,85)) if i%2 else ((0,133,62),)
            for dx, width, height in tiles:
                rect = pygame.Rect(left + dx, game.GROUND_Y - height, width, height)
                self.platforms.append(ArenaPlatform(rect, kind="hay_step"))
        count = min(4, 2 + (game.stage_index >= 2 or game.quest.route in SPECIAL)
                    + (destination in ("boss", "world", "trapo")))
        bands = ((565, 1440), (490, 995, 1470), (440, 780, 1175, 1520))
        self.posts = [self.section+x + rng.randint(-35, 35) for x in bands[count - 2]]
        # Preserve os índices das patrulhas de travessias anteriores à 4.8.1.
        self.long_path = (destination in ("wave","mini","world","trapo") and not self.sites
                          and (saved is None or saved.get("long_path") is True))
        if self.long_path:
            count += 2 + int(game.stage_index >= 4)
            self.posts = [self.section+380+round(i*1180/(count-1)) for i in range(count)]
        if self.sites:
            self.posts = [self.positions[self.sites.index((1,2))]-150] if (1,2) in self.sites else []
        if destination == "annex":
            self.posts = [self.section+x for x in ANNEX_POSTS[self.annex_id]]
        self.sectors = ANNEX_SECTORS[self.annex_id] if destination=="annex" else ()
        self.fixtures = ANNEX_OBJECTIVES.get(self.annex_id)
        self.fixture_mask = int(saved.get("fixture_mask",0)) if saved else 0
        self.sync_time = max(0.,min(2.3,float(saved.get("sync_time",0.)))) if saved else 0.
        self.patrol_positions = {int(i):float(x) for i,x in saved.get("patrol_positions",{}).items()
                                 if str(i).isdigit()} if saved else {}
        if self.annex_id==1:
            for i in range(len(self.sectors)):
                self.platforms.append(ArenaPlatform(pygame.Rect(self.fixture_x(i)-55,
                                                     game.GROUND_Y-121,110,121),kind="hay_step"))
        self.reinforcement_wait = 0.
        self.vent_clock = 0.
        self.vent_step = 0
        self.active_front = None
        self.gate_enabled = (destination=="boss" and not game.quest.route and
                             (saved is None or saved.get("gate_enabled",False)))
        self.gate_first = len(self.posts)
        self.gate_second = self.gate_first+4
        self.gate_opened = bool(saved and saved.get("gate_opened"))
        self.gate_delay = .4
        self.gate_line = self.arrival-190
        if self.gate_enabled:
            self.posts.extend(self.arrival+x for x in (330,570,300,-485,710,420,-420,650))
        self.bonus = rng.randrange(len(BONUSES)) if not self.site and rng.random() < .38 else None
        self.bonus_x = self.section + 465
        self.trail = None
        if self.long_path and not game.quest.route:
            from trail_explore import Trail
            self.trail = Trail(self, game, seed, saved)
        self.pending = dict.fromkeys(range(len(self.posts)), None)
        self.last_count = len(self.pending)
        if saved is not None and "patrols" in saved:
            self.pending = {int(i): hp for i, hp in saved["patrols"].items()
                            if str(i).isdigit() and int(i) in self.pending}
            self.last_count = len(self.pending)

    @property
    def site(self):
        return self.sites[min(self.stop,len(self.sites)-1)] if self.sites else None

    @property
    def site_x(self):
        return self.positions[min(self.stop,len(self.positions)-1)]

    @property
    def resolved(self):
        return bool(self.sites) and self.stop==len(self.sites)

    def next_label(self, game):
        if self.destination == "site":
            if not self.resolved:
                return f"Parada {self.stop+1}/{len(self.sites)}   •   {site_name(game,self.site)}"
            return f"Onda {game.campaign_wave}"
        if self.destination == "wave":
            return f"Onda {game.campaign_wave + 1}"
        if self.destination == "world":
            return game.boss_configs[game.stage_index + 1]["map_name"]
        if self.gate_enabled:
            return ANNEXES[game.stage_index]
        return {"mini": "Mini-chefe", "boss": "Chefe do mundo", "annex": "Chefe do mundo",
                "trapo": "Santuário"}[self.destination]

    def remaining(self, game):
        return len(self.pending) + sum(hasattr(enemy, "patrol") for enemy in game.minions)

    def dump(self, game):
        patrols = dict(self.pending)
        patrols.update((enemy.patrol, enemy.hp) for enemy in game.minions
                       if hasattr(enemy, "patrol"))
        positions = dict(self.patrol_positions)
        positions.update((enemy.patrol,round(enemy.x,1)) for enemy in game.minions if hasattr(enemy,"patrol"))
        return {"trail": self.trail.dump() if self.trail else None, "destination": self.destination, "long_path":self.long_path, "x": round(game.player_x, 1), "patrols": patrols,
                "patrol_positions": {i:positions[i] for i in patrols if i in positions},
                "sync_time": round(self.sync_time,2),
                "site": self.sites[0] if self.sites else None, "resolved": self.resolved,
                "stop": self.stop, "ordered": self.ordered, "secret": self.secret, "collected": self.collected,
                "camera_x": round(self.camera_x,1), "gate_enabled": self.gate_enabled,
                "gate_opened": self.gate_opened, "fixture_mask": self.fixture_mask}

    def ready(self, game):
        return (not self.remaining(game) and (not self.site or self.resolved)
                and (not self.fixtures or self.annex_front(game) is None))

    def controls(self, game):
        if self.trail and (offer_data := self.trail.offer(game)):
            return offer_data[1:]
        if self.annex_id in ANNEX_ACTIONS:
            front = self.annex_front(game)
            if (front is not None and self.fixture_due(front) and
                    abs(game.player_x-self.fixture_x(front))<100):
                allowed = self.annex_id != 0 or not self.sector_guarded(game,front)
                return ("Comporta presa pela patrulha" if not allowed else self.title,
                        [(ANNEX_ACTIONS[self.annex_id], allowed)])
        if (self.site and not self.resolved and abs(game.player_x-self.site_x)<135
                and (self.site!=(1,2) or not self.remaining(game))):
            return offer(game, *self.site)
        if self.bonus is not None and not self.collected and abs(game.player_x-self.bonus_x)<105:
            name, label, _ = BONUSES[self.bonus]
            return name, [(label, True)]
        return None

    def interact(self, game, index=0):
        control = self.controls(game)
        if not control or not 0 <= index < len(control[1]) or not control[1][index][1]:
            return False
        if self.trail and (offer_data := self.trail.offer(game)):
            return self.trail.take(game, offer_data, index)
        if self.annex_id in ANNEX_ACTIONS:
            front = self.annex_front(game)
            if (front is not None and self.fixture_due(front) and
                    abs(game.player_x-self.fixture_x(front))<100):
                self.complete_fixture(game,front)
                return True
        if self.site:
            if not grant(game,*self.site,index):
                return False
            self.stop += 1
            self.title = "Trilha concluída" if self.resolved else site_name(game,self.site)
        else:
            _, _, field = BONUSES[self.bonus]
            if field:
                setattr(game, field, getattr(game, field) + 1)
            else:
                game.add_super_charge(20)
            self.collected = True
        game.sfx.play("pickup")
        game.checkpoint()
        return True

    def buttons(self, count):
        if count==3:
            return [pygame.Rect(415+i*151,691,148,25) for i in range(3)]
        return [pygame.Rect(420+i*227,691,222 if count>1 else 449,25) for i in range(count)]

    def draw_controls(self, game, surface):
        control = self.controls(game)
        if not control:
            return
        title, actions = control
        pygame.draw.rect(surface,(23,19,30),(411,670,457,50))
        font = game.font_body if game.font_body.size(title)[0] <= 447 else game.font_small
        text = font.render(title,True,COL_CREAM)
        if text.get_width()>447:
            text = pygame.transform.smoothscale(text,(447,text.get_height()))
        surface.blit(text,text.get_rect(center=(640,681)))
        for i, ((label, enabled), rect) in enumerate(zip(actions,self.buttons(len(actions)))):
            key = ("R1", "L1", "Y")[i] if game.gamepad.using_gamepad else (
                "F" if len(actions)==1 else str(i+1))
            caption = f"[{key}] {label}"
            hover = rect.collidepoint(game.get_virtual_mouse())
            if self.trail:
                font = game.font_body if game.font_body.size(caption)[0] <= rect.w-10 else game.font_small
                bg = (159,246,192) if hover else (113,223,170)
                pygame.draw.rect(surface, bg if enabled else (68,55,78), rect)
                glyph = font.render(caption,True,(20,24,36) if enabled else (244,224,214))
                surface.blit(glyph,glyph.get_rect(center=rect.center))
            else:
                draw_pixel_button(surface,rect,caption,game.font_small,disabled=not enabled,hovered=hover)

    def gate_front(self,game):
        living = set(self.pending)
        living.update(enemy.patrol for enemy in game.minions if hasattr(enemy,"patrol"))
        if any(i<self.gate_first for i in living):
            return 0
        if any(i<self.gate_second for i in living):
            return 1
        return 2 if living else 3

    def fixture_due(self, front):
        return bool(self.fixtures and not self.fixture_mask & (1<<front))

    def fixture_x(self, front):
        return max(self.posts[i] for i in self.sectors[front])+80

    def counterweight(self, game, front):
        return pygame.Rect(self.fixture_x(front)-19,game.GROUND_Y-251,38,52)

    def hit_fixture(self, game, shot_rect):
        if self.annex_id != 2:
            return False
        front = self.annex_front(game)
        if front is None or not self.fixture_due(front) or self.sector_guarded(game,front):
            return False
        if not shot_rect.colliderect(self.counterweight(game,front)):
            return False
        self.complete_fixture(game,front)
        return True

    def complete_fixture(self, game, front):
        self.fixture_mask |= 1<<front
        self.sync_time = 0.
        game.sfx.play("pickup")
        game.checkpoint()

    def sector_guarded(self, game, front):
        sector = self.sectors[front]
        return (any(i in self.pending for i in sector) or
                any(getattr(enemy,"patrol",None) in sector for enemy in game.minions))

    def annex_front(self,game):
        return next((i for i in range(len(self.sectors))
                     if self.fixture_due(i) or self.sector_guarded(game,i)),None)

    def combat_limit(self,game):
        front = self.annex_front(game)
        if front is None:
            return self.exit_x
        return self.fixture_x(front)+70

    def update_annex(self,game,dt):
        front = self.annex_front(game)
        if front is None:
            return
        sector = self.sectors[front]
        approach = 405 if self.annex_id==0 else 345
        if game.player_x < self.posts[sector[0]]-approach:
            return
        if front != self.active_front:
            self.active_front = front
            self.vent_clock = 1.05 if self.annex_id==5 else .35
            self.vent_step = 0
            self.reinforcement_wait = {0:3.5,2:1.7,3:1.8,5:3.0}.get(self.annex_id,2.25)
            game.sfx.play("event_start")
        self.reinforcement_wait = max(0.,self.reinforcement_wait-dt)
        for index in sector[:2]:
            if index in self.pending:
                self.spawn_guard(game,index)
        capacity = 3 if self.annex_id==2 else 2
        if self.reinforcement_wait == 0 and len(game.minions)<capacity:
            index = next((i for i in sector[2:] if i in self.pending),None)
            if index is not None:
                self.spawn_guard(game,index)
                self.reinforcement_wait = 1.3
        if self.annex_id in (1,6) and self.fixture_due(front) and not self.sector_guarded(game,front):
            radius = 54 if self.annex_id==1 else 62
            on_fixture = game.on_ground and abs(game.player_x-self.fixture_x(front))<radius
            elevated = game.player_y<=game.GROUND_Y-120
            if on_fixture and (self.annex_id==6 or elevated):
                self.sync_time += dt
                if self.sync_time >= (1.25 if self.annex_id==1 else 2.3):
                    self.complete_fixture(game,front)
            else:
                self.sync_time = 0.
        if self.annex_id in (1,2,3,5):
            self.vent_clock -= dt
            if self.vent_clock <= 0:
                self.annex_hazard(game,front,sector)

    def annex_hazard(self, game, front, sector):
        if self.annex_id == 3:
            x = self.posts[sector[self.vent_step%2]]-110
            game.hazard_zones.append(HazardZone("fire",x,game._find_safe_floor_y(x),
                                                width=136,height=29,duration=1.65,telegraph=1.1))
            self.vent_clock = (3.2,2.8,2.45)[front]
        elif self.annex_id == 2:
            game._fire_bridge_bolt(self.combat_limit(game)-22, self.vent_step%3==2)
            self.vent_clock = 2.2 if front else 2.8
        else:
            x = round(game.player_x/20)*20
            kind = "root_spike" if self.annex_id == 1 else "arcane_pillar"
            warning = 1.4 if self.annex_id==5 else 1.05
            game.hazard_zones.append(HazardZone(kind,x,game.GROUND_Y,width=104 if front else 84,
                                                height=108,duration=.8,telegraph=warning))
            self.vent_clock = (3.35 if front else 3.95) if self.annex_id==5 else (3.1 if front else 3.65)
        self.vent_step += 1

    def spawn_guard(self,game,index):
        hp = self.pending.pop(index)
        elite = (self.long_path and index%3==2) or self.site == (1,2) or (self.gate_enabled and index==len(self.posts)-1)
        if self.annex_id is not None:
            elite = index in ANNEX_PATROLS[self.annex_id][1]
        species = self.species[index%len(self.species)]
        mod = ("blindado","veloz","florido")[game.stage_index%3]
        if self.annex_id is not None:
            mod = ANNEX_PATROLS[self.annex_id][2]
        x = self.patrol_positions.pop(index,self.posts[index])
        game._spawn_path_patrol(index,x,species,hp,elite=elite,
                                elite_mod=mod if self.long_path or self.gate_enabled or self.destination=="annex" else "blindado")

    def update(self, game, dt):
        front = self.gate_front(game) if self.gate_enabled else 0
        if front and game.player_x>=self.gate_line-60 and not self.gate_opened:
            self.gate_opened = True
            game.stage_banner_title = "DEFESA DO PORTÃO"
            game.stage_banner_sub = "Duas investidas antes da arena do chefe"
            game.stage_banner_timer = 1.7
            game.sfx.play("event_start")
            game.checkpoint(entry=True)
        if front in (1,2) and self.gate_opened:
            self.gate_delay = max(0.,self.gate_delay-dt)
            limit = self.gate_second if front==1 else len(self.posts)
            if not self.gate_delay and len(game.minions)<(3 if front==1 else 4):
                index = next((i for i in sorted(self.pending) if i<limit),None)
                if index is not None:
                    self.spawn_guard(game,index)
                    self.gate_delay=.67 if front==1 else .48
        elif self.sectors:
            self.update_annex(game,dt)
        elif not front and not game.minions and (not self.sites or self.site==(1,2)):
            index = next((i for i in sorted(self.pending) if game.player_x>=self.posts[i]-300),None)
            if index is not None:
                self.spawn_guard(game,index)
        remaining = self.remaining(game)
        if remaining != self.last_count:
            self.last_count = remaining
            game.checkpoint()

    def draw_annex(self, game, surface):
        ground = game.GROUND_Y
        for i, x in enumerate(self.posts):
            if self.annex_id == 3 and i < 6:
                base = ground-56-(i%3)*12
                pygame.draw.rect(surface,(53,34,47),(x+90,base,78,ground-base))
                pygame.draw.rect(surface,(166,79,57),(x+90,base,78,7))
                for j in range(3):
                    pygame.draw.rect(surface,(240,125,66),(x+102+22*j,base+20,9,20))
                pygame.draw.line(surface,(107,56,54),(x-110,ground+15),(x+168,ground+15),5)
            elif self.annex_id == 4 and i < 5:
                roots = [(x-168,ground),(x-136,ground-42),(x-90,ground-75),
                         (x-30,ground-79),(x+70,ground-30),(x+112,ground)]
                pygame.draw.lines(surface,(81,61,53),False,roots,17)
                pygame.draw.lines(surface,(150,121,78),False,roots,5)
                pygame.draw.circle(surface,(171,207,132),(x-105,ground-57),5)
        if self.fixtures:
            for i in range(len(self.sectors)):
                x = self.fixture_x(i)
                y = game._find_safe_floor_y(x)
                color = self.accent if not self.fixture_due(i) else (234,153,84)
                if self.annex_id==2:
                    target = self.counterweight(game,i)
                    pygame.draw.line(surface,color,(x,target.top-42),target.midtop,4)
                    pygame.draw.rect(surface,COL_OUTLINE,target)
                    pygame.draw.rect(surface,color,target,3)
                    if self.fixture_due(i) and self.sector_guarded(game,i):
                        pygame.draw.line(surface,color,target.topleft,target.bottomright,3)
                        pygame.draw.line(surface,color,target.topright,target.bottomleft,3)
                    else:
                        pygame.draw.circle(surface,color,target.center,8)
                    draw_text_outlined(surface,self.fixtures.upper(),game.font_small,color,
                                       (x,target.top-20),center=True,offset=1)
                    continue
                pygame.draw.rect(surface,COL_OUTLINE,(x-21,y-66,42,66))
                pygame.draw.rect(surface,color,(x-17,y-62,34,31),3)
                pygame.draw.circle(surface,color,(x,y-47),6)
                draw_text_outlined(surface,self.fixtures.upper(),game.font_small,color,
                                   (x,y-82),center=True,offset=1)
                if self.annex_id in (1,6) and self.fixture_due(i):
                    hold_time = 1.25 if self.annex_id==1 else 2.3
                    progress = self.sync_time if i==self.annex_front(game) else 0.
                    pygame.draw.rect(surface,color,(x-22,y-22,round(44*progress/hold_time),5))
        front = self.annex_front(game)
        if front is not None:
            barrier = self.combat_limit(game)+22
            shade = self.accent
            for dx in range(-12,13,8):
                pygame.draw.rect(surface,COL_OUTLINE,(barrier+dx,ground-118,5,118))
            for y in (ground-119,ground-90,ground-12):
                pygame.draw.rect(surface,shade,(barrier-19,y,38,7))
            draw_text_outlined(surface,f"{front+1}/{len(self.sectors)}",game.font_hud,self.accent,
                               (barrier,ground-142),center=True,offset=1)

    def draw_floor(self, game, surface):
        ground = game.GROUND_Y
        pygame.draw.rect(surface, self.soil, (self.section, ground, self.section, game.WORLD_H - ground))
        pygame.draw.rect(surface, self.accent, (self.section, ground, self.section, 5))
        for i, x in enumerate(range(self.section, self.arrival, 48)):
            pygame.draw.rect(surface, COL_OUTLINE, (x, ground + 18 + i % 3 * 14, 34, 5))
        if self.destination == "annex":
            self.draw_annex(game,surface)
        for x in self.posts:
            pygame.draw.rect(surface, COL_OUTLINE, (x - 4, ground - 50, 8, 50))
            pygame.draw.polygon(surface, self.accent, [(x, ground - 50), (x + 36, ground - 42),
                                                      (x, ground - 34)])

        for i,(site,x) in enumerate(zip(self.sites,self.positions)):
            kind = "Santuário" if site[1]==3 else site_name(game,site)
            draw_site(game,surface,x,kind.lower())
            if i<self.stop:
                draw_text_outlined(surface,"✓",game.font_hud,self.accent,
                                   (x,ground-193),center=True,offset=1)
        if self.bonus is not None and not self.collected:
            draw_site(game,surface,self.bonus_x,BONUSES[self.bonus][0].lower())
        if self.destination=="boss":
            draw_site(game,surface,self.section+345,"travessia")
            draw_site(game,surface,self.gate_line,"portão")
            if self.gate_enabled and self.gate_opened:
                front = self.gate_front(game)
                for i in range(2):
                    x = self.gate_line-30+i*54
                    pygame.draw.circle(surface,COL_OUTLINE,(x,ground-175),14)
                    color = self.accent if front>i+1 else (219,84,71)
                    pygame.draw.circle(surface,color,(x,ground-175),9)

    def draw_gate(self, game, surface):
        x, y = self.exit_x, game.GROUND_Y
        ready = self.ready(game)
        color = self.accent if ready else (228, 114, 92)
        pygame.draw.rect(surface, COL_OUTLINE, (x - 61, y - 157, 106, 157), 11)
        pygame.draw.rect(surface, color, (x - 57, y - 153, 98, 153), 4)
        if ready:
            pygame.draw.polygon(surface, color, [(x - 34, y - 78), (x - 6, y - 78),
                                                 (x - 6, y - 90), (x + 21, y - 68),
                                                 (x - 6, y - 47), (x - 6, y - 59), (x - 34, y - 59)])
        else:
            for dx in (-33, -8, 17):
                pygame.draw.rect(surface, color, (x + dx, y - 145, 4, 145))
        sign = pygame.Rect(x - 185, y - 206, 220, 35)
        pygame.draw.rect(surface, COL_OUTLINE, sign, border_radius=4)
        pygame.draw.rect(surface, color, sign, 2, border_radius=4)
        message = "AVANCE" if ready else "CONCLUA O SETOR" if self.sectors else (
            "DERROTE A PATRULHA" if self.remaining(game) else "VISITE O LOCAL")
        draw_text_outlined(surface, message,
                           game.font_hud, COL_CREAM, sign.center, center=True, offset=1)
