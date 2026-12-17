"""Exercita mapa, áudio, duelos, bônus e perfis sem tocar no save real."""
def check_islands(g,pg):
    from island_duel import Duel
    from island_stories import equip
    from meta_progression import normalize_meta_progress,load_meta_progress
    menu=g.story_menu
    g.meta=normalize_meta_progress(dict(keepsake=7))
    assert g.meta["keepsake"]==-1
    equip(g,0)
    assert g.meta["keepsake"]==-1
    legacy=dict(campaign_clear=True,true_end=True,champion=True,orchard_clear=True,side_b=3,
                home=["arrival","porch","soil","waltz","dry","fair","song","door"])
    g.meta=normalize_meta_progress(legacy)
    assert g.meta["keepsake"]==-1
    g.settings.update(audio_master=True,music_enabled=True)
    g.selected_mode="CAMPAIGN"
    def start():
        g._init_run_state(show_story=False)
        return (g.has_shield,g.lives,g.garden_seeds,g.garden_water,g.super_charge,g.xp)
    before=start()
    expected=[(1,0,0,0,0,0),(0,1,0,0,0,0),(0,0,3,0,0,0),(0,0,0,0,25,0),
              (0,0,0,0,0,90),(0,0,0,4,0,0),(0,0,2,2,0,0),(0,0,0,0,15,45)]
    for i,delta in enumerate(expected):
        menu.open(g)
        menu.extra=i
        g._sync_campaign_music(.5)
        assert g.track==f"ilha{i}.ogg" and pg.mixer.music.get_busy(),g.track
        menu.event(g,pg.event.Event(pg.KEYDOWN,key=g.gamepad.map_ui_button(3,"STORY_MAP")))
        assert load_meta_progress()["keepsake"]==i
        menu.draw(g)
        assert start()==tuple(a+b for a,b in zip(before,delta)),i
    equip(g,7)
    assert start()==before
    for i in range(4):
        b=Duel(g,i)
        for _ in range(100):
            b.update(g,5.)
            if b.state=="lost":
                break
        assert b.state=="lost" and not b.hp
        b.draw(g)
        b.event(g,pg.event.Event(pg.KEYDOWN,key=pg.K_RETURN))
        assert b.hp==5 and b.state in ("entry","watch")
    print("OK: 8 faixas no mixer, 8 lembranças, troca, retirada, perfil legado e derrota nos quatro duelos.")
