"""Vila dos Sobreviventes. A praça faz parte do mapa, fora da partida."""
import math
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
COST=(0,25,0,35)
FLAGS=("tape","motor","bell","pouch")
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


@lru_cache(None)
def villager(i):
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
def scenery(night,works):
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
    for i,cx in enumerate((42,120,199,276)):
        active=bool(works & (1<<i))
        roof=("#bb523c","#327988","#ac6739","#934379")[i]
        trim=ACCENTS[i] if active else "#b38069"
        if i==2:
            for dx in (-15,12):
                box(INK,cx+dx,67,5,39)
                box("#995839",cx+dx+1,68,2,35)
            box(INK,cx-18,66,38,6)
            box(trim,cx-17,67,36,2)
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
        if i==3:
            for j in range(10):
                box("#fff0be" if j%2 else roof,cx-30+j*6,75,6,6+j%2*2)
        if active:
            for dx in (-28,28):
                box(INK,cx+dx-2,76,5,8)
                box(GOLD,cx+dx-1,77,3,5)
    for _ in range(82):
        x,y=rng.randrange(320),rng.choice((104,105,107,129,130))
        box("#416044",x,y,1,3)
        box(rng.choice(ACCENTS),x-1,y-1,2,2)
    return pg.transform.scale(s,(1280,720))


class Village:
    def __init__(self):
        self.index=0
        self.x=X[0]
        self.time=0.
        self.message=""
        self.left=False

    def select(self,i):
        self.index=max(0,min(3,i))
        self.left=X[self.index]<self.x
        self.message=""

    def info(self,g):
        v=g.meta["village"]
        i=self.index
        if i==0:
            if "bell" in v and "tape" in v:
                eq=g.meta["equipped_relic"]=="well_echo"
                return ("Fita 02 • A voz no poço","K-7, rebobina. Assobiei duas notas. A terceira veio do poço. Foi ela que chamou as pragas. O Eco dá +4 de Ultimate por reação a cada 2 s.",("Guardar" if eq else "Equipar")+" Eco do Poço")
            return ("O último assobio","Deixei meu assobio na fita pra abrir o portão. Se o sino tocar sozinho, procure a Cida. Ela sabe o que eu escondi.","Guardar fita 01" if "tape" not in v else "Reouvir a fita")
        if i==1:
            return ("Dínamo de bolso","Consertei o motor do espremedor. Quer ligar na sua mochila? Comece cada nova História com +10 de carga da Ultimate.","Instalado" if "motor" in v else "Reformar • 25 Espólios")
        if i==2:
            if "bell" in v:
                return ("O sino voltou a tocar","Cada badalada enche um regador. Você começa com +1 água. Leve esta gravação à casa do Tonico.","Sino restaurado")
            return (f"O chamado • {min(3,count(g.meta))}/3 espécies","Registre três pragas diferentes da Revolta. Eu refaço o sino e lhe dou 30 Espólios e +1 água inicial na História.","Entregar registros" if count(g.meta)>=3 else "Consultar pistas")
        return ("Bolsa de luar","Costurei um bolso que guarda uma semente até a manhã seguinte. +1 semente por nova História. Só negocio ao anoitecer.","Equipada" if "pouch" in v else "Comprar • 35 Espólios" if self.night else "Esperar anoitecer")

    @property
    def night(self):
        return int(self.time//40)%2==1

    def act(self,g):
        i=self.index
        if self.x!=X[i]:
            return
        marks=g.meta["village"]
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

    def event(self,menu,g,e):
        if e.type==pg.KEYDOWN:
            if e.key in (pg.K_ESCAPE,pg.K_v):
                menu.village=None
            elif e.key in (pg.K_LEFT,pg.K_a,pg.K_RIGHT,pg.K_d):
                self.select(self.index+(1 if e.key in (pg.K_RIGHT,pg.K_d) else -1))
            elif e.key in (pg.K_RETURN,pg.K_SPACE,pg.K_f):
                self.act(g)
        elif e.type==pg.MOUSEBUTTONDOWN and e.button==1:
            p=g.to_virtual_pos(e.pos)
            if BACK.collidepoint(p):
                menu.village=None
            elif ACT.collidepoint(p):
                self.act(g)
            elif 110<p[1]<525:
                self.select(min(range(4),key=lambda i:abs(X[i]-p[0])))

    def update(self,g,dt):
        if self.night != (int((self.time+dt)//40)%2==1) and self.index==3:
            self.message=""
        self.time+=dt
        dx=X[self.index]-self.x
        self.x+=max(-dt*590,min(dt*590,dx)) if g.settings.get("animations_enabled",True) else dx

    def draw(self,menu,g):
        s=g.screen
        f=g.menu_fonts
        mouse=g.get_virtual_mouse()
        marks=g.meta["village"]
        mask=sum(1<<i for i,k in enumerate(FLAGS) if k in marks)
        s.blit(scenery(self.night,mask),(0,0))
        t=self.time if g.settings.get("animations_enabled",True) else 0
        if self.night:
            for j in range(26):
                pg.draw.circle(s,GOLD,(int(j*51+9*math.sin(t+j)),int(369+60*math.cos(t*.7+j*9))),2)
        frame(s,pg.Rect(28,15,1224,75),(119,95,127))
        button(s,BACK,f["body"],"Mapa [Esc]",BACK.collidepoint(mouse))
        text(s,f["h2"],"A VILA DOS SOBREVIVENTES",630,44,GOLD)
        text(s,f["small"],"Setas ou clique para caminhar   •   Enter para interagir",630,69,FADE)
        text(s,f["body"],("Noite" if self.night else "Dia")+f"   •   {g.meta['spoils']} Espólios",1104,51,MINT)
        for i,x in enumerate(X):
            c=ACCENTS[i]
            frame(s,pg.Rect(x-126,127,252,46),c if i==self.index else (102,83,106))
            text(s,f["body"],PLACES[i]+("  *" if FLAGS[i] in marks else ""),x,150,c if i==self.index else PAPER)
            npc=villager(i)
            s.blit(npc,npc.get_rect(midbottom=(x+38,437+int(2*math.sin(t*3+i)))))
        walking=self.x!=X[self.index]
        hero=menu.frames[int(t*9)%len(menu.frames)] if walking else menu.hero
        if self.left:
            hero=pg.transform.flip(hero,True,False)
        pg.draw.ellipse(s,INK,(int(self.x)-60,471,70,12))
        s.blit(hero,hero.get_rect(midbottom=(int(self.x)-25,478)))
        x=X[self.index]+38
        y=333+int(4*math.sin(t*4))
        pg.draw.polygon(s,GOLD,[(x-10,y),(x+10,y),(x,y+12)])
        i=self.index
        title,body,action=self.info(g)
        frame(s,pg.Rect(38,531,1204,159),ACCENTS[i])
        text(s,f["hud"],PEOPLE[i]+"   /   "+title,72,568,ACCENTS[i],716,True)
        paragraph(s,f["body"],self.message or body,428,610,708,PAPER,23)
        button(s,ACT,f["body"],"A caminho..." if walking else action,not walking and ACT.collidepoint(mouse))
        text(s,f["small"],f"VILA   •   {len(marks)} / 4",1019,565,FADE)
        pg.mouse.set_cursor(pg.SYSTEM_CURSOR_HAND if BACK.collidepoint(mouse) or ACT.collidepoint(mouse) or 110<mouse[1]<525 else pg.SYSTEM_CURSOR_ARROW)
