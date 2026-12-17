"""Camadas de cenário e sinalização das três trilhas da fita."""
import math
import pygame as pg
import danger_cues
import well_art as art
import orchard_art
from herbarium import text, button, frame, GOLD, MINT, PAPER, FADE
from radio_room import FLOOR, COLOR, BACK, ACT, JUMP, LEFT, RIGHT, EXIT, RETRY, guardian
from journey_data import TITLES, STAGES, FOES


def station(r,g,j,cam,t):
    s,f=g.screen,g.menu_fonts
    x,y=r.station(j)
    x-=cam
    if not -140<x<1420:
        return
    color=COLOR[r.i]
    active=j==r.target and r.delivery is None
    if r.i==0:
        for d in (-66,66):
            pg.draw.lines(s,(83,47,56),False,[(x+d,85),(x+d*1.4,y-96),(x+d,y)],12)
            pg.draw.lines(s,(159,104,71),False,[(x+d,85),(x+d*1.4,y-96),(x+d,y)],4)
        art.dial(s,x,y-62,48,GOLD if active else FADE)
        if active:
            art.shine(s,x,y-68,GOLD,86)
            text(s,f["body"],"TOQUE" if r.beat<2 else "ESPERE",x,y-147,GOLD)
            s.fill(art.INK,(x-60,y-127,120,8))
            s.fill(MINT if r.beat<2 else GOLD,(x-60,y-127,round(120*((2-r.beat)/2 if r.beat<2 else (3.7-r.beat)/1.7)),8))
    elif r.i==1:
        from village import villager
        for d in (-85,78):
            s.fill((94,47,52),(x+d,y-130,12,132))
        s.fill((59,29,54),(x-100,y-158,200,45))
        for k in range(7):
            s.fill(color if k%2 else GOLD,(x-94+k*27,y-153,26,35+5*(k%2)))
        img=villager(3)
        s.blit(img,img.get_rect(midbottom=(x,y-20)))
        s.fill((139,68,62),(x-93,y-31,186,31))
        s.fill((29,69,94),(x-84,y+7,168,60))
        for k in range(5):
            s.fill((85,156,170),(x-68+round(11*math.sin(t*3+k)),y+11+10*k,135,2))
        if active:
            for d in (-1,1):
                pg.draw.ellipse(s,GOLD,(x-14+d*16,y+17+int(4*math.sin(4*t)),28,33))
            s.fill(PAPER,(x-3,y+13,6,44))
        else:
            pg.draw.ellipse(s,FADE,(x-14,y+20,28,28),3)
    else:
        s.fill(art.INK,(x-66,y-143,132,144))
        s.fill((147,45,54),(x-58,y-136,116,136))
        for d in range(-50,58,21):
            s.fill((100,34,54),(x+d,y-130,4,128))
        s.fill(GOLD,(x+35,y-65,12,12))
        if active and r.echo:
            art.shine(s,x,y-81,MINT,85)
            art.dial(s,x,y-83,33,MINT)
            text(s,f["body"],f"DIAL {r.dial+1}   /   ALVO {r.sequence[r.step]+1}",x,y-170,GOLD)
    if r.near()==j and not r.opening and r.target is not None:
        pg.draw.rect(s,PAPER,(x-101,y-6,202,5))


def draw(r,g):
    s,f=g.screen,g.menu_fonts
    cam=round(r.cam)
    t=r.t if g.settings.get("animations_enabled",True) else 0
    pad=g.gamepad.using_gamepad
    color=COLOR[r.i]
    bg=orchard_art.background(1) if r.i==1 else art.cavern(r.i)
    s.blit(bg,(-int(315+306*math.sin(cam/2140)),0))
    for j in range(7):
        x=int((j*253-cam*.52)%1730)-180
        if r.i==1:
            pg.draw.line(s,art.INK,(x,145),(x+253,110),5)
            for dx in range(0,250,90):
                art.lamp(s,x+dx,159-dx//7,True)
        elif r.i==2:
            art.dial(s,x,257+67*(j%3),42+12*(j%4),(117,62,68))
        else:
            pg.draw.lines(s,(29,60,72),False,[(x,90),(x+54,234),(x-19,413),(x+18,576)],25)
    s.blit(art.ledge(r.i,1280,True),(0,FLOOR))
    for j,(a,y,w) in enumerate(r.platforms()):
        x=round(a)-cam
        if -130<x<1410:
            s.blit(art.ledge(r.i,w,False),(x-w//2,y))
            if j==4*r.secret+3 and not r.relics&(1<<r.sector):
                cy=y-41+round(5*math.sin(t*4))
                art.shine(s,x,cy,GOLD,55)
                pg.draw.polygon(s,GOLD,[(x,cy-18),(x+13,cy),(x,cy+18),(x-13,cy)])
                s.fill(PAPER,(x-3,cy-8,5,12))
    for j in range(3):
        station(r,g,j,cam,t)
    ex=r.origin+EXIT-cam
    if ex<1380:
        pg.draw.rect(s,art.INK,(ex-69,FLOOR-181,138,181),border_radius=40)
        pg.draw.rect(s,MINT if r.target is None else FADE,(ex-69,FLOOR-181,138,181),6,border_radius=40)
        art.dial(s,ex,FLOOR-98,35,MINT if r.target is None else FADE)
        text(s,f["body"],"SAÍDA" if r.target is None else "FECHADO",ex,FLOOR-212,PAPER)
    x,y=round(r.x)-cam,round(r.y)
    if r.zone:
        zone=r.zone.move(-cam,0)
        marker=(max(35,min(1245,zone.centerx)),zone.bottom-114) if r.kind!="sweep" else (x,zone.top-57)
        if r.warn>0:
            danger_cues.area(s,zone,r.kind,r.warn/r.lead,marker)
        else:
            pg.draw.rect(s,art.PINK,zone)
            pg.draw.rect(s,PAPER,zone,5)
    if r.delivery is not None:
        a,b=r.destination()
        a-=cam
        art.shine(s,a,b-60,MINT,81)
        art.dial(s,a,b-60,29,MINT)
        title=("VÁLVULA" if r.beat<2 else "ESPERE","LANTERNA","ANTENA")[r.i]
        text(s,f["body"],title,a,b-118,MINT)
        if r.i==1:
            s.fill(MINT,(a-50,b-100,round(100*min(1,r.steady/.55)),6))
        art.shine(s,x-r.face*43,y-78,GOLD,26)
        art.circle(s,GOLD,x-r.face*43,y-78,7)
    elif r.target is not None:
        a,b=r.foe() if r.opening else (r.x+159*math.cos(t*1.7),187+round(28*math.sin(3*t)))
        a,b=round(a)-cam,round(b)
        img=guardian(r.i,int(t*4)%2)
        if not r.opening:
            pg.draw.circle(s,color,(a,b),49,2)
        elif r.flash:
            pg.draw.line(s,MINT,(x,y-34),(a,b),5)
        s.blit(img,img.get_rect(center=(a,b)))
        for j in range(r.guard):
            s.fill(GOLD,(a-6*r.guard+12*j,b-51,10,6))
    sprite=r.walk[int(t*9)%len(r.walk)] if r.vx and r.floor_id is not None else r.hero
    if r.face<0:
        sprite=pg.transform.flip(sprite,True,False)
    if r.hurt:
        pg.draw.circle(s,art.PINK,(x,y-36),47,3)
    s.blit(sprite,sprite.get_rect(midbottom=(x,y)))
    if r.pulse:
        pg.draw.circle(s,MINT,(x,y-32),round(148*(1-r.pulse/.38)),3)
    if r.state=="rise":
        s.fill((29,95,118),(0,y,1280,720-y))
        s.fill(MINT,(0,y,1280,6))
    frame(s,pg.Rect(12,9,1256,85),color)
    button(s,BACK,f["body"],"Sair [B]" if pad else "Sair [Esc]",BACK.collidepoint(g.get_virtual_mouse()))
    for j in range(5):
        s.fill(art.PINK if j<r.hp else (84,60,82),(192+30*j,46,24,13))
    text(s,f["hud"],TITLES[r.i]+"   /   "+STAGES[r.i][r.sector],640,36,PAPER,552)
    text(s,f["small"],f"Trecho {r.sector+1}/{len(STAGES[r.i])}    •    {r.step}/{r.count} selos    •    {r.relics.bit_count()} fragmentos",640,68,color)
    text(s,f["body"],FOES[r.i] if r.target is not None else "Caminho livre",1092,37,GOLD)
    for j,offset in enumerate(r.offsets):
        lit=r.delivery==j or (r.delivery is None and r.target==j and (r.i==0 or r.echo))
        s.fill(GOLD if lit else FADE,(985+round(offset*.065),65,26,5))
    s.fill(GOLD,(998+round((r.x-r.origin)*.065),58,9,16))
    if r.target is None:
        hint="Siga à direita e gire a manivela na saída."
    elif r.delivery is not None:
        a,b=r.destination()
        direction="esquerda" if r.x>a+107 else "direita" if r.x<a-107 else "suba" if r.y>b+43 else "desça" if r.y<b-43 else "aqui"
        hint=("Gire na batida","Pouse na lanterna","Conecte a antena")[r.i]+"   •   "+direction
    elif r.opening:
        hint="Fique perto da guarda para K-7 disparar."
    else:
        hint=("Ative a raiz dourada durante a batida.","Encontre a barraca com asas douradas no reflexo.",
              "Ligue o rádio, procure o eco e ajuste o dial.")[r.i]
        if r.i!=1 and (r.i==0 or r.echo):
            a,b=r.station(r.target)
            hint+=("   ◀" if a<r.x-110 else "   ▶" if a>r.x+110 else "   ↑" if r.y>b+40 else "")
    if r.zone and r.warn>0:
        hint=("Pule!" if r.kind=="sweep" else "Saia da marca!")+f"   {math.ceil(10*r.warn)/10:.1f} s"
    elif r.notice:
        hint=r.message
    frame(s,pg.Rect(10,628,1260,79),color)
    text(s,f["body"],hint,568,666,GOLD if r.notice or r.zone else PAPER,520)
    action="Girar" if r.target is None else ("Tocar","Seguir","Rádio")[r.i]
    if r.delivery is not None:
        action=("Girar","Soltar","Ligar")[r.i]
    for box,label in ((LEFT,"Esquerda"),(RIGHT,"Direita"),(JUMP,"Pular [A]" if pad else "Pular [Espaço]"),(ACT,action+(" [Y]" if pad else " [F]"))):
        button(s,box,f["body"],label,box.collidepoint(g.get_virtual_mouse()))
    if r.state=="lost":
        frame(s,pg.Rect(300,225,680,270),GOLD)
        text(s,f["h2"],"O sinal caiu",640,284,GOLD)
        text(s,f["body"],"Seus selos e fragmentos estão a salvo.",640,341,PAPER)
        button(s,RETRY,f["hud"],"Retomar [A]" if pad else "Retomar [Enter]",True)
