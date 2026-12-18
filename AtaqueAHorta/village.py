"""Vila dos Sobreviventes. A praça faz parte do mapa, fora da partida."""
import math
import side_b
import village_green as green
import cornfield
import village_rooms as rooms
import homecoming
from continuations import available
import k7_training as training
import random
from functools import lru_cache
import pygame as pg
from herbarium import frame, text, paragraph, button, GOLD, MINT, FADE, PAPER
from orchard_art import young_seven
from pixel_art import crop_and_scale, _render_pixel_grid
from meta_progression import save_meta_progress, grant_instant_spoils

ENTRY=pg.Rect(661,624,150,52)
BACK=pg.Rect(52,29,148,44)
ACT=pg.Rect(845,593,348,57)
PLACES=("Casa de Tonico","Oficina K-7","Praça do Sino","Feira da Lua")
PEOPLE=("Vô Tonico • fita 01","K-7 • mecânico","Dona Cida • guardiã","Nilo • mascate")
X=(170,480,795,1105)
INK=(32,21,43)
ACCENTS=((255,171,97),(107,237,222),(255,216,112),(240,151,222))
COST=(0,95,0,140)
FLAGS=("tape","motor","bell","pouch")
DISTRICT = (
    ("Agência do Alecrim","DETETIVE ALECRIM","Pastas da investigação","O adubo roxo deixou um rastro. Leve uma carga extra de 8 na Ultimate em cada nova História.","case",165,"detective",3),
    ("Estufa do Hortelino","MESTRE HORTELINO","Canteiro de mudas","Quem planta com tino, colhe com destino. Comece cada nova História com uma semente extra.","nursery",190,"wizard",6),
    ("Posto do Mandacaru","XERIFE MANDACARU","Cantina da fronteira","Leve este cantil. Ele garante uma água extra ao iniciar uma nova História.","canteen",225,"cowboy",9),
    ("Alpendre do Geada","SARGENTO GEADA","Reserva da câmara fria","Guarde estas sementes no gelo. Comece cada nova História com duas sementes extras.","coldstore",280,"winter_parka",12),
)
VILLAGE_FLAGS = FLAGS + tuple(row[4] for row in DISTRICT)
RESIDENTS = tuple(row[1] for row in DISTRICT)
PAGE_BACK = pg.Rect(224,29,122,40)
PAGE_NEXT = pg.Rect(358,29,122,40)


def record_scene(game,key):
    from story_data import SCENES
    seen = set(game.meta.get("village_met",[]))
    found = {who for who,_ in SCENES.get(key,()) if who in RESIDENTS}
    if found-seen:
        game.meta=save_meta_progress(dict(game.meta,village_met=sorted(seen|found)))

PRAGAS=("lace","coal","dew","coin","abbess","bell")


def count(meta):
    return sum(bool(meta["bestiary_kills"].get(k)) for k in PRAGAS)


def bonus(g):
    if g.selected_mode!="CAMPAIGN":
        return
    marks=g.meta.get("village",[])
    if "motor" in marks:
        g.super_charge=min(g.super_max,g.super_charge+10)
    if "pouch" in marks:
        g.garden_seeds=min(9,g.garden_seeds+1)
    if "bell" in marks:
        g.garden_water=min(9,g.garden_water+1)
    if "case" in marks:
        g.super_charge=min(g.super_max,g.super_charge+8)
    g.garden_water=min(9,g.garden_water+int("canteen" in marks))
    g.garden_seeds=min(9,g.garden_seeds+int("nursery" in marks)+2*int("coldstore" in marks))


@lru_cache(None)
def villager(i):
    if i==0:
        from campaign_fx import draw_emblem
        zu=pg.Surface((128,128),pg.SRCALPHA)
        draw_emblem(zu,"VÓ ZU",64,64,GOLD)
        bust=crop_and_scale(zu,59)
        sprite=pg.Surface((68,81),pg.SRCALPHA)
        for x in (15,37):
            sprite.fill(INK,(x,62,16,19))
            sprite.fill("#8e513e",(x+3,68,10,9))
        sprite.fill(INK,(12,51,44,21))
        sprite.fill("#b94849",(16,54,36,14))
        sprite.fill("#fff0dd",(24,54,20,11))
        sprite.blit(bust,bust.get_rect(midtop=(34,0)))
        return sprite
    if i==1:
        return crop_and_scale(young_seven(),78)
    rows=[
        ".....aaaaaa.....","....abbbbbba....","...abbbbbbbba...","..aaaaaaaaaaaa..",
        "...#cccccccc#...","...#c##cc##c#...","...#cccccccc#...","....#dddddd#....",
        "...#eecccc ee#...".replace(" ",""),"..#eeaeeeeaee#..","..#ceaeeeeaec#..",
        "..#ccaaaaaacc#..","...##bbbbbb##...","....#bb##bb#....","...####..####..."]
    if i==2:
        rows[:4]=[".....dddddd.....","...ddaaaaaadd...","..ddaaaaaaaadd..","..daaaaaaaabbd.."]
        rows[7]="...dcceeeeccd..."
    if i==3:
        rows[:4]=["......aaaaaa....","....aaaaaaaab...","...aaaaaaaaaab..","..aabbbbbbbbaa.."]
        rows[7]="....#aaaaaa#...."
    return _render_pixel_grid(rows,dict(zip("#abcde",(INK,ACCENTS[i],"#704059","#e99b66","#fff0dd",("#478698","#55aa99","#b85445","#514176")[i]))),5)


@lru_cache(12)
def scenery(night,works,district=0,occupied=15,restored=0,facades=False):
    rng=random.Random(440)
    s=pg.Surface((320,180))
    def box(c,x,y,w,h):
        s.fill(c,(x,y,w,h))
    def dot(c,x,y,r):
        pg.draw.circle(s,c,(x,y),r)
    sky=("#231f48","#483671","#935179","#dd8067") if night else ("#4598ba","#7fcac9","#ffd88f","#f7a56f")
    for j,c in enumerate(sky):
        box(c,0,0 if not j else 24+j*10,320,180)
    for _ in range(64):
        x,y=rng.randrange(320),rng.randrange(53)
        if night:
            box("#fff3ad",x,y,1,1)
        elif x%5==0:
            box("#fff3ca",x,y,17,2)
            box("#fff3ca",x+6,y-2,7,3)
    dot("#fff1b3",238,36,12)
    if night:
        dot(sky[0],243,31,10)
    for j,c in enumerate(("#544367","#343056","#25223e") if night else ("#87ad86","#508679","#345862")):
        for x in range(320):
            y=int(58+j*13+6*math.sin(x*.047+j)+4*math.cos(x*.1))
            box(c,x,y,1,100)
    for x in range(0,324,9):
        h=rng.randint(8,26)
        box(INK,x,91-h,3,h)
        for r in (10,7,4):
            dot(("#224052","#28555d","#36716b")[10//r-1] if night else ("#336055","#47864f","#8dad50")[10//r-1],x,84-h+r,r)
    box("#363046" if night else "#739444",0,93,320,87)
    for x in range(0,320,8):
        box("#573a45",x,91,3,10)
    box("#956044",0,94,320,2)
    box("#553947" if night else "#c18355",0,109,320,19)
    for _ in range(190):
        x,y=rng.randrange(320),rng.randrange(109,128)
        box("#825352" if night else "#e8ab70",x,y,3,1)
    if facades:
        s=pg.Surface((320,180),pg.SRCALPHA)
    for i,cx in enumerate((42,120,199,276)):
        active=bool(works & (1<<i))
        roof=("#bb523c","#327988","#ac6739","#934379")[i]
        trim=ACCENTS[i] if active else "#b38069"
        if restored & (1<<i):
            trim=ACCENTS[i]
            for dx in (-30,25):
                box(INK,cx+dx,102,7,4)
                box("#63a957",cx+dx,99,7,4)
                dot(trim,cx+dx+3,98,2)
        if i==2 and not district:
            for dx in (-15,12):
                box(INK,cx+dx,67,5,39)
                box("#995839",cx+dx+1,68,2,35)
            box(INK,cx-18,66,38,6)
            box(trim,cx-17,67,36,2)
            if restored & 4:
                for h in range(6):
                    box("#a64745",cx-6-h*3,55+h*2,13+h*6,3)
                box(GOLD,cx-21,65,43,2)
            if active:
                box(INK,cx,71,2,10)
                dot("#e79239",cx,82,7)
                box(GOLD,cx-8,83,17,4)
                dot(GOLD,cx,88,2)
            else:
                box("#aa846a",cx,71,1,14)
            continue
        box(INK,cx-27,70,55,36)
        box("#764754" if night else "#c07b52",cx-25,72,51,31)
        for y in range(74,104,5):
            box("#583648" if night else "#a25b48",cx-25,y,51,1)
        box(INK,cx+11,46,9,20)
        box("#9e5b49",cx+13,48,5,14)
        for h in range(12):
            w=12+h*2
            box(INK,cx-w-1,51+h*2,w*2+3,4)
            box(trim if h%3==0 else roof,cx-w,51+h*2,2*w+1,2)
        box(INK,cx-7,81,15,25)
        box("#542f3b",cx-5,82,11,22)
        box(GOLD,cx+2,94,2,2)
        for dx in (-21,11):
            box(INK,cx+dx,82,11,13)
            for a in (1,6):
                for b in (1,7):
                    box("#ffda78" if night or active else "#90c2ba",cx+dx+a,82+b,4,5)
        if district and not occupied & (1<<i):
            for dx in (-21,11):
                box("#433440",cx+dx,82,11,13)
                for a,b in ((0,2),(4,7),(0,10)):
                    pg.draw.line(s,"#aa7856",(cx+dx+a,82+b),(cx+dx+10,82+b-2),2)
            pg.draw.line(s,"#795846",(cx-7,92),(cx+7,83),3)
            for end in ((cx-13,72),(cx-24,83),(cx-15,84)):
                pg.draw.line(s,"#ddd2c4",(cx-24,72),end,1)
            pg.draw.lines(s,"#ddd2c4",False,[(cx-20,72),(cx-20,76),(cx-23,77)])
        if district and occupied & (1<<i):
            if i==0:
                box(INK,cx+27,78,9,12)
                box("#f3e3aa",cx+28,79,7,9)
                dot("#74a98f",cx+31,83,2)
            elif i==1:
                for dx in (-27,20):
                    box("#634858",cx+dx,100,8,4)
                    box("#70c577",cx+dx+1,96,6,4)
                    box("#b2dc86",cx+dx+3,94,2,5)
            elif i==2:
                box("#335b59",cx-31,96,7,9)
                box("#518a56",cx-30,90,4,12)
                box("#92b66d",cx-34,94,4,3)
            else:
                box("#34455a",cx-27,99,8,6)
                box("#9feaf0",cx-26,100,6,4)
        if i==3 and (not district or occupied & 8):
            for j in range(10):
                box("#fff0be" if j%2 else roof,cx-30+j*6,75,6,6+j%2*2)
        if restored & (1<<i):
            box(INK,cx-13,74,26,7)
            for dx in range(-12,12,4):
                box(PAPER if dx%8 else trim,cx+dx,75,4,6)
            box(trim,cx-5,83,11,20)
            box(INK,cx,94,2,2)
        if active or restored & (1<<i):
            for dx in (-28,28):
                box(INK,cx+dx-2,76,5,8)
                box(GOLD,cx+dx-1,77,3,5)
    if facades:
        return tuple(pg.transform.scale(s.subsurface((x-37,45,75,62)),(300,248)) for x in (42,120,199,276))
    for _ in range(82):
        x,y=rng.randrange(320),rng.choice((104,105,107,129,130))
        box("#416044",x,y,1,3)
        box(rng.choice(ACCENTS),x-1,y-1,2,2)
    return pg.transform.scale(s,(1280,720))


class Village:
    def __init__(self, game):
        self.home=homecoming.arrival(game)
        self.field=None
        self.room=None
        self.expedition=None
        self.practice=None
        self.hero=crop_and_scale(game.player_img_right,66)
        self.frames=[crop_and_scale(image,60) for image in game.player_anims["right"]["walk"]]
        from player_sprites import load_player_animations
        self.residents=[crop_and_scale(load_player_animations(game.raw_player,scale=3,skin_id=row[6])["right"]["idle"][0],78)
                        for row in DISTRICT]
        self.district=0
        self.index=0
        self.floor=green.garden()
        self.walkers=green.neighbors()
        self.targets=[]
        self.chimes=set()
        self.echo=0.
        self.time=0.
        self.message=""

    def near(self):
        return not self.floor.path and self.floor.pos.distance_to(green.DOORS[4*self.district+self.index])<3.2

    def select(self,i):
        self.index=max(0,min(3,i))
        self.floor.go(green.DOORS[4*self.district+self.index])
        self.message=""

    def district_open(self,g,i):
        row = DISTRICT[i]
        return (row[1] in g.meta.get("village_met",()) or
                g.story_menu.limit(g)>=row[7] or row[4] in g.meta["village"])

    def change_district(self):
        self.district=1-self.district
        self.select(0)

    def info(self,g):
        v=g.meta["village"]
        i=self.index
        if self.district:
            place,who,title,about,flag,cost,_,_ = DISTRICT[i]
            if not self.district_open(g,i):
                return ("Casa fechada","A janela ainda está pregada. Encontre este morador na História.","Morador ausente")
            return (title,about,"Instalado" if flag in v else f"Reformar • {cost} Espólios")
        if i==0:
            if "bell" in v and "tape" in v:
                eq=g.meta["equipped_relic"]=="well_echo"
                return ("Fita 02 • A voz no poço","K-7, rebobina. Assobiei duas notas. A terceira veio do poço. Foi ela que chamou as pragas. O Eco dá +4 de Ultimate por reação a cada 2 s.",("Guardar" if eq else "Equipar")+" Eco do Poço")
            return ("O último assobio","Deixei meu assobio na fita pra abrir o portão. Se o sino tocar sozinho, procure a Cida. Ela sabe o que eu escondi.","Guardar fita 01" if "tape" not in v else "Reouvir a fita")
        if i==1:
            return ("Dínamo de bolso","Consertei o motor do espremedor. Quer ligar na sua mochila? Comece cada nova História com +10 de carga da Ultimate.","Instalado" if "motor" in v else f"Reformar • {COST[1]} Espólios")
        if i==2:
            if "bell" in v:
                return ("O sino voltou a tocar","Cada badalada enche um regador. Você começa com +1 água. Leve esta gravação à casa do Tonico.","Sino restaurado")
            return (f"O chamado • {min(3,count(g.meta))}/3 espécies","Registre três pragas diferentes da Revolta. Eu refaço o sino e lhe dou 30 Espólios e +1 água inicial na História.","Entregar registros" if count(g.meta)>=3 else "Consultar pistas")
        return ("Bolsa de luar","Costurei um bolso que guarda uma semente até a manhã seguinte. +1 semente por nova História. Só negocio ao anoitecer.","Equipada" if "pouch" in v else f"Comprar • {COST[3]} Espólios" if self.night else "Esperar anoitecer")

    @property
    def night(self):
        return int(self.time//40)%2==1

    def act(self,g):
        i=self.index
        if not self.near():
            return
        marks=g.meta["village"]
        if self.district:
            flag,cost = DISTRICT[i][4:6]
            if not self.district_open(g,i) or flag in marks:
                return
            if g.meta["spoils"] < cost:
                self.message=f"Faltam {cost-g.meta['spoils']} Espólios para a reforma."
                return
            g.meta=save_meta_progress(dict(g.meta,village=marks+[flag],spoils=g.meta["spoils"]-cost))
            self.message="Reforma concluída. O benefício vale na próxima partida da História."
            g.sfx.play("level_up")
            return
        if i==0 and "bell" in marks and "tape" in marks:
            eq=g.meta["equipped_relic"]=="well_echo"
            g.meta=save_meta_progress(dict(g.meta,equipped_relic="none" if eq else "well_echo"))
            self.message="Eco guardado." if eq else "Eco equipado para novas partidas. Substitui a relíquia anterior."
            g.sfx.play("click")
            return
        if FLAGS[i] in marks:
            self.message=("A terceira nota vem do poço. K-7 guardou a fita 02." if "bell" in marks else "Fita 01 • Dois assobios e o rangido de uma porteira.") if i==0 else "Este benefício já está ativo."
            return
        if i==3 and not self.night:
            self.time=40
            return
        if i==2 and count(g.meta)<3:
            self.message="Procure a Rendeira, o Caruncho e o Pirilampo a partir da onda 2. A Joaninha e os dois secretos também contam."
            return
        if g.meta["spoils"]<COST[i]:
            self.message=f"Faltam {COST[i]-g.meta['spoils']} Espólios. Consulte as primeiras vitórias no Bestiário."
            return
        data=dict(g.meta,village=marks+[FLAGS[i]],spoils=g.meta["spoils"]-COST[i])
        if i==2:
            grant_instant_spoils(data,30)
        from replay_systems import evaluate_achievements
        new=evaluate_achievements(data,{})
        g.meta=save_meta_progress(data)
        for ach in new:
            g.ach_toasts.append({"ach":ach,"timer":4.2})
        self.message=("Fita guardada. Restaure o sino para ouvir a outra voz.","Dínamo instalado! +10 de carga inicial.","+30 Espólios! Volte à casa do Tonico para ouvir a outra voz.","Bolsa equipada! +1 semente inicial.")[i]
        g.sfx.play("level_up")

    def npc(self,g,i,inside=False):
        if i>=4:
            return self.residents[i-4]
        if i==0 and not inside and rooms.returned(g):
            from dialogue_stage import tonico
            return pg.transform.scale(tonico(),(69,78))
        return villager(i)

    def event(self,menu,g,e):
        if self.field:
            if self.field.event(g,e):
                self.field=None
            return
        if not (self.room or self.home or self.practice or self.expedition or self.district) and (
                (e.type==pg.KEYDOWN and e.key in (pg.K_m,pg.K_b)) or
                (e.type==pg.MOUSEBUTTONDOWN and e.button==1 and cornfield.ENTRY.collidepoint(g.to_virtual_pos(e.pos)))):
            self.floor.path.clear()
            self.field=cornfield.Field(g)
            return
        if self.room:
            self.room.event(self,g,e)
            return
        if self.home:
            if self.home.event(g,e):
                self.home=None
            return
        if not (self.expedition or self.practice or self.district) and available(g.meta,"home"):
            if (e.type==pg.KEYDOWN and e.key in (pg.K_l,pg.K_h,pg.K_9)) or (
                    e.type==pg.MOUSEBUTTONDOWN and e.button==1 and homecoming.OPEN.collidepoint(g.to_virtual_pos(e.pos))):
                self.home=homecoming.Table(g)
                return
        if self.expedition:
            if self.expedition.event(g,e):
                self.expedition=None
                self.home=homecoming.arrival(g)
            return
        if not self.practice and not self.district and (
                (e.type==pg.KEYDOWN and e.key in (pg.K_p,pg.K_c)) or
                (e.type==pg.MOUSEBUTTONDOWN and e.button==1 and side_b.ENTRY.collidepoint(g.to_virtual_pos(e.pos)))):
            if available(g.meta,"well"):
                self.message=""
                self.expedition=side_b.Expedition(g)
                g.sfx.play("click")
            else:
                self.message="K-7 • O poço abre depois do Pomar Esquecido. Veja a ordem em Extras no mapa."
            return
        if self.practice:
            if self.practice.event(g,e):
                self.practice=None
            return
        if (e.type==pg.KEYDOWN and e.key in (pg.K_e,pg.K_t)) or (
                e.type==pg.MOUSEBUTTONDOWN and e.button==1 and self.near() and rooms.ENTER.collidepoint(g.to_virtual_pos(e.pos))):
            if not self.near():
                return
            if self.district and not self.district_open(g,self.index):
                self.message="Encontre o morador na História para abrir esta porta."
                return
            self.room=rooms.Room(self.district*4+self.index)
            self.message=""
            g.sfx.play("click")
            return
        if not self.district and self.index==1 and self.near() and (
                (e.type==pg.KEYDOWN and e.key in (pg.K_k,pg.K_r)) or
                (e.type==pg.MOUSEBUTTONDOWN and e.button==1 and training.SHOP.collidepoint(g.to_virtual_pos(e.pos)))):
            self.practice=training.Training(g)
            return
        if e.type==pg.KEYDOWN:
            if e.key in (pg.K_ESCAPE,pg.K_v):
                menu.village=None
            elif e.key==pg.K_TAB:
                self.change_district()
            elif e.key in (pg.K_LEFT,pg.K_RIGHT) and not green.direction(g):
                self.select(self.index+(1 if e.key in (pg.K_RIGHT,pg.K_d) else -1))
            elif e.key in (pg.K_RETURN,pg.K_SPACE,pg.K_f):
                self.act(g)
        elif e.type==pg.MOUSEBUTTONDOWN and e.button==1:
            p=g.to_virtual_pos(e.pos)
            if BACK.collidepoint(p):
                menu.village=None
            elif PAGE_BACK.collidepoint(p) or PAGE_NEXT.collidepoint(p):
                if self.district!=int(PAGE_NEXT.collidepoint(p)):
                    self.change_district()
            elif self.near() and ACT.collidepoint(p):
                self.act(g)
            elif 90<=p[1]<130:
                self.select(min(range(4),key=lambda i:abs(X[i]-p[0])))
            elif p[1]>=130 and (not self.near() or p[1]<530):
                for box,n in reversed(self.targets):
                    if box.collidepoint(p):
                        self.district=n//4
                        self.select(n%4)
                        return
                self.message=""
                if not self.near() and pg.Rect(1020,537,235,162).collidepoint(p):
                    target=((p[0]-1034)/2.33,(p[1]-552)/2.3)
                else:
                    target=self.floor.unproject(p,self.floor.camera((640,405)))
                self.floor.go(target)

    def update(self,g,dt):
        if self.field:
            self.field.update(g,dt)
            return
        if self.room:
            if self.room.song is None:
                self.time+=dt
            self.room.update(self,g,dt)
            return
        if self.home:
            self.home.update(g,dt)
            return
        if self.expedition:
            self.expedition.update(g,dt)
            return
        if self.practice:
            self.practice.update(g,dt)
            return
        if self.night != (int((self.time+dt)//40)%2==1) and self.index==3:
            self.message=""
        self.time+=dt
        d=green.direction(g)
        self.floor.step(d,dt*(15 if d else 26))
        green.shift(self,g,dt)
        self.echo=max(0.,self.echo-dt)
        for j,p in enumerate(green.CHIMES):
            if j not in self.chimes and self.floor.pos.distance_to(p)<2.3:
                from table_music import chime
                chime(g,j)
                self.chimes.add(j)
                self.echo=5.
        if not self.floor.path:
            self.district=int(self.floor.pos.y<29)
            self.index=min(range(4),key=lambda i:self.floor.pos.distance_squared_to(green.DOORS[4*self.district+i]))
            if not self.near():
                self.message=""

    def draw(self,menu,g):
        if self.field:
            self.field.draw(self,g)
            return
        if self.room:
            self.room.draw(self,g)
            return
        if self.home:
            self.home.draw(g)
            return
        if self.expedition:
            self.expedition.draw(g)
            return
        if self.practice:
            self.practice.draw(g)
            return
        s=g.screen
        f=g.menu_fonts
        mouse=g.get_virtual_mouse()
        marks=g.meta["village"]
        back_home=rooms.returned(g)
        occupied=sum(1<<i for i in range(4) if self.district_open(g,i)) if self.district else 15
        t=self.time if g.settings.get("animations_enabled",True) else 0
        green.paint(self,g,t)
        frame(s,pg.Rect(28,15,1224,75),(119,95,127))
        button(s,BACK,f["body"],"Mapa [Esc]",BACK.collidepoint(mouse))
        button(s,PAGE_BACK,f["small"],"Praça",PAGE_BACK.collidepoint(mouse) or self.district==0)
        button(s,PAGE_NEXT,f["small"],"Alameda",PAGE_NEXT.collidepoint(mouse) or self.district==1)
        text(s,f["h2"],"ALAMEDA DOS ALIADOS" if self.district else "VILA DOS SOBREVIVENTES",716,43,GOLD)
        hint="Analógico • A interage • R3 entra" if g.gamepad.using_gamepad else "WASD ou clique • E entra • Enter interage • Tab troca a margem"
        text(s,f["small"],hint,725,70,FADE,470)
        text(s,f["body"],("Noite" if self.night else "Dia")+f"   •   {g.meta['spoils']} Espólios",1104,51,MINT)
        for i,x in enumerate(X):
            r=pg.Rect(x-136,90,272,39)
            name=DISTRICT[i][0] if self.district else PLACES[i]
            if rooms.restored(g.meta,4*self.district+i):
                name="◆  "+name
            button(s,r,f["small"],name,r.collidepoint(mouse) or i==self.index)
        if not self.district:
            key="Y" if g.gamepad.using_gamepad else "P"
            field_label="Rejogar Milharal" if g.meta["corn_clear"] else "Milharal Perdido"
            field_label+=" [LB]" if g.gamepad.using_gamepad else " [M]"
            button(s,cornfield.ENTRY,f["small"],field_label,cornfield.ENTRY.collidepoint(mouse))
            label="O Lado B" if available(g.meta,"well") else "Poço após o Pomar"
            button(s,side_b.ENTRY,f["small"],f"{label} [{key}]",side_b.ENTRY.collidepoint(mouse))
            if available(g.meta,"home"):
                button(s,homecoming.OPEN,f["small"],"Mesa de Tonico  [Select]" if g.gamepad.using_gamepad else "Mesa de Tonico  [H]",homecoming.OPEN.collidepoint(mouse))
        walking=not self.near()
        if walking:
            if self.echo and not self.message:
                frame(s,pg.Rect(36,608,940,64),GOLD)
                found=len(self.chimes)
                line=f"Sinos de vento   {found}/3    •    Procure os pontos dourados no mapa." if found<3 else "Um assobio responde. Na madeira, uma inscrição de Tonico   •   Pra Zu achar o caminho de casa."
                text(s,f["body"],line,506,640,GOLD,900)
            if self.message:
                frame(s,pg.Rect(36,608,940,64),GOLD)
                text(s,f["body"],self.message,506,640,PAPER,900)
            pg.mouse.set_cursor(pg.SYSTEM_CURSOR_HAND if any(box.collidepoint(mouse) for box,_ in self.targets) or mouse[1]<130 else pg.SYSTEM_CURSOR_ARROW)
            return
        place=self.district*4+self.index
        opened=bool(occupied & (1<<self.index))
        key="R3" if g.gamepad.using_gamepad else "E"
        visit="Entrar" if not rooms.restored(g.meta,place) else "Visitar"
        if place==2 and rooms.restored(g.meta,place):
            visit="Vigília" if self.night else "Ensaio"
        train_here = not walking and not self.district and self.index==1
        if train_here:
            button(s,training.SHOP,f["body"],"Treino de esquiva  [X]" if g.gamepad.using_gamepad else "Treino de esquiva  [K]",training.SHOP.collidepoint(mouse))
        i=self.index
        title,body,action=self.info(g)
        frame(s,pg.Rect(38,531,1204,159),ACCENTS[i])
        who = (DISTRICT[i][1].title() if occupied & (1<<i) else "Alameda")
        if not self.district:
            who = PEOPLE[i]
            if back_home:
                if i==0:
                    who="Vô Tonico • em casa"
                    body="A Zu pôs café na varanda. Venha ouvir as fitas na mesa." if "tape" in marks else body
                elif i==1 and "motor" in marks:
                    body="O Vô me ensina a afinar o rádio toda manhã. Na mesa a gente monta os módulos do poço."
        activity=rooms.ROUTINES[place][int(self.night)] if opened else "aguardando morador"
        if not self.district and self.index==0 and not back_home:
            who="Vó Zu • fita de Tonico"
        text(s,f["hud"],who+"   /   "+title,72,568,ACCENTS[i],716,True)
        text(s,f["small"],activity.capitalize()+"    •    Casas restauradas "+str(g.meta["vila_jobs"].count(5))+"/8",420,661,MINT)
        paragraph(s,f["body"],self.message or body,428,610,708,PAPER,23)
        button(s,ACT,f["body"],"A caminho..." if walking else action,not walking and ACT.collidepoint(mouse))
        button(s,rooms.ENTER,f["body"],f"{visit} [{key}]" if opened else "Porta fechada",
               opened and not walking and rooms.ENTER.collidepoint(mouse))
        text(s,f["small"],f"BÔNUS   {len(marks)} / {len(VILLAGE_FLAGS)}",1132,564,FADE)
        pg.mouse.set_cursor(pg.SYSTEM_CURSOR_HAND if (not self.district and side_b.ENTRY.collidepoint(mouse)) or (train_here and training.SHOP.collidepoint(mouse)) or rooms.ENTER.collidepoint(mouse) or BACK.collidepoint(mouse) or PAGE_BACK.collidepoint(mouse) or PAGE_NEXT.collidepoint(mouse) or ACT.collidepoint(mouse) or 110<mouse[1]<525 else pg.SYSTEM_CURSOR_ARROW)
