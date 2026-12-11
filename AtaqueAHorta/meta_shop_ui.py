import pygame

from meta_progression import (
    META_UPGRADE_DEFS,
    get_meta_upgrade_cost,
    get_meta_upgrade_level,
)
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
    COL_WOOD_DARK,
    COL_WOOD_LIGHT,
    COL_WOOD_MID,
    draw_pixel_button,
    draw_text_outlined,
    draw_wooden_panel,
)


def _render_icon(grid, palette, scale=4):
    h = len(grid)
    w = len(grid[0])
    surf = pygame.Surface((w * scale, h * scale), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = palette.get(ch)
            if col is not None:
                pygame.draw.rect(surf, col, (x * scale, y * scale, scale, scale))
    return surf


def _build_meta_icons():
    o = COL_OUTLINE
    return {
        "meta_damage": _render_icon(
            [
                ".....OO.",
                "....OYYO",
                "...OYWYO",
                "..OYYYO.",
                ".OYYYO..",
                "ORROO...",
                "ORRO....",
                ".OO.....",
            ],
            {"O": o, "Y": (248, 128, 66), "W": COL_WHITE, "R": (178, 56, 38)},
            scale=4,
        ),
        "meta_fire_rate": _render_icon(
            [
                "...OO...",
                "..OYYO..",
                ".OYWWYO.",
                "OYYYYYYO",
                ".OOYYOO.",
                "..OYYO..",
                ".OYYYO..",
                "..OOO...",
            ],
            {"O": o, "Y": COL_GOLD, "W": COL_WHITE},
            scale=4,
        ),
        "meta_max_hp": _render_icon(
            [
                ".OO..OO.",
                "ORROORRO",
                "ORWRRRRO",
                "ORRRRRRO",
                ".ORRRRO.",
                "..ORRO..",
                "...OO...",
                "........",
            ],
            {"O": o, "R": (236, 54, 78), "W": (255, 212, 224)},
            scale=4,
        ),
        "meta_agility": _render_icon(
            [
                "..OOOO..",
                ".OCCCCO.",
                "OCWWCCCO",
                ".OOCCCOO",
                "..OCCCCO",
                ".OCCCCCO",
                "OYYYYYYO",
                "OOOOOOOO",
            ],
            {"O": o, "C": COL_CYAN, "W": COL_WHITE, "Y": COL_GOLD},
            scale=4,
        ),
        "meta_crit": _render_icon(
            [
                "...OO...",
                "..OYYO..",
                "OOYWWYOO",
                "OYYOOYYO",
                "OOYWWYOO",
                "..OYYO..",
                "...OO...",
                "........",
            ],
            {"O": o, "Y": (255, 186, 56), "W": COL_WHITE},
            scale=4,
        ),
        "meta_spoils": _render_icon(
            [
                "..OOOO..",
                ".OYYYYO.",
                "..OOOO..",
                ".OGGGGO.",
                "OGGYYGGO",
                "OGYYYYGO",
                ".OGGGGO.",
                "..OOOO..",
            ],
            {"O": o, "G": (92, 186, 72), "Y": COL_GOLD},
            scale=4,
        ),
        "meta_luck": _render_icon(
            [
                ".OO..OO.",
                "OGGOOGGO",
                "OGWGGWGO",
                ".OOGGOO.",
                "OGGOOGGO",
                ".OOOGOO.",
                "...OG...",
                "...OO...",
            ],
            {"O": o, "G": (148, 92, 232), "W": (236, 214, 255)},
            scale=4,
        ),
        "meta_super": _render_icon(
            [
                "...OO...",
                "..OYYO..",
                ".OYWWYO.",
                "OYWWWWYO",
                "OYWWWWYO",
                ".OYWWYO.",
                "..OYYO..",
                "...OO...",
            ],
            {"O": o, "Y": COL_GOLD, "W": (255, 248, 198)},
            scale=4,
        ),
    }


def _make_spoils_gem(scale=2):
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
    return _render_icon(grid, {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE, "D": (196, 134, 24)}, scale=scale)


def _wrap_lines(text, font, max_w):
    words = text.split()
    lines = []
    cur = ""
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


class MetaShopUI:
    """Oficina de Melhorias Fixas (Meta-Progressão) compradas com Espólios."""

    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        self.icons = _build_meta_icons()
        self.icon_spoils = _make_spoils_gem(scale=2)
        self.feedback_msg = ""
        self.feedback_color = COL_GOLD
        self.feedback_timer = 0.0

    def open(self, run_spoils_earned=0):
        if run_spoils_earned > 0:
            self.set_feedback(f"Você trouxe +{run_spoils_earned} Espólios da última partida!", COL_GREEN_LIGHT, 3.2)
        else:
            self.feedback_msg = ""
            self.feedback_timer = 0.0

    def set_feedback(self, msg, color=COL_GOLD, duration=2.4):
        self.feedback_msg = msg
        self.feedback_color = color
        self.feedback_timer = duration

    def update(self, dt):
        if self.feedback_timer > 0:
            self.feedback_timer = max(0.0, self.feedback_timer - dt)

    def get_layout(self):
        pw, ph = 1120, 640
        panel = pygame.Rect((self.width - pw) // 2, (self.height - ph) // 2 - 4, pw, ph)

        grid_box = pygame.Rect(panel.left + 26, panel.top + 88, panel.width - 52, 462)
        cols, rows = 4, 2
        pad = 14
        gap_x, gap_y = 14, 14
        cw = (grid_box.width - pad * 2 - gap_x * (cols - 1)) // cols
        ch = (grid_box.height - pad * 2 - gap_y * (rows - 1)) // rows

        cards = []
        for idx, upg in enumerate(META_UPGRADE_DEFS):
            r_i = idx // cols
            c_i = idx % cols
            cx = grid_box.left + pad + c_i * (cw + gap_x)
            cy = grid_box.top + pad + r_i * (ch + gap_y)
            rect = pygame.Rect(cx, cy, cw, ch)
            buy_btn = pygame.Rect(rect.left + 12, rect.bottom - 44, rect.width - 24, 34)
            cards.append({"upg": upg, "rect": rect, "buy": buy_btn})

        btn_y = panel.bottom - 66
        back_btn = pygame.Rect(panel.left + 32, btn_y, 210, 46)
        skins_btn = pygame.Rect(panel.right - 312, btn_y, 280, 46)

        return {
            "panel": panel,
            "grid_box": grid_box,
            "cards": cards,
            "back": back_btn,
            "skins": skins_btn,
        }

    def draw(self, surface, fonts, meta, mouse_pos=None):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((10, 8, 14, 204))
        surface.blit(dim, (0, 0))

        mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()
        layout = self.get_layout()
        panel = layout["panel"]
        draw_wooden_panel(surface, panel, bg_alpha=248)

        # Cabeçalho + Saldo de Espólios
        draw_text_outlined(
            surface,
            "OFICINA DE MELHORIAS FIXAS",
            fonts["title"],
            COL_GOLD,
            (panel.centerx - 55, panel.top + 32),
            center=True,
        )
        draw_text_outlined(
            surface,
            "Use os Espólios que sobraram das partidas para fortalecer seu herói permanentemente!",
            fonts["small"],
            COL_CREAM,
            (panel.centerx - 55, panel.top + 64),
            center=True,
            offset=1,
        )

        spoils = int(meta.get("spoils", 0))
        sp_box = pygame.Rect(panel.right - 238, panel.top + 20, 214, 44)
        pygame.draw.rect(surface, (28, 20, 14), sp_box)
        pygame.draw.rect(surface, COL_GOLD, sp_box, 2)
        pygame.draw.rect(surface, COL_OUTLINE, sp_box.inflate(4, 4), 2)
        surface.blit(self.icon_spoils, (sp_box.left + 12, sp_box.centery - self.icon_spoils.get_height() // 2))
        draw_text_outlined(
            surface,
            f"ESPÓLIOS: {spoils}",
            fonts["hud"],
            COL_GOLD,
            (sp_box.left + 38, sp_box.centery - fonts["hud"].get_height() // 2),
            offset=1,
        )

        # Caixa principal dos cards
        grid_box = layout["grid_box"]
        pygame.draw.rect(surface, (28, 19, 14), grid_box)
        pygame.draw.rect(surface, COL_WOOD_LIGHT, grid_box, 2)
        pygame.draw.rect(surface, COL_OUTLINE, grid_box.inflate(4, 4), 2)

        hover_any = layout["back"].collidepoint(mouse) or layout["skins"].collidepoint(mouse)

        for item in layout["cards"]:
            upg = item["upg"]
            uid = upg["id"]
            rect = item["rect"]
            buy_rect = item["buy"]
            lv = get_meta_upgrade_level(meta, uid)
            max_lv = upg["max_level"]
            cost = get_meta_upgrade_cost(meta, uid)
            is_max = cost is None
            can_buy = (not is_max) and (spoils >= cost)
            is_hov = rect.collidepoint(mouse)
            if buy_rect.collidepoint(mouse) and not is_max:
                hover_any = True

            dr = rect.move(0, -2 if is_hov else 0)
            pygame.draw.rect(surface, (16, 10, 8), rect.move(0, 4))
            bg_col = (46, 34, 24) if is_hov else (34, 24, 18)
            pygame.draw.rect(surface, bg_col, dr)
            pygame.draw.rect(surface, upg["accent"], (dr.left + 3, dr.top + 3, dr.width - 6, 5))

            border_col = COL_GOLD if is_max else (upg["accent"] if can_buy and is_hov else COL_WOOD_MID)
            pygame.draw.rect(surface, COL_OUTLINE, dr, 3)
            pygame.draw.rect(surface, border_col, dr.inflate(-4, -4), 2)

            # Ícone + Nome + Nível
            icon = self.icons[uid]
            icon_box = pygame.Rect(dr.left + 12, dr.top + 16, 44, 44)
            pygame.draw.rect(surface, (22, 15, 12), icon_box)
            pygame.draw.rect(surface, upg["accent"], icon_box, 2)
            surface.blit(icon, icon.get_rect(center=icon_box.center))

            draw_text_outlined(surface, upg["name"], fonts["small"], COL_GOLD, (icon_box.right + 10, dr.top + 18), offset=1)
            lv_col = COL_GREEN_LIGHT if is_max else COL_CREAM
            draw_text_outlined(surface, f"NV. {lv}/{max_lv}", fonts["small"], lv_col, (icon_box.right + 10, dr.top + 38), offset=1)

            # Barrinha de níveis (pips)
            pip_y = icon_box.bottom + 8
            pip_gap = 5
            pip_w = (dr.width - 24 - pip_gap * (max_lv - 1)) // max_lv
            for i in range(max_lv):
                px = dr.left + 12 + i * (pip_w + pip_gap)
                filled = i < lv
                pygame.draw.rect(surface, upg["accent"] if filled else (22, 15, 12), (px, pip_y, pip_w, 8))
                pygame.draw.rect(surface, COL_OUTLINE, (px, pip_y, pip_w, 8), 1)

            # Descrição
            desc_y = pip_y + 14
            for li, line in enumerate(_wrap_lines(upg["desc"], fonts["small"], dr.width - 24)[:2]):
                draw_text_outlined(surface, line, fonts["small"], COL_CREAM, (dr.left + 12, desc_y + li * 17), offset=1)

            # Bônus atual -> próximo
            bonus_y = dr.bottom - 66
            if is_max:
                b_txt = f"ATIVO: {upg['bonus_fmt'](lv)}"
                b_col = COL_GREEN_LIGHT
            else:
                cur_s = upg["bonus_fmt"](lv) if lv > 0 else "0"
                nxt_s = upg["bonus_fmt"](lv + 1)
                b_txt = f"{cur_s}  ->  {nxt_s}"
                b_col = upg["accent"]
            draw_text_outlined(surface, b_txt, fonts["small"], b_col, (dr.centerx, bonus_y), center=True, offset=1)

            # Botão de compra
            b_draw = buy_rect.move(0, -2 if is_hov else 0)
            if is_max:
                draw_pixel_button(surface, b_draw, "NÍVEL MÁXIMO", fonts["small"], hovered=False, style="gold")
            elif can_buy:
                draw_pixel_button(
                    surface,
                    b_draw,
                    f"UPAR  ({cost} ESP.)",
                    fonts["small"],
                    hovered=buy_rect.collidepoint(mouse),
                    style="green",
                )
            else:
                draw_pixel_button(
                    surface,
                    b_draw,
                    f"{cost} ESPÓLIOS",
                    fonts["small"],
                    hovered=False,
                    style="wood",
                )

        # Rodapé
        draw_pixel_button(
            surface,
            layout["back"],
            "VOLTAR (ESC)",
            fonts["hud"],
            hovered=layout["back"].collidepoint(mouse),
            style="red",
        )

        if self.feedback_timer > 0 and self.feedback_msg:
            mid_txt = self.feedback_msg
            mid_col = self.feedback_color
        else:
            runs = int(meta.get("runs_played", 0))
            best_w = int(meta.get("best_infinite_wave", 0))
            mid_txt = f"PARTIDAS: {runs}  •  MELHOR ONDA INFINITA: {best_w}"
            mid_col = COL_CREAM
        draw_text_outlined(
            surface,
            mid_txt,
            fonts["small"],
            mid_col,
            (panel.centerx - 32, layout["back"].centery),
            center=True,
            offset=1,
        )

        draw_pixel_button(
            surface,
            layout["skins"],
            "SKINS & PROJÉTEIS",
            fonts["hud"],
            hovered=layout["skins"].collidepoint(mouse),
            style="gold",
        )

        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)

    def handle_event(self, evento, meta, virtual_pos=None, sfx=None):
        """Retorna ('buy', uid), ('open_skins', None), ('close', None) ou (None, None)."""
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                if sfx is not None:
                    sfx.play("click")
                return ("close", None)
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = virtual_pos if virtual_pos is not None else evento.pos
            layout = self.get_layout()
            if layout["back"].collidepoint(pos):
                if sfx is not None:
                    sfx.play("click")
                return ("close", None)
            if layout["skins"].collidepoint(pos):
                if sfx is not None:
                    sfx.play("click")
                return ("open_skins", None)
            for item in layout["cards"]:
                if item["buy"].collidepoint(pos):
                    uid = item["upg"]["id"]
                    cost = get_meta_upgrade_cost(meta, uid)
                    if cost is None:
                        if sfx is not None:
                            sfx.play("click")
                        self.set_feedback("Esta melhoria já está no máximo!", COL_GOLD)
                        return (None, None)
                    spoils = int(meta.get("spoils", 0))
                    if spoils >= cost:
                        if sfx is not None:
                            sfx.play("level_up")
                        return ("buy", uid)
                    if sfx is not None:
                        sfx.play("click")
                    self.set_feedback(f"Espólios insuficientes! Faltam {cost - spoils}.", COL_RED_LIGHT)
                    return (None, None)
        return (None, None)
