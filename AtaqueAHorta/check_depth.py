def check_depth(g,pg):
    from unittest.mock import patch
    from collections import defaultdict
    from village import Village
    from village_green import DOORS, CHIMES, BRIDGES, V
    v=Village(g)
    v.home=None
    floor=v.floor
    keys=defaultdict(bool)
    with patch.object(pg.key,"get_pressed",return_value=keys), patch.object(g.gamepad,"active_joystick",return_value=None):
        v.select(2)
        keys[pg.K_d]=keys[pg.K_s]=True
        v.update(g,.1)
        assert not floor.path and abs(floor.pos.distance_to(DOORS[0])-1.5)<.001
        keys.clear()
        keys[pg.K_w]=True
        v.update(g,1)
        assert floor.pos.y>43 and floor.clear(floor.pos)
        floor.pos.update(44,34)
        v.update(g,1)
        assert floor.pos.y>31 and not v.near()
        v.event(g.story_menu,g,pg.event.Event(pg.KEYDOWN,key=pg.K_e))
        assert v.room is None
        keys.clear()
        for x in BRIDGES:
            floor.pos.update(x,34)
            keys[pg.K_w]=True
            v.update(g,.8)
            assert floor.pos.y==22 and v.district
            keys.clear()
        for p in DOORS+CHIMES:
            assert floor.go(p)
            for _ in range(300):
                v.update(g,1/60)
                assert floor.clear(floor.pos)
                if not floor.path:
                    break
            assert floor.pos==p
            v.draw(g.story_menu,g)
        assert len(v.chimes)==3
        floor.pos.update(22,29)
        v.draw(g.story_menu,g)
        with patch.object(g,"to_virtual_pos",side_effect=lambda p:p):
            v.event(g.story_menu,g,pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(640,225)))
            v.update(g,1)
            assert floor.pos==(22,19)
        for p in ((11,37),(44,36),(0,0),(88,56)):
            floor.pos.update(p)
            v.draw(g.story_menu,g)
    print("OK: movimento diagonal, interrupção de rota, casas, margens, duas pontes, oito destinos, câmera e três sinos.")
