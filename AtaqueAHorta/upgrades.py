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


# --- Catálogo Completo de 18 Evoluções Roguelike ---
UPGRADE_DEFS = [
    {
        "id": "multishot",
        "name": "Tiro Múltiplo",
        "rarity": "RARO",
        "max_level": 4,
        "lines": ["+1 semente por disparo", "em leque! Acumula para", "uma verdadeira escopeta."],
        "icon_fn": _make_icon_multishot,
    },
    {
        "id": "homing",
        "name": "Semente Guiada",
        "rarity": "ÉPICO",
        "max_level": 3,
        "lines": ["Seus tiros curvam no ar", "perseguindo Chefes e", "inimigos automaticamente!"],
        "icon_fn": _make_icon_homing,
    },
    {
        "id": "pierce",
        "name": "Tiro Perfurante",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["Tiros atravessam +2 alvos", "e destroem projéteis", "menores no caminho!"],
        "icon_fn": _make_icon_pierce,
    },
    {
        "id": "bounce_shots",
        "name": "Ricochete Solar",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["Tiros ricocheteiam nas", "bordas e no teto para", "acertar o Chefe de volta!"],
        "icon_fn": _make_icon_bounce,
    },
    {
        "id": "heavy_caliber",
        "name": "Calibre Pesado",
        "rarity": "COMUM",
        "max_level": 5,
        "lines": ["+40% de dano nos tiros", "e projéteis mais largos", "para esmagar chefões."],
        "icon_fn": _make_icon_heavy,
    },
    {
        "id": "rapid_fire",
        "name": "Metralhadora Verde",
        "rarity": "COMUM",
        "max_level": 5,
        "lines": ["+26% velocidade de tiro!", "Combine com Tiro Múltiplo", "para quebrar o jogo."],
        "icon_fn": _make_icon_rapid,
    },
    {
        "id": "crit_strike",
        "name": "Crítico Solar",
        "rarity": "RARO",
        "max_level": 4,
        "lines": ["+22% chance de CRÍTICO", "(2,5x de dano!) com", "explosão dourada."],
        "icon_fn": _make_icon_crit,
    },
    {
        "id": "explosive",
        "name": "Semente Explosiva",
        "rarity": "ÉPICO",
        "max_level": 3,
        "lines": ["Tiros explodem ao acertar", "causando dano em área", "e limpando projéteis!"],
        "icon_fn": _make_icon_explosive,
    },
    {
        "id": "orbitals",
        "name": "Guardiões Orbitais",
        "rarity": "ÉPICO",
        "max_level": 3,
        "lines": ["+2 escudos orbitais que", "giram ao seu redor e", "destroem ataques inimigos!"],
        "icon_fn": _make_icon_orbitals,
    },
    {
        "id": "lightning",
        "name": "Fúria de Zeus",
        "rarity": "LENDÁRIO",
        "max_level": 3,
        "lines": ["Acertos invocam RAIOS", "do céu direto nos Chefes", "e inimigos com dano massivo!"],
        "icon_fn": _make_icon_lightning,
    },
    {
        "id": "dash_nova",
        "name": "Dash Explosivo",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["Usar Dash dispara rajada", "de sementes e apaga", "projéteis bem próximos!"],
        "icon_fn": _make_icon_dash_nova,
    },
    {
        "id": "jump_shot",
        "name": "Salto Rajada",
        "rarity": "COMUM",
        "max_level": 3,
        "lines": ["Cada Pulo Duplo dispara", "uma rajada automática de", "sementes para cima!"],
        "icon_fn": _make_icon_jump_shot,
    },
    {
        "id": "lifesteal",
        "name": "Seiva Vampírica",
        "rarity": "ÉPICO",
        "max_level": 2,
        "lines": ["Recupera +1 coração a", "cada 30 acertos nos", "inimigos ou chefes!"],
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
        "lines": ["+1 Coração Máximo (até 8)", "e recupera +2 corações", "imediatamente!"],
        "icon_fn": _make_icon_max_hp,
    },
    {
        "id": "regen_shield",
        "name": "Égide Regenerativa",
        "rarity": "LENDÁRIO",
        "max_level": 2,
        "lines": ["Gera um Escudo Mágico", "grátis automaticamente", "a cada poucos segundos!"],
        "icon_fn": _make_icon_regen_shield,
    },
    {
        "id": "super_boost",
        "name": "Sobrecarga Super",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["Super carrega +55% mais", "rápido e lança +4 super", "sementes extras no leque!"],
        "icon_fn": _make_icon_super,
    },
    {
        "id": "greed",
        "name": "Colheita de Ouro",
        "rarity": "COMUM",
        "max_level": 3,
        "lines": ["+35% pontos em tudo e", "itens bônus caem muito", "mais rápido do céu!"],
        "icon_fn": _make_icon_greed,
    },
]

UPGRADE_BY_ID = {u["id"]: u for u in UPGRADE_DEFS}


class PlayerBuild:
    """Mantém todos os níveis de upgrades roguelike e calcula as sinergias quebradas!"""

    def __init__(self):
        self.levels = {}
        self.hits_for_lifesteal = 0
        self.hits_for_lightning = 0
        self.regen_shield_timer = 0.0

    def reset(self):
        self.levels.clear()
        self.hits_for_lifesteal = 0
        self.hits_for_lightning = 0
        self.regen_shield_timer = 0.0

    def lv(self, uid):
        return self.levels.get(uid, 0)

    def add(self, uid):
        cfg = UPGRADE_BY_ID[uid]
        cur = self.lv(uid)
        if cur < cfg["max_level"]:
            self.levels[uid] = cur + 1
        return self.levels[uid]

    def total_upgrades(self):
        return sum(self.levels.values())

    # --- Propriedades derivadas ---
    @property
    def shot_count(self):
        return 1 + self.lv("multishot")

    @property
    def shot_damage(self):
        return int(round(10 * (1.0 + 0.40 * self.lv("heavy_caliber"))))

    @property
    def fire_interval_mult(self):
        return 1.0 / (1.0 + 0.26 * self.lv("rapid_fire"))

    @property
    def crit_chance(self):
        return min(0.88, 0.22 * self.lv("crit_strike"))

    @property
    def homing_strength(self):
        return 0.0 if self.lv("homing") == 0 else 7.0 + 4.5 * self.lv("homing")

    @property
    def pierce_count(self):
        return 2 * self.lv("pierce")

    @property
    def bounce_count(self):
        return self.lv("bounce_shots")

    @property
    def explosive_radius(self):
        return 0 if self.lv("explosive") == 0 else 58 + 24 * self.lv("explosive")

    @property
    def orbital_count(self):
        return 2 * self.lv("orbitals")

    @property
    def lightning_every_n(self):
        l = self.lv("lightning")
        if l <= 0:
            return 0
        return max(2, 6 - l)  # nv1=5, nv2=4, nv3=3

    @property
    def lightning_damage(self):
        return 28 + 18 * self.lv("lightning")

    @property
    def magnet_radius(self):
        l = self.lv("magnet")
        return 0 if l == 0 else 190 + 130 * l

    @property
    def score_mult(self):
        return 1.0 + 0.35 * self.lv("greed")

    @property
    def super_charge_mult(self):
        return 1.0 + 0.55 * self.lv("super_boost")

    @property
    def super_extra_shots(self):
        return 4 * self.lv("super_boost")

    @property
    def regen_shield_interval(self):
        l = self.lv("regen_shield")
        if l <= 0:
            return 0.0
        return 13.0 if l == 1 else 8.0

    def roll_choices(self, count=3):
        """Sorteia 3 opções únicas ponderadas por raridade, respeitando o nível máximo."""
        pool = [u for u in UPGRADE_DEFS if self.lv(u["id"]) < u["max_level"]]
        if not pool:
            return []
        chosen = []
        available = list(pool)
        while len(chosen) < count and available:
            weights = [RARITY_STYLES[u["rarity"]]["weight"] for u in available]
            pick = random.choices(available, weights=weights, k=1)[0]
            chosen.append(pick)
            available.remove(pick)
        return chosen


class UpgradeDraftUI:
    """Tela de escolha de 3 cartas estilo Hades / Seraph's Last Stand em Pygame puro."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.icons = {u["id"]: u["icon_fn"]() for u in UPGRADE_DEFS}
        self.hover_vals = [0.0, 0.0, 0.0]

    def get_card_rects(self, num_cards):
        card_w, card_h = 278, 384
        gap = 32
        total_w = num_cards * card_w + max(0, num_cards - 1) * gap
        start_x = (self.width - total_w) // 2
        y = 172
        return [pygame.Rect(start_x + i * (card_w + gap), y, card_w, card_h) for i in range(num_cards)]

    def get_reroll_rect(self):
        return pygame.Rect(self.width // 2 - 130, 586, 260, 48)

    def update(self, dt, choices, mouse_pos):
        rects = self.get_card_rects(len(choices))
        for i in range(len(choices)):
            target = 1.0 if rects[i].collidepoint(mouse_pos) else 0.0
            self.hover_vals[i] += (target - self.hover_vals[i]) * min(1.0, dt * 16.0)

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
        dim.fill((10, 8, 14, 198))
        surface.blit(dim, (0, 0))

        t = pygame.time.get_ticks() / 1000.0
        draw_text_outlined(surface, title_text, fonts["title"], COL_GOLD, (self.width // 2, 68), center=True)
        draw_text_outlined(surface, subtitle_text, fonts["body"], COL_CREAM, (self.width // 2, 112), center=True, offset=1)

        rects = self.get_card_rects(len(choices))
        mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()

        for i, upg in enumerate(choices):
            hv = self.hover_vals[i]
            rarity = RARITY_STYLES[upg["rarity"]]
            col = rarity["color"]
            bg = rarity["bg"]

            bob = math.sin(t * 2.6 + i * 1.4) * 3.0 if animations_enabled else 0.0
            lift = hv * 12.0
            rect = rects[i].move(0, int(round(bob - lift)))

            # Aura brilhante no hover ou para cartas Lendárias/Épicas
            if hv > 0.15 or upg["rarity"] in ("LENDÁRIO", "ÉPICO"):
                glow_pad = int(10 + hv * 8)
                glow = pygame.Surface((rect.width + glow_pad * 2, rect.height + glow_pad * 2), pygame.SRCALPHA)
                alpha = int(55 + hv * 95)
                pygame.draw.rect(glow, (*col, alpha), glow.get_rect(), border_radius=8)
                surface.blit(glow, (rect.left - glow_pad, rect.top - glow_pad))

            # Sombra
            pygame.draw.rect(surface, (8, 6, 8), rect.move(0, 8))

            # Corpo da carta
            pygame.draw.rect(surface, bg, rect)
            # Faixa superior da raridade
            top_bar = pygame.Rect(rect.left + 4, rect.top + 4, rect.width - 8, 34)
            pygame.draw.rect(surface, (18, 14, 18), top_bar)
            pygame.draw.line(surface, col, (top_bar.left, top_bar.bottom), (top_bar.right, top_bar.bottom), 2)

            # Moldura dupla pixelada
            pygame.draw.rect(surface, COL_OUTLINE, rect, 4)
            pygame.draw.rect(surface, col, rect.inflate(-6, -6), 3)

            # Rótulo de raridade e tecla [1]/[2]/[3]
            draw_text_outlined(surface, rarity["label"], fonts["small"], col, (rect.left + 16, top_bar.top + 8), offset=1)
            draw_text_outlined(surface, f"[{i + 1}]", fonts["hud"], COL_WHITE, (rect.right - 38, top_bar.top + 6), offset=1)

            # Caixa do ícone pixel-art centralizada
            icon_box = pygame.Rect(rect.centerx - 44, rect.top + 56, 88, 88)
            pygame.draw.rect(surface, (18, 14, 16), icon_box)
            pygame.draw.rect(surface, col, icon_box, 2)
            icon_spr = self.icons[upg["id"]]
            icon_big = pygame.transform.scale(icon_spr, (64, 64))
            surface.blit(icon_big, icon_big.get_rect(center=icon_box.center))

            # Nome da evolução
            draw_text_outlined(surface, upg["name"], fonts["btn"], COL_WHITE, (rect.centerx, rect.top + 170), center=True, offset=1)

            # Nível atual -> próximo
            cur_lv = build.lv(upg["id"])
            lv_txt = f"NOVO! (NV. 1/{upg['max_level']})" if cur_lv == 0 else f"NV. {cur_lv} -> NV. {cur_lv + 1}/{upg['max_level']}"
            draw_text_outlined(surface, lv_txt, fonts["small"], COL_GOLD, (rect.centerx, rect.top + 198), center=True, offset=1)

            # Descrição
            for li, line in enumerate(upg["lines"]):
                draw_text_outlined(surface, line, fonts["small"], COL_CREAM, (rect.centerx, rect.top + 236 + li * 24), center=True, offset=1)

            # Rodapé da carta "CLIQUE PARA ESCOLHER"
            foot = pygame.Rect(rect.left + 20, rect.bottom - 48, rect.width - 40, 32)
            pygame.draw.rect(surface, col if hv > 0.4 else (34, 28, 30), foot)
            pygame.draw.rect(surface, COL_OUTLINE, foot, 2)
            ft_col = COL_OUTLINE if hv > 0.4 else col
            draw_text_outlined(surface, "ESCOLHER", fonts["small"], ft_col, foot.center, center=True, offset=0 if hv > 0.4 else 1)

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

        # Resumo discreto do build atual no rodapé (com fundo sólido para leitura limpa)
        foot_bar = pygame.Rect(self.width // 2 - 265, self.height - 40, 530, 28)
        pygame.draw.rect(surface, (16, 12, 18), foot_bar)
        pygame.draw.rect(surface, COL_WOOD_MID, foot_bar, 1)
        draw_text_outlined(
            surface,
            f"Evoluções ativas: {build.total_upgrades()}  |  Clique na carta ou aperte 1, 2 ou 3",
            fonts["small"],
            COL_CREAM,
            foot_bar.center,
            center=True,
            offset=1,
        )

        hover_any = any(r.collidepoint(mouse) for r in rects) or (rerolls_left > 0 and rr.collidepoint(mouse))
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)
