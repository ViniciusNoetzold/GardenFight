"""Vozes sintetizadas por sílaba, sem gravações externas."""
from array import array
import math

import pygame


# Fundamental, harmônico, deslizamento de tom e intervalo entre bipes.
VOICES = {
    "SENTINELA DO POMAR": (153, 5, .12, .12),
    "NARRAÇÃO": (298, 2, -.055, .098),
    "DEFENSOR": (468, 3, .20, .15),
    "TODOS OS HUMANOS": (214, 4, -.24, .16),
    "CABO RABANETE": (740, 3, .18, .052),
    "DUQUE SHIITAKE": (254, 3, .26, .088),
    "TENENTE MALAGUETA": (606, 5, -.12, .054),
    "CAPATAZ CARÁ": (129, 2, -.13, .086),
    "VÔ TONICO": (179, 2, -.14, .118),
    "ENTITY_0x00": (274, 6, -.48, .083),
    "MELANCIÃO": (98, 4, .12, .124),
    "VÓ ZU": (370, 2, .12, .075),
    "RÁDIO  /  VÓ ZU": (380, 5, .12, .075),
    "RÁDIO COCORICÓ": (680, 3, .38, .065),
    "DETETIVE ALECRIM": (233, 3, -.18, .094),
    "MESTRE HORTELINO": (277, 2, .22, .112),
    "XERIFE MANDACARU": (164, 4, -.19, .105),
    "SARGENTO GEADA": (311, 5, .08, .068),
    "DRA. RAIZA": (494, 2, -.1, .061),
    "CAVALEIRO ABÓBORA": (196, 5, .15, .082),
    "CONDESSA BETERRABA": (440, 3, -.22, .106),
    "K-7": (587, 4, 0, .09),
    "CENOURA FURIOSA": (523, 3, -.25, .058),
    "REI BRÓCOLIS": (185, 2, .24, .096),
    "BARÃO CEBOLA": (329, 2, -.32, .102),
    "GENERAL PIMENTÃO": (220, 5, -.24, .062),
    "TITÃ BATATA": (110, 3, -.18, .138),
    "LORDE BERINJELA": (147, 4, .09, .102),
    "SEU TRAPO": (415, 4, .28, .066),
}


def synthesize(speaker, variant, mixer):
    rate, _, channels = mixer
    pitch, harmonic, glide, interval = VOICES[speaker]
    pitch *= (1, 1.059, .944, 1.122)[variant]
    length = int(rate * min(.084, interval * .82))
    if speaker in ("DEFENSOR", "TODOS OS HUMANOS"):
        glide = (-.31, .65, -.5, .39)[variant]
        length = int(rate * (.19, .16, .11, .21)[variant])
    samples = array("h")
    for i in range(length):
        u = i / length
        phase = math.tau * pitch * i / rate * (1 + glide * u * .5)
        tone = math.sin(phase) + .42 * math.sin(harmonic * phase) + .16 * math.sin(phase * 3)
        envelope = min(1, u * 12, (1 - u) * 5) * (1 - .42 * u)
        value = int(8600 * envelope * round(tone * 10) / 10)
        samples.extend([value] * channels)
    return pygame.mixer.Sound(buffer=samples)


class DialogueVoice:
    def __init__(self):
        self.bank = {}
        self.radio_channel = self.radio_sound = None
        self.channel = None

    def call_radio(self, settings):
        mixer = pygame.mixer.get_init()
        if (not mixer or mixer[1] != -16 or not settings.get("audio_master", True)
                or not settings.get("sfx_enabled", True) or not settings.get("dialogue_blips", True)):
            return
        if self.radio_sound is None:
            rate, _, channels = mixer
            samples = array("h")
            for pitch, duration in ((720,.055),(550,.045),(915,.095)):
                length = int(rate*duration)
                for i in range(length):
                    u = i/length
                    phase = math.tau*pitch*i/rate*(1-.21*u)
                    tone = math.sin(phase)+.45*math.sin(phase*3)
                    samples.extend([int(6250*tone*math.sin(math.pi*u)**2)]*channels)
            self.radio_sound = pygame.mixer.Sound(buffer=samples)
        self.radio_sound.set_volume(settings.get("sfx_volume",80)/100)
        self.radio_channel = self.radio_sound.play()
        self.next_time = .17

    def stop(self):
        if self.radio_channel and self.radio_channel.get_sound() is self.radio_sound:
            self.radio_channel.stop()
        self.radio_channel = None
        if self.channel and self.channel.get_sound() is self.sound:
            self.channel.stop()
        self.channel = None

    def begin(self, speaker, text):
        self.stop()
        self.speaker = speaker
        self.text = text
        self.index = 0
        self.next_time = 0
        self.note = 0

    def update(self, elapsed, speed, settings):
        mixer = pygame.mixer.get_init()
        if (self.speaker not in VOICES or not mixer or mixer[1] != -16
                or not settings.get("audio_master", True) or not settings.get("dialogue_blips", True)):
            return
        end = min(len(self.text), int(elapsed * speed))
        if self.index >= end:
            return
        chunk = self.text[self.index:end]
        self.index = end
        if self.speaker in ("DEFENSOR", "TODOS OS HUMANOS"):
            if self.note:
                return
            variant = {"?": 1, "!": 2, "♥": 3}.get(self.text[0], 0)
        elif any(c in ",.…!?—" for c in chunk):
            self.next_time = elapsed + .085
            return
        elif elapsed < self.next_time or not any(c.isalnum() for c in chunk):
            return
        else:
            variant = (0, 1, 0, 2, 3, 1, 2)[self.note % 7]
        key = (self.speaker, variant)
        if key not in self.bank:
            self.bank[key] = synthesize(*key, mixer)
        self.sound = self.bank[key]
        self.sound.set_volume(settings.get("sfx_volume", 80) / 100)
        self.channel = self.sound.play()
        self.note += 1
        self.next_time = elapsed + VOICES[self.speaker][3]
