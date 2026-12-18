"""Mapa da campanha e pontos de retomada independentes do save manual."""
import math
import random
import json
import os
import zu_letters
import wind_records
import k7_training as training
import orchard
import continuations
import village
import story_atlas
from campaign_path import ANNEXES, ANNEX_POSTS
import world_trophies
import pygame

from story_data import SCENES
import phase_stars as stars
from garden_quest import available
from trail_events import NAMES
from campaign_map import PHASES, WAVES, phase_number
from pixel_art import (COL_GOLD, COL_CREAM, COL_MUTED, COL_GREEN_LIGHT, COL_OUTLINE,
                       crop_and_scale, draw_text_outlined, draw_pixel_button, draw_wooden_panel)

PATH = "campanha.json"


def slot(data):
    return int(data.get("stage_index",0))*3 + phase_number(int(data.get("campaign_wave",1)))-1


def checkpoint_label(data):
    world = int(data.get("stage_index",0))
    wave = int(data.get("campaign_wave",1))
    place = f"{world+1}-{phase_number(wave)}"
    if data.get("route"):
        place = {"zero":"Canteiro Zero","orchard":"Pomar","melon":"Feira"}.get(data["route"],place)
    walkway = data.get("walkway") or {}
    if walkway.get("destination")=="annex":
        return f"{place} • Expedição" if data.get("route") else f"{world+1}-5 • Expedição"
    if walkway.get("gate_opened"):
        return f"{world+1}-4 • Defesa do Portão"
    if data.get("path_pending"):
        target = "Escolha da trilha"
    elif data.get("scene") or data.get("after"):
        target = "Diálogo"
    elif data.get("campaign_phase")=="BOSS":
        target = "Mini-chefe" if data.get("fight") and not data.get("route") else "Chefe"
    elif data.get("campaign_phase") in ("TRAVEL","EXIT"):
        target = "Trilha" if walkway.get("site") else "Travessia"
    else:
        target = f"Onda {wave}/5"
    return f"{place} • {target}"


INK = (60, 39, 28)
HIDDEN = (698,513)
NODES = ((138,226),(1114,226),(196,385),(1107,458))
FORKS = (((321,224),(508,216),(702,226),(893,213)),
         ((973,344),(804,359),(617,345),(416,363)))
SECRET_PREVIEW = 4
GATE_NODE = (844,463)

# Fases, duas sequências de paradas, travessia, portão e desvio.
LAYOUTS = (
    (NODES,FORKS,(480,475),GATE_NODE,HIDDEN),
    (((145,420),(626,226),(1086,359),(291,457)),
     (((250,313),(349,228),(432,332),(533,339)),((760,208),(884,227),(1009,214),(1155,234))),
     (816,480),(552,477),(969,497)),
    (((140,215),(1105,242),(405,441),(304,334)),
     (((326,209),(491,313),(652,227),(817,310)),((1101,371),(926,426),(751,425),(566,442))),
     (232,468),(119,420),(668,512)),
    (((1135,228),(151,329),(914,365),(159,459)),
     (((925,208),(726,231),(512,203),(310,221)),((328,359),(477,340),(614,364),(755,341))),
     (1094,392),(936,482),(1116,515)),
    (((147,400),(562,276),(1105,212),(1130,459)),
     (((202,218),(306,327),(393,224),(502,398)),((670,213),(780,340),(872,225),(982,324))),
     (1134,327),(650,473),(836,394)),
    (((640,211),(185,449),(1112,425),(1104,219)),
     (((472,210),(303,230),(158,213),(125,334)),((369,455),(542,442),(718,456),(895,422))),
     (1153,336),(993,314),(894,519)),
)
ANNEX_NODES = {0:(980,473),1:(431,467),2:(154,324),3:(519,485),4:(893,476),5:(949,219)}
ANNEX_ICONS = ("garden","roots","elite","forge","roots","fire")


def atlas_layout(world):
    return LAYOUTS[world]


def hit(point, mouse, radius):
    return math.dist(point,mouse) < radius


def stop_label(world,fork,index):
    if index==SECRET_PREVIEW:
        return stars.PATHS[world]
    return NAMES[fork-1][(0,1,3,2)[index]]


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
    story_atlas.draw_terrain(s,world,192+world)
    for _ in range(135):
        x,y = rng.randrange(35,598),rng.randrange(88,266)
        pygame.draw.lines(s,(161,119,75),False,[(x-2,y-1),(x,y+1),(x+2,y-2)])
    nodes,forks,bridge,gate,hidden = atlas_layout(world)
    addon = (ANNEX_NODES[world],) if world in ANNEX_NODES else ()
    route = (nodes[0],*forks[0],nodes[1],*forks[1],nodes[2],bridge,gate,*addon,nodes[3])
    points = [(round(x/2),round(y/2)) for x,y in route]
    pygame.draw.lines(s,ink,False,points,7)
    pygame.draw.lines(s,(242,207,144),False,points,3)
    for a,b in zip(route,route[1:]):
        for i in range(10,100,11):
            x=round((a[0]+(b[0]-a[0])*i/100)/2)
            y=round((a[1]+(b[1]-a[1])*i/100)/2)
            pygame.draw.rect(s,ink,(x-2,y-1,4,2))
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
        self.gallery = None
        self.intro = None
        self.extra = None
        self.unlock_time = 0.
        self.tape = False
        self.letter = False
        self.village = None
        self.orchard = None
        self.maps = {}
        self.book = False
        self.secret_node = pygame.Rect(904,82,310,27)
        self.replay_button = pygame.Rect(481,84,411,31)
        self.icons = [crop_and_scale(cfg["frames"][0], 33) for cfg in game.boss_configs]
        self.bosses = [crop_and_scale(cfg["frames"][0], 68) for cfg in game.boss_configs]

        self.tabs = [pygame.Rect(325+i*151,21,141,58) for i in range(6)]
        self.buttons = {"back":pygame.Rect(65,624,196,52),"diary":pygame.Rect(270,624,200,52),
                        "resume":pygame.Rect(820,624,395,52)}
        self.secret_trip = pygame.Rect(657,624,292,52)
        self.play_phase = pygame.Rect(960,568,254,44)

    def write(self, game, data, entry=False):
        if data.get("replay"):
            self.data["replay"] = data
            self.flush(game)
            return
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
            walkway = data.get("walkway") or {}
            if entry and walkway.get("destination")=="annex":
                self.data.setdefault("annexes",{})[str(data["stage_index"])] = dict(data,lives=data["max_lives"])
            if entry and walkway.get("gate_opened"):
                self.data.setdefault("gates",{})[str(data["stage_index"])] = dict(data,lives=data["max_lives"])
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
        self.flush(game)

    def flush(self, game):
        try:
            with open(PATH+".tmp","w",encoding="utf8") as f:
                json.dump(self.data, f, ensure_ascii=False)
            os.replace(PATH+".tmp", PATH)
        except OSError:
            game.quest.say("Não foi possível salvar a campanha.", 5)

    def unlock_world(self, game):
        if game.run_replay or game.stage_index >= 5 or game.quest.route:
            return
        idx = (game.stage_index+1)*3
        self.data["furthest"] = max(idx,self.data.get("furthest",0))
        data = game._run_data()
        for key in ("remaining","guide","crates","elites_left","mission_left","battle"):
            data.pop(key, None)
        data.update(stage_index=game.stage_index+1, campaign_wave=1, campaign_phase="WAVES",
                    lives=game.max_lives, trail=None, fight=None, merchant=False)
        previous = self.data["starts"].get(str(idx))
        if not previous or data["xp_level"] >= previous["xp_level"]:
            self.data["starts"][str(idx)] = data
        self.flush(game)

    def limit(self, game):
        last = self.data.get("last")
        return 17 if game.meta["campaign_clear"] else max(self.data.get("furthest", 0), slot(last) if last else 0)

    def open(self, game):
        self.gallery=None
        self.intro=None
        self.extra=None
        self.letter = False
        self.village = None
        self.orchard = None
        self.elapsed = 0
        self.book = False
        self.preview_route = None
        self.preview_gate = False
        self.preview_annex = False
        self.phase_hero = crop_and_scale(game.player_img_right, 48)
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
        self.preview_route = None
        self.elapsed = .38
        g.path_pending = True
        g.checkpoint(entry=True)

    def secret_open(self,g):
        return stars.secret(g,self.world) and self.world*3+2<=self.limit(g)

    def visit(self,g,secret=False):
        if not self.fork:
            return
        fork = self.fork
        include_secret = secret and fork==2 and self.secret_open(g)
        g.path_pending = False
        g.map_event = None
        g.star_result = None
        self.fork = None
        g.sfx.play("click")
        g._enter_walkway("site",site=(fork,0),ordered=True,secret=include_secret)

    def update(self,g,dt):
        if self.village:
            self.village.update(g,dt)
        self.elapsed += dt
        if self.intro:
            self.intro.update(g,dt)
        if self.extra is not None:
            count=sum(continuations.available(g.meta,key) for key,*_ in continuations.CHAPTERS)
            if count>g.meta.get("atlas_seen",0):
                from meta_progression import save_meta_progress
                self.unlock_time=1.1
                self.unlock_index=count-1
                g.meta=save_meta_progress(dict(g.meta,atlas_seen=count))
                g.sfx.play("level_up")
            self.unlock_time=max(0.,self.unlock_time-dt)
        else:
            self.unlock_time=0.

    def phase_replays(self,g,index):
        last = self.data.get("last")
        return bool(stars.mask(g,index)&stars.CLEAR or index<self.limit(g)
                    or (last and slot(last)==index))

    def select(self, g, index, replay=None):
        if not 0 <= index <= self.limit(g):
            return
        world, phase = divmod(index,3)
        if replay is None:
            replay = self.phase_replays(g,index)
        g.star_result = None
        start = self.data["starts"].get(str(index))
        g.state = "PLAYING"
        if start:
            g.continue_saved_game(dict(start,path_pending=False,map_event=None,fresh_phase=True,replay=replay))
        else:
            g._init_run_state(show_story=False)
            g.run_replay = replay
            g._start_campaign_stage(world,show_story=False)
            if phase:
                g._start_campaign_wave(WAVES[phase][0],record=False)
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
                g.start_challenge("zero",replay=bool(self.data.get("zero")))
            else:
                saved = self.data.get("zero_starts",{}).get(str(self.row))
                if saved:
                    g.continue_saved_game(dict(saved,fresh_phase=True,replay=bool(self.data.get("zero"))))
                else:
                    # Fases concluídas em versões que ainda não guardavam entradas do Canteiro Zero.
                    g.start_challenge("zero",replay=bool(self.data.get("zero")))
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
        if self.gallery is not None:
            world_trophies.event(self,g,event)
            return
        if self.extra is not None:
            continuations.event(self,g,event)
            return
        if self.letter:
            if ((event.type==pygame.KEYDOWN and event.key==pygame.K_TAB)
                    or (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and wind_records.TAB.collidepoint(g.to_virtual_pos(event.pos)))):
                self.tape = not self.tape
                g.sfx.play("click")
                return
            if ((event.type==pygame.KEYDOWN and event.key in (pygame.K_ESCAPE,pygame.K_l,pygame.K_RETURN,pygame.K_SPACE))
                or (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and wind_records.BACK.collidepoint(g.to_virtual_pos(event.pos)))):
                self.letter = False
            return
        if not (self.village or self.book or self.fork) and self.orchard is None and self.world*3<=self.limit(g):
            if ((event.type==pygame.KEYDOWN and event.key==pygame.K_l) or
                (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and zu_letters.OPEN.collidepoint(g.to_virtual_pos(event.pos)))):
                self.letter = True
                self.tape = False
                g.sfx.play("click")
                return
        if self.village:
            self.village.event(self,g,event)
            return
        if self.orchard is None and not self.book and self.fork is None and (
                (event.type==pygame.KEYDOWN and event.key==pygame.K_k) or
                (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and training.MAP.collidepoint(g.to_virtual_pos(event.pos)))):
            self.village=village.Village(g)
            self.village.home=None
            self.village.index=1
            self.village.floor.pos.update(village.green.DOORS[1])
            self.village.practice=training.Training(g)
            return
        if self.orchard is None and not self.book and self.fork is None and (
                (event.type==pygame.KEYDOWN and event.key==pygame.K_v) or
                (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and village.ENTRY.collidepoint(g.to_virtual_pos(event.pos)))):
            self.village=village.Village(g)
            g.sfx.play("click")
            return
        if self.orchard is not None:
            orchard.menu_event(self,g,event)
            return
        if not self.book and not self.fork and (
                (event.type==pygame.KEYDOWN and event.key==pygame.K_g) or
                (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and world_trophies.OPEN.collidepoint(g.to_virtual_pos(event.pos)))):
            self.gallery=self.world
            g.sfx.play("click")
            return
        if not self.book and not self.fork and (
                (event.type==pygame.KEYDOWN and event.key in (pygame.K_9,pygame.K_o)) or
                (event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and orchard.BUTTON.collidepoint(g.to_virtual_pos(event.pos)))):
            if event.type==pygame.KEYDOWN and event.key==pygame.K_o and available(g.meta,"orchard"):
                self.orchard=0
            else:
                self.extra=continuations.focus(g.meta)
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
        action = None
        if event.type == pygame.KEYDOWN:
            key = event.key
            if not self.fork and key in (pygame.K_7,pygame.K_8):
                g.enter_challenge("zero" if key == pygame.K_7 else "melon")
                return
            if key == pygame.K_ESCAPE:
                if self.fork:
                    self.open(g)
                elif self.preview_route is not None or self.preview_gate:
                    self.preview_route = None
                    self.preview_gate = False
                    self.preview_annex = False
                else:
                    g._go_to_menu()
                return
            if self.fork:
                if key in (pygame.K_RETURN,pygame.K_SPACE):
                    self.visit(g,self.preview_route==SECRET_PREVIEW)
                return
            if key in (pygame.K_UP, pygame.K_DOWN, pygame.K_TAB):
                self.world = (self.world+(-1 if key==pygame.K_UP else 1))%6
                self.focus = self.world*3
                self.preview_route = None
                self.preview_gate = False
                self.preview_annex = False
            if key in (pygame.K_LEFT,pygame.K_RIGHT):
                self.focus = self.world*3 + (self.focus%3 + (1 if key==pygame.K_RIGHT else -1))%3
                self.preview_route = None
                self.preview_gate = False
                self.preview_annex = False
            if key in (pygame.K_RETURN,pygame.K_SPACE):
                self.play_selection(g)
                return
            action = {pygame.K_j:"diary",pygame.K_c:"resume",pygame.K_b:"boss",pygame.K_t:"replay"}.get(key)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = g.to_virtual_pos(event.pos)
            nodes,forks,_,gate,hidden = atlas_layout(self.world)
            if not self.fork and self.secret_node.collidepoint(pos):
                route = {0:"melon",5:"zero"}.get(self.world)
                if available(g.meta,route):
                    g.enter_challenge(route)
                    return
            if self.fork:
                if self.play_phase.collidepoint(pos):
                    self.visit(g,self.preview_route==SECRET_PREVIEW)
                    return
                if self.fork==2 and self.secret_open(g) and (
                    hit(hidden,pos,25) or self.secret_trip.collidepoint(pos)
                ):
                    self.preview_route = SECRET_PREVIEW
                    return
                for i,point in enumerate(forks[self.fork-1]):
                    if hit(point,pos,29):
                        self.preview_route = i
                        return
                if self.buttons["back"].collidepoint(pos):
                    self.open(g)
                    return
                for i,rect in enumerate(self.tabs):
                    if rect.collidepoint(pos):
                        self.open(g)
                        self.world,self.focus = i,i*3
                        return
                return
            if hit(hidden,pos,31) and stars.secret(g,self.world) and self.world*3+2<=self.limit(g):
                self.focus = self.world*3+2
                self.preview_route = SECRET_PREVIEW
                self.preview_gate = False
                self.preview_annex = False
                return
            for i,rect in enumerate(self.tabs):
                if rect.collidepoint(pos):
                    self.world,self.focus = i,i*3
                    self.preview_route = None
                    self.preview_gate = False
                    self.preview_annex = False
                    return
            if self.world in ANNEX_NODES and hit(ANNEX_NODES[self.world],pos,26):
                self.preview_gate = self.preview_annex = True
                self.preview_route = None
                return
            if hit(gate,pos,27):
                self.preview_gate = True
                self.preview_annex = False
                self.preview_route = None
                return
            if self.play_phase.collidepoint(pos):
                self.play_selection(g)
                return
            for i,pair in enumerate(forks):
                next_index = self.world*3 + i+1
                if next_index <= self.limit(g):
                    for j,point in enumerate(pair):
                        if hit(point,pos,29):
                            self.focus = next_index
                            self.preview_route = j
                            self.preview_gate = False
                            self.preview_annex = False
                            return
            for i,point in enumerate(nodes[:3]):
                if hit(point,pos,36) or pygame.Rect(point[0]-96,point[1]+35,192,38).collidepoint(pos):
                    idx = self.world*3+i
                    if idx <= self.limit(g):
                        self.focus = idx
                        self.preview_route = None
                        self.preview_gate = False
                        self.preview_annex = False
                    return
            if self.replay_button.collidepoint(pos) and self.data.get("replay"):
                action = "replay"
            else:
                action = next((k for k,r in self.buttons.items() if r.collidepoint(pos)),None)
            if hit(nodes[3],pos,55):
                action = "boss"
        if action == "back":
            g._go_to_menu()
        elif action == "diary":
            g.open_encyclopedia("STORY_MAP","DIARY")
        elif action == "resume" and self.data.get("last"):
            g.continue_saved_game(self.data["last"])
        elif action == "replay" and self.data.get("replay"):
            g.continue_saved_game(self.data["replay"])
        elif action == "boss" and str(self.world) in self.data.get("bosses",{}):
            world_trophies.replay(self,g,self.world)

    def play_selection(self,g):
        if self.preview_gate:
            saved = self.data.get("annexes" if self.preview_annex else "gates",{}).get(str(self.world))
            if saved:
                if self.preview_annex:
                    patrols = dict.fromkeys(range(len(ANNEX_POSTS[self.world])))
                    saved = dict(saved,walkway=dict(saved["walkway"],patrols=patrols,
                                                     patrol_positions={},fixture_mask=0,sync_time=0.))
                g.continue_saved_game(dict(saved,replay=True,retry_entry=None))
                g.checkpoint()
            return
        choice = self.preview_route
        self.select(g,self.focus)
        if self.fork:
            self.visit(g,choice==SECRET_PREVIEW)

    def draw(self,g):
        if self.gallery is not None:
            world_trophies.draw(self,g)
            return
        if self.extra is not None:
            continuations.draw(self,g)
            return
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
        def label(value,x,y,ink=INK,small=False):
            img = (g.font_small if small else g.font_body).render(value, True, ink)
            half = img.get_width()//2
            x = max(58+half,min(x,1220-half))
            box=img.get_rect(center=(x,y))
            if y>160:
                pygame.draw.rect(s,(237,204,144),box.inflate(6,0),border_radius=4)
            s.blit(img,box)
        def destination_tile(rect, icon, title, subtitle, shortcut, accent):
            hovered = rect.collidepoint(mouse)
            pygame.draw.rect(s,(25,20,28),rect.move(0,4),border_radius=6)
            pygame.draw.rect(s,(54,53,62) if hovered else (37,36,45),rect,border_radius=6)
            pygame.draw.rect(s,accent,rect,2 if hovered else 1,border_radius=6)
            pygame.draw.rect(s,(24,27,32),(rect.x+5,rect.y+5,42,42),border_radius=5)
            glyph = pygame.transform.scale(story_atlas.icon(icon),(35,35))
            s.blit(glyph,glyph.get_rect(center=(rect.x+25,rect.centery)))
            s.blit(g.font_body.render(title,True,COL_CREAM),(rect.x+52,rect.y+6))
            s.blit(g.font_small.render(subtitle,True,accent),(rect.x+52,rect.y+28))
            key = g.font_small.render(shortcut,True,COL_CREAM)
            key_box = key.get_rect(topright=(rect.right-7,rect.y+7))
            pygame.draw.rect(s,(24,27,32),key_box.inflate(7,4),border_radius=3)
            s.blit(key,key_box)
            return hovered

        hand = False
        cfg = g.boss_configs[self.world]
        nodes,forks,bridge,gate,hidden = atlas_layout(self.world)
        pad = g.gamepad.using_gamepad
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
        text("MAPA DA HISTÓRIA  4.9.0",g.font_small,170,63)
        for i,rect in enumerate(self.tabs):
            active = self.world==i
            hover = rect.collidepoint(mouse)
            hand |= hover
            pygame.draw.rect(s,(76,53,32) if active else (29,26,28),rect,border_radius=5)
            pygame.draw.rect(s,COL_GOLD if active or hover else (107,83,54),rect,2,border_radius=5)
            icon = self.icons[i]
            s.blit(icon,icon.get_rect(center=(rect.x+25,rect.centery)))
            text(f"MUNDO {i+1}",g.font_small,rect.x+88,rect.centery,COL_GOLD if active else COL_CREAM if limit>=3*i else COL_MUTED)
        label(f"MUNDO {self.world+1}     /     {cfg['map_name'].upper()}",640,141)
        if not self.fork:
            access=self.world*3<=limit
            hover=access and zu_letters.OPEN.collidepoint(mouse)
            hand |= hover
            draw_pixel_button(s,zu_letters.OPEN,"Carta da Vó Zu  [L]" if access else "Carta lacrada",
                              g.font_body,hovered=hover,disabled=not access,style="wood")
        else:
            label(f"Diário   {len(g.meta['pages'])}/6",170,141)
        if not self.fork:
            hover=world_trophies.OPEN.collidepoint(mouse)
            hand |= hover
            draw_pixel_button(s,world_trophies.OPEN,"Galeria [LB]" if pad else "Galeria [G]",g.font_body,hovered=hover,style="wood")
            label(f"{len(g.meta['proofs'])}/18",1183,141,small=True)
        else:
            label(f"Provas   {len(g.meta['proofs'])}/18",1106,141)
        if self.secret_open(g):
            hover = hit(hidden,mouse,25) and self.fork in (None,2)
            hand |= hover
            pygame.draw.line(s,(118,84,120),bridge,hidden,3)
            token(hidden,23,(59,39,64),COL_GOLD if hover or self.preview_route==SECRET_PREVIEW else (166,126,170))
            glyph=story_atlas.icon("shrine")
            s.blit(glyph,glyph.get_rect(center=hidden))
            label("Desvio",hidden[0],hidden[1]-34,(78,44,83),True)
        route_hint=None
        for i,pair in enumerate(forks):
            if self.fork==i+1 or (not self.fork and self.focus%3==i+1 and self.focus<=limit):
                path=(nodes[i],*pair,nodes[i+1])
                for a,b in zip(path,path[1:]):
                    p=pygame.Vector2(a).lerp(b,.5)
                    d=(pygame.Vector2(b)-a).normalize()
                    n=d.rotate(90)
                    pygame.draw.polygon(s,INK,[p+12*d,p-8*d+10*n,p-8*d-10*n])
                    pygame.draw.polygon(s,COL_GOLD,[p+8*d,p-6*d+7*n,p-6*d-7*n])
            for j,pt in enumerate(pair):
                if hit(pt,mouse,29):
                    tip=(("Recupere vida ou melhore uma habilidade.","Encontre uma surpresa na trilha.",
                          "Alecrim guarda uma pista.","Enfrente a patrulha para ganhar mais XP."),
                         ("Reserve 500 pontos para negociar.","Uma lembrança recarrega a Ultimate.",
                          "Escolha sementes ou água.","Escolha um escudo ou troque vida por poder."))[i][j]
                    route_hint=f"{stop_label(self.world,i+1,j)}   •   {tip}"
                unlocked = self.world*3+i+1<=limit
                active = self.fork==i+1
                hover = unlocked and self.fork in (None,i+1) and hit(pt,mouse,29)
                hand |= hover
                chosen = hover or (self.focus%3==i+1 and self.preview_route==j)
                edge = COL_GOLD if chosen else (86,158,119) if active else (199,157,97)
                token(pt,27,(43,57,57) if unlocked else (96,67,48),edge)
                glyph=story_atlas.icon(story_atlas.NAMES[i][j])
                s.blit(glyph,glyph.get_rect(center=pt))
                badge = (pt[0]+23,pt[1]-22)
                pygame.draw.circle(s,INK,badge,10)
                pygame.draw.circle(s,edge,badge,9,1)
                text(str(i*4+j+1),g.font_small,*badge,COL_CREAM)
                label(stop_label(self.world,i+1,j),pt[0],pt[1]+41,small=True)
        preview = self.focus
        for i,(x,y) in enumerate(nodes[:3]):
            idx = self.world*3+i
            locked = idx>limit
            hover = not locked and not self.fork and (hit((x,y),mouse,36) or pygame.Rect(x-96,y+35,192,38).collidepoint(mouse))
            hand |= hover
            active = i == self.fork-1 if self.fork else self.focus==idx
            token((x,y),33,(78,59,43) if locked else (33,64,50),COL_GOLD if active else (149,113,70) if locked else (139,210,116))
            if active and not locked:
                hero = self.phase_hero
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
            stars.stars(s,x,y-45,stars.mask(g,idx),8)
            label(f"FASE {self.world+1}-{i+1}",x,y+42)
            label(PHASES[self.world][i],x,y+62,small=True)
        gate_saved = str(self.world) in self.data.get("annexes" if self.preview_annex else "gates",{})
        gate_hover = not self.fork and hit(gate,mouse,27)
        hand |= gate_hover
        for x,y,caption,glyph in ((*bridge,"Travessia","garden"),(*gate,"Portão","elite")):
            selected = (x,y)==gate and (gate_hover or self.preview_gate and not self.preview_annex)
            token((x,y),22,(80,58,46),COL_GOLD if selected else (184,140,94))
            landmark = pygame.transform.scale(story_atlas.icon(glyph),(30,30))
            s.blit(landmark,landmark.get_rect(center=(x,y)))
            label(caption,x,y+33,(91,54,39))
            if (x,y)==gate:
                label(f"FASE {self.world+1}-4",x,y+52,(91,54,39))
        if self.world in ANNEX_NODES:
            point = ANNEX_NODES[self.world]
            annex_hover = not self.fork and hit(point,mouse,26)
            hovered = annex_hover
            hand |= hovered
            unlocked = str(self.world) in self.data.get("annexes",{})
            edge = COL_GOLD if hovered or self.preview_annex else (179,133,94)
            token(point,23,(75,48,57) if unlocked else (79,63,50),edge)
            glyph=pygame.transform.scale(story_atlas.icon(ANNEX_ICONS[self.world]),(36,36))
            s.blit(glyph,glyph.get_rect(center=point))
            label("Expedição",point[0],point[1]+35,small=True)
            label(f"FASE {self.world+1}-5",point[0],point[1]+53,small=True)
        x,y = nodes[3]
        boss_open = str(self.world) in self.data.get("bosses",{})
        hand |= boss_open and hit((x,y),mouse,55) and not self.fork
        token((x,y),47,(53,31,29),cfg["accent"] if boss_open else (154,109,75))
        spr = self.bosses[self.world]
        s.blit(spr,spr.get_rect(center=(x,y)))
        label(cfg["name"],x,y+58,small=True)
        label("Rejogar [B]" if boss_open else "Chefe",x,y+78)
        route = {0:"melon",5:"zero"}.get(self.world)
        if not self.fork and available(g.meta,route):
            hover = self.secret_node.collidepoint(mouse)
            hand |= hover
            draw_pixel_button(s,self.secret_node,"PAVILHÃO DA FEIRA" if route=="melon" else "7   CANTEIRO ZERO",
                              g.font_small,hovered=hover,style="gold" if route=="melon" else "green")
        if not self.fork:
            hover = training.MAP.collidepoint(mouse)
            hand |= hover
            danger = g.meta.get("last_danger",{}).get("kind")
            caption = training.LESSONS[danger][0] if danger else "Esquiva"
            draw_pixel_button(s,training.MAP,f"K-7   •   {caption}   [K]",g.font_small,hovered=hover,style="green")
        replay = self.data.get("replay")
        if replay and not self.fork and (not replay.get("route") or available(g.meta,replay["route"])):
            hover = self.replay_button.collidepoint(mouse)
            hand |= hover
            draw_pixel_button(s,self.replay_button,f"RETOMAR REPLAY   {checkpoint_label(replay)}   [{'RS' if pad else 'T'}]",
                              g.font_small,hovered=hover,style="wood")
        if animated and t < .38:
            edge = int(46+584*(1-t/.38)**3)
            for x,w in ((36,edge-36),(1280-edge,edge-36)):
                pygame.draw.rect(s,(49,33,29),(x,98,w,470))
            for x in (edge,1280-edge):
                for dx,w,color in ((-13,26,INK),(-10,20,(182,121,66)),(-5,8,(246,212,143))):
                    pygame.draw.rect(s,color,(x+dx,100,w,460))
        if self.fork:
            hint = f"Trilha obrigatória  •  4 paradas até a fase {self.world+1}-{self.fork+1}"
            if self.preview_route==SECRET_PREVIEW:
                hint = "O desvio secreto vem depois das quatro paradas"
            elif self.preview_route is not None:
                hint = f"Parada {self.preview_route+1}/4   •   {stop_label(self.world,self.fork,self.preview_route)}"
            text(route_hint or hint,g.font_body,486,590,COL_GOLD)
            hand |= self.play_phase.collidepoint(mouse)
            draw_pixel_button(s,self.play_phase,"PARTIR [ENTER]",g.font_body,
                              hovered=self.play_phase.collidepoint(mouse),style="green")
            if self.fork==2 and self.secret_open(g):
                hand |= self.secret_trip.collidepoint(mouse)
                draw_pixel_button(s,self.secret_trip,"INCLUIR DESVIO" if self.preview_route!=SECRET_PREVIEW else "DESVIO INCLUÍDO",
                                  g.font_body,hovered=self.secret_trip.collidepoint(mouse),style="gold")
        else:
            metric,goal = stars.GOALS[preview]
            hint = f"{self.world+1}-{preview%3+1}    •    {stars.LABELS[metric]} ({goal})    •    Sem perder vida    •    Recompensas [{shortcut}]"
            if self.world*3 > limit:
                hint = "Mundo bloqueado   •   Vença o chefe do mundo anterior para abrir o caminho."
            if self.preview_route is not None:
                fork = self.focus%3
                name = stop_label(self.world,fork,self.preview_route)
                hint=f"{name}  •  Trilha da fase {self.world+1}-{fork+1}"
            if self.preview_gate:
                hint = (f"{self.world+1}-5    •    {ANNEXES[self.world]}" if self.preview_annex else
                        f"{self.world+1}-4    •    Defesa do Portão    •    Duas investidas")
                if not gate_saved:
                    hint += "    •    Conclua a fase anterior"
            if annex_hover:
                hint=f"{self.world+1}-5    •    {ANNEXES[self.world]}    •    "+("Rejogar expedição" if unlocked else "Conclua a etapa anterior")
            text(route_hint or hint,g.font_body,492,590)
            enabled = gate_saved if self.preview_gate else self.focus<=limit
            if self.preview_gate:
                command = "REJOGAR ETAPA [ENTER]"
            elif self.phase_replays(g,self.focus):
                command = "REJOGAR FASE [ENTER]"
            else:
                command = "SEGUIR TRILHA [ENTER]" if self.focus%3 else "JOGAR FASE [ENTER]"
            hand |= enabled and self.play_phase.collidepoint(mouse)
            draw_pixel_button(s,self.play_phase,command,
                              g.font_body,hovered=self.play_phase.collidepoint(mouse),disabled=not enabled,style="green")
            last = self.data.get("last")
            resume = (f"CONTINUAR   {checkpoint_label(last)}   [{'Y' if pad else 'C'}]" if last
                      else "SEM PARTIDA SALVA")
            hand |= destination_tile(village.ENTRY,"village","Vila","Refúgio","V",(128,218,165))
            hand |= destination_tile(orchard.BUTTON,"memory","Extras","Pós-jogo" if not g.meta["campaign_clear"] else "Continuações","9",(255,195,114))
            for k,txt in (("diary","DIÁRIO [J]"),("resume",resume)):
                box = self.buttons[k]
                hand |= box.collidepoint(mouse)
                draw_pixel_button(s,box,txt,g.font_body,hovered=box.collidepoint(mouse),
                                  disabled=k=="resume" and not last,style="green" if k=="resume" else "wood")
        if self.fork:
            stars.result_bar(g,s,700)
        box = self.buttons["back"]
        hand |= box.collidepoint(mouse)
        back = "B" if g.gamepad.using_gamepad else "ESC"
        draw_pixel_button(s,box,("MAPA" if self.fork else "MENU")+f" [{back}]",g.font_body,hovered=box.collidepoint(mouse),style="wood")
        if self.letter:
            if self.tape:
                wind_records.tape(g,self.world)
            else:
                zu_letters.draw(g,self.world)
            return
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)
