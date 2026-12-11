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

DEFAULT_SETTINGS = {
    "audio_master": True,
    "music_enabled": True,
    "music_volume": 75,
    "sfx_enabled": True,
    "sfx_volume": 80,
    "voice_enabled": True,
    "fullscreen": False,
    "aspect_mode": "16:9",
    "smooth_scale": False,
    "particles_enabled": True,
    "animations_enabled": True,
    "screen_shake": True,
    "show_fps": False,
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
        "fullscreen",
        "smooth_scale",
        "particles_enabled",
        "animations_enabled",
        "screen_shake",
        "show_fps",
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
    if raw.get("aspect_mode") in ASPECT_MODES:
        cfg["aspect_mode"] = raw["aspect_mode"]
    if raw.get("player_skin") in VALID_SKIN_IDS:
        cfg["player_skin"] = raw["player_skin"]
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


class SettingsUI:
    """Tela completa de Configurações (Áudio + Gráficos/Efeitos) em pixel art."""

    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height

    def get_layout(self):
        pw, ph = 980, 616
        panel = pygame.Rect((self.width - pw) // 2, (self.height - ph) // 2 - 4, pw, ph)
        col_top = panel.top + 88
        col_h = 442
        left_box = pygame.Rect(panel.left + 28, col_top, 448, col_h)
        right_box = pygame.Rect(panel.left + 504, col_top, 448, col_h)

        controls = {}

        # Coluna Áudio (6 linhas)
        audio_rows = [
            ("audio_master", "SOM GERAL", "toggle"),
            ("music_enabled", "MÚSICA FUNDO", "toggle"),
            ("music_volume", "VOL. MÚSICA", "volume"),
            ("sfx_enabled", "EFEITOS (SFX)", "toggle"),
            ("sfx_volume", "VOL. EFEITOS", "volume"),
            ("voice_enabled", "VOZ NARRAÇÃO", "toggle"),
        ]
        for idx, (key, label, kind) in enumerate(audio_rows):
            ry = col_top + 48 + idx * 62
            lx = left_box.left + 18
            if kind == "toggle":
                btn = pygame.Rect(left_box.right - 170, ry, 152, 36)
                controls[key] = {"kind": kind, "label": label, "label_pos": (lx, ry + 7), "rect": btn}
            else:
                minus_r = pygame.Rect(left_box.right - 170, ry, 38, 36)
                val_r = pygame.Rect(minus_r.right + 6, ry, 64, 36)
                plus_r = pygame.Rect(val_r.right + 6, ry, 38, 36)
                controls[key] = {
                    "kind": kind,
                    "label": label,
                    "label_pos": (lx, ry + 7),
                    "minus": minus_r,
                    "value": val_r,
                    "plus": plus_r,
                }

        # Coluna Gráficos & Visual (7 linhas)
        gfx_rows = [
            ("fullscreen", "TELA CHEIA", "toggle"),
            ("aspect_mode", "PROPORÇÃO", "aspect"),
            ("smooth_scale", "FILTRO GRÁFICO", "filter"),
            ("particles_enabled", "PARTÍCULAS", "toggle"),
            ("animations_enabled", "ANIMAÇÕES", "toggle"),
            ("screen_shake", "TREMOR TELA", "toggle"),
            ("show_fps", "MOSTRAR FPS", "toggle"),
        ]
        for idx, (key, label, kind) in enumerate(gfx_rows):
            ry = col_top + 46 + idx * 54
            lx = right_box.left + 18
            btn = pygame.Rect(right_box.right - 176, ry, 158, 36)
            controls[key] = {"kind": kind, "label": label, "label_pos": (lx, ry + 7), "rect": btn}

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
            (layout["left_box"], "ÁUDIO & VOZ"),
            (layout["right_box"], "GRÁFICOS & VISUAL"),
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
            label_col = COL_MUTED if (audio_muted and key in ("music_enabled", "music_volume", "sfx_enabled", "sfx_volume", "voice_enabled")) else COL_CREAM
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
            elif kind == "aspect":
                draw_pixel_button(
                    surface,
                    item["rect"],
                    str(val),
                    fonts["small"],
                    hovered=item["rect"].collidepoint(mouse),
                    style="gold",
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
                if item["kind"] == "volume":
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
            if sfx is not None:
                sfx.play("draft")
            return "save"
        if layout["cancel"].collidepoint(pos):
            if sfx is not None:
                sfx.play("click")
            return "cancel"
        if layout["reset"].collidepoint(pos):
            kept_skin = draft.get("player_skin", DEFAULT_SETTINGS["player_skin"])
            draft.clear()
            draft.update(DEFAULT_SETTINGS)
            draft["player_skin"] = kept_skin
            if sfx is not None:
                sfx.play("click")
            return "reset"

        for key, item in layout["controls"].items():
            kind = item["kind"]
            if kind == "toggle" and item["rect"].collidepoint(pos):
                draft[key] = not bool(draft.get(key, False))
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
            if kind == "filter" and item["rect"].collidepoint(pos):
                draft["smooth_scale"] = not bool(draft.get("smooth_scale", False))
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
