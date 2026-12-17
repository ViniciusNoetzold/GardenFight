"""Perigos e objetivos obrigatórios das ondas da História."""
import pygame

from ground_enemies import HazardZone
from pixel_art import COL_CREAM, COL_GOLD, COL_GREEN_LIGHT, COL_OUTLINE, draw_text_outlined

RULES = (
    ("hold", "Defenda o galinheiro dentro do círculo", "Galinheiro", "root_spike", 5.7),
    ("valve", "Feche as válvulas de esporos com a interação", "Válvula", "root_spike", 4.9),
    ("shot", "Acerte os alvos suspensos", "Alvo", "acid", 4.8),
    ("valve", "Feche os registros das fornalhas", "Registro", "fire", 4.5),
    ("jump", "Salte e alcance os sinos das raízes", "Sino", "acid", 4.4),
    ("dash", "Atravesse os selos lunares com o dash", "Selo", "arcane_pillar", 4.2),
    ("hold", "Fique no terminal até sincronizar", "Terminal", "arcane_pillar", 4.1),
)
LEGACY_OBJECTIVES = ("escort", "survive", "ice", "crates")


class BattleObjective:
    def __init__(self, game, wave, mission):
        self.world = 6 if game.quest.route == "zero" else game.stage_index
        self.kind, self.hint, self.name, self.hazard, self.interval = RULES[self.world]
        if mission=="ice":
            self.hazard="ice"
        if mission in LEGACY_OBJECTIVES:
            self.kind = None
        if self.world == 0:
            self.positions = (420,)
        elif wave == 1:
            self.positions = (960,)
        else:
            pairs = ((520,1390),(1350,430),(670,1450),(1490,570))
            self.positions = pairs[wave-2]
        if self.kind and wave >= 4:
            self.positions += (1350,) if self.world == 0 else (1130,)
        self.hold_time = (2.8 + wave*.24) if self.world==0 else 1.55 + wave*.13
        self.step = 0
        self.held = 0.
        self.clock = 4.7 if (self.world==0 and wave>=4) or (self.world==5 and wave==1) else 3.4
        if self.world==5 and wave==1:
            self.interval = 5.2
        self.sequence = 0

    @property
    def blocked(self):
        return self.kind is not None and self.step<len(self.positions)

    def dump(self):
        return {"step":self.step, "held":self.held, "clock":self.clock, "sequence":self.sequence}

    def restore(self, data):
        if not isinstance(data, dict):
            return
        self.step = min(len(self.positions), max(0,int(data.get("step",0))))
        self.held = min(self.hold_time, max(0.,float(data.get("held",0.))))
        self.clock = max(1.0,min(self.interval,float(data.get("clock",self.clock))))
        self.sequence = max(0,int(data.get("sequence",0)))

    def position(self, game):
        x = self.positions[self.step]
        floor = game._find_safe_floor_y(x)
        lift = {"shot":220, "jump":116, "dash":42}.get(self.kind,42)
        return x, floor-lift

    def target(self, game):
        x,y = self.position(game)
        return pygame.Rect(x-23,y-25,46,50)

    def advance(self, game):
        x,y = self.position(game)
        self.step += 1
        if self.world == 2 and self.blocked:
            game.quest.say("K-7: A carapaça rachou! Acerte o outro alvo.", 2.2)
        if self.world==2 and not self.blocked:
            game.quest.say("Alvos derrubados. Blindagem exposta!",2.5)
        self.held = 0.
        game.spawn_burst(x,y,[COL_GOLD,COL_GREEN_LIGHT],count=8)
        game.sfx.play("pickup")
        game.checkpoint()

    def interact(self, game):
        if not self.blocked or self.kind!="valve":
            return False
        x,y = self.position(game)
        if abs(game.player_x-x)>90 or abs(game.player_y-42-y)>90:
            return False
        self.advance(game)
        return True

    def hit(self, game, rect):
        if self.blocked and self.kind=="shot" and self.target(game).colliderect(rect):
            self.advance(game)
            return True
        return False

    def dash(self, game, start, end):
        if not self.blocked or self.kind!="dash" or start==end:
            return
        x,y = self.position(game)
        if min(start,end)-44<=x<=max(start,end)+44 and abs(game.player_y-42-y)<100:
            self.advance(game)

    def update(self, game, dt):
        if self.blocked:
            x,y = self.position(game)
            player_y = game.player_y-42
            distance = abs(game.player_x-x)
            if self.kind=="hold":
                if distance < (140 if self.world==0 else 74) and abs(player_y-y)<72 and game.on_ground:
                    self.held += dt
                    if self.held>=self.hold_time:
                        self.advance(game)
            elif self.kind=="jump" and distance<56 and abs(player_y-y)<39 and not game.on_ground:
                self.advance(game)
        if self.world==3 and self.kind=="valve" and not self.blocked:
            return
        if not (game.wave_pending_spawns or game.minions or self.blocked or game.quest.blocked):
            return
        self.clock -= dt
        if self.clock > 0:
            return
        x = max(125,min(game.WORLD_W-125,round(game.player_x/24)*24))
        if self.world==0:
            x = (605,235)[self.sequence%2]
        elif self.world==3:
            x = (390,960,1530)[self.sequence%3]
        elif self.world==4:
            x = max(125,min(game.WORLD_W-125,x+(155 if self.sequence%2 else -115)))
            if game.campaign_wave==5:
                game.shake_timer = max(game.shake_timer,.25)
                game.shake_intensity = max(game.shake_intensity,5)
        if self.world==6 and self.blocked and self.kind=="hold":
            terminal = self.positions[self.step]
            x = terminal + (155 if self.sequence%2 else -155)
        width = (110,120,162,165,140,102,108)[self.world]
        height = 92 if self.hazard=="root_spike" else 28
        game.hazard_zones.append(HazardZone(self.hazard,x,game._find_safe_floor_y(x),width=width,
                                            height=height,duration=1.65,telegraph=1.2))
        self.sequence += 1
        self.clock = self.interval

    def draw(self, game, surface):
        if not self.blocked:
            return
        x,y = self.position(game)
        color = COL_GOLD
        if self.kind=="hold":
            radius = 140 if self.world==0 else 74
            rect = pygame.Rect(x-radius,y+34,2*radius,16)
            pygame.draw.ellipse(surface,COL_OUTLINE,rect,5)
            pygame.draw.ellipse(surface,color,rect,2)
            pygame.draw.rect(surface,COL_OUTLINE,(x-30,y+18,60,7))
            pygame.draw.rect(surface,color,(x-28,y+20,round(56*self.held/self.hold_time),3))
        elif self.kind=="shot":
            target = self.target(game)
            pygame.draw.line(surface,COL_OUTLINE,(x,target.top-27),target.midtop,5)
            pygame.draw.rect(surface,COL_OUTLINE,target,border_radius=8)
            pygame.draw.rect(surface,color,target,3,border_radius=8)
            pygame.draw.circle(surface,color,(x,y),9,3)
        elif self.kind=="jump":
            pygame.draw.polygon(surface,COL_OUTLINE,[(x-24,y+14),(x-13,y-18),(x+13,y-18),(x+24,y+14)])
            pygame.draw.arc(surface,color,(x-24,y-18,48,42),0,3.15,4)
        elif self.kind=="dash":
            pygame.draw.ellipse(surface,COL_OUTLINE,(x-24,y-49,48,98),7)
            pygame.draw.ellipse(surface,color,(x-24,y-49,48,98),3)
            pygame.draw.lines(surface,color,False,[(x-6,y-10),(x+6,y),(x-6,y+10)],3)
        else:
            pygame.draw.rect(surface,COL_OUTLINE,(x-21,y-30,42,60))
            pygame.draw.circle(surface,color,(x,y-7),13,3)
            pygame.draw.line(surface,color,(x-11,y+4),(x+10,y-17),4)
        text = self.name.upper()
        if self.kind=="valve":
            text += " [R1]" if game.gamepad.using_gamepad else " [F]"
        draw_text_outlined(surface,text,game.font_small,COL_CREAM,(x,y-59),center=True,offset=1)
