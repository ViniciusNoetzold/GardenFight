"""HUD em resolução virtual, compartilhado pelos quatro modos."""
import math
import orchard
import pygame
from campaign_path import ANNEX_HINTS
from garden_beds import PLANT_ORDER, PLANT_DEFS
from pixel_art import (COL_CREAM, COL_GOLD, COL_MUTED, COL_GREEN_LIGHT, COL_CYAN,
                       COL_RED_LIGHT, draw_wooden_panel)
from upgrades import UPGRADE_BY_ID, EVOLUTION_BY_ID
from replay_systems import RELIC_BY_ID, compute_plague_summary
from meta_progression import next_infinite_boss_wave

BASE = (23,19,30)
LINE = (86,71,85)
MINT = (97,228,171)
TEXT = (241,234,214)
AIM = pygame.Rect(1150,11,48,40)
PAUSE = pygame.Rect(1208,11,56,40)
MAP = pygame.Rect(1192,72,72,28)


def buttons(g):
    return (AIM,PAUSE,MAP) if g.selected_mode=="CAMPAIGN" else (AIM,PAUSE)


def label(s,f,value,x,y,color=TEXT):
    img = f.render(value,True,color)
    s.blit(img,img.get_rect(center=(x,y)))


def meter(s,x,y,w,h,value,color):
    pygame.draw.rect(s,LINE,(x,y,w,h),border_radius=3)
    fill = int(w*min(1,max(0,value)))
    if fill:
        pygame.draw.rect(s,color,(x,y,fill,h),border_radius=3)
        pygame.draw.line(s,tuple(min(255,c+34) for c in color),(x,y),(x+fill-1,y))


def header(g,s):
    pygame.draw.rect(s,BASE,(0,0,1280,63))
    pygame.draw.line(s,(157,114,53),(0,62),(1280,62),2)
    for x in (309,956,1136):
        pygame.draw.line(s,LINE,(x,13),(x,49))
    y = 20 if g.is_roguelike_mode() else 30
    for i in range(g.max_lives):
        heart = g.hud_heart_full if i<g.lives else g.hud_heart_empty
        s.blit(heart,heart.get_rect(midleft=(19+i*27,y)))
    if g.has_shield:
        s.blit(g.hud_shield_icon,g.hud_shield_icon.get_rect(center=(278,y)))
    if g.is_roguelike_mode():
        label(s,g.font_small,f"NV. {g.xp_level}",45,45,MINT)
        meter(s,83,42,202,7,g.xp/max(1,g.xp_to_next),MINT)

    stage = pygame.Rect(334,3,598,55)
    if g.walkway:
        path = g.walkway
        remaining = path.remaining(g)
        if path.site and not path.resolved:
            notice = f"PARADA {path.stop+1}/{len(path.sites)}"
        else:
            notice = f"PATRULHA {remaining}" if remaining else "SAÍDA ABERTA"
        title = path.title.upper()
        if path.sectors:
            front = path.annex_front(g)
            if front is not None:
                notice = f"SETOR {front+1}/{len(path.sectors)}"
        if path.gate_opened:
            title = "DEFESA DO PORTÃO"
            front = path.gate_front(g)
            notice = f"INVESTIDA {front}/2   •   {remaining}" if front<3 else "PORTÃO ABERTO"
        label(s,g.font_hud,title,546,20,path.accent)
        label(s,g.font_small,notice,848,20)
        travelled = (g.player_x-path.START)/(path.exit_x-path.START)
        meter(s,380,42,510,8,travelled,path.accent)
    elif g.boss_alive:
        boss = g.current_boss()
        hp = g.boss_hp/max(1,g.boss_max_hp)
        enraged = g._is_boss_enraged()
        color = COL_RED_LIGHT if enraged else boss["accent"]
        status = "LIMITE" if g.duel and hp<=.25 else "FÚRIA" if enraged else ""
        title = boss["name"] + ("   •   "+status if status else "")
        if g.final_form:
            from revolt import FORMS
            title = FORMS[g.final_form][0].upper() + "   •   FORMA FINAL"
            color = FORMS[g.final_form][2]
        portrait = g.campaign_map.icon(boss["frames"][0],40)
        s.blit(portrait,portrait.get_rect(center=(361,31)))
        label(s,g.font_hud,title,587,20,COL_GOLD if not enraged else COL_RED_LIGHT)
        label(s,g.font_body,f"{g.boss_hp} / {g.boss_max_hp}",866,20)
        meter(s,400,38,521,12,hp,color)
        marks = [g.plague_summary.get("boss_rage_hp_ratio",.5)]
        if g.duel or (not g.register and not g.quest.fight):
            marks.append(.25)
        for value in marks:
            x = 400+round(521*value)
            pygame.draw.line(s,BASE,(x,37),(x,51),3)
            pygame.draw.polygon(s,COL_GOLD,[(x-4,35),(x+4,35),(x,40)])
    elif g.quest.split:
        label(s,g.font_btn,"MELANCIÃO   •   FATIAS RESTANTES   "+str(len(g.minions))+"/3",633,31,COL_GOLD)
    elif g.selected_mode=="CAMPAIGN":
        if g.quest.route=="orchard":
            n=orchard.phase(g)
            label(s,g.font_hud,f"POMAR  {n+1}/3    •    {orchard.TITLES[n]}    •    {len(g.minions)+g.wave_pending_spawns} pragas",633,21,COL_GOLD)
            meter(s,375,42,520,8,g.wave_progress,MINT)
        else:
            g.campaign_map.draw(s,stage,g)
    else:
        if g.selected_mode=="DAILY":
            msg = f"DIÁRIO    •    ONDA {g.infinite_wave}    •    {g.wave_pending_spawns+len(g.minions)} PRAGAS"
        elif g.selected_mode=="INFINITE":
            msg = f"ONDA {g.infinite_wave}    •    CHEFE NA {next_infinite_boss_wave(g.infinite_wave)}"
        else:
            msg = f"ARCADE    •    FASE {g.stage_index+1} / 6"
        label(s,g.font_hud,msg,633,31,COL_GOLD)

    mult = g.get_combo_multiplier()
    label(s,g.font_h2,f"{g.score:,}".replace(",","."),1046,21,COL_GOLD if g.score_pop>0 else COL_CREAM)
    sub = "PONTOS" if mult<=1 else f"COMBO  x{mult}"
    if g.combo_fever_active:
        sub = f"FEBRE  x{mult}   +25%"
    elif mult>=5:
        meter(s,988,56,116,3,g.fever_charge_timer/3,COL_GOLD)
    label(s,g.font_small,sub,1046,46,COL_GOLD if mult>1 else COL_MUTED)
    mouse = g.get_virtual_mouse()
    for rect in buttons(g):
        pygame.draw.rect(s,(74,63,83) if rect.collidepoint(mouse) else (44,37,54),rect,border_radius=6)
    if g.selected_mode=="CAMPAIGN":
        pygame.draw.rect(s,LINE,MAP,1,border_radius=6)
        label(s,g.font_small,"MAPA",*MAP.center,COL_GOLD)
        if g.run_replay:
            label(s,g.font_small,"REPLAY",1148,86,COL_GOLD)
    col = (255,150,197) if g.settings.get("show_aim_line",True) else COL_MUTED
    x,y = AIM.centerx,24
    pygame.draw.circle(s,col,(x,y),7,2)
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
        pygame.draw.line(s,col,(x+dx*4,y+dy*4),(x+dx*10,y+dy*10),2)
    label(s,g.font_key,"L",x,43,col)
    for off in (-6,2):
        pygame.draw.rect(s,TEXT,(PAUSE.centerx+off,17,5,14))
    label(s,g.font_key,"START" if g.gamepad.using_gamepad else "ESC",PAUSE.centerx,43)

    if g.duel:
        g.duel.hud(s,g.font_hud,640,87)
    if g.event_mgr.is_active() and not (g.duel and g.duel.state!="wait"):
        g.event_mgr.draw_hud_banner(s,g.WIDTH,72,g.font_small,pygame.time.get_ticks()/1000)
    x = 16
    for value,icon,col in ((g.speed_timer,g.hud_speed_icon,COL_GOLD),(g.slow_timer,g.hud_clock_icon,COL_CYAN)):
        if value>0:
            pygame.draw.rect(s,BASE,(x,71,80,30),border_radius=6)
            s.blit(icon,icon.get_rect(center=(x+16,86)))
            label(s,g.font_small,f"{value:.1f}s",x+53,86,col)
            x += 85
    if g.is_roguelike_mode() and g.build.available_evolutions():
        pygame.draw.rect(s,BASE,(x,71,137,30),border_radius=6)
        label(s,g.font_small,"FUSÃO PRONTA",x+68,86,COL_GOLD)


def wave_status(g):
    """Mantém à vista somente as condições que liberam a próxima onda."""
    waiting = g.wave_pending_spawns
    active = len(g.minions)
    enemies = (f"Pragas em campo {active}   •   A chegar {waiting}"
               if waiting or active else "Pragas eliminadas")
    quest = g.quest
    battle = quest.battle
    if battle and battle.blocked:
        progress = (f"{battle.held:.1f}/{battle.hold_time:.1f} s" if battle.kind=="hold"
                    else f"{battle.step}/{len(battle.positions)}")
        return enemies, f"{battle.hint}   {progress}", COL_GOLD
    if quest.crates:
        return enemies, f"Toque ou acerte as caixas   •   {len(quest.crates)} restantes", COL_GOLD
    if quest.blocked:
        if quest.route=="orchard":
            return enemies, orchard.objective(g), COL_GOLD
        task = {"escort":"Acompanhe Hortelino","ice":"Siga Geada no gelo",
                "survive":"Sobreviva à invasão"}[quest.mission]
        return enemies, f"{task}   •   {math.ceil(quest.remaining)} s restantes", COL_GOLD
    if waiting or active:
        if battle and battle.kind == "shot" and any(m.archetype == "armored_beetle" for m in g.minions):
            return enemies, "Besouro exposto! Aproveite para atacar", MINT
        return enemies, "Conclua o combate", COL_CREAM
    if g.arena_chests or (quest.route=="orchard" and g.campaign_wave%2 and not quest.chest_claimed):
        return enemies, "Abra o baú para avançar", COL_GOLD
    return enemies, "Onda concluída   •   Próximo trecho", MINT


def footer(g,s):
    pygame.draw.rect(s,BASE,(0,669,1280,51))
    pygame.draw.line(s,(133,98,59),(0,669),(1280,669),2)
    pad = g.gamepad.using_gamepad
    for x,key,title,ratio,color in (
            (18,"B" if pad else "SHIFT","DASH",1-g.dash_cooldown/max(.1,g.dash_max_cooldown),MINT),
            (1052,"Y" if pad else "E","ULTIMATE",g.super_charge/g.super_max,COL_GOLD)):
        pygame.draw.rect(s,(58,49,66),(x,680,48,27),border_radius=4)
        label(s,g.font_key,key,x+24,694,TEXT)
        text = g.font_small.render(title,True,TEXT)
        s.blit(text,(x+57,677))
        status = "OK" if ratio>=1 else f"{g.dash_cooldown:.1f}s" if x==18 else f"{int(ratio*100)}%"
        label(s,g.font_small,status,x+183,686,color)
        meter(s,x+57,701,151,7,ratio,color)
    if g.is_roguelike_mode():
        pid = PLANT_ORDER[g.selected_plant_idx%len(PLANT_ORDER)]
        plant = PLANT_DEFS[pid]
        icon = g.garden_sprites["hud_icons"][pid]
        s.blit(icon,icon.get_rect(center=(266,695)))
        label(s,g.font_small,plant["short"].upper(),338,685,plant["accent"])
        label(s,g.font_small,f"{g.garden_seeds} sem.   {g.garden_water} água",338,704)
    for x in (238,408,872,1036):
        pygame.draw.line(s,LINE,(x,681),(x,708))
    if g.walkway:
        path = g.walkway
        message = f"A seguir  •  {path.next_label(g)}"
        if path.trail:
            message = path.trail.progress(g) or message
        if path.gate_opened and not path.ready(g):
            message = "Elimine as duas investidas para liberar o chefe"
        elif path.sectors and not path.ready(g):
            message = ANNEX_HINTS[path.annex_id]
        label(s,g.font_body,message,640,695,COL_CREAM)
    elif g.selected_mode=="CAMPAIGN" and g.campaign_phase=="WAVES":
        enemies,task,color = wave_status(g)
        label(s,g.font_body,enemies,640,684,COL_CREAM)
        font = g.font_body if g.font_body.size(task)[0]<=442 else g.font_small
        label(s,font,task,640,705,color)
    elif g.quest.route=="orchard":
        line=g.quest.notice if g.quest.notice_time>0 else orchard.objective(g)
        label(s,g.font_body,line or "O Pomar Esquecido",640,695,COL_GOLD)
    elif not g.attempt or not g.attempt.eligible or g.attempt.finished:
        label(s,g.font_body,"Tiro automático" if g.auto_fire else g.MODE_LABELS[g.selected_mode],640,695,COL_CREAM)
    if g.no_dash_contract:
        label(s,g.font_small,"CONTRATO",954,685,COL_GOLD)
        label(s,g.font_small,"SEM DASH" if not g.walkway else "PRÓX. ONDA",954,704,TEXT)
        return
    if g.counter_timer > 0:
        label(s,g.font_small,"TIRO +35%",954,686,COL_GOLD)
        meter(s,895,701,118,7,g.counter_timer/1.4,COL_GOLD)
        return
    stats = []
    if g.settings.get("show_dps",False):
        stats.append(f"{g.current_dps:.0f} DPS")
    if g.settings.get("show_fps",False):
        stats.append(f"{g.clock.get_fps():.0f} FPS")
    if not stats:
        stats.append("AUTO" if g.auto_fire else "MANUAL")
    label(s,g.font_small,"   •   ".join(stats),954,695,COL_MUTED)


def pause_details(g, s, panel):
    sound = "ligado" if g.settings.get("audio_master", True) else "desligado"
    aim = "ligada" if g.settings.get("show_aim_line", True) else "desligada"
    fire = "automático" if g.auto_fire else "manual"
    label(s, g.font_small, f"Som {sound}    •    Mira {aim}", panel.centerx, 524, COL_MUTED)
    label(s, g.font_small, f"Tiro {fire}", panel.centerx, 552, COL_MUTED)

    box = pygame.Rect(panel.right+14, panel.top, 436, panel.height)
    draw_wooden_panel(s, box, bg_alpha=244)
    cx = box.centerx

    def row(text, y, color=TEXT, font=None, offset=0, width=390):
        img = (font or g.font_small).render(text, True, color)
        if img.get_width() > width:
            img = pygame.transform.smoothscale(img, (width, img.get_height()))
        s.blit(img, img.get_rect(center=(cx+offset, box.top+y)))

    row(g.player_name.upper(), 36, COL_GOLD, g.font_h2)
    row(f"{g.MODE_LABELS[g.selected_mode]}    •    Recorde {g.best_score:,}".replace(",", "."), 67)
    row(f"{g.current_dps:.0f} DPS     •     Pico de {g.peak_dps:.0f} DPS", 101, MINT, g.font_body)
    if not g.is_roguelike_mode():
        row("ARCADE", 220, COL_GOLD, g.font_h2)
        row("A / D   Mover      •      Espaço   Pular", 266)
        row("Shift   Dash      •      E   Ultimate", 298)
        return
    heat = compute_plague_summary(g.active_plague_levels)["heat_level"]
    relic = RELIC_BY_ID[g.active_relic_id]["name"]
    row(f"{relic}    •    Praga {heat}", 140, COL_GOLD, g.font_body)
    row(f"Nível {g.xp_level}    •    {g.xp} / {g.xp_to_next} XP", 169, COL_MUTED)
    for y in (194, 393):
        pygame.draw.line(s, LINE, (box.left+32,box.top+y), (box.right-32,box.top+y))
    row(f"ATAQUE {g.build.used_attack_slots()}/5       PASSIVAS {g.build.used_passive_slots()}/5", 220, MINT)
    if not g.build.levels:
        row("Colete cristais de XP para escolher melhorias.", 305, COL_MUTED)
    for i,(uid,lv) in enumerate(list(g.build.levels.items())[:10]):
        info = UPGRADE_BY_ID[uid]
        row(f"{info['name']} {lv}/{info['max_level']}", 253+i//2*28, offset=99 if i%2 else -99, width=186)
    evos = [EVOLUTION_BY_ID[e]["name"] for e in sorted(g.build.evolutions)]
    row("  •  ".join(evos) or "FUSÕES", 420, COL_GOLD)
    hints = g.build.near_evolution_hints()
    if hints:
        h = hints[0]
        if h["ready"]:
            row("Pronta no baú   •   "+h["evo"]["name"], 455, COL_GREEN_LIGHT)
        else:
            row(f"{h['primary_txt']} + {h['partner_txt']}{h.get('cat_txt','')}", 455)
    else:
        row("Consulte as receitas no botão Fusões.", 455, COL_MUTED)
