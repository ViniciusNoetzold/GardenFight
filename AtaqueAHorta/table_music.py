"""Notas curtas da valsa, no mesmo mixer dos bipes."""
from array import array
from functools import lru_cache
import math
import pygame as pg


@lru_cache(16)
def tone(note, rate, channels):
    freq = (261.63,329.63,392.,523.25)[note]
    samples = array("h")
    for i in range(round(.42*rate)):
        t = i/rate
        phase = math.tau*freq*t
        env = min(1,t*150)*math.exp(-8*t)*min(1,max(0,.42-t)*50)
        value = int(5900*env*(math.sin(phase)+.34*math.sin(phase*2.01)))
        samples.extend([value]*channels)
    return pg.mixer.Sound(buffer=samples)


def chime(g,note):
    mixer = pg.mixer.get_init()
    if not mixer or mixer[1]!=-16 or not g.settings.get("audio_master",True) or not g.settings.get("sfx_enabled",True):
        return
    sound = tone(note,mixer[0],mixer[2])
    sound.set_volume(g.settings.get("sfx_volume",80)/100)
    sound.play()
