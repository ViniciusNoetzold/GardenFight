"""Renderização opcional das oito partituras. O jogo só carrega os OGG prontos."""
from pathlib import Path
import numpy as np
import subprocess

# Tônica, andamento, graus da melodia, baixos por compasso e modo.
SCORES = (
    (50,104,"045271.4","0351",False),
    (53,132,"024.6421","0453",True),
    (55,92,"420.354.","5034",True),
    (48,112,"0.315.24","0524",False),
    (60,108,"024420","0340",True),
    (50,94,"0.214.53","0354",False),
    (57,126,"462.4310","3514",True),
    (52,116,"00.427.1","0541",False),
)
RATE=32000

def render(i,layer_only=False):
    root,bpm,theme,bass,major=SCORES[i]
    scale=(0,2,4,5,7,9,11) if major else (0,2,3,5,7,8,10)
    step=30/bpm
    n=len(theme)
    size=round(16*n*step*RATE)
    track=np.zeros((size,2))
    rng=np.random.default_rng(482+i)

    def play(at,degree,length,gain,voice,pan=0):
        t=np.arange(round(step*length*RATE))/RATE
        freq=440*2**((root+scale[degree%7]+12*(degree//7)-69)/12)
        p=2*np.pi*freq*t
        env=np.minimum(1,t*150)*np.minimum(1,(t[-1]-t)*48)
        if voice=="lead":
            phase=p+.06*np.sin(31*t)
            a=np.sin(phase)+(.13+.055*(i%4))*np.sin(phase*(2+i%3))*np.exp(-6*t)
            if i in (0,3,7):
                a+=.18*np.sin(phase*5)
            env*=np.exp(-t*(2.4+i%3))
        elif voice=="pad":
            a=np.sin(p)+.35*np.sin(p*1.005)
            env*=np.sin(np.pi*t/t[-1])
        elif voice=="bass":
            a=np.tanh(1.6*np.sin(p))+.18*np.sin(2*p)
            env*=np.exp(-3*t)
        elif voice=="kick":
            a=np.sin(2*np.pi*(52*t-3*np.exp(-32*t)))
            env*=np.exp(-13*t)
        else:
            a=np.diff(rng.normal(size=len(t)+1))
            env*=np.exp(-42*t)
        index=(round(at*step*RATE)+np.arange(len(t)))%size
        track[index]+=gain*(env*a)[:,None]*np.array([1-pan,1+pan])

    for bar in range(16):
        start=bar*n
        chord=int(bass[bar%4])
        for j in (0,2,4):
            play(start,chord+j-7,n+.5,.054,"pad",(j-2)*.24)
        for k in range(0,n,2):
            play(start+k,chord-14+(4 if k==4 else 0),1.85,.20,"bass")
            if not k or (bar>=4 and k==4):
                play(start+k,0,1,.17,"kick")
            if bar%8>=2:
                play(start+k+1,0,.45,.043,"hat",.4)
        for k,char in enumerate(theme if bar//4!=2 else theme[::-1]):
            if char=="." or (bar%4==3 and k>=n-2):
                continue
            note=int(char)+chord+(7 if bar//4==1 and k%2 else 0)
            if bar==15 and k==n-3:
                note=0
            at=start+k+(.14 if i in (1,6) and k%2 else 0)
            play(at,note,1.75,.225,"lead",-.13)
            play(at+1.5,note,1.2,.052,"lead",.6)
    track*=.85/np.max(np.abs(track))
    if not layer_only:
        encode(f"ilha{i}",track)
    if i>=4:
        track.fill(0)
        for bar in range(16):
            chord=int(bass[bar%4])
            for k in range(n):
                at=bar*n+k
                degree=int(theme[k]) if theme[k]!="." else 0
                if k in (0, n//2) or (i==5 and k%3==0):
                    play(at,0,.95,.26,"kick")
                play(at+.5,0,.32,.048,"hat",(-1)**k*.35)
                if k%2==0:
                    play(at,chord-14+(4 if k==2 else 0),1.25,.21,"bass")
                if i==6 or k%2==1 or i==4 and k==0:
                    play(at+.25,degree+chord+(7 if i==6 else 0),.75,.135,"lead",(-1)**bar*.45)
        encode(f"ilha{i}_furia",track)
    if i==3:
        track.fill(0)
        for k in range(16*n):
            play(k, int(bass[(k//n)%4])-7+(k%2)*4,.9,.23,"bass")
            play(k+.5,0,.35,.065,"hat")
            if k%2==0:
                play(k,0,1,.18,"kick")
        encode("ilha3_furia",track)

    print(i,round(size/RATE,2))

def encode(name,track):
    target=Path(__file__).parent/"recursos"/f"{name}.ogg"
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(RATE),"-ac","2",
                    "-i","pipe:0","-c:a","libvorbis","-q:a","5",str(target)],
                   input=track.astype("<f4").tobytes(),check=True)

if __name__=="__main__":
    for chapter in range(8):
        render(chapter)
