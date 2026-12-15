"""Mapa da campanha e pontos de retomada independentes do save manual."""
import math
import random
import json
import os
import orchard
import village
import pygame

from story_data import SCENES
import phase_stars as stars
from garden_quest import available
from trail_events import NAMES, grant, offer
from campaign_map import PHASES, WAVES, phase_number
from pixel_art import (COL_GOLD, COL_CREAM, COL_MUTED, COL_GREEN_LIGHT, COL_OUTLINE,
                       crop_and_scale, draw_text_outlined, draw_pixel_button, draw_wooden_panel)

PATH = "campanha.json"


def slot(data):
    return data["stage_index"]*3 + phase_number(data["campaign_wave"])-1


INK = (60, 39, 28)
HIDDEN = (569,504)
NODES = ((189,334),(482,307),(806,349),(1111,284))
FORKS = (((335,207),(337,322),(349,438)), ((658,207),(649,322),(648,438)))


def hidden_point(side,u):
    x = side[0]+(HIDDEN[0]-side[0])*u
    y = side[1]+(HIDDEN[1]-side[1])*(1-(1-u)**3)
    if side==NODES[2]:
        y += 16*math.sin(u*math.pi)
    return round(x),round(y)


def hit(point, mouse, radius):
    return math.dist(point,mouse) < radius


def along(a,b,u):
    lower = max(a[1],b[1]) > 400
    if lower and a[1] > b[1]:
        a,b,u = b,a,1-u
    dx = 1-(1-u)**2 if lower else u
    dy = u**2 if lower else u
    return (a[0]+(b[0]-a[0])*dx,
            a[1]+(b[1]-a[1])*dy + (0 if lower else 8*math.sin(u*math.tau)))


def stamp(s,point,index,t):
    x,y = point
    def block(dx,dy,w,h,color):
        pygame.draw.rect(s,color,(x+dx,y+dy,w,h))
    if index == 0:
        for k in (-1,1):
            pygame.draw.line(s,(194,124,64),(x-16,y+12+k*5),(x+16,y+12-k*5),5)
        for dx in (-10,0,10):
            h = int(17+4*math.sin(t*8+dx)) + (7 if dx==0 else 0)
            block(dx-5,7-h,10,h,(253,99,36))
            block(dx-3,13-h,6,h-6,COL_GOLD)
    elif index == 1:
        for a,b,w,h in ((-12,-16,24,6),(-12,-12,6,6),(6,-12,6,12),(-3,-2,12,6),(-3,2,6,6),(-3,12,6,6)):
            block(a,b,w,h,COL_GOLD)
    elif index == 2:
        block(-15,-9,30,18,COL_CREAM)
        block(-10,-14,20,30,COL_CREAM)
        for dx in (-11,4):
            block(dx,-4,7,8,INK)
            block(dx,11,3,6,INK)
        block(-3,5,6,4,INK)
    elif index == 3:
        block(-15,-5,30,21,(199,134,68))
        block(-9,1,18,10,INK)
        for i in range(5):
            block(-20+i*8,-15,8,14,COL_CREAM if i%2 else (227,74,46))
        block(-18,11,36,5,COL_GOLD)
    elif index == 4:
        block(-18,-12,36,28,(174,90,61))
        for dx in (-16,2):
            block(dx,-14,14,25,COL_CREAM)
            for j in (-8,-2,4):
                block(dx+2,j,10,2,(151,96,58))
    else:
        block(-17,11,34,5,COL_CREAM)
        block(-11,5,22,6,COL_GOLD)
        dy = round(2*math.sin(t*4))
        pygame.draw.polygon(s,(128,241,209),[(x,y-20+dy),(x+10,y-9+dy),(x,y+2+dy),(x-10,y-9+dy)])
        block(-3,-14+dy,4,7,COL_CREAM)


def parchment(game, world):
    """Papel, trilhas e vegetação desenhados em meia resolução, sem mexer no RNG da partida."""
    rng = random.Random(192+world)
    s = pygame.Surface((640,360))
    s.fill((29,21,24))
    for i in range(13):
        x = i*51
        pygame.draw.rect(s,(52,34,29),(x,0,49,360))
        for _ in range(55):
            a,b = x+rng.randrange(49),rng.randrange(360)
            pygame.draw.line(s,rng.choice(((44,29,27),(62,41,30))),(a,b),(a,b+rng.randrange(4,60)))
    paper = pygame.Rect(23,54,594,222)
    pygame.draw.rect(s,(23,17,19),paper.move(4,6))
    pygame.draw.rect(s,(145,95,52),paper.inflate(4,4))
    base = [(230,197,132),(211,198,137),(228,177,118),(215,156,109),(199,168,125),(196,168,155)][world]
    for y in range(paper.top,paper.bottom):
        for x in range(paper.left,paper.right):
            d = min(x-23,616-x,y-54,275-y)
            shade = rng.randint(-5,5) - max(0, 15-d)*4
            if (x-23)%148 < 2:
                shade -= 14
            s.set_at((x,y), tuple(max(0,v+shade) for v in base))
    ink = ((131,88,49),(74,94,51),(141,65,43),(124,56,40),(102,71,51),(89,57,87))[world]
    pygame.draw.rect(s,ink,paper.inflate(-10,-10),1)
    pygame.draw.line(s,ink,(35,81),(604,81))
    for x in (36,604):
        for y in (65,265):
            pygame.draw.circle(s,INK,(x,y),4)
            pygame.draw.circle(s,(247,201,111),(x-1,y-1),2)
    # Pequenos bosques, cercas e canteiros nas bordas.
    for cx,cy in ((65,108),(245,243),(398,110),(528,236),(574,248)):
        for n in range(11):
            x,y = cx+rng.randint(-22,22),cy+rng.randint(-8,8)
            h = rng.randrange(8,17)
            pygame.draw.line(s,ink,(x,y),(x,y+5),2)
            if world==0:
                pygame.draw.line(s,ink,(x,y),(x,y-h),1)
                for j in (2,5,8):
                    pygame.draw.lines(s,ink,False,[(x-3,y-j-3),(x,y-j),(x+3,y-j-3)])
            elif world in (2,3):
                pygame.draw.lines(s,ink,False,[(x-7,y+4),(x,y-h),(x+7,y+4)])
                pygame.draw.line(s,ink,(x-3,y-h+6),(x+3,y-h+6))
            elif world==4:
                pygame.draw.lines(s,ink,False,[(x-3,y+4),(x-3,y-h),(x+3,y-h),(x+3,y+4)])
            else:
                for j in (0,4,8):
                    pygame.draw.lines(s,ink,False,[(x-4,y-j),(x,y-h//2-j),(x+4,y-j)])
            pygame.draw.line(s,ink,(x-4,y+6),(x+5,y+6))
    for _ in range(85):
        x,y = rng.randrange(35,598),rng.randrange(88,266)
        pygame.draw.lines(s,(161,119,75),False,[(x-2,y-1),(x,y+1),(x+2,y-2)])
    captions = [pygame.Rect(x-57,y+34,114,27) for pair in FORKS for x,y in pair]
    def trail(a,b):
        last = a
        for n in range(101):
            x,y = along(a,b,n/100)
            if math.dist(last,(x,y)) >= 12 and not any(box.collidepoint(x,y) for box in captions):
                pygame.draw.circle(s,INK,(round(x/2),round(y/2)),2)
                last = x,y
    for i,pair in enumerate(FORKS):
        for node in pair:
            trail(NODES[i],node)
            trail(node,NODES[i+1])
    trail(NODES[2],NODES[3])
    return pygame.transform.scale(s,(1280,720))


class StoryMenu:
    def __init__(self, game):
        try:
            with open(PATH, encoding="utf8") as file:
                self.data = json.load(file)
            if not isinstance(self.data, dict) or not isinstance(self.data.get("starts"), dict):
                raise ValueError
        except (OSError, ValueError):
            self.data = {"starts": {}, "last": None}
        legacy = game.save_summary
        if not self.data.get("last") and legacy and legacy.get("selected_mode") == "CAMPAIGN" and not legacy.get("route"):
            self.data["last"] = dict(legacy, campaign_wave=legacy.get("campaign_wave",1), xp_level=legacy.get("xp_level",1), campaign_phase=legacy.get("campaign_phase","WAVES"))
        self.village = None
        self.orchard = None
        self.maps = {}
        self.book = False
        self.four = [pygame.Rect(278+i*237,624,226,52) for i in range(4)]
        self.mist = pygame.Surface((312,354),pygame.SRCALPHA)
        rng = random.Random(401)
        for _ in range(98):
            pygame.draw.circle(self.mist,(246,225,187,rng.randint(80,153)),
                               (rng.randrange(49,263),rng.randrange(49,305)),rng.randrange(28,50))
        self.secret_node = pygame.Rect(918, 475, 267, 47)
        self.icons = [crop_and_scale(cfg["frames"][0], 33) for cfg in game.boss_configs]
        self.bosses = [crop_and_scale(cfg["frames"][0], 92) for cfg in game.boss_configs]

        self.tabs = [pygame.Rect(325+i*151,21,141,58) for i in range(6)]
        self.buttons = {"back":pygame.Rect(65,624,196,52),"diary":pygame.Rect(270,624,200,52),
                        "resume":pygame.Rect(820,624,395,52)}
        self.options = [pygame.Rect(286+i*315,624,299,52) for i in range(3)]
        self.actions = [pygame.Rect(286+i*471,624,456,52) for i in range(2)]

    def write(self, game, data, entry=False):
        if data.get("route"):
            if data["route"]=="orchard" and data.get("scene") in orchard.SCENES and not data.get("line"):
                idx = orchard.SCENES.index(data["scene"])
                self.data.setdefault("orchard_starts",{})[str(idx)] = dict(data,lives=data["max_lives"])
            if data["route"]=="zero" and entry and data["campaign_wave"] in (1,3,5):
                phase = phase_number(data["campaign_wave"])-1
                self.data.setdefault("zero_starts",{})[str(phase)] = dict(data,lives=data["max_lives"])
            self.data[data["route"]] = data
        else:
            idx = slot(data)
            if entry and data["campaign_wave"] == WAVES[idx%3][0] and data["campaign_phase"] == "WAVES":
                start = dict(data, lives=data["max_lives"])
                previous = self.data["starts"].get(str(idx))
                if not previous or start["xp_level"] > previous["xp_level"]:
                    self.data["starts"][str(idx)] = start
            if data["campaign_phase"] == "BOSS" and not data.get("fight") and not data.get("merchant") and not data.get("after"):
                bosses = self.data.setdefault("bosses", {})
                if data["boss_hp"] == game.boss_max_hp or str(idx//3) not in bosses:
                    bosses[str(idx//3)] = dict(data, lives=data["max_lives"], boss_hp=game.boss_max_hp)
            self.data["last"] = data
            self.data["furthest"] = max(idx, self.data.get("furthest", 0))
        try:
            with open(PATH+".tmp","w",encoding="utf8") as f:
                json.dump(self.data, f, ensure_ascii=False)
            os.replace(PATH+".tmp", PATH)
        except OSError:
            game.quest.say("Não foi possível salvar a campanha.", 5)

    def unlock_world(self, game):
        if game.stage_index >= 5 or game.quest.route:
            return
        idx = (game.stage_index+1)*3
        self.data["furthest"] = max(idx,self.data.get("furthest",0))
        data = game._run_data()
        for key in ("remaining","guide","crates","elites_left","mission_left"):
            data.pop(key, None)
        data.update(stage_index=game.stage_index+1, campaign_wave=1, campaign_phase="WAVES",
                    lives=game.max_lives, trail=None, fight=None, merchant=False)
        previous = self.data["starts"].get(str(idx))
        if not previous or data["xp_level"] >= previous["xp_level"]:
            self.data["starts"][str(idx)] = data
        self.write(game, self.data.get("last") or data)

    def limit(self, game):
        last = self.data.get("last")
        return 17 if game.meta["campaign_clear"] else max(self.data.get("furthest", 0), slot(last) if last else 0)

    def open(self, game):
        self.village = None
        self.orchard = None
        self.elapsed = 0
        self.book = False
        self.walk = None
        self.frames = [crop_and_scale(img,60) for img in game.player_anims["right"]["walk"]]
        self.hero = crop_and_scale(game.player_img_right, 66)
        last = self.data.get("last")
        self.focus = slot(last) if last else self.limit(game)
        self.world = self.focus//3
        self.fork = None
        self.choice = 0
        game.selected_mode = "CAMPAIGN"
        game.input_active = False
        game.state = "STORY_MAP"

    def crossroads(self, g):
        self.open(g)
        self.focus = slot(g._run_data())
        self.world = self.focus//3
        self.fork = self.focus%3
        if g.map_event not in range(len(self.routes(g)[0])):
            g.map_event = None
        self.choice = g.map_event or 0
        self.action = 0
        g.path_pending = True
        g.checkpoint(entry=True)

    def routes(self,g):
        if self.fork==2 and stars.secret(g,self.world):
            return FORKS[1]+(HIDDEN,), self.four
        return FORKS[self.fork-1],self.options

    def choose(self, g, choice):
        if self.fork and g.path_pending and choice in range(len(self.routes(g)[0])) and self.walk is None:
            self.choice = g.map_event = choice
            self.action = 0
            g.checkpoint()

    def confirm(self,g,action):
        if not self.fork or g.map_event is None or self.walk is not None:
            return
        items = offer(g,self.fork,self.choice)[1]
        if action in range(len(items)) and items[action][1]:
            self.action = action
            self.walk = 0
            g.sfx.play("click")

    def update(self,g,dt):
        if self.village:
            self.village.update(g,dt)
            return
        self.elapsed += dt
        if self.walk is None:
            return
        self.walk += dt
        if self.walk < .85 and g.settings.get("animations_enabled",True):
            return
        self.walk = None
        if not grant(g,self.fork,self.choice,self.action):
            return
        g.path_pending = False
        g.star_result = None
        g.map_event = None
        g.sfx.play("level_up")
        g.state = "PLAYING"
        self.fork = None
        g.checkpoint()
        if g.campaign_wave == 3:
            if g.stage_index == 0:
                g._scene("coop")
            elif f"hint{g.stage_index+1}" in SCENES:
                g._scene(f"hint{g.stage_index+1}")

    def select(self, g, index):
        if not 0 <= index <= self.limit(g):
            return
        world, phase = divmod(index,3)
        g.star_result = None
        start = self.data["starts"].get(str(index))
        g.state = "PLAYING"
        if start:
            g.continue_saved_game(dict(start, path_pending=False, map_event=None, fresh_phase=True))
        else:
            g._init_run_state(show_story=False)
            g.stage_index = world
            g._start_campaign_wave(WAVES[phase][0], record=False)
        if phase:
            self.crossroads(g)
        else:
            g._open_story_cutscene(world)
            g.checkpoint(entry=True)

    def zero_open(self,g,row):
        return available(g.meta,"zero") and (row==0 or str(row) in self.data.get("zero_starts",{})
                                             or bool(stars.mask(g,17+row)))

    def play_row(self,g):
        if self.page==6:
            if not self.zero_open(g,self.row):
                return
            if self.row==0:
                g.start_challenge("zero")
            else:
                saved = self.data.get("zero_starts",{}).get(str(self.row))
                if saved:
                    g.continue_saved_game(dict(saved,fresh_phase=True))
                else:
                    # Fases concluídas em versões que ainda não guardavam entradas do Canteiro Zero.
                    g.start_challenge("zero")
                    g.dialogue_voice.stop()
                    g.state="PLAYING"
                    g._start_campaign_wave(WAVES[self.row][0])
        else:
            i = 3*self.page+self.row
            if i>self.limit(g):
                return
            self.select(g,i)
        self.book = False

    def event(self, g, event):
        if self.village:
            self.village.event(self,g,event)
            return
        if self.orchard is None and not self.book and self.fork is None and (
                (event.type==pygame.KEYDOWN and event.key==pygame.K_v) or
                (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and village.ENTRY.collidepoint(g.to_virtual_pos(event.pos)))):
            self.village=village.Village()
            g.sfx.play("click")
            return
        if self.orchard is not None:
            orchard.menu_event(self,g,event)
            return
        if not self.book and not self.fork and (
                (event.type==pygame.KEYDOWN and event.key in (pygame.K_9,pygame.K_o)) or
                (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and orchard.BUTTON.collidepoint(g.to_virtual_pos(event.pos)))):
            self.orchard=0
            g.sfx.play("click")
            return
        if self.book:
            if event.type==pygame.KEYDOWN:
                k = event.key
                if k in (pygame.K_ESCAPE,pygame.K_r):
                    self.book = False
                elif k in (pygame.K_RETURN,pygame.K_SPACE):
                    self.play_row(g)
                elif k in (pygame.K_LEFT,pygame.K_RIGHT):
                    self.page = (self.page+(1 if k==pygame.K_RIGHT else -1))%7
                elif k in (pygame.K_UP,pygame.K_DOWN):
                    self.row = (self.row+(1 if k==pygame.K_DOWN else -1))%3
            elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                pos = g.to_virtual_pos(event.pos)
                if stars.CLOSE.collidepoint(pos):
                    self.book=False
                elif stars.PREV.collidepoint(pos):
                    self.page=(self.page-1)%7
                elif stars.NEXT.collidepoint(pos):
                    self.page=(self.page+1)%7
                for j,box in enumerate(stars.ROWS):
                    if box.collidepoint(pos):
                        self.row=j
                        self.play_row(g)
            return
        if not self.fork and ((event.type==pygame.KEYDOWN and event.key==pygame.K_r) or
                (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and stars.BOOK.collidepoint(g.to_virtual_pos(event.pos)))):
            self.page,self.row = self.world,self.focus%3
            self.book=True
            return
        if self.walk is not None:
            return
        detail = self.fork and g.map_event is not None
        if detail:
            items = offer(g,self.fork,self.choice)[1]
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP,pygame.K_LEFT,pygame.K_DOWN,pygame.K_RIGHT):
                    self.action = (self.action+1)%len(items)
                elif event.key in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_1,pygame.K_2):
                    self.confirm(g,{pygame.K_1:0,pygame.K_2:1}.get(event.key,self.action))
                elif event.key == pygame.K_ESCAPE:
                    g.map_event = None
                    g.checkpoint()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = g.to_virtual_pos(event.pos)
                if self.buttons["back"].collidepoint(pos):
                    g.map_event = None
                    g.checkpoint()
                for i,box in enumerate(self.actions[:len(items)]):
                    if box.collidepoint(pos):
                        self.confirm(g,i)
            return
        action = None
        if event.type == pygame.KEYDOWN:
            key = event.key
            if not self.fork and key in (pygame.K_7,pygame.K_8):
                g.enter_challenge("zero" if key == pygame.K_7 else "melon")
                return
            if key == pygame.K_ESCAPE:
                g._go_to_menu()
                return
            if self.fork:
                if key in (pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT):
                    self.choice = (self.choice+(-1 if key in (pygame.K_UP,pygame.K_LEFT) else 1))%len(self.routes(g)[0])
                if key in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_1,pygame.K_2,pygame.K_3,pygame.K_4):
                    self.choose(g, {pygame.K_1:0,pygame.K_2:1,pygame.K_3:2,pygame.K_4:3}.get(key,self.choice))
                return
            if key in (pygame.K_UP, pygame.K_DOWN, pygame.K_TAB):
                self.world = (self.world+(-1 if key==pygame.K_UP else 1))%6
                self.focus = self.world*3
            if key in (pygame.K_LEFT,pygame.K_RIGHT):
                self.focus = self.world*3 + (self.focus%3 + (1 if key==pygame.K_RIGHT else -1))%3
            if key in (pygame.K_RETURN,pygame.K_SPACE):
                self.select(g,self.focus)
            action = {pygame.K_j:"diary",pygame.K_c:"resume",pygame.K_b:"boss"}.get(key)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = g.to_virtual_pos(event.pos)
            if not self.fork and self.secret_node.collidepoint(pos):
                route = {0:"melon",5:"zero"}.get(self.world)
                if available(g.meta,route):
                    g.enter_challenge(route)
                    return
            if self.fork:
                points,buttons = self.routes(g)
                for i,point in enumerate(points):
                    if hit(point,pos,36 if i==3 else 45) or buttons[i].collidepoint(pos):
                        self.choose(g,i)
                        return
                if self.buttons["back"].collidepoint(pos):
                    g._go_to_menu()
                return
            if hit(HIDDEN,pos,31) and stars.secret(g,self.world) and self.world*3+2<=self.limit(g):
                self.select(g,self.world*3+2)
                self.choose(g,3)
                return
            for i,rect in enumerate(self.tabs):
                if rect.collidepoint(pos):
                    self.world,self.focus = i,i*3
                    return
            for i,pair in enumerate(FORKS):
                next_index = self.world*3 + i+1
                if next_index <= self.limit(g):
                    for j,point in enumerate(pair):
                        if hit(point,pos,40):
                            self.select(g,next_index)
                            self.choose(g,j)
                            return
            for i,point in enumerate(NODES[:3]):
                if hit(point,pos,55) or pygame.Rect(point[0]-114,point[1]+50,228,52).collidepoint(pos):
                    self.select(g,self.world*3+i)
                    return
            action = next((k for k,r in self.buttons.items() if r.collidepoint(pos)),None)
            if hit(NODES[3],pos,74):
                action = "boss"
        if action == "back":
            g._go_to_menu()
        elif action == "diary":
            g.open_encyclopedia("STORY_MAP","DIARY")
        elif action == "resume" and self.data.get("last"):
            g.continue_saved_game(self.data["last"])
        elif action == "boss" and str(self.world) in self.data.get("bosses",{}):
            g.continue_saved_game(dict(self.data["bosses"][str(self.world)],replay_boss=True))
            g._scene(f"pre{self.world+1}")

    def draw(self,g):
        if self.village:
            self.village.draw(self,g)
            return
        if self.orchard is not None:
            orchard.page(self,g)
            return
        s = g.screen
        if self.world not in self.maps:
            self.maps[self.world] = parchment(g,self.world)
        s.blit(self.maps[self.world],(0,0))
        mouse = g.get_virtual_mouse()
        limit = self.limit(g)
        def text(value,font,x,y,color=COL_CREAM):
            draw_text_outlined(s,value,font,color,(x,y),center=True,offset=1)
        def token(point,r,fill,edge):
            x,y = point
            pygame.draw.circle(s,(101,60,33),(x+3,y+6),r+3)
            pygame.draw.circle(s,INK,point,r+3)
            pygame.draw.circle(s,edge,point,r)
            pygame.draw.circle(s,fill,point,r-4)
        def label(value,x,y,ink=INK):
            img = g.font_body.render(value, True, ink)
            s.blit(img,img.get_rect(center=(x,y)))
        hand = False
        cfg = g.boss_configs[self.world]
        detail = self.fork and g.map_event is not None
        animated = g.settings.get("animations_enabled",True)
        t = self.elapsed if animated else 0
        if self.book:
            stars.ledger(self,g)
            return
        hand = not self.fork and stars.BOOK.collidepoint(mouse)
        pygame.draw.rect(s,(36,27,30),stars.BOOK,border_radius=6)
        pygame.draw.rect(s,COL_GOLD if hand else (139,100,65),stars.BOOK,2,border_radius=6)
        shortcut = "X" if g.gamepad.using_gamepad else "R"
        text(f"ESTRELAS   {stars.total(g)}/63"+(f"  [{shortcut}]" if not self.fork else ""),g.font_hud,170,38,COL_GOLD)
        text("MAPA DA HISTÓRIA  4.4.0",g.font_small,170,63)
        for i,rect in enumerate(self.tabs):
            active = self.world==i
            hover = rect.collidepoint(mouse) and not self.fork
            hand |= hover
            pygame.draw.rect(s,(76,53,32) if active else (29,26,28),rect,border_radius=5)
            pygame.draw.rect(s,COL_GOLD if active or hover else (107,83,54),rect,2,border_radius=5)
            icon = self.icons[i]
            s.blit(icon,icon.get_rect(center=(rect.x+25,rect.centery)))
            text(f"MUNDO {i+1}",g.font_small,rect.x+88,rect.centery,COL_GOLD if active else COL_CREAM if limit>=3*i else COL_MUTED)
        label(f"MUNDO {self.world+1}     /     {cfg['map_name'].upper()}",640,141)
        label(f"Diário   {len(g.meta['pages'])}/6",170,141)
        label(f"Provas   {len(g.meta['proofs'])}/18",1106,141)
        if stars.secret(g,self.world) and self.world*3+2<=limit:
            for side in (NODES[1],NODES[2]):
                prev = side
                for n in range(1,81):
                    pos = hidden_point(side,n/81)
                    if pos[1]>side[1]+109 and math.dist(prev,pos)>12:
                        prev = pos
                        pygame.draw.circle(s,INK,pos,4)
                        pygame.draw.circle(s,COL_GOLD,pos,2)
            hover = hit(HIDDEN,mouse,31) and self.fork in (None,2) and not detail
            hand |= hover
            token(HIDDEN,26,(46,57,37),COL_GOLD if hover or self.choice==3 else (197,151,83))
            text("4",g.font_h2,*HIDDEN,COL_GOLD)
        for i,pair in enumerate(FORKS):
            for j,pt in enumerate(pair):
                if j==0 and self.world*3+i+1 > limit:
                    s.blit(self.mist,(pair[1][0]-115+int(7*math.sin(t+i)),170))
                active = self.fork==i+1
                can_choose = active or (not self.fork and self.world*3+i+1 <= limit)
                hover = can_choose and not detail and hit(pt,mouse,40)
                hand |= hover
                chosen = hover or (active and j==self.choice)
                token(pt,35 if chosen else 29, (42,55,45) if j==0 else (82,40,26),
                      COL_GOLD if chosen else (197,151,83))
                if self.world*3+i+1 <= limit:
                    stamp(s,pt,3*i+j,t)
                    label(NAMES[i][j],pt[0],pt[1]+47)
                else:
                    text("?",g.font_h2,*pt,COL_MUTED)
        preview = self.focus
        for i,(x,y) in enumerate(NODES[:3]):
            idx = self.world*3+i
            locked = idx>limit
            hover = not locked and not self.fork and (hit((x,y),mouse,55) or pygame.Rect(x-114,y+50,228,52).collidepoint(mouse))
            hand |= hover
            active = (i == self.fork-1 and self.walk is None) if self.fork else hover or self.focus==idx
            token((x,y),46,(78,59,43) if locked else (33,64,50),COL_GOLD if active else (149,113,70) if locked else (139,210,116))
            if active and not locked:
                hero = self.hero
                s.blit(hero,hero.get_rect(center=(x,y)))
            elif self.fork and i==self.fork:
                text(str(i+1),g.font_h2,x,y,COL_GOLD)
            elif locked:
                pygame.draw.circle(s,(195,154,102),(x,y-6),12,5)
                pygame.draw.rect(s,(195,154,102),(x-17,y-4,34,24),border_radius=3)
                pygame.draw.circle(s,INK,(x,y+7),4)
            else:
                pygame.draw.lines(s,COL_GREEN_LIGHT,False,[(x-15,y),(x-4,y+13),(x+19,y-14)],7)
            if hover:
                preview=idx
            stars.stars(s,x,y-66,stars.mask(g,idx),11)
            label(f"{self.world+1}-{i+1}",x,y+66)
            label(PHASES[self.world][i],x,y+89)
        x,y = NODES[3]
        boss_open = str(self.world) in self.data.get("bosses",{})
        hand |= boss_open and hit((x,y),mouse,74) and not self.fork
        token((x,y),68,(53,31,29),cfg["accent"] if boss_open else (154,109,75))
        spr = self.bosses[self.world]
        s.blit(spr,spr.get_rect(center=(x,y)))
        label(cfg["name"],x,y+91)
        label("Rejogar [B]" if boss_open else "Chefe",x,y+115)
        route = {0:"melon",5:"zero"}.get(self.world)
        if not self.fork and available(g.meta,route):
            hover = self.secret_node.collidepoint(mouse)
            hand |= hover
            draw_pixel_button(s,self.secret_node,"PAVILHÃO DA FEIRA" if route=="melon" else "7   CANTEIRO ZERO",
                              g.font_body,hovered=hover,style="gold" if route=="melon" else "green")
        if animated and t < .38:
            edge = int(46+584*(1-t/.38)**3)
            for x,w in ((36,edge-36),(1280-edge,edge-36)):
                pygame.draw.rect(s,(49,33,29),(x,98,w,470))
            for x in (edge,1280-edge):
                for dx,w,color in ((-13,26,INK),(-10,20,(182,121,66)),(-5,8,(246,212,143))):
                    pygame.draw.rect(s,color,(x+dx,100,w,460))
        if self.walk is not None:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
            u = self.walk/.85
            a,b = NODES[self.fork-1:self.fork+1]
            via = self.routes(g)[0][self.choice]
            if via==HIDDEN:
                pos = hidden_point(a,u*2) if u<.5 else hidden_point(b,2-2*u)
            else:
                pos = along(a,via,u*2) if u<.5 else along(via,b,u*2-1)
            img = self.frames[int(t*12)%len(self.frames)]
            s.blit(img,img.get_rect(midbottom=(round(pos[0]),round(pos[1])+10)))
            text("A caminho da fase "+f"{self.world+1}-{self.fork+1}",g.font_h2,640,589,COL_GOLD)
            return
        if self.fork:
            title = f"Escolha a trilha para a fase {self.world+1}-{self.fork+1}"
            items = [(v,True) for v in NAMES[self.fork-1]]
            _,buttons = self.routes(g)
            if len(buttons)==4:
                items.append((stars.PATHS[self.world],True))
            if detail:
                title,items = offer(g,self.fork,self.choice)
            text(title,g.font_body if detail else g.font_h2,640,589,COL_GOLD)
            for i,(txt,enabled) in enumerate(items):
                box = (self.actions if detail else buttons)[i]
                hand |= bool(enabled) and box.collidepoint(mouse)
                focus = (self.action if detail else self.choice)==i
                draw_pixel_button(s,box,f"[{i+1}]  {txt}",g.font_body,disabled=not enabled,
                                  hovered=box.collidepoint(mouse) or focus,style="gold" if focus else "green")
        else:
            metric,goal = stars.GOALS[preview]
            hint = f"{self.world+1}-{preview%3+1}    •    {stars.LABELS[metric]} ({goal})    •    Sem perder vida    •    Recompensas [{shortcut}]"
            if self.world*3 > limit:
                hint = "Mundo bloqueado   •   Vença o chefe do mundo anterior para abrir o caminho."
            text(hint,g.font_body,640,591)
            last = self.data.get("last")
            resume = "SEM PARTIDA SALVA"
            if last:
                idx = slot(last)
                if last.get("path_pending"):
                    target = "ROTA"
                elif last.get("after") or last.get("scene"):
                    target = "CENA"
                elif last["campaign_phase"] == "BOSS":
                    target = "CHEFE"
                elif last["campaign_phase"] == "EXIT":
                    target = "SAÍDA"
                else:
                    target = f"ONDA {last['campaign_wave']}"
                resume = f"CONTINUAR  {idx//3+1}-{idx%3+1}   •   {target}   •   NV. {last['xp_level']}  [C]"
            hand |= village.ENTRY.collidepoint(mouse)
            draw_pixel_button(s,village.ENTRY,"VILA [V]",g.font_body,hovered=village.ENTRY.collidepoint(mouse),style="green")
            if last:
                resume=f"CONTINUAR  {idx//3+1}-{idx%3+1}  •  {target}  [C]"
            hand |= orchard.BUTTON.collidepoint(mouse)
            draw_pixel_button(s,orchard.BUTTON,"POMAR [9]",g.font_body,hovered=orchard.BUTTON.collidepoint(mouse),style="gold")
            for k,txt in (("diary","DIÁRIO [J]"),("resume",resume)):
                box = self.buttons[k]
                hand |= box.collidepoint(mouse)
                draw_pixel_button(s,box,txt,g.font_body,hovered=box.collidepoint(mouse),
                                  disabled=k=="resume" and not last,style="green" if k=="resume" else "wood")
        if self.fork and not detail:
            stars.result_bar(g,s,700)
        box = self.buttons["back"]
        hand |= box.collidepoint(mouse)
        back = "B" if g.gamepad.using_gamepad else "ESC"
        draw_pixel_button(s,box,("VOLTAR" if detail else "MENU")+f" [{back}]",g.font_body,hovered=box.collidepoint(mouse),style="wood")
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)
