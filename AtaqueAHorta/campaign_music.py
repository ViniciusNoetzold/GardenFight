"""Trilha da campanha. Só a batalha atual ocupa os dois canais reservados."""
import pygame
from battle_scores import BATTLES
from story_data import COMIC_BREAKS

WORLDS = ("bom_broto.wav", "estufa.ogg", "poente.ogg", "vulcao.ogg",
          "raizes.ogg", "noturno.ogg", "canteiro_zero.ogg")
DEFAULT = "gameMusic.mp3"
ACTIVE = {"PLAYING", "UPGRADE_DRAFT", "STORY_CUTSCENE", "CHEST_ROULETTE", "SHRINE_EVENT"}


class CampaignMusic:
    def __init__(self, resource):
        self.resource = resource
        self.track = None
        self.beat = 0.
        self.pair = ()
        self.paused = False
        self.failed = set()
        self.dialogue_gain = 1.
        if pygame.mixer.get_init():
            pygame.mixer.set_num_channels(max(12, pygame.mixer.get_num_channels()))
            # 0 e 1 são da trilha. 2 e 3 ficam disponíveis para os avisos de perigo.
            pygame.mixer.set_reserved(4)

    def stop(self):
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
                self.bpm = BATTLES[name[:-4]][0]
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
        if game.state == "STORY_CUTSCENE":
            comic = game.scene_line in COMIC_BREAKS.get(game.scene_key, ())
            target = 0. if comic else .26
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
        if game.state == "STORY_MAP":
            name = "trilhas.wav"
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
        if name != self.track and name not in self.failed:
            self._start(name,battle,volume)
        if not self.track:
            return
        if self.pair:
            now = pygame.time.get_ticks()
            if self.paused:
                self.start_tick += now-self.pause_tick
            self.beat = (now-self.start_tick)*self.bpm/60000
            target = float(game.quest.split or game._is_boss_enraged())
            self.fury += max(-dt/.65,min(dt/.65,target-self.fury))
            self.pair[0].set_volume(volume*(1-.12*self.fury))
            self.pair[1].set_volume(volume*self.fury)
            if self.paused:
                for channel in self.pair:
                    channel.unpause()
        else:
            pygame.mixer.music.set_volume(volume)
            if self.paused:
                pygame.mixer.music.unpause()
        self.paused = False
