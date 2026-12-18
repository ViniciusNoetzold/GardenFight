import json
import os


META_FILE = "meta_progress.json"


# Custos progressivos (desafiadores!) para desbloquear cada personagem + ataque + ultimate exclusivo
SKIN_UNLOCK_COSTS = {
    "classic": 0,
    "straw_farmer": 650,
    "explorer": 1100,
    "winter_parka": 1650,
    "detective": 2300,
    "cowboy": 3200,
    "wizard": 4400,
    "royal_lord": 6000,
    "scarecrow_legend": -1,
    "pumpkin_knight": -1,
    "cyber_gardener": -1,
    "debug_stickman": -2,
}

EASTER_EGG_SKIN_ID = "debug_stickman"
STANDARD_SKIN_COST_IDS = tuple(k for k in SKIN_UNLOCK_COSTS if k != EASTER_EGG_SKIN_ID)

SECRET_SKIN_ACHIEVEMENTS = {
    "scarecrow_legend": "ach_wave_30",
    "pumpkin_knight": "ach_flawless_boss",
    "cyber_gardener": "ach_pest_slayer_2000",
}


def is_easter_egg_skin(skin_id):
    return skin_id == EASTER_EGG_SKIN_ID


def is_secret_skin(skin_id):
    return skin_id in SECRET_SKIN_ACHIEVEMENTS or is_easter_egg_skin(skin_id)


def check_and_unlock_easter_egg_skin(meta, total_achievements):
    """Desbloqueia ENTITY_0x00 automaticamente ao completar 100% das outras skins e 100% dos troféus."""
    unlocked = meta.setdefault("unlocked_skins", ["classic"])
    if EASTER_EGG_SKIN_ID in unlocked:
        return False
    has_all_standard_skins = all(sid in unlocked for sid in STANDARD_SKIN_COST_IDS)
    has_all_achievements = len(meta.get("achievements", [])) >= int(total_achievements)
    if has_all_standard_skins and has_all_achievements:
        unlocked.append(EASTER_EGG_SKIN_ID)
        return True
    return False


# 8 Upgrades Fixos Permanentes comprados com Espólios entre partidas
META_UPGRADE_DEFS = [
    {
        "id": "meta_damage",
        "name": "Força da Colheita",
        "desc": "+8% de dano base nos projéteis em todas as partidas.",
        "max_level": 5,
        "costs": (180, 420, 820, 1450, 2400),
        "accent": (244, 112, 72),
        "bonus_fmt": lambda lv: f"+{lv * 8}% Dano",
    },
    {
        "id": "meta_fire_rate",
        "name": "Cadência Solar",
        "desc": "+6% velocidade de disparo permanente.",
        "max_level": 5,
        "costs": (200, 460, 880, 1550, 2600),
        "accent": (252, 206, 74),
        "bonus_fmt": lambda lv: f"+{lv * 6}% Cadência",
    },
    {
        "id": "meta_max_hp",
        "name": "Raiz Vital",
        "desc": "+1 coração de vida máxima já no início da run.",
        "max_level": 3,
        "costs": (450, 1150, 2400),
        "accent": (236, 68, 92),
        "bonus_fmt": lambda lv: f"+{lv} Vida Máx.",
    },
    {
        "id": "meta_agility",
        "name": "Botas do Vento",
        "desc": "+5% velocidade de corrida e -8% recarga do Dash.",
        "max_level": 4,
        "costs": (220, 520, 1020, 1800),
        "accent": (92, 214, 248),
        "bonus_fmt": lambda lv: f"+{lv * 5}%V / -{lv * 8}%CD",
    },
    {
        "id": "meta_crit",
        "name": "Olho de Águia",
        "desc": "+4% de chance fixa de acerto crítico (2.5x dano).",
        "max_level": 5,
        "costs": (240, 560, 1080, 1850, 3000),
        "accent": (255, 182, 62),
        "bonus_fmt": lambda lv: f"+{lv * 4}% Crítico",
    },
    {
        "id": "meta_spoils",
        "name": "Saco de Espólios",
        "desc": "+12% Espólios ao fim da partida e +8% XP coletado.",
        "max_level": 5,
        "costs": (300, 680, 1300, 2200, 3500),
        "accent": (118, 224, 96),
        "bonus_fmt": lambda lv: f"+{lv * 12}% Espólios",
    },
    {
        "id": "meta_luck",
        "name": "Trevo Ancestral",
        "desc": "+1 Reroll extra nos drafts e maior chance de cartas raras.",
        "max_level": 3,
        "costs": (420, 1050, 2200),
        "accent": (184, 124, 255),
        "bonus_fmt": lambda lv: f"+{lv} Reroll / +{lv * 18}% Sorte",
    },
    {
        "id": "meta_super",
        "name": "Semente Ancestral",
        "desc": "+15% recarga do Super e inicia cada partida mais carregado.",
        "max_level": 4,
        "costs": (260, 600, 1150, 2000),
        "accent": (255, 228, 108),
        "bonus_fmt": lambda lv: f"+{lv * 15}% Super",
    },
]

META_UPGRADE_BY_ID = {u["id"]: u for u in META_UPGRADE_DEFS}


META_STAT_KEYS = (
    "enemies_killed",
    "elites_killed",
    "bosses_killed",
    "chests_opened",
    "jackpots",
    "evolutions_forged",
    "fever_activations",
    "plants_grown",
    "plants_harvested",
)


def default_meta_progress():
    return {
        "phase_stars": {}, "stars_migrated": False,
        "village": [],
        "village_met": [],
        "corn_clear": False, "vila_jobs": [0]*8, "vila_songs": [],
        "orchard_clear": False, "orchard_tapes": 0,
        "pages": [], "proofs": [], "campaign_clear": False,
        "true_end": False, "champion": False,
        "spoils": 0,
        "total_spoils_earned": 0,
        "runs_played": 0,
        "best_infinite_wave": 0,
        "unlocked_skins": ["classic"],
        "upgrades": {u["id"]: 0 for u in META_UPGRADE_DEFS},
        "discovered_evolutions": [],
        "achievements": [],
        "equipped_relic": "none",
        "plague_levels": {},
        "daily_records": {},
        "best_plague_cleared": 0,
        "play_time_seconds": 0.0,
        "best_wave_by_skin": {},
        "last_danger": {},
        "wind_records": [],
        "side_b": 0,
        "boss_history": [],
        "home": [],
        "home_steps": {},
        "atlas_seen": 0, "world_records": {}, "s_trail": -1, "duel_ranks": {}, "keepsake": -1, "waltz_ready": False, "journeys": {},
        "well_module": "",
        "bestiary_kills": {},
        "stats": {k: 0 for k in META_STAT_KEYS},
    }


def normalize_meta_progress(raw):
    data = default_meta_progress()
    if not isinstance(raw, dict):
        return data

    for key in ("spoils", "total_spoils_earned", "runs_played", "best_infinite_wave", "best_plague_cleared"):
        if key in raw:
            try:
                data[key] = max(0, int(raw[key]))
            except (TypeError, ValueError):
                pass

    data["corn_clear"]=raw.get("corn_clear") is True
    jobs = raw.get("vila_jobs")
    if isinstance(jobs,list):
        for i,value in enumerate(jobs[:8]):
            if type(value) is int and 0<=value<=5:
                data["vila_jobs"][i]=value
    songs = raw.get("vila_songs")
    if isinstance(songs,list):
        data["vila_songs"]=sorted({n for n in songs if type(n) is int and 0<=n<=2})
    if isinstance(raw.get("village"),list):
        data["village"]=[k for k in ("tape","motor","bell","pouch","case","nursery","canteen","coldstore") if k in raw["village"]]
    if isinstance(raw.get("village_met"),list):
        data["village_met"]=[name for name in ("DETETIVE ALECRIM","MESTRE HORTELINO","XERIFE MANDACARU","SARGENTO GEADA")
                             if name in raw["village_met"]]
    for key, count in (("pages", 6), ("proofs", 18)):
        values = raw.get(key)
        if isinstance(values, list):
            data[key] = sorted({v for v in values if type(v) is int and 1 <= v <= count})
    stars = raw.get("phase_stars")
    if isinstance(stars,dict):
        data["phase_stars"] = {str(i): stars[str(i)] for i in range(21)
                               if type(stars.get(str(i))) is int and stars[str(i)] in (1,3,5,7)}
    if isinstance(raw.get("orchard_tapes"), int):
        data["orchard_tapes"] = raw["orchard_tapes"] & 3
    for key in ("orchard_clear", "campaign_clear", "champion", "true_end", "stars_migrated"):
        data[key] = raw.get(key) is True

    if "campaign_clear" not in raw and isinstance(raw.get("achievements"), list) and "ach_campaign_victory" in raw["achievements"]:
        data["campaign_clear"] = True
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

    disc = raw.get("discovered_evolutions")
    if isinstance(disc, list):
        seen = []
        for eid in disc:
            if isinstance(eid, str) and eid and eid not in seen:
                seen.append(eid)
        data["discovered_evolutions"] = seen

    ach = raw.get("achievements")
    if isinstance(ach, list):
        seen_ach = []
        for aid in ach:
            if isinstance(aid, str) and aid and aid not in seen_ach:
                seen_ach.append(aid)
        data["achievements"] = seen_ach

    eq_relic = raw.get("equipped_relic")
    if isinstance(eq_relic, str) and eq_relic:
        data["equipped_relic"] = eq_relic

    raw_plague = raw.get("plague_levels")
    if isinstance(raw_plague, dict):
        cleaned_plague = {}
        for mid, mv in raw_plague.items():
            if isinstance(mid, str) and mid:
                try:
                    iv = max(0, int(mv))
                    if iv > 0:
                        cleaned_plague[mid] = iv
                except (TypeError, ValueError):
                    pass
        data["plague_levels"] = cleaned_plague

    raw_daily = raw.get("daily_records")
    if isinstance(raw_daily, dict):
        cleaned_daily = {}
        for dk, dv in list(raw_daily.items())[-30:]:
            if isinstance(dk, str) and isinstance(dv, dict):
                try:
                    cleaned_daily[dk] = {
                        "best_score": max(0, int(dv.get("best_score", 0))),
                        "best_wave": max(0, int(dv.get("best_wave", 0))),
                        "attempts": max(0, int(dv.get("attempts", 0))),
                        "bonus_claimed": bool(dv.get("bonus_claimed", False)),
                    }
                except (TypeError, ValueError):
                    pass
        data["daily_records"] = cleaned_daily

    if "play_time_seconds" in raw:
        try:
            data["play_time_seconds"] = max(0.0, float(raw["play_time_seconds"]))
        except (TypeError, ValueError):
            pass

    raw_bw = raw.get("best_wave_by_skin")
    if isinstance(raw_bw, dict):
        cleaned_bw = {}
        for sid, wv in raw_bw.items():
            if sid in SKIN_UNLOCK_COSTS:
                try:
                    iv = max(0, int(wv))
                    if iv > 0:
                        cleaned_bw[sid] = iv
                except (TypeError, ValueError):
                    pass
        data["best_wave_by_skin"] = cleaned_bw

    from k7_training import clean
    data["last_danger"] = clean(raw.get("last_danger"))
    records = raw.get("wind_records")
    if isinstance(records,list):
        data["wind_records"] = sorted({i for i in records if type(i) is int and 0 <= i < 6})
    history=raw.get("boss_history")
    if isinstance(history,list):
        for row in history[-60:]:
            if (isinstance(row,list) and len(row)==5 and isinstance(row[0],str)
                    and all(type(n) is int and 0<=n<=99999999 for n in row[1:])):
                data["boss_history"].append([row[0][:36],*row[1:]])
    from journey_data import clean as clean_journeys
    data["journeys"]=clean_journeys(raw.get("journeys"))
    seen=raw.get("atlas_seen")
    if type(seen) is int and 0<=seen<=8:
        data["atlas_seen"]=seen
    depth=raw.get("side_b")
    if type(depth) is int and 0<=depth<=3:
        data["side_b"]=depth
    if data["side_b"] == 3 and isinstance(raw.get("home"), list):
        flags = ("arrival", "porch", "bench", "bell_tape", "soil", "waltz",
                 "light", "echo", "speed", "dry", "fair", "song", "door")
        data["home"] = [k for k in flags if k in raw["home"]]
        steps=raw.get("home_steps")
        if isinstance(steps,dict):
            for job,limit in (("bell_tape",4),("soil",3),("waltz",6)):
                value=steps.get(job)
                if job not in data["home"] and type(value) is int and 0<value<limit:
                    data["home_steps"][job]=value
        module = raw.get("well_module")
        if module in ("light","echo","speed") and module in data["home"]:
            data["well_module"] = module
    ranks=raw.get("duel_ranks")
    if isinstance(ranks,dict):
        data["duel_ranks"]={k:v for k,v in ranks.items() if k in ("0","1","2","3") and v in ("S","A","B","C")}
    import world_trophies
    data["world_records"]=world_trophies.clean(raw.get("world_records"))
    trail=raw.get("s_trail")
    if type(trail) is int and 0<=trail<10 and world_trophies.grade(data,trail)=="S":
        data["s_trail"]=trail
    from island_stories import earned
    if earned(data,raw.get("keepsake")):
        data["keepsake"]=raw["keepsake"]
    data["waltz_ready"]=raw.get("waltz_ready") is True and "soil" in data["home"]
    raw_best = raw.get("bestiary_kills")
    if isinstance(raw_best, dict):
        cleaned_best = {}
        for bk, bv in raw_best.items():
            if isinstance(bk, str) and bk:
                try:
                    iv = max(0, int(bv))
                    if iv > 0:
                        cleaned_best[bk] = iv
                except (TypeError, ValueError):
                    pass
        data["bestiary_kills"] = cleaned_best

    raw_stats = raw.get("stats")
    if isinstance(raw_stats, dict):
        for k in META_STAT_KEYS:
            if k in raw_stats:
                try:
                    data["stats"][k] = max(0, int(raw_stats[k]))
                except (TypeError, ValueError):
                    pass

    return data


class FormStats:
    """Amostras locais por forma, em milissegundos de jogo, sem pausas."""
    def __init__(self,name):
        self.name=name
        self.time=self.hits=self.attacks=0

    def finish(self,g,phase):
        if self.time>0:
            row=[self.name,phase,round(1000*self.time),self.hits,self.attacks]
            g.meta=save_meta_progress(dict(g.meta,boss_history=g.meta.get("boss_history",[])[-59:]+[row]))
        self.time=self.hits=self.attacks=0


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
    temporary = os.fspath(path)+".tmp"
    with open(temporary, "w", encoding="utf-8") as f:
        json.dump(clean, f, indent=2, ensure_ascii=False)
    os.replace(temporary,path)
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
    if is_secret_skin(skin_id):
        return False, "Desbloqueie esta skin pelo Troféu!"
    if skin_id not in SKIN_UNLOCK_COSTS:
        return False, "Skin inválida."
    cost = get_skin_cost(skin_id)
    spoils = int(meta.get("spoils", 0))
    if spoils < cost:
        return False, f"Faltam {cost - spoils} Espólios!"
    meta["spoils"] = spoils - cost
    meta.setdefault("unlocked_skins", ["classic"]).append(skin_id)
    return True, "Skin e projétil desbloqueados!"


def record_daily_run(meta, date_str, score, wave):
    """Registra resultado no Desafio Diário e concede bônus único diário (+100 Espólios)."""
    recs = meta.setdefault("daily_records", {})
    cur = recs.get(date_str) or {
        "best_score": 0,
        "best_wave": 0,
        "attempts": 0,
        "bonus_claimed": False,
    }
    score = max(0, int(score))
    wave = max(1, int(wave))
    is_new_best = score > int(cur.get("best_score", 0))
    cur["best_score"] = max(int(cur.get("best_score", 0)), score)
    cur["best_wave"] = max(int(cur.get("best_wave", 0)), wave)
    cur["attempts"] = int(cur.get("attempts", 0)) + 1
    daily_bonus = 0
    if not cur.get("bonus_claimed", False):
        cur["bonus_claimed"] = True
        daily_bonus = 100
        grant_instant_spoils(meta, daily_bonus)
    recs[date_str] = cur
    return is_new_best, daily_bonus


def record_evolution_discovered(meta, evo_id):
    """Registra uma evolução descoberta na enciclopédia. Retorna True se for inédita."""
    if not isinstance(evo_id, str) or not evo_id:
        return False
    disc = meta.setdefault("discovered_evolutions", [])
    if evo_id not in disc:
        disc.append(evo_id)
        return True
    return False


def add_meta_stat(meta, key, delta=1):
    """Incrementa uma estatística persistente com segurança."""
    if key not in META_STAT_KEYS:
        return
    stats = meta.setdefault("stats", {k: 0 for k in META_STAT_KEYS})
    stats[key] = max(0, int(stats.get(key, 0)) + int(delta))


def add_play_time(meta, seconds):
    """Soma tempo jogado em segundos ao perfil persistente."""
    sec = max(0.0, float(seconds))
    if sec <= 0.0:
        return
    meta["play_time_seconds"] = round(float(meta.get("play_time_seconds", 0.0)) + sec, 1)


def record_skin_best_wave(meta, skin_id, wave):
    """Registra a melhor onda alcançada com cada skin."""
    if skin_id not in SKIN_UNLOCK_COSTS:
        return
    w = max(0, int(wave))
    if w <= 0:
        return
    bw = meta.setdefault("best_wave_by_skin", {})
    if w > int(bw.get(skin_id, 0)):
        bw[skin_id] = w


def record_bestiary_kill(meta, enemy_key, delta=1):
    """Incrementa abates de uma entrada específica do Bestiário."""
    if not isinstance(enemy_key, str) or not enemy_key:
        return
    bk = meta.setdefault("bestiary_kills", {})
    bk[enemy_key] = max(0, int(bk.get(enemy_key, 0)) + int(delta))


def format_play_time(seconds):
    """Formata segundos acumulados como 'Xh Ym' ou 'Ym Zs'."""
    tot = max(0, int(round(float(seconds or 0.0))))
    h = tot // 3600
    m = (tot % 3600) // 60
    s = tot % 60
    if h > 0:
        return f"{h}h {m:02d}m"
    return f"{m}m {s:02d}s"


def grant_instant_spoils(meta, amount):
    """Concede Espólios imediatamente (Elites/Baús) atualizando saldo e total ganho."""
    amt = max(0, int(amount))
    if amt <= 0:
        return 0
    meta["spoils"] = int(meta.get("spoils", 0)) + amt
    meta["total_spoils_earned"] = int(meta.get("total_spoils_earned", 0)) + amt
    return amt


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
    extra_spoils_mult=1.0,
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

    # Curva sublinear para pontuação (evita explosão de 20.000+ espólios em runs longas com combos altos)
    from_score = int(round((score ** 0.44) * 0.52)) if score > 0 else 0
    if mode in ("INFINITE", "DAILY"):
        waves_cleared = max(0, infinite_wave - 1)
        from_progress = waves_cleared * 4 + bosses_defeated * 20
    elif mode == "CAMPAIGN":
        waves_cleared = stage_index * 5 + max(0, campaign_wave - 1)
        from_progress = waves_cleared * 3 + bosses_defeated * 18 + (45 if victory else 0)
    else:  # ARCADE
        from_progress = bosses_defeated * 18 + (35 if victory else 0)

    raw_total = from_score + from_progress
    if raw_total <= 0 and (score >= 100 or bosses_defeated > 0 or infinite_wave > 1):
        raw_total = 3

    meta_mult = get_meta_bonuses(meta)["spoils_mult"] if meta else 1.0
    total_mult = meta_mult * float(skin_spoils_mult) * float(extra_spoils_mult)
    total = int(round(raw_total * total_mult))
    return {
        "total": max(0, total),
        "from_score": from_score,
        "from_progress": from_progress,
        "bonus_mult": total_mult,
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


MASTER_UNLOCK_CODE = "H0RT4_0XFF_G0D!"


def unlock_everything_master(meta, achievement_ids, evolution_ids):
    """Desbloqueia 100% do jogo (todas as skins + ENTITY_0x00, troféus, fusões, melhorias no máximo e 999.999 espólios)."""
    meta["spoils"] = max(int(meta.get("spoils", 0)), 999999)
    meta["total_spoils_earned"] = max(int(meta.get("total_spoils_earned", 0)), 999999)
    meta["unlocked_skins"] = list(dict.fromkeys(list(SKIN_UNLOCK_COSTS.keys())))
    ups = meta.setdefault("upgrades", {})
    for u in META_UPGRADE_BY_ID.values():
        ups[u["id"]] = int(u["max_level"])
    meta["achievements"] = list(dict.fromkeys(list(meta.get("achievements", [])) + list(achievement_ids)))
    meta["discovered_evolutions"] = list(dict.fromkeys(list(meta.get("discovered_evolutions", [])) + list(evolution_ids)))
    meta["campaign_clears"] = max(1, int(meta.get("campaign_clears", 0)))
    meta["best_infinite_wave"] = max(50, int(meta.get("best_infinite_wave", 0)))
    meta["bosses_defeated_total"] = max(50, int(meta.get("bosses_defeated_total", 0)))
    return meta
