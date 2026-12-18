"""Faixas de abertura da fita e lembranças das oito ilhas."""
import math
import pygame as pg
import dialogue_acting as acting
from herbarium import frame, text, paragraph, button, GOLD, PAPER, MINT, FADE

SCENES=(
    ("Ruído na semente",("K-7","Desliguei o receptor. A terra continua transmitindo."),
     ("DEFENSOR","Se eu encostar a pá aqui…"),("K-7","É isso! O sinal sobe pelo cabo. Me leva até o Canteiro Zero.")),
    ("A chamada de 1986",("NARRAÇÃO","Uma faixa desbotada balança sob o palco. A arquibancada está vazia."),
     ("MELANCIÃO","Na minha época o povo batia palma de pé!"),("DEFENSOR","Vó disse que era porque você quebrou os bancos.")),
    ("Dezoito de julho",("K-7","Arquivo de 1983. Imagem perdida. Ainda ouço os lampiões."),
     ("DEFENSOR","O Vô numerava os vidros com carvão. Olha ali, no primeiro."),("K-7","Se acendermos o varal na ordem certa, dá pra seguir a gravação.")),
    ("A outra face",("DEFENSOR","No fim da fita tem duas batidas. Toc, toc."),
     ("K-7","Vira a fita. Agora escuta o tempo entre elas."),("NARRAÇÃO","Lá embaixo, no poço da Vila, alguém responde antes da segunda batida.")),
    ("Lugar à mesa",("VÓ ZU","O portão gemeu duas vezes. Sete, busca outra cadeira."),
     ("K-7","E esse barulho dentro do sino?"),("VÓ ZU","É o Badalo Teimoso. Quando eu tocar a valsa, responde no tempo dele.")),
    ("A sede do moinho",("VÔ TONICO","O poço secou e a roda ficou girando. Guardou até a última gota."),
     ("K-7","Tem um verso preso nos dentes da roda."),("VÔ TONICO","Solta a água pela comporta livre. A Roda de Lodo vai ter que cantar.")),
    ("A barraca sem sombra",("DETETIVE ALECRIM","Três barracas. Só uma mariposa encosta na água."),
     ("DEFENSOR","A vendedora escondeu a chave debaixo da asa?"),("DETETIVE ALECRIM","Ela guarda o segundo verso. Quando a Dama do Luar abrir as asas, olha o reflexo.")),
    ("Antes da meia-noite",("VÓ ZU","Quando a raiz bebe a lua, a asa abre a porta da rua."),
     ("VÔ TONICO","O relógio daqui engole a última sílaba. Foi assim que eu perdi a estação."),
     ("K-7","Vou repetir o som pelo rádio. Devolve a nota ao contrário quando o Relojoeiro chamar.")),
)
GIFTS=(("Casca do Zero","Escudo inicial"),("Faixa de 1986","+1 vida máxima (até 9)"),
       ("Pavio do varal","+3 sementes"),("Carretel do poço","+25 de Ultimate"),
       ("Colher da valsa","+90 XP iniciais"),("Manivela de cobre","+4 águas"),
       ("Broche de luar","+2 sementes e +2 águas"),("Válvula rubra","+15 de Ultimate e +45 XP"))
EQUIP=pg.Rect(450,605,425,59)
REPLAY=pg.Rect(249,605,184,59)
NEXT=pg.Rect(916,601,275,58)
SKIP=pg.Rect(82,601,220,58)

def earned(meta,i):
    from continuations import milestones
    return type(i) is int and 0<=i<8 and all(milestones(meta)[:i+2])

def equip(g,i):
    if not earned(g.meta,i):
        return
    from meta_progression import save_meta_progress
    g.meta=save_meta_progress(dict(g.meta,keepsake=-1 if g.meta["keepsake"]==i else i))
    g.sfx.play("pickup")

def bonus(g):
    i=g.meta.get("keepsake",-1)
    if g.selected_mode!="CAMPAIGN" or not earned(g.meta,i):
        return
    if i==0:
        g.has_shield=True
    elif i==1:
        g.lives=g.max_lives=min(9,g.max_lives+1)
    elif i in (2,5,6):
        g.garden_seeds=min(9,g.garden_seeds+{2:3,5:0,6:2}[i])
        g.garden_water=min(9,g.garden_water+{2:0,5:4,6:2}[i])
    else:
        g.xp+=90 if i==4 else 45 if i==7 else 0
        g.super_charge=min(100,g.super_charge+(25 if i==3 else 15 if i==7 else 0))

def footer(g,i,opened):
    s,f=g.screen,g.menu_fonts
    pad=g.gamepad.using_gamepad
    current=g.meta.get("keepsake",-1)
    ready=earned(g.meta,i)
    label="Retirar" if current==i else "Equipar"
    button(s,REPLAY,f["body"],"Cena [X]" if pad else "Cena [R]",opened)
    button(s,EQUIP,f["body"],(label+(" [Y]  " if pad else " [E]  ")+GIFTS[i][0]) if ready else "Conclua para ganhar a lembrança",ready)
    info=GIFTS[i][1] if ready else "Escolha uma ilha com as setas ou o mouse"
    equipped=GIFTS[current][0] if earned(g.meta,current) else "nenhuma"
    text(s,f["small"],info+"    •    Nova História    /    Lembrança equipada: "+equipped,640,686,FADE)

class Intro:
    def __init__(self,g,i,launch):
        self.i=i
        self.launch=launch
        self.line=0
        self.speak(g)

    def speak(self,g):
        self.clock=0.
        self.who,self.line_text=SCENES[self.i][self.line+1]
        self.portrait=g._portrait(self.who)
        if self.who in ("DETETIVE ALECRIM","K-7"):
            self.portrait=pg.transform.flip(self.portrait,True,False)
        self.beat=acting.mood("island",self.line,self.line_text)
        g.dialogue_voice.begin(self.who,self.line_text)

    def update(self,g,dt):
        self.clock+=dt
        g.dialogue_voice.update(self.clock,34,g.settings)

    def event(self,menu,g,e):
        k=e.key if e.type==pg.KEYDOWN else None
        if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
            p=g.to_virtual_pos(e.pos)
            k=pg.K_RETURN if NEXT.collidepoint(p) else pg.K_ESCAPE if SKIP.collidepoint(p) else None
        if k not in (pg.K_RETURN,pg.K_SPACE,pg.K_ESCAPE):
            return
        g.dialogue_voice.stop()
        self.line+=1
        if k!=pg.K_ESCAPE and self.line<3:
            self.speak(g)
            return
        menu.intro=None
        if self.launch:
            from continuations import launch
            launch(menu,g)

    def draw(self,g):
        from after_atlas import vista,emblem
        s,f=g.screen,g.menu_fonts
        t=self.clock if g.settings.get("animations_enabled",True) else 0
        s.fill((18,14,34))
        drift=round(30*(1-math.exp(-t*.55)))
        s.blit(pg.transform.scale(vista(self.i),(1280+2*drift,615+drift)),(-drift,-60-drift//2))
        sprite=emblem(g,self.i,int(t*4))
        sprite=pg.transform.scale_by(sprite,195/max(sprite.get_size()))
        s.blit(sprite,sprite.get_rect(center=(640,262+round(9*math.sin(3*t)))))
        for j in range(44):
            s.fill(GOLD,((j*97+round(t*15))%1280,85+int((j*59-t*22)%320),3,3))
        frame(s,pg.Rect(0,0,1280,78),GOLD)
        text(s,f["h2"],SCENES[self.i][0],640,39,GOLD)
        frame(s,pg.Rect(50,412,1180,274),MINT)
        moving=g.settings.get("animations_enabled",True)
        face=acting.tile(self.who,self.portrait,self.beat,t,t*34<len(self.line_text),
                         g.player_skin_id,animate=moving)
        dx,dy=acting.gesture(self.beat,t)
        frame(s,pg.Rect(85,435,152,141),GOLD)
        s.blit(face,face.get_rect(center=(161+dx//3,505-dy//3)))
        text(s,f["hud"],self.who,715,453,MINT)
        paragraph(s,f["hud"],self.line_text,715,518,877,PAPER,34)
        button(s,SKIP,f["body"],"Pular [B]" if g.gamepad.using_gamepad else "Pular [Esc]",False)
        text(s,f["body"],f"FITA   {self.i+1:02}     •     {self.line+1} / 3",640,631,FADE)
        button(s,NEXT,f["body"],"Avançar [A]" if g.gamepad.using_gamepad else "Avançar [Enter]",True)
