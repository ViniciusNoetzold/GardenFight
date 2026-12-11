import json
import os


META_FILE = "meta_progress.json"


# Custos progressivos (desafiadores!) para desbloquear cada roupa + projétil exclusivo
SKIN_UNLOCK_COSTS = {
    "classic": 0,
    "straw_farmer": 220,
    "explorer": 360,
    "winter_parka": 540,
    "detective": 740,
    "cowboy": 960,
    "wizard": 1250,
    "royal_lord": 1600,
}


# 8 Upgrades Fixos Permanentes comprados com Espólios entre partidas
META_UPGRADE_DEFS = [
    {
        "id": "meta_damage",
        "name": "Força da Colheita",
        "desc": "+8% de dano base nos projéteis em todas as partidas.",
        "max_level": 5,
        "costs": (45, 95, 175, 290, 450),
        "accent": (244, 112, 72),
        "bonus_fmt": lambda lv: f"+{lv * 8}% Dano",
    },
    {
        "id": "meta_fire_rate",
        "name": "Cadência Solar",
        "desc": "+6% velocidade de disparo permanente.",
        "max_level": 5,
        "costs": (50, 105, 190, 310, 480),
        "accent": (252, 206, 74),
        "bonus_fmt": lambda lv: f"+{lv * 6}% Cadência",
    },
    {
        "id": "meta_max_hp",
        "name": "Raiz Vital",
        "desc": "+1 coração de vida máxima já no início da run.",
        "max_level": 3,
        "costs": (120, 280, 520),
        "accent": (236, 68, 92),
        "bonus_fmt": lambda lv: f"+{lv} Vida Máx.",
    },
    {
        "id": "meta_agility",
        "name": "Botas do Vento",
        "desc": "+5% velocidade de corrida e -8% recarga do Dash.",
        "max_level": 4,
        "costs": (55, 120, 220, 360),
        "accent": (92, 214, 248),
        "bonus_fmt": lambda lv: f"+{lv * 5}% Vel. / -{lv * 8}% Dash",
    },
    {
        "id": "meta_crit",
        "name": "Olho de Águia",
        "desc": "+4% de chance fixa de acerto crítico (2.5x dano).",
        "max_level": 5,
        "costs": (60, 130, 235, 380, 560),
        "accent": (255, 182, 62),
        "bonus_fmt": lambda lv: f"+{lv * 4}% Crítico",
    },
    {
        "id": "meta_spoils",
        "name": "Saco de Espólios",
        "desc": "+12% Espólios ao fim da partida e +8% XP coletado.",
        "max_level": 5,
        "costs": (75, 155, 270, 420, 620),
        "accent": (118, 224, 96),
        "bonus_fmt": lambda lv: f"+{lv * 12}% Espólios",
    },
    {
        "id": "meta_luck",
        "name": "Trevo Ancestral",
        "desc": "+1 Reroll extra nos drafts e maior chance de cartas raras.",
        "max_level": 3,
        "costs": (110, 260, 480),
        "accent": (184, 124, 255),
        "bonus_fmt": lambda lv: f"+{lv} Reroll / +{lv * 18}% Sorte",
    },
    {
        "id": "meta_super",
        "name": "Semente Ancestral",
        "desc": "+15% recarga do Super e inicia cada partida mais carregado.",
        "max_level": 4,
        "costs": (65, 140, 250, 410),
        "accent": (255, 228, 108),
        "bonus_fmt": lambda lv: f"+{lv * 15}% Super",
    },
]

META_UPGRADE_BY_ID = {u["id"]: u for u in META_UPGRADE_DEFS}


def default_meta_progress():
    return {
        "spoils": 0,
        "total_spoils_earned": 0,
        "runs_played": 0,
        "best_infinite_wave": 0,
        "unlocked_skins": ["classic"],
        "upgrades": {u["id"]: 0 for u in META_UPGRADE_DEFS},
    }


def normalize_meta_progress(raw):
    data = default_meta_progress()
    if not isinstance(raw, dict):
        return data

    for key in ("spoils", "total_spoils_earned", "runs_played", "best_infinite_wave"):
        if key in raw:
            try:
                data[key] = max(0, int(raw[key]))
            except (TypeError, ValueError):
                pass

    unlocked = raw.get("unlocked_skins")
    if isinstance(unlocked, list):
        valid = ["classic"]
        for sid in unlocked:
            if sid in SKIN_UNLOCK_COSTS and sid not in valid:
                valid.append(sid)
        data["unlocked_skins"] = valid

    upgs = raw.get("upgrades")
    if isinstance(upgs, dict):
        for u in META_UPGRADE_DEFS:
            uid = u["id"]
            if uid in upgs:
                try:
                    lv = int(upgs[uid])
                except (TypeError, ValueError):
                    lv = 0
                data["upgrades"][uid] = max(0, min(u["max_level"], lv))

    return data


def load_meta_progress(path=META_FILE):
    if not os.path.exists(path):
        return default_meta_progress()
    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        return normalize_meta_progress(raw)
    except Exception:
        return default_meta_progress()


def save_meta_progress(data, path=META_FILE):
    clean = normalize_meta_progress(data)
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(clean, f, indent=2, ensure_ascii=False)
    return clean


def get_meta_upgrade_level(meta, uid):
    return int(meta.get("upgrades", {}).get(uid, 0))


def get_meta_upgrade_cost(meta, uid):
    cfg = META_UPGRADE_BY_ID.get(uid)
    if not cfg:
        return None
    lv = get_meta_upgrade_level(meta, uid)
    if lv >= cfg["max_level"]:
        return None
    return cfg["costs"][lv]


def buy_meta_upgrade(meta, uid):
    """Tenta comprar o próximo nível de um upgrade fixo. Retorna (ok, msg)."""
    cfg = META_UPGRADE_BY_ID.get(uid)
    if not cfg:
        return False, "Upgrade inválido."
    cost = get_meta_upgrade_cost(meta, uid)
    if cost is None:
        return False, "Já está no nível máximo!"
    if int(meta.get("spoils", 0)) < cost:
        return False, f"Faltam {cost - int(meta.get('spoils', 0))} Espólios!"
    meta["spoils"] = int(meta["spoils"]) - cost
    meta["upgrades"][uid] = get_meta_upgrade_level(meta, uid) + 1
    return True, f"{cfg['name']} Nv.{meta['upgrades'][uid]}!"


def is_skin_unlocked(meta, skin_id):
    if skin_id == "classic":
        return True
    return skin_id in meta.get("unlocked_skins", ["classic"])


def get_skin_cost(skin_id):
    return int(SKIN_UNLOCK_COSTS.get(skin_id, 0))


def unlock_skin(meta, skin_id):
    """Tenta desbloquear uma skin (e seu projétil exclusivo) usando Espólios."""
    if is_skin_unlocked(meta, skin_id):
        return True, "Skin já desbloqueada!"
    if skin_id not in SKIN_UNLOCK_COSTS:
        return False, "Skin inválida."
    cost = get_skin_cost(skin_id)
    spoils = int(meta.get("spoils", 0))
    if spoils < cost:
        return False, f"Faltam {cost - spoils} Espólios!"
    meta["spoils"] = spoils - cost
    meta.setdefault("unlocked_skins", ["classic"]).append(skin_id)
    return True, "Skin e projétil desbloqueados!"


def get_meta_bonuses(meta):
    """Calcula todos os multiplicadores e bônus permanentes ativos em uma partida."""
    u = meta.get("upgrades", {})
    lv_dmg = int(u.get("meta_damage", 0))
    lv_fr = int(u.get("meta_fire_rate", 0))
    lv_hp = int(u.get("meta_max_hp", 0))
    lv_agi = int(u.get("meta_agility", 0))
    lv_crit = int(u.get("meta_crit", 0))
    lv_sp = int(u.get("meta_spoils", 0))
    lv_luck = int(u.get("meta_luck", 0))
    lv_sup = int(u.get("meta_super", 0))
    return {
        "damage_mult": 1.0 + 0.08 * lv_dmg,
        "fire_interval_mult": 1.0 / (1.0 + 0.06 * lv_fr),
        "bonus_max_hp": lv_hp,
        "move_speed_mult": 1.0 + 0.05 * lv_agi,
        "dash_cd_mult": max(0.62, 1.0 - 0.08 * lv_agi),
        "bonus_crit": 0.04 * lv_crit,
        "spoils_mult": 1.0 + 0.12 * lv_sp,
        "xp_mult": 1.0 + 0.08 * lv_sp,
        "bonus_rerolls": lv_luck,
        "rare_luck_mult": 1.0 + 0.18 * lv_luck,
        "super_charge_mult": 1.0 + 0.15 * lv_sup,
        "start_super_charge": 35.0 + 10.0 * lv_sup,
    }


def calculate_run_spoils(
    mode,
    score,
    bosses_defeated=0,
    infinite_wave=1,
    stage_index=0,
    campaign_wave=1,
    victory=False,
    meta=None,
    skin_spoils_mult=1.0,
):
    """
    Calcula o restinho de Espólios ganho ao final de uma partida.
    Economia propositalmente exigente para recompensar progresso real e múltiplas runs.
    """
    score = max(0, int(score))
    bosses_defeated = max(0, int(bosses_defeated))
    infinite_wave = max(1, int(infinite_wave))
    stage_index = max(0, int(stage_index))
    campaign_wave = max(1, int(campaign_wave))

    from_score = score // 280
    if mode == "INFINITE":
        waves_cleared = max(0, infinite_wave - 1)
        from_progress = waves_cleared * 3 + bosses_defeated * 18
    elif mode == "CAMPAIGN":
        waves_cleared = stage_index * 5 + max(0, campaign_wave - 1)
        from_progress = waves_cleared * 2 + bosses_defeated * 15 + (35 if victory else 0)
    else:  # ARCADE
        from_progress = bosses_defeated * 16 + (25 if victory else 0)

    raw_total = from_score + from_progress
    if raw_total <= 0 and (score >= 100 or bosses_defeated > 0 or infinite_wave > 1):
        raw_total = 3

    meta_mult = get_meta_bonuses(meta)["spoils_mult"] if meta else 1.0
    total = int(round(raw_total * meta_mult * float(skin_spoils_mult)))
    return {
        "total": max(0, total),
        "from_score": from_score,
        "from_progress": from_progress,
        "bonus_mult": meta_mult * float(skin_spoils_mult),
    }


# --- Regras de Cadência de Chefes no Modo Infinito ---
# Primeiros 3 chefes a cada 10 ondas (10, 20, 30); seguintes a cada 15 ondas (45, 60, 75, ...)
def is_infinite_boss_wave(wave_num):
    wave_num = int(wave_num)
    if wave_num <= 0:
        return False
    if wave_num <= 30:
        return wave_num % 10 == 0
    return (wave_num - 30) % 15 == 0


def infinite_wave_sector(wave_num):
    """Retorna o índice do setor/chefe atual (0-based): 0=1..10, 1=11..20, 2=21..30, 3=31..45, 4=46..60..."""
    wave_num = max(1, int(wave_num))
    if wave_num <= 30:
        return (wave_num - 1) // 10
    return 3 + (wave_num - 31) // 15


def next_infinite_boss_wave(wave_num):
    """Retorna o número da onda do próximo chefe (ou a própria onda se já for onda de chefe)."""
    wave_num = max(1, int(wave_num))
    if wave_num <= 30:
        return ((wave_num - 1) // 10 + 1) * 10
    return 30 + (((wave_num - 31) // 15) + 1) * 15


def infinite_wave_enemy_count(wave_num):
    """
    Progressão de horda no Modo Infinito:
    Onda 1=5, Onda 2=7, Onda 3=10, Onda 4=15, crescendo forte até centenas na Onda 50+!
    """
    w = max(1, int(wave_num))
    fixed = {1: 5, 2: 7, 3: 10, 4: 15}
    if w in fixed:
        return fixed[w]
    return int(round(15 + (w - 4) * 5.2 + ((w - 4) ** 1.35) * 0.95))


def infinite_wave_max_concurrent(wave_num):
    """Máximo de inimigos simultâneos se acumulando na arena conforme a onda avança."""
    w = max(1, int(wave_num))
    if w == 1:
        return 5
    if w == 2:
        return 6
    if w == 3:
        return 7
    if w == 4:
        return 9
    return min(28, 8 + int(w * 0.45))
