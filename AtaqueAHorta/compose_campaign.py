"""Regenera as duas faixas originais em PCM mono, sem dependências."""
import math
from functools import lru_cache
import random
from array import array
from pathlib import Path
import wave

RATE = 22050


@lru_cache(None)
def note(kind, key, length):
    rng = random.Random(401)
    step = math.tau * 440 * 2**((key-69)/12) / RATE
    out = []
    for i in range(length):
        t, p = i/RATE, step*i
        u = i/length
        if kind == "hat":
            v = rng.uniform(-1,1)*math.exp(-8*u)
        elif kind == "kick":
            v = math.sin(320*t+12*(1-math.exp(-55*t)))*math.exp(-5*u)
        elif kind == "bell":
            v = (math.sin(p)+.34*math.sin(2.01*p)+.15*math.sin(4*p))*math.exp(-4*u)
        elif kind == "reed":
            v = math.tanh(2*math.sin(p+.037*math.sin(34*t)))+.18*math.sin(p*2)
        else:
            v = (math.sin(p)+.24*math.sin(2*p))*math.exp(-1.6*u)
        out.append(v*min(1,t*180,(1-u)*6))
    return out


def compose(name, bpm, roots, melody, field):
    beat = 60*RATE/bpm
    track = [0.] * round(beat*4*len(roots))

    def play(at, kind, key, duration, volume):
        start = round(at*beat)
        for i,v in enumerate(note(kind,key,round(beat*duration))):
            track[(start+i)%len(track)] += volume*v

    for bar,root in enumerate(roots):
        at = bar*4
        third = 3 if root in (45,40,38) else 4
        for j,offset in enumerate((0,7,12,7) if field else (0,7)):
            play(at+j*(1 if field else 2),"bass",root+offset,.8 if field else 1.9,.32)
        for j,n in enumerate((0,third,7,14,12,7,third,7)):
            if field:
                if j%2:
                    for k in (third,7,12):
                        play(at+j/2,"bell",root+12+k,.42,.12)
                play(at+j/2,"hat",0,.21,.10 if j%2 else .05)
                if j in (0,3,4):
                    play(at+j/2,"kick",0,.4,.32)
            else:
                play(at+j/2,"bell",root+12+n,1.6,.16)
        for j,key in enumerate(melody[bar]):
            if key:
                play(at+j/2,"reed" if field else "bell",key,.41 if field else 1.8,.24 if field else .33)
                play(at+j/2+.75,"bell",key,1,.075)
    scale = 27000/max(map(abs,track))
    with wave.open(str(Path(__file__).parent/"recursos"/(name+".wav")),"wb") as f:
        f.setparams((1,2,RATE,0,"NONE",""))
        f.writeframes(array("h",(round(v*scale) for v in track)).tobytes())


if __name__ == "__main__":
    compose("trilhas",84,[41,43,40,45,38,43,48,48],[
        [76,0,0,72,69], [71,74,0,0,67,0,71], [76,0,79,0,74], [72,0,0,71,69],
        [65,0,69,72,76], [74,0,71,0,67,0,69,71], [72,0,79,0,76], [74,0,0,67,72]],False)
    compose("bom_broto",128,[48,43,45,41,48,38,43,43,48,40,41,45,38,43,48,43],[
        [72,76,79,0,0,81,79,76], [74,0,71,74,79,0,74], [76,0,72,0,69,72,76,79], [77,76,0,72,69],
        [67,72,0,76,79,0,84], [81,0,77,74,0,77,76], [74,71,67,0,71,74,79], [0,79,0,77,74,0,71],
        [76,79,84,0,83,0,79], [76,0,71,74,76,0,79], [81,0,84,81,79,77,0,72], [76,0,72,0,69],
        [74,77,0,81,0,77,76,74], [71,0,74,79,0,77,74], [72,0,76,79,84], [0,0,67,71,74,0,71,67]],True)
