"""Ensaios isolados da campanha. Guarda o perigo fatal, nunca uma partida inteira."""
from functools import lru_cache
import math
import movement
import random
import pygame as pg
import danger_cues as cues
from ground_enemies import HazardZone
from herbarium import frame, text, button, GOLD, MINT, FADE, PAPER
from orchard_art import young_seven
from pixel_art import crop_and_scale

AFTER = pg.Rect(378,658,524,44)
MAP = pg.Rect(66, 84, 300, 31)
SHOP = pg.Rect(310, 458, 322, 49)
BACK = pg.Rect(56, 39, 163, 43)
ACTION = pg.Rect(907, 585, 291, 60)
INK = (22, 17, 38)
FLOOR = 455
# Nome, largura, altura, aviso, duração, instrução.
LESSONS = {
    "ice": ("Gelo",165,28,1.2,1.65,"Saia do hexágono antes que os cristais subam."),
    "root_spike": ("Raízes", 110, 115, .85, .6, "Saia do contorno antes de a raiz brotar."),
    "acid": ("Poça ácida", 180, 28, .95, 1.8, "Atravesse a borda. A poça continua ativa depois do aviso."),
    "fire": ("Chão em chamas", 154, 42, .9, 1.1, "Corra para fora da área laranja e espere o fogo apagar."),
    "arcane_pillar": ("Pilar arcano", 174, 360, 1.1, .32, "Use o dash para atravessar a coluna. Pular aqui não resolve."),
    "sweep": ("Varredura", 1120, 66, 1.1, .22, "Pule quando faltarem cerca de 0,3 s. Espere a onda passar."),
    "projectile": ("Disparo", 44, 44, .65, .45, "Saia da trajetória da seta ou atravesse o disparo com dash."),
    "contact": ("Investida", 100, 72, .8, .48, "Pule pouco antes do impacto ou use o dash para sair do alvo."),
}
DIALOGUE = (
    "K-7 • Encontrei uma fita do seu avô. Ele também errava o salto.",
    "TONICO • Sete, apague essa parte. Eu tropecei no regador!",
    "K-7 • Pedido recusado. Foi aí que aprendi a esperar o aviso.",
    "TONICO • Então guarde a risada também. É a melhor parte.",
)


def clean(raw):
    if not isinstance(raw, dict) or not isinstance(raw.get("kind"), str) or raw["kind"] not in LESSONS:
        return {}
    kind = raw["kind"]
    def number(key, default, lo, hi):
        value = raw.get(key)
        return max(lo, min(hi, value)) if type(value) is int or (type(value) is float and math.isfinite(value)) else default
    _, w, h, lead, duration, _ = LESSONS[kind]
    return dict(kind=kind, vx=number("vx",0,-22,22), vy=number("vy",9,-22,22), width=int(number("width", w, 20, 1920)),
                height=int(number("height", h, 14, 950)), lead=number("lead", lead, .05, 6),
                duration=number("duration", duration, .05, 12), world=int(number("world", 0, 0, 6)))


def record(g, source):
    if isinstance(source, HazardZone):
        data = dict(kind=source.kind, width=source.width, height=source.height,
                    lead=source.lead or .8, duration=source.initial_duration)
    elif isinstance(source, dict):
        data = source
    else:
        data = dict(kind=source or "contact")
    world = g.stage_index+1 if g.selected_mode=="CAMPAIGN" and not g.quest.route else 0
    g.meta["last_danger"] = clean(dict(data, world=world))


@lru_cache(1)
def workshop():
    s = pg.Surface((320, 180))
    s.fill(INK)
    rng = random.Random(7)
    for x in range(0,320,10):
        for y in range(30,119,10):
            s.fill((23, 39+rng.randrange(4), 58), (x,y,9,9))
    for x in (26,67,253,294):
        s.fill("#192138",(x-4,30,8,85))
        s.fill("#40536a",(x-3,30,2,85))
        for y in (43,68,90):
            s.fill("#67839a",(x-4,y,8,2))
    for x in (43,277):
        for r in (19,13,9):
            pg.draw.circle(s,"#38536a",(x,78),r,2)
        for j in range(8):
            a=j*math.pi/4
            pg.draw.line(s,"#38536a",(x,78),(x+23*math.cos(a),78+23*math.sin(a)),3)
    for x in range(320):
        y=int(35+9*abs(math.sin(x*.043)))
        s.fill("#101a30",(x,y,1,2))
        if x%18==0:
            s.fill("#5aa39d",(x-1,y+2,3,4))
            s.fill("#98ffdd",(x,y+3,1,2))
    for x in range(0,320,16):
        s.fill("#3d5669",(x,114,15,6))
        s.fill("#8dcbc4",(x,114,15,1))
        s.fill("#24304b",(x+1,117,12,2))
    return pg.transform.scale(s,(1280,720))


class Training:
    def __init__(self,g):
        self.saved = clean(g.meta.get("last_danger"))
        self.keys = list(LESSONS)
        if self.saved:
            self.keys.insert(0,"last")
        self.index = 0
        self.hero = crop_and_scale(g.player_img_right,70)
        self.hero_left = pg.transform.flip(self.hero, True, False)
        self.guide = crop_and_scale(young_seven(),77)
        self.choose(0)

    def choose(self,delta):
        self.index = (self.index+delta)%len(self.keys)
        key = self.keys[self.index]
        self.data = self.saved if key=="last" else clean({"kind":key})
        self.kind = self.data["kind"]
        self.results = []
        self.state = "ready"
        self.reset()

    def reset(self):
        self.x, self.y, self.vy = 640., float(FLOOR), 0.
        self.zone = None
        self.rect = None
        self.vx = self.dash = self.timer = 0.
        self.jump_pending = False
        self.direction = 1
        self.used = self.hit = False

    def start(self):
        if self.state=="active":
            return
        if len(self.results)==3:
            self.results.clear()
        self.reset()
        d = self.data
        self.zone = HazardZone(self.kind,640,FLOOR,d["width"],d["height"],d["duration"],d["lead"])
        self.state = "active"

    def event(self,g,e):
        click = g.to_virtual_pos(e.pos) if e.type==pg.MOUSEBUTTONDOWN and e.button==1 else None
        key = e.key if e.type==pg.KEYDOWN else None
        if key in (pg.K_ESCAPE,pg.K_v) or (click and BACK.collidepoint(click)):
            return True
        if self.state!="active":
            if key in (pg.K_LEFT,pg.K_a,pg.K_RIGHT,pg.K_d):
                self.choose(-1 if key in (pg.K_LEFT,pg.K_a) else 1)
            elif click and 492<=click[1]<=548:
                self.choose(-1 if click[0]<640 else 1)
            elif key in (pg.K_RETURN,pg.K_f,pg.K_SPACE) or (click and ACTION.collidepoint(click)):
                self.start()
        elif key in (pg.K_SPACE,pg.K_RETURN,pg.K_UP,pg.K_w) and self.y==FLOOR:
            self.jump_pending = True
        elif not self.dash and key in (pg.K_LEFT,pg.K_a,pg.K_RIGHT,pg.K_d):
            self.direction = -1 if key in (pg.K_LEFT,pg.K_a) else 1
        elif key in (pg.K_LSHIFT,pg.K_RSHIFT,pg.K_r,pg.K_x) and not self.used:
            self.used = True
            self.dash = movement.DASH_DURATION
        return False

    def update(self,g,dt):
        if self.state!="active":
            return
        z = self.zone
        self.timer += dt
        keys = pg.key.get_pressed()
        move = int(keys[pg.K_d] or keys[pg.K_RIGHT])-int(keys[pg.K_a] or keys[pg.K_LEFT])
        if not move and g.gamepad.is_connected():
            move=g.gamepad.get_combat_state()["move_dir"]
        dashing = self.dash > 0
        if dashing:
            self.vx = 0.
            self.x += self.direction*movement.DASH_SPEED*min(dt,self.dash)
            self.dash = max(0.,self.dash-dt)
            self.vy = 0.
        else:
            if move:
                self.direction = move
            self.vx = movement.steer(self.vx, move*movement.RUN_SPEED, dt)
            self.x += self.vx*dt
            if self.jump_pending:
                self.vy = -810.
                self.jump_pending = False
            self.vy += 1850*dt
            self.y = min(FLOOR,self.y+self.vy*dt)
            if self.y==FLOOR:
                self.vy=0.
        self.x=max(80,min(1200,self.x))
        if self.kind in ("contact","sweep") and not z.warned:
            g.sfx.play(cues.SOUNDS["sweep"])
            z.warned=True
        z.update(dt,g.sfx)
        danger = z.get_rect()
        if self.kind=="projectile":
            # Reconstrói o trecho da trajetória ao redor do ponto de impacto.
            vx,vy=self.data["vx"],self.data["vy"]
            if abs(vx)+abs(vy)<1:
                vy=9
            steps=(self.data["duration"]*.18-z.duration)*60
            danger.center=(round(640+vx*steps), round(FLOOR-39+vy*steps))
        self.rect = danger
        if z.is_damaging and not dashing and danger.colliderect(pg.Rect(self.x-13,self.y-66,26,54)):
            self.hit=True
        if z.expired or self.hit:
            self.results.append(not self.hit)
            self.state="result"
            g.sfx.play("hit" if self.hit else "perfect_dodge")

    def draw(self,g):
        s,f = g.screen,g.menu_fonts
        mouse=g.get_virtual_mouse()
        s.blit(workshop(),(0,0))
        button(s,BACK,f["body"],"Voltar [Esc]",BACK.collidepoint(mouse))
        text(s,f["h2"],"OFICINA K-7    /    TREINO DE ESQUIVA",640,48,MINT)
        saved = self.keys[self.index]=="last"
        world = self.data["world"]
        title = ("Última derrota"+(f"  •  Mundo {world}" if world else "") if saved else "Ensaio livre")
        text(s,f["body"],title,640,84,GOLD)
        text(s,f["body"],f"Acertos   {sum(self.results)} / 3",1094,57,PAPER)
        z=self.zone
        active=self.state=="active"
        if active:
            if self.kind in ("contact","sweep","projectile"):
                kind="sweep" if self.kind=="contact" else self.kind
                r=self.rect or z.get_rect()
                if z.telegraph:
                    cues.area(s,r,kind,z.telegraph/z.lead)
                    if kind=="projectile":
                        pg.draw.line(s,(121,184,190),r.center,(640,FLOOR-39),2)
                    vertical=kind=="projectile" and abs(self.data["vy"])>=abs(self.data["vx"])
                    direction=self.data["vy" if vertical else "vx"]
                    cues.badge(s,kind,(r.centerx,max(142,r.top-22)),z.telegraph/z.lead,
                               facing=-1 if direction<0 else 1,vertical=vertical)
                else:
                    pg.draw.rect(s,cues.COLORS[kind],r,5)
                    pg.draw.line(s,GOLD,r.midleft,r.midright,7)
            else:
                z.draw(s,self.timer)
        s.blit(self.hero if self.direction>0 else self.hero_left,self.hero.get_rect(midbottom=(round(self.x),round(self.y))))
        if active:
            status=f"{z.telegraph:.2f} s" if z.telegraph else "PERIGO"
        elif self.results:
            status="Tente outra vez" if self.hit else "Esquiva limpa!"
        else:
            status="Sem custo  •  Sem perder vidas"
        text(s,f["hud"],status,640,214,GOLD if self.hit else MINT)
        frame(s,pg.Rect(48,492,1184,55),(76,108,131))
        text(s,f["hud"],LESSONS[self.kind][0],640,519,GOLD)
        text(s,f["body"],"A / D   •   mover" if active else "<   Anterior",186,519,PAPER)
        text(s,f["body"],"Espaço pula   •   Shift dá dash" if active else "Próximo   >",1056,519,PAPER)
        s.blit(self.guide,(65,579))
        text(s,f["body"],DIALOGUE[len(self.results)],171,590,MINT,705,True)
        text(s,f["body"],LESSONS[self.kind][-1],171,626,PAPER,710,True)
        label = "Em treino" if active else "Nova série" if len(self.results)==3 else "Treinar [Enter]"
        button(s,ACTION,f["body"],label,not active and ACTION.collidepoint(mouse))
        text(s,f["small"],"Controle   •   A pula   /   X dá dash   /   B volta",640,686,FADE)
        pg.mouse.set_cursor(pg.SYSTEM_CURSOR_HAND if BACK.collidepoint(mouse) or ACTION.collidepoint(mouse) else pg.SYSTEM_CURSOR_ARROW)
