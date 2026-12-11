import math
import pygame

from meta_progression import get_skin_cost, is_easter_egg_skin, is_secret_skin, is_skin_unlocked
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
    draw_pixel_button,
    draw_text_outlined,
    draw_wooden_panel,
)
from player_sprites import (
    PLAYER_SKINS,
    STANDARD_SKINS,
    get_skin_info,
    load_player_animations,
    make_skin_projectile_sprites,
)
from settings_ui import CROSSHAIR_LABELS, CROSSHAIR_STYLES


def draw_crosshair_style(surface, style, mx, my, kick=0.0, t=None):
    """Renderiza qualquer um dos 5 estilos animados de mira (usado na partida e no preview de Skins)."""
    if t is None:
        t = pygame.time.get_ticks() / 1000.0
    mx, my = int(mx), int(my)
    style = style if style in CROSSHAIR_STYLES else "hotline"

    if style == "hotline":
        pulse = math.sin(t * 7.5) * 2.2
        gap = int(round(6 + pulse + kick * 9.0))
        arm = 9
        phase = (math.sin(t * 5.2) + 1.0) * 0.5
        col_main = (255, int(72 + 168 * phase), int(164 + 80 * (1.0 - phase)))
        col_acc = (72, 248, 255) if phase > 0.5 else (255, 224, 72)
        for (rx, ry), (rw, rh) in (
            ((mx - gap - arm, my - 2), (arm, 5)),
            ((mx + gap + 1, my - 2), (arm, 5)),
            ((mx - 2, my - gap - arm), (5, arm)),
            ((mx - 2, my + gap + 1), (5, arm)),
        ):
            pygame.draw.rect(surface, COL_OUTLINE, (rx - 1, ry - 1, rw + 2, rh + 2))
            pygame.draw.rect(surface, col_main, (rx, ry, rw, rh))
        rot = t * 1.8
        ring_r = gap + arm + 5
        for k in range(4):
            a = rot + k * (math.pi * 0.5) + math.pi * 0.25
            cx, cy = int(round(mx + math.cos(a) * ring_r)), int(round(my + math.sin(a) * ring_r))
            pygame.draw.rect(surface, COL_OUTLINE, (cx - 3, cy - 3, 6, 6))
            pygame.draw.rect(surface, col_acc, (cx - 2, cy - 2, 4, 4))
        pygame.draw.rect(surface, COL_OUTLINE, (mx - 3, my - 3, 6, 6))
        pygame.draw.rect(surface, COL_WHITE, (mx - 2, my - 2, 4, 4))

    elif style == "tactical":
        gap = int(round(5 + kick * 8.0))
        arm = 11
        for (rx, ry), (rw, rh) in (
            ((mx - gap - arm, my - 1), (arm, 3)),
            ((mx + gap + 1, my - 1), (arm, 3)),
            ((mx - 1, my - gap - arm), (3, arm)),
            ((mx - 1, my + gap + 1), (3, arm)),
        ):
            pygame.draw.rect(surface, COL_OUTLINE, (rx - 1, ry - 1, rw + 2, rh + 2))
            pygame.draw.rect(surface, COL_GOLD, (rx, ry, rw, rh))
        pygame.draw.rect(surface, COL_OUTLINE, (mx - 3, my - 3, 6, 6))
        pygame.draw.rect(surface, COL_GREEN_LIGHT, (mx - 2, my - 2, 4, 4))

    elif style == "circle":
        rad = int(round(13 + math.sin(t * 6.0) * 1.8 + kick * 7.0))
        pygame.draw.circle(surface, COL_OUTLINE, (mx, my), rad + 1, 4)
        pygame.draw.circle(surface, COL_CYAN, (mx, my), rad, 2)
        for k in range(4):
            a = t * 1.4 + k * (math.pi * 0.5)
            x1, y1 = int(mx + math.cos(a) * (rad - 4)), int(my + math.sin(a) * (rad - 4))
            x2, y2 = int(mx + math.cos(a) * (rad + 5)), int(my + math.sin(a) * (rad + 5))
            pygame.draw.line(surface, COL_PURPLE, (x1, y1), (x2, y2), 3)
        pygame.draw.circle(surface, COL_OUTLINE, (mx, my), 4)
        pygame.draw.circle(surface, COL_WHITE, (mx, my), 2)

    elif style == "diamond":
        rad = int(round(14 + math.sin(t * 6.5) * 2.0 + kick * 8.0))
        rot = t * 1.6
        pts = [(int(mx + math.cos(rot + k * math.pi * 0.5) * rad), int(my + math.sin(rot + k * math.pi * 0.5) * rad)) for k in range(4)]
        pygame.draw.polygon(surface, COL_OUTLINE, pts, 5)
        pygame.draw.polygon(surface, COL_GOLD, pts, 2)
        pygame.draw.rect(surface, COL_OUTLINE, (mx - 3, my - 3, 6, 6))
        pygame.draw.rect(surface, (255, 118, 88), (mx - 2, my - 2, 4, 4))

    else:  # classic_plus
        gap = int(round(4 + kick * 6.0))
        arm = 9
        for (rx, ry), (rw, rh) in (
            ((mx - gap - arm, my - 1), (arm, 3)),
            ((mx + gap + 1, my - 1), (arm, 3)),
            ((mx - 1, my - gap - arm), (3, arm)),
            ((mx - 1, my + gap + 1), (3, arm)),
        ):
            pygame.draw.rect(surface, COL_OUTLINE, (rx - 1, ry - 1, rw + 2, rh + 2))
            pygame.draw.rect(surface, COL_WHITE, (rx, ry, rw, rh))
        pygame.draw.rect(surface, COL_OUTLINE, (mx - 2, my - 2, 4, 4))
        pygame.draw.rect(surface, COL_RED_LIGHT, (mx - 1, my - 1, 2, 2))


POSE_MODES = (
    ("idle", "PARADO"),
    ("walk", "ANDAR"),
    ("jump", "PULAR"),
    ("shoot", "ATIRAR"),
    ("dash", "DASH"),
    ("celebrate", "VITÓRIA"),
)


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


def _make_lock_icon(scale=2):
    grid = [
        "..OOOO..",
        ".O....O.",
        ".O....O.",
        "OOOOOOOO",
        "OYYYYYYO",
        "OYYOOYYO",
        "OYYYYYYO",
        "OOOOOOOO",
    ]
    pal = {"O": COL_OUTLINE, "Y": COL_GOLD}
    surf = pygame.Surface((8 * scale, 8 * scale), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            c = pal.get(ch)
            if c is not None:
                pygame.draw.rect(surf, c, (x * scale, y * scale, scale, scale))
    return surf


def _make_spoils_icon(scale=2):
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
    pal = {"O": COL_OUTLINE, "Y": COL_GOLD, "W": COL_WHITE, "D": (196, 134, 24)}
    surf = pygame.Surface((8 * scale, 8 * scale), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            c = pal.get(ch)
            if c is not None:
                pygame.draw.rect(surf, c, (x * scale, y * scale, scale, scale))
    return surf


class SkinsUI:
    """Tela interativa de Guarda-Roupa de Skins (casacos, chapéus e projéteis exclusivos)."""

    def __init__(self, raw_player_surf, width=1280, height=720):
        self.width = width
        self.height = height
        self.t = 0.0
        self.selected_id = PLAYER_SKINS[0]["id"]
        self.equipped_id = PLAYER_SKINS[0]["id"]
        self.crosshair_style = "hotline"
        self.pose_idx = 0
        self.facing_right = True
        self._last_click_id = None
        self._last_click_ms = 0
        self.feedback_msg = ""
        self.feedback_timer = 0.0
        self.feedback_color = COL_GOLD

        self.icon_lock = _make_lock_icon(scale=2)
        self.icon_spoils = _make_spoils_icon(scale=2)

        # Pré-renderiza previews e projéteis de todas as skins
        self.card_anims = {}
        self.stage_anims = {}
        self.proj_icons = {}
        for skin in PLAYER_SKINS:
            sid = skin["id"]
            self.card_anims[sid] = load_player_animations(raw_player_surf, scale=3, skin_id=sid)
            self.stage_anims[sid] = load_player_animations(raw_player_surf, scale=5, skin_id=sid)
            self.proj_icons[sid] = make_skin_projectile_sprites(sid)["icon"]

    def open(self, current_skin_id, crosshair_style="hotline"):
        sid = get_skin_info(current_skin_id)["id"]
        self.equipped_id = sid
        self.selected_id = sid
        self.crosshair_style = crosshair_style if crosshair_style in CROSSHAIR_STYLES else "hotline"
        self.pose_idx = 0
        self.facing_right = True
        self._last_click_id = None
        self._last_click_ms = 0
        self.feedback_msg = ""
        self.feedback_timer = 0.0

    def set_feedback(self, msg, color=COL_GOLD, duration=2.4):
        self.feedback_msg = msg
        self.feedback_color = color
        self.feedback_timer = duration

    def update(self, dt):
        self.t += dt
        if self.feedback_timer > 0:
            self.feedback_timer = max(0.0, self.feedback_timer - dt)

    def get_layout(self):
        pw, ph = 1120, 640
        panel = pygame.Rect((self.width - pw) // 2, (self.height - ph) // 2 - 4, pw, ph)

        body_top = panel.top + 86
        body_h = 468
        showcase = pygame.Rect(panel.left + 24, body_top, 376, body_h)
        grid_box = pygame.Rect(showcase.right + 18, body_top, panel.right - 24 - (showcase.right + 18), body_h)

        # Palco interno do preview (topo do showcase)
        stage_rect = pygame.Rect(showcase.left + 14, showcase.top + 12, showcase.width - 28, 166)
        flip_btn = pygame.Rect(stage_rect.right - 82, stage_rect.top + 8, 74, 26)

        # Caixa do Ataque Único + Caixa do Ultimate Exclusivo
        proj_box = pygame.Rect(showcase.left + 14, stage_rect.bottom + 34, showcase.width - 28, 68)
        ult_box = pygame.Rect(showcase.left + 14, proj_box.bottom + 6, showcase.width - 28, 68)

        # Botões de pose (2 linhas x 3 colunas) na base do showcase
        pose_btns = []
        p_cols, p_rows = 3, 2
        p_gap = 6
        p_w = (showcase.width - 28 - p_gap * (p_cols - 1)) // p_cols
        p_h = 28
        p_y0 = showcase.bottom - 12 - p_rows * p_h - p_gap
        for idx, (code, label) in enumerate(POSE_MODES):
            r_i = idx // p_cols
            c_i = idx % p_cols
            rx = showcase.left + 14 + c_i * (p_w + p_gap)
            ry = p_y0 + r_i * (p_h + p_gap)
            pose_btns.append({"code": code, "label": label, "idx": idx, "rect": pygame.Rect(rx, ry, p_w, p_h)})

        # Grade 4x3 de cards de skins (11 skins incluindo 3 secretas de Troféu)
        cards = []
        cols, rows = 4, 3
        gap_x, gap_y = 10, 10
        inner_pad = 12
        cw = (grid_box.width - inner_pad * 2 - gap_x * (cols - 1)) // cols
        ch = (grid_box.height - inner_pad * 2 - gap_y * (rows - 1)) // rows
        for idx, skin in enumerate(STANDARD_SKINS):
            r_i = idx // cols
            c_i = idx % cols
            cx = grid_box.left + inner_pad + c_i * (cw + gap_x)
            cy = grid_box.top + inner_pad + r_i * (ch + gap_y)
            cards.append({"skin": skin, "rect": pygame.Rect(cx, cy, cw, ch)})

        # Botão Easter Egg Secreto [0x00] no cabeçalho superior esquerdo do painel!
        easter_btn = pygame.Rect(panel.left + 24, panel.top + 22, 168, 38)

        # Slot #12 (canto inferior direito da grade 4x3): Seletor de Mira com preview animado!
        ch_rect = pygame.Rect(
            grid_box.left + inner_pad + 3 * (cw + gap_x),
            grid_box.top + inner_pad + 2 * (ch + gap_y),
            cw,
            ch,
        )

        # Rodapé
        btn_y = panel.bottom - 66
        back_btn = pygame.Rect(panel.left + 28, btn_y, 200, 46)
        shop_btn = pygame.Rect(panel.centerx - 122, btn_y, 244, 46)
        equip_btn = pygame.Rect(panel.right - 308, btn_y, 280, 46)

        return {
            "panel": panel,
            "showcase": showcase,
            "stage": stage_rect,
            "flip": flip_btn,
            "proj_box": proj_box,
            "ult_box": ult_box,
            "pose_btns": pose_btns,
            "grid_box": grid_box,
            "cards": cards,
            "crosshair_card": ch_rect,
            "easter_btn": easter_btn,
            "back": back_btn,
            "shop": shop_btn,
            "equip": equip_btn,
        }

    def _get_preview_sprite(self, skin_id, animations_enabled=True):
        anims = self.stage_anims[skin_id]
        pack = anims["right" if self.facing_right else "left"]
        if not animations_enabled:
            return pack["idle"][0]
        pose = POSE_MODES[self.pose_idx][0]
        if pose == "idle":
            if (self.t % 3.2) > 3.05:
                return pack["idle"][2]
            return pack["idle"][int(self.t * 2.2) % 2]
        if pose == "walk":
            return pack["walk"][int(self.t * 8.0) % 4]
        if pose == "jump":
            return pack["jump"] if math.sin(self.t * 4.5) >= 0 else pack["fall"]
        if pose == "shoot":
            return pack["shoot_idle"] if int(self.t * 2.0) % 2 == 0 else pack["shoot_walk"][int(self.t * 8.0) % 2]
        if pose == "dash":
            return pack["dash"]
        if pose == "celebrate":
            return pack["celebrate"][int(self.t * 5.5) % 2]
        return pack["idle"][0]

    def draw(self, surface, fonts, meta, mouse_pos=None, animations_enabled=True, allow_shop_jump=True):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((10, 8, 14, 202))
        surface.blit(dim, (0, 0))

        mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()
        layout = self.get_layout()
        panel = layout["panel"]
        draw_wooden_panel(surface, panel, bg_alpha=248)

        # Cabeçalho + Saldo de Espólios no canto superior direito
        draw_text_outlined(
            surface,
            "GUARDA-ROUPA & PROJÉTEIS",
            fonts["title"],
            COL_GOLD,
            (panel.centerx - 55, panel.top + 32),
            center=True,
        )
        draw_text_outlined(
            surface,
            "Cada personagem possui Ataque Único e Ultimate [E] exclusivo!",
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

        # --- Coluna Esquerda: Palco de Preview + Projétil Exclusivo ---
        showcase = layout["showcase"]
        pygame.draw.rect(surface, (28, 19, 14), showcase)
        pygame.draw.rect(surface, COL_WOOD_LIGHT, showcase, 2)
        pygame.draw.rect(surface, COL_OUTLINE, showcase.inflate(4, 4), 2)

        sel_skin = get_skin_info(self.selected_id)
        sel_unlocked = is_skin_unlocked(meta, self.selected_id)
        sel_cost = get_skin_cost(self.selected_id)
        accent = sel_skin["accent"]
        stage = layout["stage"]

        # Céu + chão da horta no palco de preview
        pygame.draw.rect(surface, (42, 86, 128), stage)
        pygame.draw.rect(surface, (60, 122, 166), (stage.left, stage.top + 42, stage.width, stage.height - 72))
        grass_y = stage.bottom - 30
        pygame.draw.rect(surface, (62, 148, 52), (stage.left, grass_y, stage.width, 12))
        pygame.draw.rect(surface, (88, 182, 66), (stage.left, grass_y, stage.width, 4))
        pygame.draw.rect(surface, (112, 72, 42), (stage.left, grass_y + 12, stage.width, 18))
        pygame.draw.rect(surface, accent, stage, 3)
        pygame.draw.rect(surface, COL_OUTLINE, stage.inflate(4, 4), 2)

        # Tag da skin no canto superior esquerdo
        tag_surf = fonts["small"].render(sel_skin["tag"], True, COL_WHITE)
        tag_rect = pygame.Rect(stage.left + 8, stage.top + 8, tag_surf.get_width() + 14, 24)
        pygame.draw.rect(surface, (24, 16, 14), tag_rect)
        pygame.draw.rect(surface, accent, tag_rect, 2)
        draw_text_outlined(surface, sel_skin["tag"], fonts["small"], accent, tag_rect.center, center=True, offset=1)

        # Botão VIRAR
        draw_pixel_button(
            surface,
            layout["flip"],
            "VIRAR",
            fonts["small"],
            hovered=layout["flip"].collidepoint(mouse),
            style="wood",
        )

        # Sombra + Herói animado no centro do palco
        pose_code = POSE_MODES[self.pose_idx][0]
        hop_y = 0
        if animations_enabled and pose_code == "jump":
            hop_y = -int(abs(math.sin(self.t * 4.5)) * 18)
        elif animations_enabled and pose_code == "celebrate":
            hop_y = -int(abs(math.sin(self.t * 5.5)) * 9)

        foot_y = grass_y + 10
        sh_w = max(44, 66 + hop_y)
        sh_surf = pygame.Surface((sh_w, 15), pygame.SRCALPHA)
        pygame.draw.ellipse(sh_surf, (18, 12, 8, 130), (0, 0, sh_w, 15))
        surface.blit(sh_surf, (stage.centerx - sh_w // 2, foot_y - 7))

        hero_spr = self._get_preview_sprite(self.selected_id, animations_enabled=animations_enabled)
        surface.blit(hero_spr, hero_spr.get_rect(midbottom=(stage.centerx, foot_y + hop_y)))

        # Nome da Skin + status de bloqueio
        name_y = stage.bottom + 17
        draw_text_outlined(surface, sel_skin["name"].upper(), fonts["h2"], COL_GOLD, (showcase.centerx, name_y), center=True)

        # Caixa de Ataque Exclusivo da Skin
        pbox = layout["proj_box"]
        pygame.draw.rect(surface, (22, 15, 12), pbox)
        pygame.draw.rect(surface, accent, pbox, 2)
        proj = sel_skin["projectile"]
        p_icon = self.proj_icons[self.selected_id]
        icon_slot = pygame.Rect(pbox.left + 8, pbox.top + 9, 48, 50)
        pygame.draw.rect(surface, (36, 26, 20), icon_slot)
        pygame.draw.rect(surface, COL_WOOD_MID, icon_slot, 2)
        if animations_enabled and proj.get("spin_speed", 0) > 0:
            rot_icon = pygame.transform.rotate(p_icon, (self.t * 180.0) % 360.0)
            surface.blit(rot_icon, rot_icon.get_rect(center=icon_slot.center))
        else:
            bob = int(math.sin(self.t * 4.0) * 2) if animations_enabled else 0
            surface.blit(p_icon, p_icon.get_rect(center=(icon_slot.centerx, icon_slot.centery + bob)))

        tx = icon_slot.right + 10
        draw_text_outlined(surface, f"ATAQUE: {proj['name'].upper()}", fonts["small"], accent, (tx, pbox.top + 6), offset=1)
        eff_lines = _wrap_lines(proj["effect"], fonts["small"], pbox.right - tx - 8)
        for i, line in enumerate(eff_lines[:2]):
            draw_text_outlined(surface, line, fonts["small"], COL_CREAM, (tx, pbox.top + 26 + i * 17), offset=1)

        # Caixa de Ultimate [E] Exclusivo da Skin
        ubox = layout["ult_box"]
        ult = sel_skin.get("ultimate", {"name": "Super Horta", "desc": "Rajada especial poderosa!", "color": COL_GOLD})
        ucol = ult.get("color", COL_GOLD)
        pygame.draw.rect(surface, (24, 18, 30), ubox)
        pygame.draw.rect(surface, ucol, ubox, 2)
        draw_text_outlined(surface, f"ULT [E]: {ult['name'].upper()}", fonts["small"], ucol, (ubox.left + 10, ubox.top + 6), offset=1)
        ult_lines = _wrap_lines(ult["desc"], fonts["small"], ubox.width - 20)
        for i, line in enumerate(ult_lines[:2]):
            draw_text_outlined(surface, line, fonts["small"], COL_CREAM, (ubox.left + 10, ubox.top + 26 + i * 17), offset=1)

        # Feedback rápido se tentou comprar sem espólios
        if self.feedback_timer > 0 and self.feedback_msg:
            draw_text_outlined(
                surface,
                self.feedback_msg,
                fonts["small"],
                self.feedback_color,
                (showcase.centerx, ubox.bottom + 13),
                center=True,
                offset=1,
            )
        else:
            status_txt = "DESBLOQUEADA!" if sel_unlocked else (
                "EASTER EGG • 100% SKINS + 100% TROFÉUS"
                if is_easter_egg_skin(self.selected_id)
                else ("BLOQUEADA  •  DESBLOQUEIE VIA TROFÉU" if sel_cost < 0 else f"BLOQUEADA  •  CUSTO: {sel_cost} ESPÓLIOS")
            )
            status_col = COL_GREEN_LIGHT if sel_unlocked else (COL_PURPLE if sel_cost < 0 else (COL_GOLD if spoils >= sel_cost else COL_RED_LIGHT))
            draw_text_outlined(
                surface,
                status_txt,
                fonts["small"],
                status_col,
                (showcase.centerx, ubox.bottom + 13),
                center=True,
                offset=1,
            )

        # Botões de Pose
        for pbtn in layout["pose_btns"]:
            is_cur = pbtn["idx"] == self.pose_idx
            draw_pixel_button(
                surface,
                pbtn["rect"],
                pbtn["label"],
                fonts["small"],
                hovered=pbtn["rect"].collidepoint(mouse),
                style="gold" if is_cur else "wood",
            )

        # --- Coluna Direita: Grade 4x2 de Skins ---
        grid_box = layout["grid_box"]
        pygame.draw.rect(surface, (28, 19, 14), grid_box)
        pygame.draw.rect(surface, COL_WOOD_LIGHT, grid_box, 2)
        pygame.draw.rect(surface, COL_OUTLINE, grid_box.inflate(4, 4), 2)

        hover_any = (
            layout["back"].collidepoint(mouse)
            or layout["equip"].collidepoint(mouse)
            or layout["flip"].collidepoint(mouse)
            or (allow_shop_jump and layout["shop"].collidepoint(mouse))
            or any(pb["rect"].collidepoint(mouse) for pb in layout["pose_btns"])
        )

        for card in layout["cards"]:
            skin = card["skin"]
            sid = skin["id"]
            rect = card["rect"]
            unlocked = is_skin_unlocked(meta, sid)
            cost = get_skin_cost(sid)
            is_sel = sid == self.selected_id
            is_eq = sid == self.equipped_id
            is_hov = rect.collidepoint(mouse)
            if is_hov:
                hover_any = True

            lift = -3 if (is_hov or is_sel) else 0
            dr = rect.move(0, lift)
            pygame.draw.rect(surface, (16, 10, 8), rect.move(0, 4))

            if unlocked:
                bg_col = (54, 40, 28) if is_sel else ((44, 32, 24) if is_hov else (34, 24, 18))
            else:
                bg_col = (40, 30, 24) if is_sel else ((32, 24, 20) if is_hov else (24, 18, 16))
            pygame.draw.rect(surface, bg_col, dr)

            # Faixa colorida de destaque no topo do card
            top_col = skin["accent"] if unlocked else (96, 86, 78)
            pygame.draw.rect(surface, top_col, (dr.left + 3, dr.top + 3, dr.width - 6, 5))

            border_col = (
                COL_GOLD
                if is_sel
                else (COL_GREEN_LIGHT if is_eq else (COL_WOOD_LIGHT if is_hov else COL_WOOD_MID))
            )
            pygame.draw.rect(surface, COL_OUTLINE, dr, 3)
            pygame.draw.rect(surface, border_col, dr.inflate(-4, -4), 2)

            # Badge superior: EQUIPADA ou PREÇO + CADEADO
            if is_eq:
                badge = pygame.Rect(dr.left + 8, dr.top + 12, dr.width - 16, 20)
                pygame.draw.rect(surface, (24, 72, 34), badge)
                pygame.draw.rect(surface, COL_GREEN_LIGHT, badge, 1)
                draw_text_outlined(surface, "EQUIPADA", fonts["small"], COL_GREEN_LIGHT, badge.center, center=True, offset=1)
            elif not unlocked:
                badge = pygame.Rect(dr.left + 8, dr.top + 10, dr.width - 16, 20)
                if is_secret_skin(sid):
                    pygame.draw.rect(surface, (42, 20, 58), badge)
                    pygame.draw.rect(surface, COL_PURPLE, badge, 1)
                    surface.blit(self.icon_lock, (badge.left + 4, badge.centery - self.icon_lock.get_height() // 2))
                    draw_text_outlined(
                        surface,
                        "TROFÉU",
                        fonts["small"],
                        COL_GOLD,
                        (badge.centerx + 8, badge.centery),
                        center=True,
                        offset=1,
                    )
                else:
                    can_buy = spoils >= cost
                    pygame.draw.rect(surface, (48, 36, 18) if can_buy else (30, 20, 18), badge)
                    pygame.draw.rect(surface, COL_GOLD if can_buy else COL_WOOD_MID, badge, 1)
                    surface.blit(self.icon_lock, (badge.left + 4, badge.centery - self.icon_lock.get_height() // 2))
                    draw_text_outlined(
                        surface,
                        f"{cost} ESP.",
                        fonts["small"],
                        COL_GOLD if can_buy else COL_MUTED,
                        (badge.centerx + 8, badge.centery),
                        center=True,
                        offset=1,
                    )

            # Sprite preview no centro do card
            card_pack = self.card_anims[sid]["right"]
            if animations_enabled and (is_sel or is_hov):
                spr = card_pack["walk"][int(self.t * 6.5) % 4] if is_sel else card_pack["idle"][int(self.t * 2.5) % 2]
            else:
                spr = card_pack["idle"][0]
            if not unlocked:
                spr = spr.copy()
                spr.fill((175, 168, 164, 255), special_flags=pygame.BLEND_RGBA_MULT)

            spr_y = dr.bottom - 22
            max_spr_h = dr.height - 54
            if spr.get_height() > max_spr_h:
                ratio_s = max_spr_h / float(spr.get_height())
                spr = pygame.transform.scale(spr, (max(1, int(round(spr.get_width() * ratio_s))), max_spr_h))
            pygame.draw.ellipse(surface, (18, 12, 10), (dr.centerx - 19, spr_y - 5, 38, 8))
            surface.blit(spr, spr.get_rect(midbottom=(dr.centerx, spr_y)))

            # Mini ícone do projétil no canto inferior direito do card
            mini_p = self.proj_icons[sid]
            surface.blit(mini_p, mini_p.get_rect(center=(dr.right - 18, dr.bottom - 38)))

            # Nome da skin na base do card
            name_col = COL_GOLD if is_sel else (COL_CREAM if unlocked else COL_MUTED)
            draw_text_outlined(
                surface,
                skin["name"],
                fonts["small"],
                name_col,
                (dr.centerx, dr.bottom - 14),
                center=True,
                offset=1,
            )

        # Card #12: Seletor de Mira com Preview Animado!
        ch_card = layout["crosshair_card"]
        ch_hov = ch_card.collidepoint(mouse)
        if ch_hov:
            hover_any = True
        pygame.draw.rect(surface, (34, 24, 44) if ch_hov else (24, 18, 32), ch_card)
        pygame.draw.rect(surface, COL_GOLD if ch_hov else COL_CYAN, ch_card, 2)
        draw_text_outlined(surface, "MIRA [CLIQUE]", fonts["small"], COL_CYAN, (ch_card.centerx, ch_card.top + 14), center=True, offset=1)
        draw_crosshair_style(surface, self.crosshair_style, ch_card.centerx, ch_card.centery - 2, t=self.t if animations_enabled else 0.0)
        ch_name = CROSSHAIR_LABELS.get(self.crosshair_style, self.crosshair_style)
        draw_text_outlined(surface, ch_name, fonts["small"], COL_GOLD, (ch_card.centerx, ch_card.bottom - 18), center=True, offset=1)

        # Botão Easter Egg [0x00] no canto superior esquerdo do painel
        eb = layout["easter_btn"]
        ee_unlocked = is_skin_unlocked(meta, "debug_stickman")
        ee_sel = self.selected_id == "debug_stickman"
        ee_hov = eb.collidepoint(mouse)
        if ee_hov:
            hover_any = True
        pygame.draw.rect(surface, (14, 30, 20) if (ee_unlocked or ee_sel) else (22, 16, 26), eb, border_radius=6)
        pygame.draw.rect(surface, (72, 255, 118) if (ee_sel or ee_unlocked) else (98, 72, 118), eb, 2, border_radius=6)
        ee_lbl = "[0x00] ENTITY" if ee_unlocked else "[0x00] ???"
        draw_text_outlined(surface, ee_lbl, fonts["small"], (72, 255, 118) if ee_unlocked else COL_MUTED, eb.center, center=True, offset=1)

        # --- Rodapé ---
        draw_pixel_button(
            surface,
            layout["back"],
            "VOLTAR (ESC)",
            fonts["hud"],
            hovered=layout["back"].collidepoint(mouse),
            style="red",
        )

        if allow_shop_jump:
            draw_pixel_button(
                surface,
                layout["shop"],
                "OFICINA MELHORIAS",
                fonts["hud"],
                hovered=layout["shop"].collidepoint(mouse),
                style="cyan",
            )

        btn_disabled = False
        if not sel_unlocked:
            if is_secret_skin(self.selected_id):
                btn_lbl = "GANHE NO TROFÉU"
                btn_style = "wood"
                btn_disabled = True
            else:
                can_buy = spoils >= sel_cost
                btn_lbl = f"DESBLOQUEAR ({sel_cost})" if can_buy else f"FALTAM {sel_cost - spoils} ESP."
                btn_style = "gold" if can_buy else "wood"
        elif self.selected_id == self.equipped_id:
            btn_lbl = "USAR ESTA SKIN"
            btn_style = "green"
        else:
            btn_lbl = "EQUIPAR & SALVAR"
            btn_style = "green"

        draw_pixel_button(
            surface,
            layout["equip"],
            btn_lbl,
            fonts["hud"],
            hovered=(not btn_disabled) and layout["equip"].collidepoint(mouse),
            style=btn_style,
            disabled=btn_disabled,
        )

        draw_text_outlined(
            surface,
            "Setas/WASD: Navegar  |  ESPAÇO: Trocar Pose  |  ENTER: Desbloquear/Equipar  |  ESC: Voltar",
            fonts["small"],
            COL_CREAM,
            (panel.centerx, panel.bottom + 18),
            center=True,
            offset=1,
        )

        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)

    def handle_event(self, evento, meta, virtual_pos=None, sfx=None, allow_shop_jump=True):
        """Retorna ('equip', skin_id), ('unlock', skin_id), ('open_shop', None), ('close', None) ou (None, None)."""
        def _confirm_selected():
            if is_skin_unlocked(meta, self.selected_id):
                if sfx is not None:
                    sfx.play("draft")
                return ("equip", self.selected_id)
            if is_secret_skin(self.selected_id):
                if sfx is not None:
                    sfx.play("hit")
                self.set_feedback("Skin secreta! Complete o Troféu correspondente.", COL_GOLD)
                return (None, None)
            cost = get_skin_cost(self.selected_id)
            spoils = int(meta.get("spoils", 0))
            if spoils >= cost:
                if sfx is not None:
                    sfx.play("level_up")
                return ("unlock", self.selected_id)
            if sfx is not None:
                sfx.play("click")
            self.set_feedback(f"Espólios insuficientes! Faltam {cost - spoils}.", COL_RED_LIGHT)
            return (None, None)

        if evento.type == pygame.KEYDOWN:
            ids = [s["id"] for s in PLAYER_SKINS]
            cur_idx = ids.index(self.selected_id) if self.selected_id in ids else 0
            if evento.key == pygame.K_ESCAPE:
                if sfx is not None:
                    sfx.play("click")
                return ("close", None)
            if evento.key == pygame.K_RETURN:
                return _confirm_selected()
            if evento.key == pygame.K_SPACE:
                self.pose_idx = (self.pose_idx + 1) % len(POSE_MODES)
                if sfx is not None:
                    sfx.play("click")
                return (None, None)
            if evento.key in (pygame.K_RIGHT, pygame.K_d):
                self.selected_id = ids[(cur_idx + 1) % len(ids)]
                if sfx is not None:
                    sfx.play("click")
                return (None, None)
            if evento.key in (pygame.K_LEFT, pygame.K_a):
                self.selected_id = ids[(cur_idx - 1) % len(ids)]
                if sfx is not None:
                    sfx.play("click")
                return (None, None)
            if evento.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_id = ids[(cur_idx + 4) % len(ids)]
                if sfx is not None:
                    sfx.play("click")
                return (None, None)
            if evento.key in (pygame.K_UP, pygame.K_w):
                self.selected_id = ids[(cur_idx - 4) % len(ids)]
                if sfx is not None:
                    sfx.play("click")
                return (None, None)

        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = virtual_pos if virtual_pos is not None else evento.pos
            layout = self.get_layout()
            if layout["back"].collidepoint(pos):
                if sfx is not None:
                    sfx.play("click")
                return ("close", None)
            if allow_shop_jump and layout["shop"].collidepoint(pos):
                if sfx is not None:
                    sfx.play("click")
                return ("open_shop", None)
            if layout["equip"].collidepoint(pos):
                return _confirm_selected()
            if layout["easter_btn"].collidepoint(pos):
                self.selected_id = "debug_stickman"
                if sfx is not None:
                    sfx.play("click")
                return (None, None)
            if layout["crosshair_card"].collidepoint(pos):
                idx = CROSSHAIR_STYLES.index(self.crosshair_style) if self.crosshair_style in CROSSHAIR_STYLES else 0
                self.crosshair_style = CROSSHAIR_STYLES[(idx + 1) % len(CROSSHAIR_STYLES)]
                if sfx is not None:
                    sfx.play("click")
                return ("crosshair", self.crosshair_style)
            if layout["flip"].collidepoint(pos):
                self.facing_right = not self.facing_right
                if sfx is not None:
                    sfx.play("click")
                return (None, None)
            for pbtn in layout["pose_btns"]:
                if pbtn["rect"].collidepoint(pos):
                    self.pose_idx = pbtn["idx"]
                    if sfx is not None:
                        sfx.play("click")
                    return (None, None)
            now_ms = pygame.time.get_ticks()
            for card in layout["cards"]:
                if card["rect"].collidepoint(pos):
                    sid = card["skin"]["id"]
                    if sid == self._last_click_id and (now_ms - self._last_click_ms) < 420:
                        self.selected_id = sid
                        return _confirm_selected()
                    self.selected_id = sid
                    self._last_click_id = sid
                    self._last_click_ms = now_ms
                    if sfx is not None:
                        sfx.play("click")
                    return (None, None)

        return (None, None)
