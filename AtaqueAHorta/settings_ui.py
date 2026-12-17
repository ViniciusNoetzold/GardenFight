import json
import os

import pygame

from pixel_art import (
    COL_CREAM,
    COL_GOLD,
    COL_GREEN,
    COL_GREEN_DARK,
    COL_MUTED,
    COL_OUTLINE,
    COL_WHITE,
    COL_WOOD_DARK,
    COL_WOOD_LIGHT,
    COL_WOOD_MID,
    draw_pixel_button,
    draw_text_outlined,
    draw_wooden_panel,
)
from player_sprites import VALID_SKIN_IDS


ASPECT_MODES = ("16:9", "4:3", "ESTENDER")
GRAPHICS_QUALITIES = ("low", "medium", "high", "ultra")
GRAPHICS_QUALITY_LABELS = {
    "low": "BAIXO",
    "medium": "MÉDIO",
    "high": "ALTO",
    "ultra": "ULTRA",
}
COMBAT_TEXT_MODES = ("full", "clean")
COMBAT_TEXT_LABELS = {
    "full": "COMPLETO",
    "clean": "CLEAN",
}
INFINITE_MAP_MODES = ("rotate5", "0", "1", "2", "3", "4", "5")
INFINITE_MAP_LABELS = {
    "rotate5": "ROTATIVO (5 ONDAS)",
    "0": "1. Horta Ensolarada",
    "1": "2. Estufa da Floresta",
    "2": "3. Horta do Pôr do Sol",
    "3": "4. Horta Vulcânica",
    "4": "5. Canteiro de Raízes",
    "5": "6. Jardim Noturno Real",
}

CROSSHAIR_STYLES = ("hotline", "tactical", "circle", "diamond", "classic_plus")
CROSSHAIR_LABELS = {
    "hotline": "Hotline Neon",
    "tactical": "Tática Dourada",
    "circle": "Anel Arcano",
    "diamond": "Losango Real",
    "classic_plus": "Cruz Clássica",
}

DEFAULT_SETTINGS = {
    "audio_master": True,
    "music_enabled": True,
    "music_volume": 75,
    "sfx_enabled": True,
    "sfx_volume": 80,
    "voice_enabled": False,
    "dialogue_blips": True,
    "fullscreen": False,
    "aspect_mode": "16:9",
    "graphics_quality": "high",
    "smooth_scale": False,
    "particles_enabled": True,
    "animations_enabled": True,
    "screen_shake": True,
    "duel_pause": True,
    "show_fps": False,
    "colorblind_mode": False,
    "combat_text_mode": "full",
    "effects_opacity": 100,
    "camera_zoom": 100,
    "infinite_map_mode": "rotate5",
    "show_dps": False,
    "show_aim_line": True,
    "crosshair_style": "hotline",
    "player_name": "",
    "player_skin": "classic",
}


def normalize_settings(raw):
    cfg = dict(DEFAULT_SETTINGS)
    if not isinstance(raw, dict):
        return cfg
    for key in (
        "audio_master",
        "music_enabled",
        "sfx_enabled",
        "voice_enabled",
        "dialogue_blips",
        "fullscreen",
        "smooth_scale",
        "particles_enabled",
        "animations_enabled",
        "screen_shake",
        "duel_pause",
        "show_fps",
        "colorblind_mode",
        "show_dps",
        "show_aim_line",
    ):
        if key in raw:
            cfg[key] = bool(raw[key])
    for key in ("music_volume", "sfx_volume"):
        if key in raw:
            try:
                val = int(round(float(raw[key])))
            except (TypeError, ValueError):
                val = DEFAULT_SETTINGS[key]
            cfg[key] = max(0, min(100, val))
    if "effects_opacity" in raw:
        try:
            op = int(round(float(raw["effects_opacity"]) / 20.0) * 20)
        except (TypeError, ValueError):
            op = 100
        cfg["effects_opacity"] = max(20, min(100, op))
    if raw.get("aspect_mode") in ASPECT_MODES:
        cfg["aspect_mode"] = raw["aspect_mode"]
    if raw.get("graphics_quality") in GRAPHICS_QUALITIES:
        cfg["graphics_quality"] = raw["graphics_quality"]
    if raw.get("combat_text_mode") in COMBAT_TEXT_MODES:
        cfg["combat_text_mode"] = raw["combat_text_mode"]
    if "camera_zoom" in raw:
        try:
            zm = int(round(float(raw["camera_zoom"]) / 5.0) * 5)
        except (TypeError, ValueError):
            zm = 100
        cfg["camera_zoom"] = max(85, min(140, zm))
    if raw.get("infinite_map_mode") in INFINITE_MAP_MODES:
        cfg["infinite_map_mode"] = raw["infinite_map_mode"]
    if raw.get("crosshair_style") in CROSSHAIR_STYLES:
        cfg["crosshair_style"] = raw["crosshair_style"]
    if isinstance(raw.get("player_name"), str):
        cfg["player_name"] = raw["player_name"].strip()[:16]
    if raw.get("player_skin") in VALID_SKIN_IDS:
        cfg["player_skin"] = raw["player_skin"]
    cfg["voice_enabled"] = False
    return cfg


def load_settings(path="config.json"):
    if not os.path.exists(path):
        return dict(DEFAULT_SETTINGS)
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return normalize_settings(data)
    except Exception:
        return dict(DEFAULT_SETTINGS)


def save_settings(settings, path="config.json"):
    cfg = normalize_settings(settings)
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    return cfg


def get_clipboard_text():
    """Lê texto da área de transferência do Windows via ctypes 64-bit (funciona no .exe!)."""
    try:
        import ctypes
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        CF_UNICODETEXT = 13
        user32.OpenClipboard.argtypes = [ctypes.c_void_p]
        user32.OpenClipboard.restype = ctypes.c_int
        user32.GetClipboardData.argtypes = [ctypes.c_uint]
        user32.GetClipboardData.restype = ctypes.c_void_p
        user32.CloseClipboard.argtypes = []
        user32.CloseClipboard.restype = ctypes.c_int
        kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
        kernel32.GlobalLock.restype = ctypes.c_void_p
        kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
        kernel32.GlobalUnlock.restype = ctypes.c_int

        if user32.OpenClipboard(None):
            try:
                handle = user32.GetClipboardData(CF_UNICODETEXT)
                if handle:
                    ptr = kernel32.GlobalLock(handle)
                    if ptr:
                        try:
                            txt = ctypes.wstring_at(ptr) or ""
                            if txt:
                                return txt
                        finally:
                            kernel32.GlobalUnlock(handle)
            finally:
                user32.CloseClipboard()
    except Exception:
        pass
    try:
        if not pygame.scrap.get_init():
            pygame.scrap.init()
        raw = pygame.scrap.get(pygame.SCRAP_TEXT)
        if raw:
            return raw.decode("utf-8", errors="ignore").rstrip("\x00")
    except Exception:
        pass
    return ""


def _draw_magnifier_icon(surface, cx, cy):
    """Desenha uma lupa pixel art nítida para o controle de Zoom."""
    pygame.draw.circle(surface, COL_OUTLINE, (cx - 2, cy - 2), 8)
    pygame.draw.circle(surface, COL_GOLD, (cx - 2, cy - 2), 6)
    pygame.draw.circle(surface, (118, 226, 255), (cx - 2, cy - 2), 4)
    pygame.draw.rect(surface, COL_WHITE, (cx - 4, cy - 4, 2, 2))
    pygame.draw.line(surface, COL_OUTLINE, (cx + 2, cy + 2), (cx + 8, cy + 8), 5)
    pygame.draw.line(surface, COL_GOLD, (cx + 2, cy + 2), (cx + 7, cy + 7), 3)


class SettingsUI:
    """Tela completa de Configurações (Áudio + Gráficos/Efeitos) em pixel art."""

    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        self.editing_nick = False

    def get_layout(self):
        pw, ph = 980, 646
        panel = pygame.Rect((self.width - pw) // 2, (self.height - ph) // 2 - 4, pw, ph)
        col_top = panel.top + 84
        col_h = 472
        left_box = pygame.Rect(panel.left + 28, col_top, 448, col_h)
        right_box = pygame.Rect(panel.left + 504, col_top, 448, col_h)

        controls = {}

        # Coluna Esquerda: Áudio & Acessibilidade (10 linhas)
        audio_rows = [
            ("audio_master", "SOM GERAL", "toggle"),
            ("music_enabled", "MÚSICA FUNDO", "toggle"),
            ("music_volume", "VOL. MÚSICA", "volume"),
            ("sfx_enabled", "EFEITOS (SFX)", "toggle"),
            ("sfx_volume", "VOL. EFEITOS", "volume"),
            ("dialogue_blips", "VOZES 8-BIT", "toggle"),
            ("player_name", "NICKNAME", "text"),
            ("combat_text_mode", "TEXTOS COMBATE", "combat_text"),
            ("colorblind_mode", "MODO DALTÔNICO", "toggle"),
            ("show_dps", "BARRA DE DPS", "toggle"),
        ]
        for idx, (key, label, kind) in enumerate(audio_rows):
            ry = col_top + 44 + idx * 42
            lx = left_box.left + 18
            if kind in ("toggle", "text", "combat_text"):
                btn = pygame.Rect(left_box.right - 170, ry, 152, 32)
                controls[key] = {"kind": kind, "label": label, "label_pos": (lx, ry + 6), "rect": btn}
            else:
                minus_r = pygame.Rect(left_box.right - 170, ry, 38, 32)
                val_r = pygame.Rect(minus_r.right + 6, ry, 64, 32)
                plus_r = pygame.Rect(val_r.right + 6, ry, 38, 32)
                controls[key] = {
                    "kind": kind,
                    "label": label,
                    "label_pos": (lx, ry + 6),
                    "minus": minus_r,
                    "value": val_r,
                    "plus": plus_r,
                }

        # Coluna Direita: Gráficos & Efeitos (11 linhas)
        gfx_rows = [
            ("graphics_quality", "QUALIDADE GRÁFICA", "quality"),
            ("camera_zoom", "ZOOM CÂMERA", "zoom"),
            ("fullscreen", "TELA CHEIA", "toggle"),
            ("aspect_mode", "PROPORÇÃO", "aspect"),
            ("smooth_scale", "FILTRO GRÁFICO", "filter"),
            ("particles_enabled", "PARTÍCULAS", "toggle"),
            ("animations_enabled", "ANIMAÇÕES", "toggle"),
            ("screen_shake", "TREMOR TELA", "toggle"),
            ("duel_pause", "PAUSA DE IMPACTO", "toggle"),
            ("effects_opacity", "OPACID. EFEITOS", "opacity"),
            ("show_fps", "MOSTRAR FPS", "toggle"),
        ]
        for idx, (key, label, kind) in enumerate(gfx_rows):
            ry = col_top + 42 + idx * 39
            lx = right_box.left + 18
            if kind == "zoom":
                minus_r = pygame.Rect(right_box.right - 176, ry, 38, 31)
                val_r = pygame.Rect(minus_r.right + 6, ry, 70, 31)
                plus_r = pygame.Rect(val_r.right + 6, ry, 38, 31)
                controls[key] = {
                    "kind": kind,
                    "label": label,
                    "label_pos": (lx + 24, ry + 6),
                    "icon_pos": (lx + 9, ry + 15),
                    "minus": minus_r,
                    "value": val_r,
                    "plus": plus_r,
                }
            else:
                btn = pygame.Rect(right_box.right - 176, ry, 158, 31)
                controls[key] = {"kind": kind, "label": label, "label_pos": (lx, ry + 6), "rect": btn}

        # Rodapé: PADRÃO | CANCELAR | GRAVAR
        btn_y = panel.bottom - 66
        reset_btn = pygame.Rect(panel.left + 38, btn_y, 172, 46)
        cancel_btn = pygame.Rect(panel.centerx - 95, btn_y, 190, 46)
        save_btn = pygame.Rect(panel.right - 258, btn_y, 220, 46)

        return {
            "panel": panel,
            "left_box": left_box,
            "right_box": right_box,
            "controls": controls,
            "reset": reset_btn,
            "cancel": cancel_btn,
            "save": save_btn,
        }

    def draw(self, surface, draft, fonts, mouse_pos=None):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((10, 8, 14, 198))
        surface.blit(dim, (0, 0))

        mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()
        layout = self.get_layout()
        panel = layout["panel"]
        draw_wooden_panel(surface, panel, bg_alpha=246)

        draw_text_outlined(
            surface,
            "CONFIGURAÇÕES",
            fonts["title"],
            COL_GOLD,
            (panel.centerx, panel.top + 34),
            center=True,
        )
        draw_text_outlined(
            surface,
            "Ajuste áudio, gráficos, proporção e efeitos — clique em GRAVAR para salvar",
            fonts["small"],
            COL_CREAM,
            (panel.centerx, panel.top + 66),
            center=True,
            offset=1,
        )

        # Caixas das duas colunas
        for box, heading in (
            (layout["left_box"], "ÁUDIO & ACESSIBILIDADE"),
            (layout["right_box"], "GRÁFICOS & EFEITOS"),
        ):
            pygame.draw.rect(surface, (28, 19, 14), box)
            pygame.draw.rect(surface, COL_WOOD_LIGHT, box, 2)
            pygame.draw.rect(surface, COL_OUTLINE, box.inflate(4, 4), 2)
            draw_text_outlined(
                surface,
                heading,
                fonts["hud"],
                COL_GOLD,
                (box.centerx, box.top + 20),
                center=True,
                offset=1,
            )
            pygame.draw.line(
                surface,
                COL_WOOD_MID,
                (box.left + 16, box.top + 36),
                (box.right - 16, box.top + 36),
                2,
            )

        # Controles
        controls = layout["controls"]
        audio_muted = not draft.get("audio_master", True)
        for key, item in controls.items():
            label_col = COL_MUTED if (audio_muted and key in ("music_enabled", "music_volume", "sfx_enabled", "sfx_volume", "dialogue_blips")) else COL_CREAM
            draw_text_outlined(
                surface,
                item["label"],
                fonts["small"],
                label_col,
                item["label_pos"],
                offset=1,
            )
            kind = item["kind"]
            val = draft.get(key)
            if kind == "toggle":
                txt = "ON" if val else "OFF"
                style = "green" if val else "wood"
                draw_pixel_button(
                    surface,
                    item["rect"],
                    txt,
                    fonts["small"],
                    hovered=item["rect"].collidepoint(mouse),
                    style=style,
                )
            elif kind == "text":
                r_box = item["rect"]
                is_ed = self.editing_nick
                pygame.draw.rect(surface, (36, 26, 20) if is_ed else (20, 14, 12), r_box)
                pygame.draw.rect(surface, COL_GOLD if is_ed else COL_WOOD_LIGHT, r_box, 2)
                caret = "|" if (is_ed and (pygame.time.get_ticks() // 450) % 2 == 0) else ""
                disp = (str(val or "") + caret) or "Clique p/ digitar"
                draw_text_outlined(
                    surface,
                    disp[:17],
                    fonts["small"],
                    COL_WHITE if (val or is_ed) else COL_MUTED,
                    r_box.center,
                    center=True,
                    offset=1,
                )
            elif kind == "combat_text":
                m_val = val if val in COMBAT_TEXT_MODES else "full"
                draw_pixel_button(
                    surface,
                    item["rect"],
                    COMBAT_TEXT_LABELS.get(m_val, "COMPLETO"),
                    fonts["small"],
                    hovered=item["rect"].collidepoint(mouse),
                    style="cyan" if m_val == "clean" else "green",
                )
            elif kind == "zoom":
                icx, icy = item["icon_pos"]
                _draw_magnifier_icon(surface, icx, icy)
                draw_pixel_button(
                    surface,
                    item["minus"],
                    "-",
                    fonts["hud"],
                    hovered=item["minus"].collidepoint(mouse),
                    style="wood",
                )
                vr = item["value"]
                z_val = max(85, min(140, int(val or 100)))
                pygame.draw.rect(surface, (18, 12, 10), vr)
                frac = (z_val - 85) / 55.0
                fill_w = int((vr.width - 4) * max(0.0, min(1.0, frac)))
                if fill_w > 0:
                    pygame.draw.rect(surface, (48, 168, 224), (vr.left + 2, vr.top + 2, fill_w, vr.height - 4))
                pygame.draw.rect(surface, COL_GOLD if z_val != 100 else COL_WOOD_LIGHT, vr, 2)
                draw_text_outlined(
                    surface,
                    f"{z_val}%",
                    fonts["small"],
                    COL_WHITE,
                    vr.center,
                    center=True,
                    offset=1,
                )
                draw_pixel_button(
                    surface,
                    item["plus"],
                    "+",
                    fonts["hud"],
                    hovered=item["plus"].collidepoint(mouse),
                    style="wood",
                )
            elif kind == "aspect":
                draw_pixel_button(
                    surface,
                    item["rect"],
                    str(val),
                    fonts["small"],
                    hovered=item["rect"].collidepoint(mouse),
                    style="gold",
                )
            elif kind == "quality":
                q_val = val if val in GRAPHICS_QUALITIES else "high"
                q_txt = GRAPHICS_QUALITY_LABELS.get(q_val, "ALTO")
                if q_val == "ultra":
                    r_u = item["rect"]
                    hov_u = r_u.collidepoint(mouse)
                    pygame.draw.rect(surface, (148, 52, 224) if hov_u else (112, 34, 182), r_u, border_radius=5)
                    pygame.draw.rect(surface, (236, 152, 255), (r_u.left + 2, r_u.top + 2, r_u.width - 4, 4), border_radius=2)
                    pygame.draw.rect(surface, COL_GOLD, r_u, 2, border_radius=5)
                    draw_text_outlined(surface, q_txt, fonts["small"], COL_WHITE, r_u.center, center=True, offset=1)
                else:
                    q_style = {"low": "wood", "medium": "green", "high": "gold"}.get(q_val, "gold")
                    draw_pixel_button(
                        surface,
                        item["rect"],
                        q_txt,
                        fonts["small"],
                        hovered=item["rect"].collidepoint(mouse),
                        style=q_style,
                    )
            elif kind == "filter":
                txt = "SUAVIZADO" if val else "PIXEL NÍTIDO"
                draw_pixel_button(
                    surface,
                    item["rect"],
                    txt,
                    fonts["small"],
                    hovered=item["rect"].collidepoint(mouse),
                    style="gold" if val else "wood",
                )
            elif kind == "opacity":
                op_v = max(20, min(100, int(val or 100)))
                draw_pixel_button(
                    surface,
                    item["rect"],
                    f"{op_v}%",
                    fonts["small"],
                    hovered=item["rect"].collidepoint(mouse),
                    style="gold" if op_v < 100 else "green",
                )
            elif kind == "volume":
                draw_pixel_button(
                    surface,
                    item["minus"],
                    "-",
                    fonts["hud"],
                    hovered=item["minus"].collidepoint(mouse),
                    style="wood",
                )
                vr = item["value"]
                pygame.draw.rect(surface, (18, 12, 10), vr)
                fill_w = int((vr.width - 4) * (max(0, min(100, int(val))) / 100.0))
                if fill_w > 0:
                    fill_col = COL_WOOD_MID if audio_muted else COL_GREEN
                    pygame.draw.rect(surface, fill_col, (vr.left + 2, vr.top + 2, fill_w, vr.height - 4))
                pygame.draw.rect(surface, COL_WOOD_LIGHT, vr, 2)
                draw_text_outlined(
                    surface,
                    f"{int(val)}%",
                    fonts["small"],
                    COL_WHITE,
                    vr.center,
                    center=True,
                    offset=1,
                )
                draw_pixel_button(
                    surface,
                    item["plus"],
                    "+",
                    fonts["hud"],
                    hovered=item["plus"].collidepoint(mouse),
                    style="wood",
                )

        # Botões inferiores
        draw_pixel_button(
            surface,
            layout["reset"],
            "PADRÃO",
            fonts["hud"],
            hovered=layout["reset"].collidepoint(mouse),
            style="wood",
        )
        draw_pixel_button(
            surface,
            layout["cancel"],
            "CANCELAR",
            fonts["hud"],
            hovered=layout["cancel"].collidepoint(mouse),
            style="red",
        )
        draw_pixel_button(
            surface,
            layout["save"],
            "GRAVAR",
            fonts["h2"],
            hovered=layout["save"].collidepoint(mouse),
            style="green",
        )

        draw_text_outlined(
            surface,
            "ESC: Cancelar alterações  |  ENTER: Gravar e Aplicar",
            fonts["small"],
            COL_CREAM,
            (panel.centerx, panel.bottom + 18),
            center=True,
            offset=1,
        )

        # Cursor mãozinha se sobre algum controle
        hover_any = (
            layout["reset"].collidepoint(mouse)
            or layout["cancel"].collidepoint(mouse)
            or layout["save"].collidepoint(mouse)
        )
        if not hover_any:
            for item in controls.values():
                if item["kind"] in ("volume", "zoom"):
                    if (
                        item["minus"].collidepoint(mouse)
                        or item["plus"].collidepoint(mouse)
                        or item["value"].collidepoint(mouse)
                    ):
                        hover_any = True
                        break
                elif item["rect"].collidepoint(mouse):
                    hover_any = True
                    break
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)

    def handle_click(self, pos, draft, sfx=None):
        layout = self.get_layout()
        if layout["save"].collidepoint(pos):
            self.editing_nick = False
            if sfx is not None:
                sfx.play("draft")
            return "save"
        if layout["cancel"].collidepoint(pos):
            self.editing_nick = False
            if sfx is not None:
                sfx.play("click")
            return "cancel"
        if layout["reset"].collidepoint(pos):
            self.editing_nick = False
            kept_skin = draft.get("player_skin", DEFAULT_SETTINGS["player_skin"])
            kept_nick = draft.get("player_name", "")
            kept_ch = draft.get("crosshair_style", "hotline")
            draft.clear()
            draft.update(DEFAULT_SETTINGS)
            draft["player_skin"] = kept_skin
            draft["player_name"] = kept_nick
            draft["crosshair_style"] = kept_ch
            if sfx is not None:
                sfx.play("click")
            return "reset"

        self.editing_nick = False
        for key, item in layout["controls"].items():
            kind = item["kind"]
            if kind == "text" and item["rect"].collidepoint(pos):
                self.editing_nick = True
                if sfx is not None:
                    sfx.play("click")
                return None
            if kind == "toggle" and item["rect"].collidepoint(pos):
                draft[key] = not bool(draft.get(key, False))
                if sfx is not None:
                    sfx.play("click")
                return None
            if kind == "combat_text" and item["rect"].collidepoint(pos):
                cur = draft.get("combat_text_mode", "full")
                draft["combat_text_mode"] = "clean" if cur == "full" else "full"
                if sfx is not None:
                    sfx.play("click")
                return None
            if kind == "zoom":
                cur = int(draft.get("camera_zoom", 100))
                if item["minus"].collidepoint(pos):
                    draft["camera_zoom"] = max(85, cur - 5)
                    if sfx is not None:
                        sfx.play("click")
                    return None
                if item["plus"].collidepoint(pos):
                    draft["camera_zoom"] = min(140, cur + 5)
                    if sfx is not None:
                        sfx.play("click")
                    return None
                if item["value"].collidepoint(pos):
                    draft["camera_zoom"] = 100
                    if sfx is not None:
                        sfx.play("click")
                    return None
            if kind == "aspect" and item["rect"].collidepoint(pos):
                cur = draft.get("aspect_mode", "16:9")
                idx = ASPECT_MODES.index(cur) if cur in ASPECT_MODES else 0
                draft["aspect_mode"] = ASPECT_MODES[(idx + 1) % len(ASPECT_MODES)]
                if sfx is not None:
                    sfx.play("click")
                return None
            if kind == "quality" and item["rect"].collidepoint(pos):
                cur = draft.get("graphics_quality", "high")
                idx = GRAPHICS_QUALITIES.index(cur) if cur in GRAPHICS_QUALITIES else 2
                nxt = GRAPHICS_QUALITIES[(idx + 1) % len(GRAPHICS_QUALITIES)]
                draft["graphics_quality"] = nxt
                if nxt in ("high", "ultra"):
                    draft["particles_enabled"] = True
                    draft["animations_enabled"] = True
                if sfx is not None:
                    sfx.play("click")
                return None
            if kind == "filter" and item["rect"].collidepoint(pos):
                draft["smooth_scale"] = not bool(draft.get("smooth_scale", False))
                if sfx is not None:
                    sfx.play("click")
                return None
            if kind == "opacity" and item["rect"].collidepoint(pos):
                steps = (100, 80, 60, 40, 20)
                cur = int(draft.get("effects_opacity", 100))
                idx = steps.index(cur) if cur in steps else 0
                draft["effects_opacity"] = steps[(idx + 1) % len(steps)]
                if sfx is not None:
                    sfx.play("click")
                return None
            if kind == "volume":
                cur = int(draft.get(key, 75))
                if item["minus"].collidepoint(pos):
                    draft[key] = max(0, cur - 10)
                    if sfx is not None:
                        sfx.play("click")
                    return None
                if item["plus"].collidepoint(pos):
                    draft[key] = min(100, cur + 10)
                    if sfx is not None:
                        sfx.play("click")
                    return None
                if item["value"].collidepoint(pos):
                    rel = (pos[0] - item["value"].left) / max(1, item["value"].width)
                    snapped = max(0, min(100, int(round((rel * 100) / 10.0) * 10)))
                    draft[key] = snapped
                    if sfx is not None:
                        sfx.play("click")
                    return None
        return None

    def handle_key(self, evento, draft):
        """Processa digitação e Ctrl+V no campo NICKNAME quando ativo em Configurações."""
        if not self.editing_nick:
            return False
        if evento.key == pygame.K_RETURN:
            self.editing_nick = False
            return True
        if evento.key == pygame.K_ESCAPE:
            self.editing_nick = False
            return True
        if evento.key == pygame.K_BACKSPACE:
            if (evento.mod & pygame.KMOD_CTRL) or (pygame.key.get_mods() & pygame.KMOD_CTRL):
                draft["player_name"] = ""
            else:
                draft["player_name"] = str(draft.get("player_name", ""))[:-1]
            return True
        if evento.key == pygame.K_DELETE:
            draft["player_name"] = ""
            return True
        ctrl_held = bool((evento.mod & pygame.KMOD_CTRL) or (pygame.key.get_mods() & pygame.KMOD_CTRL))
        if (evento.key == pygame.K_v and ctrl_held) or evento.unicode == "\x16":
            pasted = "".join(c for c in get_clipboard_text().strip() if c.isprintable())
            if pasted:
                cur_n = str(draft.get("player_name", ""))
                if len(cur_n) + len(pasted) > 16 and len(pasted) >= 4:
                    draft["player_name"] = pasted[:16]
                else:
                    draft["player_name"] = (cur_n + pasted)[:16]
            return True
        ch = evento.unicode
        if ch and ch.isprintable() and len(str(draft.get("player_name", ""))) < 16:
            draft["player_name"] = str(draft.get("player_name", "")) + ch
            return True
        return True
