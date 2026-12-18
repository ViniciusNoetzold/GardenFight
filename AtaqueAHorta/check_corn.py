def check_corn(g,pg):
    from cornfield import POSTS,START,Field
    from village import Village
    from meta_progression import load_meta_progress
    from corn_view import inverse
    V=pg.Vector2
    v=Village(g)
    v.home=None
    def key(k):
        v.event(g.story_menu,g,pg.event.Event(pg.KEYDOWN,key=k))
    key(pg.K_m)
    c=v.field
    v.draw(g.story_menu,g)
    key(pg.K_RETURN)
    key(pg.K_ESCAPE)
    assert c.state=="pause"
    key(pg.K_RETURN)
    key(pg.K_LSHIFT)
    c.step(g,.01,V(),True)
    assert c.immune>0 and c.bullets
    for i in range(8):
        d=V(1,0).rotate(45*i)
        assert inverse(V(640,386)+(44*d.x,301*d.y/15)).normalize().distance_to(d)<.001
    for _ in range(7):
        c.immune=0
        c.hurt(g)
    assert c.state=="lost"
    key(pg.K_RETURN)
    assert c.state=="play" and c.hp==7
    g.meta["corn_clear"]=False
    before=g.meta["spoils"]
    from itertools import permutations
    times=[]
    for order in permutations(POSTS):
        c=Field(g)
        v.field=c
        c.state="play"
        for target in (*order,START):
            assert c.floor.go(target)
            for frame in range(5000):
                if c.enemies:
                    close=min(c.enemies,key=lambda e:c.floor.pos.distance_to(e.body.pos))
                    d=close.body.pos-c.floor.pos
                    if d:
                        c.face=d.normalize()
                c.step(g,1/60,V(),bool(c.enemies))
                if frame%180==0:
                    v.draw(g.story_menu,g)
                assert c.state!="lost",(target,c.t)
                if c.state=="won" or (not c.floor.path and not c.enemies):
                    break
            else:
                raise AssertionError((target,len(c.enemies)))
        assert c.state=="won" and c.reward== (not times)
        times.append(c.t)
    print("Seis trajetos do Milharal: %.1f a %.1f s"%(min(times),max(times)))
    assert c.state=="won" and load_meta_progress()["spoils"]==before+35
    print("OK: Milharal, três sacos, 18 pragas, %.1f s, %d vidas, derrota, esquiva e replay."%(c.t,c.hp))
    key(pg.K_RETURN)
    assert v.field is None
    replay=Field(g)
    replay.state="play"
    replay.found={0,1,2}
    replay.step(g,.01,V(),False)
    assert replay.state=="won" and not replay.reward and g.meta["spoils"]==before+35
