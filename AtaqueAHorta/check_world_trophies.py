"""Regressão de galeria, clima, progresso de duelo e prêmio único."""
from copy import deepcopy
from unittest.mock import patch

def check_worlds(g,pg):
    import world_trophies as wt
    from harvest_weather import Weather
    from meta_progression import normalize_meta_progress,load_meta_progress,save_meta_progress
    g.meta=normalize_meta_progress({"s_trail":3})
    assert g.meta["s_trail"]==-1
    g.selected_mode="CAMPAIGN"
    m=g.story_menu
    m.data={"starts":{},"last":None}
    def press(k):
        m.event(g,pg.event.Event(pg.KEYDOWN,key=k,mod=0,unicode=""))
    g._init_run_state(show_story=False)
    m.open(g)
    press(pg.K_g)
    press(pg.K_RETURN)
    assert m.gallery==0 and g.state=="STORY_MAP"
    press(pg.K_ESCAPE)
    for i in range(6):
        g._init_run_state(show_story=False)
        g._start_campaign_stage(i,False)
        g._start_campaign_wave(5,False)
        g._load_stage(i,False)
        g.state="PLAYING"
        g.stage_banner_timer=0
        g.checkpoint(entry=True)
        g.weather=Weather(dict(ms=6000))
        g.garden_seeds=g.garden_water=0
        g.on_ground=False
        g.player_vy=-100
        g.dash_cooldown=1.
        g.super_charge=0
        g.weather.tick(g,.1)
        if i==0:
            assert g.garden_seeds==1
        elif i==1:
            assert g.garden_water==1
        elif i==2:
            assert abs(g.dash_cooldown-.975)<.001
        elif i==3:
            g._damage_boss(1,900,220)
            assert g.super_charge>=3
        elif i==4:
            g.on_ground=True
            g.weather.tick(g,.1)
            assert not g.dash_cooldown
        elif i==5:
            g.dash_timer=g.dash_duration
            g.perfect_used=False
            g._perfect_dodge()
            assert g.super_charge>=15 and g.world_attempt.perfect==1
        g.duel.phase=2
        g.draw_gameplay(g.screen)
        g.world_attempt.hits=2
        g.world_attempt.missed=1
        g.world_attempt.time=7
        g.continue_saved_game(g._run_data())
        assert g.world_attempt.hits==2 and g.world_attempt.missed==1 and g.world_attempt.time==7
        assert 6<=g.weather.t<7
        g._on_boss_defeated()
        assert wt.grade(g.meta,i)=="B",(i,g.meta["world_records"])
        m.open(g)
        m.world=i
        press(pg.K_g)
        m.draw(g)
        last=deepcopy(m.data["last"])
        press(pg.K_RETURN)
        assert g.run_replay and g.stage_index==i and not g.world_attempt.hits
        assert g.boss_hp==g.boss_max_hp
        g._finish_scene(True)
        g.world_attempt.time=48
        g._on_boss_defeated()
        assert g.world_result[2] and wt.grade(load_meta_progress(),i)=="S"
        assert m.data["last"]==last
        prize=g.meta["spoils"]
        for hits in (0,4):
            run=wt.Attempt(dict(hits=hits,ms=70000))
            assert not run.finish(g)[2]
        assert g.meta["spoils"]==prize and wt.grade(g.meta,i)=="S"
        wt.equip(g,i)
        assert load_meta_progress()["s_trail"]==i
        wt.trail(g,g.screen,600,440,1,1.)
        if i==5:
            from village import Village
            v=Village(g)
            v.draw(m,g)
        m.open(g)
        press(pg.K_g)
        m.draw(g)
    g.meta=save_meta_progress(g.meta)
    assert len(g.meta["world_records"])==6
    with patch.dict(g.settings,animations_enabled=False,particles_enabled=False):
        g.draw_gameplay(g.screen)
    print("OK: seis climas, galeria, retomada e replay isolado, notas, prêmios únicos e rastros S.")
