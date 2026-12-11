import math
import random
import pygame

from pixel_art import (
    COL_CREAM,
    COL_CYAN,
    COL_GOLD,
    COL_GREEN,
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
    _render_pixel_grid,
    draw_pixel_button,
    draw_text_outlined,
)

# --- Cores e Pesos das Raridades (estilo Hades / Seraph's Last Stand) ---
RARITY_STYLES = {
    "COMUM": {
        "color": (126, 212, 92),
        "bg": (28, 42, 26),
        "weight": 48,
        "label": "COMUM",
    },
    "RARO": {
        "color": (76, 214, 250),
        "bg": (20, 38, 52),
        "weight": 30,
        "label": "RARO",
    },
    "ÉPICO": {
        "color": (196, 114, 252),
        "bg": (40, 22, 54),
        "weight": 15,
        "label": "ÉPICO",
    },
    "LENDÁRIO": {
        "color": (255, 212, 54),
        "bg": (54, 40, 16),
        "weight": 7,
        "label": "LENDÁRIO",
    },
    "EVOLUÇÃO": {
        "color": (255, 118, 68),
        "bg": (58, 18, 28),
        "weight": 0,
        "label": "FUSÃO MÁX.",
    },
}


# --- Ícones Pixel-Art das Evoluções ---
def _make_icon_multishot():
    grid = [
        "....OO....",
        "O..OGGO..O",
        "GO.OGGO.OG",
        "GO..OO..OG",
        ".GO.GG.OG.",
        "..OGGGGO..",
        "...OGGO...",
        "....OO....",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "G": COL_GREEN_LIGHT}, 4)


def _make_icon_homing():
    grid = [
        "...OOOO...",
        ".OOCWWCOO.",
        "OCWCCCCWCO",
        "OCCOYYOCCO",
        "OCCOYYOCCO",
        "OCWCCCCWCO",
        ".OOCWWCOO.",
        "...OOOO...",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "C": COL_CYAN, "W": COL_WHITE, "Y": COL_GOLD}, 4)


def _make_icon_pierce():
    grid = [
        "....OO....",
        "...OYYO...",
        "..OYWWYO..",
        ".OYWWWWYO.",
        "....YY....",
        "...OYYO...",
        "...OYYO...",
        "....OO....",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_CYAN, "W": COL_WHITE}, 4)


def _make_icon_bounce():
    grid = [
        "OO......OO",
        "OYYO..OYYO",
        ".OYYOOYYO.",
        "..OYYYYO..",
        "...OYYO...",
        "..OYWWYO..",
        ".OYY..YYO.",
        ".OO....OO.",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE}, 4)


def _make_icon_heavy():
    grid = [
        "..OOOOOO..",
        ".OORRRROO.",
        "ORWWRRRRDO",
        "ORWRRRRRDO",
        "ORRRRRRRDO",
        "ORRRRRRDDO",
        ".OORRRDOO.",
        "..OOOOOO..",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "R": COL_RED, "W": COL_GOLD, "D": (140, 22, 22)}, 4)


def _make_icon_rapid():
    grid = [
        "..OO..OO..",
        ".OYYOOYYO.",
        "OYWWOYWWYO",
        "OYYYOYYYO.",
        ".OO..OO...",
        "..OO..OO..",
        ".OYYOOYYO.",
        "..OO..OO..",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE}, 4)


def _make_icon_crit():
    grid = [
        "....OO....",
        "...OYYO...",
        "OO.OYYO.OO",
        "OYYYYYYYYO",
        ".OYYWWYYO.",
        "..OYYYYO..",
        ".OYYOOYYO.",
        ".OO....OO.",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE}, 4)


def _make_icon_explosive():
    grid = [
        "O..OYYO..O",
        ".OORFFROO.",
        "..ORWWRO..",
        "OYFRWWFRYO",
        "OYFRWWFRYO",
        "..ORWWRO..",
        ".OORFFROO.",
        "O..OYYO..O",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "F": (255, 134, 28), "R": COL_RED, "W": COL_WHITE}, 4)


def _make_icon_orbitals():
    grid = [
        "...OOOO...",
        "..OCWWCO..",
        "..OCCCCC..",
        "OO..OO..OO",
        "OCO.YY.OCO",
        "OO..OO..OO",
        "..OCCCCC..",
        "...OOOO...",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "C": COL_CYAN, "W": COL_WHITE, "Y": COL_GOLD}, 4)


def _make_icon_lightning():
    grid = [
        "....OOOO..",
        "...OYYYO..",
        "..OYWWYO..",
        ".OYYYYYYO.",
        ".OOOYWWYO.",
        "...OYYYO..",
        "..OYYYO...",
        "..OOOO....",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE}, 4)


def _make_icon_dash_nova():
    grid = [
        "...OOOO...",
        "..OCWWCO..",
        "OOCCWWCCOO",
        "OCWWWWWWCO",
        "OOCCWWCCOO",
        "..OCWWCO..",
        "...OOOO...",
        "..........",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "C": COL_CYAN, "W": COL_WHITE}, 4)


def _make_icon_jump_shot():
    grid = [
        "....OO....",
        "...OGGO...",
        "..OGWWGO..",
        ".OGG..GGO.",
        "...OYYO...",
        "..OYYYYO..",
        ".OYY..YYO.",
        "..OO..OO..",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "G": COL_GREEN_LIGHT, "W": COL_WHITE, "Y": COL_GOLD}, 4)


def _make_icon_lifesteal():
    grid = [
        ".OO....OO.",
        "ORRO..ORRO",
        "ORWROORRR0".replace("0", "O"),
        "ORRRRRRRRO",
        ".ORRRRRRO.",
        "..ORRRRO..",
        "...ORRO...",
        "....OO....",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "R": (236, 48, 86), "W": (255, 210, 224)}, 4)


def _make_icon_magnet():
    grid = [
        ".OOO..OOO.",
        "OWWO..OWWO",
        "ORRO..ORRO",
        "ORRO..ORRO",
        "ORRO..ORRO",
        "ORROOORRO.",
        ".ORRRRRRO.",
        "..OOOOOO..",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "R": COL_RED, "W": (214, 228, 240)}, 4)


def _make_icon_max_hp():
    grid = [
        "...OOOO...",
        "...ORRO...",
        "OOORWWROOO",
        "ORRWWWWROO",
        "OOORWWROOO",
        "...ORRO...",
        "...OOOO...",
        "..........",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "R": (236, 54, 78), "W": COL_WHITE}, 4)


def _make_icon_regen_shield():
    grid = [
        "..OOOOOO..",
        ".OCWWWWCO.",
        "OCWCCCCWCO",
        "OCCOYYOCCO",
        "OCCCCCCCO.",
        ".OCCCCCCO.",
        "..OCCCCO..",
        "...OOOO...",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "C": COL_CYAN, "W": COL_WHITE, "Y": COL_GOLD}, 4)


def _make_icon_super():
    grid = [
        "...OOOO...",
        "..OYYYYO..",
        ".OYWWWWYO.",
        "OYWYYYYWYO",
        "OYWYYYYWYO",
        ".OYWWWWYO.",
        "..OYYYYO..",
        "...OOOO...",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE}, 4)


def _make_icon_greed():
    grid = [
        "..OOOOOO..",
        ".OYYYYYYO.",
        "OYWWYYYYDO",
        "OYWYOYYDDO",
        "OYYYOYYDDO",
        "OYYYYYYDDO",
        ".OYYYYDDO.",
        "..OOOOOO..",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE, "D": (196, 134, 18)}, 4)


# --- Ícones Pixel-Art Exclusivos das 7 Evoluções (Fusões) ---
def _make_icon_evo_gatling():
    grid = [
        "O..OYYO..O",
        "YO.OYWO.OY",
        "YOOYWWYOOY",
        ".OYYYYYYO.",
        ".OGYWWYGO.",
        "..OGYYGO..",
        "..OGGGGO..",
        "...OOOO...",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE, "G": COL_GREEN_LIGHT}, 4)


def _make_icon_evo_lance():
    grid = [
        "....OO....",
        "...OYYO...",
        "..OYWWYO..",
        ".ORWWWWRO.",
        ".ORYWWYRO.",
        "..ORWWRO..",
        "...OYYO...",
        "....OO....",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE, "R": (244, 84, 54)}, 4)


def _make_icon_evo_supernova():
    grid = [
        "Y..ORRO..Y",
        ".OORFFROO.",
        "ORFFWWFFRO",
        "RFWWWWWWFR",
        "RFWWWWWWFR",
        "ORFFWWFFRO",
        ".OORFFROO.",
        "Y..ORRO..Y",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "F": (255, 128, 36), "R": (232, 46, 62), "W": COL_WHITE}, 4)


def _make_icon_evo_prism():
    grid = [
        "....OO....",
        "...OCCO...",
        "..OCWWCO..",
        ".OPWWWWPO.",
        "OPWWYYWWPO",
        ".OPWWWWPO.",
        "..OYYYYO..",
        "....OO....",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "C": COL_CYAN, "P": COL_PURPLE, "Y": COL_GOLD, "W": COL_WHITE}, 4)


def _make_icon_evo_olympus():
    grid = [
        "...OOOO...",
        "..OYYYYO..",
        ".OYWWWWYO.",
        "OYYCCCCYYO",
        ".OOYWWYOO.",
        "..OYWWYO..",
        ".OYYOOYYO.",
        "..OO..OO..",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "C": COL_CYAN, "W": COL_WHITE}, 4)


def _make_icon_evo_bastion():
    grid = [
        "..OOOOOO..",
        ".OYYYYYYO.",
        "OYWWCCWWYO",
        "OYWCCCCWYO",
        "OYCWWWWCYO",
        ".OYCCCCYO.",
        "..OYYYYO..",
        "...OOOO...",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "C": COL_CYAN, "W": COL_WHITE}, 4)


def _make_icon_evo_harvest():
    grid = [
        ".OO....OO.",
        "ORRO..ORRO",
        "ORWROORWRO",
        "ORRRYYRRRO",
        ".ORRYWRRO.",
        "..ORRRRO..",
        "...ORRO...",
        "....OO....",
    ]
    return _render_pixel_grid(grid, {"O": COL_OUTLINE, "R": (228, 38, 72), "W": (255, 206, 220), "Y": COL_GOLD}, 4)


# --- Catálogo Balanceado de 18 Habilidades Base ---
UPGRADE_DEFS = [
    {
        "id": "multishot",
        "name": "Tiro Múltiplo",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["+1 projétil por disparo", "em leque! Essencial para", "controlar hordas."],
        "icon_fn": _make_icon_multishot,
    },
    {
        "id": "homing",
        "name": "Semente Guiada",
        "rarity": "ÉPICO",
        "max_level": 3,
        "lines": ["Seus tiros curvam no ar", "buscando inimigos e", "Chefes automaticamente."],
        "icon_fn": _make_icon_homing,
    },
    {
        "id": "pierce",
        "name": "Tiro Perfurante",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["Tiros atravessam +1 alvo", "extra por nível, acertando", "fileiras de inimigos!"],
        "icon_fn": _make_icon_pierce,
    },
    {
        "id": "bounce_shots",
        "name": "Ricochete Solar",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["Tiros ricocheteiam nas", "bordas e no teto para", "acertar de volta!"],
        "icon_fn": _make_icon_bounce,
    },
    {
        "id": "heavy_caliber",
        "name": "Calibre Pesado",
        "rarity": "COMUM",
        "max_level": 5,
        "lines": ["+18% de dano nos tiros", "e projéteis mais largos", "contra chefões."],
        "icon_fn": _make_icon_heavy,
    },
    {
        "id": "rapid_fire",
        "name": "Metralhadora Verde",
        "rarity": "COMUM",
        "max_level": 5,
        "lines": ["+13% velocidade de tiro", "por nível! Ritmo constante", "contra enxames."],
        "icon_fn": _make_icon_rapid,
    },
    {
        "id": "crit_strike",
        "name": "Crítico Solar",
        "rarity": "RARO",
        "max_level": 4,
        "lines": ["+10% chance de CRÍTICO", "(1,85x de dano!) com", "estalo dourado."],
        "icon_fn": _make_icon_crit,
    },
    {
        "id": "explosive",
        "name": "Semente Explosiva",
        "rarity": "ÉPICO",
        "max_level": 3,
        "lines": ["Tiros explodem ao acertar", "causando dano em área", "nos inimigos próximos!"],
        "icon_fn": _make_icon_explosive,
    },
    {
        "id": "orbitals",
        "name": "Guardiões Orbitais",
        "rarity": "ÉPICO",
        "max_level": 3,
        "lines": ["+1 escudo orbital girando", "ao seu redor para bloquear", "ataques inimigos!"],
        "icon_fn": _make_icon_orbitals,
    },
    {
        "id": "lightning",
        "name": "Fúria de Zeus",
        "rarity": "LENDÁRIO",
        "max_level": 3,
        "lines": ["A cada série de acertos,", "invoca um RAIO do céu", "no inimigo ou Chefe!"],
        "icon_fn": _make_icon_lightning,
    },
    {
        "id": "dash_nova",
        "name": "Dash Explosivo",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["Usar Dash dispara rajada", "de sementes e apaga", "projéteis muito próximos!"],
        "icon_fn": _make_icon_dash_nova,
    },
    {
        "id": "jump_shot",
        "name": "Salto Rajada",
        "rarity": "COMUM",
        "max_level": 3,
        "lines": ["Cada Pulo Duplo dispara", "uma rajada tática de", "sementes para cima!"],
        "icon_fn": _make_icon_jump_shot,
    },
    {
        "id": "lifesteal",
        "name": "Seiva Vampírica",
        "rarity": "ÉPICO",
        "max_level": 3,
        "lines": ["Recupera +1 coração após", "uma sequência de acertos", "(75 / 55 / 40 hits)."],
        "icon_fn": _make_icon_lifesteal,
    },
    {
        "id": "magnet",
        "name": "Ímã da Horta",
        "rarity": "COMUM",
        "max_level": 3,
        "lines": ["Atrai automaticamente", "frutas, corações, poderes", "e cristais de XP!"],
        "icon_fn": _make_icon_magnet,
    },
    {
        "id": "max_hp",
        "name": "Coração Titânico",
        "rarity": "COMUM",
        "max_level": 3,
        "lines": ["+1 Coração Máximo e", "recupera +1 coração", "imediatamente!"],
        "icon_fn": _make_icon_max_hp,
    },
    {
        "id": "regen_shield",
        "name": "Égide Regenerativa",
        "rarity": "LENDÁRIO",
        "max_level": 2,
        "lines": ["Gera um Escudo Mágico", "automaticamente a cada", "24s (Nv.1) ou 17s (Nv.2)."],
        "icon_fn": _make_icon_regen_shield,
    },
    {
        "id": "super_boost",
        "name": "Sobrecarga Super",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["Super carrega +25% mais", "rápido e lança +2 super", "sementes extras!"],
        "icon_fn": _make_icon_super,
    },
    {
        "id": "greed",
        "name": "Colheita de Ouro",
        "rarity": "COMUM",
        "max_level": 3,
        "lines": ["+20% pontos em tudo e", "itens bônus caem com", "mais frequência do céu!"],
        "icon_fn": _make_icon_greed,
    },
]

# --- 7 EVOLUÇÕES / FUSÕES (estilo Vampire Survivors: Principal MÁX + Parceira) ---
EVOLUTION_DEFS = [
    {
        "id": "evo_gatling_storm",
        "name": "Tempestade Solar",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "multishot",
        "partner": "rapid_fire",
        "lines": ["+2 tiros extras, +20% cadência", "e a cada 4º disparo solta", "uma RAJADA DOURADA TURBO!"],
        "icon_fn": _make_icon_evo_gatling,
    },
    {
        "id": "evo_plasma_lance",
        "name": "Lança Solar",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "pierce",
        "partner": "heavy_caliber",
        "lines": ["+35% dano, +3 perfurações", "e tiros incandescentes que", "DESTROEM ataques inimigos!"],
        "icon_fn": _make_icon_evo_lance,
    },
    {
        "id": "evo_nova_comet",
        "name": "Cometa Supernova",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "explosive",
        "partner": "crit_strike",
        "lines": ["Explosões gigantes apagam", "projéteis e Críticos viram", "SUPERNOVA (2,2x de dano)!"],
        "icon_fn": _make_icon_evo_supernova,
    },
    {
        "id": "evo_prism_seeker",
        "name": "Prisma Teleguiado",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "homing",
        "partner": "bounce_shots",
        "lines": ["+2 ricochetes extras e cada", "rebote redireciona o tiro", "direto para o próximo alvo!"],
        "icon_fn": _make_icon_evo_prism,
    },
    {
        "id": "evo_thunder_lord",
        "name": "Ira do Olimpo",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "lightning",
        "partner": "super_boost",
        "lines": ["Raios saltam em CADEIA", "atingindo até 3 alvos e", "carregam o Super 2x mais!"],
        "icon_fn": _make_icon_evo_olympus,
    },
    {
        "id": "evo_holy_bastion",
        "name": "Bastião Sagrado",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "orbitals",
        "partner": "regen_shield",
        "lines": ["6 Orbitais Dourados rápidos", "com 2x dano e escudo", "regenera 30% mais rápido!"],
        "icon_fn": _make_icon_evo_bastion,
    },
    {
        "id": "evo_crimson_harvest",
        "name": "Ceifa Vampírica",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "lifesteal",
        "partner": "dash_nova",
        "lines": ["Dash libera ONDA CARMESIM", "em área e reduz em 45%", "os hits para curar vida!"],
        "icon_fn": _make_icon_evo_harvest,
    },
]

UPGRADE_BY_ID = {u["id"]: u for u in UPGRADE_DEFS}
EVOLUTION_BY_ID = {e["id"]: e for e in EVOLUTION_DEFS}
ALL_CARDS_BY_ID = {**UPGRADE_BY_ID, **EVOLUTION_BY_ID}

# Mapeia cada habilidade base às receitas de fusão em que participa
RECIPE_BY_PART = {}
for _evo in EVOLUTION_DEFS:
    RECIPE_BY_PART.setdefault(_evo["primary"], []).append(_evo)
    RECIPE_BY_PART.setdefault(_evo["partner"], []).append(_evo)


class PlayerBuild:
    """Mantém habilidades, evoluções (fusões estilo Vampire Survivors) e status balanceados."""

    def __init__(self):
        self.levels = {}
        self.evolutions = set()
        self.hits_for_lifesteal = 0
        self.hits_for_lightning = 0
        self.lightning_cooldown = 0.0
        self.shot_volley_counter = 0
        self.regen_shield_timer = 0.0

    def reset(self):
        self.levels.clear()
        self.evolutions.clear()
        self.hits_for_lifesteal = 0
        self.hits_for_lightning = 0
        self.lightning_cooldown = 0.0
        self.shot_volley_counter = 0
        self.regen_shield_timer = 0.0

    def lv(self, uid):
        if uid in EVOLUTION_BY_ID:
            return 1 if uid in self.evolutions else 0
        return self.levels.get(uid, 0)

    def has_evo(self, eid):
        return eid in self.evolutions

    def is_maxed(self, uid):
        cfg = UPGRADE_BY_ID.get(uid)
        if not cfg:
            return False
        return self.lv(uid) >= cfg["max_level"]

    def add(self, uid):
        if uid in EVOLUTION_BY_ID:
            self.evolutions.add(uid)
            return 1
        cfg = UPGRADE_BY_ID[uid]
        cur = self.lv(uid)
        if cur < cfg["max_level"]:
            self.levels[uid] = cur + 1
        return self.levels[uid]

    def total_upgrades(self):
        return sum(self.levels.values()) + len(self.evolutions)

    def available_evolutions(self):
        """Retorna evoluções prontas: habilidade Principal no Nível Máximo + Parceira ativa (Nv.1+)."""
        ready = []
        for evo in EVOLUTION_DEFS:
            if evo["id"] in self.evolutions:
                continue
            if self.is_maxed(evo["primary"]) and self.lv(evo["partner"]) >= 1:
                ready.append(evo)
        return ready

    def near_evolution_hints(self):
        """Retorna dicas de fusões em andamento para exibir na tela de Pausa."""
        hints = []
        for evo in EVOLUTION_DEFS:
            if evo["id"] in self.evolutions:
                continue
            p_id, s_id = evo["primary"], evo["partner"]
            p_lv, s_lv = self.lv(p_id), self.lv(s_id)
            if p_lv > 0 or s_lv > 0:
                p_cfg = UPGRADE_BY_ID[p_id]
                s_cfg = UPGRADE_BY_ID[s_id]
                ready = (p_lv >= p_cfg["max_level"]) and (s_lv >= 1)
                hints.append(
                    {
                        "evo": evo,
                        "primary_txt": f"{p_cfg['name']} {p_lv}/{p_cfg['max_level']}",
                        "partner_txt": f"{s_cfg['name']} {'OK' if s_lv >= 1 else '0/1'}",
                        "ready": ready,
                        "progress": (p_lv / p_cfg["max_level"]) + (0.6 if s_lv >= 1 else 0.0),
                    }
                )
        hints.sort(key=lambda x: (-int(x["ready"]), -x["progress"]))
        return hints

    # --- Propriedades derivadas (balanceadas + evoluções!) ---
    @property
    def shot_count(self):
        base = 1 + self.lv("multishot")
        if self.has_evo("evo_gatling_storm"):
            base += 2
        return base

    @property
    def shot_damage(self):
        mult = 1.0 + 0.18 * self.lv("heavy_caliber")
        if self.has_evo("evo_plasma_lance"):
            mult *= 1.35
        return int(round(10 * mult))

    @property
    def fire_interval_mult(self):
        speed = 1.0 + 0.13 * self.lv("rapid_fire")
        if self.has_evo("evo_gatling_storm"):
            speed *= 1.20
        return 1.0 / speed

    @property
    def crit_chance(self):
        base = 0.10 * self.lv("crit_strike")
        if self.has_evo("evo_nova_comet"):
            base += 0.12
        return min(0.68, base)

    @property
    def crit_mult(self):
        return 2.20 if self.has_evo("evo_nova_comet") else 1.85

    @property
    def homing_strength(self):
        lv = self.lv("homing")
        if lv <= 0:
            return 0.0
        base = 3.8 + 2.5 * (lv - 1)
        if self.has_evo("evo_prism_seeker"):
            base += 3.5
        return base

    @property
    def pierce_count(self):
        base = self.lv("pierce")
        if self.has_evo("evo_plasma_lance"):
            base += 3
        return base

    @property
    def bounce_count(self):
        base = self.lv("bounce_shots")
        if self.has_evo("evo_prism_seeker"):
            base += 2
        return base

    @property
    def explosive_radius(self):
        lv = self.lv("explosive")
        if lv <= 0:
            return 0
        if self.has_evo("evo_nova_comet"):
            return 96
        return 44 + 14 * (lv - 1)

    @property
    def orbital_count(self):
        if self.has_evo("evo_holy_bastion"):
            return 6
        return self.lv("orbitals")

    @property
    def orbital_damage(self):
        return 20 if self.has_evo("evo_holy_bastion") else 10

    @property
    def lightning_every_n(self):
        l = self.lv("lightning")
        if l <= 0:
            return 0
        base = {1: 12, 2: 9, 3: 7}.get(l, 7)
        if self.has_evo("evo_thunder_lord"):
            base = 5
        return base

    @property
    def lightning_damage(self):
        base = 22 + 11 * max(0, self.lv("lightning") - 1)
        if self.has_evo("evo_thunder_lord"):
            base = int(round(base * 1.35))
        return base

    @property
    def lifesteal_hits_needed(self):
        l = self.lv("lifesteal")
        if l <= 0:
            return 0
        base = {1: 75, 2: 55, 3: 40}.get(l, 40)
        if self.has_evo("evo_crimson_harvest"):
            base = max(18, int(round(base * 0.55)))
        return base

    @property
    def magnet_radius(self):
        l = self.lv("magnet")
        return 0 if l == 0 else 150 + 85 * (l - 1)

    @property
    def score_mult(self):
        return 1.0 + 0.20 * self.lv("greed")

    @property
    def super_charge_mult(self):
        base = 1.0 + 0.25 * self.lv("super_boost")
        if self.has_evo("evo_thunder_lord"):
            base *= 1.35
        return base

    @property
    def super_extra_shots(self):
        return 2 * self.lv("super_boost")

    @property
    def regen_shield_interval(self):
        l = self.lv("regen_shield")
        if l <= 0:
            return 0.0
        base = 24.0 if l == 1 else 17.0
        if self.has_evo("evo_holy_bastion"):
            base *= 0.70
        return base

    def roll_choices(self, count=3, rare_luck_mult=1.0, guarantee_evo=False):
        """
        Sorteia opções únicas estilo Vampire Survivors:
        - Se houver Evolução (Fusão) pronta, ela entra com prioridade garantida na 1ª carta!
        - Leve foco em habilidades já iniciadas para o jogador conseguir chegar ao Nível Máximo!
        """
        chosen = []
        ready_evos = self.available_evolutions()
        if ready_evos:
            # Sempre oferece 1 evolução pronta (ou garantida em baú de chefe)
            evo_pick = random.choice(ready_evos)
            chosen.append(evo_pick)

        pool = [u for u in UPGRADE_DEFS if self.lv(u["id"]) < u["max_level"]]
        available = list(pool)
        while len(chosen) < count and available:
            weights = []
            for u in available:
                w = float(RARITY_STYLES[u["rarity"]]["weight"])
                if u["rarity"] != "COMUM" and rare_luck_mult > 1.0:
                    w *= rare_luck_mult
                # Bônus suave para habilidades já escolhidas (ajuda a completar nível máximo para evoluir!)
                cur_lv = self.lv(u["id"])
                if cur_lv > 0:
                    w *= 1.55
                # Bônus suave para a parceira de uma habilidade que você já está quase maximizando!
                for evo in RECIPE_BY_PART.get(u["id"], ()):
                    if evo["id"] not in self.evolutions:
                        if evo["partner"] == u["id"] and cur_lv == 0 and self.lv(evo["primary"]) >= 2:
                            w *= 1.75
                weights.append(w)
            pick = random.choices(available, weights=weights, k=1)[0]
            chosen.append(pick)
            available.remove(pick)
        return chosen


class UpgradeDraftUI:
    """Tela de escolha de 3 cartas estilo Vampire Survivors / Hades com receitas de fusão."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.icons = {u["id"]: u["icon_fn"]() for u in UPGRADE_DEFS}
        for e in EVOLUTION_DEFS:
            self.icons[e["id"]] = e["icon_fn"]()
        self.hover_vals = [0.0, 0.0, 0.0]

    def get_card_rects(self, num_cards):
        card_w, card_h = 286, 404
        gap = 28
        total_w = num_cards * card_w + max(0, num_cards - 1) * gap
        start_x = (self.width - total_w) // 2
        y = 158
        return [pygame.Rect(start_x + i * (card_w + gap), y, card_w, card_h) for i in range(num_cards)]

    def get_reroll_rect(self):
        return pygame.Rect(self.width // 2 - 135, 588, 270, 46)

    def update(self, dt, choices, mouse_pos):
        rects = self.get_card_rects(len(choices))
        for i in range(len(choices)):
            target = 1.0 if rects[i].collidepoint(mouse_pos) else 0.0
            self.hover_vals[i] += (target - self.hover_vals[i]) * min(1.0, dt * 16.0)

    def _get_synergy_hint(self, upg, build):
        """Retorna (texto_dica, cor) se a carta participa de uma receita de Evolução."""
        uid = upg["id"]
        for evo in RECIPE_BY_PART.get(uid, ()):
            if evo["id"] in build.evolutions:
                continue
            if evo["primary"] == uid:
                partner_cfg = UPGRADE_BY_ID[evo["partner"]]
                has_partner = build.lv(evo["partner"]) >= 1
                next_lv = build.lv(uid) + 1
                if has_partner and next_lv >= upg["max_level"]:
                    return (f"LIBERA FUSÃO: {evo['name'].upper()}!", COL_GOLD)
                if has_partner:
                    return (f"FUSÃO [OK] + {partner_cfg['name']}", COL_GREEN_LIGHT)
                return (f"FUSÃO: + {partner_cfg['name']}", (224, 198, 128))
            elif evo["partner"] == uid:
                prim_cfg = UPGRADE_BY_ID[evo["primary"]]
                prim_maxed = build.is_maxed(evo["primary"])
                if prim_maxed and build.lv(uid) == 0:
                    return (f"LIBERA FUSÃO: {evo['name'].upper()}!", COL_GOLD)
                if build.lv(evo["primary"]) > 0:
                    return (f"FUSÃO [OK] + {prim_cfg['name']} (MÁX)", COL_GREEN_LIGHT)
                return (f"FUSÃO: + {prim_cfg['name']} (MÁX)", (224, 198, 128))
        return None

    def draw(
        self,
        surface,
        choices,
        build,
        title_text,
        subtitle_text,
        rerolls_left,
        fonts,
        mouse_pos=None,
        animations_enabled=True,
    ):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((10, 8, 14, 200))
        surface.blit(dim, (0, 0))

        t = pygame.time.get_ticks() / 1000.0
        draw_text_outlined(surface, title_text, fonts["title"], COL_GOLD, (self.width // 2, 62), center=True)
        draw_text_outlined(surface, subtitle_text, fonts["body"], COL_CREAM, (self.width // 2, 106), center=True, offset=1)

        rects = self.get_card_rects(len(choices))
        mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()

        for i, upg in enumerate(choices):
            hv = self.hover_vals[i]
            is_evo = bool(upg.get("is_evolution", False))
            rarity = RARITY_STYLES[upg["rarity"]]
            col = rarity["color"]
            bg = rarity["bg"]

            bob = math.sin(t * 2.8 + i * 1.4) * (4.0 if is_evo else 2.5) if animations_enabled else 0.0
            lift = hv * 12.0
            rect = rects[i].move(0, int(round(bob - lift)))

            # Aura brilhante no hover, para Lendárias/Épicas e aura pulsante dupla para Evoluções!
            if hv > 0.15 or upg["rarity"] in ("LENDÁRIO", "ÉPICO", "EVOLUÇÃO"):
                pulse = (math.sin(t * 5.0) * 0.5 + 0.5) if (is_evo and animations_enabled) else 0.0
                glow_pad = int(12 + hv * 8 + pulse * 6)
                glow = pygame.Surface((rect.width + glow_pad * 2, rect.height + glow_pad * 2), pygame.SRCALPHA)
                alpha = int((85 if is_evo else 52) + hv * 90 + pulse * 40)
                glow_col = COL_GOLD if (is_evo and int(t * 4) % 2 == 0) else col
                pygame.draw.rect(glow, (*glow_col, min(220, alpha)), glow.get_rect(), border_radius=10)
                surface.blit(glow, (rect.left - glow_pad, rect.top - glow_pad))

            # Sombra
            pygame.draw.rect(surface, (8, 6, 8), rect.move(0, 8))

            # Corpo da carta
            pygame.draw.rect(surface, bg, rect)
            top_bar = pygame.Rect(rect.left + 4, rect.top + 4, rect.width - 8, 34)
            pygame.draw.rect(surface, (34, 14, 18) if is_evo else (18, 14, 18), top_bar)
            pygame.draw.line(surface, COL_GOLD if is_evo else col, (top_bar.left, top_bar.bottom), (top_bar.right, top_bar.bottom), 2)

            # Moldura dupla pixelada
            pygame.draw.rect(surface, COL_OUTLINE, rect, 4)
            pygame.draw.rect(surface, COL_GOLD if is_evo else col, rect.inflate(-6, -6), 3)

            # Rótulo de raridade e tecla [1]/[2]/[3]
            draw_text_outlined(surface, rarity["label"], fonts["small"], COL_GOLD if is_evo else col, (rect.left + 14, top_bar.top + 8), offset=1)
            draw_text_outlined(surface, f"[{i + 1}]", fonts["hud"], COL_WHITE, (rect.right - 38, top_bar.top + 6), offset=1)

            # Caixa do ícone pixel-art centralizada
            icon_box = pygame.Rect(rect.centerx - 44, rect.top + 52, 88, 88)
            pygame.draw.rect(surface, (28, 12, 16) if is_evo else (18, 14, 16), icon_box)
            pygame.draw.rect(surface, COL_GOLD if is_evo else col, icon_box, 2)
            icon_spr = self.icons[upg["id"]]
            icon_big = pygame.transform.scale(icon_spr, (64, 64))
            surface.blit(icon_big, icon_big.get_rect(center=icon_box.center))

            # Nome da carta
            draw_text_outlined(surface, upg["name"], fonts["btn"], COL_GOLD if is_evo else COL_WHITE, (rect.centerx, rect.top + 162), center=True, offset=1)

            # Nível ou Receita da Fusão
            if is_evo:
                p_name = UPGRADE_BY_ID[upg["primary"]]["name"]
                s_name = UPGRADE_BY_ID[upg["partner"]]["name"]
                draw_text_outlined(
                    surface,
                    f"{p_name} + {s_name}",
                    fonts["small"],
                    (255, 214, 146),
                    (rect.centerx, rect.top + 190),
                    center=True,
                    offset=1,
                )
            else:
                cur_lv = build.lv(upg["id"])
                lv_txt = f"NOVO! (NV. 1/{upg['max_level']})" if cur_lv == 0 else f"NV. {cur_lv} -> NV. {cur_lv + 1}/{upg['max_level']}"
                draw_text_outlined(surface, lv_txt, fonts["small"], COL_GOLD, (rect.centerx, rect.top + 190), center=True, offset=1)

            # Descrição
            for li, line in enumerate(upg["lines"]):
                draw_text_outlined(surface, line, fonts["small"], COL_CREAM, (rect.centerx, rect.top + 224 + li * 22), center=True, offset=1)

            # Faixa de Sinergia / Receita de Fusão!
            syn_box = pygame.Rect(rect.left + 16, rect.bottom - 90, rect.width - 32, 26)
            if is_evo:
                pygame.draw.rect(surface, (52, 22, 14), syn_box)
                pygame.draw.rect(surface, COL_GOLD, syn_box, 1)
                draw_text_outlined(surface, ">> EVOLUÇÃO DE NÍVEL MÁXIMO <<", fonts["small"], COL_GOLD, syn_box.center, center=True, offset=1)
            else:
                hint = self._get_synergy_hint(upg, build)
                if hint is not None:
                    h_txt, h_col = hint
                    pygame.draw.rect(surface, (20, 16, 22), syn_box)
                    pygame.draw.rect(surface, h_col, syn_box, 1)
                    draw_text_outlined(surface, h_txt, fonts["small"], h_col, syn_box.center, center=True, offset=1)

            # Rodapé da carta
            foot = pygame.Rect(rect.left + 18, rect.bottom - 48, rect.width - 36, 32)
            foot_accent = COL_GOLD if is_evo else col
            pygame.draw.rect(surface, foot_accent if (hv > 0.4 or is_evo) else (34, 28, 30), foot)
            pygame.draw.rect(surface, COL_OUTLINE, foot, 2)
            ft_col = COL_OUTLINE if (hv > 0.4 or is_evo) else foot_accent
            foot_lbl = "EVOLUIR BUILD!" if is_evo else "ESCOLHER"
            draw_text_outlined(surface, foot_lbl, fonts["small"], ft_col, foot.center, center=True, offset=0 if (hv > 0.4 or is_evo) else 1)

        # Botão Reroll
        rr = self.get_reroll_rect()
        rr_lbl = f"TROCAR CARTAS ({rerolls_left}) [R]" if rerolls_left > 0 else "SEM TROCAS RESTANTES"
        draw_pixel_button(
            surface,
            rr,
            rr_lbl,
            fonts["hud"],
            hovered=rr.collidepoint(mouse),
            style="cyan",
            disabled=rerolls_left <= 0,
        )

        # Resumo discreto do build atual no rodapé
        foot_bar = pygame.Rect(self.width // 2 - 310, self.height - 40, 620, 28)
        pygame.draw.rect(surface, (16, 12, 18), foot_bar)
        pygame.draw.rect(surface, COL_WOOD_MID, foot_bar, 1)
        evo_cnt = len(build.evolutions)
        evo_tag = f"  •  Fusões: {evo_cnt}" if evo_cnt > 0 else "  •  Maximize habilidades para FUNDIR!"
        draw_text_outlined(
            surface,
            f"Build: {build.total_upgrades()} níveis{evo_tag}  |  Teclas 1, 2, 3",
            fonts["small"],
            COL_CREAM,
            foot_bar.center,
            center=True,
            offset=1,
        )

        hover_any = any(r.collidepoint(mouse) for r in rects) or (rerolls_left > 0 and rr.collidepoint(mouse))
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)
