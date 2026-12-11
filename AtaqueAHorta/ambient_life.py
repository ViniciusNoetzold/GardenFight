import math
import random
import pygame

from pixel_art import COL_CYAN, COL_GOLD, COL_GREEN_LIGHT, COL_OUTLINE, COL_PURPLE, COL_RED_LIGHT, COL_WHITE, _render_pixel_grid


def _make_cow_sprites():
    """Sprites pixel art de uma vaquinha fofa andando e pastando no fundo da Fazenda."""
    pal = {
        "O": COL_OUTLINE,
        "W": (246, 244, 236),
        "K": (42, 38, 46),
        "P": (242, 168, 174),
        "H": (214, 184, 134),
    }
    walk0 = [
        "............OO..",
        "...........OHHO.",
        "..OOOOOOOO.OOWO.",
        ".OWWKKWWWOOOWWO.",
        ".OWKKWWWWWWKWWPO",
        ".OWWWWWWWWKWWPPO",
        ".OOWWWWWWWWWWOO.",
        "..OWO.OWO..OWO..",
        "..OO...OO...OO..",
    ]
    walk1 = [
        "............OO..",
        "...........OHHO.",
        "..OOOOOOOO.OOWO.",
        ".OWWKKWWWOOOWWO.",
        ".OWKKWWWWWWKWWPO",
        ".OWWWWWWWWKWWPPO",
        ".OOWWWWWWWWWWOO.",
        "...OWO..OWO.OWO.",
        "...OO....OO..OO.",
    ]
    graze = [
        "................",
        "..OOOOOOOO......",
        ".OWWKKWWWOO.....",
        ".OWKKWWWWWWOO...",
        ".OWWWWWWWWWKWO..",
        ".OOWWWWWWWWWWPO.",
        "..OWO..OWO.OWPPO",
        "..OO....OO..OOO.",
        "................",
    ]
    w0 = _render_pixel_grid(walk0, pal, 3)
    w1 = _render_pixel_grid(walk1, pal, 3)
    gr = _render_pixel_grid(graze, pal, 3)
    return {
        "right": {"walk": [w0, w1], "graze": gr},
        "left": {
            "walk": [pygame.transform.flip(w0, True, False), pygame.transform.flip(w1, True, False)],
            "graze": pygame.transform.flip(gr, True, False),
        },
    }


def _make_frog_sprites():
    pal = {"O": COL_OUTLINE, "G": (72, 198, 76), "L": (146, 242, 118), "Y": COL_GOLD}
    idle = [
        ".OO..OO.",
        "OYGOOGYO",
        "OGGGGGGO",
        "OGLLLLGO",
        ".OOGGOO.",
        "OO....OO",
    ]
    hop = [
        ".OO..OO.",
        "OYGOOGYO",
        "OGGGGGGO",
        ".OGLLGO.",
        "OO....OO",
        "........",
    ]
    i_s = _render_pixel_grid(idle, pal, 3)
    h_s = _render_pixel_grid(hop, pal, 3)
    return {"idle": i_s, "hop": h_s}


class StageAmbientLife:
    """Elementos vivos e animados no fundo de cada uma das 6 fases (vaca, pássaros, moinho, borboletas, vulcão, coruja...)."""

    def __init__(self, world_w, world_h):
        self.w = int(world_w)
        self.h = int(world_h)
        self.fence_y = int(self.h * 0.785)
        self.t = 0.0
        self.windmill_angle = 0.0

        self.cow_sprites = _make_cow_sprites()
        self.frog_sprites = _make_frog_sprites()

        # Fase 1: Vaquinha passeando e pastando no pasto aberto entre as árvores (0.455w .. 0.585w)
        self.cow = {
            "x": self.w * 0.52,
            "y": self.fence_y - 12,
            "vx": 18.0,
            "facing_right": True,
            "state": "WALK",  # WALK | GRAZE
            "timer": 4.2,
        }

        # Pontos de pouso de pássaros na Fase 1 (árvores e telhado do celeiro)
        self.perches_s1 = [
            (int(self.w * 0.11) + 42, self.fence_y - 122),
            (int(self.w * 0.225), self.fence_y - 76),
            (int(self.w * 0.40), self.fence_y - 62),
            (int(self.w * 0.64), self.fence_y - 74),
            (int(self.w * 0.94), self.fence_y - 74),
        ]
        bird_cols = [(244, 96, 76), (88, 186, 248), (255, 224, 72), (242, 242, 236), (232, 134, 62)]
        self.birds = []
        for i in range(6):
            self.birds.append({
                "x": random.uniform(80, self.w - 80),
                "y": random.uniform(140, self.fence_y - 180),
                "vx": random.choice([-1, 1]) * random.uniform(55, 95),
                "vy": random.uniform(-12, 12),
                "state": "FLY",  # FLY | PERCHED
                "timer": random.uniform(2.5, 6.5),
                "target": None,
                "color": bird_cols[i % len(bird_cols)],
                "phase": random.uniform(0, 6.28),
            })

        # Fase 2: Borboletas + Sapinho na Estufa
        bfly_cols = [(118, 234, 255), (255, 224, 92), (255, 136, 198), (168, 255, 128)]
        self.butterflies = [
            {
                "x": random.uniform(100, self.w - 100),
                "y": random.uniform(220, self.fence_y - 60),
                "vx": random.uniform(-45, 45),
                "vy": random.uniform(-25, 25),
                "color": bfly_cols[i % len(bfly_cols)],
                "phase": random.uniform(0, 6.28),
                "rest_timer": 0.0,
            }
            for i in range(8)
        ]
        self.frog = {"x": self.w * 0.56, "y": self.fence_y - 20, "vx": 32.0, "hop_t": 0.0, "wait": 1.6}

        # Fase 3: Bando de pássaros migrando no Pôr do Sol
        self.sunset_birds = [
            {"x": random.uniform(0, self.w), "y": random.uniform(150, self.fence_y - 190), "spd": random.uniform(42, 74), "phase": random.uniform(0, 6.28)}
            for _ in range(7)
        ]

        # Fase 4: Fumaça vulcânica, bolhas de lava e morcegos de fogo
        self.volcano_smoke = [
            {"x": self.w * frac, "y": self.fence_y - h_off, "base_x": self.w * frac, "base_y": self.fence_y - h_off, "r": random.uniform(12, 24), "vy": random.uniform(18, 34), "alpha": random.uniform(60, 140)}
            for frac, h_off in ((0.16, 254), (0.50, 290), (0.82, 236))
            for _ in range(4)
        ]
        self.lava_bubbles = [
            {"x": random.uniform(120, self.w - 120), "y": self.fence_y - random.uniform(12, 34), "t": random.uniform(0, 2.5)}
            for _ in range(7)
        ]
        self.fire_bats = [
            {"x": random.uniform(0, self.w), "y": random.uniform(160, self.fence_y - 220), "vx": random.choice([-1, 1]) * random.uniform(70, 115), "phase": random.uniform(0, 6.28)}
            for _ in range(4)
        ]

        # Fase 5: Cogumelos bioluminescentes e besourinhos nas raízes
        self.root_bugs = [
            {"x": random.uniform(120, self.w - 120), "y": self.fence_y - random.uniform(18, 42), "vx": random.choice([-1, 1]) * random.uniform(18, 34), "color": random.choice([COL_GOLD, COL_CYAN, COL_GREEN_LIGHT])}
            for _ in range(5)
        ]

        # Fase 6: Estrelas cadentes, morcegos noturnos e coruja real
        self.shooting_star = {"active": False, "x": 0.0, "y": 0.0, "vx": 0.0, "vy": 0.0, "life": 0.0, "cd": 3.5}
        self.owl = {"x": int(self.w * 0.20), "y": self.fence_y - 82, "blink": 0.0, "blink_cd": 2.4}

    def update(self, dt, stage_idx):
        self.t += dt
        self.windmill_angle = (self.windmill_angle + 0.85 * dt) % (math.pi * 2.0)

        if stage_idx == 0:
            # Atualiza Vaquinha
            c = self.cow
            c["timer"] -= dt
            if c["state"] == "WALK":
                c["x"] += c["vx"] * dt
                if c["x"] < self.w * 0.455:
                    c["x"] = self.w * 0.455
                    c["vx"] = abs(c["vx"])
                    c["facing_right"] = True
                elif c["x"] > self.w * 0.585:
                    c["x"] = self.w * 0.585
                    c["vx"] = -abs(c["vx"])
                    c["facing_right"] = False
                if c["timer"] <= 0:
                    c["state"] = "GRAZE"
                    c["timer"] = random.uniform(2.2, 4.0)
            else:
                if c["timer"] <= 0:
                    c["state"] = "WALK"
                    c["timer"] = random.uniform(3.5, 6.5)
                    if random.random() < 0.4:
                        c["vx"] = -c["vx"]
                        c["facing_right"] = c["vx"] >= 0

            # Atualiza Pássaros (voam e pousam nas árvores/celeiro!)
            for b in self.birds:
                b["phase"] += dt * 11.0
                b["timer"] -= dt
                if b["state"] == "FLY":
                    if b["target"] is not None:
                        tx, ty = b["target"]
                        dx, dy = tx - b["x"], ty - b["y"]
                        d = math.hypot(dx, dy)
                        if d < 10.0:
                            b["x"], b["y"] = float(tx), float(ty)
                            b["state"] = "PERCHED"
                            b["timer"] = random.uniform(2.2, 5.2)
                            b["target"] = None
                        else:
                            spd = 95.0
                            b["vx"] = (dx / d) * spd
                            b["vy"] = (dy / d) * spd
                            b["x"] += b["vx"] * dt
                            b["y"] += b["vy"] * dt
                    else:
                        b["x"] += b["vx"] * dt
                        b["y"] += (b["vy"] + math.sin(b["phase"] * 0.35) * 20.0) * dt
                        if b["x"] < -30:
                            b["x"] = self.w + 25
                        elif b["x"] > self.w + 30:
                            b["x"] = -25
                        b["y"] = max(110.0, min(self.fence_y - 130.0, b["y"]))
                        if b["timer"] <= 0:
                            b["target"] = random.choice(self.perches_s1)
                            b["timer"] = 6.0
                else:
                    if b["timer"] <= 0:
                        b["state"] = "FLY"
                        b["vx"] = random.choice([-1, 1]) * random.uniform(65, 105)
                        b["vy"] = random.uniform(-35, -14)
                        b["timer"] = random.uniform(3.0, 6.5)

        elif stage_idx == 1:
            for bf in self.butterflies:
                bf["phase"] += dt * 13.0
                if bf["rest_timer"] > 0:
                    bf["rest_timer"] -= dt
                    continue
                bf["x"] += bf["vx"] * dt
                bf["y"] += (bf["vy"] + math.sin(bf["phase"] * 0.4) * 32.0) * dt
                if bf["x"] < 60 or bf["x"] > self.w - 60:
                    bf["vx"] = -bf["vx"]
                if bf["y"] < 180 or bf["y"] > self.fence_y - 45:
                    bf["vy"] = -bf["vy"]
                if random.random() < 0.004:
                    bf["rest_timer"] = random.uniform(1.0, 2.4)
            fr = self.frog
            if fr["wait"] > 0:
                fr["wait"] -= dt
                fr["hop_t"] = 0.0
            else:
                fr["hop_t"] += dt * 4.5
                fr["x"] += fr["vx"] * dt
                if fr["hop_t"] >= 1.0:
                    fr["hop_t"] = 0.0
                    fr["wait"] = random.uniform(1.2, 2.5)
                    if fr["x"] < self.w * 0.18 or fr["x"] > self.w * 0.82 or random.random() < 0.35:
                        fr["vx"] = -fr["vx"]

        elif stage_idx == 2:
            for sb in self.sunset_birds:
                sb["phase"] += dt * 7.5
                sb["x"] += sb["spd"] * dt
                sb["y"] += math.sin(sb["phase"] * 0.4) * 10.0 * dt
                if sb["x"] > self.w + 40:
                    sb["x"] = -40
                    sb["y"] = random.uniform(140, self.fence_y - 190)

        elif stage_idx == 3:
            for sm in self.volcano_smoke:
                sm["y"] -= sm["vy"] * dt
                sm["x"] += math.sin(self.t * 1.5 + sm["r"]) * 12.0 * dt
                sm["r"] += 7.0 * dt
                sm["alpha"] -= 32.0 * dt
                if sm["alpha"] <= 8:
                    sm["x"] = sm["base_x"] + random.uniform(-16, 16)
                    sm["y"] = sm["base_y"]
                    sm["r"] = random.uniform(10, 18)
                    sm["alpha"] = random.uniform(95, 145)
            for lb in self.lava_bubbles:
                lb["t"] = (lb["t"] + dt) % 2.4
            for fb in self.fire_bats:
                fb["phase"] += dt * 12.0
                fb["x"] += fb["vx"] * dt
                fb["y"] += math.sin(fb["phase"] * 0.5) * 28.0 * dt
                if fb["x"] < -30:
                    fb["x"] = self.w + 25
                elif fb["x"] > self.w + 30:
                    fb["x"] = -25

        elif stage_idx == 4:
            for rb in self.root_bugs:
                rb["x"] += rb["vx"] * dt
                if rb["x"] < 80 or rb["x"] > self.w - 80:
                    rb["vx"] = -rb["vx"]

        elif stage_idx == 5:
            ss = self.shooting_star
            if ss["active"]:
                ss["x"] += ss["vx"] * dt
                ss["y"] += ss["vy"] * dt
                ss["life"] -= dt
                if ss["life"] <= 0:
                    ss["active"] = False
                    ss["cd"] = random.uniform(4.5, 9.0)
            else:
                ss["cd"] -= dt
                if ss["cd"] <= 0:
                    ss["active"] = True
                    ss["x"] = random.uniform(self.w * 0.2, self.w * 0.85)
                    ss["y"] = random.uniform(95, 220)
                    ss["vx"] = -random.uniform(420, 620)
                    ss["vy"] = random.uniform(130, 220)
                    ss["life"] = 0.65
            for fb in self.fire_bats:
                fb["phase"] += dt * 11.0
                fb["x"] += fb["vx"] * dt
                fb["y"] += math.sin(fb["phase"] * 0.45) * 22.0 * dt
                if fb["x"] < -30:
                    fb["x"] = self.w + 25
                elif fb["x"] > self.w + 30:
                    fb["x"] = -25
            owl = self.owl
            owl["blink_cd"] -= dt
            if owl["blink_cd"] <= 0:
                owl["blink"] = 0.22
                owl["blink_cd"] = random.uniform(2.0, 4.5)
            elif owl["blink"] > 0:
                owl["blink"] = max(0.0, owl["blink"] - dt)

    def draw(self, surface, stage_idx):
        if stage_idx == 0:
            # 1. Pás giratórias do moinho à direita (exatamente no centro do moinho do mapa!)
            hub_x = self.w - int(self.w * 0.145)
            hub_y = self.fence_y - 44 - 74
            for k in range(4):
                ang = self.windmill_angle + k * (math.pi * 0.5)
                ex = hub_x + int(math.cos(ang) * 44)
                ey = hub_y + int(math.sin(ang) * 44)
                px = -math.sin(ang) * 7
                py = math.cos(ang) * 7
                poly = [
                    (hub_x, hub_y),
                    (ex, ey),
                    (int(ex + px), int(ey + py)),
                    (int(hub_x + px * 0.5), int(hub_y + py * 0.5)),
                ]
                pygame.draw.polygon(surface, (238, 224, 192), poly)
                pygame.draw.polygon(surface, COL_OUTLINE, poly, 2)
                pygame.draw.line(surface, (118, 72, 36), (hub_x, hub_y), (ex, ey), 3)
            pygame.draw.circle(surface, COL_OUTLINE, (hub_x, hub_y), 7)
            pygame.draw.circle(surface, COL_GOLD, (hub_x, hub_y), 4)

            # 2. Vaquinha pixel art andando e pastando na colina!
            c = self.cow
            pack = self.cow_sprites["right" if c["facing_right"] else "left"]
            if c["state"] == "GRAZE":
                spr = pack["graze"]
            else:
                spr = pack["walk"][int(self.t * 4.5) % 2]
            surface.blit(spr, spr.get_rect(midbottom=(int(c["x"]), int(c["y"]))))

            # 3. Pássaros voando e pousando no fundo!
            for b in self.birds:
                bx, by = int(b["x"]), int(b["y"])
                col = b["color"]
                if b["state"] == "PERCHED":
                    pygame.draw.rect(surface, COL_OUTLINE, (bx - 5, by - 5, 10, 7))
                    pygame.draw.rect(surface, col, (bx - 4, by - 4, 8, 5))
                    pygame.draw.rect(surface, COL_GOLD, (bx + 4, by - 3, 3, 2))
                else:
                    flap = int(math.sin(b["phase"]) * 5)
                    pygame.draw.line(surface, COL_OUTLINE, (bx - 7, by - flap), (bx, by), 4)
                    pygame.draw.line(surface, COL_OUTLINE, (bx + 7, by - flap), (bx, by), 4)
                    pygame.draw.line(surface, col, (bx - 6, by - flap), (bx, by), 2)
                    pygame.draw.line(surface, col, (bx + 6, by - flap), (bx, by), 2)

        elif stage_idx == 1:
            # Borboletas na estufa
            for bf in self.butterflies:
                bx, by = int(bf["x"]), int(bf["y"])
                w_sz = 3 if bf["rest_timer"] > 0 else (2 + int(abs(math.sin(bf["phase"])) * 4))
                pygame.draw.rect(surface, COL_OUTLINE, (bx - w_sz - 1, by - 3, w_sz * 2 + 3, 6))
                pygame.draw.rect(surface, bf["color"], (bx - w_sz, by - 2, w_sz, 4))
                pygame.draw.rect(surface, bf["color"], (bx + 1, by - 2, w_sz, 4))
            # Sapinho saltitando no fundo
            fr = self.frog
            hop_y = -int(math.sin(fr["hop_t"] * math.pi) * 20) if fr["hop_t"] > 0 else 0
            spr = self.frog_sprites["hop" if hop_y < -4 else "idle"]
            surface.blit(spr, spr.get_rect(midbottom=(int(fr["x"]), int(fr["y"]) + hop_y)))

        elif stage_idx == 2:
            # Pássaros em silhueta cruzando o pôr do sol + espantalho balançando
            for sb in self.sunset_birds:
                bx, by = int(sb["x"]), int(sb["y"])
                fl = int(math.sin(sb["phase"]) * 4)
                pygame.draw.line(surface, (48, 22, 48), (bx - 7, by - fl), (bx, by), 2)
                pygame.draw.line(surface, (48, 22, 48), (bx + 7, by - fl), (bx, by), 2)
            # Espantalho na colina balançando suavemente
            sx = int(self.w * 0.72)
            sy = self.fence_y - 26
            sway = int(math.sin(self.t * 2.2) * 4)
            pygame.draw.line(surface, (62, 30, 42), (sx, sy), (sx + sway, sy - 42), 4)
            pygame.draw.line(surface, (62, 30, 42), (sx - 16 + sway, sy - 26), (sx + 16 + sway, sy - 26), 4)
            pygame.draw.circle(surface, (198, 128, 62), (sx + sway, sy - 42), 8)
            pygame.draw.rect(surface, (82, 42, 34), (sx - 12 + sway, sy - 50, 24, 5))

        elif stage_idx == 3:
            # Fumaça vulcânica, bolhas de lava e morcegos de fogo
            for sm in self.volcano_smoke:
                r = int(sm["r"])
                al = max(0, min(255, int(sm["alpha"])))
                if r > 2 and al > 6:
                    ss = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
                    pygame.draw.circle(ss, (64, 46, 52, al), (r + 1, r + 1), r)
                    surface.blit(ss, (int(sm["x"]) - r, int(sm["y"]) - r))
            for lb in self.lava_bubbles:
                r = int(3 + math.sin((lb["t"] / 2.4) * math.pi) * 7)
                if r > 3:
                    pygame.draw.circle(surface, (255, 198, 58), (int(lb["x"]), int(lb["y"])), r)
                    pygame.draw.circle(surface, (255, 112, 34), (int(lb["x"]), int(lb["y"])), r, 2)
            for fb in self.fire_bats:
                bx, by = int(fb["x"]), int(fb["y"])
                fl = int(math.sin(fb["phase"]) * 5)
                pygame.draw.line(surface, (255, 118, 42), (bx - 8, by - fl), (bx, by), 3)
                pygame.draw.line(surface, (255, 118, 42), (bx + 8, by - fl), (bx, by), 3)

        elif stage_idx == 4:
            # Cogumelos bioluminescentes pulsando + besourinhos andando nas raízes
            for mx in range(140, self.w - 100, 260):
                my = self.fence_y - 16
                glow = int(85 + 75 * abs(math.sin(self.t * 2.5 + mx * 0.01)))
                gs = pygame.Surface((32, 32), pygame.SRCALPHA)
                pygame.draw.circle(gs, (72, 236, 214, glow), (16, 16), 14)
                surface.blit(gs, (mx - 16, my - 22))
                pygame.draw.rect(surface, (214, 198, 162), (mx - 3, my - 10, 6, 10))
                pygame.draw.ellipse(surface, COL_CYAN, (mx - 10, my - 18, 20, 10))
            for rb in self.root_bugs:
                bx, by = int(rb["x"]), int(rb["y"])
                pygame.draw.rect(surface, COL_OUTLINE, (bx - 4, by - 3, 8, 6))
                pygame.draw.rect(surface, rb["color"], (bx - 3, by - 2, 6, 4))

        elif stage_idx == 5:
            # Estrela cadente + morcegos noturnos + coruja real empoleirada piscando
            ss = self.shooting_star
            if ss["active"]:
                x1, y1 = int(ss["x"]), int(ss["y"])
                x2, y2 = int(ss["x"] - ss["vx"] * 0.08), int(ss["y"] - ss["vy"] * 0.08)
                pygame.draw.line(surface, COL_GOLD, (x1, y1), (x2, y2), 3)
                pygame.draw.circle(surface, COL_WHITE, (x1, y1), 3)
            for fb in self.fire_bats:
                bx, by = int(fb["x"]), int(fb["y"])
                fl = int(math.sin(fb["phase"]) * 5)
                pygame.draw.line(surface, (42, 28, 66), (bx - 8, by - fl), (bx, by), 3)
                pygame.draw.line(surface, (42, 28, 66), (bx + 8, by - fl), (bx, by), 3)
            # Coruja Real empoleirada
            ox, oy = int(self.owl["x"]), int(self.owl["y"])
            pygame.draw.rect(surface, COL_OUTLINE, (ox - 9, oy - 16, 18, 18))
            pygame.draw.rect(surface, (118, 86, 136), (ox - 8, oy - 15, 16, 16))
            if self.owl["blink"] <= 0:
                pygame.draw.rect(surface, COL_GOLD, (ox - 5, oy - 11, 3, 3))
                pygame.draw.rect(surface, COL_GOLD, (ox + 2, oy - 11, 3, 3))
