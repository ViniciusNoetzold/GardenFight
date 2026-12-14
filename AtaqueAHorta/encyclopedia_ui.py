import pygame
from garden_quest import available, CLUES
from story_data import DIARY

from meta_progression import SKIN_UNLOCK_COSTS, format_play_time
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
    _render_pixel_grid,
    crop_and_scale,
    draw_pixel_button,
    draw_text_outlined,
    draw_wooden_panel,
)
from player_sprites import SKIN_BY_ID
from replay_systems import ACHIEVEMENT_DEFS, get_achievement_progress
from upgrades import EVOLUTION_DEFS, UPGRADE_BY_ID, UPGRADE_DEFS


BESTIARY_DEFS = [
    {
        "id": "boss_carrot",
        "name": "Cenoura Furiosa",
        "kind": "CHEFE • FASE 1",
        "accent": (244, 132, 34),
        "behavior": "Dispara cenouras em linha reta e chuvas telegrafadas no chão.",
        "tip": "Dica: observe os avisos vermelhos no topo e use Dash para manter Combo.",
    },
    {
        "id": "boss_broccoli",
        "name": "Rei Brócolis",
        "kind": "CHEFE • FASE 2",
        "accent": (72, 192, 68),
        "behavior": "Lança leques de floretes giratórios e ataques mirados.",
        "tip": "Dica: Escudos Orbitais e Chicote de Cipó limpam seus projéteis fácil.",
    },
    {
        "id": "boss_onion",
        "name": "Barão Cebola",
        "kind": "CHEFE • FASE 3",
        "accent": (214, 152, 232),
        "behavior": "Cria ondas de lágrimas que balançam no ar em padrão senoidal.",
        "tip": "Dica: plataformas laterais ajudam a escapar das rajadas no centro.",
    },
    {
        "id": "boss_pepper",
        "name": "General Pimentão",
        "kind": "CHEFE • FASE 4",
        "accent": (248, 78, 52),
        "behavior": "Dispara pimentas incandescentes em alta velocidade e rajadas de fogo.",
        "tip": "Dica: Semente Teleguiada permite focar 100% em desviar das rajadas.",
    },
    {
        "id": "boss_potato",
        "name": "Titã Batata",
        "kind": "CHEFE • FASE 5",
        "accent": (216, 166, 94),
        "behavior": "Arremessa pedregulhos quicantes em arco com alta resistência.",
        "tip": "Dica: Crítico alto (Trevo Solar) e Pedra de Amolar derretem seu HP.",
    },
    {
        "id": "boss_eggplant",
        "name": "Lorde Berinjela",
        "kind": "CHEFE FINAL • FASE 6",
        "accent": (182, 114, 248),
        "behavior": "Alterna 3 padrões arcanos e se teleporta quando entra em Fúria!",
        "tip": "Dica: guarde seu Especial [E] e use Foice/Raios ao sair do teleporte.",
    },
    {
        "id": "armored_beetle",
        "name": "Besouro Blindado",
        "kind": "ESPECIAL • TANK",
        "accent": (146, 186, 236),
        "behavior": "Carapaça reduz dano comum para 35% com som metálico.",
        "tip": "Dica: use Perfuração, Crítico, Explosões, Foices ou Raios para ignorar.",
    },
    {
        "id": "healer_bee",
        "name": "Abelha Curandeira",
        "kind": "ESPECIAL • SUPORTE",
        "accent": (122, 236, 108),
        "behavior": "Pulsa cura verde em área (18% HP) em aliados próximos.",
        "tip": "Dica: alvo prioritário! Elimine antes que cure Elites e Tanques.",
    },
    {
        "id": "mole",
        "name": "Toupeira Furtiva",
        "kind": "ESPECIAL • SUBSOLO",
        "accent": (196, 132, 74),
        "behavior": "Surge na terra com alerta '!' tentando pegar quem fica parado.",
        "tip": "Dica: suba nos fardos de feno e acerte assim que ela emergir!",
    },
    {
        "id": "floater",
        "name": "Brotos Flutuantes",
        "kind": "HORDA • COMUM",
        "accent": (132, 212, 92),
        "behavior": "Patrulha o céu disparando projéteis mirados em cadência estável.",
        "tip": "Dica: ótima fonte rápida de Combo e cristais de XP.",
    },
    {
        "id": "diver",
        "name": "Rasante Veloz",
        "kind": "HORDA • AGRESSIVO",
        "accent": (255, 116, 72),
        "behavior": "Telegrafa mira vermelha e mergulha em alta velocidade até você.",
        "tip": "Dica: dê Dash na hora do mergulho para ganhar Esquiva Perfeita!",
    },
    {
        "id": "tank",
        "name": "Guarda Pesado",
        "kind": "HORDA • RESISTENTE",
        "accent": (236, 192, 78),
        "behavior": "Move devagar, aguenta muito dano e dispara rajadas triplas.",
        "tip": "Dica: Bomba de Pimenta e Nuvem de Esporos seguram seu avanço.",
    },
]


def _make_trophy_icon(unlocked=True):
    grid = [
        "..OOOOOO..",
        "OOYYYYYYOO",
        "OYOYYYYOYO",
        ".OOYYYYOO.",
        "...OYYO...",
        "...OYYO...",
        "..OYYYYO..",
        ".OOOOOOOO.",
    ]
    if unlocked:
        pal = {"O": COL_OUTLINE, "Y": COL_GOLD}
    else:
        pal = {"O": COL_OUTLINE, "Y": (96, 88, 120)}
    return _render_pixel_grid(grid, pal, 4)


def _make_silhouette(surf):
    """Cria silhueta lavanda translúcida com borda visível sobre fundos escuros."""
    sil = surf.copy()
    w, h = sil.get_size()
    sil.lock()
    for y in range(h):
        for x in range(w):
            _r, _g, _b, a = sil.get_at((x, y))
            if a > 20:
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if nx < 0 or ny < 0 or nx >= w or ny >= h or sil.get_at((nx, ny))[3] <= 20:
                        is_edge = True
                        break
                col = (144, 128, 196, 245) if is_edge else (78, 66, 114, 240)
                sil.set_at((x, y), col)
    sil.unlock()
    return sil


class EncyclopediaUI:
    """Enciclopédia de Fusões (layout Master-Detail legível) e Estatísticas acumuladas."""

    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        self.active_tab = "FUSIONS"  # FUSIONS | TROPHIES | BESTIARY | STATS
        self.selected_idx = 0
        self.bestiary_idx = 0
        self.trophy_page = 0
        self.trophy_icon_on = _make_trophy_icon(True)
        self.trophy_icon_off = _make_trophy_icon(False)
        self.bestiary_icons_sm = {}
        self.bestiary_sil_sm = {}
        self.bestiary_icons_lg = {}
        self.bestiary_sil_lg = {}

        self.upg_icons_sm = {u["id"]: pygame.transform.scale(u["icon_fn"](), (24, 24)) for u in UPGRADE_DEFS}
        self.upg_icons_md = {u["id"]: pygame.transform.scale(u["icon_fn"](), (30, 30)) for u in UPGRADE_DEFS}
        self.evo_icons_sm = {}
        self.evo_sil_sm = {}
        self.evo_icons_lg = {}
        self.evo_sil_lg = {}
        for evo in EVOLUTION_DEFS:
            raw = evo["icon_fn"]()
            spr_sm = pygame.transform.scale(raw, (40, 40))
            spr_lg = pygame.transform.scale(raw, (60, 60))
            self.evo_icons_sm[evo["id"]] = spr_sm
            self.evo_sil_sm[evo["id"]] = _make_silhouette(spr_sm)
            self.evo_icons_lg[evo["id"]] = spr_lg
            self.evo_sil_lg[evo["id"]] = _make_silhouette(spr_lg)

    def set_bestiary_sprites(self, sprites_map):
        """Recebe sprites reais dos chefes e inimigos de main.py para exibir no Bestiário."""
        def _fit_box(surf, max_dim):
            cropped = crop_and_scale(surf, max_dim)
            cw, ch = cropped.get_size()
            if cw > max_dim and cw > 0:
                nh = max(8, int(ch * (max_dim / float(cw))))
                cropped = pygame.transform.scale(cropped, (max_dim, nh))
            return cropped

        for bid, surf in sprites_map.items():
            if surf is None:
                continue
            sm = _fit_box(surf, 44)
            lg = _fit_box(surf, 76)
            self.bestiary_icons_sm[bid] = sm
            self.bestiary_sil_sm[bid] = _make_silhouette(sm)
            self.bestiary_icons_lg[bid] = lg
            self.bestiary_sil_lg[bid] = _make_silhouette(lg)

    def open(self, tab="FUSIONS", build=None):
        self.page = 0
        self.active_tab = tab if tab in ("FUSIONS", "TROPHIES", "BESTIARY", "STATS", "DIARY") else "FUSIONS"
        self.selected_idx = 0
        self.bestiary_idx = 0
        self.trophy_page = 0
        if build is not None:
            for idx, evo in enumerate(EVOLUTION_DEFS):
                if not build.has_evo(evo["id"]) and build.is_maxed(evo["primary"]) and build.is_maxed(evo["partner"]):
                    self.selected_idx = idx
                    return
            for idx, evo in enumerate(EVOLUTION_DEFS):
                if build.has_evo(evo["id"]):
                    self.selected_idx = idx
                    return

    def get_layout(self):
        pw, ph = 1140, 648
        panel = pygame.Rect((self.width - pw) // 2, (self.height - ph) // 2, pw, ph)
        tab_fusions = pygame.Rect(panel.left + 26, panel.top + 80, 174, 38)
        tab_trophies = pygame.Rect(tab_fusions.right + 8, panel.top + 80, 180, 38)
        tab_bestiary = pygame.Rect(tab_trophies.right + 8, panel.top + 80, 182, 38)
        tab_stats = pygame.Rect(tab_bestiary.right + 8, panel.top + 80, 140, 38)

        grid_top = panel.top + 132
        col_w = 342
        card_h = 104
        gap_x = 12
        gap_y = 12
        start_x = panel.left + 26
        cards = []
        for idx in range(len(EVOLUTION_DEFS)):
            col_i = idx % 2
            row_i = idx // 2
            cx = start_x + col_i * (col_w + gap_x)
            cy = grid_top + row_i * (card_h + gap_y)
            cards.append(pygame.Rect(cx, cy, col_w, card_h))

        b_cards = []
        b_cw, b_ch = 224, 104
        b_gx, b_gy = 12, 12
        for idx in range(len(BESTIARY_DEFS)):
            col_i = idx % 3
            row_i = idx // 3
            cx = start_x + col_i * (b_cw + b_gx)
            cy = grid_top + row_i * (b_ch + b_gy)
            b_cards.append(pygame.Rect(cx, cy, b_cw, b_ch))

        detail = pygame.Rect(start_x + col_w * 2 + gap_x + 16, grid_top, 376, 452)
        trophy_prev = pygame.Rect(panel.left + 32, panel.bottom - 52, 168, 38)
        trophy_next = pygame.Rect(panel.right - 200, panel.bottom - 52, 168, 38)
        close_btn = pygame.Rect(panel.centerx - 125, panel.bottom - 52, 250, 40)
        return {
            "panel": panel,
            "diary": pygame.Rect(panel.left+26,panel.top+19,204,38),
            "worlds": [pygame.Rect(panel.x+30,panel.y+143+i*67,222,54) for i in range(6)],
            "zero": pygame.Rect(panel.x+280,panel.y+504,394,54),
            "melon": pygame.Rect(panel.x+691,panel.y+504,410,54),
            "tab_fusions": tab_fusions,
            "tab_trophies": tab_trophies,
            "tab_bestiary": tab_bestiary,
            "tab_stats": tab_stats,
            "cards": cards,
            "b_cards": b_cards,
            "detail": detail,
            "trophy_prev": trophy_prev,
            "trophy_next": trophy_next,
            "close": close_btn,
        }

    def handle_event(self, evento, to_virtual_pos, sfx=None):
        lay = self.get_layout()
        tab_order = ("FUSIONS", "TROPHIES", "BESTIARY", "STATS", "DIARY")
        per_page = 10
        max_page = max(0, (len(ACHIEVEMENT_DEFS) - 1) // per_page)
        if evento.type == pygame.KEYDOWN:
            if self.active_tab == "DIARY":
                if evento.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                    self.page = (self.page + (-1 if evento.key in (pygame.K_LEFT,pygame.K_UP) else 1)) % 6
                    return None
                if evento.key in (pygame.K_7,pygame.K_8):
                    return "zero" if evento.key == pygame.K_7 else "melon"
            if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                if sfx:
                    sfx.play("click")
                return "CLOSE"
            if evento.key == pygame.K_TAB:
                cur_ti = tab_order.index(self.active_tab) if self.active_tab in tab_order else 0
                self.active_tab = tab_order[(cur_ti + 1) % len(tab_order)]
                if sfx:
                    sfx.play("click")
                return None
            if self.active_tab == "FUSIONS":
                cols = 2
                total = len(EVOLUTION_DEFS)
                if evento.key == pygame.K_RIGHT:
                    self.selected_idx = (self.selected_idx + 1) % total
                elif evento.key == pygame.K_LEFT:
                    self.selected_idx = (self.selected_idx - 1) % total
                elif evento.key == pygame.K_DOWN:
                    self.selected_idx = (self.selected_idx + cols) % total
                elif evento.key == pygame.K_UP:
                    self.selected_idx = (self.selected_idx - cols) % total
                else:
                    return None
                if sfx:
                    sfx.play("click")
                return None
            if self.active_tab == "BESTIARY":
                cols = 3
                total = len(BESTIARY_DEFS)
                if evento.key == pygame.K_RIGHT:
                    self.bestiary_idx = (self.bestiary_idx + 1) % total
                elif evento.key == pygame.K_LEFT:
                    self.bestiary_idx = (self.bestiary_idx - 1) % total
                elif evento.key == pygame.K_DOWN:
                    self.bestiary_idx = (self.bestiary_idx + cols) % total
                elif evento.key == pygame.K_UP:
                    self.bestiary_idx = (self.bestiary_idx - cols) % total
                else:
                    return None
                if sfx:
                    sfx.play("click")
                return None
            if self.active_tab == "TROPHIES":
                if evento.key in (pygame.K_RIGHT, pygame.K_d):
                    self.trophy_page = (self.trophy_page + 1) % (max_page + 1)
                    if sfx:
                        sfx.play("click")
                    return None
                if evento.key in (pygame.K_LEFT, pygame.K_a):
                    self.trophy_page = (self.trophy_page - 1) % (max_page + 1)
                    if sfx:
                        sfx.play("click")
                    return None
                return None
            if evento.key in (pygame.K_LEFT, pygame.K_RIGHT):
                cur_ti = tab_order.index(self.active_tab) if self.active_tab in tab_order else 0
                step = -1 if evento.key == pygame.K_LEFT else 1
                self.active_tab = tab_order[(cur_ti + step) % len(tab_order)]
                if sfx:
                    sfx.play("click")
                return None
        elif evento.type == pygame.MOUSEWHEEL and self.active_tab == "TROPHIES":
            if evento.y < 0 and self.trophy_page < max_page:
                self.trophy_page += 1
            elif evento.y > 0 and self.trophy_page > 0:
                self.trophy_page -= 1
            return None
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = to_virtual_pos(evento.pos)
            if lay["close"].collidepoint(pos):
                if sfx:
                    sfx.play("click")
                return "CLOSE"
            if lay["diary"].collidepoint(pos):
                self.active_tab = "DIARY"
                return None
            if self.active_tab == "DIARY":
                for i, box in enumerate(lay["worlds"]):
                    if box.collidepoint(pos):
                        self.page = i
                for key in ("zero", "melon"):
                    if lay[key].collidepoint(pos):
                        return key
            if lay["tab_fusions"].collidepoint(pos):
                if self.active_tab != "FUSIONS":
                    self.active_tab = "FUSIONS"
                    if sfx:
                        sfx.play("click")
                return None
            if lay["tab_trophies"].collidepoint(pos):
                if self.active_tab != "TROPHIES":
                    self.active_tab = "TROPHIES"
                    if sfx:
                        sfx.play("click")
                return None
            if lay["tab_bestiary"].collidepoint(pos):
                if self.active_tab != "BESTIARY":
                    self.active_tab = "BESTIARY"
                    if sfx:
                        sfx.play("click")
                return None
            if lay["tab_stats"].collidepoint(pos):
                if self.active_tab != "STATS":
                    self.active_tab = "STATS"
                    if sfx:
                        sfx.play("click")
                return None
            if self.active_tab == "TROPHIES":
                if lay["trophy_prev"].collidepoint(pos) and self.trophy_page > 0:
                    self.trophy_page -= 1
                    if sfx:
                        sfx.play("click")
                    return None
                if lay["trophy_next"].collidepoint(pos) and self.trophy_page < max_page:
                    self.trophy_page += 1
                    if sfx:
                        sfx.play("click")
                    return None
            if self.active_tab == "FUSIONS":
                for idx, rect in enumerate(lay["cards"]):
                    if rect.collidepoint(pos):
                        if self.selected_idx != idx:
                            self.selected_idx = idx
                            if sfx:
                                sfx.play("click")
                        return None
            if self.active_tab == "BESTIARY":
                for idx, rect in enumerate(lay["b_cards"]):
                    if rect.collidepoint(pos):
                        if self.bestiary_idx != idx:
                            self.bestiary_idx = idx
                            if sfx:
                                sfx.play("click")
                        return None
        return None

    def draw(self, surface, fonts, meta, build=None, run_info=None, mouse_pos=None):
        lay = self.get_layout()
        panel = lay["panel"]
        mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()

        draw_wooden_panel(surface, panel, bg_alpha=246, border_color=COL_GOLD)
        draw_text_outlined(
            surface,
            "ENCICLOPÉDIA DA HORTA",
            fonts["title"],
            COL_GOLD,
            (panel.centerx, panel.top + 36),
            center=True,
        )

        draw_pixel_button(surface,lay["diary"],"DIÁRIO DO VÔ TONICO",fonts["small"],
                          hovered=lay["diary"].collidepoint(mouse),style="gold" if self.active_tab=="DIARY" else "wood")
        discovered = set(meta.get("discovered_evolutions", []))
        if build is not None:
            discovered.update(build.evolutions)
        disc_count = sum(1 for e in EVOLUTION_DEFS if e["id"] in discovered)

        unlocked_ach = set(meta.get("achievements", []))
        ach_count = sum(1 for a in ACHIEVEMENT_DEFS if a["id"] in unlocked_ach)
        bk = meta.get("bestiary_kills", {})
        best_seen = sum(1 for b in BESTIARY_DEFS if int(bk.get(b["id"], 0)) > 0)

        draw_pixel_button(
            surface,
            lay["tab_fusions"],
            f"FUSÕES ({disc_count}/{len(EVOLUTION_DEFS)})",
            fonts["small"],
            hovered=lay["tab_fusions"].collidepoint(mouse),
            style="gold" if self.active_tab == "FUSIONS" else "wood",
        )
        draw_pixel_button(
            surface,
            lay["tab_trophies"],
            f"TROFÉUS ({ach_count}/{len(ACHIEVEMENT_DEFS)})",
            fonts["small"],
            hovered=lay["tab_trophies"].collidepoint(mouse),
            style="gold" if self.active_tab == "TROPHIES" else "wood",
        )
        draw_pixel_button(
            surface,
            lay["tab_bestiary"],
            f"BESTIÁRIO ({best_seen}/{len(BESTIARY_DEFS)})",
            fonts["small"],
            hovered=lay["tab_bestiary"].collidepoint(mouse),
            style="green" if self.active_tab == "BESTIARY" else "wood",
        )
        draw_pixel_button(
            surface,
            lay["tab_stats"],
            "PERFIL",
            fonts["small"],
            hovered=lay["tab_stats"].collidepoint(mouse),
            style="cyan" if self.active_tab == "STATS" else "wood",
        )

        hover_card = False
        if self.active_tab == "FUSIONS":
            for idx, rect in enumerate(lay["cards"]):
                if rect.collidepoint(mouse):
                    self.selected_idx = idx
                    hover_card = True
                    break
            self._draw_fusions_tab(surface, fonts, lay, discovered, build)
        elif self.active_tab == "TROPHIES":
            self._draw_trophies_tab(surface, fonts, lay, meta, mouse)
        elif self.active_tab == "BESTIARY":
            for idx, rect in enumerate(lay["b_cards"]):
                if rect.collidepoint(mouse):
                    self.bestiary_idx = idx
                    hover_card = True
                    break
            self._draw_bestiary_tab(surface, fonts, lay, meta)
        else:
            if self.active_tab == "DIARY":
                self._draw_diary(surface, fonts, lay, meta, mouse, run_info)
            else:
                self._draw_stats_tab(surface, fonts, panel, meta, run_info)

        draw_pixel_button(
            surface,
            lay["close"],
            "VOLTAR [ESC]",
            fonts["hud"],
            hovered=lay["close"].collidepoint(mouse),
            style="wood",
        )

        hover_any = hover_card or any(
            lay[k].collidepoint(mouse) for k in ("tab_fusions", "tab_trophies", "tab_bestiary", "tab_stats", "close")
        )
        if self.active_tab == "TROPHIES":
            hover_any = hover_any or lay["trophy_prev"].collidepoint(mouse) or lay["trophy_next"].collidepoint(mouse)
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)

    def _draw_diary(self, surface, fonts, lay, meta, mouse, run_info):
        panel = lay["panel"]
        page = self.page
        pages, proofs = meta["pages"], meta["proofs"]
        def line(y, text, color=COL_CREAM, font="body"):
            draw_text_outlined(surface,text,fonts[font],color,(panel.x+286,panel.y+y),offset=1)
        for i,box in enumerate(lay["worlds"]):
            total = sum(3*i < n <= 3*i+3 for n in proofs)
            draw_pixel_button(surface, box, f"MUNDO {i+1}   •   {total}/3 PROVAS",fonts["small"],
                              hovered=box.collidepoint(mouse),style="green" if page==i else "wood")
        line(148, f"PÁGINA {page+1}    •    {len(pages)}/6 PÁGINAS    •    {len(proofs)}/18 PROVAS", COL_GOLD, "hud")
        entry = DIARY[page] if page+1 in pages else "Procure uma folha nos cantos da arena, a partir da segunda fase deste mundo."
        for j, text in enumerate(self._wrap_text(entry,fonts["body"],790)):
            line(185+j*24,text)
        line(253,"CADERNO DO DETETIVE ALECRIM",COL_CYAN)
        for j,note in enumerate(("Pó roxo. Até meu espirro ficou suspeito.", "Etiqueta de palha. Quem embrulhou o embrulho?", CLUES[page])):
            n = page*3+j+1
            line(284+j*25,f"#{n:02d}    " + (note if n in proofs else f"Procure o saco roxo na fase {page+1}-{j+1}."),COL_CREAM if n in proofs else COL_MUTED)
        if meta["champion"]:
            line(372,"FAIXA DE CAMPEÃO INVICTO   •   A PRIMEIRA REVOLTA",COL_GOLD)
            line(399,"Tonico selou a Semente com o Titã. O campeão que escapou da panela viu tudo.")
            line(422,"Quarenta anos depois, a própria Semente vestiu a roupa de palha do guardião.")
        line(464,"Volte ao menu para iniciar um desafio." if run_info else "Vença Seu Trapo e reúna as coleções. Os desafios têm progresso próprio.",COL_GREEN_LIGHT)
        for key,title in (("zero","[7] CANTEIRO ZERO  •  6 PÁGINAS"),("melon","[8] MELANCIÃO  •  18 PROVAS")):
            draw_pixel_button(surface,lay[key],title,fonts["body"],hovered=lay[key].collidepoint(mouse),
                              disabled=bool(run_info) or not available(meta,key),style="gold" if key=="melon" else "green")

    def _evo_status(self, evo, discovered, build):
        is_disc = evo["id"] in discovered
        active_in_run = build is not None and build.has_evo(evo["id"])
        cat_id = evo.get("catalyst")
        cat_ok = (cat_id is None) or (build is not None and build.lv(cat_id) >= 1)
        ready_now = (
            build is not None
            and not active_in_run
            and build.is_maxed(evo["primary"])
            and build.is_maxed(evo["partner"])
            and cat_ok
        )
        return is_disc, active_in_run, ready_now

    def _draw_fusions_tab(self, surface, fonts, lay, discovered, build):
        panel = lay["panel"]
        draw_text_outlined(
            surface,
            "2 Ataques MÁX + Passiva + Baú -> União (+1 espaço ATQ!)",
            fonts["small"],
            COL_CREAM,
            (lay["tab_stats"].right + 18, panel.top + 90),
            offset=1,
        )

        in_run = build is not None and (build.total_upgrades() > 0 or len(build.levels) > 0)

        for idx, evo in enumerate(EVOLUTION_DEFS):
            card = lay["cards"][idx]
            is_disc, active_in_run, ready_now = self._evo_status(evo, discovered, build)
            is_sel = idx == self.selected_idx

            p_cfg = UPGRADE_BY_ID[evo["primary"]]
            s_cfg = UPGRADE_BY_ID[evo["partner"]]
            cat_id = evo.get("catalyst")
            p_lv = p_cfg["max_level"] if active_in_run else (build.slot_lv(evo["primary"]) if build is not None else 0)
            s_lv = s_cfg["max_level"] if active_in_run else (build.slot_lv(evo["partner"]) if build is not None else 0)
            cat_lv = (build.lv(cat_id) if build is not None else 0) if cat_id else 0

            if active_in_run:
                bg_col, border_c = (48, 30, 22), COL_GREEN_LIGHT
            elif ready_now:
                bg_col, border_c = (52, 36, 18), COL_GOLD
            elif is_disc:
                bg_col, border_c = (34, 28, 48), COL_CYAN
            else:
                bg_col, border_c = (28, 25, 40), (104, 94, 134)

            if is_sel:
                bg_col = tuple(min(255, c + 12) for c in bg_col)
                border_c = COL_GOLD

            pygame.draw.rect(surface, bg_col, card)
            pygame.draw.rect(surface, COL_OUTLINE, card, 3)
            pygame.draw.rect(surface, border_c, card.inflate(-4, -4), 3 if is_sel else 2)

            # Caixa do ícone à esquerda
            ibox = pygame.Rect(card.left + 10, card.top + 24, 54, 54)
            pygame.draw.rect(surface, (20, 16, 30), ibox)
            pygame.draw.rect(surface, border_c, ibox, 2)
            if is_disc:
                spr = self.evo_icons_sm[evo["id"]]
                surface.blit(spr, spr.get_rect(center=ibox.center))
            else:
                spr = self.evo_sil_sm[evo["id"]]
                surface.blit(spr, spr.get_rect(center=ibox.center))
                draw_text_outlined(surface, "?", fonts["hud"], COL_GOLD, ibox.center, center=True, offset=1)

            rx = ibox.right + 10
            # Selo curto à direita na linha superior
            if active_in_run:
                pill_txt, pill_col, pill_bg = "ATIVA", COL_GREEN_LIGHT, (20, 48, 28)
            elif ready_now:
                pill_txt, pill_col, pill_bg = "BAÚ!", COL_GOLD, (56, 36, 14)
            elif is_disc:
                pill_txt, pill_col, pill_bg = "OK", COL_CYAN, (18, 42, 54)
            else:
                pill_txt, pill_col, pill_bg = "???", (210, 198, 240), (42, 36, 62)

            pw_badge = max(46, fonts["small"].size(pill_txt)[0] + 14)
            pill_r = pygame.Rect(card.right - pw_badge - 10, card.top + 10, pw_badge, 22)
            pygame.draw.rect(surface, pill_bg, pill_r)
            pygame.draw.rect(surface, pill_col, pill_r, 1)
            draw_text_outlined(surface, pill_txt, fonts["small"], pill_col, pill_r.center, center=True, offset=1)

            if is_disc:
                title_txt = evo["name"]
                title_col = COL_GOLD if (active_in_run or ready_now) else COL_WHITE
            else:
                title_txt = f"Fusão Secreta #{idx + 1}"
                title_col = (212, 202, 240)
            draw_text_outlined(surface, title_txt, fonts["small"], title_col, (rx, card.top + 13), offset=1)

            # Linha do meio: ícones da receita + progresso compacto
            ry = card.top + 42
            surface.blit(self.upg_icons_sm[evo["primary"]], (rx, ry))
            p_maxed = p_lv >= p_cfg["max_level"]
            p_col = COL_GREEN_LIGHT if (in_run and p_maxed) else (COL_GOLD if (in_run and p_lv > 0) else COL_CREAM)
            p_tag = f"{p_lv}/{p_cfg['max_level']}" if in_run else "MÁX"
            draw_text_outlined(surface, p_tag, fonts["small"], p_col, (rx + 26, ry + 4), offset=1)

            plus_x = rx + 26 + fonts["small"].size(p_tag)[0] + 6
            draw_text_outlined(surface, "+", fonts["small"], COL_GOLD, (plus_x, ry + 4), offset=1)

            icon2_x = plus_x + 14
            surface.blit(self.upg_icons_sm[evo["partner"]], (icon2_x, ry))
            s_maxed = s_lv >= s_cfg["max_level"]
            s_col = COL_GREEN_LIGHT if (in_run and s_maxed) else (COL_GOLD if (in_run and s_lv > 0) else COL_CREAM)
            s_tag = f"{s_lv}/{s_cfg['max_level']}" if in_run else "MÁX"
            draw_text_outlined(surface, s_tag, fonts["small"], s_col, (icon2_x + 26, ry + 4), offset=1)

            if cat_id:
                plus2_x = icon2_x + 26 + fonts["small"].size(s_tag)[0] + 6
                draw_text_outlined(surface, "+", fonts["small"], COL_CYAN, (plus2_x, ry + 4), offset=1)
                cat_x = plus2_x + 14
                surface.blit(self.upg_icons_sm[cat_id], (cat_x, ry))
                cat_ok = cat_lv >= 1
                c_tag = "OK" if (in_run and cat_ok) else ("0/1" if in_run else "PAS")
                c_col = COL_GREEN_LIGHT if (in_run and cat_ok) else COL_CYAN
                draw_text_outlined(surface, c_tag, fonts["small"], c_col, (cat_x + 26, ry + 4), offset=1)

            # Linha inferior: tipo de fusão
            kind_lbl = "União de Ataque (libera +1 ATQ)" if cat_id else "Relíquia Suprema (libera +1 PAS)"
            kind_col = (196, 224, 245) if cat_id else (188, 236, 178)
            draw_text_outlined(surface, kind_lbl, fonts["small"], kind_col, (rx, card.top + 74), offset=1)

        # Painel de Detalhes à direita
        self._draw_fusion_detail(surface, fonts, lay["detail"], discovered, build, in_run)

    def _draw_fusion_detail(self, surface, fonts, detail, discovered, build, in_run):
        idx = max(0, min(len(EVOLUTION_DEFS) - 1, self.selected_idx))
        evo = EVOLUTION_DEFS[idx]
        is_disc, active_in_run, ready_now = self._evo_status(evo, discovered, build)

        if active_in_run:
            bg_col, border_c = (44, 28, 22), COL_GREEN_LIGHT
            status_txt, status_col, status_bg = "ATIVA NA PARTIDA!", COL_GREEN_LIGHT, (20, 52, 28)
        elif ready_now:
            bg_col, border_c = (48, 32, 18), COL_GOLD
            status_txt, status_col, status_bg = "PRONTA — ABRA UM BAÚ!", COL_GOLD, (58, 38, 14)
        elif is_disc:
            bg_col, border_c = (32, 26, 46), COL_CYAN
            status_txt, status_col, status_bg = "FUSÃO DESCOBERTA", COL_CYAN, (18, 44, 58)
        else:
            bg_col, border_c = (30, 26, 44), (126, 114, 162)
            status_txt, status_col, status_bg = "AINDA NÃO DESCOBERTA", (218, 206, 244), (48, 40, 72)

        pygame.draw.rect(surface, bg_col, detail)
        pygame.draw.rect(surface, COL_OUTLINE, detail, 4)
        pygame.draw.rect(surface, border_c, detail.inflate(-6, -6), 2)

        # Ícone grande + Nome + Status
        ibox = pygame.Rect(detail.centerx - 34, detail.top + 10, 68, 68)
        pygame.draw.rect(surface, (20, 16, 30), ibox)
        pygame.draw.rect(surface, border_c, ibox, 2)
        if is_disc:
            spr = self.evo_icons_lg[evo["id"]]
            surface.blit(spr, spr.get_rect(center=ibox.center))
        else:
            spr = self.evo_sil_lg[evo["id"]]
            surface.blit(spr, spr.get_rect(center=ibox.center))
            draw_text_outlined(surface, "?", fonts["title"], COL_GOLD, ibox.center, center=True, offset=1)

        title_txt = evo["name"].upper() if is_disc else f"FUSÃO SECRETA #{idx + 1}"
        title_col = COL_GOLD if (is_disc and (active_in_run or ready_now)) else (COL_WHITE if is_disc else (228, 218, 250))
        draw_text_outlined(surface, title_txt, fonts["btn"], title_col, (detail.centerx, detail.top + 92), center=True, offset=1)

        st_pill = pygame.Rect(detail.centerx - 120, detail.top + 109, 240, 22)
        pygame.draw.rect(surface, status_bg, st_pill)
        pygame.draw.rect(surface, status_col, st_pill, 1)
        draw_text_outlined(surface, status_txt, fonts["small"], status_col, st_pill.center, center=True, offset=1)

        p_id, s_id = evo["primary"], evo["partner"]
        cat_id = evo.get("catalyst")
        rec_hdr = "2 ATAQUES (MÁX) + PASSIVA + BAÚ:" if cat_id else "2 PASSIVAS (MÁX) + BAÚ:"
        draw_text_outlined(surface, rec_hdr, fonts["small"], COL_GOLD, (detail.centerx, detail.top + 144), center=True, offset=1)

        p_cfg, s_cfg = UPGRADE_BY_ID[p_id], UPGRADE_BY_ID[s_id]
        p_lv = p_cfg["max_level"] if active_in_run else (build.slot_lv(p_id) if build is not None else 0)
        s_lv = s_cfg["max_level"] if active_in_run else (build.slot_lv(s_id) if build is not None else 0)

        rows = [
            (p_id, p_cfg, p_lv, False),
            (s_id, s_cfg, s_lv, False),
        ]
        if cat_id:
            c_cfg = UPGRADE_BY_ID[cat_id]
            c_lv = build.lv(cat_id) if build is not None else 0
            rows.append((cat_id, c_cfg, c_lv, True))

        row_h = 34 if cat_id else 42
        row_step = 44 if cat_id else 58
        start_row_y = detail.top + (154 if cat_id else 168)

        for row_i, (uid, cfg, lv, is_cat) in enumerate(rows):
            row_y = start_row_y + row_i * row_step
            box = pygame.Rect(detail.left + 16, row_y, detail.width - 32, row_h)
            needed_lv = 1 if is_cat else cfg["max_level"]
            maxed = lv >= needed_lv
            r_col = (COL_CYAN if (is_cat and maxed) else COL_GREEN_LIGHT) if (in_run and maxed) else (COL_GOLD if (in_run and lv > 0) else (120, 112, 148))
            pygame.draw.rect(surface, (22, 18, 32), box)
            pygame.draw.rect(surface, r_col, box, 2)
            spr_u = self.upg_icons_sm[uid] if is_cat else self.upg_icons_md[uid]
            surface.blit(spr_u, spr_u.get_rect(midleft=(box.left + 8, box.centery - 2)))
            lbl_name = f"{cfg['name']}" if not is_cat else f"{cfg['name']} (PAS)"
            txt_y = box.top + (6 if is_cat else 10)
            draw_text_outlined(surface, lbl_name, fonts["small"], COL_CYAN if is_cat else COL_WHITE, (box.left + 42, txt_y), offset=1)

            if is_cat:
                prog_txt = "ATIVA (MANT.)" if (in_run and maxed) else ("Nv.1+ (MANT.)" if not in_run else "0/1 FALTA")
                prog_col = COL_GREEN_LIGHT if (in_run and maxed) else (COL_CYAN if not in_run else COL_MUTED)
            else:
                prog_txt = f"{lv}/{cfg['max_level']} MÁX" if (in_run and maxed) else (f"{lv}/{cfg['max_level']}" if in_run else f"MÁX ({cfg['max_level']})")
                prog_col = COL_GREEN_LIGHT if (in_run and maxed) else (COL_GOLD if (in_run and lv > 0) else COL_CREAM)

            pw_t = fonts["small"].size(prog_txt)[0]
            draw_text_outlined(surface, prog_txt, fonts["small"], prog_col, (box.right - pw_t - 10, txt_y), offset=1)

            bar_w = box.width - 8
            ratio = 1.0 if not in_run else min(1.0, lv / max(1, needed_lv))
            pygame.draw.rect(surface, (36, 30, 50), (box.left + 4, box.bottom - 5, bar_w, 3))
            if ratio > 0:
                pygame.draw.rect(
                    surface,
                    (COL_CYAN if is_cat else COL_GREEN_LIGHT) if (not in_run or maxed) else COL_GOLD,
                    (box.left + 4, box.bottom - 5, int(bar_w * ratio), 3),
                )

            if row_i < len(rows) - 1 and not cat_id:
                draw_text_outlined(
                    surface,
                    "+",
                    fonts["hud"],
                    COL_GOLD,
                    (detail.centerx, box.bottom + 8),
                    center=True,
                    offset=1,
                )

        # Caixa de Efeito / Como Desbloquear (sem nenhuma truncagem!)
        desc_hdr = "EFEITO DA UNIÃO:" if (is_disc and cat_id) else ("EFEITO DA RELÍQUIA:" if is_disc else "COMO DESBLOQUEAR:")
        desc_hdr_col = COL_GOLD if is_disc else COL_CYAN
        draw_text_outlined(surface, desc_hdr, fonts["small"], desc_hdr_col, (detail.centerx, detail.top + 292), center=True, offset=1)

        desc_box = pygame.Rect(detail.left + 16, detail.top + 308, detail.width - 32, 130)
        pygame.draw.rect(surface, (20, 16, 28), desc_box)
        pygame.draw.rect(surface, border_c, desc_box, 1)

        freed_txt = "+1 espaço de Ataque liberado! (Passiva continua)" if cat_id else "+1 espaço de Passiva liberado!"
        if is_disc:
            for li, line in enumerate(evo["lines"]):
                draw_text_outlined(
                    surface,
                    line,
                    fonts["small"],
                    COL_CREAM,
                    (desc_box.centerx, desc_box.top + 22 + li * 22),
                    center=True,
                    offset=1,
                )
            draw_text_outlined(
                surface,
                freed_txt,
                fonts["small"],
                COL_GREEN_LIGHT,
                (desc_box.centerx, desc_box.bottom - 18),
                center=True,
                offset=1,
            )
        else:
            locked_lines = [
                ("Ainda não forjada nas suas partidas.", (226, 218, 244)),
                ("Complete os requisitos acima", COL_CREAM),
                ("e abra um BAÚ de Elite ou Chefe!", COL_GOLD),
                (freed_txt, COL_GREEN_LIGHT),
            ]
            for li, (ltxt, lcol) in enumerate(locked_lines):
                draw_text_outlined(
                    surface,
                    ltxt,
                    fonts["small"],
                    lcol,
                    (desc_box.centerx, desc_box.top + 22 + li * 24),
                    center=True,
                    offset=1,
                )

    def _draw_trophies_tab(self, surface, fonts, lay, meta, mouse):
        panel = lay["panel"]
        per_page = 10
        total = len(ACHIEVEMENT_DEFS)
        max_page = max(0, (total - 1) // per_page)
        self.trophy_page = max(0, min(max_page, self.trophy_page))

        unlocked_set = set(meta.get("achievements", []))
        draw_text_outlined(
            surface,
            f"Página {self.trophy_page + 1}/{max_page + 1}  •  Complete desafios para ganhar Espólios e Skins Secretas!",
            fonts["small"],
            COL_CREAM,
            (lay["tab_stats"].right + 16, panel.top + 90),
            offset=1,
        )

        page_items = ACHIEVEMENT_DEFS[self.trophy_page * per_page : (self.trophy_page + 1) * per_page]
        cols = 2
        cw = 532
        ch = 78
        gap_x = 16
        gap_y = 10
        sx0 = panel.left + 28
        sy0 = panel.top + 132

        for i, ach in enumerate(page_items):
            c = i % cols
            r = i // cols
            box = pygame.Rect(sx0 + c * (cw + gap_x), sy0 + r * (ch + gap_y), cw, ch)
            is_done = ach["id"] in unlocked_set
            cur, target = get_achievement_progress(ach, meta, None)
            ratio = min(1.0, cur / max(1, target))

            bg = (42, 30, 18) if is_done else (26, 22, 34)
            bc = COL_GOLD if is_done else (96, 88, 126)
            pygame.draw.rect(surface, bg, box)
            pygame.draw.rect(surface, COL_OUTLINE, box, 2)
            pygame.draw.rect(surface, bc, box.inflate(-4, -4), 2 if is_done else 1)

            ibox = pygame.Rect(box.left + 10, box.top + 13, 52, 52)
            pygame.draw.rect(surface, (20, 16, 24), ibox)
            pygame.draw.rect(surface, bc, ibox, 1)
            t_spr = self.trophy_icon_on if is_done else self.trophy_icon_off
            surface.blit(t_spr, t_spr.get_rect(center=ibox.center))

            tx = ibox.right + 12
            draw_text_outlined(surface, ach["name"], fonts["small"], COL_GOLD if is_done else COL_WHITE, (tx, box.top + 9), offset=1)
            draw_text_outlined(surface, ach["desc"], fonts["small"], COL_CREAM if is_done else COL_MUTED, (tx, box.top + 30), offset=1)

            # Recompensa à direita no topo (compacta p/ caber sem sobrepor título)
            rew_parts = [f"+{ach['reward_spoils']} ESP."]
            if ach.get("reward_skin"):
                sk_name = SKIN_BY_ID.get(ach["reward_skin"], {}).get("name", "Skin")
                short_sk = sk_name.split()[0].upper()
                rew_parts.append(f"+SKIN {short_sk}")
            rew_txt = " ".join(rew_parts)
            rw = fonts["small"].size(rew_txt)[0]
            draw_text_outlined(
                surface,
                rew_txt,
                fonts["small"],
                COL_GREEN_LIGHT if is_done else COL_GOLD,
                (box.right - rw - 10, box.top + 9),
                offset=1,
            )

            # Barra de progresso na base do card
            bar_r = pygame.Rect(tx, box.bottom - 18, box.right - tx - 92, 10)
            pygame.draw.rect(surface, (18, 14, 22), bar_r)
            if ratio > 0:
                pygame.draw.rect(surface, COL_GREEN_LIGHT if is_done else COL_CYAN, (bar_r.left + 1, bar_r.top + 1, int((bar_r.width - 2) * ratio), bar_r.height - 2))
            pygame.draw.rect(surface, COL_OUTLINE, bar_r, 1)

            st_txt = "CONCLUÍDO!" if is_done else f"{cur}/{target}"
            st_col = COL_GREEN_LIGHT if is_done else COL_CREAM
            draw_text_outlined(surface, st_txt, fonts["small"], st_col, (box.right - 46, box.bottom - 14), center=True, offset=1)

        draw_pixel_button(
            surface,
            lay["trophy_prev"],
            "< ANTERIOR",
            fonts["small"],
            hovered=lay["trophy_prev"].collidepoint(mouse),
            style="wood",
            disabled=self.trophy_page <= 0,
        )
        draw_pixel_button(
            surface,
            lay["trophy_next"],
            "PRÓXIMA >",
            fonts["small"],
            hovered=lay["trophy_next"].collidepoint(mouse),
            style="wood",
            disabled=self.trophy_page >= max_page,
        )

    def _wrap_text(self, text, font, max_w):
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

    def _draw_bestiary_tab(self, surface, fonts, lay, meta):
        panel = lay["panel"]
        bk = meta.get("bestiary_kills", {})
        draw_text_outlined(
            surface,
            "Derrote cada criatura para revelar sua ficha!",
            fonts["small"],
            COL_CREAM,
            (lay["tab_stats"].right + 14, panel.top + 90),
            offset=1,
        )

        for idx, b in enumerate(BESTIARY_DEFS):
            card = lay["b_cards"][idx]
            kills = int(bk.get(b["id"], 0))
            seen = kills > 0
            is_sel = idx == self.bestiary_idx

            bg = (36, 28, 42) if seen else (24, 20, 32)
            bc = COL_GOLD if is_sel else (b["accent"] if seen else (88, 80, 114))
            pygame.draw.rect(surface, bg, card)
            pygame.draw.rect(surface, COL_OUTLINE, card, 2)
            pygame.draw.rect(surface, bc, card.inflate(-4, -4), 3 if is_sel else 1)

            ibox = pygame.Rect(card.left + 8, card.top + 24, 54, 54)
            pygame.draw.rect(surface, (18, 14, 24), ibox)
            pygame.draw.rect(surface, bc, ibox, 1)
            spr = (self.bestiary_icons_sm if seen else self.bestiary_sil_sm).get(b["id"])
            if spr is not None:
                surface.blit(spr, spr.get_rect(center=ibox.center))
            if not seen:
                draw_text_outlined(surface, "?", fonts["hud"], COL_GOLD, ibox.center, center=True, offset=1)

            tx = ibox.right + 8
            short_n = b["name"] if seen else f"Praga #{idx + 1}"
            draw_text_outlined(surface, short_n[:17], fonts["small"], COL_GOLD if is_sel else (COL_WHITE if seen else COL_MUTED), (tx, card.top + 14), offset=1)
            k_tag = f"Abates: {kills}" if seen else "Não enfrentada"
            draw_text_outlined(surface, k_tag, fonts["small"], COL_GREEN_LIGHT if seen else COL_MUTED, (tx, card.top + 42), offset=1)
            cat_s = b["kind"].split("•")[0].strip()
            draw_text_outlined(surface, cat_s, fonts["small"], b["accent"] if seen else (118, 110, 142), (tx, card.top + 68), offset=1)

        # Painel de detalhes à direita
        detail = lay["detail"]
        sel = BESTIARY_DEFS[max(0, min(len(BESTIARY_DEFS) - 1, self.bestiary_idx))]
        kills = int(bk.get(sel["id"], 0))
        seen = kills > 0
        bc = sel["accent"] if seen else (120, 110, 152)

        pygame.draw.rect(surface, (30, 24, 40), detail)
        pygame.draw.rect(surface, COL_OUTLINE, detail, 4)
        pygame.draw.rect(surface, bc, detail.inflate(-6, -6), 2)

        ibox = pygame.Rect(detail.centerx - 46, detail.top + 14, 92, 92)
        pygame.draw.rect(surface, (18, 14, 26), ibox)
        pygame.draw.rect(surface, bc, ibox, 2)
        spr_lg = (self.bestiary_icons_lg if seen else self.bestiary_sil_lg).get(sel["id"])
        if spr_lg is not None:
            surface.blit(spr_lg, spr_lg.get_rect(center=ibox.center))
        if not seen:
            draw_text_outlined(surface, "?", fonts["title"], COL_GOLD, ibox.center, center=True, offset=1)

        title = sel["name"].upper() if seen else "CRIATURA DESCONHECIDA"
        draw_text_outlined(surface, title, fonts["btn"], COL_GOLD if seen else (216, 206, 242), (detail.centerx, detail.top + 124), center=True, offset=1)
        draw_text_outlined(surface, sel["kind"], fonts["small"], bc, (detail.centerx, detail.top + 148), center=True, offset=1)

        kill_pill = pygame.Rect(detail.centerx - 110, detail.top + 170, 220, 28)
        pygame.draw.rect(surface, (20, 44, 28) if seen else (36, 30, 50), kill_pill)
        pygame.draw.rect(surface, COL_GREEN_LIGHT if seen else bc, kill_pill, 1)
        draw_text_outlined(
            surface,
            f"TOTAL DE ABATES: {kills}" if seen else "ENFRENTE NA ARENA!",
            fonts["small"],
            COL_GREEN_LIGHT if seen else COL_CREAM,
            kill_pill.center,
            center=True,
            offset=1,
        )

        # Comportamento
        b_box = pygame.Rect(detail.left + 16, detail.top + 214, detail.width - 32, 102)
        pygame.draw.rect(surface, (20, 16, 28), b_box)
        pygame.draw.rect(surface, bc, b_box, 1)
        draw_text_outlined(surface, "COMPORTAMENTO:", fonts["small"], COL_GOLD, (b_box.left + 10, b_box.top + 8), offset=1)
        b_text = sel["behavior"] if seen else "Derrote esta praga pelo menos uma vez para catalogar seus ataques."
        for li, line in enumerate(self._wrap_text(b_text, fonts["small"], b_box.width - 20)[:3]):
            draw_text_outlined(surface, line, fonts["small"], COL_CREAM, (b_box.left + 10, b_box.top + 30 + li * 21), offset=1)

        # Dica tática
        t_box = pygame.Rect(detail.left + 16, detail.top + 328, detail.width - 32, 108)
        pygame.draw.rect(surface, (20, 28, 22), t_box)
        pygame.draw.rect(surface, COL_GREEN_LIGHT, t_box, 1)
        draw_text_outlined(surface, "ESTRATÉGIA DA HORTA:", fonts["small"], COL_GREEN_LIGHT, (t_box.left + 10, t_box.top + 8), offset=1)
        t_text = sel["tip"] if seen else "Dica tática liberada assim que você derrotar este inimigo."
        for li, line in enumerate(self._wrap_text(t_text, fonts["small"], t_box.width - 20)[:3]):
            draw_text_outlined(surface, line, fonts["small"], COL_CREAM, (t_box.left + 10, t_box.top + 30 + li * 21), offset=1)

    def _draw_stats_tab(self, surface, fonts, panel, meta, run_info):
        stats = meta.get("stats", {})
        unlocked_set = set(meta.get("unlocked_skins", ["classic"]))
        unlocked_std = sum(1 for sid in SKIN_UNLOCK_COSTS if sid != "debug_stickman" and sid in unlocked_set)
        total_std = sum(1 for sid in SKIN_UNLOCK_COSTS if sid != "debug_stickman")
        skin_stat_txt = f"{unlocked_std}/{total_std} + ★" if "debug_stickman" in unlocked_set else f"{unlocked_std}/{total_std}"
        ach_count = len(meta.get("achievements", []))
        play_time_txt = format_play_time(meta.get("play_time_seconds", 0.0))

        entries = [
            ("Tempo Jogado", play_time_txt, COL_CYAN),
            ("Partidas Jogadas", str(meta.get("runs_played", 0)), COL_CREAM),
            ("Melhor Onda Infinita", str(meta.get("best_infinite_wave", 0)), COL_CYAN),
            ("Espólios Totais", str(meta.get("total_spoils_earned", 0)), COL_GOLD),
            ("Troféus Obtidos", f"{ach_count}/{len(ACHIEVEMENT_DEFS)}", COL_GOLD),
            ("Pragas Abatidas", str(stats.get("enemies_killed", 0)), COL_GREEN_LIGHT),
            ("Elites Derrotados", str(stats.get("elites_killed", 0)), COL_PURPLE),
            ("Chefes Derrotados", str(stats.get("bosses_killed", 0)), COL_RED_LIGHT),
            ("Baús Abertos", str(stats.get("chests_opened", 0)), COL_GOLD),
            ("Jackpots", str(stats.get("jackpots", 0)), COL_GOLD),
            ("Fusões Criadas", str(stats.get("evolutions_forged", 0)), (255, 148, 78)),
            ("Febres da Horta", str(stats.get("fever_activations", 0)), COL_GOLD),
            ("Maior Praga Vencida", f"Nv.{int(meta.get('best_plague_cleared', 0))}", COL_RED_LIGHT),
            ("Plantas Cultivadas", str(stats.get("plants_grown", 0)), COL_GREEN_LIGHT),
            ("Colheitas Explosivas", str(stats.get("plants_harvested", 0)), COL_GOLD),
            ("Skins Desbloqueadas", skin_stat_txt, COL_CYAN),
        ]

        cols = 4
        card_w = 252
        card_h = 74
        gap_x = 16
        gap_y = 10
        start_x = panel.left + 32
        start_y = panel.top + 124

        for idx, (label, val, col) in enumerate(entries):
            c = idx % cols
            r = idx // cols
            box = pygame.Rect(start_x + c * (card_w + gap_x), start_y + r * (card_h + gap_y), card_w, card_h)
            pygame.draw.rect(surface, (26, 20, 18), box)
            pygame.draw.rect(surface, COL_OUTLINE, box, 3)
            pygame.draw.rect(surface, COL_WOOD_MID, box.inflate(-4, -4), 2)
            draw_text_outlined(surface, label, fonts["small"], COL_MUTED, (box.centerx, box.top + 19), center=True, offset=1)
            draw_text_outlined(surface, val, fonts["h2"], col, (box.centerx, box.top + 49), center=True)

        if run_info:
            run_bar = pygame.Rect(panel.left + 32, panel.top + 468, panel.width - 64, 82)
            pygame.draw.rect(surface, (34, 24, 20), run_bar)
            pygame.draw.rect(surface, COL_OUTLINE, run_bar, 3)
            pygame.draw.rect(surface, COL_GOLD, run_bar.inflate(-4, -4), 2)
            draw_text_outlined(surface, "PARTIDA ATUAL", fonts["small"], COL_GOLD, (run_bar.centerx, run_bar.top + 20), center=True, offset=1)
            summary = (
                f"{run_info.get('progress', '')}   •   Combo Máx: x{run_info.get('best_combo', 1)}"
                f"   •   Elites: {run_info.get('elites', 0)}   •   Baús: {run_info.get('chests', 0)}"
                f"   •   Níveis no Build: {run_info.get('upgrades', 0)}"
            )
            draw_text_outlined(surface, summary, fonts["small"], COL_CREAM, (run_bar.centerx, run_bar.top + 52), center=True, offset=1)
        else:
            skin_bar = pygame.Rect(panel.left + 32, panel.top + 468, panel.width - 64, 82)
            pygame.draw.rect(surface, (28, 22, 34), skin_bar)
            pygame.draw.rect(surface, COL_OUTLINE, skin_bar, 3)
            pygame.draw.rect(surface, COL_CYAN, skin_bar.inflate(-4, -4), 2)
            draw_text_outlined(surface, "MELHOR ONDA POR SKIN", fonts["small"], COL_CYAN, (skin_bar.centerx, skin_bar.top + 18), center=True, offset=1)
            bw_map = meta.get("best_wave_by_skin", {})
            ranked = sorted(bw_map.items(), key=lambda kv: -int(kv[1]))[:5]
            if ranked:
                parts = [f"{SKIN_BY_ID.get(sid, {}).get('name', sid)[:18]}: Onda {wv}" for sid, wv in ranked]
                draw_text_outlined(surface, "   •   ".join(parts), fonts["small"], COL_CREAM, (skin_bar.centerx, skin_bar.top + 50), center=True, offset=1)
            else:
                draw_text_outlined(surface, "Jogue no Modo Infinito ou Diário para registrar sua melhor onda com cada skin!", fonts["small"], COL_MUTED, (skin_bar.centerx, skin_bar.top + 50), center=True, offset=1)
