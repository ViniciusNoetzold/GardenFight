"""Visitas opcionais da Vila. As obras pagas e a ordem das ilhas são independentes."""
import math
import pygame as pg
from herbarium import frame, text, paragraph, button, GOLD, MINT, PAPER, FADE
from meta_progression import save_meta_progress, grant_instant_spoils
from continuations import available
from table_music import chime
import room_art as art
import indoor
from village_green import direction

ENTER = pg.Rect(810,544,216,38)
EXIT = pg.Rect(42,32,172,46)
WAIT = pg.Rect(990,32,248,46)
DO = pg.Rect(907,592,298,61)
POSITIONS = (167,453,765,1073)
PLACES = ("Cozinha de Zu","Oficina de K-7","Campanário","Tenda de Nilo",
          "Agência do Alecrim","Estufa do Hortelino","Cantina do Mandacaru","Câmara do Geada")
PEOPLE = ("Vó Zu","K-7","Dona Cida","Nilo","Alecrim","Hortelino","Mandacaru","Geada")
ROUTINES = (("assando pão","preparando café"),("afinando o motor","captando sinais"),
            ("polindo o bronze","vigiando a torre"),("arrumando a banca","abrindo a feira"),
            ("separando provas","lendo os arquivos"),("regando as mudas","recolhendo o orvalho"),
            ("enchendo cantis","rondando o posto"),("guardando sementes","conferindo o gelo"))
# Bancada diurna e noturna de cada morador na ordem de TOOLS.
STATIONS = ((0,2),(1,2),(0,2),(0,1),(0,1),(0,1),(1,0),(1,2))
# A sequência usa os três objetos físicos da sala, numerados da esquerda para a direita.
JOBS = (
    ("Pão de batata","O forno apagou, meu bem. Busca a receita no caderno. O resto a gente faz junto.",
     ("Forno","Caderno","Masseira"),(2,3,1),("A receita pede batata e uma pitada de açúcar.","A massa cresceu até a borda.","Cheiro de pão na casa inteira!")),
    ("Faísca de volta","DIAGNÓSTICO. Correia frouxa. Desligue o dínamo antes de pegar a chave.",
     ("Ferramentas","Dínamo","Rádio"),(2,1,3),("Motor desligado. Sem risco de choque.","Correia esticada. Ligue o rádio.","COCORICÓ. Teste de sinal concluído.")),
    ("O bronze rachado","Uma nota está rouca. Experimente o sino pequeno primeiro e deixe o grave por último.",
     ("Grave","Médio","Agudo"),(3,2,1),("O agudo voltou.","O médio respondeu.","Agora o grave alcança a Alameda.")),
    ("Remendo de luar","A bolsa da Zu abriu no fundo. Ache a linha, corte o pano e costure o bolso.",
     ("Tecido","Máquina","Carretel"),(3,1,2),("Linha de linho, forte e fina.","Um quadrado de pano azul.","O bolso voltou a guardar sementes.")),
    ("A mancha roxa","A chuva apagou o endereço. Examine a carta, compare com o mapa e arquive a pista.",
     ("Carta","Arquivo","Mapa"),(1,3,2),("Duas gotas roxas na dobra.","As gotas coincidem com a estrada da feira.","Prova guardada. Nada de acusar a Zu sem motivo.")),
    ("Berço de folhas","Semente primeiro, rega depois. A luz entra por último, que o sol não espera por nós.",
     ("Regador","Sementes","Claraboia"),(2,1,3),("A terra cobriu a semente.","A água assentou a terra.","Um brotinho abriu duas folhas!")),
    ("Água pro Espinho","Abra a bomba e encha o cantil. Só uma gota pro cacto, senão ele reclama.",
     ("Bomba","Cantil","Espinho"),(1,2,3),("A água voltou a correr.","Cantil cheio.","Espinho não disse nada. Gostou.")),
    ("Reserva de inverno","Primeiro o gelo. Depois o termômetro. Guarde as mudas antes que descongelem.",
     ("Termômetro","Armário","Gelo"),(3,1,2),("Gelo novo na serpentina.","Dois graus. Até eu senti frio.","Mudas protegidas da geada.")),
)
# A casa guarda a pista. O campanário guarda os dois desafios da praça.
SONGS = (("Ensaio da praça",(1,2,3,2)),("Vigília das lanternas",(3,1,2,3,1)),
         ("O assobio no forro",(2,1,3)))
NOTES = ("Grave","Médio","Agudo")


def restored(meta,i):
    return meta["vila_jobs"][i]==5


def returned(g):
    return available(g.meta,"home") and "arrival" in g.meta["home"]


def routine(i,night,t):
    # A pausa em cada ponta é a hora de trabalhar, antes de voltar à porta.
    phase=(t/(10+i%4)+i*.21+.5*night)%1
    k=max(-1,min(1,1.6*math.sin(math.tau*phase)))
    return round(k*59), abs(k)<1, .25<phase<.75


class Room:
    def __init__(self, place):
        self.place=place
        self.slot=0
        self.floor,self.stops=indoor.layout(place)
        self.worker,_=indoor.layout(place)
        self.worker.pos.update(5,5)
        self.goal=None
        self.message=""
        self.song=None
        self.played=0
        self.clock=0.
    def near(self):
        return not self.floor.path and self.floor.pos.distance_to(self.stops[self.slot])<3.2

    def walk(self,index):
        self.slot=max(0,min(3,index))
        self.floor.go(self.stops[self.slot])
        self.message=""

    def update(self,v,g,dt):
        self.clock+=dt
        d=direction(g)
        self.floor.step(d,dt*(12 if d else 26))
        if not self.floor.path:
            closest=min(range(4),key=lambda j:self.floor.pos.distance_to(self.stops[j]))
            if closest!=self.slot:
                self.slot=closest
                self.message=""
        goal=self.worker_position(v,g)
        if goal!=self.goal:
            self.worker.go(goal)
            self.goal=goal
        self.worker.step(pg.Vector2(),dt*9)

    def worker_position(self,v,g):
        if (self.slot==0 or self.song is not None or self.clock%12>8 or
            not g.settings.get("animations_enabled",True)):
            return (5,5)
        x,y=self.stops[1+STATIONS[self.place][v.night]]
        return x-4,y

    def event(self,v,g,e):
        k=e.key if e.type==pg.KEYDOWN else None
        p=g.to_virtual_pos(e.pos) if e.type==pg.MOUSEBUTTONDOWN and e.button==1 else (-1,-1)
        if k in (pg.K_ESCAPE,pg.K_v) or EXIT.collidepoint(p):
            if self.song is not None:
                self.song=None
                self.played=0
                self.walk(0)
            else:
                v.room=None
                v.message=""
            return
        if k in (pg.K_t,pg.K_e) or WAIT.collidepoint(p):
            if self.song is None:
                v.time=0. if v.night else 40.
                self.message=""
            return
        if k in (pg.K_LEFT,pg.K_RIGHT) and not direction(g):
            self.walk(self.slot+(-1 if k==pg.K_LEFT else 1))
        elif k in (pg.K_RETURN,pg.K_SPACE,pg.K_f) or DO.collidepoint(p):
            if self.near():
                self.act(v,g)
            else:
                self.walk(self.slot)
        elif 106<p[1]<526:
            j=min(range(4),key=lambda i:abs(POSITIONS[i]-p[0]))
            bank=indoor.BASE+self.floor.project(self.stops[j])
            if p[1]<250 or (abs(p[0]-bank.x)<93 and bank.y-195<p[1]<bank.y+8):
                self.walk(j)
            elif (pg.Vector2(p)-indoor.BASE-self.floor.project(self.worker.pos)).length()<65:
                self.walk(0)
            else:
                self.floor.go(self.floor.unproject(p,-indoor.BASE))
                self.message=""

    def secret(self,g):
        if returned(g):
            return "Tonico • Essa risca perto da janela é tua altura. A de baixo é do Sete. Ele insistiu em medir até a antena."
        if available(g.meta,"well"):
            return "Fita • Em 18 de julho de 1983, Sete gravou o ruído do moinho. Entre os estalos, Zu chama os dois pro café."
        return "Bilhete • Zu, se a fita engasgar, assobia duas vezes. Nosso Sete reconhece até quando eu erro a nota. — Tonico"

    def gauge(self,g):
        step=g.meta["vila_jobs"][self.place]
        if (self.place,step,self.slot) not in ((1,3,3),(6,2,2),(7,2,1)):
            return None
        if not g.settings.get("animations_enabled",True):
            return 0.
        return math.sin(self.clock*2.6)

    def info(self,v,g):
        i,j=self.place,self.slot
        title,request,items,order,lines=JOBS[i]
        step=g.meta["vila_jobs"][i]
        if self.song is not None:
            name,seq=SONGS[self.song]
            if not j:
                return name,"Escolha uma nota com as setas ou clique nela. Repita a sequência da esquerda para a direita.","Ir à primeira nota"
            score="   •   ".join(("["+NOTES[n-1]+"]") if k==self.played else NOTES[n-1] for k,n in enumerate(seq))
            return name,score,f"Tocar {NOTES[j-1]}"
        if step==0:
            return title,request if not j else f"Fale com {PEOPLE[i]} para descobrir o que precisa de conserto.","Ajudar" if not j else "Ir conversar"
        if step<4:
            target=order[step-1]
            if self.gauge(g) is not None:
                verb={1:"Sintonizar",6:"Fechar a válvula",7:"Travar a temperatura"}[i]
                return title,"Confirme quando o ponteiro estiver entre as marcas da faixa verde.",verb
            if i==3 and step==3 and not v.night and j==target:
                return title,"Nilo • Confiro o fio prateado à luz da lua. Vamos esperar o anoitecer?","Anoitecer"
            clue=f"Próximo passo  •  {items[target-1]}"
            return f"{title}   {step-1}/3",clue,"Usar "+items[j-1] if j else "Ir ao objeto"
        if step==4:
            return title+"   3/3",f"Volte até {PEOPLE[i]} para terminar a restauração.","Concluir  •  +15 Espólios" if not j else "Voltar ao morador"
        if i==2:
            event=int(v.night)
            return SONGS[event][0],"Cida • Vamos ensaiar? A melodia muda ao anoitecer. A primeira apresentação de cada período rende 10 Espólios.","Tocar novamente" if event in g.meta["vila_songs"] else "Participar"
        if i==0:
            if 2 in g.meta["vila_songs"]:
                return "O fundo falso",self.secret(g),"Ouvir o assobio"
            if "tape" not in g.meta["village"]:
                return title,"Zu • Guarde a fita 01 na entrada da casa. Tem um segredo entre as dobras.","Voltar à rua"
            if not v.night:
                return title,"Zu • Quando a casa fica quieta, o caderno assobia. Volte à noite e examine a capa.","Esperar anoitecer"
            return "Uma costura na capa","Há três riscos no caderno. O do meio é o mais gasto. Uma fita está presa por baixo.","Abrir caderno" if j==2 else "Ir ao caderno"
        return title+"   •   Restaurado",lines[order.index(j)] if j else "A casa ganhou uma nova pintura. Obrigado por cuidar dela!","Voltar à rua"

    def act(self,v,g):
        i,j=self.place,self.slot
        jobs=list(g.meta["vila_jobs"])
        step=jobs[i]
        title,_,items,order,lines=JOBS[i]
        if self.song is not None:
            if not j:
                self.walk(1)
                return
            chime(g,j-1)
            seq=SONGS[self.song][1]
            if seq[self.played]!=j:
                self.played=0
                self.message="Nota diferente. Recomece pelo "+NOTES[seq[0]-1]+"."
                return
            self.played+=1
            self.message=""
            if self.played<len(seq):
                return
            event=self.song
            self.song=None
            self.played=0
            self.walk(0)
            data=dict(g.meta)
            if event not in data["vila_songs"]:
                data["vila_songs"]=data["vila_songs"]+[event]
                if event!=2:
                    grant_instant_spoils(data,10)
                g.meta=save_meta_progress(data)
                self.message="Apresentação completa! +10 Espólios. A praça ganhou luzes."
            else:
                self.message="Cida • Até a Alameda ouviu!"
            if event==2:
                self.message=self.secret(g)
            return
        if step==5:
            if i==2:
                self.song=int(v.night)
            elif i==0 and "tape" in g.meta["village"]:
                if 2 in g.meta["vila_songs"]:
                    self.song=2
                elif not v.night:
                    v.time=40.
                    self.message=""
                    return
                elif j!=2:
                    self.walk(2)
                    return
                else:
                    self.song=2
            else:
                v.room=None
                return
            self.walk(1)
            return
        if step in (0,4) and j:
            self.walk(0)
            return
        if 0<step<4:
            target=order[step-1]
            if not j:
                self.walk(target)
                return
            if j!=target:
                self.message="Ainda não. Primeiro procure "+items[target-1]+"."
                return
            if i==3 and step==3 and not v.night:
                v.time=40.
                self.message="Agora dá para ver a linha prateada. Use a máquina."
                return
            gauge=self.gauge(g)
            if gauge is not None and abs(gauge)>.36:
                self.message="Quase! Confirme no centro da faixa verde."
                return
            self.message=lines[step-1]+("   •   Agora "+items[order[step]-1] if step<3 else "   •   Volte ao morador.")
            if i==2:
                chime(g,j-1)
        jobs[i]+=1
        data=dict(g.meta,vila_jobs=jobs)
        if step==4:
            grant_instant_spoils(data,15)
            self.message="Restauração concluída! +15 Espólios. Veja a nova fachada ao sair."
        g.meta=save_meta_progress(data)
        g.sfx.play("level_up" if step==4 else "pickup")


    def draw(self,v,g):
        s,f=g.screen,g.menu_fonts
        mouse=g.get_virtual_mouse()
        i=self.place
        pad=g.gamepad.using_gamepad
        step=g.meta["vila_jobs"][i]
        moving=g.settings.get("animations_enabled",True)
        t=v.time if moving else 0
        night=v.night
        indoor.paint(self,v,g,t)
        frame(s,pg.Rect(25,16,1230,81),art.THEMES[i][2])
        button(s,EXIT,f["body"],("Parar" if self.song is not None else "Rua")+(" [B]" if pad else " [Esc]"),EXIT.collidepoint(mouse))
        text(s,f["h2"],PLACES[i].upper(),620,44,GOLD)
        text(s,f["small"],"WASD ou clique   •   ← → bancadas    •    "+("A" if pad else "Enter")+"   Interagir    •    "+("Noite" if night else "Dia"),620,73,FADE)
        if self.song is None:
            button(s,WAIT,f["body"],("Amanhecer" if night else "Anoitecer")+(" [R3]" if pad else " [E]"),WAIT.collidepoint(mouse))
        else:
            text(s,f["hud"],f"Notas  {self.played}/{len(SONGS[self.song][1])}",1115,55,MINT)
        walking=bool(self.floor.path)
        names=(PEOPLE[i],)+(NOTES if self.song is not None else JOBS[i][2])
        for j,x in enumerate(POSITIONS):
            box=pg.Rect(x-112,119,224,44)
            hot=j==self.slot
            color=GOLD if hot else FADE
            frame(s,box,color)
            text(s,f["body"],names[j],x,141,color,204)
            if hot:
                pg.draw.polygon(s,GOLD,[(x-10,168),(x+10,168),(x,179)])
        gauge=self.gauge(g)
        if gauge is not None:
            frame(s,pg.Rect(459,461,362,54),GOLD)
            s.fill(FADE,(490,486,300,5))
            s.fill(MINT,(586,478,108,21))
            s.fill(art.INK,(636+round(gauge*150),470,10,35))
            s.fill(PAPER,(638+round(gauge*150),472,6,31))
        title,body,action=self.info(v,g)
        if not self.near() and not walking:
            action='Aproximar'
        frame(s,pg.Rect(32,530,1216,169),MINT if step==5 else GOLD)
        text(s,f["hud"],title,66,563,GOLD,555,True)
        status="Restaurado" if step==5 else "Restauração   •   15 Espólios"
        text(s,f["small"],status,748,563,MINT)
        paragraph(s,f["body"],self.message or body,452,608,776,PAPER,23)
        button(s,DO,f["body"],"Caminhando..." if walking else action+(" [A]" if pad else " [Enter]"),not walking and DO.collidepoint(mouse))
        pg.mouse.set_cursor(pg.SYSTEM_CURSOR_HAND if EXIT.collidepoint(mouse) or DO.collidepoint(mouse) or (self.song is None and WAIT.collidepoint(mouse)) or 106<mouse[1]<526 else pg.SYSTEM_CURSOR_ARROW)
