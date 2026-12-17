"""Ordem do pós-jogo. Os marcos já existentes continuam sendo a fonte do progresso."""
import pygame as pg

CHAPTERS = (
    ("zero", "Canteiro Zero", "roots", "Siga o sinal do Sete e encontre a Semente Zero."),
    ("melon", "O campeão da feira", "elite", "Enfrente Melancião debaixo do palco."),
    ("orchard", "O Pomar Esquecido", "orchard", "Abra o arquivo de 1983 e vença a Sentinela."),
    ("well", "O Lado B", "mystery", "Desça as três galerias do poço da Vila."),
    ("home", "O retorno de Tonico", "village", "Reforme a varanda e complete os três recados."),
    ("dry", "Poço seco", "garden", "Desça pelas raízes para recuperar o primeiro verso."),
    ("fair", "Feira das mariposas", "shop", "Siga os reflexos e ouça a cantiga na mesa."),
    ("door", "A porta vermelha", "memory", "Use o rádio para atravessar os corredores."),
)
BACK = pg.Rect(53, 605, 188, 59)
PLAY = pg.Rect(893, 605, 330, 59)
from after_atlas import POINTS
ROWS = [pg.Rect(x-70,y-43,140,112) for x,y in POINTS]


def milestones(meta):
    home = meta.get("home", ())
    return (bool(meta.get("campaign_clear")), bool(meta.get("true_end")), bool(meta.get("champion")),
            bool(meta.get("orchard_clear")), meta.get("side_b")==3, "waltz" in home,
            "dry" in home, "song" in home and "fair" in home, "door" in home)


def available(meta, route):
    for i, (name, *_) in enumerate(CHAPTERS):
        if name==route:
            return all(milestones(meta)[:i+1])
    return False


def focus(meta):
    marks=milestones(meta)
    return next((i for i in range(len(CHAPTERS)) if not marks[i+1]),len(CHAPTERS)-1) if marks[0] else 0


def event(menu,g,e):
    import world_trophies
    from island_stories import EQUIP, REPLAY, Intro, equip
    if menu.intro:
        menu.intro.event(menu,g,e)
        return
    k=e.key if e.type==pg.KEYDOWN else None
    if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
        p=g.to_virtual_pos(e.pos)
        if world_trophies.EXTRA.collidepoint(p):
            k=pg.K_t
        elif EQUIP.collidepoint(p):
            k=pg.K_e
        elif REPLAY.collidepoint(p):
            k=pg.K_r
        elif BACK.collidepoint(p):
            k=pg.K_ESCAPE
        elif PLAY.collidepoint(p):
            k=pg.K_RETURN
        for i,box in enumerate(ROWS):
            if box.collidepoint(p):
                menu.extra=i
    if k in (pg.K_ESCAPE,pg.K_9):
        menu.extra=None
    elif k in (pg.K_UP,pg.K_DOWN,pg.K_LEFT,pg.K_RIGHT):
        if k in (pg.K_UP,pg.K_DOWN):
            menu.extra=7-menu.extra
        else:
            step=(1 if k==pg.K_RIGHT else -1)*(1 if menu.extra<4 else -1)
            menu.extra=(menu.extra//4)*4+(menu.extra+step)%4
        g.sfx.play("click")
    elif k==pg.K_t and menu.extra>=4 and available(g.meta,CHAPTERS[menu.extra][0]):
        world_trophies.equip(g,menu.extra+2)
    elif k in (pg.K_e,pg.K_c):
        equip(g,menu.extra)
    elif k in (pg.K_RETURN,pg.K_SPACE,pg.K_r):
        if available(g.meta,CHAPTERS[menu.extra][0]):
            menu.intro=Intro(g,menu.extra,k!=pg.K_r)


def launch(menu,g):
    route=CHAPTERS[menu.extra][0]
    if not available(g.meta,route):
        return
    menu.extra=None
    if route in ("zero","melon"):
        g.enter_challenge(route)
    elif route=="orchard":
        menu.orchard=0
    else:
        import village, side_b, homecoming
        v=menu.village=village.Village(g)
        if route=="well":
            if not v.home:
                v.expedition=side_b.Expedition(g)
        elif not v.home:
            v.home=homecoming.Table(g)
            if route=="home" and "porch" in g.meta["home"]:
                v.home.page=1
                v.home.slot=next((i for i,key in enumerate(homecoming.JOBS) if key not in g.meta["home"]),0)
            elif route=="dry":
                v.home.page=3
            elif route=="fair":
                v.home.page=3
                v.home.slot=2 if "fair" in g.meta["home"] else 1
            elif route=="door":
                v.home.page=4


def draw(menu,g):
    import after_atlas
    if menu.intro:
        menu.intro.draw(g)
    else:
        after_atlas.draw(menu,g)
