"""Trilha da campanha. Só a batalha atual ocupa os dois canais reservados."""
from array import array
from functools import lru_cache
import math
import random
import pygame
from battle_scores import BATTLES
from story_data import COMIC_BREAKS

WORLDS = ("bom_broto.wav", "estufa.ogg", "poente.ogg", "vulcao.ogg",
          "raizes.ogg", "noturno.ogg", "canteiro_zero.ogg")
DEFAULT = "gameMusic.mp3"
ACTIVE = {"PLAYING", "UPGRADE_DRAFT", "STORY_CUTSCENE", "CHEST_ROULETTE", "SHRINE_EVENT"}


# Tempos das composições em compose_campaign e compose_402.
TEMPO = dict(zip(WORLDS,(128,96,106,136,82,112)))


@lru_cache(4)
def percussion(mixer, drum):
    """Bumbo de madeira e sementes secas. Amostras curtas, sem arquivos externos."""
    rate, _, channels = mixer
    samples = array("h")
    rng = random.Random(460)
    for i in range(int(rate * (.15 if drum else .064))):
        t = i/rate
        if drum:
            sample = math.sin(math.tau*76*t+4*(1-math.exp(-90*t)))*math.exp(-32*t)
        else:
            sample = rng.uniform(-.36,.36)*math.sin(min(1,t/.009)*math.pi/2)*math.exp(-65*t)
        samples.extend([round(18500*sample)]*channels)
    return pygame.mixer.Sound(buffer=samples)


class CampaignMusic:
    def __init__(self, resource):
        self.resource = resource
        self.track = None
        self.beat = 0.
        self.pair = ()
        self.paused = False
        self.failed = set()
        self.pressure = 0.
        self.last_tick = -1
        self.dialogue_gain = 1.
        if pygame.mixer.get_init():
            pygame.mixer.set_num_channels(max(12, pygame.mixer.get_num_channels()))
            # 0 e 1 são da trilha. 2 e 3 ficam disponíveis para os avisos de perigo.
            pygame.mixer.set_reserved(4)

    def _rhythm(self, game, dt, volume):
        mixer = pygame.mixer.get_init()
        if self.track not in TEMPO or game.state!="PLAYING" or mixer[1]!=-16:
            self.pressure = 0.
            return
        density = len(game.minions) + .45*len(game.projectiles) + len(game.hazard_zones)
        target = min(1.,max(0.,(density-1)/7))
        if game.combo_fever_active:
            target = 1.
        self.pressure += (target-self.pressure)*(1-math.exp(-dt*(3 if target>self.pressure else 1)))
        tick = pygame.mixer.music.get_pos()*TEMPO[self.track]//30000
        if tick<0 or tick==self.last_tick:
            return
        self.last_tick = tick
        if self.pressure<.08 or (tick%2 and self.pressure<.52):
            return
        channel = pygame.mixer.Channel(1)
        channel.set_volume(volume*self.pressure*(.47 if tick%4==0 else .33))
        channel.play(percussion(mixer,tick%2==0))

    def stop(self):
        self.pressure = 0.
        self.last_tick = -1
        if self.track in TEMPO and pygame.mixer.get_init():
            pygame.mixer.Channel(1).stop()
        if self.track:
            if self.pair:
                for channel in self.pair:
                    channel.stop()
            else:
                pygame.mixer.music.stop()
        self.track = None
        self.beat = 0.
        self.pair = ()
        self.paused = False

    def pause(self):
        if self.track and not self.paused:
            if self.track in TEMPO:
                pygame.mixer.Channel(1).stop()
            if self.pair:
                for channel in self.pair:
                    channel.pause()
            else:
                pygame.mixer.music.pause()
            self.pause_tick = pygame.time.get_ticks()
            self.paused = True

    def _start(self, name, battle, volume):
        self.stop()
        path = self.resource("recursos/" + name)
        try:
            if battle:
                # As duas partes começam juntas, inclusive ao retomar um chefe em fúria.
                base = pygame.mixer.Sound(path)
                extra = pygame.mixer.Sound(path[:-4] + "_furia.ogg")
                if base.get_length() != extra.get_length():
                    raise ValueError("Durações diferentes nas camadas de batalha")
                self.pair = (pygame.mixer.Channel(0), pygame.mixer.Channel(1))
                self.fury = 0.
                self.start_tick = pygame.time.get_ticks()
                self.bpm = (112,108,94,126,116)[int(name[4])-3] if name.startswith("ilha") else BATTLES[name[:-4]][0]
                for channel,sound in zip(self.pair,(base,extra)):
                    sound.set_volume(0)
                    channel.play(sound, loops=-1)
                    channel.set_volume(0)
                    sound.set_volume(1)
            else:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(volume)
                pygame.mixer.music.play(-1)
            self.track = name
        except (OSError, pygame.error, ValueError) as error:
            for channel in self.pair:
                channel.stop()
            self.pair = ()
            self.failed.add(name)
            print(f"Falha na trilha {name} ({error})")

    def _mix_dialogue(self, game, dt, starting):
        # A trilha continua rodando no silêncio para preservar o compasso
        # e a sincronização das duas camadas do chefe.
        target = 1.
        if game.state=="STORY_MAP" and game.story_menu.intro:
            target=0. if game.story_menu.intro.i==1 and game.story_menu.intro.line==2 else .31
        elif game.state=="STORY_MAP" and game.story_menu.village:
            v=game.story_menu.village
            if v.home:
                target=.18 if v.home.jingle else .32 if v.home.mode=="scene" or v.home.result or v.home.boss or (v.home.voiced and v.home.clock<4) else .62
            elif v.expedition and v.expedition.state=="scene":
                target=.42
        elif game.state == "STORY_CUTSCENE":
            comic = game.scene_line in COMIC_BREAKS.get(game.scene_key, ())
            target = 0. if comic else .26
        elif game.state=="PLAYING" and game.wind_time>2.5:
            target = .58
        elif game.state == "PLAYING" and getattr(game, "fury_elapsed", None) is not None:
            target = .32

        if starting:
            self.dialogue_gain = target
        else:
            # Corte curto na piada, descida suave na fala e retorno mais lento.
            duration = .045 if target == 0 else .16 if target < self.dialogue_gain else .78
            step = max(0., dt) / duration
            self.dialogue_gain += max(-step, min(step, target - self.dialogue_gain))
        return self.dialogue_gain

    def sync(self, game, dt):
        if not pygame.mixer.get_init():
            return
        settings = game.settings
        if (game.state not in ACTIVE | {"STORY_MAP"} or not settings.get("audio_master",True)
                or not settings.get("music_enabled",True)):
            self.pause()
            return
        volume = settings.get("music_volume",75)*.0068
        battle = False
        duel = None
        if game.state == "STORY_MAP":
            village=game.story_menu.village
            descent=village.expedition if village else None
            name=("canal.ogg","vidro.ogg","canteiro_zero.ogg")[descent.index] if descent else "trilhas.wav"
            menu=game.story_menu
            if menu.extra is not None:
                from continuations import available, CHAPTERS
                if available(game.meta,CHAPTERS[menu.extra][0]):
                    name=f"ilha{menu.extra}.ogg"
            elif descent and descent.state in ("boss","choose","scene"):
                name="ilha3.ogg"
                battle=descent.state=="boss"
            elif village and village.home and not village.home.trial:
                room=village.home.room
                duel=village.home.boss
                battle=bool(duel)
                index=4+village.home.result.d.i if village.home.result else 5+room.i if room else 4
                name=f"ilha{index}.ogg"
        elif game.selected_mode != "CAMPAIGN":
            name = DEFAULT
        elif (game.boss_alive or game.quest.split) and not game.quest.comfort:
            name = game.current_boss()["id"] + ".ogg"
            battle = True
        elif game.quest.route=="orchard":
            name = ("varal.ogg","canal.ogg","vidro.ogg")[(game.campaign_wave-1)//2]
        else:
            name = WORLDS[6 if game.quest.route=="zero" else game.stage_index]
        if name in self.failed:
            name,battle = DEFAULT,False
        volume *= self._mix_dialogue(game, dt, name != self.track)
        if (name != self.track or battle!=bool(self.pair)) and name not in self.failed:
            self._start(name,battle,volume)
        if not self.track:
            return
        if self.pair:
            now = pygame.time.get_ticks()
            if self.paused:
                self.start_tick += now-self.pause_tick
            self.beat = (now-self.start_tick)*self.bpm/60000
            if duel:
                target=(.38,.68,1.)[duel.phase] if duel.state=="arena" else 1. if duel.state=="transform" else 0.
                if duel.state=="arena":
                    volume*=1.8
                    if duel.arena.open:
                        target*=.55
            elif getattr(game,"world_attempt",None) and game.duel and game.state!="STORY_MAP":
                target=1. if game.boss_hp<=game.boss_max_hp*.25 else .72 if game._is_boss_enraged() else 0.
                if game.duel.exposed:
                    target*=.45
            else:
                target = descent.form*.5 if game.state=="STORY_MAP" else float(game.quest.split or game._is_boss_enraged())
            self.fury += max(-dt/.65,min(dt/.65,target-self.fury))
            self.pair[0].set_volume(volume*(1-.12*self.fury))
            self.pair[1].set_volume(volume*self.fury)
            if self.paused:
                for channel in self.pair:
                    channel.unpause()
        else:
            self._rhythm(game,dt,volume)
            pygame.mixer.music.set_volume(volume)
            if self.paused:
                pygame.mixer.music.unpause()
        self.paused = False
