"""Carta costeira do pós-jogo. A arte fixa é calculada uma vez em baixa resolução."""
from functools import lru_cache
import math
import random
import pygame as pg
from herbarium import text, button, frame, paragraph, GOLD, PAPER, MINT, FADE
import well_art
import orchard_art

POINTS=((134,293),(325,202),(519,272),(729,212),(753,432),(545,481),(328,410),(147,489))
INK=(24,20,41)
SEA=(23,60,83)
SHORT=("Canteiro Zero","Melancião","Pomar","Lado B","Varanda","Poço seco","Mariposas","Porta vermelha")


@lru_cache(1)
def coast():
    s=pg.Surface((426,238))
    rng=random.Random(481)
    s.fill(SEA)
    for _ in range(1250):
        x,y=rng.randrange(426),rng.randrange(238)
        s.fill(rng.choice(((31,78,101),(24,69,91),(40,87,102))),(x,y,rng.randrange(2,12),1))
    for i,(u,v) in enumerate(POINTS):
        x,y=(u-32)//2,(v-106)//2
        turf=((61,112,111),(98,143,69),(159,83,111),(52,96,119),
              (89,138,82),(157,110,72),(92,73,144),(152,68,60))[i]
        def shade(delta):
            return tuple(max(0,c+delta) for c in turf)
        land=[]
        for a in range(56):
            r=1+.08*math.sin(a*1.83+i)+.1*math.cos(a*.57)+rng.uniform(-.05,.05)
            land.append((int(x+54*r*math.cos(a*math.tau/56)),int(y+39*r*math.sin(a*math.tau/56))))
        for dy,c in ((10,(43,113,126)),(7,(87,158,149)),(5,(55,46,56)),(2,(145,94,62)),(0,(235,183,105)),(-3,shade(32)),(-6,turf)):
            pg.draw.polygon(s,c,[(a,b+dy) for a,b in land])
        flecks=shade(19),shade(-14),shade(32)
        for _ in range(76):
            a,b=rng.randrange(-45,46),rng.randrange(-32,33)
            if (a/45)**2+(b/32)**2<1:
                s.fill(rng.choice(flecks),(x+a,y+b-6,3,2))
        for j in range(9):
            a=x+rng.choice((-1,1))*rng.randrange(24,45)
            b=y+rng.randrange(-25,9)
            s.fill((53,44,52),(a,b-3,2,6))
            for d,c in ((0,shade(-38)),(-3,shade(-13)),(-6,shade(46))):
                pg.draw.polygon(s,c,[(a-4,b+d),(a+5,b+d),(a,b+d-8)])
    return pg.transform.scale_by(s,2)


def padlock(s,x,y,scale=1):
    pg.draw.rect(s,FADE,(x-10*scale,y-15*scale,20*scale,25*scale),4*scale,9*scale)
    s.fill(FADE,(x-14*scale,y-3*scale,28*scale,19*scale))
    pg.draw.circle(s,INK,(x,y+4*scale),4*scale)
    s.fill(INK,(x-2*scale,y+4*scale,4*scale,8*scale))


@lru_cache(8)
def vista(i):
    if i==4:
        from village import scenery
        img=scenery(False,15)
    elif i in (1,2,6):
        img=orchard_art.background({1:2,2:0,6:1}[i])
    else:
        img=well_art.cavern({0:1,3:0,5:0,7:2}[i])
    return pg.transform.scale(img,(316,164))


def preview(g,i,opened,t):
    s=g.screen
    box=pg.Rect(907,171,316,164)
    s.fill(INK,box)
    if not opened:
        padlock(s,*box.center,2)
        return
    s.blit(vista(i),box)
    sprite=emblem(g,i,int(t*4))
    img=pg.transform.scale_by(sprite,105/max(sprite.get_size()))
    y=252+int(5*math.sin(t*3))
    well_art.shine(s,1065,y,GOLD,67)
    s.blit(img,img.get_rect(center=(1065,y)))
    for j in range(12):
        x=918+(79*j+round(t*11))%292
        s.fill(GOLD,(x,182+int((j*53-t*16)%140),3,3))


def emblem(g,i,phase):
    if i in (0,1):
        frames=g.cast[("zero","melon")[i]]["frames"]
        sprite=frames[phase%len(frames)]
    elif i==2:
        sprite=orchard_art.guardian(phase%2)
    elif i==3:
        sprite=well_art.warden(0,phase%2)
    elif i==4:
        from dialogue_stage import tonico
        sprite=tonico()
    else:
        from island_duel import portrait
        sprite=portrait(i-4,phase%2)
    return sprite


def draw(menu,g):
    from continuations import CHAPTERS, BACK, PLAY, available, milestones, focus
    s,f=g.screen,g.menu_fonts
    mouse=g.get_virtual_mouse()
    pad=g.gamepad.using_gamepad
    t=menu.elapsed if g.settings.get("animations_enabled",True) else 0.
    marks=milestones(g.meta)
    n=sum(all(marks[:i+2]) for i in range(8))
    selected=menu.extra
    key,title,_,hint=CHAPTERS[selected]
    unlocked=available(g.meta,key)
    s.fill((19,17,31))
    text(s,f["h2"],"DEPOIS DA COLHEITA",45,47,GOLD,515,True)
    text(s,f["body"],"CONTINUAÇÕES    /    "+str(n)+" de 8 concluídas",45,79,FADE,520,True)
    text(s,f["hud"],f"{int(n*100/8+.5)}%",1165,60,MINT)
    for i in range(8):
        s.fill(MINT if i<n else (69,60,83),(657+55*i,55,50,11))
    frame(s,pg.Rect(28,102,860,484),GOLD)
    s.blit(coast(),(32,106))
    for j in range(21):
        x,y=46+(j*159)%813,118+(j*47)%452
        if abs(math.sin(t*1.7+j))>.93 and s.get_at((x,y))[:3]==SEA:
            s.fill((126,210,197),(x-3,y,7,2))
            s.fill((126,210,197),(x,y-3,2,7))
    for j,((x,y),(u,v)) in enumerate(zip(POINTS,POINTS[1:])):
        for a in range(1,17):
            p=a/17
            c=(round(x+(u-x)*p+13*math.sin(p*math.pi)),round(y+(v-y)*p+15*math.sin(p*math.tau)))
            pg.draw.circle(s,INK,c,5)
            pg.draw.circle(s,GOLD if j<n else (133,135,142),c,3)
    for i,(x,y) in enumerate(POINTS):
        active=i==selected
        opened=available(g.meta,CHAPTERS[i][0])
        accent=GOLD if active else MINT if i<n else PAPER if opened else (115,111,130)
        if opened and i==n:
            well_art.shine(s,x,y,GOLD,61+round(4*math.sin(t*4)))
        if opened and menu.unlock_time and i==menu.unlock_index and g.settings.get("animations_enabled",True):
            p=1-menu.unlock_time/1.1
            pg.draw.circle(s,GOLD,(x,y),round(37+p*34),max(1,round(5*(1-p))))
            for ray in range(10):
                a=ray*math.pi/5
                pg.draw.line(s,PAPER,(x+46*math.cos(a),y+46*math.sin(a)),
                             (x+(61-15*p)*math.cos(a),y+(61-15*p)*math.sin(a)),2)
        if active or math.dist(mouse,(x,y))<46:
            pg.draw.circle(s,PAPER,(x,y),42,2)
        pg.draw.circle(s,INK,(x,y+2),38)
        pg.draw.circle(s,accent,(x,y),35)
        pg.draw.circle(s,(38,30,47),(x,y),31)
        if opened:
            sprite=emblem(g,i,int(t*4) if active else 0)
            icon=pg.transform.scale_by(sprite,46/max(sprite.get_size()))
            s.blit(icon,icon.get_rect(center=(x,y)))
        else:
            padlock(s,x,y)
        pg.draw.circle(s,INK,(x+27,y-26),14)
        text(s,f["small"],str(i+1),x+27,y-26,accent)
        if i<n:
            pg.draw.lines(s,MINT,False,[(x-36,y-23),(x-28,y-14),(x-13,y-34)],5)
        if active:
            a=y-51+round(3*math.sin(5*t))
            pg.draw.polygon(s,GOLD,[(x-10,a-10),(x+10,a-10),(x,a)])
        if opened:
            width=f["small"].size(SHORT[i])[0]+24
            pg.draw.rect(s,INK,(x-width//2,y+45,width,25),border_radius=5)
            text(s,f["small"],SHORT[i],x,y+57,accent)
    frame(s,pg.Rect(898,102,334,484),GOLD if unlocked else FADE)
    text(s,f["body"],f"CAPÍTULO   {selected+1:02} / 08",1065,137,GOLD)
    preview(g,selected,unlocked,t)
    text(s,f["hud"],title if unlocked else "Território oculto",1065,373,PAPER,301)
    if not unlocked:
        hint="Termine a campanha principal." if not marks[0] else "Próximo passo • "+CHAPTERS[focus(g.meta)][1]+"."
    paragraph(s,f["body"],hint,1065,420,284,FADE,24)
    status="Concluído" if selected<n else "Disponível" if unlocked else "Bloqueado"
    if unlocked and selected>=5:
        progress=g.meta.get("journeys",{}).get(key,{})
        from journey_data import STAGES
        total=len(STAGES[selected-5])
        found=progress.get("relics",0).bit_count()
        text(s,f["small"],f"{total} trechos   •   Fragmentos {found}/{total}",1065,506,FADE)
        if progress.get("sector",0) or progress.get("step",0):
            status=f"Retomar • trecho {progress['sector']+1}"
    best=g.meta.get("duel_ranks",{}).get(str(selected-4))
    if unlocked and best:
        status+=f"   •   Melhor {best}"
    import world_trophies
    if unlocked and selected>=4 and world_trophies.grade(g.meta,selected+2)=="S":
        label="Retirar" if g.meta["s_trail"]==selected+2 else "Equipar"
        button(s,world_trophies.EXTRA,f["small"],label+" rastro S "+("[RS]" if pad else "[T]"),True)
        status="S   •   "+status
    text(s,f["body"],status,1065,541,MINT if unlocked else GOLD)
    button(s,BACK,f["body"],"Voltar [B]" if pad else "Voltar [Esc]",BACK.collidepoint(mouse))
    from island_stories import footer
    footer(g,selected,unlocked)
    button(s,PLAY,f["hud"],("Abrir [A]" if pad else "Abrir [Enter]") if unlocked else "Bloqueado",unlocked)
