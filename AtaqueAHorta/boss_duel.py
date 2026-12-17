"""Sequências de combate da campanha. Os retângulos anunciados também resolvem o dano."""
import pygame
import danger_cues
from pixel_art import COL_CREAM, COL_GOLD, COL_GREEN_LIGHT, draw_text_outlined

# Vida, nome do especial e sequência por fase.
# M marca o jogador, J cobre o chão, G fecha uma grade, E espelha o deslocamento,
# P antecipa o deslocamento, L atinge uma faixa local do chão.
PROFILES = {
    "orchard": (1.52,"Pêndulo das seis", ("EM","LGE","EPJ")),
    "radish":   (1.55,"Apito do cabo",        ("L","LM","LM")),
    "carrot":   (1.70,"Marcha das raízes",    ("M","ML","MJM")),
    "shiitake": (1.50,"Nuvem de esporos",     ("M","MJ","MJ")),
    "broccoli": (1.55,"Cerco da estufa",      ("G","GL","GJG")),
    "knight":   (1.52,"Salto do cavaleiro",   ("J","JL","JM")),
    "onion":    (1.50,"Choro em cascata",     ("P","PM","PJE")),
    "chili":    (1.52,"Rastro de pimenta",    ("L","PL","PL")),
    "pepper":   (1.50,"Fornalha",             ("JL","JG","JGM")),
    "yam":      (1.48,"Escavação",            ("M","ML","MG")),
    "potato":   (1.48,"Abalo sísmico",        ("J","JJ","JMJ")),
    "countess": (1.48,"Baile de espinhos",    ("G","GP","GP")),
    "eggplant": (1.50,"Espelho real",         ("GE","GM","GPG")),
    "trapo":    (1.48,"Acerto de contas",     ("PM","GJ","PGJ")),
    "zero":     (1.60,"Memória corrompida",   ("MG","PJ","JGP")),
    "melon":    (1.65,"Última colheita",      ("JM","GJ","GJM")),
}


def floors(game):
    edges = {0,game.WORLD_W}
    for platform in game.platforms:
        if getattr(platform,"solid",True):
            edges.update((platform.rect.left,platform.rect.right))
    edges = sorted(edges)
    return [(a,b,int(game._find_safe_floor_y((a+b)//2,0))) for a,b in zip(edges,edges[1:])]


class Duel:
    def __init__(self,game,kind):
        from meta_progression import FormStats
        self.stats = FormStats(kind)
        self.kind = kind
        self.multiplier,self.name,self.patterns = PROFILES[kind]
        self.floors = floors(game)
        self.phase = 0
        self.state = "wait"
        self.timer = 1.85 if game.stage_index<2 else 1.45
        self.zones = []
        self.round = 0
        self.previous = int(game.player_x)
        self.mini = bool(game.quest.fight and not game.quest.route)

    @property
    def exposed(self):
        return self.state=="open"

    def _mark(self,g):
        move = self.pattern[self.step]
        self.state = "warn"
        self.jump = move in "JL"
        self.timer = self.lead = (1.10,.96,.86)[self.phase] + (.10 if self.mini else 0)
        x = round(g.player_x)
        self.zones = []
        if self.jump:
            left,right = (0,g.WORLD_W) if move=="J" else (x-280,x+280)
            for lo,hi,y in self.floors:
                a,b = max(lo,left),min(hi,right)
                if a<b:
                    self.zones.append(pygame.Rect(a,y-66,b-a,66))
        else:
            if move=="P":
                x += int(max(-105,min(105,g.player_vx*.24)))
            if move=="E" and self.step:
                x = max(30,min(g.WORLD_W-30,2*x-self.previous))
            x = max(30,min(g.WORLD_W-30,x))
            self.previous = x
            columns = range(-6,7) if move=="G" else (0,)
            width = 128 if move=="G" else 174+14*self.phase
            for i in columns:
                center = x+i*400
                zone = pygame.Rect(center-width//2,108,width,g.GROUND_Y-108)
                if zone.right>0 and zone.left<g.WORLD_W:
                    self.zones.append(zone)
        g.sfx.play(danger_cues.SOUNDS["sweep" if self.jump else "arcane_pillar"])

    def update(self,g,dt,hitbox):
        if g.quest.comfort or not (g.boss_alive or g.quest.split):
            self.zones.clear()
            self.state = "wait"
            return
        if g.quest.split:
            fraction = sum(m.hp for m in g.minions if hasattr(m,"piece"))/g.boss_max_hp
        else:
            fraction = g.boss_hp/g.boss_max_hp
        phase = 2 if fraction<=.25 else int(g.quest.split or g._is_boss_enraged())
        if phase>self.phase:
            self.stats.finish(g,self.phase)
            self.phase = phase
            if self.state=="wait":
                self.timer = min(self.timer,.45)
        self.timer -= dt
        if self.timer<=0:
            if self.state=="wait":
                if (g.quest.dash and not g.quest.split) or g.quest.hidden:
                    return
                self.pattern = self.patterns[self.phase]
                if self.round%2 and self.phase and self.kind in ("eggplant","trapo","zero","melon"):
                    self.pattern = self.pattern[::-1]
                self.step = 0
                self._mark(g)
            elif self.state=="warn":
                self.stats.attacks+=1
                self.state = "strike"
                self.timer = .22 if self.jump else .32
                self.hit = False
                g.sfx.play("elite_spawn")
            elif self.state=="strike":
                self.zones.clear()
                self.step += 1
                if self.step<len(self.pattern):
                    self._mark(g)
                else:
                    self.state = "open"
                    self.timer = (1.55,1.35,1.2)[self.phase]
                    g.boss_attack_timer = max(g.boss_attack_timer,self.timer+.12)
                    self.round += 1
            else:
                self.state = "wait"
                self.timer = (3.1,2.4,1.8)[self.phase]+(.6 if self.mini else 0)
        if (self.state=="strike" and not self.hit and g.invuln_timer<=0
                and hitbox.collidelist(self.zones)!=-1):
            if g.dash_timer > 0:
                g._perfect_dodge()
                return
            self.hit = True
            zone = self.zones[hitbox.collidelist(self.zones)]
            g._apply_player_hit(dict(kind="sweep" if self.jump else "arcane_pillar",
                                     width=1120 if self.jump else zone.width, lead=self.lead,
                                     duration=.22 if self.jump else .32))

    def draw(self,s):
        if self.state not in ("warn","strike"):
            return
        warning = self.state=="warn"
        for rect in self.zones:
            if warning:
                kind = "sweep" if self.jump else "arcane_pillar"
                marker = (rect.centerx,rect.bottom-34) if rect.width>56 else None
                danger_cues.area(s,rect,kind,self.timer/self.lead,marker)
                continue
            shade = pygame.Surface(rect.size,pygame.SRCALPHA)
            shade.fill((245,44,29,160))
            s.blit(shade,rect)
            pygame.draw.rect(s,(255,79,57),rect,3)
            if self.jump:
                for x in range(rect.left,rect.right-19,20):
                    pygame.draw.polygon(s,(255,180,69),[(x,rect.bottom),(x+10,rect.top),(x+20,rect.bottom)])
            else:
                pygame.draw.line(s,COL_CREAM,rect.midtop,rect.midbottom,6)

    def hud(self,s,font,x,y):
        if self.state=="wait":
            return
        color = COL_GREEN_LIGHT if self.exposed else COL_GOLD
        if self.exposed:
            text = "BRECHA   •   +30% DE DANO"
        else:
            if self.state=="strike":
                hint = "IMPACTO"
            elif self.jump:
                hint = "PULE AGORA" if self.timer<=.45 else "PREPARE O PULO"
            else:
                hint = "SAIA DA MARCA"
            text = f"{self.name.upper()}   {self.step+1}/{len(self.pattern)}   •   {hint}"
        rect = pygame.Rect(0,0,font.size(text)[0]+32,30)
        rect.center = x,y
        pygame.draw.rect(s,(32,18,25),rect,border_radius=5)
        pygame.draw.rect(s,color,rect,2,border_radius=5)
        draw_text_outlined(s,text,font,color,rect.center,center=True,offset=1)
        if self.state=="warn":
            pygame.draw.rect(s,COL_GOLD,(rect.x,rect.bottom+1,int(rect.width*self.timer/self.lead),4))
