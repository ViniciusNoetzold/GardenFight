import math
import random
import pygame

from meta_progression import get_meta_bonuses
from pixel_art import (
    COL_CREAM,
    COL_CYAN,
    COL_GOLD,
    COL_GREEN_LIGHT,
    COL_MUTED,
    COL_OUTLINE,
    COL_PURPLE,
    COL_RED_LIGHT,
    COL_WHITE,
    COL_WOOD_DARK,
    COL_WOOD_LIGHT,
    COL_WOOD_MID,
    _render_pixel_grid,
    draw_pixel_button,
    draw_text_outlined,
    draw_wooden_panel,
    make_chest_sprite,
)
from upgrades import (
    ALL_CARDS_BY_ID,
    EVOLUTION_BY_ID,
    EVOLUTION_DEFS,
    RARITY_STYLES,
    RECIPE_BY_PART,
    UPGRADE_BY_ID,
    UPGRADE_DEFS,
)


def _make_spoils_icon(scale=4):
    grid = [
        "...OO...",
        "..OYYO..",
        ".OYWWYO.",
        "OYYYYYYO",
        "OYYDDYYO",
        ".OYYYYO.",
        "..OYYO..",
        "...OO...",
    ]
    return _render_pixel_grid(
        grid,
        {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE, "D": (196, 134, 24)},
        scale=scale,
    )


class ArenaChest:
    """Baú brilhante que cai na arena após derrotar Elites ou Chefes."""

    def __init__(self, x, y, is_boss=False, after_callback=None):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-65.0, 65.0) if not is_boss else 0.0
        self.vy = -260.0 if not is_boss else -140.0
        self.is_boss = bool(is_boss)
        self.after_callback = after_callback
        self.age = 0.0
        self.landed = False
        self.bob_phase = random.uniform(0.0, math.tau)

    def update(self, dt, ground_y, width, platforms=None):
        self.age += dt
        if self.landed:
            return
        prev_y = self.y
        self.x += self.vx * dt
        self.vx *= max(0.0, 1.0 - 4.0 * dt)
        self.x = max(90.0, min(float(width - 90), self.x))

        self.vy = min(620.0, self.vy + 980.0 * dt)
        self.y += self.vy * dt

        if platforms:
            for plat in platforms:
                if plat.rect.left - 12 <= self.x <= plat.rect.right + 12:
                    if self.vy >= 0 and prev_y <= plat.rect.top + 12 and self.y >= plat.rect.top:
                        self.y = float(plat.rect.top)
                        self.vy = 0.0
                        self.vx = 0.0
                        self.landed = True
                        return
                    if plat.rect.top <= self.y <= plat.rect.bottom:
                        self.y = float(plat.rect.top)
                        self.vy = 0.0
                        self.vx = 0.0
                        self.landed = True
                        return

        if self.y >= ground_y:
            self.y = float(ground_y)
            self.vy = 0.0
            self.vx = 0.0
            self.landed = True

    def get_rect(self):
        return pygame.Rect(int(self.x - 36), int(self.y - 68), 72, 72)

    def draw(self, surface, sprite, font_small, t_now, animations_enabled=True):
        bob = math.sin(t_now * 5.0 + self.bob_phase) * 4.0 if (self.landed and animations_enabled) else 0.0
        cy = int(self.y - 18 + bob)
        cx = int(self.x)

        beam_col = COL_GOLD if self.is_boss else COL_PURPLE
        beam_w = 56 if self.is_boss else 42
        beam_h = 260 if self.is_boss else 190
        beam = pygame.Surface((beam_w, beam_h), pygame.SRCALPHA)
        alpha_beam = int(42 + (math.sin(t_now * 6.0) * 18 if animations_enabled else 0))
        pygame.draw.rect(beam, (*beam_col, alpha_beam), (0, 0, beam_w, beam_h))
        pygame.draw.rect(beam, (*COL_WHITE, alpha_beam // 2), (beam_w // 4, 0, beam_w // 2, beam_h))
        surface.blit(beam, (cx - beam_w // 2, cy - beam_h + 12))

        pulse = int(28 + (math.sin(t_now * 7.0 + self.bob_phase) * 5 if animations_enabled else 0))
        aura = pygame.Surface((pulse * 2 + 6, pulse * 2 + 6), pygame.SRCALPHA)
        pygame.draw.circle(aura, (*beam_col, 95), (pulse + 3, pulse + 3), pulse)
        pygame.draw.circle(aura, (*COL_GOLD, 190), (pulse + 3, pulse + 3), pulse, 2)
        surface.blit(aura, (cx - pulse - 3, cy - pulse - 3))

        spr_rect = sprite.get_rect(midbottom=(cx, int(self.y + bob)))
        surface.blit(sprite, spr_rect)

        lbl = "BAÚ DO CHEFE!" if self.is_boss else "BAÚ ELITE!"
        lbl_col = COL_GOLD if self.is_boss else (228, 178, 255)
        draw_text_outlined(surface, lbl, font_small, lbl_col, (cx, spr_rect.top - 12), center=True, offset=1)


class ChestRouletteUI:
    """Roleta animada estilo Vampire Survivors ao abrir um Baú de Elite ou Chefe."""

    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        self.chest_closed = make_chest_sprite(scale=5, opened=False)
        self.chest_opened = make_chest_sprite(scale=5, opened=True)
        self.spoils_icon = _make_spoils_icon(scale=4)

        self.icons = {u["id"]: u["icon_fn"]() for u in UPGRADE_DEFS}
        for e in EVOLUTION_DEFS:
            self.icons[e["id"]] = e["icon_fn"]()
        self.icons["bonus_spoils"] = _make_spoils_icon(scale=4)

        self.phase = "SPINNING"  # SPINNING -> REVEAL
        self.rewards = []
        self.spoils_bonus = 0
        self.is_boss = False
        self.after_callback = None
        self.applied = False
        self.elapsed = 0.0
        self.reveal_time = 0.0
        self.spin_duration = 2.1
        self.reel_items = []
        self.reel_target_idx = 30
        self.spin_pos = 0.0
        self.flash_alpha = 0.0
        self.pending_evo = None
        self.sparkles = []
        self.last_tick_idx = -1
        self.confetti = []

    def roll_rewards(self, build, meta, is_boss=False, skin_spoils_mult=1.0):
        """
        Sorteia 1, 2 ou 3 recompensas + chuva de Espólios.
        Funde Uniões de Ataque (2 Ataques MÁX + Passiva catalisadora) ou Relíquias Supremas
        com prioridade garantida, liberando 1 espaço da respectiva categoria!
        """
        if is_boss:
            tier = random.choices([1, 2, 3], weights=[22, 46, 32], k=1)[0]
        else:
            tier = random.choices([1, 2, 3], weights=[58, 30, 12], k=1)[0]

        meta_b = get_meta_bonuses(meta) if meta else {"rare_luck_mult": 1.0, "spoils_mult": 1.0}
        rare_luck = meta_b.get("rare_luck_mult", 1.0)
        spoils_mult = meta_b.get("spoils_mult", 1.0) * float(skin_spoils_mult)

        sim_levels = dict(build.levels)
        sim_evos = set(build.evolutions)
        sim_consumed = set(build.consumed_upgrades)
        max_atk = getattr(build, "MAX_ATTACK_SLOTS", 5)
        max_pas = getattr(build, "MAX_PASSIVE_SLOTS", 5)

        def _sim_free_for_cat(cat):
            if cat == "ATTACK":
                used = sum(1 for u in sim_levels if UPGRADE_BY_ID[u]["category"] == "ATTACK")
                used += sum(1 for e in sim_evos if EVOLUTION_BY_ID[e]["category"] == "ATTACK")
                return max(0, max_atk - used)
            used = sum(1 for u in sim_levels if UPGRADE_BY_ID[u]["category"] == "PASSIVE")
            used += sum(1 for e in sim_evos if EVOLUTION_BY_ID[e]["category"] == "PASSIVE")
            return max(0, max_pas - used)

        def _sim_is_maxed(uid):
            cfg = UPGRADE_BY_ID.get(uid)
            return bool(cfg) and sim_levels.get(uid, 0) >= cfg["max_level"]

        chosen = []
        chosen_ids = set()

        # Prioridade 1: Fusões prontas (Ataque+Ataque+Passiva ou Relíquia Suprema) garantidas primeiro!
        while len(chosen) < tier:
            ready_evos = []
            for e in EVOLUTION_DEFS:
                if e["id"] in sim_evos:
                    continue
                if not (_sim_is_maxed(e["primary"]) and _sim_is_maxed(e["partner"])):
                    continue
                cat_id = e.get("catalyst")
                if cat_id and sim_levels.get(cat_id, 0) < 1 and cat_id not in sim_consumed:
                    continue
                ready_evos.append(e)
            if not ready_evos:
                break
            evo_pick = random.choice(ready_evos)
            evo_card = dict(evo_pick)
            evo_card["_freed_slot"] = True
            evo_card["_freed_cat"] = evo_pick["category"]
            chosen.append(evo_card)
            chosen_ids.add(evo_pick["id"])
            sim_evos.add(evo_pick["id"])
            for part in (evo_pick["primary"], evo_pick["partner"]):
                sim_levels.pop(part, None)
                sim_consumed.add(part)

        # Prioridade 2: Cartas base elegíveis (respeitando 5 Ataques + 5 Passivas e itens já fundidos)
        evo_in_chest = any(r.get("is_evolution") for r in chosen)
        while len(chosen) < tier:
            pool = [
                u
                for u in UPGRADE_DEFS
                if u["id"] not in chosen_ids
                and u["id"] not in sim_consumed
                and sim_levels.get(u["id"], 0) < u["max_level"]
                and (u["id"] in sim_levels or (not evo_in_chest and _sim_free_for_cat(u["category"]) > 0))
            ]
            if not pool:
                break
            weights = []
            for u in pool:
                uid = u["id"]
                w = float(RARITY_STYLES[u["rarity"]]["weight"])
                if u["rarity"] != "COMUM" and rare_luck > 1.0:
                    w *= rare_luck
                cur_lv = sim_levels.get(uid, 0)
                if cur_lv > 0:
                    w *= 2.0
                for evo in RECIPE_BY_PART.get(uid, ()):
                    if evo["id"] in sim_evos:
                        continue
                    cat_id = evo.get("catalyst")
                    if uid == cat_id:
                        if sim_levels.get(evo["primary"], 0) > 0 or sim_levels.get(evo["partner"], 0) > 0:
                            w *= 2.8
                    else:
                        other = evo["partner"] if evo["primary"] == uid else evo["primary"]
                        if other not in sim_consumed and sim_levels.get(other, 0) > 0:
                            w *= 2.6
                weights.append(w)
            pick = random.choices(pool, weights=weights, k=1)[0]
            prev_lv = sim_levels.get(pick["id"], 0)
            next_lv = prev_lv + 1
            card = dict(pick)
            card["_from_lv"] = prev_lv
            card["_to_lv"] = next_lv
            chosen.append(card)
            chosen_ids.add(pick["id"])
            sim_levels[pick["id"]] = next_lv

        # Fallback caso todos os espaços elegíveis estejam cheios e no máximo
        while len(chosen) < tier:
            chosen.append(
                {
                    "id": "bonus_spoils",
                    "name": "Tesouro Extra",
                    "rarity": "LENDÁRIO",
                    "is_bonus": True,
                    "spoils_extra": 45,
                    "lines": ["Espaços no máximo!", "+45 Espólios extras!"],
                }
            )

        base_spoils = random.randint(26, 50) if is_boss else random.randint(12, 24)
        tier_mult = {1: 1.0, 2: 1.5, 3: 2.2}[tier]
        spoils_bonus = max(1, int(round(base_spoils * tier_mult * spoils_mult)))
        return chosen, spoils_bonus

    def open(self, rewards, spoils_bonus, is_boss=False, after_callback=None):
        self.rewards = list(rewards)
        self.spoils_bonus = int(spoils_bonus)
        self.is_boss = bool(is_boss)
        self.after_callback = after_callback
        self.applied = False
        self.phase = "SPINNING"
        self.elapsed = 0.0
        self.reveal_time = 0.0
        self.spin_duration = 2.0 if len(self.rewards) <= 1 else 2.6
        self.last_tick_idx = -1
        self.confetti = []
        self.sparkles = []
        self.flash_alpha = 0.0
        self.pending_evo = next((r for r in self.rewards if r.get("is_evolution")), None)

        # Fita estilo máquina caça-níquel com parada exata no índice 30 (+ 3 sobras à direita)
        all_pool = [u["id"] for u in UPGRADE_DEFS] + [e["id"] for e in EVOLUTION_DEFS]
        self.reel_target_idx = 30
        self.reel_items = [random.choice(all_pool) for _ in range(34)]
        if self.rewards:
            self.reel_items[self.reel_target_idx] = self.rewards[0]["id"]
        self.spin_pos = 0.0

    def _spawn_confetti(self):
        count = 110 if len(self.rewards) >= 3 else (82 if len(self.rewards) == 2 else 60)
        palette = [COL_GOLD, COL_CYAN, COL_GREEN_LIGHT, COL_RED_LIGHT, COL_PURPLE, COL_WHITE]
        cx = self.width // 2
        cy = 240
        self.confetti = []
        for _ in range(count):
            ang = random.uniform(-math.pi * 0.95, -math.pi * 0.05)
            spd = random.uniform(180.0, 560.0)
            self.confetti.append(
                {
                    "x": float(cx + random.randint(-45, 45)),
                    "y": float(cy + random.randint(-18, 18)),
                    "vx": math.cos(ang) * spd + random.uniform(-60, 60),
                    "vy": math.sin(ang) * spd - random.uniform(40, 140),
                    "col": random.choice(palette),
                    "size": random.choice([5, 6, 7, 8]),
                    "life": random.uniform(1.4, 2.6),
                    "max_life": 2.6,
                    "phase": random.uniform(0, math.tau),
                }
            )

    def _trigger_reveal(self):
        self.phase = "REVEAL"
        self.reveal_time = 0.0
        self.spin_pos = float(self.reel_target_idx)
        self.flash_alpha = 200.0
        self._spawn_confetti()

    def skip_or_confirm(self):
        if self.phase == "SPINNING":
            if self.elapsed > 0.25:
                self._trigger_reveal()
                return "JUST_REVEALED"
            return None
        if self.phase == "REVEAL" and self.reveal_time > 0.35:
            return "CLOSE"
        return None

    def update(self, dt, sfx=None):
        if self.phase == "SPINNING":
            self.elapsed += dt
            u = min(1.0, self.elapsed / max(0.1, self.spin_duration))
            eased = 1.0 - (1.0 - u) ** 3
            self.spin_pos = eased * self.reel_target_idx
            step_idx = min(self.reel_target_idx, int(round(self.spin_pos)))
            if step_idx != self.last_tick_idx:
                self.last_tick_idx = step_idx
                if sfx is not None and u < 0.985:
                    sfx.play("chest_tick")
            if len(self.sparkles) < 28 and random.random() < (0.35 + 0.55 * u):
                self.sparkles.append(
                    {
                        "x": float(self.width // 2 + random.randint(-46, 46)),
                        "y": float(190 + random.randint(-12, 16)),
                        "vx": random.uniform(-45.0, 45.0),
                        "vy": random.uniform(-110.0, -45.0),
                        "life": random.uniform(0.35, 0.75),
                        "col": COL_GOLD if (self.pending_evo or random.random() < 0.65) else COL_CYAN,
                    }
                )
            for sp in self.sparkles[:]:
                sp["x"] += sp["vx"] * dt
                sp["y"] += sp["vy"] * dt
                sp["life"] -= dt
                if sp["life"] <= 0:
                    self.sparkles.remove(sp)
            if self.elapsed >= self.spin_duration:
                self._trigger_reveal()
                return "JUST_REVEALED"
        else:
            self.reveal_time += dt
            if self.flash_alpha > 0.0:
                self.flash_alpha = max(0.0, self.flash_alpha - 560.0 * dt)
            for c in self.confetti[:]:
                c["phase"] += dt * 10.0
                c["vy"] += 480.0 * dt
                c["x"] += (c["vx"] + math.sin(c["phase"]) * 38.0) * dt
                c["y"] += c["vy"] * dt
                c["life"] -= dt
                if c["life"] <= 0:
                    self.confetti.remove(c)
        return None

    def get_collect_rect(self):
        return pygame.Rect(self.width // 2 - 165, 608, 330, 50)

    def handle_event(self, evento, to_virtual_pos):
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
            return self.skip_or_confirm()
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = to_virtual_pos(evento.pos)
            if self.phase == "SPINNING":
                return self.skip_or_confirm()
            if self.phase == "REVEAL":
                if self.get_collect_rect().collidepoint(pos) or self.reveal_time > 0.6:
                    return self.skip_or_confirm()
        return None

    def draw(self, surface, fonts, mouse_pos=None, animations_enabled=True):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((8, 6, 14, 218))
        surface.blit(dim, (0, 0))

        t = pygame.time.get_ticks() / 1000.0
        panel = pygame.Rect(90, 38, self.width - 180, self.height - 76)
        has_evo = any(r.get("is_evolution") for r in self.rewards)
        border_col = (255, 138, 66) if has_evo else (COL_GOLD if (len(self.rewards) >= 2 or self.is_boss) else COL_PURPLE)
        draw_wooden_panel(surface, panel, bg_alpha=244, border_color=border_col)

        # Raios solares girando atrás do baú
        cx_beam, cy_beam = self.width // 2, 186
        if animations_enabled:
            beam_surf = pygame.Surface((420, 280), pygame.SRCALPHA)
            bcx, bcy = 210, 140
            ray_col = (255, 148, 72) if has_evo else (COL_GOLD if (self.phase == "REVEAL" or self.is_boss) else COL_PURPLE)
            ray_cnt = 12 if self.phase == "REVEAL" else 8
            for i in range(ray_cnt):
                a0 = math.radians(t * (38.0 if self.phase == "REVEAL" else 28.0) + i * (360.0 / ray_cnt))
                a1 = a0 + math.radians(14)
                pts = [
                    (bcx, bcy),
                    (bcx + math.cos(a0) * 195, bcy + math.sin(a0) * 195),
                    (bcx + math.cos(a1) * 195, bcy + math.sin(a1) * 195),
                ]
                pygame.draw.polygon(beam_surf, (*ray_col, 38 if self.phase == "REVEAL" else 28), pts)
            surface.blit(beam_surf, (cx_beam - bcx, cy_beam - bcy))

        if self.phase == "SPINNING":
            title = ">> FORJA DE FUSÃO! <<" if self.pending_evo else (">> BAÚ DO CHEFE! <<" if self.is_boss else ">> BAÚ DO TESOURO! <<")
            subtitle = "Fusão de nível máximo detectada!" if self.pending_evo else "Sorteando recompensas da horta..."
            title_col = (255, 168, 74) if self.pending_evo else COL_GOLD
        else:
            if len(self.rewards) >= 3:
                title = "!! JACKPOT TRIPLO !!"
                title_col = COL_GOLD
            elif len(self.rewards) == 2:
                title = ">> BAÚ DUPLO! <<"
                title_col = COL_GOLD
            elif has_evo:
                title = ">> FUSÃO FORJADA! <<"
                title_col = (255, 148, 78)
            else:
                title = "TESOURO COLETADO!"
                title_col = COL_GREEN_LIGHT
            subtitle = "Fusão forjada e +1 espaço liberado!" if has_evo else "Confira seus espólios e poderes!"

        draw_text_outlined(surface, title, fonts["title"], title_col, (self.width // 2, 76), center=True)
        draw_text_outlined(surface, subtitle, fonts["body"], COL_CREAM, (self.width // 2, 112), center=True, offset=1)

        # Baú animado no topo-centro (+ estrelas do tier ao lado na revelação)
        chest_spr = self.chest_closed if self.phase == "SPINNING" else self.chest_opened
        u_spin = min(1.0, self.elapsed / max(0.1, self.spin_duration))
        shake_amp = 2.5 + 4.5 * u_spin
        wobble_x = int(math.sin(t * 32.0) * shake_amp) if (self.phase == "SPINNING" and animations_enabled) else 0
        wobble_y = int(abs(math.sin(t * 16.0)) * -(3.0 + 4.0 * u_spin)) if (self.phase == "SPINNING" and animations_enabled) else 0
        surface.blit(chest_spr, chest_spr.get_rect(center=(cx_beam + wobble_x, cy_beam + wobble_y)))

        if self.phase == "SPINNING":
            for sp in self.sparkles:
                sz = 4
                pygame.draw.rect(surface, COL_OUTLINE, (int(sp["x"]) - 1, int(sp["y"]) - 1, sz + 2, sz + 2))
                pygame.draw.rect(surface, sp["col"], (int(sp["x"]), int(sp["y"]), sz, sz))

            # Faixa de receita quando há uma Fusão/União garantida no baú
            if self.pending_evo is not None:
                p_id = self.pending_evo["primary"]
                s_id = self.pending_evo["partner"]
                c_id = self.pending_evo.get("catalyst")
                forge_w = 500 if c_id else 440
                forge_box = pygame.Rect(self.width // 2 - forge_w // 2, 228, forge_w, 38)
                pygame.draw.rect(surface, (46, 20, 18), forge_box)
                pygame.draw.rect(surface, COL_GOLD, forge_box, 2)
                spr_p = pygame.transform.scale(self.icons.get(p_id, self.spoils_icon), (26, 26))
                spr_s = pygame.transform.scale(self.icons.get(s_id, self.spoils_icon), (26, 26))
                spr_e = pygame.transform.scale(self.icons.get(self.pending_evo["id"], self.spoils_icon), (28, 28))
                if c_id:
                    spr_c = pygame.transform.scale(self.icons.get(c_id, self.spoils_icon), (26, 26))
                    surface.blit(spr_p, spr_p.get_rect(center=(forge_box.centerx - 144, forge_box.centery)))
                    draw_text_outlined(surface, "+", fonts["hud"], COL_GOLD, (forge_box.centerx - 114, forge_box.centery), center=True, offset=1)
                    surface.blit(spr_s, spr_s.get_rect(center=(forge_box.centerx - 84, forge_box.centery)))
                    draw_text_outlined(surface, "+", fonts["hud"], COL_CYAN, (forge_box.centerx - 54, forge_box.centery), center=True, offset=1)
                    surface.blit(spr_c, spr_c.get_rect(center=(forge_box.centerx - 24, forge_box.centery)))
                    draw_text_outlined(surface, "->", fonts["hud"], COL_GOLD, (forge_box.centerx + 12, forge_box.centery), center=True, offset=1)
                    surface.blit(spr_e, spr_e.get_rect(center=(forge_box.centerx + 48, forge_box.centery)))
                    draw_text_outlined(surface, "UNIÃO!", fonts["small"], (255, 198, 92), (forge_box.centerx + 124, forge_box.centery), center=True, offset=1)
                else:
                    surface.blit(spr_p, spr_p.get_rect(center=(forge_box.centerx - 94, forge_box.centery)))
                    draw_text_outlined(surface, "+", fonts["hud"], COL_GOLD, (forge_box.centerx - 62, forge_box.centery), center=True, offset=1)
                    surface.blit(spr_s, spr_s.get_rect(center=(forge_box.centerx - 30, forge_box.centery)))
                    draw_text_outlined(surface, "->", fonts["hud"], COL_GOLD, (forge_box.centerx + 4, forge_box.centery), center=True, offset=1)
                    surface.blit(spr_e, spr_e.get_rect(center=(forge_box.centerx + 42, forge_box.centery)))
                    draw_text_outlined(surface, "FUSÃO!", fonts["small"], (255, 198, 92), (forge_box.centerx + 114, forge_box.centery), center=True, offset=1)

            # Janela da roleta caça-níquel com recorte (clip) e deslizamento contínuo
            reel_box = pygame.Rect(self.width // 2 - 320, 278, 640, 128)
            pygame.draw.rect(surface, (16, 12, 24), reel_box)
            pygame.draw.rect(surface, COL_OUTLINE, reel_box, 4)
            pygame.draw.rect(surface, COL_GOLD, reel_box.inflate(-6, -6), 2)

            reel_inner = reel_box.inflate(-10, -10)
            prev_clip = surface.get_clip()
            surface.set_clip(reel_inner)
            stride = 112
            tile_sz = 94
            for i, item_id in enumerate(self.reel_items):
                cx_tile = int(round(reel_box.centerx + (i - self.spin_pos) * stride))
                if cx_tile < reel_inner.left - tile_sz or cx_tile > reel_inner.right + tile_sz:
                    continue
                cfg = ALL_CARDS_BY_ID.get(item_id)
                rar_k = cfg["rarity"] if cfg else "COMUM"
                r_st = RARITY_STYLES.get(rar_k, RARITY_STYLES["COMUM"])
                tile_r = pygame.Rect(cx_tile - tile_sz // 2, reel_inner.centery - tile_sz // 2, tile_sz, tile_sz)
                pygame.draw.rect(surface, r_st["bg"], tile_r)
                pygame.draw.rect(surface, COL_OUTLINE, tile_r, 3)
                pygame.draw.rect(surface, r_st["color"], tile_r.inflate(-4, -4), 2)
                pygame.draw.rect(surface, r_st["color"], (tile_r.left + 3, tile_r.top + 3, tile_r.width - 6, 6))
                spr = self.icons.get(item_id, self.spoils_icon)
                scaled = pygame.transform.scale(spr, (62, 62))
                surface.blit(scaled, scaled.get_rect(center=(tile_r.centerx, tile_r.centery + 3)))

            # Vinheta lateral dentro da janela da roleta
            fade_w = 88
            fade_l = pygame.Surface((fade_w, reel_inner.height), pygame.SRCALPHA)
            fade_r = pygame.Surface((fade_w, reel_inner.height), pygame.SRCALPHA)
            for fx in range(fade_w):
                a_l = int(205 * (1.0 - fx / fade_w))
                a_r = int(205 * (fx / fade_w))
                pygame.draw.line(fade_l, (14, 10, 20, a_l), (fx, 0), (fx, reel_inner.height))
                pygame.draw.line(fade_r, (14, 10, 20, a_r), (fx, 0), (fx, reel_inner.height))
            surface.blit(fade_l, reel_inner.topleft)
            surface.blit(fade_r, (reel_inner.right - fade_w, reel_inner.top))
            surface.set_clip(prev_clip)

            # Moldura central iluminada e setas indicadoras
            center_frame = pygame.Rect(reel_box.centerx - 52, reel_box.centery - 52, 104, 104)
            pygame.draw.rect(surface, COL_GOLD, center_frame, 3)
            tri_top = [(reel_box.centerx - 10, reel_box.top - 4), (reel_box.centerx + 10, reel_box.top - 4), (reel_box.centerx, reel_box.top + 10)]
            tri_bot = [(reel_box.centerx - 10, reel_box.bottom + 4), (reel_box.centerx + 10, reel_box.bottom + 4), (reel_box.centerx, reel_box.bottom - 10)]
            pygame.draw.polygon(surface, COL_GOLD, tri_top)
            pygame.draw.polygon(surface, COL_OUTLINE, tri_top, 2)
            pygame.draw.polygon(surface, COL_GOLD, tri_bot)
            pygame.draw.polygon(surface, COL_OUTLINE, tri_bot, 2)

            # Nome ao vivo do item no ponteiro + barra de tensão
            cur_idx = max(0, min(len(self.reel_items) - 1, int(round(self.spin_pos))))
            cur_id = self.reel_items[cur_idx]
            cur_cfg = ALL_CARDS_BY_ID.get(cur_id)
            cur_name = cur_cfg["name"] if cur_cfg else "Tesouro"
            cur_col = RARITY_STYLES.get(cur_cfg["rarity"], RARITY_STYLES["COMUM"])["color"] if cur_cfg else COL_GOLD
            draw_text_outlined(surface, cur_name, fonts["hud"], cur_col, (self.width // 2, 428), center=True, offset=1)

            prog_bar = pygame.Rect(self.width // 2 - 190, 456, 380, 14)
            pygame.draw.rect(surface, (20, 16, 28), prog_bar)
            fill_w = int((prog_bar.width - 4) * u_spin)
            if fill_w > 0:
                pygame.draw.rect(surface, COL_GOLD if u_spin > 0.7 else COL_CYAN, (prog_bar.left + 2, prog_bar.top + 2, fill_w, prog_bar.height - 4))
            pygame.draw.rect(surface, COL_OUTLINE, prog_bar, 2)

            tier_hint = f"Recompensas sorteadas: {len(self.rewards)}x!" if len(self.rewards) > 1 else "Parando no prêmio da horta..."
            draw_text_outlined(surface, tier_hint, fonts["hud"], COL_GOLD, (self.width // 2, 502), center=True, offset=1)
            draw_text_outlined(
                surface,
                "[ESPAÇO / CLIQUE] PULAR",
                fonts["small"],
                COL_MUTED,
                (self.width // 2, 594),
                center=True,
                offset=1,
            )
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
        else:
            # Emblemas de estrelas pixel-art do Tier ao lado do baú aberto
            n = len(self.rewards)
            for side_x in (cx_beam - 96, cx_beam + 96):
                for si in range(n):
                    sx = side_x + (si - (n - 1) / 2.0) * 18
                    sy = cy_beam
                    pts_d = [(sx, sy - 7), (sx + 6, sy), (sx, sy + 7), (sx - 6, sy)]
                    pygame.draw.polygon(surface, COL_GOLD, pts_d)
                    pygame.draw.polygon(surface, COL_OUTLINE, pts_d, 2)

            # Cards das recompensas reveladas com entrada escalonada
            card_w = 290 if n <= 2 else 274
            card_h = 268
            gap = 24
            total_w = n * card_w + max(0, n - 1) * gap
            start_x = (self.width - total_w) // 2
            card_y = 250

            for i, rew in enumerate(self.rewards):
                is_evo = bool(rew.get("is_evolution", False))
                rarity = RARITY_STYLES.get(rew.get("rarity", "COMUM"), RARITY_STYLES["COMUM"])
                col = COL_GOLD if is_evo else rarity["color"]
                bg = rarity["bg"]

                raw_t = max(0.0, min(1.0, (self.reveal_time - i * 0.10) / 0.24))
                ease_pop = 1.0 - (1.0 - raw_t) ** 3
                bob = math.sin(t * 3.2 + i * 1.2) * 3.0 if (animations_enabled and raw_t >= 1.0) else 0.0
                rise = (1.0 - ease_pop) * 34.0
                rect = pygame.Rect(start_x + i * (card_w + gap), int(card_y + bob + rise), card_w, card_h)

                if is_evo or rew.get("rarity") in ("LENDÁRIO", "ÉPICO"):
                    glow_pad = 10
                    glow = pygame.Surface((rect.width + glow_pad * 2, rect.height + glow_pad * 2), pygame.SRCALPHA)
                    gcol = COL_GOLD if (is_evo and int(t * 5) % 2 == 0) else col
                    pygame.draw.rect(glow, (*gcol, 72), glow.get_rect(), border_radius=8)
                    surface.blit(glow, (rect.left - glow_pad, rect.top - glow_pad))

                pygame.draw.rect(surface, (8, 6, 10), rect.move(0, 6))
                pygame.draw.rect(surface, bg, rect)
                pygame.draw.rect(surface, COL_OUTLINE, rect, 4)
                pygame.draw.rect(surface, col, rect.inflate(-6, -6), 2)

                draw_text_outlined(surface, rarity["label"], fonts["small"], col, (rect.centerx, rect.top + 18), center=True, offset=1)

                if is_evo:
                    # Mostra mini ícones dos ingredientes fundidos (+ catalisador se for União de Ataque)
                    p_spr = pygame.transform.scale(self.icons.get(rew["primary"], self.spoils_icon), (26, 26))
                    s_spr = pygame.transform.scale(self.icons.get(rew["partner"], self.spoils_icon), (26, 26))
                    surface.blit(p_spr, p_spr.get_rect(center=(rect.centerx - 78, rect.top + 56 if rew.get("catalyst") else rect.top + 68)))
                    draw_text_outlined(surface, "+", fonts["small"], COL_GOLD, (rect.centerx - 54, rect.top + 56 if rew.get("catalyst") else rect.top + 68), center=True, offset=1)
                    surface.blit(s_spr, s_spr.get_rect(center=(rect.centerx + 78, rect.top + 56 if rew.get("catalyst") else rect.top + 68)))
                    draw_text_outlined(surface, "=", fonts["small"], COL_GOLD, (rect.centerx + 54, rect.top + 56 if rew.get("catalyst") else rect.top + 68), center=True, offset=1)
                    if rew.get("catalyst"):
                        c_spr = pygame.transform.scale(self.icons.get(rew["catalyst"], self.spoils_icon), (24, 24))
                        surface.blit(c_spr, c_spr.get_rect(center=(rect.centerx - 78, rect.top + 88)))
                        draw_text_outlined(surface, "PAS", fonts["small"], COL_CYAN, (rect.centerx + 78, rect.top + 88), center=True, offset=1)

                icon_box = pygame.Rect(rect.centerx - 36, rect.top + 32, 72, 72)
                pygame.draw.rect(surface, (20, 14, 24), icon_box)
                pygame.draw.rect(surface, col, icon_box, 2)
                spr = self.icons.get(rew["id"], self.spoils_icon)
                spr_big = pygame.transform.scale(spr, (52, 52))
                surface.blit(spr_big, spr_big.get_rect(center=icon_box.center))

                draw_text_outlined(surface, rew["name"], fonts["hud"], COL_GOLD if is_evo else COL_WHITE, (rect.centerx, rect.top + 120), center=True, offset=1)

                if is_evo:
                    p_n = UPGRADE_BY_ID[rew["primary"]]["name"]
                    s_n = UPGRADE_BY_ID[rew["partner"]]["name"]
                    sub_txt = f"{p_n} + {s_n}"
                    sub_col = (255, 214, 148)
                elif rew.get("is_bonus"):
                    sub_txt = "BÔNUS DE TESOURO"
                    sub_col = COL_GOLD
                else:
                    from_lv = rew.get("_from_lv")
                    to_lv = rew.get("_to_lv")
                    max_lv = rew.get("max_level", 1)
                    if to_lv is not None and to_lv >= max_lv:
                        sub_txt = f"NÍVEL MÁXIMO! ({to_lv}/{max_lv})"
                        sub_col = COL_GOLD
                    elif from_lv is not None and to_lv is not None:
                        sub_txt = "NOVO! (NV. 1)" if from_lv == 0 else f"NV. {from_lv} -> NV. {to_lv}/{max_lv}"
                        sub_col = COL_GREEN_LIGHT
                    else:
                        sub_txt = "HABILIDADE APRIMORADA!"
                        sub_col = COL_GOLD
                draw_text_outlined(surface, sub_txt, fonts["small"], sub_col, (rect.centerx, rect.top + 144), center=True, offset=1)

                for li, line in enumerate(rew.get("lines", ())[:3]):
                    draw_text_outlined(surface, line, fonts["small"], COL_CREAM, (rect.centerx, rect.top + 172 + li * 20), center=True, offset=1)

                if is_evo and rew.get("_freed_slot", True):
                    freed_cat = rew.get("_freed_cat", rew.get("category", "ATTACK"))
                    freed_lbl = "+1 ESPAÇO DE ATAQUE!" if freed_cat == "ATTACK" else "+1 ESPAÇO DE PASSIVA!"
                    freed_pill = pygame.Rect(rect.left + 16, rect.bottom - 34, rect.width - 32, 24)
                    pygame.draw.rect(surface, (20, 56, 28), freed_pill)
                    pygame.draw.rect(surface, COL_GREEN_LIGHT, freed_pill, 1)
                    draw_text_outlined(surface, freed_lbl, fonts["small"], COL_GREEN_LIGHT, freed_pill.center, center=True, offset=1)

            # Banner da Chuva de Espólios com contador animado
            sp_ratio = min(1.0, self.reveal_time / 0.55)
            shown_sp = max(1, int(round(self.spoils_bonus * sp_ratio)))
            sp_bar = pygame.Rect(self.width // 2 - 220, 538, 440, 44)
            pygame.draw.rect(surface, (42, 30, 16), sp_bar)
            pygame.draw.rect(surface, COL_OUTLINE, sp_bar, 3)
            pygame.draw.rect(surface, COL_GOLD, sp_bar.inflate(-4, -4), 2)
            surface.blit(self.spoils_icon, self.spoils_icon.get_rect(midleft=(sp_bar.left + 18, sp_bar.centery)))
            draw_text_outlined(
                surface,
                f"CHUVA DE ESPÓLIOS: +{shown_sp}!",
                fonts["hud"],
                COL_GOLD,
                (sp_bar.centerx + 14, sp_bar.centery),
                center=True,
                offset=1,
            )

            # Flash breve ao revelar
            if self.flash_alpha > 1.0:
                flash = pygame.Surface(panel.size, pygame.SRCALPHA)
                flash.fill((255, 244, 196, min(200, int(self.flash_alpha))))
                surface.blit(flash, panel.topleft)

            # Confetes pixel-art
            for c in self.confetti:
                sz = c["size"]
                pygame.draw.rect(surface, COL_OUTLINE, (int(c["x"]) - 1, int(c["y"]) - 1, sz + 2, sz + 2))
                pygame.draw.rect(surface, c["col"], (int(c["x"]), int(c["y"]), sz, sz))

            mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()
            btn = self.get_collect_rect()
            hov = btn.collidepoint(mouse)
            draw_pixel_button(surface, btn, "COLETAR TUDO [ESPAÇO]", fonts["hud"], hovered=hov, style="gold")
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hov else pygame.SYSTEM_CURSOR_ARROW)
