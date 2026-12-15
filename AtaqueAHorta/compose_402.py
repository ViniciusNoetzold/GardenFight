"""Partituras e renderização offline da 4.0.2. Requer ffmpeg apenas para regenerar os Ogg."""
from array import array
from functools import lru_cache
from pathlib import Path
import math
import subprocess

from compose_campaign import RATE, note
from battle_scores import BATTLES

# BPM, tônica, modo, timbre, ritmo, graus dos acordes e duas frases de oito colcheias.
# O ponto prolonga a nota anterior e o traço é uma pausa.
FIELDS = {
    "varal": (100,43,"major","flute",0,"14625141","1356532-","3.5-321."),
    "canal": (88,43,"dorian","harp",3,"16452141","2-356531","8.7.5-31"),
    "vidro": (112,43,"minor","glass",4,"16425151","1356532-","8-752.1."),
    "estufa": (96,43,"dorian","bell",0,"16425145","3.5.8-76","5-32.1.."),
    "poente": (106,41,"major","flute",1,"14516325","5-6.5312","3..-2.51"),
    "vulcao": (136,38,"phrygian","pulse",2,"12164721","11-25-42","1.5-6542"),
    "raizes": (82,45,"minor","harp",3,"16437521","1..53-21","4.67.5.."),
    "noturno": (112,40,"harmonic","glass",4,"14361551","8.75-634","5.217.8."),
    "canteiro_zero": (92,42,"minor","glitch",5,"11643675","8--53.2-","1.5-7-3."),
}
MODES = dict(major=(0,2,4,5,7,9,11), minor=(0,2,3,5,7,8,10),
             harmonic=(0,2,3,5,7,8,11), dorian=(0,2,3,5,7,9,10),
             phrygian=(0,1,3,5,7,8,10))
KICKS = ("036","035","0146","04","036","0257")


@lru_cache(256)
def sound(kind,key,length):
    if kind in ("hat","kick","bell","reed","bass"):
        return note(kind,key,length)
    step = math.tau*440*2**((key-69)/12)/RATE
    out = array("f")
    for i in range(length):
        t,u,p = i/RATE,i/length,i*step
        if kind=="flute":
            v = math.sin(p+.16*math.sin(31*t))+.16*math.sin(2*p)
        elif kind=="harp":
            v = (math.sin(p)+.42*math.sin(3*p)+.23*math.sin(5*p))*math.exp(-3*u)
        elif kind=="pulse":
            v = math.tanh(3*math.sin(p))*.72+.22*math.sin(2*p)
        elif kind=="glass":
            v = math.sin(p+1.3*math.sin(2.005*p)*math.exp(-5*u))*math.exp(-1.4*u)
        else:
            v = round(math.sin(p+1.2*math.sin(p*.5))*4)/4
        out.append(v*min(1,t*130,(1-u)*8))
    return out


def render(name,score,boss):
    bpm,tonic,mode,lead,groove,progression,a,b = score
    tick = RATE*30/bpm
    size = round(tick*128)
    base,extra = [0.]*size,[0.]*size

    def pitch(degree):
        octave,index = divmod(degree-1,7)
        return tonic+12*octave+MODES[mode][index]

    def play(track,at,kind,key,duration,volume):
        start = round(at*tick)
        for i,v in enumerate(sound(kind,key,round(duration*tick))):
            track[(start+i)%size] += v*volume

    for bar,chord in enumerate(progression*2):
        root = int(chord)
        at = bar*8
        # Variação de resposta e cadência na segunda volta.
        phrase = (a,b,a,b,b,a,b,"5.3-2.1.")[bar%8]
        shift = (0,0,2,-1,0,1,0,0)[bar%8]
        if bar>=8 and bar%4!=3:
            shift += 2 if bar%2 else -2
        for j,c in enumerate(phrase):
            if not c.isdigit():
                continue
            n = pitch(int(c)+shift)+24
            span = 1
            while j+span<8 and phrase[j+span]==".":
                span+=1
            play(base,at+j,lead,n,span*.86,.26)
            play(base,at+j+1.5,"bell",n,1.5,.053 if boss else .09)
        for j in range(8):
            pos = at+j
            if str(j) in KICKS[groove]:
                play(base,pos,"kick",0,.8,.36 if boss else .22)
                play(base,pos,"bass",pitch(root if j<4 else root+4)-(12 if root>4 else 0),1.45,.33)
            if j in (2,6) and (boss or groove in (1,2,5)):
                play(base,pos,"hat",0,.68,.22)
                play(base,pos,"bass",52,.32,.14)
            if j%2 or boss:
                play(base,pos,"hat",0,.29,.08 if boss else .044)
            arpeggio = (0,2,4,7,4,2,7,4)[(j+groove)%8]
            play(base,pos,"harp" if groove%2 else "glass",pitch(root+arpeggio)+12,1.3,.128)
            if boss:
                play(extra,pos+.5,"hat",0,.36,.13)
                play(extra,pos+.5,"pulse",pitch(root+(0,4,2,4)[j%4])+12,.39,.16)
                if j in (0,2,4,6,7):
                    play(extra,pos,"kick",0,.7,.27)
                if j in (0,3,5):
                    play(extra,pos,"reed",pitch(root+4)+12,1.25,.12)
                if bar%4==3 and j>=4:
                    play(extra,pos,"bell",pitch(root+j)+24,.8,.18)

    # Duração idêntica nas duas camadas, com as caudas de eco voltando ao início.
    peak = max(abs(x)+abs(y) for x,y in zip(base,extra))
    gain = min(29800/peak, 4900/math.sqrt(sum(x*x for x in base)/size))
    for suffix,track in (("",base),("_furia",extra)) if boss else (("",base),):
        path = Path(__file__).parent/"recursos"/(name+suffix+".ogg")
        subprocess.run(["ffmpeg","-loglevel","error","-y","-f","s16le","-ar",str(RATE),
                        "-ac","1","-i","pipe:0","-c:a","libvorbis","-q:a","5",str(path)],
                       input=array("h",(round(gain*x) for x in track)).tobytes(),check=True)
    note.cache_clear()
    sound.cache_clear()
    print(name,flush=True)


if __name__=="__main__":
    for group in (FIELDS,BATTLES):
        for name,score in group.items():
            render(name,score,group is BATTLES)
