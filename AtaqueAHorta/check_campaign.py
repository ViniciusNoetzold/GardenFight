"""Teste de integração sem janela. Rode com o mesmo Python de jogar_dev.bat."""
import os
from pathlib import Path
import shutil
import sys
import tempfile


def finish_battle_goal(game):
    battle = game.quest.battle
    while battle and battle.blocked:
        step = battle.step
        x,y = battle.position(game)
        game._place_walker(x)
        if battle.kind=="hold":
            battle.update(game,battle.hold_time+.05)
        elif battle.kind=="valve":
            game._garden_action()
        elif battle.kind=="shot":
            assert battle.hit(game,battle.target(game))
        elif battle.kind=="jump":
            game.player_y = y+42
            game.on_ground = False
            battle.update(game,1/60)
        elif battle.kind=="dash":
            battle.dash(game,x-55,x+55)
        assert battle.step==step+1


def finish_walkway(game, action=None):
    """Avança pelos postos de teste usando o combate e o gatilho normal de saída."""
    path = game.walkway
    assert path is not None and game.campaign_phase == "TRAVEL"
    game.draw_gameplay(game.screen)
    def clear_patrols():
        for x in path.posts[:path.gate_first]:
            game._place_walker(x-225)
            game.hitstop_timer = 0
            game.update_playing(1/60)
            assert game.walkway is path and game.minions
            for enemy in game.minions[:]:
                game._damage_minion(enemy,9999,enemy.x,enemy.y,from_proc=True)
            game.xp_gems.clear()

    if path.sites:
        while not path.resolved:
            if path.site==(1,2) and path.remaining(game):
                clear_patrols()
            game._place_walker(path.site_x)
            selected = (action if action is not None and
                        (not path.ordered or path.site==(2,3)) else
                        next(i for i, (_, enabled) in enumerate(path.controls(game)[1]) if enabled))
            assert path.interact(game,selected), (path.site,selected,path.controls(game))
    elif path.sectors:
        game.invuln_timer = 40
        for front, sector in enumerate(path.sectors):
            if path.annex_front(game)!=front:
                continue
            available = set(path.dump(game)["patrols"]).intersection(sector)
            game._place_walker(path.posts[sector[0]]-230)
            visited = set()
            for _ in range(210):
                game.hitstop_timer = 0
                game.update_playing(.04)
                if path.annex_front(game)!=front:
                    break
                assert game.walkway is path
                if path.fixture_due(front) and not path.sector_guarded(game,front):
                    if abs(game.player_x-path.fixture_x(front))>40:
                        game._place_walker(path.fixture_x(front))
                    if path.annex_id==2:
                        assert path.hit_fixture(game,path.counterweight(game,front))
                    elif path.annex_id in (0,5):
                        assert path.interact(game)
                for enemy in game.minions[:]:
                    visited.add(enemy.patrol)
                    game._damage_minion(enemy,9999,enemy.x,enemy.y,from_proc=True)
                game.xp_gems.clear()
            assert visited.issubset(available) and path.annex_front(game)!=front
            assert not set(path.dump(game)["patrols"]).intersection(sector)
    elif path.remaining(game):
        clear_patrols()
    if path.gate_enabled:
        game._place_walker(path.gate_line)
        game.invuln_timer = 40
        fronts = set()
        for _ in range(260):
            game.hitstop_timer = 0
            game.update_playing(.04)
            front = path.gate_front(game)
            if front==3:
                break
            if game.minions:
                fronts.add(front)
            for enemy in game.minions[:]:
                game._damage_minion(enemy,9999,enemy.x,enemy.y,from_proc=True)
            game.xp_gems.clear()
        assert fronts=={1,2} and path.ready(game) and path.gate_opened
        gate = game.story_menu.data["gates"][str(game.stage_index)]["walkway"]
        assert gate["gate_opened"] and len(gate["patrols"])==8
    game._place_walker(path.exit_x)
    game.hitstop_timer = 0
    old_position = game.player_x-path.arrival
    _, old_camera, _ = game._get_camera_transform()
    game.update_playing(1/60)
    if path.gate_enabled:
        assert game.walkway.destination == "annex"
        assert game.story_menu.data["annexes"][str(game.stage_index)]["walkway"]["destination"] == "annex"
        finish_walkway(game)
        return
    assert game.walkway is None and game.platforms is game.arena_platforms
    assert game.player_x == old_position
    _, new_camera, _ = game._get_camera_transform()
    assert old_camera.left-path.arrival == new_camera.left


def check_walkway_resume(game, pygame):
    from collections import defaultdict
    from unittest.mock import patch
    from story_menu import StoryMenu

    game.selected_mode = "CAMPAIGN"
    game.start_new_game()
    game._start_campaign_stage(0, show_story=False)
    game.state = "PLAYING"
    game._enter_walkway("wave")
    path = game.walkway
    layout = [p.rect.copy() for p in game.platforms]
    game._place_walker(path.posts[0] - 220)
    game.update_playing(1/60)
    enemy = game.minions[0]
    enemy.hp -= 3
    game.save_current_game()
    saved = StoryMenu(game).data["last"]
    game.continue_saved_game(saved)
    assert game.walkway.destination == "wave"
    assert abs(game.player_x - saved["walkway"]["x"]) < 1
    assert [p.rect for p in game.platforms] == layout
    game.update_playing(1/60)
    assert game.minions[0].hp == enemy.hp
    game._damage_minion(game.minions[0], 9999, enemy.x, enemy.y, from_proc=True)
    game.xp_gems.clear()
    game.update_playing(1/60)
    game.continue_saved_game(StoryMenu(game).data["last"])
    assert game.walkway.remaining(game) == len(path.posts) - 1
    game._place_walker(path.START)
    game.invuln_timer = 60
    keys = defaultdict(bool, {pygame.K_d: True})
    with patch.object(pygame.key, "get_pressed", return_value=keys):
        for _ in range(1100):
            if not game.walkway:
                break
            if game.on_ground:
                game._trigger_jump()
            for patrol in game.minions[:]:
                game._damage_minion(patrol, 9999, patrol.x, patrol.y, from_proc=True)
            game.xp_gems.clear()
            game.update_playing(1/60)
    assert not game.walkway and game.campaign_wave == 2
    print("OK: câmera e entrada contínuas, retomada e percurso pelos controles do jogo.")


def check_map_and_notices(game, pygame):
    from unittest.mock import patch
    from garden_quest import Quest
    from story_menu import FORKS

    menu = game.story_menu
    menu.open(game)
    game.meta["campaign_clear"] = True
    menu.world = 0
    with patch.object(game,"to_virtual_pos",side_effect=lambda pos: pos):
        for choice in range(3):
            menu.event(game,pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=FORKS[0][choice]))
            assert game.state=="STORY_MAP" and menu.fork is None and menu.preview_route==choice
    menu.event(game,pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN))
    assert game.walkway.sites==[(1,0),(1,1),(1,4),(1,2)]
    for zoom in (85,100,140):
        game.settings["camera_zoom"] = zoom
        path=game.walkway
        game._place_walker(path.site_x)
        path.camera_x=game.player_x-path.section/2
        _, camera, viewport = game._get_camera_transform()
        assert camera.left > path.section//2 and camera.width <= path.section
        with patch.object(game,"get_virtual_mouse",return_value=viewport.center):
            x,y=game.get_aim_world_pos()
            assert abs(x-camera.centerx)<2 and abs(y-camera.centery)<2
    import match_hud
    with patch.object(game,"to_virtual_pos",side_effect=lambda pos: pos):
        game._handle_playing_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=match_hud.MAP.center))
    assert game.state=="STORY_MAP"
    saved=game.story_menu.data["replay"]
    assert saved["walkway"]["ordered"] and saved["walkway"]["stop"]==0
    game.continue_saved_game(saved)
    game._place_walker(game.walkway.site_x)
    assert game.walkway.interact(game)
    assert game.walkway.stop==1
    game.continue_saved_game(game.story_menu.data["replay"])
    assert game.walkway.stop==1 and game.walkway.site==(1,1)
    quest = Quest()
    quest.mission,quest.remaining = "ice",9
    game.campaign_phase = "WAVES"
    surface=pygame.Surface((game.WIDTH,game.HEIGHT),pygame.SRCALPHA)
    quest.hud(game,surface)
    assert not surface.get_bounding_rect().width
    with patch.object(game,"quest",quest):
        assert match_hud.wave_status(game)[1]=="Siga Geada no gelo   •   9 s restantes"
        quest.remaining = 0
        assert "Geada" not in match_hud.wave_status(game)[1]
    print("OK: prévias clicáveis, mira com três níveis de zoom e fim do aviso da Geada.")


def check_combat_warnings(game, pygame):
    from unittest.mock import Mock, patch
    from danger_cues import GLYPHS, SOUNDS, badge
    from ground_enemies import HazardZone
    from main import BossProjectile
    from match_hud import wave_status

    shapes = set()
    audio = set()
    for kind,key in SOUNDS.items():
        surface = pygame.Surface((40,40),pygame.SRCALPHA)
        badge(surface,kind,(20,18),.7)
        shapes.add(bytes(pixel>=100 for pixel in pygame.image.tostring(surface,"RGBA")[::4]))
        audio.add(game.sfx.sounds[key].get_raw())
        if kind not in ("projectile","sweep"):
            sound = Mock()
            zone = HazardZone(kind,300,600,telegraph=.8)
            zone.update(.2,sound)
            zone.update(.2,sound)
            sound.play.assert_called_once_with(key)
            assert not zone.is_damaging
            zone.update(.5,sound)
            assert zone.is_damaging
    assert len(shapes)==len(GLYPHS)==len(audio)==len(SOUNDS)
    assert len(set(GLYPHS.values()))==len(SOUNDS)
    game.selected_mode = "CAMPAIGN"
    game._init_run_state(show_story=False)
    game._start_campaign_stage(3,show_story=False)
    game._start_campaign_wave(2,record=False)
    game.state = "PLAYING"
    game.entrance_time = None
    assert "A chegar" in wave_status(game)[0] and "registros" in wave_status(game)[1]
    cfg = game.current_boss()
    bolt = BossProjectile(cfg["proj_kind"],cfg["proj_sprite"],300,220,9,warning_time=.6)
    game.projectiles.append(bolt)
    with patch.object(game.sfx,"play") as play:
        game.update_playing(1/60)
        game.update_playing(1/60)
        assert sum(call.args==("warn_projectile",) for call in play.call_args_list)==1
    game.wave_pending_spawns = 0
    game.minions.clear()
    assert wave_status(game)[0]=="Pragas eliminadas" and "registros" in wave_status(game)[1]
    finish_battle_goal(game)
    assert "concluída" in wave_status(game)[1]
    game._start_campaign_wave(3,record=False)
    assert "Geada" in wave_status(game)[1]
    game.quest.remaining = 0
    assert wave_status(game)[1]=="Conclua o combate"
    print("OK: avisos visuais/sonoros, contagem de pragas e objetivos obrigatórios no HUD.")


def check_campaign_navigation(game, pygame):
    from unittest.mock import patch
    import match_hud
    from story_menu import ANNEX_NODES, StoryMenu, checkpoint_label

    game.selected_mode="CAMPAIGN"
    game.state="PLAYING"
    game._init_run_state(show_story=False)
    menu=game.story_menu
    menu.data={"starts":{},"last":None}
    game._start_campaign_stage(3,show_story=False)
    game._start_campaign_wave(2,record=False)
    game.lives = 3
    game._place_walker(660)
    game._place_walker(game.quest.battle.positions[0])
    game._garden_action()
    game._place_walker(660)
    active_x=game.player_x
    def key(k):
        game.story_menu.event(game,pygame.event.Event(pygame.KEYDOWN,key=k))
    def back():
        with patch.object(game,"to_virtual_pos",side_effect=lambda pos:pos):
            event=pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=match_hud.MAP.center)
            game._handle_playing_event(event)
        assert game.state=="STORY_MAP"
        game.story_menu.draw(game)

    back()
    assert "Onda 2/5" in checkpoint_label(menu.data["last"])
    key(pygame.K_c)
    assert game.player_x==active_x and game.lives==3 and game.quest.battle.step==1
    game.state="PAUSED"
    game.start_new_game()
    assert game.campaign_wave==2 and game.quest.battle.step==0
    game._enter_walkway("annex")
    path=game.walkway
    game._place_walker(path.posts[0]-200)
    path.spawn_guard(game,0)
    enemy=game.minions[0]
    enemy.hp -= 5
    enemy.x += 30
    patrol=path.dump(game)
    back()
    assert "4-5" in checkpoint_label(menu.data["last"])
    key(pygame.K_c)
    assert game.walkway.dump(game)==patrol
    back()
    before=menu.data["last"]
    with patch.object(game,"to_virtual_pos",side_effect=lambda pos:pos):
        for pos in (ANNEX_NODES[3],menu.play_phase.center):
            menu.event(game,pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=pos))
    assert game.run_replay and game.walkway.remaining(game)>0 and menu.data["last"]==before
    game._place_walker(1350)
    back()
    # Simula fechar e reabrir antes de escolher os botões de retomada.
    game.story_menu=menu=StoryMenu(game)
    menu.open(game)
    key(pygame.K_t)
    assert game.run_replay and game.player_x==1350
    back()
    key(pygame.K_c)
    assert not game.run_replay and game.walkway.dump(game)["patrols"]==patrol["patrols"]

    game._init_run_state(show_story=False)
    game._start_campaign_wave(5,record=False)
    game._load_stage(3,announce=False)
    game._scene("pre4")
    game._finish_scene(skip=True)
    game.boss_hp = game.boss_max_hp//2
    original_hp=game.boss_hp
    back()
    key(pygame.K_c)
    assert game.boss_hp==original_hp
    back()
    key(pygame.K_b)
    assert game.run_replay and game.boss_hp==game.boss_max_hp
    game._finish_scene(skip=True)
    back()
    key(pygame.K_c)
    assert not game.run_replay and game.boss_hp==original_hp

    legacy=game._run_data()
    for name in ("player_x","retry_entry","chests","replay","register_state"):
        legacy.pop(name,None)
    legacy["campaign_phase"]="WAVES"
    legacy["campaign_wave"]=2
    legacy.pop("battle",None)
    legacy["remaining"]=2
    menu.data["last"]=legacy
    menu.flush(game)
    game.story_menu=StoryMenu(game)
    game.story_menu.open(game)
    key(pygame.K_c)
    assert game.wave_pending_spawns==2 and game.quest.battle.step==0 and not game.run_replay
    print("OK: Voltar ao mapa, Continuar, Rejogar, retomada separada e saves legados.")


def check_battle_resume(game):
    game.selected_mode = "CAMPAIGN"
    game._init_run_state(show_story=False)
    game._start_campaign_stage(3,show_story=False)
    game._start_campaign_wave(2,record=False)
    battle = game.quest.battle
    assert battle.kind=="valve" and battle.blocked
    game._place_walker(960)
    game._garden_action()
    assert battle.step==0
    game._place_walker(battle.positions[0])
    game._garden_action()
    assert battle.step==1
    save = game._run_data()
    game.continue_saved_game(save)
    assert game.quest.battle.step==1 and game.quest.battle.blocked
    game._place_walker(game.quest.battle.positions[1])
    game._garden_action()
    assert not game.quest.battle.blocked
    game.hazard_zones.clear()
    game._update_phase_hazards(6)
    assert not game.hazard_zones
    game.continue_saved_game({key:value for key,value in save.items() if key!="battle"})
    assert game.quest.battle.step==0 and game.quest.battle.blocked
    print("OK: registros da fornalha, perigo desativado, save no meio da onda e save antigo.")


def check_gate_replay(game, pygame):
    from unittest.mock import patch
    from campaign_path import ANNEX_POSTS
    from story_menu import ANNEX_NODES, atlas_layout

    menu = game.story_menu
    menu.open(game)
    original = menu.data["last"]
    menu.world = 2
    with patch.object(game,"to_virtual_pos",side_effect=lambda pos: pos):
        menu.event(game,pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=atlas_layout(menu.world)[3]))
        assert menu.preview_gate and game.state=="STORY_MAP"
        menu.event(game,pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=menu.play_phase.center))
    assert game.stage_index==2 and game.walkway.gate_opened
    path = game.walkway
    assert path.gate_front(game)==1 and path.remaining(game)==8
    path.gate_delay=0
    game.update_playing(1/60)
    enemy=game.minions[0]
    enemy.hp-=5
    game.checkpoint()
    assert menu.data["last"]==original
    game.continue_saved_game(menu.data["replay"])
    game.walkway.gate_delay=0
    game.update_playing(1/60)
    assert game.walkway.gate_front(game)==1
    assert game.minions[0].hp==enemy.hp and game.walkway.remaining(game)==8
    assert len({atlas_layout(i) for i in range(6)}) == 6
    for world, point in ANNEX_NODES.items():
        menu.open(game)
        menu.world,menu.focus=world,world*3
        if world in (3,4):
            legacy_entry = menu.data["annexes"][str(world)]["walkway"]
            legacy_entry["patrols"] = dict.fromkeys(range(6 if world==3 else 5))
        menu.draw(game)
        with patch.object(game,"to_virtual_pos",side_effect=lambda pos: pos):
            for pos in (point,menu.play_phase.center):
                menu.event(game,pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=pos))
        assert game.stage_index==world and game.walkway.destination=="annex"
        enemy_count=game.walkway.remaining(game)
        assert enemy_count==len(ANNEX_POSTS[world])
        game.checkpoint()
        assert menu.data["last"]==original
        game.continue_saved_game(menu.data["replay"])
        assert game.walkway.destination=="annex" and game.walkway.remaining(game)==enemy_count

        path = game.walkway
        edge = path.combat_limit(game)
        game.entrance_time = None
        game.hitstop_timer = 0
        for skin in ("default","debug_stickman"):
            game.apply_player_skin(skin,persist=False,allow_locked=True)
            game._place_walker(edge-10)
            game.dash_cooldown = 0
            game._trigger_dash(1)
            assert game.player_x<=edge
            game.update_playing(1/30)
            assert game.walkway is path and game.player_x<=edge, (
                world,skin,game.player_x,edge,path.remaining(game))
        assert len(game.minions)==2
        for _ in range(70 if world==5 else 30):
            game.update_playing(1/60)
        hazard = {1:"root_spike",3:"fire",5:"arcane_pillar"}.get(world)
        if hazard:
            assert any(hz.kind==hazard for hz in game.hazard_zones)
        if world==2:
            assert any(p.warning_time>0 and p.vx<0 for p in game.projectiles)
        if world==0:
            game._place_walker(path.fixture_x(0))
            assert path.controls(game)[1][0][1] is False
        if world==5:
            game._place_walker(path.fixture_x(0))
            assert path.interact(game) and path.annex_front(game)==0
        saved = game._run_data()
        remaining = path.remaining(game)
        front = path.annex_front(game)
        game.continue_saved_game(saved)
        assert game.walkway.annex_front(game)==front and game.walkway.remaining(game)==remaining
        assert game.walkway.dump(game)["patrols"]==saved["walkway"]["patrols"]
        if world==5:
            assert not game.walkway.fixture_due(0)
        finish_walkway(game)
        assert game.scene_key==f"pre{world+1}"
    print("OK: Portões, seis expedições do mapa, perigos próprios, objetivos e retomada.")


def check_hay_collision(game,pygame):
    import arena_collision as collision
    from unittest.mock import patch
    from collections import defaultdict
    game.selected_mode="ARCADE"
    game.start_new_game()
    game._load_stage(2,announce=False)
    game.state="PLAYING"
    game.settings["camera_zoom"]=100
    low,high = game.platforms[-3:-1]
    blocks = [p.rect for p in game.platforms]
    join = high.rect.left
    feet = low.rect.top
    game.player_x,game.player_y = join+5,feet
    game.on_ground = True
    keys = defaultdict(bool,{pygame.K_d:True})
    with patch.object(pygame.key,"get_pressed",return_value=keys):
        game.invuln_timer = 20
        game.update_playing(1/60)
        assert not collision.inside(game.player_x,game.player_y,blocks)
        game._place_walker(join-32)
        game.dash_timer,game.dash_dir = .2,1
        game.update_playing(.05)
        assert game.player_x<=join-collision.HALF_WIDTH and not game.dash_timer
        game.player_x,game.player_y = join+42,high.rect.top-145
        game.on_ground,game.player_vy = False,2400
        keys.clear()
        game.update_playing(.065)
        assert game.on_ground and game.player_y==high.rect.top
        assert not collision.inside(game.player_x,game.player_y,blocks)
    print("OK: fardos empilhados, dash lateral e queda rápida no Arcade.")


def check_village(g,pygame,snap=None):
    from meta_progression import load_meta_progress,normalize_meta_progress
    assert normalize_meta_progress({})["village"]==[]
    g.selected_mode="CAMPAIGN"
    g.meta.update(village=[],spoils=0,bestiary_kills={})
    g._init_run_state(show_story=False)
    base=g.super_charge,g.garden_seeds,g.garden_water
    menu=g.story_menu
    menu.open(g)
    def key(k):
        menu.event(g,pygame.event.Event(pygame.KEYDOWN,key=k))
        menu.update(g,1)
    def render(tag):
        menu.draw(g)
        if snap:
            snap(tag)
    render("map440")
    key(pygame.K_v)
    render("vila")
    from unittest.mock import patch
    from village import COST, X
    g.settings["animations_enabled"]=True
    with patch.object(g,"to_virtual_pos",side_effect=lambda pos: pos):
        for dest in (1,2,3,0):
            menu.event(g,pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=(X[dest],110)))
            menu.update(g,1/60)
            menu.draw(g)
            assert menu.village.index==dest and not menu.village.near()
            menu.update(g,4)
            assert menu.village.near()
    key(pygame.K_RETURN)
    key(pygame.K_RIGHT)
    key(pygame.K_RETURN)
    assert g.meta["village"]==["tape"]
    key(pygame.K_RIGHT)
    key(pygame.K_RETURN)
    assert g.meta["spoils"]==0
    g.meta["bestiary_kills"]={"coal":1,"lace":1,"dew":1}
    for _ in range(2):
        key(pygame.K_RETURN)
    assert g.meta["spoils"]==30
    g.meta["spoils"]+=COST[1]-25
    key(pygame.K_LEFT)
    key(pygame.K_RETURN)
    assert g.meta["spoils"]==5
    g.meta["spoils"]+=COST[3]-5
    for _ in range(2):
        key(pygame.K_RIGHT)
    key(pygame.K_RETURN)
    assert menu.village.night
    render("noite")
    key(pygame.K_RETURN)
    key(pygame.K_ESCAPE)
    g.meta=load_meta_progress()
    assert len(g.meta["village"])==4 and g.meta["spoils"]==0
    key(pygame.K_v)
    render("fita")
    key(pygame.K_RETURN)
    assert g.meta["equipped_relic"]=="well_echo"
    assert {"bell_keeper","village_lights"}.issubset(g.meta["achievements"])
    cards=g.run_prep_ui.get_layout(dict(g.meta,orchard_clear=True))
    assert cards["left_box"].contains(cards["relic_cards"][-1]["rect"])
    key(pygame.K_ESCAPE)
    g._init_run_state(show_story=False)
    assert (g.super_charge,g.garden_seeds,g.garden_water)==(min(100,base[0]+10),base[1]+1,base[2]+1)
    import revolt
    assert g.active_relic_id=="well_echo"
    from herbarium import Inventory
    Inventory(g).draw(g)
    g.super_charge=0
    for _ in range(2):
        for element in ("ice","fire"):
            revolt.impact(g,g,10,0,0,False,element)
    assert 4<=g.super_charge<8
    saved=g._run_data()
    g.continue_saved_game(saved)
    assert g.garden_seeds==saved["garden_seeds"] and g.super_charge==saved["super_charge"]
    from village import DISTRICT
    with patch.object(menu,"limit",return_value=0):
        menu.open(g)
        key(pygame.K_v)
        key(pygame.K_TAB)
        menu.update(g,3)
        render("alameda-fechada")
        assert not any(menu.village.district_open(g,i) for i in range(4))
        key(pygame.K_RETURN)
        assert "case" not in g.meta["village"]
        g._scene("post1")
        g._finish_scene(skip=True)
        g.meta=load_meta_progress()
        menu.open(g)
        key(pygame.K_v)
        key(pygame.K_TAB)
        menu.update(g,3)
        assert "DETETIVE ALECRIM" in g.meta["village_met"]
        assert menu.village.district_open(g,0) and not menu.village.district_open(g,1)
        render("alameda-agencia")
        g.meta["spoils"]=DISTRICT[0][5]-1
        key(pygame.K_RETURN)
        assert "case" not in g.meta["village"]
        g.meta["spoils"]+=4
        key(pygame.K_RETURN)
        key(pygame.K_RETURN)
        assert g.meta["spoils"]==3 and g.meta["village"].count("case")==1
        assert load_meta_progress()["village"]==g.meta["village"]
    g._init_run_state(show_story=False)
    assert g.super_charge==min(100,base[0]+18)
    print("OK: Vila, preços, moradores por cena, compra única, bônus e retomada.")


def check_revolt(g, pygame):
    import main, revolt, encyclopedia_ui
    from types import SimpleNamespace
    g.selected_mode="CAMPAIGN"
    g._init_run_state(show_story=False)
    g.state="PLAYING"
    g.quest.route=g.quest.fight=None
    g._load_stage(0,announce=False)
    g.meta["bestiary_kills"]={}
    for wave,x,i in ((3,146,4),(5,1774,5)):
        g._start_campaign_wave(wave,False)
        g.player_x=x
        g._garden_action()
        assert g.minions[0].rebel==i and not revolt.summon(g,main.MinionEnemy)
        g.minions[0].hp=22
        data=g._run_data()
        g.continue_saved_game(data)
        assert g.seal_used and len(g.minions)==1 and g.minions[0].hp==22
        assert g.wave_pending_spawns==data["remaining"]
        g._damage_minion(g.minions[0],9999,960,180,from_proc=True)
        assert g.arena_chests and g.meta["bestiary_kills"][revolt.IDS[i]]==1
    g._start_campaign_wave(2,False)
    g._spawn_minion()
    assert hasattr(g.minions[0],"rebel")
    g.minions.clear()
    for i in range(6):
        m=revolt.spawn(g,main.MinionEnemy,i)
        for hp in (m.max_hp,1):
            m.hp=hp
            g.projectiles.clear()
            g.hazard_zones.clear()
            revolt.shoot(g,m,main.BossProjectile)
            assert g.projectiles or g.hazard_zones
            assert all(z.telegraph>0 for z in g.hazard_zones)
            g.draw_gameplay(g.screen)
        g._damage_minion(m,10000,960,180,from_proc=True)
    before=g.run_bonus_spoils
    revolt.record(g,"coin")
    assert g.run_bonus_spoils==before
    for key in ("eco","sismico"):
        m=g._spawn_stage_enemy(0,force_elite=True,elite_mod_override=key)
        g.hazard_zones.clear()
        g.projectiles.clear()
        revolt.elite(g,m,4,main.BossProjectile)
        assert g.hazard_zones or g.projectiles
        g._damage_minion(m,99999,m.x,m.y,from_proc=True)
        assert g.meta["bestiary_kills"][key]==1
    shot=SimpleNamespace(slow_duration=0,splash_radius=0)
    for event,kind in (("embers","fire"),("rime","ice")):
        g.event_mgr.start_event(event)
        assert revolt.element(g,shot)==kind
    g.event_mgr.reset()
    for a,b in (("ice","fire"),("spark","ice"),("fire","spark")):
        assert revolt.impact(g,g,10,10,10,False,a)==10
        assert revolt.impact(g,g,10,10,10,False,b)==15
    for i in range(6):
        g._load_stage(i,announce=False)
        g.entrance_time=None
        g.boss_hp=g.boss_max_hp*.4
        g._update_boss_phase2(.1,g.current_boss())
        assert not g.final_form
        g.boss_hp=int(g.boss_max_hp*.24)
        g._update_boss_phase2(.1,g.current_boss())
        assert g.final_form==g.current_boss()["pattern"]
        g.duel=None
        g.boss_phase2_timer=0
        g._update_boss_phase2(.1,g.current_boss())
        assert g.hazard_zones or g.projectiles
        g.draw_gameplay(g.screen)
    ui=g.encyclopedia_ui
    ui.active_tab="BESTIARY"
    ui.bestiary_idx=0
    ui.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_PAGEDOWN),lambda p:p)
    assert ui.bestiary_idx==12
    for i,b in enumerate(encyclopedia_ui.BESTIARY_DEFS):
        assert b["id"] in ui.bestiary_icons_lg
        ui.bestiary_idx=i
        ui.draw(g.screen,g.menu_fonts,g.meta,mouse_pos=(0,0))
    print("OK: 24 fichas, 6 formas, selos e retomada, baús, 6 pragas, 2 elites, 2 eventos e 3 reações.")


def check_ultimate(game, pygame):
    from events_hazards import StealthMole
    from unittest.mock import patch
    from collections import defaultdict
    game.selected_mode = "CAMPAIGN"
    game.start_new_game()
    for dash in (False, True):
        game._load_stage(3, announce=False)
        game._start_campaign_wave(5, record=False)
        game.state = "PLAYING"
        game.stage_banner_timer = 0
        game.apply_player_skin("debug_stickman", persist=False, allow_locked=True)
        game.dash_cooldown = 0
        game.super_charge = game.super_max
        game.moles = [StealthMole(x, game.GROUND_Y) for x in (250, 620, 810)]
        game.moles[1].update(1)
        game.moles[2].update(1)
        game.moles[2].update(2.4)
        keys = defaultdict(bool, {pygame.K_e: True, pygame.K_LSHIFT: dash})
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            game.update_playing(1/60)
        assert not game.moles and game.super_charge < game.super_max
        assert (game.dash_cooldown > 0) == dash
        game.update_playing(1/60)
    print("OK: Ultimate com e sem dash na fase 4-3, nos três estados da toupeira.")


def check_balance(game):
    for mode in ("INFINITE", "DAILY", "CAMPAIGN"):
        game.selected_mode = mode
        game._init_run_state(show_story=False)
        game.state = "PLAYING"
        assert game.xp_to_next == (160 if mode == "CAMPAIGN" else 180)
        game.add_xp(game.xp_to_next)
        assert game.xp_level == 2
        assert game.xp_to_next == (293 if mode == "CAMPAIGN" else 343)
    for world, count in enumerate((18, 20, 23, 25, 28, 30)):
        game._start_campaign_stage(world, show_story=False)
        game._start_campaign_wave(5, record=False)
        assert game.wave_total_spawns == count
    game.quest.set_route(game, "zero")
    game._start_campaign_wave(5, record=False)
    assert game.wave_total_spawns == 24


def check_relics(g, pygame):
    from unittest.mock import patch
    from main import BossProjectile
    from upgrades import PlayerBuild, UPGRADE_DEFS, EVOLUTION_DEFS
    import herbarium as h
    import relics

    assert set(h.NOTES) == set(h.CARDS) | set(h.RELIC_BY_ID)
    for c in UPGRADE_DEFS:
        b = PlayerBuild()
        for lv in range(c["max_level"]):
            assert "→" in h.preview(c,b,5) and b.lv(c["id"]) == lv
            b.add(c["id"])
    for k,c in h.CARDS.items():
        assert len(h.wrap(g.font_body, " ".join(c["lines"]), 324)) <= 3
        assert len(h.wrap(g.font_small, h.NOTES[k][0], 315)) <= 3
        assert len(h.wrap(g.font_body, " ".join(h.NOTES[k]), 548)) <= 5
    g.selected_mode = "CAMPAIGN"
    g._init_run_state(show_story=False)
    g._start_campaign_stage(3,show_story=False)
    g.state = "PLAYING"
    g.entrance_time = None
    g.build.reset()
    def key(k):
        return pygame.event.Event(pygame.KEYDOWN,key=k)
    g._handle_playing_event(key(pygame.K_i))
    assert g.state == "INVENTORY"
    g.inventory.event(g,key(pygame.K_TAB))
    g.inventory.event(g,key(pygame.K_PAGEDOWN))
    assert g.inventory.index == 8
    g.inventory.draw(g)
    g.inventory.event(g,key(pygame.K_ESCAPE))
    assert g.state == "PLAYING"
    g._handle_playing_event(key(pygame.K_ESCAPE))
    g._handle_pause_event(key(pygame.K_i))
    g.inventory.event(g,key(pygame.K_i))
    assert g.state == "PAUSED"
    g._handle_pause_event(key(pygame.K_ESCAPE))
    g._open_upgrade_draft("Teste", "Relíquias")
    g.draft_choices = [h.CARDS[k] for k in ("firefly","bonus_heal","chime")]
    g._handle_draft_event(key(pygame.K_i))
    with patch.object(g.story_menu,"write") as write:
        g.checkpoint()
        saved = write.call_args.args[1]
    g.inventory.event(g,key(pygame.K_i))
    assert g.state == "UPGRADE_DRAFT" and g.draft_pressed is None
    g.continue_saved_game(saved)
    assert [c["id"] for c in g.draft_choices] == ["firefly","bonus_heal","chime"]
    g._select_upgrade(0)
    assert g.build.lv("firefly") == 1
    for e in relics.FUSIONS:
        for k in (e["primary"],e["partner"]):
            while g.build.lv(k)<2:
                assert not g.build.available_evolutions()
                assert g.build.add(k)
        assert g.build.available_evolutions()==[e]
        with patch("chest_ui.random.choices",return_value=[1]):
            rewards, sp = g.chest_ui.roll_rewards(g.build,g.meta)
        assert rewards[0]["id"] == e["id"]
        g.chest_ui.open(rewards,sp)
        g._apply_chest_rewards()
        assert g.build.has_evo(e["id"]) and e["id"] in g.meta["discovered_evolutions"]
        assert not g.build.can_pick_base(e["primary"])
    assert g.build.used_passive_slots() == 2
    g.continue_saved_game(g._run_data())
    b = g.build
    assert b.dash_charge==6 and b.cast_guard==1.2 and b.crystal_refund==.16
    assert b.has_evo("evo_beacon") and b.has_evo("evo_rain")
    g.apply_player_skin("debug_stickman", persist=False, allow_locked=True)
    g.dash_cooldown = g.super_charge = 0
    g._trigger_dash(1)
    assert g.super_charge >= 6 and g.dash_cooldown > 0
    g.super_charge = g.super_max
    g.player_shots.clear()
    g.invuln_timer = 0
    g._fire_super_attack()
    assert len(g.player_shots)==8 and g.dash_cooldown==0 and g.invuln_timer>=1.2
    x,y = g.player_x,g.player_y-45
    g.projectiles = [BossProjectile("seed",None,x+d,y,0,destructible=can,warning_time=warn)
                     for d,can,warn in [(115,True,0),(116,True,0),(30,False,0),(40,True,1)]]
    kept = g.projectiles[1:]
    g.dash_cooldown = 1
    g.super_charge = 0
    g._crystal_relics()
    assert g.projectiles == kept and g.dash_cooldown == .84 and g.super_charge>=2
    g.inventory = h.Inventory(g)
    g.inventory.tab = 1
    for i in range(len(g.inventory.items)):
        g.inventory.index = i
        g.inventory.draw(g)
    g.inventory = None
    ui = g.encyclopedia_ui
    ui.open()
    for i in range(len(EVOLUTION_DEFS)):
        ui.selected_idx = i
        ui.draw(g.screen,g.menu_fonts,g.meta,build=b,mouse_pos=(0,0))
    print("OK: 44 cartas, 10 receitas, inventário, baús, retomada e efeitos das duas fusões.")



def check_orchard(g, pygame):
    g.meta.update(campaign_clear=True,true_end=True,champion=True,orchard_clear=False)
    import orchard
    from meta_progression import load_meta_progress
    from story_menu import StoryMenu
    from chest_ui import ArenaChest

    def key(k):
        return pygame.event.Event(pygame.KEYDOWN,key=k)
    def scene(k):
        assert g.state=="STORY_CUTSCENE" and g.scene_key==k,(g.state,g.scene_key,k)
        for i in range(len(orchard_scenes[k])):
            g.scene_line=i
            g._show_line()
            g.story_elapsed=6
            g.draw_story_cutscene()
        g._finish_scene(True)
    def touch(x):
        g.player_x=x
        g.player_y=g._find_safe_floor_y(x)
        g.player_vx=g.player_vy=0
        g.invuln_timer=10
        g.update_playing(1/60)
    from orchard_story import SCENES as orchard_scenes
    menu=g.story_menu
    menu.open(g)
    last=menu.data.get("last")
    stars=dict(g.meta["phase_stars"])
    menu.event(g,key(pygame.K_9))
    assert menu.extra==2
    menu.draw(g)
    menu.event(g,key(pygame.K_RETURN))
    menu.draw(g)
    assert menu.intro and menu.intro.i==2
    menu.event(g,key(pygame.K_ESCAPE))
    assert menu.orchard==0
    menu.event(g,key(pygame.K_1))
    scene("orchard_intro")
    for w in range(1,6):
        assert g.campaign_wave==w and g.state=="PLAYING" and g.attempt is None
        n=orchard.phase(g)
        g.settings.update(audio_master=True,music_enabled=True)
        g._sync_campaign_music()
        assert g.track==("varal.ogg","canal.ogg","vidro.ogg")[n]
        g.auto_fire=False
        g.invuln_timer=30
        for _ in range(210):
            g.update_playing(1/60)
        g.draw_gameplay(g.screen)
        assert g.minions and all(hasattr(m,"orchard_kind") for m in g.minions)
        if w%2:
            assert g.quest.blocked
            touch(orchard.GATES[n][0])
            g.checkpoint()
            g.continue_saved_game(StoryMenu(g).data["orchard"])
            assert g.quest.nodes==1 and g.quest.blocked
            for x in orchard.GATES[n][1:]:
                touch(x)
            assert not g.quest.blocked
        else:
            touch((125,1795)[n])
            g.continue_saved_game(StoryMenu(g).data["orchard"])
            scene(orchard.SIDE[n])
            assert g.quest.passage
        g.minions.clear()
        g.projectiles.clear()
        g.wave_pending_spawns=0
        for _ in range(100):
            if g.state=="CHEST_ROULETTE":
                g._close_chest_roulette()
            if g.state!="PLAYING" or g.campaign_wave!=w:
                break
            g.update_playing(.02)
            if g.walkway:
                finish_walkway(g)
        if w in (2,4):
            scene(orchard.SCENES[n+1])
    assert g.run_chests_opened==3
    scene("orchard_pre")
    assert g.duel.kind=="orchard"
    g._sync_campaign_music()
    assert g.track=="orchard.ogg" and not g.music.failed
    for ratio in (1,.4,.2):
        g.boss_hp=round(g.boss_max_hp*ratio)
        g.invuln_timer=20
        for _ in range(3):
            g._boss_fire_pattern()
        for _ in range(100):
            g.update_playing(1/60)
        g.draw_gameplay(g.screen)
    g.checkpoint()
    hp=g.boss_hp
    g.continue_saved_game(StoryMenu(g).data["orchard"])
    assert g.boss_alive and g.boss_hp==hp
    g._damage_boss(9999,g.boss_x,g.boss_y,from_proc=True)
    for _ in range(80):
        if g.state!="PLAYING":
            break
        g.update_playing(.02)
    scene("orchard_end")
    scene("orchard_song")
    assert g.state=="VICTORY" and load_meta_progress()["orchard_clear"]
    assert len(g.run_prep_ui.get_layout(g.meta)["relic_cards"])==8
    g.run_prep_ui.draw(g.screen,g.menu_fonts,g.meta,mouse_pos=(0,0))
    g.draw_victory()
    assert g.meta["orchard_tapes"]==3 and g.meta["phase_stars"]==stars
    assert menu.data.get("last")==last and menu.data["orchard"]["complete"]
    g._handle_victory_event(key(pygame.K_RETURN))
    assert g.state=="STORY_MAP" and menu.orchard==2
    menu.event(g,key(pygame.K_e))
    assert load_meta_progress()["equipped_relic"]=="brass_key"
    menu.event(g,key(pygame.K_1))
    assert g.active_relic_id=="brass_key"
    g.has_shield=False
    g.super_charge=0
    g._open_chest_roulette(ArenaChest(450,450))
    g._close_chest_roulette()
    assert g.super_charge>=25 and g.has_shield
    print("OK: Pomar, três fases, passagens, fitas, baús, Sentinela, epílogo, Chave e progresso separado.")



def check(game, pygame, scenes):
    def skip():
        game._handle_story_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    game.selected_mode = "CAMPAIGN"
    game.player_name = "Ana"
    game.state = "MENU"
    def key(k):
        return pygame.event.Event(pygame.KEYDOWN, key=k)
    menu = game.menu_scene
    game.draw_menu()
    game._handle_menu_event(key(pygame.K_DOWN))
    game._handle_menu_event(key(pygame.K_RETURN))
    assert menu.page == "defender" and not game._menu_rects()["play"]
    game.draw_menu()
    game._handle_menu_event(key(pygame.K_ESCAPE))
    game._handle_menu_event(key(pygame.K_ESCAPE))
    assert menu.page == "extras" and game._menu_rects()["quit"]
    game.draw_menu()
    game._handle_menu_event(key(pygame.K_ESCAPE))
    game._handle_menu_event(key(pygame.K_RIGHT))
    assert game.selected_mode == "INFINITE"
    game.draw_menu()
    game._handle_menu_event(key(pygame.K_LEFT))
    assert game.selected_mode == "CAMPAIGN"
    game.start_new_game()
    assert game.state == "STORY_MAP"
    game.story_menu.draw(game)
    game.story_menu.select(game, 1)
    assert game.state == "STORY_MAP"
    game.story_menu.select(game, 0)
    assert game.scene_key == "prologue"
    from story_data import COMIC_BREAKS
    import match_hud
    for scene, indices in COMIC_BREAKS.items():
        for index in indices:
            assert scenes[scene][index][1]
    game.settings.update(audio_master=True, music_enabled=True, music_volume=70)
    game._sync_campaign_music(.5)
    quiet = pygame.mixer.music.get_volume()
    assert 0 < quiet < .16
    game.scene_line = 2
    game._show_line()
    game._sync_campaign_music(.06)
    assert pygame.mixer.music.get_busy() and pygame.mixer.music.get_volume() == 0
    game.dialogue_voice.update(.04, game.story_speed, game.settings)
    assert game.dialogue_voice.note == 1
    game.scene_line = 3
    game._show_line()
    game._sync_campaign_music(.09)
    assert 0 < pygame.mixer.music.get_volume() < quiet
    skip()
    skip()
    assert game.state == "PLAYING"
    game._sync_campaign_music(1)
    assert pygame.mixer.music.get_volume() > quiet
    from unittest.mock import patch
    with patch.object(game, "to_virtual_pos", side_effect=lambda pos: pos):
        game._handle_playing_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=match_hud.PAUSE.center))
    assert game.state == "PAUSED"
    game.draw_pause()
    game._handle_pause_event(key(pygame.K_ESCAPE))
    assert game.state == "PLAYING"

    # O fundo não altera o sorteio da partida e deve ficar estático sem animações.
    import random
    import biomes
    background = pygame.Surface((game.WORLD_W,game.WORLD_H))
    flags = game.settings.copy()
    game.settings.update(animations_enabled=False, particles_enabled=False)
    rng = random.getstate()
    fingerprints = set()
    for world in range(6):
        background.blit(game.stage_maps[world],(0,0))
        biomes.weather(game,background,world)
        first = pygame.image.tostring(background,"RGB")
        fingerprints.add(hash(first))
        game.ambient_life.t += 1
        background.blit(game.stage_maps[world],(0,0))
        biomes.weather(game,background,world)
        assert first==pygame.image.tostring(background,"RGB")
    assert len(fingerprints)==6 and rng==random.getstate()
    game.settings.update(flags)

    import enemy_life
    with patch("random.random",return_value=.98):
        for i,pool in enumerate(game.stage_enemies):
            for j,spec in enumerate(pool):
                m = game._spawn_stage_enemy(i,j,4)
                assert m.species==spec["id"] and m.species in enemy_life.EYES
                assert (m.wing_frame is not None)==(m.species in enemy_life.WINGS)
                before = pygame.image.tostring(m.sprite,"RGBA")
                m.age = .5
                m.hurt = .12
                enemy_life.pose(m,m.sprite)
                assert pygame.image.tostring(m.sprite,"RGBA")==before
        game.minions.clear()
        guard = game._spawn_stage_enemy(1,2,4,True,"guardião")
        flower = game._spawn_stage_enemy(1,2,4,True,"florido")
        ally = game._spawn_stage_enemy(2,1,4)
        ally.x,ally.y = 480,200
        guard.x,guard.y = 517,218
        ally.hp=ally.max_hp=100
        game._damage_minion(ally,20,480,200,from_proc=True)
        assert ally.hp==85
        guard.x=960
        game._damage_minion(ally,20,480,200,from_proc=True)
        assert ally.hp==65
        flower.hp=flower.max_hp//2
        half=flower.hp
        assert not enemy_life.grow(flower,.8)
        assert enemy_life.grow(flower,.81) and flower.hp==half+flower.max_hp//4
        flower.hp=1
        assert not enemy_life.grow(flower,5) and flower.hp==1
        ally.target_y=200
        ally.dive_cooldown=0
        ally.update(.02,1920,1,830,980)
        assert ally.telegraph_timer>0 and ally.dive_target==(830,936)
        game.draw_gameplay(game.screen)
        ally.update(.7,1920,1,1800,950)
        assert ally.diving
        for _ in range(160):
            ally.update(.02,1920,1,1800,950)
            if ally.dive_duration<=0:
                break
        assert abs(ally.x-830)<.01 and abs(ally.y-936)<.01
        game.settings["animations_enabled"]=True
        game._damage_minion(ally,100,830,936,from_proc=True)
        assert game.fallen and ally not in game.minions
        game.draw_gameplay(game.screen)
        enemy_life.update_fallen(game,.5)
        assert not game.fallen
        game.settings["animations_enabled"]=False
        game._damage_minion(flower,100,517,218,from_proc=True)
        assert not game.fallen
        game.minions.clear()
    game.settings.update(flags)
    random.setstate(rng)
    print("OK: 18 espécies aéreas, 4 pares de asas, Guardião, Florido, alvo fixo e derrotas.")
    from campaign_map import route_progress
    from dialogue_voice import VOICES
    from settings_ui import normalize_settings

    assert normalize_settings({"voice_enabled": False})["dialogue_blips"]
    assert not normalize_settings({"dialogue_blips": False})["dialogue_blips"]
    samples = set()
    for speaker in VOICES:
        voice = game.dialogue_voice
        voice.begin(speaker, "Teste")
        voice.update(.04, 40, {"audio_master": False})
        voice.update(.04, 40, {"dialogue_blips": False})
        assert voice.note == 0
        voice.update(.04, 40, {"sfx_volume": 50})
        assert voice.note == 1 and voice.sound.get_volume() == .5
        samples.add(voice.sound.get_raw())
        voice.stop()
    assert len(samples) == len(VOICES)
    assert {speaker for scene in scenes.values() for speaker,_ in scene} <= VOICES.keys()
    reactions = set()
    for punctuation in ("!", "?", "…", "♥"):
        voice.begin("DEFENSOR", punctuation + " (reação)")
        voice.update(.04,40,game.settings)
        voice.update(1,40,game.settings)
        assert voice.note == 1 and voice.channel
        reactions.add(voice.sound.get_raw())
        voice.stop()
    assert len(reactions)==4
    assert route_progress(1, 0) == 0 and route_progress(5, 1) == 1
    for wave in range(1, 5):
        assert route_progress(wave, 1) == route_progress(wave + 1, 0)

    game._open_upgrade_draft("Teste", "Teste")
    rect = game.draft_ui.get_card_rects(3)[0]
    game.to_virtual_pos = lambda pos: pos
    def mouse(event, pos=rect.center):
        game._handle_draft_event(pygame.event.Event(event,button=1,pos=pos))
    mouse(pygame.MOUSEBUTTONDOWN)
    mouse(pygame.MOUSEBUTTONUP)
    assert game.state=="UPGRADE_DRAFT"
    game.draft_ready = 0
    game.draft_wait_release = True
    mouse(pygame.MOUSEBUTTONDOWN)
    mouse(pygame.MOUSEBUTTONUP)
    assert game.state=="UPGRADE_DRAFT"
    mouse(pygame.MOUSEBUTTONDOWN)
    mouse(pygame.MOUSEBUTTONUP,(0,0))
    game.draft_ready = 0
    assert game.state=="UPGRADE_DRAFT"
    mouse(pygame.MOUSEBUTTONDOWN)
    mouse(pygame.MOUSEBUTTONUP)
    assert game.state=="PLAYING"
    del game.to_virtual_pos
    import dialogue_stage
    game.settings.update(audio_master=True, dialogue_blips=True, sfx_enabled=True, animations_enabled=True)
    game._scene("intro1")
    assert game.dialogue_voice.radio_channel is not None
    game._handle_story_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert game.dialogue_voice.radio_channel is None and game.scene_line == 0
    game._handle_story_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert game.scene_line == 1 and game.dialogue_voice.radio_channel is None
    previous = game.gamepad.map_ui_button(3,"STORY_CUTSCENE")
    assert previous == pygame.K_LEFT
    for _ in range(2):
        game._handle_story_event(pygame.event.Event(pygame.KEYDOWN,key=previous))
        assert game.scene_line == 0 and game.state == "STORY_CUTSCENE"
    game.settings.update(animations_enabled=False, sfx_enabled=False)
    game._scene("intro1")
    assert game.dialogue_voice.radio_channel is None
    assert game._visible_letters() == game.story_length
    game.draw_story_cutscene()
    game.settings.update(animations_enabled=True, sfx_enabled=True)
    assert dialogue_stage.partner("intro3",6) == "XERIFE MANDACARU"
    assert dialogue_stage.partner("post7",2) == "VÓ ZU"
    for key, scene in scenes.items():
        game._scene(key)
        for index in range(len(scene)):
            game.scene_line = index
            game._show_line()
            game.story_elapsed = 10
            long_name = scene[index][1].replace("{NOME}", "W"*16)
            lines = game._wrap_text(long_name,game.font_dialogue,880)
            assert len(lines)<=4 and all(game.font_dialogue.size(line)[0]<=880 for line in lines), (key,index)
            game.reaction_time = .3
            game.draw_story_cutscene()

    from player_sprites import PLAYER_SKINS
    import hero_motion
    assert set(hero_motion.MARKS)=={s["id"] for s in PLAYER_SKINS}
    game.settings.update(animations_enabled=True, particles_enabled=True)
    for skin in PLAYER_SKINS:
        game._load_stage(0, announce=False)
        game.apply_player_skin(skin["id"], persist=False, allow_locked=True)
        assert hero_motion.emblem(skin["id"]).get_bounding_rect().width>0
        for side in ("left","right"):
            pack=game.player_anims[side]
            boxes=game._get_player_hitboxes(pack["idle"][0])[1:]
            for pose in ("run","run_fire","rest","win","cast","land","apex","brake","collect"):
                frames=pack[pose] if isinstance(pack[pose],list) else [pack[pose]]
                for frame in frames:
                    assert frame.get_bounding_rect().height>0
                    assert game._get_player_hitboxes(frame)[1:]==boxes
        game.boss_bob_t = 1.2
        game.boss_recoil = .1
        assert game._get_boss_rect()[0].centery == int(game.boss_y)
        game.boss_hp = 78
        game.super_charge = game.super_max
        game._fire_super_attack()
        assert game.motion.cast>0
        game.motion.draw(game,game.world_surface)
        game._update_ult_effects(.36)
        assert game.super_charge < game.super_max, skin["id"]
        game.ult_effects.clear()

    game.apply_player_skin("classic", persist=False)
    game.motion=hero_motion.Motion()
    game.celebrate_timer=1.2
    game.pending_post="post1"
    game.stage_clear_timer=1.6
    game.hitstop_timer=0
    game.entrance_time=None
    first=game._get_current_player_sprite()
    game.update_playing(.2)
    assert game.motion.win>0 and game._get_current_player_sprite() is not first
    game.settings["animations_enabled"]=False
    assert game._get_current_player_sprite() is game.player_anims["right" if game.facing_right else "left"]["idle"][0]
    game.settings["animations_enabled"]=True
    print("OK: 12 skins, poses espelhadas, colisões, especiais e comemoração.")
    game.start_new_game()
    skip()
    skip()
    from garden_quest import MINI_WAVES
    from campaign_music import WORLDS
    game.settings.update(music_enabled=True, audio_master=True, music_volume=70)
    themes = set()

    def check_sequences():
        from boss_duel import Duel
        kind = game.current_boss()["id"]
        assert game.duel.kind==kind
        old_hp = game.boss_hp
        safe = pygame.Rect(-200,0,26,54)
        for phase,ratio in enumerate((1,.44,.22)):
            game.boss_hp = int(game.boss_max_hp*ratio)
            for cycle in range(2):
                duel = Duel(game,kind)
                duel.round = cycle
                duel.update(game,2,safe)
                assert duel.phase==phase and duel.state=="warn", (kind,phase,duel.state,game.quest.dash)
                for step in range(len(duel.pattern)):
                    assert duel.state=="warn" and duel.lead>=.85
                    assert duel.zones and duel.step==step
                    duel.draw(game.world_surface)
                    duel.hud(game.screen,game.font_hud,640,120)
                    rects = [r.copy() for r in duel.zones]
                    duel.update(game,duel.timer+.001,safe)
                    assert duel.state=="strike" and duel.zones==rects
                    duel.draw(game.world_surface)
                    duel.update(game,duel.timer+.001,safe)
                assert duel.exposed and not duel.zones
                duel.update(game,2,safe)
                assert duel.state=="wait"
        game.boss_hp = old_hp

    def check_theme():
        from campaign_cinema import DURATION
        assert game.entrance_time is None
        game._scene(game.scene_key)
        game.scene_line = len(scenes[game.scene_key])-1
        game._show_line()
        game.story_elapsed = .14
        game.draw_story_cutscene()
        game.story_elapsed = 100
        game._handle_story_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN))
        assert game.entrance_time == 0
        before = (game.boss_hp, game.boss_x, game.lives, game.super_charge, game.boss_attack_timer)
        game._handle_playing_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_e))
        for dt in (.18,.76,.98):
            game.update_playing(dt)
            game.draw_gameplay(game.screen)
        assert before == (game.boss_hp, game.boss_x, game.lives, game.super_charge, game.boss_attack_timer)
        if len(themes)%2:
            game._handle_playing_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_SPACE))
        else:
            game.update_playing(DURATION)
        assert game.entrance_time is None
        game._sync_campaign_music(.1)
        assert game.track == game.current_boss()["id"]+".ogg", game.track
        themes.add(game.track)
        check_sequences()
        base,extra = game.music.pair
        assert base.get_busy() and extra.get_busy() and extra.get_volume()==0
        original = base.get_sound()
        hp = game.boss_hp
        game.boss_hp=1
        game._sync_campaign_music(.25)
        assert 0 < extra.get_volume() < base.get_volume()
        game.draw_gameplay(game.screen)
        game._sync_campaign_music(.6)
        assert extra.get_volume() > base.get_volume()
        previous = game.scene_key, game.scene_line
        game.state = "STORY_CUTSCENE"
        game.scene_key, game.scene_line = "pre1", 2
        game._sync_campaign_music(.06)
        assert base.get_volume() == extra.get_volume() == 0
        assert base.get_busy() and extra.get_busy()
        game.scene_key, game.scene_line = previous
        game.state="PAUSED"
        game._sync_campaign_music()
        assert game.music.paused
        game.state="PLAYING"
        game.settings["audio_master"]=False
        game._sync_campaign_music()
        assert game.music.paused
        game.settings["audio_master"]=True
        game.boss_hp=hp
        game._sync_campaign_music(1)
        assert not game.music.paused and original is base.get_sound()
        assert extra.get_volume()==0

    def settle():
        for i in range(70):
            if i==12:
                game.draw_gameplay(game.screen)
            if game.state=="STORY_CUTSCENE":
                break
            game.update_playing(.02)
        assert game.state=="STORY_CUTSCENE", game.state
    for stage in range(7):
        if stage < 6:
            game.state = "PLAYING"
            game._start_campaign_stage(stage, show_story=False)
            game._sync_campaign_music()
            assert game.track==WORLDS[stage] and pygame.mixer.music.get_busy()
            game.transition_active = True
            game.transition_target_stage = stage
            game.transition_alpha = 240
            game.draw_gameplay(game.screen)
            game.transition_active = False
            game.transition_alpha = 0
            for wave in range(1, 6):
                assert game.campaign_wave == wave
                assert game.wave_progress == 0
                game._spawn_minion()
                game._update_phase_hazards(game.quest.battle.clock+.05)
                game.draw_hud(game.screen)
                import revolt
                altar_x = revolt.altar(game)
                for kind, number, x in game.quest.items[:]:
                    if altar_x is not None:
                        assert abs(x-altar_x)>=100, (stage,wave,kind,x,altar_x)
                    game.player_x = x
                    game.player_y = game._find_safe_floor_y(x)
                    game.quest.collect(game)
                    assert number in game.meta[kind]
                if game.quest.blocked:
                    assert game.quest.crates or game.quest.remaining > 0
                    game.quest.remaining = 0
                    for box in game.quest.crates[:]:
                        game.quest.break_crate(game,box)
                game.minions.clear()
                game.wave_pending_spawns = 0
                battle = game.quest.battle
                assert battle and game.hazard_zones[-1].kind==battle.hazard
                game.stage_clear_timer = .005
                if battle.blocked:
                    game.hitstop_timer = 0
                    game.update_playing(.016)
                    assert game.walkway is None
                    finish_battle_goal(game)
                game.hitstop_timer = 0
                game.update_playing(.016)
                finish_walkway(game)
                if wave == MINI_WAVES[stage]:
                    assert game.scene_key==f"mini{stage+1}", (game.scene_key,stage,wave,game.state)
                    skip()
                    check_theme()
                    for t in (.3, 1.9, 3.55, 5.7):
                        game.quest.clock=t
                        game.update_playing(.02)
                        game._boss_fire_pattern()
                        game.draw_gameplay(game.screen)
                    game.quest.guard = game.quest.hidden = False
                    game._damage_boss(9999, 800,500,from_proc=True)
                    if game.quest.pilot:
                        game._damage_boss(9999,800,500,from_proc=True)
                    settle()
                    assert game.scene_key==f"won{stage+1}"
                while game.state in ("STORY_CUTSCENE","STORY_MAP"):
                    if game.state=="STORY_MAP":
                        assert game.path_pending
                        game.story_menu.draw(game)
                        game.story_menu.visit(game)
                        finish_walkway(game)
                        assert not game.path_pending
                    else:
                        skip()
                    if game.walkway:
                        finish_walkway(game)
        else:
            assert game.scene_key == "pre7"
            skip()
        assert game.boss_alive
        check_theme()
        for ratio in (1, .45):
            game.boss_hp = int(game.boss_max_hp * ratio)
            for _ in range(6):
                game.boss_attack_timer = .12
                game.update_playing(.016)
                game.draw_gameplay(game.screen)
                game._boss_fire_pattern()
            if stage == 6 and ratio == 1:
                game.register.update(game, 2.51)
                game.draw_gameplay(game.screen)
                game.register.update(game, 2.5)
                assert game.register.buff
                game.save_current_game()
                game.continue_saved_game()
                assert game.register
        assert game.boss_phase2_announced
        game._on_boss_defeated()
        for tick in range(60):
            if game.state == "STORY_CUTSCENE":
                break
            game.update_playing(.02)
            if tick == 20:
                game.draw_gameplay(game.screen)
        assert game.scene_key == f"post{stage + 1}"
        skip()
        if stage < 5:
            if game.arena_chests:
                game._open_chest_roulette(game.arena_chests[0])
                game._close_chest_roulette()
            else:
                game.stage_clear_timer = .005
                game.update_playing(.016)
                assert game.state == "UPGRADE_DRAFT"
                game._select_upgrade(0)
            assert game.walkway.destination == "world"
            finish_walkway(game)
            assert game.scene_key==f"intro{stage+2}" and game.stage_index==stage+1
            skip()
        elif stage == 5:
            assert game.walkway.destination == "trapo"
            finish_walkway(game)

    assert game.scene_key == "fair"
    skip()
    assert game.scene_key == "signal"
    from continuations import available
    assert not available(game.meta,"zero")
    skip()
    assert available(game.meta,"zero") and not available(game.meta,"melon")
    assert game.state == "VICTORY"
    assert {"straw_farmer", "wizard", "cowboy", "winter_parka", "explorer", "royal_lord"} <= set(game.meta["unlocked_skins"])
    game.draw_victory()
    assert game.meta["campaign_clear"]
    assert len(game.meta["pages"])==6 and len(game.meta["proofs"])==18
    game.open_encyclopedia("VICTORY","DIARY")
    game.encyclopedia_ui.draw(game.screen,game.menu_fonts,game.meta)
    game.start_challenge("zero")
    assert game.track==WORLDS[6]
    skip()
    for wave in range(1,6):
        game.draw_gameplay(game.screen)
        game.minions.clear()
        game.wave_pending_spawns = 0
        finish_battle_goal(game)
        game.stage_clear_timer = .005
        game.update_playing(.016)
        finish_walkway(game)
        if game.state=="STORY_CUTSCENE":
            skip()
    assert game.quest.fight=="zero"
    print("OK: perigos e objetivos nas 35 ondas da História, com saída condicionada ao objetivo.")
    check_theme()
    game._damage_boss(9999, 900,400,from_proc=True)
    assert game.quest.comfort and game.boss_hp==1
    game.duel.update(game,3,pygame.Rect(0,0,1,1))
    assert not game.duel.zones
    game._sync_campaign_music()
    assert game.track==WORLDS[6] and not game.music.pair
    game.draw_gameplay(game.screen)
    game.player_x = game.boss_x
    game.player_y = game._find_safe_floor_y(game.player_x)
    game.player_vx = 0
    game.on_ground = True
    for _ in range(120):
        game.update_playing(.05)
        if game.pending_post:
            break
    settle()
    skip()
    skip()
    assert game.meta["true_end"]
    assert available(game.meta,"melon") and not available(game.meta,"orchard")
    import phase_stars as stars
    from meta_progression import load_meta_progress, normalize_meta_progress
    assert all(stars.mask(game,i)&stars.CLEAR for i in range(21)), game.meta["phase_stars"]
    assert load_meta_progress()["phase_stars"]==game.meta["phase_stars"]
    assert set(game.story_menu.data["zero_starts"])=={"0","1","2"}
    before_melon = stars.total(game)
    game.start_challenge("melon")
    skip()
    check_theme()
    game._damage_boss(9999,900,400,from_proc=True)
    assert len(game.minions)==3
    game.duel.update(game,2,pygame.Rect(0,0,1,1))
    assert game.duel.phase==1 and game.duel.state=="warn"
    game._sync_campaign_music(1)
    assert game.track=="melon.ogg" and game.music.fury==1
    assert len(themes)==15 and not game.music.failed
    game.update_playing(.02)
    game.draw_gameplay(game.screen)
    for m in game.minions[:]:
        game._damage_minion(m,9999,m.x,m.y,from_proc=True)
    settle()
    skip()
    assert game.meta["champion"] and stars.total(game)==before_melon
    assert available(game.meta,"orchard") and not available(game.meta,"well")
    game.settings["animations_enabled"]=False
    game.start_challenge("melon")
    game._finish_scene()
    assert game.entrance_time is None
    game.settings["animations_enabled"]=True
    from story_menu import StoryMenu
    game.story_menu=StoryMenu(game)
    assert game.story_menu.limit(game)==17
    game.story_menu.open(game)
    game.story_menu.draw(game)
    from trail_events import offer
    menu = game.story_menu
    game.settings.update(audio_master=True,music_enabled=True,music_volume=40)
    game._sync_campaign_music()
    assert game.track=="trilhas.wav" and pygame.mixer.music.get_busy()
    game.settings["music_enabled"]=False
    game._sync_campaign_music()
    assert not pygame.mixer.music.get_busy()
    game.settings["music_enabled"]=True
    def visit_single_legacy_site(fork,choice):
        # Retomadas antigas podem já estar dentro de um único ponto da rota.
        game.path_pending = False
        game.map_event = None
        menu.fork = None
        game._enter_walkway("site",site=(fork,choice))
        game.continue_saved_game(StoryMenu(game).data["last"])

    for idx in (1,2):
        for choice in range(3):
            menu.select(game,idx,replay=False)
            game.score=800
            game.lives=2
            game.super_charge=0
            game.has_shield=False
            # Retoma a prévia salva por versões anteriores e visita pela tecla.
            game.map_event=choice
            game.checkpoint()
            expected = offer(game,menu.fork,choice)
            game.continue_saved_game(StoryMenu(game).data["last"])
            assert game.map_event==choice and expected==offer(game,menu.fork,choice)
            menu.draw(game)
            count = game.wave_elites_pending
            visit_single_legacy_site(idx,choice)
            assert game.walkway.site == (idx,choice)
            if idx==1 and choice==0:
                game.continue_saved_game(StoryMenu(game).data["last"])
                game._place_walker(game.walkway.site_x)
                assert game.walkway.interact(game)
                game.continue_saved_game(StoryMenu(game).data["last"])
                assert game.walkway.resolved and not game.walkway.interact(game)
            finish_walkway(game, int(idx==2 and choice==2))
            assert not game.path_pending and game.map_event is None
            if idx==1 and choice==0:
                assert game.has_shield and game.lives==3
            if idx==1 and choice==2:
                assert game.trail=="wild" and game.wave_elites_pending==count
            if idx==2:
                assert game.score==(300 if choice==0 else 800)
                assert game.lives==(1 if choice==2 else 2)
                if choice==1:
                    assert game.super_charge==game.super_max
            game._sync_campaign_music()
            assert game.track=="bom_broto.wav" and pygame.mixer.music.get_busy()
    menu.select(game,2,replay=False)
    game.score=0
    visit_single_legacy_site(2,0)
    game._place_walker(game.walkway.site_x)
    assert not game.walkway.interact(game,0)
    finish_walkway(game,1)
    menu.select(game,2,replay=False)
    menu.event(game,pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE))
    assert menu.fork is None and game.path_pending
    game.continue_saved_game(StoryMenu(game).data["last"])
    game.settings["animations_enabled"]=False
    game.lives=1
    visit_single_legacy_site(2,2)
    game._place_walker(game.walkway.site_x)
    assert not game.walkway.interact(game,1)
    finish_walkway(game)
    assert game.has_shield and not game.path_pending
    game.settings["animations_enabled"]=True
    game.story_menu.select(game,10,replay=False)
    assert game.stage_index==3 and game.campaign_wave==3
    assert game.path_pending
    game.story_menu.visit(game)
    finish_walkway(game)
    while game.state=="STORY_CUTSCENE":
        skip()
    game.state="PAUSED"
    game._go_to_menu()
    assert StoryMenu(game).data["last"]["stage_index"]==3
    # Registro independente da conclusão, objetivo e vida. Sem repetir pagamentos.
    menu.open(game)
    menu.event(game,pygame.event.Event(pygame.KEYDOWN,key=pygame.K_r))
    assert menu.book
    for world in range(7):
        menu.page = world
        menu.draw(game)
    menu.row=1
    menu.play_row(game)
    assert game.quest.route=="zero" and game.attempt.idx==19 and game.attempt.eligible
    game.state="GAME_OVER"
    game.start_new_game()
    assert game.campaign_wave==3 and game.attempt.idx==19
    menu.data["zero_starts"].pop("2")
    menu.row=2
    menu.play_row(game)
    assert game.campaign_wave==5 and game.quest.route=="zero" and game.attempt.idx==20
    game.meta["phase_stars"]={}
    menu.select(game,0)
    assert game.attempt.idx==0 and game.attempt.eligible
    game.has_shield=True
    game.invuln_timer=0
    game._apply_player_hit()
    assert game.attempt.clean
    game.invuln_timer=0
    game._apply_player_hit()
    assert not game.attempt.clean
    game.attempt.count("air")
    game._start_campaign_wave(2,record=False)
    game.continue_saved_game(game._run_data())
    assert game.attempt.value==1 and not game.attempt.clean
    game.attempt.count("air")
    balance=game.meta["spoils"]
    game.attempt.finish(game)
    assert stars.mask(game,0)==3 and game.meta["spoils"]==balance+16
    menu.select(game,0)
    assert game.attempt.clean and not game.attempt.value
    game.attempt.finish(game)
    assert stars.mask(game,0)==7 and game.meta["spoils"]==balance+36
    menu.select(game,0)
    game.attempt.count("air",2)
    game.attempt.finish(game)
    assert game.meta["spoils"]==balance+36 and stars.total(game)==3
    menu.select(game,2,replay=False)
    assert not menu.secret_open(game) and game.path_pending
    game.meta["phase_stars"]["1"]=5
    assert stars.secret(game,0)
    count=game.wave_elites_pending
    menu.visit(game,secret=True)
    assert game.walkway.sites[-1]==(2,3) and len(game.walkway.sites)==5
    game.continue_saved_game(StoryMenu(game).data["last"])
    game.draw_gameplay(game.screen)
    finish_walkway(game,1)
    assert game.trail=="trial" and game.wave_elites_pending==count+2
    game.continue_saved_game(StoryMenu(game).data["last"])
    assert game.trail=="trial" and game.wave_elites_pending==count+2
    legacy=game._run_data()
    legacy.pop("attempt")
    game.continue_saved_game(legacy)
    assert not game.attempt.eligible
    menu.open(game)
    for i in range(21):
        menu.page,menu.row=divmod(i,3)
        menu.play_row(game)
        assert game.attempt.idx==i and game.attempt.eligible
        game.attempt.count(game.attempt.metric,game.attempt.target)
        game.attempt.finish(game)
        assert stars.mask(game,i)==7
    assert stars.total(game)==63 and len(load_meta_progress()["phase_stars"])==21
    assert game.gamepad.map_ui_button(2,"STORY_MAP")==pygame.K_r
    assert game.gamepad.map_ui_button(3,"STORY_MAP")==pygame.K_c
    assert game.gamepad.map_ui_button(9,"STORY_MAP")==pygame.K_t
    game.meta = normalize_meta_progress({"spoils":98})
    stars.migrate(game,{"furthest":5})
    assert stars.total(game)==5 and game.meta["spoils"]==98
    for mode in ("ARCADE", "INFINITE", "DAILY"):
        game.selected_mode = mode
        game.start_new_game()
        assert game.register is None and game.state == "PLAYING" and game.duel is None
        game.update_playing(.016)
        game.draw_gameplay(game.screen)
        assert game.track=="gameMusic.mp3"
    # Isola a colisão do especial com a física real do personagem e dos fardos.
    game.apply_player_skin("classic",persist=False)
    game.settings["animations_enabled"]=False
    game.settings["screen_shake"]=False
    game.selected_mode="CAMPAIGN"
    for idx in (0,1,4):
        for dodge in (False,True):
            for x in (64,960,1860):
                game._init_run_state(show_story=False)
                game._start_campaign_stage(idx,show_story=False)
                game._load_stage(idx,announce=False)
                game.state="PLAYING"
                game.stage_banner_timer=0
                game.player_x=x
                game.player_y=game._find_safe_floor_y(x)
                game.invuln_timer=0
                game.lives=5
                game.has_shield=False
                game.boss_attack_timer=99
                game.boss_add_timer=99
                game.event_mgr.reset()
                game.duel.timer=.15
                moved=False
                for i in range(145):
                    d=game.duel
                    if dodge and d.state=="warn" and d.timer<=.35 and not moved:
                        if d.jump:
                            game._trigger_jump()
                        else:
                            game._trigger_dash(1 if x<1500 else -1)
                        moved=True
                    game.update_playing(1/60)
                    if d.exposed:
                        break
                assert game.lives==(5 if dodge else 4)
                assert d.exposed
                hp=game.boss_hp
                game._damage_boss(10,game.boss_x,game.boss_y,from_proc=True)
                assert game.boss_hp==hp-16
    print(f"OK: estrelas em 21 fases, prêmios, rotas, migração, 18 testes de esquiva, {len(scenes)} cenas, {len(samples)} vozes, 90 sequências de combate, 15 temas de batalha, 7 mundos, 12 especiais, 30 ondas simuladas, 6 mini-chefes, 7 chefes, 2 desafios, mapa, save e cartas.")


def check_training(g,pg,snap=lambda tag:None):
    from copy import deepcopy
    from ground_enemies import HazardZone
    from meta_progression import load_meta_progress,normalize_meta_progress
    from replay_systems import forecast
    from k7_training import LESSONS,Training
    assert normalize_meta_progress({})["last_danger"]=={}
    assert normalize_meta_progress({"last_danger":{"kind":[]}})["last_danger"]=={}
    def key(k):
        return pg.event.Event(pg.KEYDOWN,key=k,mod=0,unicode="")
    def battle():
        g.selected_mode="CAMPAIGN"
        g._init_run_state(show_story=False)
        g._start_campaign_stage(0,show_story=False)
        g.state="PLAYING"
        g.entrance_time=None
        g.stage_banner_timer=g.invuln_timer=g.hitstop_timer=0
        g.has_shield=False
        g.lives=1
        g.player_x=960
        g.player_y=g._find_safe_floor_y(960)
        g.minion_spawn_timer=99
        g.hazard_zones=[HazardZone("root_spike",960,g.player_y,132,116,.63,.73)]
    battle()
    for _ in range(60):
        g.update_playing(1/60)
        if g.state=="GAME_OVER":
            break
    assert g.state=="GAME_OVER",g.state
    g.draw_gameover()
    snap("derrota")
    g._handle_gameover_event(key(pg.K_k))
    assert g.after_training and g.state=="GAME_OVER"
    g._handle_gameover_event(key(pg.K_ESCAPE))
    assert not g.after_training and g.state=="GAME_OVER"
    danger=load_meta_progress()["last_danger"]
    assert danger["kind"]=="root_spike" and danger["width"]==132 and danger["lead"]==.73
    m=g.story_menu
    m.open(g)
    before=deepcopy((g.meta,m.data))
    m.update(g,1)
    m.draw(g)
    snap("mapa")
    m.event(g,key(pg.K_l))
    assert m.letter
    m.draw(g)
    snap("carta")
    m.event(g,key(pg.K_ESCAPE))
    assert not m.letter and g.state=="STORY_MAP"
    for i in range(6):
        m.world=i
        m.focus=i*3
        m.draw(g)
        snap("atlas"+str(i))
        m.focus+=1
        m.draw(g)
        import zu_letters
        zu_letters.draw(g,i)
    m.world=m.focus=0
    from unittest.mock import patch
    with patch.object(m,"limit",return_value=17):
        for i in range(6):
            m.world=i
            m.focus=i*3+1
            m.event(g,key(pg.K_l))
            assert m.letter
            m.event(g,key(pg.K_ESCAPE))
            m.draw(g)
            snap("trilha"+str(i))
    m.world=m.focus=0
    m.event(g,key(pg.K_k))
    sim=m.village.practice
    assert sim.data==danger
    for j in range(3):
        m.event(g,key(pg.K_RETURN))
        for i in range(100):
            if i==20:
                m.draw(g)
                snap("treino")
            if i==24:
                m.event(g,key(pg.K_LSHIFT))
            m.update(g,1/60)
        assert sim.results==[True]*(j+1)
    m.draw(g)
    snap("memoria")
    assert (g.meta,m.data)==before
    m.event(g,key(pg.K_ESCAPE))
    m.event(g,key(pg.K_k))
    assert m.village.practice
    for kind in LESSONS:
        trial=Training(g)
        trial.choose(trial.keys.index(kind))
        trial.start()
        for i in range(150):
            trial.update(g,1/60)
            if i in (4,55):
                trial.draw(g)
        assert trial.results==[False],kind
    battle()
    for i in range(100):
        if i==24:
            g._trigger_dash(1)
        g.update_playing(1/60)
    assert g.lives==1 and not g.hazard_zones
    ui=g.encyclopedia_ui
    ui.open("BESTIARY")
    from encyclopedia_ui import BESTIARY_DEFS
    ui.handle_event(key(pg.K_f),lambda v:v)
    for n in (0,7,23,24):
        subset=dict(g.meta,bestiary_kills={b["id"]:1 for b in BESTIARY_DEFS[:n]})
        ui.draw(g.screen,g.menu_fonts,subset,mouse_pos=(0,0))
        assert len(ui.visible_entries)==24-n
        ui.handle_event(key(pg.K_PAGEDOWN),lambda v:v)
        ui.draw(g.screen,g.menu_fonts,subset,mouse_pos=(0,0))
        if n==7:
            snap("guia")
    ui.handle_event(key(pg.K_f),lambda v:v)
    g.selected_mode="INFINITE"
    g.meta["plague_levels"]={}
    for rid in ("none","glass_scythe","alchemist_pouch"):
        g.meta["equipped_relic"]=rid
        g._init_run_state(show_story=False)
        g._fire_player_shot()
        actual=(g.max_lives,g.player_shots[0].damage,round(g.shoot_cooldown*1000))
        assert forecast(g.meta,g.player_skin_id,rid)==actual,(actual,rid)
    g.meta["equipped_relic"]="none"
    g.screen.fill((18,16,26))
    g.run_prep_ui.draw(g.screen,g.menu_fonts,g.meta,mouse_pos=g.run_prep_ui.get_layout(g.meta)["relic_cards"][4]["rect"].center,skin=g.player_skin_id)
    snap("preparo")
    print("OK: derrota, treino do K-7, 3 esquivas e repetição em batalha, 8 perigos, filtro e atributos de 3 builds.")


def check_refined(g,pg,snap=lambda tag:None):
    from collections import defaultdict
    from unittest.mock import patch
    from ground_enemies import HazardZone
    import random

    def setup():
        random.seed(454)
        g.selected_mode="CAMPAIGN"
        g._init_run_state(show_story=False)
        g.apply_player_skin("classic",persist=False,allow_locked=True)
        g._start_campaign_stage(2,show_story=False)
        g._start_campaign_wave(5,False)
        g.state="PLAYING"
        g.entrance_time=None
        g.stage_banner_timer=g.hitstop_timer=g.dash_cooldown=g.invuln_timer=0
        g.event_mgr.reset()
        g.minion_spawn_timer=99
        g.auto_fire=False
        g.wave_elites_pending=0
        g.player_x=960
        g.platforms=[]
        g.on_ground=True
        g.player_y=g.GROUND_Y
        keys.clear()

    def press(key):
        g._handle_playing_event(pg.event.Event(pg.KEYDOWN,key=key,mod=0,unicode=""))

    keys=defaultdict(bool)
    with patch.object(pg.key,"get_pressed",return_value=keys):
        for fps in (30,60,120):
            setup()
            keys[pg.K_LSHIFT]=True
            g.update_playing(1/fps)
            keys.clear()
            for _ in range(fps//2):
                g.update_playing(1/fps)
            assert abs(g.player_x-1197.6)<.01,(fps,g.player_x)
        for delay in (0,4):
            setup()
            press(pg.K_LSHIFT)
            for frame in range(18):
                if frame==delay:
                    press(pg.K_SPACE)
                g.update_playing(1/60)
            assert g.player_vy<0 and not g.on_ground and g.jumps_left==0
        setup()
        g.on_ground=False
        g.player_y-=4
        g.jumps_left=0
        g.player_vy=220
        press(pg.K_SPACE)
        for _ in range(5):
            g.update_playing(1/60)
        assert g.player_vy < 0 and not g.jump_buffer
        setup()
        g.dash_cooldown=.08
        press(pg.K_x)
        for _ in range(6):
            g.update_playing(1/60)
        assert g.dash_timer>0
        setup()
        g.hazard_zones=[HazardZone("acid",1010,g.GROUND_Y,115,80,.6,.2)]
        g._trigger_dash(1)
        for _ in range(9):
            g.update_playing(1/60)
        assert not g.counter_timer
        g.hazard_zones=[HazardZone("acid",g.player_x,g.GROUND_Y,120,80)]
        g.update_playing(1/60)
        assert not g.counter_timer
        setup()
        g.hazard_zones=[HazardZone("root_spike",1020,g.GROUND_Y,122,116) for _ in range(2)]
        lives=g.lives
        g._trigger_dash(1)
        cd=g.dash_cooldown
        for _ in range(5):
            g.update_playing(1/60)
        assert g.lives==lives and g.counter_timer>0 and abs(g.dash_cooldown-(cd-.30-5/60))<.001
        g.draw_gameplay(g.screen)
        snap("esquiva")
        g.shoot_cooldown=0
        g._fire_player_shot()
        counter=g.player_shots[-1]
        g.shoot_cooldown=0
        g._fire_player_shot()
        normal=g.player_shots[-1]
        assert counter.damage>normal.damage and counter.pierce_left==normal.pierce_left+1
        setup()
        with patch("random.random",return_value=.2):
            enemies=[g._spawn_stage_enemy(2,wave_num=5) for _ in range(3)]
        for m,x in zip(enemies,(880,1300,1320)):
            m.x,m.y=x,g.GROUND_Y-46
        m=enemies[0]
        assert m.archetype=="armored_beetle"
        with patch("random.random",return_value=.9):
            for step,dmg in enumerate((4,5,6,8)):
                g.quest.battle.step=step
                hp=m.hp
                g._damage_minion(m,10,m.x,m.y)
                assert hp-m.hp==dmg,(step,hp-m.hp)
        g.build.add("vine_whip")
        g.build.add("spore_cloud")
        g.facing_right=True
        g.whip_timer=g.spore_timer=0
        g._update_new_attacks(1/60,pg.Rect(0,0,0,0))
        assert g.whip_slashes[0].direction==-1 and 1298 < g.spore_clouds[0].x < 1322, (g.whip_slashes[0].direction,g.spore_clouds[0].x)
    print("OK: dash 30/60/120 FPS, pulo, fila, esquiva perfeita, contra-ataque, blindagem, cipó e esporos.")


def check_living(g,pg,snap=lambda tag:None):
    import living_garden as garden
    import wind_records as records
    from meta_progression import load_meta_progress,normalize_meta_progress
    from main import PlayerShot
    from unittest.mock import patch
    import random

    assert normalize_meta_progress({})["wind_records"]==[]
    assert normalize_meta_progress({"wind_records":[4,4,None,-1,False,8,2]})["wind_records"]==[2,4]
    g.selected_mode="CAMPAIGN"
    g._init_run_state(show_story=False)
    g.meta=normalize_meta_progress({})
    g.meta["campaign_clear"]=False
    g.settings.update(animations_enabled=True,particles_enabled=True,music_enabled=True,audio_master=True)
    menu=g.story_menu
    menu.data={"starts":{},"last":None}
    menu.open(g)
    def key(k):
        menu.event(g,pg.event.Event(pg.KEYDOWN,key=k,mod=0,unicode=""))
    key(pg.K_l)
    key(pg.K_TAB)
    assert menu.letter and menu.tape
    menu.draw(g)
    key(pg.K_ESCAPE)
    for stage in range(6):
        g._start_campaign_stage(stage,show_story=False)
        g._start_campaign_wave(3,False)
        g.state="PLAYING"
        g.auto_fire=False
        g.entrance_time=None
        g.stage_banner_timer=g.hitstop_timer=g.wind_time=0
        g.event_mgr.reset()
        g.minion_spawn_timer=99
        g.ambient_life.t=7.45 if stage==0 else 5.45
        menu.data["last"]=None
        menu.data["furthest"]=stage*3
        assert garden.growth(g,stage)==0,(stage,menu.limit(g),g.meta["campaign_clear"])
        g.draw_gameplay(g.screen)
        snap("antes"+str(stage))
        menu.data["last"]=None
        menu.data["furthest"]=stage*3+3
        assert garden.growth(g,stage)==3
        saved=random.getstate()
        garden.paint(g,g.arena_surface,stage,0)
        assert random.getstate()==saved
        g.draw_gameplay(g.screen)
        snap("flor"+str(stage))
        box=records.bell(g)
        assert box
        shot=PlayerShot(*box.center,vy=-4)
        g.player_shots.append(shot)
        g.update_playing(1/60)
        assert shot in g.player_shots and not records.bell(g) and g.wind_time>0
        assert load_meta_progress()["wind_records"]==list(range(stage+1))
        g.draw_gameplay(g.screen)
        snap("sino"+str(stage))
        g._sync_campaign_music(.1)
        assert not g.music.pair
        with patch.object(pg.mixer.music,"get_pos",return_value=0):
            g.music.last_tick=-1
            g.combo_fever_active=True
            g._sync_campaign_music(1.)
            assert g.music.pressure>.9 and pg.mixer.Channel(1).get_sound()
        g.combo_fever_active=False
        g._sync_campaign_music(4.)
        assert g.music.pressure<.1
        g.music.pause()
        assert not pg.mixer.Channel(1).get_busy()
        g.settings.update(animations_enabled=False,particles_enabled=False)
        g.draw_gameplay(g.screen)
        g.settings.update(animations_enabled=True,particles_enabled=True)
        menu.open(g)
        menu.world=stage
        menu.focus=stage*3
        key(pg.K_l)
        key(pg.K_TAB)
        assert menu.letter and menu.tape
        menu.draw(g)
        snap("arquivo"+str(stage))
        key(pg.K_TAB)
        assert not menu.tape
        key(pg.K_ESCAPE)
    g.meta=load_meta_progress()
    g._start_campaign_stage(0,show_story=False)
    assert not records.bell(g)
    print("OK: seis sinos e fitas, perfil legado, retomada, floração, clima reduzido e percussão adaptativa.")


def check_descent(g,pg,snap=lambda tag:None):
    from collections import defaultdict
    from copy import deepcopy
    from unittest.mock import patch
    import side_b
    from meta_progression import normalize_meta_progress,load_meta_progress
    assert normalize_meta_progress({})["side_b"]==0
    for bad in (-1,4,True,"2"):
        assert normalize_meta_progress({"side_b":bad})["side_b"]==0
    menu=g.story_menu
    menu.open(g)
    saved=deepcopy(menu.data)
    def press(k):
        menu.event(g,pg.event.Event(pg.KEYDOWN,key=k,unicode="",mod=0))
    def picture(name):
        menu.draw(g)
        snap(name)
    g.meta["side_b"]=0
    g.meta["wind_records"]=list(range(5))
    press(pg.K_v)
    v=menu.village
    press(pg.K_p)
    assert not v.expedition
    g.meta["wind_records"].append(5)
    press(pg.K_p)
    assert not v.expedition
    g.meta.update(campaign_clear=True,true_end=True,champion=True,orchard_clear=True)
    picture("poco")
    press(pg.K_p)
    e=v.expedition
    picture("galerias")
    press(pg.K_RIGHT)
    assert e.index==0
    keys=defaultdict(bool)
    def tick(move=0):
        keys[pg.K_d]=move>0
        keys[pg.K_a]=move<0
        menu.update(g,1/60)
    with patch.object(pg.key,"get_pressed",return_value=keys):
        press(pg.K_RETURN)
        for stage in range(3):
            assert e.state=="scene" and e.index==stage
            picture("fala"+str(stage))
            press(pg.K_RETURN)
            press(pg.K_ESCAPE)
            assert e.state=="paused"
            press(pg.K_RETURN)
            press(pg.K_LSHIFT)
            press(pg.K_SPACE)
            for _ in range(65):
                tick()
            for j,(x,y) in enumerate(side_b.ROOMS[stage]):
                targets=[(x-209,492),(x,y)] if y==368 else [(x,y)]
                for tx,ty in targets:
                    for _ in range(220):
                        if e.state!="explore":
                            break
                        if abs(tx-e.x)<15 and e.grounded and e.y==ty:
                            break
                        if e.grounded and e.y>ty and abs(tx-e.x)<205:
                            press(pg.K_SPACE)
                        tick(1 if tx-e.x>10 else -1 if tx-e.x<-10 else 0)
                    assert e.state=="explore" and e.y==ty,(stage,j,tx,ty,e.x,e.y,e.state)
                while e.echo_cd>0 and e.state=="explore":
                    tick()
                press(pg.K_f)
                assert j in e.lit,(stage,j,e.x,e.y,e.hp)
                for _ in range(12):
                    tick()
                if j==1:
                    picture("caverna"+str(stage))
                for _ in range(39):
                    tick()
            for _ in range(210):
                if e.state!="explore":
                    break
                tick(1)
            if stage==2:
                assert e.state=="boss",e.state
                for _ in range(1300):
                    tick()
                    if e.state=="lost":
                        break
                assert e.state=="lost"
                press(pg.K_RETURN)
                assert e.state=="boss" and e.boss_hp==36
                seen=set()
                for _ in range(1800):
                    if e.state!="boss":
                        break
                    if e.form not in seen:
                        seen.add(e.form)
                        picture("guardiao"+str(e.form))
                        g._sync_campaign_music(.8)
                        assert g.music.pair
                    if not e.exposed and not e.echo_cd:
                        press(pg.K_c)
                    move=0
                    if e.zones and .06<e.warning<.17 and not e.cool:
                        move=1 if e.x<640 else -1
                        press(pg.K_r)
                    tick(move)
                assert seen=={0,1,2} and e.state=="scene",(seen,e.state,e.hp,e.boss_hp)
                press(pg.K_RETURN)
                picture("ultima")
                press(pg.K_RETURN)
            assert e.state=="won" and load_meta_progress()["side_b"]==stage+1
            assert menu.data==saved
            picture("reliquia"+str(stage))
            if stage==0:
                press(pg.K_ESCAPE)
                press(pg.K_p)
                e=v.expedition
                assert e.index==1
            press(pg.K_RETURN)
    assert not v.expedition and v.home.mode=="scene"
    assert [row[1] for row in g.meta["boss_history"][-3:]]==[0,1,2]
    print("Zelador (forma, ms, vidas, ataques):",g.meta["boss_history"][-3:])
    press(pg.K_ESCAPE)
    assert "arrival" in load_meta_progress()["home"]
    press(pg.K_p)
    press(pg.K_LEFT)
    assert v.expedition.index==2
    print("OK: poço, seis sinos, três galerias por comandos, relíquias, derrota e retomada, três formas e epílogo.")


def check_acting(g,pg):
    import dialogue_stage as stage
    from island_stories import Intro
    g._init_run_state(show_story=False)
    g.settings["animations_enabled"]=True
    def frame(key,i,t):
        g.scene_key=key
        g.scene_line=i
        g._show_line()
        g.story_elapsed=g.reaction_time=t
        g.draw_story_cutscene()
        if g.dialogue_face is not None:
            return pg.image.tostring(g.dialogue_face,"RGBA")

    for key,i in (("pre1",2),("true_end",4),("orchard_loft",2)):
        first=frame(key,i,.04)
        assert first and first!=frame(key,i,.44)
        assert first==frame(key,i,.04)
    assert stage.shot(g)[1]>1
    assert frame("true_end",4,.2)!=frame("true_end",4,.72)
    assert frame("prologue",1,.14)!=frame("prologue",1,.3)
    assert frame("signal",2,.04)!=frame("signal",2,.45)
    assert frame("pre3",1,.1)!=frame("pre3",1,.6)
    g.settings["animations_enabled"]=False
    for key,i in (("pre1",2),("true_end",4),("zero_end",5)):
        assert frame(key,i,0)==frame(key,i,3)
    for i in range(8):
        intro=Intro(g,i,False)
        for line in range(3):
            intro.line=line
            intro.speak(g)
            intro.update(g,.21)
            intro.draw(g)
            g.dialogue_voice.stop()
    g.settings["animations_enabled"]=True
    print("OK: expressões, releitura, modo estático e 24 falas das ilhas.")


if __name__ == "__main__":
    os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    root = Path(__file__).resolve().parent
    original = Path.cwd()
    # main usa o diretório do próprio arquivo para o progresso e o placar.
    with tempfile.TemporaryDirectory() as folder:
        for source in root.glob("*.py"):
            shutil.copy(source, folder)
        shutil.copytree(root / "recursos", Path(folder) / "recursos")
        sys.path.insert(0, folder)
        import pygame
        try:
            import main
            pygame.mouse.set_cursor = lambda *args: None
            game = main.AtaqueAHortaGame()
            check(game, pygame, main.SCENES)
            check_ultimate(game, pygame)
            check_balance(game)
            check_relics(game, pygame)
            check_orchard(game, pygame)
            check_revolt(game, pygame)
            check_village(game, pygame)
            check_walkway_resume(game, pygame)
            check_map_and_notices(game, pygame)
            check_hay_collision(game, pygame)
            check_gate_replay(game, pygame)
            check_battle_resume(game)
            check_combat_warnings(game, pygame)
            check_campaign_navigation(game, pygame)
            check_training(game,pygame)
            check_refined(game,pygame)
            check_living(game,pygame)
            check_descent(game,pygame)
            from check_homecoming import check_homecoming
            check_homecoming(game,pygame)
            from check_homecoming import check_experiments
            check_experiments(game,pygame,finish_battle_goal)
            from check_homecoming import check_unlocks
            check_unlocks(game,pygame)
            from check_islands import check_islands
            check_islands(game,pygame)
            from check_arena import check_arena
            check_arena(game,pygame)
            from check_world_trophies import check_worlds
            check_worlds(game,pygame)
            from check_trail import check_trail
            check_trail(game,pygame)
            from check_trail import check_scenery
            check_scenery(game,pygame)
            check_acting(game,pygame)
            from check_depth import check_depth
            check_depth(game,pygame)
            from check_rooms import check_rooms
            check_rooms(game,pygame)
            from check_corn import check_corn
            check_corn(game,pygame)
        finally:
            pygame.quit()
            os.chdir(original)
