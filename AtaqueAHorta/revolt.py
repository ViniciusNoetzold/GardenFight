"""A Revolta das Pragas • encontros, formas finais e reações."""
from functools import lru_cache
import math
import field_art
import random
import pygame as pg
from bosses import _make_white_flash
from ground_enemies import HazardZone
from meta_progression import record_bestiary_kill, grant_instant_spoils, save_meta_progress

IDS = ("lace","coal","dew","coin","abbess","bell","eco","sismico")
NAMES = ("Rendeira Ácida","Caruncho de Brasa","Pirilampo Polar","Joaninha de Ouro",
         "Madre das Traças","Sineiro Oco","Elite • Eco","Elite • Sísmico")
COLORS = ((146,246,127),(255,113,69),(93,226,255),(255,209,70),
          (255,142,210),(253,166,83),(192,151,255),(233,129,88))
FORMS = {
    "carrot": ("Coroa de Espinhos","Saia da marca e volte ao centro entre as raízes.",(255,149,67)),
    "broccoli": ("Bosque Errante","Dois lagos de seiva deixam uma ilha no meio.",(136,250,139)),
    "onion": ("Olho do Temporal","Compense o vento e passe entre as lágrimas.",(140,212,255)),
    "pepper": ("Forja Solar","Salte as brasas que quicam sobre o fogo.",(255,94,87)),
    "potato": ("Fortaleza de Barro","A falha abre do centro para as bordas. Pule cedo.",(255,202,100)),
    "eggplant": ("Eclipse Real","Entre nos vãos dos pilares antes do clarão.",(200,137,255)),
}
INK=(35,19,49)
LIGHT=(255,250,202)


@lru_cache(None)
def bug(i):
    # Silhuetas desenhadas em meia malha e espelhadas no eixo do corpo.
    c=COLORS[i]
    shade=tuple(int(v*.53) for v in c)
    a=pg.Surface((17,26),pg.SRCALPHA)
    def poly(color,*pts):
        pg.draw.polygon(a,color,pts)
    def dot(x,y,r,color):
        pg.draw.circle(a,color,(x,y),r)
    if i in (0,4,6):
        poly(INK,(16,11),(6,2),(0,1),(2,12),(7,15),(3,23),(10,22),(16,18))
        poly(c,(15,12),(6,4),(2,3),(4,11),(11,15),(6,21),(10,20),(16,16))
        poly(shade,(3,5),(12,12),(5,10))
        dot(7,9,3,INK); dot(7,9,2,LIGHT)
        dot(10,17,2,shade)
    elif i in (2,3):
        dot(8,12,8,INK); dot(8,12,6,c)
        dot(6,10,3,LIGHT); dot(8,15,2,shade)
        dot(16,19,7,INK); dot(16,19,5,c); dot(15,20,3,LIGHT)
    else:
        poly(INK,(16,23),(1,20),(6,15),(4,4),(10,8),(16,5))
        poly(shade,(16,21),(4,19),(8,15),(6,7),(11,10),(16,7))
        poly(c,(4,19),(8,15),(16,14),(16,18))
        pg.draw.line(a,LIGHT,(6,18),(15,16))
        dot(13,22,2,c)
    pg.draw.line(a,INK,(14,10),(10,2),2)
    dot(10,2,2,c)
    dot(16,13,7,INK); dot(16,12,5,shade)
    poly(INK,(10,10),(16,12),(16,17),(10,16))
    pg.draw.rect(a,LIGHT,(12,12,2,3))
    if i==3:
        dot(7,10,4,INK)
        dot(6,9,2,LIGHT)
        dot(10,15,2,INK)
    if i==4:
        poly(INK,(0,10),(2,24),(7,22),(11,13))
        poly(c,(2,14),(3,22),(6,20),(8,15))
        dot(5,18,2,LIGHT)
    if i==5:
        pg.draw.rect(a,INK,(0,16,10,7))
        pg.draw.rect(a,c,(1,17,8,4))
        pg.draw.line(a,LIGHT,(2,17),(7,17))
    if i>=4:
        poly(INK,(9,1),(14,5),(16,0),(16,9),(10,8))
        poly(c,(11,4),(14,7),(16,3),(16,8),(12,7))
    s=pg.Surface((34,26),pg.SRCALPHA)
    s.blit(a,(0,0)); s.blit(pg.transform.flip(a,True,False),(17,0))
    return pg.transform.scale_by(s,4 if i in (4,5) else 2)


def spawn(g,cls,i,hp=None):
    secret=i in (4,5)
    spr=bug(i)
    wave=g.infinite_wave if g.is_infinite_like() else g.campaign_wave
    depth=wave if g.is_infinite_like() else wave+g.stage_index*5
    health=(110+depth*14 if secret else 14+depth*2+i*3)
    health=round(health*g.plague_summary.get("enemy_hp_mult",1)*(1.25 if g.active_relic_id=="dark_scarecrow" else 1))
    m=cls((1,3,2,2,1,4)[i],spr,_make_white_flash(spr),960 if secret else random.randint(150,1770),
          135,health,105 if secret else 154+i*18,(3.5,2.7,2.9,3.1,2.6,3.2)[i],
          archetype=("zigzag","floater","floater","zigzag","zigzag","tank")[i],
          name=NAMES[i],score_value=420 if secret else 65+i*15,xp_gems=8 if secret else 3)
    m.rebel=i
    m.species=IDS[i]
    if hp is not None:
        m.hp=max(1,min(health,hp))
    g.minions.append(m)
    return m


def enlist(g,cls,w):
    if g.quest.route or w<2 or g.wave_pending_spawns<=g.wave_elites_pending:
        return False
    if g.is_infinite_like():
        if g.wave_pending_spawns!=g.wave_elites_pending+1:
            return False
    elif g.selected_mode!="CAMPAIGN" or g.wave_pending_spawns!=g.wave_total_spawns:
        return False
    spawn(g,cls,3 if random.random()<.13 else (g.stage_index+w-2)%3)
    return True


def altar(g):
    if (g.selected_mode=="CAMPAIGN" and not g.quest.route and g.campaign_phase=="WAVES"
            and not g.seal_used and not g.stage_exit_open and (g.wave_pending_spawns or g.minions)):
        return {3:146,5:1774}.get(g.campaign_wave)


def summon(g,cls):
    x=altar(g)
    if x is None or abs(g.player_x-x)>126:
        return False
    g.seal_used=True
    m=spawn(g,cls,4 if x<960 else 5)
    announce(g,m.name,"Encontro secreto • Quebre o selo para ganhar um baú!")
    return True


def announce(g,title,sub):
    g.stage_banner_title=title.upper()
    g.stage_banner_sub=sub
    g.stage_banner_timer=2.4
    g.sfx.play("elite_spawn")


def zone(g,x,kind,width,height,delay,life=.65):
    x=max(55,min(1865,x))
    g.hazard_zones.append(HazardZone(kind,x,g._find_safe_floor_y(x),width=width,
                                    height=height,telegraph=delay,duration=life))


@lru_cache(None)
def gem(c):
    s=pg.Surface((26,32),pg.SRCALPHA)
    for d,color in ((0,INK),(3,c),(8,LIGHT)):
        pg.draw.polygon(s,color,[(13,d),(25-d,14),(13,31-d),(d,14)])
    return s


def volley(g,m,cls,c,offsets,**kw):
    aim=max(-3,min(3,(g.player_x-m.x)/165))
    for offset in offsets:
        g.projectiles.append(cls("pip",gem(c),m.x,m.y+26,4.5,vx=aim+offset,warning_time=.36,**kw))


def shoot(g,m,cls):
    i=m.rebel
    angry=m.hp<=m.max_hp*.5
    if i==0:
        zone(g,g.player_x,"acid",130,28,1,1.8)
    elif i==1:
        volley(g,m,cls,COLORS[i],(0,),bounces=1,gravity=.05)
    elif i==2:
        volley(g,m,cls,COLORS[i],(-.85,.85),sway_amp=65,sway_speed=5)
    elif i==3:
        m.vx=abs(m.vx)*(1 if m.x>=g.player_x else -1)
        volley(g,m,cls,COLORS[i],(0,))
    elif i==4:
        volley(g,m,cls,COLORS[i],(-2,0,2) if angry else (-1,1),sway_amp=52,sway_speed=4)
        if angry:
            zone(g,g.player_x,"acid",148,26,1.1,1.5)
    else:
        for j in range(3 if angry else 2):
            for sign in (-1,1):
                zone(g,g.player_x+sign*(85+j*146),"root_spike",72,120,.85+j*.3)


def elite(g,m,dt,cls):
    if m.elite_mod not in IDS[6:]:
        return
    m.pulse=getattr(m,"pulse",3.4)-dt
    if m.pulse<=0:
        m.pulse=4.8
        if m.elite_mod=="eco":
            volley(g,m,cls,COLORS[6],(-1,1),sway_amp=32,sway_speed=3)
        else:
            zone(g,g.player_x,"root_spike",98,160,1.15)


def transform(g,pat):
    if g.register or g.quest.fight or pat not in FORMS or g.boss_hp>g.boss_max_hp*.25:
        return
    if not g.final_form:
        g.final_form=pat
        name,tip,c=FORMS[pat]
        announce(g,name,tip)
        g.boss_phase2_timer=1.65
        g.spawn_burst(g.boss_x,g.boss_y,[c,LIGHT],count=28,size=6)


def cast(g,cls):
    p=g.final_form
    c=FORMS[p][2]
    x=g.player_x
    g.form_cycle+=1
    if p=="carrot":
        for j in range(-2,3):
            zone(g,x+j*177,"root_spike",76,165,.85+abs(j)*.36,.42)
    elif p=="broccoli":
        for d in (-185,185):
            zone(g,x+d,"acid",205,32,.95,2.1)
    elif p in ("onion","pepper"):
        if p=="onion":
            g.boss_wind_timer=1.4
            g.boss_wind_dir=1 if g.form_cycle%2 else -1
        else:
            zone(g,x,"fire",144,46,1.2,1.3)
        for d in (-2,0,2):
            g.projectiles.append(cls("pip",gem(c),g.boss_x,g.boss_y,4.6,vx=d,warning_time=.65,
                                     bounces=int(p=="pepper"),sway_amp=68 if p=="onion" else 0,sway_speed=4))
    elif p=="potato":
        for j in range(-4,5):
            zone(g,960+j*210,"root_spike",158,80,.8+.21*abs(j),.38)
    else:
        for j in range(5):
            zone(g,105+175*(g.form_cycle%2)+j*365,"arcane_pillar",108,900,1.45,.48)


def regalia(s,r,p,t):
    c=FORMS[p][2]
    n=list(FORMS).index(p)
    x,y=r.center
    w=max(40,r.w//2)
    for sign in (-1,1):
        for j in range(3):
            a=(j-1)*.61+.12*math.sin(t*4)
            length=w*(1.38+.35*((j+n)%3==0))
            tip=(x+sign*int(length*math.cos(a)), y+int(length*math.sin(a)))
            base=(x+sign*w//2,y+(j-1)*w//3)
            pg.draw.line(s,INK,base,tip,19)
            pg.draw.line(s,c,base,tip,10)
            tx,ty=tip
            if p=="potato":
                pg.draw.rect(s,INK,(tx-21,ty-21,42,42))
                pg.draw.rect(s,c,(tx-16,ty-16,32,32),5)
            elif p=="broccoli":
                for dx,dy in ((-12,3),(12,3),(0,-12)):
                    pg.draw.circle(s,INK,(tx+dx,ty+dy),18)
                    pg.draw.circle(s,c,(tx+dx,ty+dy),13)
            elif p=="onion":
                pg.draw.circle(s,c,tip,19,4)
                pg.draw.circle(s,LIGHT,tip,12,2)
            elif p=="pepper":
                flame=[(tx-19,ty+8),(tx-15,ty-19),(tx-6,ty-9),(tx+5,ty-37),
                       (tx+19,ty+6),(tx+8,ty+17),(tx-9,ty+17)]
                pg.draw.polygon(s,c,flame)
                pg.draw.polygon(s,INK,flame,3)
                pg.draw.circle(s,(255,199,53),tip,10)
            elif p=="carrot":
                pts=[(tx+sign*30,ty-11),(tx-sign*12,ty-14),(tx-sign*10,ty+14)]
                pg.draw.polygon(s,c,pts)
                pg.draw.polygon(s,INK,pts,3)
            else:
                pg.draw.circle(s,c,tip,22)
                pg.draw.circle(s,INK,(tx+sign*6,ty-4),18)
                s.blit(gem(c),gem(c).get_rect(center=tip))
            pg.draw.circle(s,LIGHT,tip,5)
    for j in range(-2,3):
        pos=(x+j*w//3,r.top+abs(j)*9+int(5*math.sin(t*5+j)))
        s.blit(gem(c),gem(c).get_rect(center=pos))


def record(g,key):
    first=not g.meta.get("bestiary_kills",{}).get(key)
    record_bestiary_kill(g.meta,key,1)
    if first and key in IDS+("apple","silk","clockwork","boss_orchard"):
        amount=reward(key)
        grant_instant_spoils(g.meta,amount)
        g.run_bonus_spoils+=amount
        g.meta=save_meta_progress(g.meta)
        g.add_score(0,g.player_x,g.player_y-140,label=f"BESTIÁRIO +{amount} ESPÓLIOS",color=LIGHT)


def reward(key):
    return 30 if key in ("abbess","bell","boss_orchard") else 15 if key in ("coin","eco","sismico") else 6


def element(g,shot):
    if g.run_elapsed_seconds<g.cold_until or shot.slow_duration or g.event_mgr.is_active("rime"):
        return "ice"
    if shot.splash_radius or g.event_mgr.is_active("embers"):
        return "fire"


def impact(g,target,dmg,x,y,crit,kind):
    now=g.run_elapsed_seconds
    old,limit=getattr(target,"brand",(None,0))
    reaction=None
    if kind:
        if old and old!=kind and limit>now:
            pair=tuple(sorted((kind,old)))
            reaction={("fire","ice"):"CHOQUE TÉRMICO",("fire","spark"):"SOBRECARGA",
                      ("ice","spark"):"GEADA ELÉTRICA"}[pair]
            dmg=round(dmg*1.5)
            if g.active_relic_id=="well_echo" and now>=g.echo_ready:
                g.add_super_charge(4)
                g.echo_ready=now+2
            target.brand=(None,0)
        else:
            target.brand=(kind,now+2.5)
    if (reaction or crit or kind) and g.settings.get("particles_enabled",True):
        c={"fire":COLORS[1],"ice":COLORS[2],"spark":COLORS[6]}.get(kind,COLORS[3])
        g.hit_stars.append((now,x,y,c,reaction or ("CRÍTICO" if crit else "")))
        g.hit_stars=g.hit_stars[-20:]
    return dmg


def draw(g,s):
    x=altar(g)
    if x:
        y=g._find_safe_floor_y(x)-85
        c=COLORS[4 if x<960 else 5]
        pedestal=field_art.shrine(c)
        s.blit(pedestal,pedestal.get_rect(midbottom=(x,y+85)))
        t=g.run_elapsed_seconds if g.settings.get("animations_enabled",True) else 0
        jewel=gem(c)
        s.blit(jewel,jewel.get_rect(center=(x,y+round(4*math.sin(3*t)))))
        prompt="[F] ROMPER SELO" if abs(x-g.player_x)<=126 else "?"
        label=field_art.tag(g.font_small,prompt,c)
        pos=label.get_rect(midbottom=(x,y-23))
        for kind, _, item_x in g.quest.items:
            if kind=="pages":
                title=pg.Rect(item_x-55,g._find_safe_floor_y(item_x)-138,110,35)
                if pos.colliderect(title):
                    pos.bottom=title.top-5
        s.blit(label,pos)
    for m in g.minions:
        if getattr(m,"rebel",-1) in (4,5):
            label=g.font_small.render(m.name+(" • FÚRIA" if m.hp<=m.max_hp/2 else ""),True,COLORS[m.rebel],INK)
            s.blit(label,label.get_rect(midbottom=(m.x,m.y-62)))
    for start,x,y,c,label in g.hit_stars:
        t=(g.run_elapsed_seconds-start)/.46
        if not 0<=t<1:
            continue
        for j in range(8):
            a=j*math.pi/4+.2
            def point(r):
                return round(x+r*math.cos(a)),round(y+r*math.sin(a))
            pg.draw.line(s,c,point(13+t*47),point(24+t*40+(14 if label else 0)),4)
        if label:
            img=g.font_small.render(label,True,c,INK)
            s.blit(img,img.get_rect(center=(x,y-44-t*45)))
