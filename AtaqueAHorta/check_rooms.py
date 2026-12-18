"""Verifica a entrada real pelo mapa, restaurações, intervalos e prêmios únicos."""
def check_rooms(g,pg):
    from village import X
    from village_rooms import JOBS, SONGS, ENTER, DO, POSITIONS, Room
    from meta_progression import normalize_meta_progress, load_meta_progress, save_meta_progress
    from unittest.mock import patch
    legacy=normalize_meta_progress({"village":["motor","tape"],"spoils":72})
    assert legacy["vila_jobs"]==[0]*8 and legacy["vila_songs"]==[]
    broken=normalize_meta_progress({"vila_jobs":[-1,"5",True,8],"vila_songs":[False,1,1,"2",4]})
    assert broken["vila_jobs"]==[0]*8 and broken["vila_songs"]==[1]
    g.meta=save_meta_progress(legacy)
    g.selected_mode="CAMPAIGN"
    g._init_run_state(show_story=False)
    m=g.story_menu
    m.open(g)
    def key(k):
        m.event(g,pg.event.Event(pg.KEYDOWN,key=k,mod=0,unicode=""))
        m.update(g,2)
    def click(x,y):
        with patch.object(g,"to_virtual_pos",side_effect=lambda xy:xy):
            m.event(g,pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(x,y)))
            m.update(g,2)
    key(pg.K_v)
    v=m.village
    assert v and not v.room
    with patch.object(m,"limit",return_value=0):
        key(pg.K_TAB)
        key(pg.K_e)
        assert not v.room
        key(pg.K_TAB)
    g.meta["village_met"]=["DETETIVE ALECRIM","MESTRE HORTELINO","XERIFE MANDACARU","SARGENTO GEADA"]
    g.settings["animations_enabled"]=True
    for i,row in enumerate(JOBS):
        if i==4:
            key(pg.K_TAB)
        click(X[i%4],110)
        m.update(g,3)
        click(*ENTER.center)
        assert v.room and v.room.place==i
        v.time=0
        key(pg.K_RIGHT)
        day=v.room.worker_position(v,g)
        key(pg.K_e)
        assert v.night and day!=v.room.worker_position(v,g)
        key(pg.K_LEFT)
        key(pg.K_RETURN)
        assert load_meta_progress()["vila_jobs"][i]==1
        order=row[3]
        click(POSITIONS[order[0]%3+1],217)
        click(*DO.center)
        assert g.meta["vila_jobs"][i]==1
        for index,slot in enumerate(order):
            click(POSITIONS[slot],242)
            m.draw(g)
            if v.room.gauge(g) is not None:
                v.room.clock=.6
                key(pg.K_RETURN)
                assert g.meta["vila_jobs"][i]==index+1
                v.room.clock=0
            if i==3 and index==2:
                v.time=10.
                key(pg.K_RETURN)
                assert v.night and g.meta["vila_jobs"][i]==3
            click(*DO.center)
            if index==0:
                key(pg.K_ESCAPE)
                g.meta=load_meta_progress()
                key(g.gamepad.map_ui_button(9,"STORY_MAP"))
                assert v.room.place==i and g.meta["vila_jobs"][i]==2
        click(POSITIONS[0],245)
        key(pg.K_RETURN)
        assert g.meta["vila_jobs"][i]==5
        m.draw(g)
        key(pg.K_ESCAPE)
        m.draw(g)
    assert g.meta["spoils"]==72+8*15 and g.meta["village"]==["tape","motor"]
    key(pg.K_TAB)
    for event in (0,1,2,0,1,2):
        click(X[2 if event!=2 else 0],110)
        m.update(g,3)
        key(pg.K_e)
        v.time=0 if event==0 else 40
        if event==2 and 2 not in g.meta["vila_songs"]:
            click(POSITIONS[2],250)
        key(pg.K_RETURN)
        assert v.room.song==event
        seq=SONGS[event][1]
        click(POSITIONS[seq[0]%3+1],240)
        key(pg.K_RETURN)
        assert v.room.played==0
        for note in seq:
            click(POSITIONS[note],240)
            key(pg.K_RETURN)
            m.draw(g)
        assert v.room.song is None
        key(pg.K_ESCAPE)
    assert load_meta_progress()["spoils"]==212
    assert g.meta["vila_songs"]==[0,1,2] and not g.meta["campaign_clear"]
    assert Room(0).secret(g).startswith("Bilhete")
    g.meta.update(campaign_clear=True,true_end=True,champion=True,orchard_clear=True)
    assert Room(0).secret(g).startswith("Fita")
    g.meta.update(side_b=3,home=["arrival"])
    assert Room(0).secret(g).startswith("Tonico")
    g.settings["animations_enabled"]=False
    g.meta["vila_jobs"][1]=3
    test=Room(1)
    test.slot=3
    test.clock=.6
    assert test.gauge(g)==0
    print("OK: oito interiores, salvamento parcial, casas bloqueadas, três melodias, pistas e recompensas únicas.")
