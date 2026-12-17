"""Física isolada em complemento aos percursos de check_journeys."""
from unittest.mock import patch

def check_arena(g,pg):
    from island_duel import Duel
    from island_arena import FLOOR, POSTS
    def key(k):
        return pg.event.Event(pg.KEYDOWN,key=k)
    for i in range(4):
        d=Duel(g,i)
        while d.state in ("watch","entry"):
            d.update(g,.1)
        while d.state=="answer":
            d.update(g,.5)
            d.event(g,key(pg.K_1+d.answer[d.step]))
        a=d.arena
        assert d.state=="arena" and not d.round
        d.event(g,key(pg.K_j))
        assert a.hits==3
        a.x=POSTS[a.order[0]]
        d.event(g,key(pg.K_f))
        assert a.index==1
        a.x=POSTS[a.order[1]]
        d.event(g,key(pg.K_f))
        assert a.open
        d.update(g,5.7)
        assert not a.open and not a.index
        a.x=640
        a.waves=[[640,FLOOR-30,0,0,46,0]]
        d.update(g,1/60)
        assert d.hp==4
        d.update(g,.1)
        assert d.hp==4
        a.hurt=0
        with patch.object(g.gamepad,"get_combat_state",return_value=dict(move_dir=-1,dash_edge=True,shoot_held=True)):
            d.update(g,1/60)
        assert a.x<640 and a.dash and a.swing and not a.waves and d.hp==4
        assert d.perfect==1 and a.counter and d.damage==1 and d.expired==1
        d.draw(g)
        d.event(g,key(pg.K_SPACE))
        d.update(g,.37)
        assert a.y<FLOOR-70
        d.draw(g)
        d.update(g,.92)
        assert a.y==FLOOR
        a.open=1.
        a.bx=a.x
        d.event(g,key(pg.K_j))
        assert a.hits==1 and not a.counter
        a.open=0.
        d.update(g,.1)
        d.hp=1
        a.waves=[[a.x,FLOOR-30,0,0,46,0]]
        d.update(g,1/60)
        assert d.state=="lost"
        d.event(g,key(pg.K_RETURN))
        assert d.state in ("entry","watch") and d.hp==5 and d.arena is None
    from island_show import Result
    from meta_progression import load_meta_progress
    with patch.dict(g.settings,animations_enabled=False,screen_shake=False,particles_enabled=False,duel_pause=False):
        d=Duel(g,0)
        for misses,grade in ((0,"S"),(1,"A"),(3,"B"),(5,"C")):
            d.errors=misses
            result=Result(g,d)
            assert result.grade==grade and result.duration==0
            result.draw(g)
            assert load_meta_progress()["duel_ranks"]["0"]=="S"
        while d.state=="watch":
            d.update(g,.1)
        for j in d.answer:
            d.respond(g,j)
        a=d.arena
        a.impact(g,640,400,(255,255,255))
        assert not (a.shake or a.pause or a.sparks)
        a.dash=.1
        a.waves=[[640,FLOOR-30,0,0,46,0]]
        d.update(g,1/60)
        assert not a.counter and not d.perfect and d.hp==5
        d.draw(g)
    print("OK: quatro arenas, guarda, janela expirada, colisões, dash com ataque, salto e derrota.")
