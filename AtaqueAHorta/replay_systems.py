import datetime
import hashlib
import pygame

from meta_progression import grant_instant_spoils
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
    COL_WOOD_LIGHT,
    COL_WOOD_MID,
    draw_pixel_button,
    draw_text_outlined,
    draw_wooden_panel,
)
from player_sprites import PLAYER_SKINS, SKIN_BY_ID


# --- 7 Relíquias (Amuleto equipável antes da run que transforma o estilo da partida) ---
RELIC_DEFS = [
    {
        "id": "none",
        "name": "Nenhuma Relíquia",
        "tag": "PADRÃO",
        "bonus": "Experiência clássica equilibrada.",
        "tradeoff": "Sem bônus nem penalidade.",
        "accent": COL_WOOD_LIGHT,
    },
    {
        "id": "chaos_seed",
        "name": "Semente do Caos",
        "tag": "BUILD RÁPIDA",
        "bonus": "Começa a run com 1 carta ÉPICA aleatória.",
        "tradeoff": "Contramão: 0 Trocas de Carta (Rerolls)!",
        "accent": COL_PURPLE,
    },
    {
        "id": "dark_scarecrow",
        "name": "Espantalho Sombrio",
        "tag": "CAÇADOR DE ESPÓLIOS",
        "bonus": "+45% Espólios em todas as fontes da partida.",
        "tradeoff": "Contramão: inimigos e chefes têm +25% HP.",
        "accent": (244, 152, 62),
    },
    {
        "id": "spring_boots",
        "name": "Botas de Mola",
        "tag": "MOBILIDADE AÉREA",
        "bonus": "+1 Pulo no Ar inicial e +15% velocidade no ar!",
        "tradeoff": "Contramão: pura vantagem acrobática.",
        "accent": COL_CYAN,
    },
    {
        "id": "glass_scythe",
        "name": "Foice de Vidro",
        "tag": "CANHÃO DE VIDRO",
        "bonus": "+35% dano global e +10% chance de Crítico.",
        "tradeoff": "Contramão: -2 Corações Máximos (mín. 2).",
        "accent": COL_RED_LIGHT,
    },
    {
        "id": "alchemist_pouch",
        "name": "Bolsa do Alquimista",
        "tag": "MESTRE DA HORTA",
        "bonus": "+3 Sementes, +3 Água e +35% crescimento nos canteiros.",
        "tradeoff": "Contramão: -15% cadência de tiro base.",
        "accent": COL_GREEN_LIGHT,
    },
    {
        "id": "dew_chalice",
        "name": "Cálice de Orvalho",
        "tag": "SOBREVIVÊNCIA",
        "bonus": "Inicia com Escudo ativo e cura +1 vida por Chefe.",
        "tradeoff": "Contramão: -15% XP coletado dos cristais.",
        "accent": (118, 224, 248),
    },
]

RELIC_BY_ID = {r["id"]: r for r in RELIC_DEFS}
# Liberada no Pomar. Não entra no sorteio diário.
RELIC_BY_ID["well_echo"] = dict(id="well_echo",name="Eco do Poço",tag="VILA",
    bonus="Uma reação elemental recarrega 4 de Ultimate.",
    tradeoff="O eco precisa de 2 segundos entre ativações.",accent=COL_CYAN)
RELIC_BY_ID["brass_key"] = dict(id="brass_key", name="Chave de Latão", tag="POMAR",
    bonus="Cada baú concede escudo e 25 de carga da Ultimate.",
    tradeoff="Equipe ou guarde no mapa do Pomar.", accent=COL_GOLD)


# --- 6 Modificadores Empilháveis de Praga / Calor (estilo Hades) ---
PLAGUE_MOD_DEFS = [
    {
        "id": "swift_pests",
        "name": "Pragas Velozes",
        "max_level": 3,
        "heat_per_lv": 1,
        "spoils_pct_per_lv": 12,
        "score_pct_per_lv": 15,
        "effect_fmt": lambda lv: f"+{lv * 15}% velocidade dos inimigos",
        "accent": (126, 224, 112),
    },
    {
        "id": "bullet_hail",
        "name": "Chuva de Espinhos",
        "max_level": 2,
        "heat_per_lv": 2,
        "spoils_pct_per_lv": 18,
        "score_pct_per_lv": 20,
        "effect_fmt": lambda lv: f"+{lv} projétil inimigo e +{lv * 18}% cadência",
        "accent": (244, 152, 62),
    },
    {
        "id": "enraged_bosses",
        "name": "Fúria Prematura",
        "max_level": 1,
        "heat_per_lv": 2,
        "spoils_pct_per_lv": 22,
        "score_pct_per_lv": 25,
        "effect_fmt": lambda _lv: "Chefes fúria em 70% HP (+20% HP)",
        "accent": COL_RED_LIGHT,
    },
    {
        "id": "armored_swarm",
        "name": "Carapaça Dura",
        "max_level": 3,
        "heat_per_lv": 1,
        "spoils_pct_per_lv": 14,
        "score_pct_per_lv": 15,
        "effect_fmt": lambda lv: f"+{lv * 20}% HP em todos os inimigos",
        "accent": (152, 178, 224),
    },
    {
        "id": "cursed_harvest",
        "name": "Solo Amaldiçoado",
        "max_level": 2,
        "heat_per_lv": 2,
        "spoils_pct_per_lv": 20,
        "score_pct_per_lv": 25,
        "effect_fmt": lambda lv: f"+{lv * 30}% chance de Elites" + (" e -1 Vida Máx." if lv >= 2 else ""),
        "accent": COL_PURPLE,
    },
    {
        "id": "event_storm",
        "name": "Tempestade Arcana",
        "max_level": 1,
        "heat_per_lv": 2,
        "spoils_pct_per_lv": 20,
        "score_pct_per_lv": 20,
        "effect_fmt": lambda _lv: "Eventos em quase toda onda!",
        "accent": COL_GOLD,
    },
]

PLAGUE_BY_ID = {m["id"]: m for m in PLAGUE_MOD_DEFS}


def compute_plague_summary(plague_levels):
    """Converte o mapa de níveis de Praga em multiplicadores concretos para a partida."""
    levels = plague_levels if isinstance(plague_levels, dict) else {}
    norm = {}
    heat_level = 0
    spoils_pct = 0
    score_pct = 0

    for m in PLAGUE_MOD_DEFS:
        mid = m["id"]
        lv = max(0, min(m["max_level"], int(levels.get(mid, 0) or 0)))
        norm[mid] = lv
        if lv > 0:
            heat_level += lv * m["heat_per_lv"]
            spoils_pct += lv * m["spoils_pct_per_lv"]
            score_pct += lv * m["score_pct_per_lv"]

    return {
        "levels": norm,
        "heat_level": heat_level,
        "spoils_mult": 1.0 + spoils_pct / 100.0,
        "score_mult": 1.0 + score_pct / 100.0,
        "spoils_pct": spoils_pct,
        "score_pct": score_pct,
        "enemy_speed_mult": 1.0 + 0.15 * norm["swift_pests"],
        "enemy_extra_shots": norm["bullet_hail"],
        "enemy_fire_mult": 1.0 + 0.18 * norm["bullet_hail"],
        "boss_rage_hp_ratio": 0.70 if norm["enraged_bosses"] >= 1 else 0.50,
        "boss_hp_mult": 1.20 if norm["enraged_bosses"] >= 1 else 1.0,
        "enemy_hp_mult": 1.0 + 0.20 * norm["armored_swarm"],
        "elite_bonus_chance": 0.30 * norm["cursed_harvest"],
        "max_hp_penalty": 1 if norm["cursed_harvest"] >= 2 else 0,
        "event_storm": norm["event_storm"] >= 1,
    }


# --- 21 Conquistas & Troféus da Horta (Desafiadoras!) ---
ACHIEVEMENT_DEFS = [
    {
        "id": "ach_first_blood",
        "name": "Primeiro Broto Cortado",
        "desc": "Elimine 100 inimigos no total.",
        "reward_spoils": 45,
        "reward_skin": None,
        "target": 100,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("enemies_killed", 0)),
    },
    {
        "id": "ach_pest_slayer_250",
        "name": "Jardineiro Veterano",
        "desc": "Elimine 1.000 pragas acumuladas.",
        "reward_spoils": 110,
        "reward_skin": None,
        "target": 1000,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("enemies_killed", 0)),
    },
    {
        "id": "ach_pest_slayer_2000",
        "name": "Exterminador da Horta",
        "desc": "Elimine 8.000 pragas no total!",
        "reward_spoils": 380,
        "reward_skin": "cyber_gardener",
        "target": 8000,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("enemies_killed", 0)),
    },
    {
        "id": "ach_first_boss",
        "name": "Colheita Real",
        "desc": "Derrote 3 Chefes acumulados.",
        "reward_spoils": 80,
        "reward_skin": None,
        "target": 3,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("bosses_killed", 0)),
    },
    {
        "id": "ach_boss_hunter_10",
        "name": "Terror dos Chefões",
        "desc": "Derrote 25 Chefes ao longo das runs.",
        "reward_spoils": 240,
        "reward_skin": None,
        "target": 25,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("bosses_killed", 0)),
    },
    {
        "id": "ach_flawless_boss",
        "name": "Escudo Impenetrável",
        "desc": "Derrote um Chefe sem sofrer nenhum dano!",
        "reward_spoils": 280,
        "reward_skin": "pumpkin_knight",
        "target": 1,
        "progress_fn": lambda m, r: 1 if (r and r.get("flawless_boss", False)) else 0,
    },
    {
        "id": "ach_wave_10",
        "name": "Resistência de Ferro",
        "desc": "Alcance a Onda 15 no Modo Infinito.",
        "reward_spoils": 100,
        "reward_skin": None,
        "target": 15,
        "progress_fn": lambda m, r: max(int(m.get("best_infinite_wave", 0)), int(r.get("infinite_wave", 0)) if r else 0),
    },
    {
        "id": "ach_wave_20",
        "name": "Senhor das Ondas",
        "desc": "Alcance a Onda 30 no Modo Infinito.",
        "reward_spoils": 220,
        "reward_skin": None,
        "target": 30,
        "progress_fn": lambda m, r: max(int(m.get("best_infinite_wave", 0)), int(r.get("infinite_wave", 0)) if r else 0),
    },
    {
        "id": "ach_wave_30",
        "name": "Lenda Imortal",
        "desc": "Sobreviva até a Onda 45 no Modo Infinito!",
        "reward_spoils": 450,
        "reward_skin": "scarecrow_legend",
        "target": 45,
        "progress_fn": lambda m, r: max(int(m.get("best_infinite_wave", 0)), int(r.get("infinite_wave", 0)) if r else 0),
    },
    {
        "id": "ach_first_fusion",
        "name": "Alquimista de Sementes",
        "desc": "Forje 3 Fusões em Baús no total.",
        "reward_spoils": 95,
        "reward_skin": None,
        "target": 3,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("evolutions_forged", 0)),
    },
    {
        "id": "ach_three_fusions_run",
        "name": "Arquiteto Supremo",
        "desc": "Ative 4 Fusões na mesma partida!",
        "reward_spoils": 300,
        "reward_skin": None,
        "target": 4,
        "progress_fn": lambda m, r: int(r.get("run_fusions", 0)) if r else 0,
    },
    {
        "id": "ach_encyclopedia_all",
        "name": "Grimório Completo",
        "desc": "Descubra todas as 10 Fusões na Enciclopédia.",
        "reward_spoils": 380,
        "reward_skin": None,
        "target": 10,
        "progress_fn": lambda m, r: len(m.get("discovered_evolutions", [])),
    },
    {
        "id": "ach_elite_hunter",
        "name": "Caçador de Elites",
        "desc": "Derrote 60 inimigos Elite.",
        "reward_spoils": 180,
        "reward_skin": None,
        "target": 60,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("elites_killed", 0)),
    },
    {
        "id": "ach_treasure_hunter",
        "name": "Abastado da Horta",
        "desc": "Abra 40 Baús de Tesouro no total.",
        "reward_spoils": 160,
        "reward_skin": None,
        "target": 40,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("chests_opened", 0)),
    },
    {
        "id": "ach_jackpot_winner",
        "name": "Sorte Grande!",
        "desc": "Conquiste 5 Jackpots (Baú Duplo/Triplo).",
        "reward_spoils": 190,
        "reward_skin": None,
        "target": 5,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("jackpots", 0)),
    },
    {
        "id": "ach_fever_master",
        "name": "Febre Ardente",
        "desc": "Ative a Febre da Horta 35 vezes.",
        "reward_spoils": 150,
        "reward_skin": None,
        "target": 35,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("fever_activations", 0)),
    },
    {
        "id": "ach_master_gardener",
        "name": "Dedo Verde",
        "desc": "Colha 50 plantas maduras nos canteiros.",
        "reward_spoils": 170,
        "reward_skin": None,
        "target": 50,
        "progress_fn": lambda m, r: int(m.get("stats", {}).get("plants_harvested", 0)),
    },
    {
        "id": "ach_campaign_victory",
        "name": "Salvador da Horta",
        "desc": "Conclua toda a Campanha vencendo os 6 Chefes!",
        "reward_spoils": 350,
        "reward_skin": None,
        "target": 1,
        "progress_fn": lambda m, r: 1 if (r and r.get("campaign_victory", False)) else 0,
    },
    {
        "id": "ach_plague_heat_3",
        "name": "Coragem na Praga",
        "desc": "Vença um Chefe com Praga Nível 5 ou superior.",
        "reward_spoils": 200,
        "reward_skin": None,
        "target": 5,
        "progress_fn": lambda m, r: max(int(m.get("best_plague_cleared", 0)), int(r.get("plague_boss_cleared", 0)) if r else 0),
    },
    {
        "id": "ach_plague_heat_6",
        "name": "Senhor do Caos",
        "desc": "Vença um Chefe com Praga Nível 10 ou superior!",
        "reward_spoils": 380,
        "reward_skin": None,
        "target": 10,
        "progress_fn": lambda m, r: max(int(m.get("best_plague_cleared", 0)), int(r.get("plague_boss_cleared", 0)) if r else 0),
    },
    {
        "id": "ach_daily_challenger",
        "name": "Desafiante do Dia",
        "desc": "Conclua 5 partidas no Desafio Diário.",
        "reward_spoils": 160,
        "reward_skin": None,
        "target": 5,
        "progress_fn": lambda m, r: sum(int(v.get("attempts", 0)) for v in m.get("daily_records", {}).values()),
    },
]

ACHIEVEMENT_DEFS.extend([
    dict(id="bell_keeper",name="A terceira nota",desc="Recupere a fita e restaure o sino da Vila.",
         target=2,reward_spoils=0,reward_skin=None,
         progress_fn=lambda m,r:len(set(m.get("village",())) & {"bell","tape"})),
    dict(id="village_lights",name="Luzes na janela",desc="Conclua os quatro objetivos da Vila.",
         target=4,reward_spoils=0,reward_skin=None,progress_fn=lambda m,r:len(m.get("village",())))
])
ACHIEVEMENT_BY_ID = {a["id"]: a for a in ACHIEVEMENT_DEFS}


def get_achievement_progress(ach, meta, run_ctx=None):
    target = int(ach["target"])
    if ach["id"] in meta.get("achievements", []):
        return target, target
    try:
        cur = int(ach["progress_fn"](meta, run_ctx))
    except Exception:
        cur = 0
    return max(0, min(target, cur)), target


def evaluate_achievements(meta, run_ctx=None):
    """Verifica todas as conquistas pendentes, premia Espólios/Skins Secretas e retorna as recém-desbloqueadas."""
    unlocked_set = set(meta.get("achievements", []))
    newly_unlocked = []
    for ach in ACHIEVEMENT_DEFS:
        aid = ach["id"]
        if aid in unlocked_set:
            continue
        cur, target = get_achievement_progress(ach, meta, run_ctx)
        if cur >= target:
            meta.setdefault("achievements", []).append(aid)
            unlocked_set.add(aid)
            sp = int(ach.get("reward_spoils", 0))
            if sp > 0:
                grant_instant_spoils(meta, sp)
            sk = ach.get("reward_skin")
            if sk and sk in SKIN_BY_ID and sk not in meta.setdefault("unlocked_skins", ["classic"]):
                meta["unlocked_skins"].append(sk)
            newly_unlocked.append(ach)
    return newly_unlocked


# --- Desafio Diário (Seed determinística pela data) ---
def get_daily_challenge(date_str=None):
    if not date_str:
        date_str = datetime.date.today().isoformat()
    digest = hashlib.sha256(f"AtaqueAHorta-Daily-{date_str}".encode("utf-8")).digest()
    seed_int = int.from_bytes(digest[:8], "big")

    skin = PLAYER_SKINS[seed_int % len(PLAYER_SKINS)]
    non_default_relics = [r for r in RELIC_DEFS if r["id"] != "none"]
    relic = non_default_relics[(seed_int >> 8) % len(non_default_relics)]

    # Escolhe 2 a 3 mutadores de Praga somando de 3 a 6 pontos de Praga
    plague_levels = {}
    pool = list(PLAGUE_MOD_DEFS)
    idx_cursor = (seed_int >> 16)
    total_heat = 0
    picks = 2 + ((seed_int >> 20) % 2)
    for step in range(picks):
        if not pool or total_heat >= 6:
            break
        m = pool.pop((idx_cursor + step * 3) % len(pool))
        plague_levels[m["id"]] = 1
        total_heat += m["heat_per_lv"]

    if total_heat < 3 and "armored_swarm" not in plague_levels:
        plague_levels["armored_swarm"] = 1

    return {
        "date_str": date_str,
        "seed_int": seed_int,
        "skin_id": skin["id"],
        "relic_id": relic["id"],
        "plague_levels": plague_levels,
        "plague_summary": compute_plague_summary(plague_levels),
    }


# --- Interface Modal: Preparação de Run (Relíquia + Níveis de Praga) ---
def forecast(meta, skin, rid):
    """Atributos iniciais antes do sorteio de cartas e dos bônus temporários."""
    from meta_progression import get_meta_bonuses
    from player_sprites import get_skin_info
    from upgrades import PlayerBuild
    bonuses=get_meta_bonuses(meta)
    p=get_skin_info(skin)["projectile"]
    plague=compute_plague_summary(meta.get("plague_levels",{}))
    hp=5+bonuses["bonus_max_hp"]-plague.get("max_hp_penalty",0)-2*(rid=="glass_scythe")
    build=PlayerBuild()
    damage=build.shot_damage*bonuses["damage_mult"]*(1.35 if rid=="glass_scythe" else 1)*p.get("damage_mult",1)
    delay=.21*build.fire_interval_mult*bonuses["fire_interval_mult"]/(.85 if rid=="alchemist_pouch" else 1)/max(.5,p.get("fire_rate_mult",1))
    return max(2,min(9,hp)), max(1,round(damage)), round(1000*max(.052,delay))


class RunPrepUI:
    """Tela de escolha de 1 Relíquia (esq.) e Níveis de Praga empilháveis (dir.)."""

    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height

    def get_layout(self, meta=None):
        pw, ph = 1140, 648
        panel = pygame.Rect((self.width - pw) // 2, (self.height - ph) // 2, pw, ph)

        left_box = pygame.Rect(panel.left + 26, panel.top + 82, 536, 488)
        right_box = pygame.Rect(left_box.right + 18, panel.top + 82, 534, 488)

        relic_cards = []
        ry = left_box.top + 38
        relics = list(RELIC_DEFS)
        if meta and meta.get("orchard_clear"):
            relics.append(RELIC_BY_ID["brass_key"])
        if meta and {"bell","tape"}.issubset(meta.get("village",())):
            relics.append(RELIC_BY_ID["well_echo"])
        rh = 46 if len(relics)>8 else 52 if len(relics)>7 else 60
        for idx, relic in enumerate(relics):
            r_rect = pygame.Rect(left_box.left + 12, ry + idx * (rh + (3 if rh==46 else 4)), left_box.width - 24, rh)
            relic_cards.append({"relic": relic, "rect": r_rect})

        plague_rows = []
        py = right_box.top + 96
        ph_row = 58
        for idx, mod in enumerate(PLAGUE_MOD_DEFS):
            row_r = pygame.Rect(right_box.left + 12, py + idx * (ph_row + 5), right_box.width - 24, ph_row)
            minus_btn = pygame.Rect(row_r.right - 92, row_r.centery - 16, 36, 32)
            plus_btn = pygame.Rect(row_r.right - 48, row_r.centery - 16, 36, 32)
            plague_rows.append({"mod": mod, "rect": row_r, "minus": minus_btn, "plus": plus_btn})

        clear_btn = pygame.Rect(right_box.right - 148, right_box.top + 14, 134, 30)
        back_btn = pygame.Rect(panel.left + 32, panel.bottom - 62, 220, 44)
        confirm_btn = pygame.Rect(panel.right - 292, panel.bottom - 62, 260, 44)
        return {
            "panel": panel,
            "left_box": left_box,
            "right_box": right_box,
            "relic_cards": relic_cards,
            "plague_rows": plague_rows,
            "clear_plague": clear_btn,
            "back": back_btn,
            "confirm": confirm_btn,
        }

    def handle_event(self, evento, to_virtual_pos, meta, sfx=None):
        lay = self.get_layout(meta)
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                if sfx:
                    sfx.play("click")
                return "CLOSE"
            return None

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = to_virtual_pos(evento.pos)
            if lay["back"].collidepoint(pos) or lay["confirm"].collidepoint(pos):
                if sfx:
                    sfx.play("click")
                return "CLOSE"

            for item in lay["relic_cards"]:
                if item["rect"].collidepoint(pos):
                    rid = item["relic"]["id"]
                    if meta.get("equipped_relic", "none") != rid:
                        meta["equipped_relic"] = rid
                        if sfx:
                            sfx.play("draft")
                        return "CHANGED"
                    return None

            if lay["clear_plague"].collidepoint(pos):
                if meta.get("plague_levels"):
                    meta["plague_levels"] = {}
                    if sfx:
                        sfx.play("click")
                    return "CHANGED"
                return None

            plague_map = meta.setdefault("plague_levels", {})
            for row in lay["plague_rows"]:
                mod = row["mod"]
                mid = mod["id"]
                cur_lv = int(plague_map.get(mid, 0) or 0)
                if row["minus"].collidepoint(pos) and cur_lv > 0:
                    if cur_lv - 1 <= 0:
                        plague_map.pop(mid, None)
                    else:
                        plague_map[mid] = cur_lv - 1
                    if sfx:
                        sfx.play("click")
                    return "CHANGED"
                if row["plus"].collidepoint(pos) and cur_lv < mod["max_level"]:
                    plague_map[mid] = cur_lv + 1
                    if sfx:
                        sfx.play("click")
                    return "CHANGED"

        return None

    def draw(self, surface, fonts, meta, mouse_pos=None, skin="classic"):
        lay = self.get_layout(meta)
        panel = lay["panel"]
        mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()

        draw_wooden_panel(surface, panel, bg_alpha=248, border_color=COL_GOLD)
        draw_text_outlined(
            surface,
            "PREPARAÇÃO DE RUN: RELÍQUIAS & PRAGA",
            fonts["title"],
            COL_GOLD,
            (panel.centerx, panel.top + 38),
            center=True,
        )

        # --- Coluna Esquerda: Relíquias ---
        lb = lay["left_box"]
        pygame.draw.rect(surface, (24, 18, 22), lb)
        pygame.draw.rect(surface, COL_WOOD_MID, lb, 2)
        draw_text_outlined(
            surface,
            "ESCOLHA 1 RELÍQUIA (AMULETO DE PARTIDA)",
            fonts["hud"],
            COL_CYAN,
            (lb.centerx, lb.top + 18),
            center=True,
            offset=1,
        )

        eq_relic = meta.get("equipped_relic", "none")
        hover_any = (
            lay["back"].collidepoint(mouse)
            or lay["confirm"].collidepoint(mouse)
            or lay["clear_plague"].collidepoint(mouse)
        )

        for item in lay["relic_cards"]:
            rel = item["relic"]
            rr = item["rect"]
            is_sel = eq_relic == rel["id"]
            is_hov = rr.collidepoint(mouse)
            if is_hov:
                hover_any = True
            bg = (48, 34, 24) if is_sel else ((36, 26, 22) if is_hov else (26, 20, 22))
            pygame.draw.rect(surface, bg, rr)
            pygame.draw.rect(surface, rel["accent"] if is_sel else COL_OUTLINE, rr, 2 if is_sel else 1)
            pygame.draw.rect(surface, rel["accent"], (rr.left + 3, rr.top + 4, 5, rr.height - 8))

            draw_text_outlined(
                surface,
                f"{rel['name']}  [{rel['tag']}]",
                fonts["small"],
                COL_GOLD if is_sel else rel["accent"],
                (rr.left + 16, rr.top + (0 if rr.h==46 else 1 if rr.h==52 else 4)),
                offset=1,
            )
            if is_sel:
                draw_text_outlined(
                    surface,
                    "EQUIPADA",
                    fonts["small"],
                    COL_GREEN_LIGHT,
                    (rr.right - 82, rr.top + (0 if rr.h==46 else 1 if rr.h==52 else 4)),
                    offset=1,
                )
            draw_text_outlined(surface, rel["bonus"], fonts["small"], COL_CREAM, (rr.left + 16, rr.top + (15 if rr.h==46 else 17 if rr.h==52 else 22)), offset=1)
            draw_text_outlined(surface, rel["tradeoff"], fonts["small"], COL_MUTED if rel["id"] == "none" else (246, 174, 152), (rr.left + 16, rr.top + (29 if rr.h==46 else 33 if rr.h==52 else 40)), offset=1)

        # --- Coluna Direita: Níveis de Praga ---
        rb = lay["right_box"]
        pygame.draw.rect(surface, (24, 18, 22), rb)
        pygame.draw.rect(surface, COL_RED if meta.get("plague_levels") else COL_WOOD_MID, rb, 2)

        ps = compute_plague_summary(meta.get("plague_levels", {}))
        heat = ps["heat_level"]
        draw_text_outlined(
            surface,
            f"NÍVEL DE PRAGA: {heat}",
            fonts["h2"],
            COL_RED_LIGHT if heat > 0 else COL_CREAM,
            (rb.left + 16, rb.top + 16),
            offset=1,
        )
        draw_text_outlined(
            surface,
            f"Bônus: +{ps['spoils_pct']}% Espólios  •  +{ps['score_pct']}% Pontos",
            fonts["small"],
            COL_GOLD if heat > 0 else COL_MUTED,
            (rb.left + 16, rb.top + 52),
            offset=1,
        )
        draw_pixel_button(
            surface,
            lay["clear_plague"],
            "ZERAR PRAGA",
            fonts["small"],
            hovered=lay["clear_plague"].collidepoint(mouse),
            style="red",
            disabled=heat <= 0,
        )

        plague_map = meta.get("plague_levels", {})
        for row in lay["plague_rows"]:
            mod = row["mod"]
            mid = mod["id"]
            lv = max(0, min(mod["max_level"], int(plague_map.get(mid, 0) or 0)))
            rr = row["rect"]
            pygame.draw.rect(surface, (38, 22, 24) if lv > 0 else (28, 22, 24), rr)
            pygame.draw.rect(surface, mod["accent"] if lv > 0 else COL_OUTLINE, rr, 2 if lv > 0 else 1)

            draw_text_outlined(
                surface,
                f"{mod['name']} (+{mod['heat_per_lv']} Praga, +{mod['spoils_pct_per_lv']}% Esp.)",
                fonts["small"],
                mod["accent"] if lv > 0 else COL_CREAM,
                (rr.left + 12, rr.top + 6),
                offset=1,
            )
            desc_s = mod["effect_fmt"](max(1, lv))
            draw_text_outlined(
                surface,
                desc_s,
                fonts["small"],
                COL_CREAM if lv > 0 else COL_MUTED,
                (rr.left + 12, rr.top + 28),
                offset=1,
            )

            # Pips no canto direito entre texto e botões
            pip_x0 = rr.right - 152
            for pi in range(mod["max_level"]):
                pr = pygame.Rect(pip_x0 + pi * 15, rr.top + 33, 11, 12)
                pygame.draw.rect(surface, mod["accent"] if pi < lv else (18, 14, 18), pr)
                pygame.draw.rect(surface, COL_OUTLINE, pr, 1)

            m_hov = row["minus"].collidepoint(mouse)
            p_hov = row["plus"].collidepoint(mouse)
            if m_hov or p_hov:
                hover_any = True
            draw_pixel_button(surface, row["minus"], "-", fonts["hud"], hovered=m_hov, style="wood", disabled=lv <= 0)
            draw_pixel_button(surface, row["plus"], "+", fonts["hud"], hovered=p_hov, style="gold", disabled=lv >= mod["max_level"])

        from herbarium import text
        choice=next((item["relic"] for item in lay["relic_cards"] if item["rect"].collidepoint(mouse)),None)
        current=RELIC_BY_ID.get(eq_relic,RELIC_BY_ID["none"])
        candidate=choice or current
        before=forecast(meta,skin,current["id"])
        after=forecast(meta,skin,candidate["id"])
        def diff(i):
            return str(before[i]) if before[i]==after[i] else f"{before[i]} → {after[i]}"
        line=f"Vida {diff(0)}    •    Dano {diff(1)}    •    Tiro {diff(2)} ms"
        y=lay["back"].centery
        text(surface,fonts["small"],"Início sem cartas   /   "+candidate["name"],620,y-12,COL_GOLD,552)
        text(surface,fonts["body"],line,620,y+10,COL_CREAM,552)
        draw_pixel_button(surface, lay["back"], "VOLTAR  [ESC]", fonts["hud"], hovered=lay["back"].collidepoint(mouse), style="wood")
        draw_pixel_button(surface, lay["confirm"], "CONFIRMAR BUILD", fonts["hud"], hovered=lay["confirm"].collidepoint(mouse), style="green")
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)
