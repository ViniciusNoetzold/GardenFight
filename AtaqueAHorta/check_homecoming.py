"""Regressão executada pelo check_campaign, apenas no perfil temporário."""
from copy import deepcopy

def check_homecoming(g,pg,snap=lambda name:None):
    import homecoming as h
    from meta_progression import normalize_meta_progress, save_meta_progress, load_meta_progress
    menu=g.story_menu
    menu.open(g)
    saved=deepcopy(menu.data)
    assert normalize_meta_progress({})["home"]==[]
    g.meta=save_meta_progress(dict(g.meta,campaign_clear=True,true_end=True,champion=True,orchard_clear=True,side_b=3,spoils=250,home=[]))
    def press(key):
        menu.event(g,pg.event.Event(pg.KEYDOWN,key=key,mod=0,unicode=""))
        menu.update(g,.04)
    def draw(name):
        menu.draw(g)
        snap(name)
    def pad(n):
        press(g.gamepad.map_ui_button(n,"STORY_MAP"))
    press(pg.K_v)
    v=menu.village
    assert v.home.mode=="scene"
    for i in range(5):
        draw("arrival"+str(i))
        pad(0)
    pad(1)
    draw("porch")
    pad(1)
    g.meta=load_meta_progress()
    press(pg.K_v)
    v=menu.village
    assert v.home is None
    pad(8)
    table=v.home
    press(pg.K_RIGHT)
    pad(0)
    assert "porch" in g.meta["home"]
    pad(0)
    press(pg.K_RIGHT)
    pad(0)
    pad(1)
    pad(1)
    g.meta=load_meta_progress()
    assert "bell_tape" not in g.meta["home"] and g.meta["home_steps"]["bell_tape"]==1
    pad(8)
    table=v.home
    press(pg.K_DOWN)
    def choose(slot):
        while table.slot!=slot:
            press(pg.K_RIGHT)
    for i,(job,row) in enumerate(h.JOBS.items()):
        choose(i)
        pad(0)
        draw(job)
        assert table.step==int(i==0)
        for slot in row[2][table.step:]:
            choose(slot)
            pad(0)
        if job=="waltz":
            from check_journeys import play_duel
            assert table.boss and job not in load_meta_progress()["home"]
            pad(1)
            pad(0)
            play_duel(g,pg,table,menu,press,draw)
        assert job in load_meta_progress()["home"]
    press(pg.K_UP)
    choose(2)
    pad(0)
    assert table.page==2
    for i,module in enumerate(h.MODULES):
        choose(i)
        prior=deepcopy(g.meta)
        pad(2)
        trial=table.trial
        trial.echo(g)
        trial.zap(g,200,300)
        assert trial.range==(335 if i==0 else 275)
        assert trial.fire==(.27 if i==2 else .33)
        trial.x=460
        trial.echo_cd=0
        trial.echo(g)
        assert trial.enemies[0]["seen"]==(6 if i==1 else 4)
        trial.bridges=1.3
        trial.cam=900
        draw("trial"+str(i))
        pad(1)
        pad(1)
        assert prior==g.meta
        pad(0)
        assert load_meta_progress()["well_module"]==module
    choose(0)
    pad(0)
    draw("bench")
    assert g.meta["spoils"]==70
    press(pg.K_DOWN)
    for n in range(3):
        if n==2:
            choose(2)
            pad(0)
            pad(0)
            assert "song" in g.meta["home"]
            press(pg.K_DOWN)
        choose(n if n<2 else 0)
        pad(0)
        r=table.room
        from check_journeys import traverse
        traverse(g,pg,table,menu,press,draw)
        assert r.key in load_meta_progress()["home"]
    pad(1)
    draw("village_final")
    import wind_records
    wind_records.tape(g,0)
    pad(1)
    g.meta=load_meta_progress()
    press(pg.K_v)
    assert menu.village.home is None and g.meta["well_module"]=="light"
    assert menu.data==saved and g.meta["spoils"]>=235
    print("OK: chegada, obras, interrupção, fitas, três módulos, ensaios, versos, rádio, checkpoint intacto.")


def check_experiments(g,pg,finish):
    import trail_events
    from garden_beds import PLANT_ORDER
    g.selected_mode="CAMPAIGN"
    g._init_run_state(show_story=False)
    g._start_campaign_stage(5,False)
    assert len(trail_events.offer(g,2,0)[1])==2
    g._start_campaign_stage(2,False)
    g._start_campaign_wave(5,False)
    g.state="PLAYING"
    g.entrance_time=None
    g.stage_banner_timer=g.hitstop_timer=0
    g.garden_seeds=2
    g.selected_plant_idx=PLANT_ORDER.index("graft")
    bed=g.garden_beds[0]
    assert g._interact_garden_bed(bed)
    bed.growth=50
    g.super_charge=0
    assert g._interact_garden_bed(bed) and g.super_charge>=20
    assert g._interact_garden_bed(bed)
    bed.growth=100
    bed.action_timer=0
    g.update_playing(1/60)
    assert bed.flame>0
    g.draw_gameplay(g.screen)
    g._enter_walkway("site",site=(2,0))
    g._place_walker(g.walkway.site_x)
    g.walkway.draw_controls(g,g.screen)
    assert g.walkway.interact(g,2) and g.no_dash_contract
    g.continue_saved_game(g._run_data())
    assert g.no_dash_contract
    g._finish_walkway()
    g.state="PLAYING"
    g.entrance_time=None
    g.dash_cooldown=0
    g._trigger_dash(1)
    assert not g.no_dash_contract
    assert trail_events.grant(g,2,0,2)
    finish(g)
    g.wave_pending_spawns=0
    g.minions.clear()
    g.arena_chests.clear()
    g.hitstop_timer=0
    g.update_playing(1/60)
    assert not g.no_dash_contract and g.state=="CHEST_ROULETTE",g.state
    print("OK: enxerto, carga, fogo, contrato salvo, cancelamento, baú e restrição dos selos.")

def check_unlocks(g,pg,snap=lambda name:None):
    from continuations import CHAPTERS, available, focus
    from meta_progression import normalize_meta_progress
    menu=g.story_menu
    saved=deepcopy(menu.data)
    def press(k):
        menu.event(g,pg.event.Event(pg.KEYDOWN,key=k,mod=0,unicode=""))
    g.meta=normalize_meta_progress(dict(wind_records=list(range(6)),pages=list(range(1,7)),proofs=list(range(1,19))))
    menu.open(g)
    for k in (pg.K_7,pg.K_8,pg.K_9,pg.K_RETURN):
        press(k)
    assert menu.extra==0 and menu.orchard is None and g.state=="STORY_MAP"
    menu.draw(g)
    snap("locked")
    press(pg.K_ESCAPE)
    press(pg.K_v)
    press(pg.K_p)
    press(pg.K_h)
    assert not menu.village.expedition and not menu.village.home
    press(pg.K_ESCAPE)
    g.continue_saved_game({"route":"orchard","campaign_wave":5})
    assert menu.extra==0 and menu.data==saved
    assert normalize_meta_progress({"achievements":["ach_campaign_victory"]})["campaign_clear"]
    g.meta=normalize_meta_progress({"side_b":3,"orchard_clear":True})
    assert not available(g.meta,"home") and not available(g.meta,"well")
    g.meta=normalize_meta_progress({})
    for i,change in enumerate((dict(campaign_clear=True),dict(true_end=True),dict(champion=True),
                               dict(orchard_clear=True),dict(side_b=3),dict(home=["arrival","porch","bell_tape","soil","waltz"]),
                               dict(home=["arrival","porch","bell_tape","soil","waltz","dry"]),
                               dict(home=["arrival","porch","bell_tape","soil","waltz","dry","fair","song"]))):
        g.meta=normalize_meta_progress(dict(g.meta,**change))
        menu.open(g)
        press(g.gamepad.map_ui_button(6,"STORY_MAP"))
        assert menu.extra==focus(g.meta)==i
        from unittest.mock import patch
        with patch.object(g.sfx,"play") as sound:
            menu.update(g,.04)
            menu.update(g,.04)
            assert menu.unlock_time>0 and menu.unlock_index==i
            assert g.meta["atlas_seen"]==i+1
            sound.assert_called_once_with("level_up")
        for j,(route,*_) in enumerate(CHAPTERS):
            assert available(g.meta,route)==(j<=i)
        menu.draw(g)
        if i==4:
            snap("extras")
        press(pg.K_r)
        for _ in range(3):
            menu.update(g,.1)
            menu.draw(g)
            press(pg.K_RETURN)
        assert menu.intro is None and menu.extra==i
        if i>=3:
            press(pg.K_RETURN)
            press(pg.K_ESCAPE)
            v=menu.village
            if i==3:
                assert v.expedition
            elif i==4:
                assert v.home.mode=="scene"
            else:
                assert v.home.key==CHAPTERS[i][0]
    assert menu.data==saved
    print("OK: extras fechados antes do final, rotas antigas protegidas, oito continuações em ordem.")
