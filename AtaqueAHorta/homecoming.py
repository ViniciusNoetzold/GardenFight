"""A mesa da varanda. Só o perfil guarda as obras e as gravações."""
import math
import pygame as pg
from herbarium import frame, text, paragraph, button, GOLD, MINT, PAPER, FADE
from meta_progression import save_meta_progress
from continuations import available
from dialogue_stage import tonico
import well_art as art

OPEN = pg.Rect(40, 464, 248, 48)
BACK = pg.Rect(44, 35, 150, 46)
ACT = pg.Rect(804, 610, 395, 56)
TRY = pg.Rect(436, 610, 335, 56)
CARDS = [pg.Rect(64+i*390, 382, 372, 68) for i in range(3)]
INK = (32, 21, 43)
SCENE = (
    ("VÓ ZU", "Sete, põe mais um prato. E tira essa colher de dentro do cano."),
    ("K-7", "Toc, toc. Duas batidas! Já vou responder, dona Zu…"),
    ("VÔ TONICO", "Hoje eu vim pela frente, menino."),
    ("VÓ ZU", "Quarenta anos pra chegar e ainda trouxe barro pra dentro. Senta. O café tá quente."),
    ("K-7", "A fita ainda está rodando. Posso gravar desse lado da mesa também?"),
)
PAGES = (
    ("Em casa", ("arrival", "porch", "bench"), ("Rever a chegada", "Varanda", "Bancada do Sete")),
    ("Recados da varanda", ("bell_tape", "soil", "waltz"), ("Dona Cida", "Detetive Alecrim", "Vó Zu")),
    ("Oficina do K-7", ("light", "echo", "speed"), ("Lente de âmbar", "Bobina de eco", "Mola de cobre")),
    ("A segunda voz", ("dry", "fair", "song"), ("Poço seco", "Feira das mariposas", "Cantiga completa")),
    ("A porta vermelha", ("door", "bell_tape", "song"), ("Rádio de Tonico", "Fita da mesa", "Sino da praça")),
)
MODULES = PAGES[2][1]
STATS = ("luz 275 px", "eco 4 s / couraça 2,45 s", "disparo 0,33 s")
UPGRADES = ("luz 335 px", "eco 6 s / couraça 3,2 s", "disparo 0,27 s")
COST = {"porch": 35, "bench": 55, **dict.fromkeys(MODULES, 30)}
JOBS = {
    "bell_tape": ("Cida • Afine o sino do grave ao agudo. Depois volte ao meio.", ("Agudo", "Grave", "Médio"), (1,2,0,2),
                  "Fita 04 • Zu bate a colher. Tonico responde do outro lado da mesa. Antes dos dois, uma asa roça a portinha."),
    "soil": ("Alecrim • Siga o barro do chão até a fechadura. Termine na marca da asa.", ("Dobradiça", "Mariposa", "Pegada"), (2,0,1),
             "Terra vermelha só do lado de dentro. A vendedora da feira carregava a chave na asa."),
    "waltz": ("Zu • Complete a valsa. Dó, mi, sol… sol, mi, dó. O Vô sempre erra a volta.", ("Dó", "Mi", "Sol"), (0,1,2,2,1,0),
              "Zu • Agora lembro! A segunda voz cantava debaixo da feira. Vamos atrás dos dois versos?"),
}
VERSES = ("Quando a raiz bebe a lua,", "a asa abre a porta da rua.")
NOTES = ("pickup", "click", "level_up")
REQUIRES = {"bell_tape":"porch", "soil":"bell_tape", "waltz":"soil",
            "dry":"waltz", "fair":"dry", "door":"song", **dict.fromkeys(MODULES,"bench")}


def arrival(g):
    if available(g.meta,"home") and "arrival" not in g.meta["home"]:
        return Table(g, True)


def decorate(g, i, x, t):
    s, flags = g.screen, g.meta["home"]
    if i == 0 and "porch" in flags:
        for j in range(3):
            s.fill((138,73,55), (x-130+j*6,426+j*8,260-j*12,7))
        for d in (-115,115):
            s.fill((119,58,48),(x+d,320,10,110))
            art.lamp(s,x+d,345,True)
    if i == 1 and "bench" in flags:
        for d in (-82,-24):
            s.fill(INK,(x+d,402,9,32))
        s.fill((172,96,63),(x-93,391,89,13))
        art.dial(s,x-56,377,15,MINT)
    if i == 2 and "song" in flags:
        art.dial(s,x-58,365,25,GOLD)
        s.fill(GOLD,(x-79,382,43,7))
    if i == 0:
        s.fill(INK,(x-69,379,55,36))
        art.dial(s,x-53,397,10,GOLD)
        s.fill(MINT,(x-36,390,14,4))
        s.fill(GOLD,(x-36+int(5*math.sin(t*3)),400,6,5))


class Table:
    def __init__(self,g,scene=False):
        self.page = self.slot = self.step = 0
        self.mode = "scene" if scene else "menu"
        self.jingle = []
        self.clock = 0.
        self.message = ""
        self.trial = None
        self.room = None
        self.boss = None
        self.result = None
        self.voiced = False
        if scene:
            self.speak(g)

    @property
    def key(self):
        return PAGES[self.page][1][self.slot]

    def speak(self,g):
        self.clock = 0.
        self.voiced = True
        g.dialogue_voice.begin(*SCENE[self.step])

    def award(self,g,key,price=0):
        if key in g.meta["home"] or price > g.meta["spoils"]:
            return False
        g.meta = save_meta_progress(dict(g.meta,home=g.meta["home"]+[key],spoils=g.meta["spoils"]-price))
        g.sfx.play("level_up")
        return True

    def info(self,g):
        k, flags = self.key, g.meta["home"]
        if self.mode == "job":
            return JOBS[self.job][0], f"Confirmar  •  {self.step}/{len(JOBS[self.job][2])}"
        if k in ("dry","fair","door") and not available(g.meta,k):
            return "Conclua o capítulo anterior em Extras.","Fechado"
        if k == "arrival":
            return "K-7 • Guardei até o barulho da cadeira arrastando. Quer ouvir outra vez?", "Rever a cena"
        if k in ("porch","bench"):
            desc = "Abra os recados dos moradores na varanda." if k=="porch" else "Instale uma bancada para experimentar módulos do poço."
            return desc, "Visitar" if k in flags else f"Reformar  •  {COST[k]} Espólios"
        need = REQUIRES.get(k)
        if need and need not in flags:
            return {"porch":"Reforme a varanda.", "bench":"Construa a bancada.", "bell_tape":"Afine o sino com Cida.",
                    "soil":"Investigue a terra com Alecrim.", "waltz":"Complete a valsa da Zu.", "dry":"Recupere o verso do Poço seco.", "song":"Complete e ouça a cantiga na mesa."}[need], "Fechado"
        if k in MODULES:
            i = MODULES.index(k)
            eq = g.meta["well_module"]
            old,new = (UPGRADES[i],STATS[i]) if eq==k else (STATS[i],UPGRADES[i])
            current = PAGES[2][2][MODULES.index(eq)] if eq else "original"
            return (f"Só no poço  •  Atual ({current})  •  {old}   →   {new}. Trocar guarda a outra peça.",
                    "Guardar" if eq==k else "Equipar" if k in flags else f"Comprar e equipar  •  {COST[k]} Espólios")
        if k=="waltz" and (g.meta["waltz_ready"] or k in flags):
            return "Zu • O sino responde à valsa. Repita as notas do Badalo Teimoso.", "Rejogar duelo" if k in flags else "Retomar duelo"
        if k in JOBS:
            if k in flags:
                return JOBS[k][3],"Ouvir de novo"
            return JOBS[k][0],"Retomar" if k in g.meta["home_steps"] else "Começar"
        if k=="song":
            if not {"fair","dry"} <= set(flags):
                return "Recupere os versos no Poço seco e na Feira das mariposas.", "Faltam versos"
            return " ".join(VERSES), "Reouvir" if k in flags else "Ouvir e decorar a praça"
        return ({"dry":VERSES[0], "fair":VERSES[1], "door":"Uma pena vermelha e uma chave miúda. K-7 ouviu a feira do outro lado."}[k]
                if k in flags else {"dry":"Alcance a manivela no fundo e volte com a água.",
                "fair":"Siga a vendedora pelo reflexo nas três barracas.",
                "door":"Use o rádio para achar a passagem atrás do relógio."}[k]), "Explorar"

    def act(self,g):
        k, flags = self.key, g.meta["home"]
        self.message = ""
        if self.mode=="scene":
            g.dialogue_voice.stop()
            self.voiced = False
            self.step += 1
            if self.step < len(SCENE):
                self.speak(g)
                return
            self.award(g,"arrival")
            self.mode, self.step = "menu", 0
            return
        if self.mode=="job":
            sequence = JOBS[self.job][2]
            if self.slot != sequence[self.step]:
                self.message = "Quase! Tente esta nota outra vez." if self.job!="soil" else "Procure outra marca."
                g.sfx.play("click")
                return
            from table_music import chime
            if self.job=="soil":
                g.sfx.play(NOTES[self.slot])
            else:
                chime(g,(2,0,1)[self.slot] if self.job=="bell_tape" else self.slot)
            self.step += 1
            if self.step<len(sequence):
                g.meta["home_steps"][self.job]=self.step
                g.meta=save_meta_progress(g.meta)
            if self.step == len(sequence):
                if self.job=="waltz":
                    self.mode,self.slot="menu",self.previous
                    g.meta=save_meta_progress(dict(g.meta,waltz_ready=True))
                    self.challenge(g,0)
                    return
                self.award(g,self.job)
                self.mode, self.slot = "menu", self.previous
                self.message = JOBS[self.job][3]
                self.voiced = True
                g.dialogue_voice.begin("VÓ ZU" if self.job=="waltz" else "K-7",self.message)
                self.clock = 0
            return
        if k in ("dry","fair","door") and not available(g.meta,k):
            return
        if ((k in REQUIRES and REQUIRES[k] not in flags)
                or (k=="song" and not {"fair","dry"}<=set(flags))):
            return
        if k not in flags and COST.get(k,0)>g.meta["spoils"]:
            self.message = f"Faltam {COST[k]-g.meta['spoils']} Espólios."
        elif k=="arrival":
            self.mode, self.step = "scene", 0
            self.speak(g)
        elif k in ("porch","bench"):
            self.award(g,k,COST[k])
            self.page, self.slot = (1 if k=="porch" else 2), 0
        elif k in MODULES:
            price = 0 if k in flags else COST[k]
            g.meta = save_meta_progress(dict(g.meta,home=flags+([k] if k not in flags else []),
                    spoils=g.meta["spoils"]-price,well_module="" if g.meta["well_module"]==k else k))
            g.sfx.play("pickup")
        elif k=="waltz" and (g.meta["waltz_ready"] or k in flags):
            self.challenge(g,0)
        elif k in JOBS and k not in flags:
            self.mode,self.job,self.previous,self.slot = "job",k,self.slot,0
            self.step=g.meta["home_steps"].get(k,0)
        elif k in JOBS or k=="song":
            if k=="song":
                self.award(g,k)
                self.jingle=[(.28*i,n) for i,n in enumerate((0,1,2,2,1,0,1,2,3,2,1,0))]
            self.clock = 0
            self.voiced = True
            g.dialogue_voice.begin("VÓ ZU" if k=="song" else "VÔ TONICO",self.info(g)[0])
        else:
            from radio_room import Room
            self.room = Room(k,g)
            if self.room.last and self.room.step==self.room.count:
                self.challenge(g,1+self.room.i)

    def challenge(self,g,i):
        from island_duel import Duel
        self.voiced=False
        g.dialogue_voice.stop()
        self.jingle=[]
        self.boss=Duel(g,i)

    def finish_duel(self,g):
        from island_duel import END
        d=self.boss
        i=d.i
        self.boss=None
        if i==0:
            self.award(g,"waltz")
        else:
            self.room.finish(g)
            self.room=None
        from island_stories import GIFTS, earned
        self.message=END[i]
        if earned(g.meta,i+4):
            self.message+="   •   Equipe em Extras: "+GIFTS[i+4][0]
        from island_show import Result
        self.result=Result(g,d)
        self.voiced=False
        self.clock=0.

    def event(self,g,e):
        if self.result:
            if self.result.event(g,e):
                i=self.result.d.i
                self.result=None
                self.voiced=True
                self.clock=0.
                from island_duel import END
                g.dialogue_voice.begin("VÓ ZU" if self.key=="waltz" else "K-7",END[i])
            return
        if self.boss:
            if self.boss.event(g,e):
                self.boss=self.room=None
            elif self.boss.state=="won":
                self.finish_duel(g)
            return
        if self.trial:
            if self.trial.event(g,e):
                self.trial = None
            return
        if self.room:
            if self.room.done:
                return
            if self.room.event(g,e):
                g.dialogue_voice.stop()
                self.room = None
            return
        key = e.key if e.type==pg.KEYDOWN else None
        if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
            p = g.to_virtual_pos(e.pos)
            if BACK.collidepoint(p):
                key = pg.K_ESCAPE
            elif ACT.collidepoint(p):
                key = pg.K_RETURN
            elif TRY.collidepoint(p):
                key = pg.K_r
            elif self.mode!="scene":
                for i,box in enumerate(CARDS):
                    if box.collidepoint(p):
                        self.slot,self.message = i,""
                if self.mode=="menu" and 108<=p[1]<=161 and 65<=p[0]<1215:
                    self.page,self.slot,self.message = (p[0]-65)//230,0,""
        if key==pg.K_ESCAPE:
            g.dialogue_voice.stop()
            self.voiced=False
            if self.mode=="job":
                self.mode,self.slot,self.message = "menu",self.previous,""
            else:
                if self.mode=="scene":
                    self.award(g,"arrival")
                return True
        elif key in (pg.K_RETURN,pg.K_SPACE,pg.K_f):
            self.act(g)
        elif self.mode!="scene":
            if key in (pg.K_LEFT,pg.K_RIGHT,pg.K_a,pg.K_d):
                self.slot=(self.slot+(1 if key in (pg.K_RIGHT,pg.K_d) else -1))%3
                self.message=""
            if self.mode=="menu":
                if key in (pg.K_UP,pg.K_DOWN,pg.K_TAB):
                    self.page=(self.page+(-1 if key==pg.K_UP else 1))%len(PAGES)
                    self.slot,self.message=0,""
                if key in (pg.K_r,pg.K_x) and self.key in MODULES and "bench" in g.meta["home"]:
                    import side_b
                    self.trial=side_b.Expedition(g)
                    self.trial.module=self.key
                    self.trial.index=1
                    self.trial.start(g)
                    self.trial.say("Ensaio gratuito  •  Esc / B duas vezes para sair")

    def update(self,g,dt):
        self.clock+=dt
        if self.jingle and self.clock>=self.jingle[0][0]:
            from table_music import chime
            chime(g,self.jingle.pop(0)[1])
        if self.result:
            self.result.update(g,dt)
        elif self.boss:
            self.boss.update(g,dt)
            if self.boss.state=="won":
                self.finish_duel(g)
        elif self.trial:
            self.trial.update(g,dt)
            if self.trial.state in ("lost","won"):
                self.trial=None
        elif self.room:
            self.room.update(g,dt)
            if self.room.state=="duel":
                self.challenge(g,1+self.room.i)
            elif self.room.done:
                self.message=self.room.result
                self.room=None
        elif self.voiced:
            g.dialogue_voice.update(self.clock,34,g.settings)

    def draw(self,g):
        if self.result:
            self.result.draw(g)
            return
        if self.boss:
            self.boss.draw(g)
            return
        if self.trial or self.room:
            (self.trial or self.room).draw(g)
            if self.trial and self.trial.state=="explore":
                text(g.screen,g.menu_fonts["small"],"ENSAIO   •   "+PAGES[2][2][self.slot],640,159,GOLD)
            return
        from village import scenery, villager
        s,f=g.screen,g.menu_fonts
        t=self.clock if g.settings.get("animations_enabled",True) else 0
        scene=self.mode=="scene"
        s.blit(scenery(True,15),(0,0))
        frame(s,pg.Rect(20,16,1240,164),GOLD)
        button(s,BACK,f["body"],"Pular" if scene else "Voltar",BACK.collidepoint(g.get_virtual_mouse()))
        text(s,f["h2"],"UM LUGAR À MESA" if scene else PAGES[self.page][0].upper(),640,58,GOLD)
        text(s,f["body"],str(g.meta["spoils"])+" Espólios",1120,58,MINT)
        if self.mode=="menu":
            for i,name in enumerate(("Casa","Recados","Oficina","Cantiga","Porta")):
                button(s,pg.Rect(65+i*230,108,221,48),f["body"],name,i==self.page)
        else:
            text(s,f["body"],"A volta de Antônio" if scene else JOBS[self.job][0],640,132,PAPER)
        for i,x in enumerate((450,640,830)):
            if scene and i==0 and self.step<2:
                continue
            if i==0 and scene and self.step==2 and t:
                x-=int(160*max(0,1-t*2))
            bob=int(math.sin(6*t)*(7 if i==1 else 3))
            img=pg.transform.scale(tonico(),(123,138)) if i==0 else pg.transform.scale_by(villager(i),1.75)
            s.blit(img,img.get_rect(midbottom=(x,352+bob)))
            if i==0:
                s.fill(GOLD,(x+50,296+bob,10,41))
                pg.draw.circle(s,PAPER,(x+55,295+bob),9)
                if t%3>1.5:
                    text(s,f["h2"],"♪",x+74,242-bob,GOLD)
        s.fill(INK,(333,327,614,50))
        s.fill((151,76,49),(339,334,602,35))
        for x in (450,830):
            pg.draw.ellipse(s,PAPER,(x-44,338,88,15))
        art.dial(s,640,334,25+int(3*math.sin(t*5)),MINT)
        frame(s,pg.Rect(30,366,1220,333),MINT)
        pad=g.gamepad.using_gamepad
        if scene:
            who,body=SCENE[self.step]
            text(s,f["h2"],who,640,433,GOLD)
            paragraph(s,f["hud"],body,640,500,1030,PAPER,31)
            action="Continuar"
        else:
            labels=JOBS[self.job][1] if self.mode=="job" else PAGES[self.page][2]
            for i,label in enumerate(labels):
                k=PAGES[self.page][1][i]
                if self.mode=="menu" and k in g.meta["home"]:
                    label+= "  • ativo" if k==g.meta["well_module"] else "  *"
                button(s,CARDS[i],f["hud"],label,i==self.slot)
            body,action=self.info(g)
            paragraph(s,f["body"],body,640,496,1060,PAPER,24)
            text(s,f["body"],self.message,640,567,GOLD,1090)
            if self.mode=="menu" and self.key in MODULES and "bench" in g.meta["home"]:
                button(s,TRY,f["body"],"Ensaio grátis  [X]",TRY.collidepoint(g.get_virtual_mouse()))
        text(s,f["small"],"Direcional • B volta" if pad else "↑ ↓ abas    ← → escolha    Esc volta",230,639,FADE)
        button(s,ACT,f["body"],action+("  [A]" if pad else "  [Enter]"),True)
