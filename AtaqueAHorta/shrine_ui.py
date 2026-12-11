import random
import pygame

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
    COL_WOOD_LIGHT,
    COL_WOOD_MID,
    _render_pixel_grid,
    draw_pixel_button,
    draw_text_outlined,
    draw_wooden_panel,
)


def _make_merchant_portrait(scale=5):
    """Retrato pixel-art do Espantalho Mercador da Horta."""
    grid = [
        "....OOOOOOOO....",
        "...OYYYYYYYYO...",
        "..OYDDDDDDDDYO..",
        "OOYYYYYYYYYYYYOO",
        ".OOOWWWWWWWWOOO.",
        "..OWWKKWWKKWWO..",
        "..OWWYYWWYYWWO..",
        "..OWWWWDDWWWWO..",
        "..OWWKWWWWKWWO..",
        "...OWWKKKKWWO...",
        "....OOOOOOOO....",
        "..OOPPPPPPPPOO..",
        ".OPPPYYYYYYPPPO.",
        ".OPPPYYYYYYPPPO.",
        "..OOOOOOOOOOOO..",
    ]
    pal = {
        "O": COL_OUTLINE,
        "Y": (244, 186, 62),
        "D": (176, 114, 34),
        "W": (222, 184, 128),
        "K": (32, 22, 24),
        "P": (108, 56, 152),
    }
    return _render_pixel_grid(grid, pal, scale)


SHRINE_OFFER_DEFS = [
    {
        "id": "blood_pact",
        "title": "Pacto da Raiz",
        "tag": "SACRIFÍCIO",
        "gain": "Ganhe 1 Carta ÉPICA/RARA aleatória + 25% Ultimate!",
        "cost": "Custo: -1 Coração Máximo (mínimo 2).",
        "accent": COL_PURPLE,
    },
    {
        "id": "combo_alchemy",
        "title": "Alquimia do Combo",
        "tag": "EVOLUÇÃO",
        "gain": "Evolua instantaneamente +1 nível em uma carta do seu Build!",
        "cost": "Custo: Zera 40% do seu Combo atual.",
        "accent": COL_GOLD,
    },
    {
        "id": "greedy_harvest",
        "title": "Colheita Gananciosa",
        "tag": "TESOURO",
        "gain": "Receba +45 Espólios imediatos + 2 Sementes + 2 Água!",
        "cost": "Custo: Próxima onda terá +1 Elite furioso extra.",
        "accent": (248, 168, 54),
    },
    {
        "id": "dew_blessing",
        "title": "Bênção do Orvalho",
        "tag": "SOBREVIVÊNCIA",
        "gain": "Restaura TODA a Vida + ativa Escudo Protetor!",
        "cost": "Custo: -20% da sua Pontuação atual.",
        "accent": COL_CYAN,
    },
    {
        "id": "quick_forge",
        "title": "Forja Relâmpago",
        "tag": "PODER",
        "gain": "+1 Reroll extra + Ultimate 100% carregado agora!",
        "cost": "Custo: Perde 1 Coração atual (nunca mata).",
        "accent": COL_RED_LIGHT,
    },
    {
        "id": "forbidden_garden",
        "title": "Jardim Proibido",
        "tag": "HORTA",
        "gain": "Planta Girassóis maduros nos canteiros vazios + 2 Água!",
        "cost": "Custo: Remove Escudo ativo (ou -10% pontos).",
        "accent": COL_GREEN_LIGHT,
    },
]


def _wrap_text(text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if font.size(cand)[0] <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def roll_shrine_offers(can_blood=True, has_upgradable=True):
    pool = []
    for o in SHRINE_OFFER_DEFS:
        if o["id"] == "blood_pact" and not can_blood:
            continue
        if o["id"] == "combo_alchemy" and not has_upgradable:
            continue
        pool.append(o)
    if len(pool) < 2:
        pool = list(SHRINE_OFFER_DEFS)
    return random.sample(pool, 2)


class ShrineEventUI:
    """Modal tático do Espantalho Mercador / Altar da Colheita entre ondas."""

    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        self.portrait = _make_merchant_portrait(scale=5)
        self.offers = []
        self.title = "ESPANTALHO MERCADOR"
        self.subtitle = "Escolha 1 oferta de risco/recompensa — ou recuse e siga em frente!"
        self.after_callback = None
        self.focus_idx = 0

    def open(self, offers, title=None, subtitle=None, after_callback=None):
        self.offers = list(offers[:2])
        self.title = title or "ESPANTALHO MERCADOR"
        self.subtitle = subtitle or "Escolha 1 oferta de risco/recompensa — ou recuse e siga em frente!"
        self.after_callback = after_callback
        self.focus_idx = 0

    def get_layout(self):
        pw, ph = 860, 460
        panel = pygame.Rect((self.width - pw) // 2, (self.height - ph) // 2, pw, ph)
        cw = 372
        ch = 212
        gap = 28
        x0 = panel.centerx - cw - gap // 2
        cy = panel.top + 158
        cards = [
            pygame.Rect(x0, cy, cw, ch),
            pygame.Rect(x0 + cw + gap, cy, cw, ch),
        ]
        skip_btn = pygame.Rect(panel.centerx - 135, panel.bottom - 58, 270, 42)
        return {"panel": panel, "cards": cards, "skip": skip_btn}

    def draw(self, surface, fonts, mouse_pos=None):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((8, 6, 14, 198))
        surface.blit(dim, (0, 0))

        lay = self.get_layout()
        panel = lay["panel"]
        mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()

        draw_wooden_panel(surface, panel, bg_alpha=248, border_color=COL_GOLD)

        # Cabeçalho com retrato do Espantalho Mercador
        p_box = pygame.Rect(panel.left + 32, panel.top + 22, 92, 92)
        pygame.draw.rect(surface, (24, 18, 30), p_box, border_radius=8)
        pygame.draw.rect(surface, COL_GOLD, p_box, 2, border_radius=8)
        surface.blit(self.portrait, self.portrait.get_rect(center=p_box.center))

        tx = p_box.right + 20
        draw_text_outlined(surface, self.title, fonts["title"], COL_GOLD, (tx, panel.top + 30), offset=1)
        draw_text_outlined(surface, self.subtitle, fonts["small"], COL_CREAM, (tx, panel.top + 72), offset=1)
        draw_text_outlined(surface, "\"Tudo na horta tem um preço... escolha com sabedoria!\"", fonts["small"], (218, 188, 128), (tx, panel.top + 96), offset=1)

        # 2 Cards de Oferta
        for idx, offer in enumerate(self.offers[:2]):
            card = lay["cards"][idx]
            hov = card.collidepoint(mouse) or (idx == self.focus_idx)
            acc = offer["accent"]
            pygame.draw.rect(surface, (34, 24, 42) if hov else (24, 18, 30), card, border_radius=8)
            pygame.draw.rect(surface, COL_GOLD if hov else acc, card, 3 if hov else 2, border_radius=8)

            # Tag + tecla [1] / [2]
            tag_r = pygame.Rect(card.left + 14, card.top + 12, 130, 22)
            pygame.draw.rect(surface, (18, 14, 24), tag_r, border_radius=4)
            pygame.draw.rect(surface, acc, tag_r, 1, border_radius=4)
            draw_text_outlined(surface, offer["tag"], fonts["small"], acc, tag_r.center, center=True, offset=1)
            draw_text_outlined(surface, f"[{idx + 1}]", fonts["hud"], COL_GOLD, (card.right - 26, card.top + 12), offset=1)

            draw_text_outlined(surface, offer["title"].upper(), fonts["h2"], COL_WHITE, (card.centerx, card.top + 54), center=True, offset=1)

            # Ganho (verde)
            gy = card.top + 82
            for line in _wrap_text(offer["gain"], fonts["small"], card.width - 28)[:2]:
                draw_text_outlined(surface, line, fonts["small"], COL_GREEN_LIGHT, (card.centerx, gy), center=True, offset=1)
                gy += 20

            # Custo (vermelho/âmbar)
            cy = card.top + 132
            for line in _wrap_text(offer["cost"], fonts["small"], card.width - 28)[:2]:
                draw_text_outlined(surface, line, fonts["small"], COL_RED_LIGHT, (card.centerx, cy), center=True, offset=1)
                cy += 20

            btn_r = pygame.Rect(card.left + 26, card.bottom - 38, card.width - 52, 28)
            draw_pixel_button(surface, btn_r, "ACEITAR OFERTA", fonts["small"], hovered=hov, style="gold" if hov else "wood")

        draw_pixel_button(
            surface,
            lay["skip"],
            "RECUSAR E SEGUIR  [ESC]",
            fonts["small"],
            hovered=lay["skip"].collidepoint(mouse),
            style="wood",
        )

    def handle_event(self, evento, to_virtual_pos, sfx=None):
        """Retorna ('pick', offer_id), ('skip', None) ou (None, None)."""
        lay = self.get_layout()
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                if sfx:
                    sfx.play("click")
                return ("skip", None)
            if evento.key == pygame.K_1 and len(self.offers) >= 1:
                return ("pick", self.offers[0]["id"])
            if evento.key == pygame.K_2 and len(self.offers) >= 2:
                return ("pick", self.offers[1]["id"])
            if evento.key in (pygame.K_LEFT, pygame.K_a):
                self.focus_idx = 0
                if sfx:
                    sfx.play("click")
            elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                self.focus_idx = min(1, len(self.offers) - 1)
                if sfx:
                    sfx.play("click")
            elif evento.key in (pygame.K_RETURN, pygame.K_SPACE) and self.offers:
                return ("pick", self.offers[min(self.focus_idx, len(self.offers) - 1)]["id"])
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = to_virtual_pos(evento.pos)
            if lay["skip"].collidepoint(pos):
                if sfx:
                    sfx.play("click")
                return ("skip", None)
            for idx, rect in enumerate(lay["cards"]):
                if idx < len(self.offers) and rect.collidepoint(pos):
                    return ("pick", self.offers[idx]["id"])
        return (None, None)
