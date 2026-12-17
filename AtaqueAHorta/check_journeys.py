"""Teste por comandos, sem alterar posição, dano ou progresso."""
from collections import defaultdict
from unittest.mock import patch
from journey_data import STAGES
from radio_room import FLOOR, EXIT, Room


def play_duel(g,pg,table,menu,press,draw):
    boss=table.boss
    phases=set()
    keys=defaultdict(bool)
    seen=set()
    for frame in range(14400):
        if not table.boss:
            break
        if boss.phase not in phases:
            phases.add(boss.phase)
            draw(f"duel{boss.i}_{boss.phase}")
        if boss.state=="arena":
            a=boss.arena
            from island_arena import POSTS
            if boss.phase not in seen:
                g._sync_campaign_music(1.)
                assert g.music.pair and g.track==f"ilha{boss.i+4}.ogg"
                assert abs(g.music.fury-(.38,.68,1.)[boss.phase])<.001
                draw(f"arena{boss.i}_{boss.phase}")
                seen.add(boss.phase)
            target=a.bx if a.open else POSTS[a.order[a.index]]
            delta=target-a.x
            keys[pg.K_RIGHT]=delta>25
            keys[pg.K_LEFT]=delta<-25
            with patch.object(pg.key,"get_pressed",return_value=keys):
                if a.warning and .20<a.warning<.26 and a.y==552:
                    menu.event(g,pg.event.Event(pg.KEYDOWN,key=pg.K_SPACE))
                if abs(delta)<75:
                    menu.event(g,pg.event.Event(pg.KEYDOWN,key=pg.K_j if a.open else pg.K_f))
                menu.update(g,1/60)
        elif boss.state=="answer" and boss.left<=boss.response_time()-.52:
            press(pg.K_1+boss.answer[boss.step])
        else:
            menu.update(g,1/60)
    print("Arena",boss.i,boss.state,round(frame/60,1),"s",boss.hp,"vidas",boss.round,"rodadas")
    assert seen==phases=={0,1,2} and boss.state=="won" and not table.boss
    assert table.result
    from meta_progression import load_meta_progress
    assert load_meta_progress()["duel_ranks"][str(boss.i)]==table.result.grade
    menu.update(g,.45)
    draw("outro"+str(boss.i))
    menu.update(g,1.1)
    draw("rank"+str(boss.i))
    press(pg.K_RETURN)
    assert table.result is None
    return frame


def traverse(g,pg,table,menu,press,draw):
    r=table.room
    keys=defaultdict(bool)
    start=g.meta["spoils"]
    saved=False
    duel_frames=0
    goal=None
    losses=deaths=0
    with patch.object(pg.key,"get_pressed",return_value=keys):
        for frame in range(60*1800):
            if table.boss:
                assert not r.done and r.key not in g.meta["home"]
                losses+=r.losses
                press(pg.K_ESCAPE)
                press(pg.K_RETURN)
                r=table.room
                assert table.boss and table.boss.i==r.i+1
                duel_frames=play_duel(g,pg,table,menu,press,draw)
            if r.done:
                break
            if r.state=="lost":
                deaths+=1
                press(pg.K_RETURN)
            if not saved and r.step==1:
                key=r.key
                draw(key)
                losses+=r.losses
                press(pg.K_ESCAPE)
                assert not table.room
                press(pg.K_RETURN)
                r=table.room
                assert r.step==1 and r.key==key
                saved=True
            if r.target is None:
                tx,ty=r.origin+EXIT,FLOOR
            else:
                tx,ty=r.destination()
            dx=tx-r.x
            direction=0
            command=None
            if r.state=="play":
                if r.zone and .15<r.warn<.38:
                    if r.kind=="arcane_pillar":
                        if abs(r.zone.centerx-r.x)<120:
                            direction=1 if r.zone.centerx<=r.origin+2600 else -1
                    elif r.floor_id is not None:
                        command=pg.K_SPACE
                elif not r.zone or r.warn>.38:
                    if r.target is not None and r.delivery is None and r.i==2 and not r.echo and not r.opening and not r.cool:
                        command=pg.K_f
                    if ty<FLOOR and r.y>ty+35:
                        side=-1 if dx>=0 else 1
                        if r.floor_id==-1:
                            goal=tx+side*185
                            if abs(goal-r.x)<20:
                                command=pg.K_SPACE
                        elif r.floor_id is not None:
                            goal=tx
                            if abs(dx)<265:
                                command=pg.K_SPACE
                        if goal is not None and abs(dx)<280:
                            dx=goal-r.x
                    if r.floor_id not in (None,-1) and ty==FLOOR and abs(dx)<260:
                        command=pg.K_DOWN
                    if abs(dx)>14:
                        direction=1 if dx>0 else -1
                    if abs(tx-r.x)<50 and abs(r.y-ty)<32 and not r.cool and not r.opening:
                        command=pg.K_f
            keys[pg.K_RIGHT]=direction>0
            keys[pg.K_LEFT]=direction<0
            if command is not None:
                menu.event(g,pg.event.Event(pg.KEYDOWN,key=command,mod=0,unicode=""))
            menu.update(g,1/60)
        assert r.done,(r.key,r.sector,r.step,r.x,r.y,r.target,r.floor_id,deaths)
        assert saved and not table.room
        print("Percurso",r.key,len(STAGES[r.i]),"trechos",round((frame+duel_frames)/60,1),"s",losses+r.losses,
              "vidas",deaths,"retomadas",g.meta["spoils"]-start,"Espólios")
        data=g.meta["journeys"][r.key]
        assert data["won"] and data["sector"]==data["step"]==0
        assert g.meta["spoils"]-start==(40,55,70)[r.i]+8*data["relics"].bit_count()
        balance=g.meta["spoils"]
        Room(r.key,g).finish(g)
        assert g.meta["spoils"]==balance
