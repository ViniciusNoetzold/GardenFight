"""Capítulo paralelo. O Pomar tem seu próprio ponto de retorno no mapa."""
from functools import lru_cache
import math
import random
import pygame as pg
import orchard_art as art
from pixel_art import draw_pixel_button, draw_text_outlined, COL_GOLD, COL_CREAM, COL_CYAN
from meta_progression import save_meta_progress
from ground_enemies import HazardZone
from bosses import _make_white_flash

TITLES = ("O Varal de Luzes", "Água ao Contrário", "A Estufa das Seis")
MISSIONS = ("Acenda os lampiões", "Abra as comportas em ordem", "Solte as travas do relógio")
GATES = ((340,1410,820), (1550,470,1110), (440,1480))
SCENES = ("orchard_intro","orchard_water","orchard_glass")
SIDE = ("orchard_loft","orchard_tunnel")
NAMES = ("Maçã Saltadora","Mariposa do Canal","Vigia de Corda")
BUTTON = pg.Rect(478,624,174,52)
BACK = pg.Rect(66,606,180,48)
RESUME = pg.Rect(863,606,350,48)
KEY = pg.Rect(293,606,520,48)
CARDS = [pg.Rect(65+i*390,166,370,347) for i in range(3)]


def phase(g):
    return (g.campaign_wave-1)//2


def page(menu,g):
    s=g.screen
    s.fill((18,15,32))
    mouse=g.get_virtual_mouse()
    def title(value,font,x,y,color=COL_CREAM):
        draw_text_outlined(s,value,font,color,(x,y),center=True,offset=1)
    title("O POMAR ESQUECIDO",g.font_title,640,67,COL_GOLD)
    title("ARQUIVO K-7    /    18 DE JULHO DE 1983    •    CAPÍTULO OPCIONAL",g.font_hud,640,121)
    for i,r in enumerate(CARDS):
        opened=i==0 or str(i) in menu.data.get("orchard_starts",{})
        active=opened and (r.collidepoint(mouse) or menu.orchard==i)
        ink=COL_GOLD if active else (101,81,105)
        pg.draw.rect(s,(44,31,53),r)
        pg.draw.rect(s,ink,r,4)
        scene=pg.transform.scale(art.background(i),(352,198))
        if not opened:
            scene.fill((115,103,133),special_flags=pg.BLEND_RGB_MULT)
        s.blit(scene,(r.x+9,r.y+9))
        x=r.centerx
        title(f"{i+1}   {TITLES[i]}",g.font_h2,x,405,ink if active else COL_CREAM)
        title(MISSIONS[i] if opened else "Conclua a fase anterior",g.font_body,x,447)
        tag=("Fita recuperada" if g.meta["orchard_tapes"] & (1<<i) else "Passagem oculta") if i<2 else ("Chave recuperada" if g.meta["orchard_clear"] else "Sentinela do Pomar")
        title(tag,g.font_small,x,484,COL_CYAN)
    guide = "Setas e A para jogar    •    Y continua    •    X equipa a chave    •    B volta" if g.gamepad.using_gamepad else "Escolha uma fase com 1, 2 ou 3.    •    C continua do último ponto salvo no Pomar."
    title(guide,g.font_body,640,557)
    saved=menu.data.get("orchard")
    can_resume=bool(saved and not saved.get("complete"))
    if can_resume:
        from story_menu import checkpoint_label
        resume = "Continuar • "+checkpoint_label(saved).split(" • ",1)[-1]+" [C]"
    else:
        resume = "Continuar no Pomar [C]"
    equipped=g.meta.get("equipped_relic")=="brass_key"
    for box,label,enabled in [(BACK,"Voltar [Esc]",True),(KEY,("Guardar" if equipped else "Equipar")+" Chave de Latão [E]" if g.meta["orchard_clear"] else "Vença a Sentinela para obter a Chave de Latão",g.meta["orchard_clear"]),
                               (RESUME,resume,can_resume)]:
        draw_pixel_button(s,box,label,g.font_body,hovered=box.collidepoint(mouse),disabled=not enabled,style="green" if box==RESUME else "wood")
    if g.meta["orchard_clear"]:
        title("Chave de Latão   •   Abrir um baú concede escudo e 25 de carga da Ultimate. Equipe antes de iniciar uma partida.",g.font_small,640,683,COL_CYAN)


def menu_event(menu,g,e):
    click=g.to_virtual_pos(e.pos) if e.type==pg.MOUSEBUTTONDOWN and e.button==1 else (-1,-1)
    k=e.key if e.type==pg.KEYDOWN else None
    if k==pg.K_ESCAPE or BACK.collidepoint(click):
        menu.orchard=None
        return
    if k in (pg.K_LEFT,pg.K_RIGHT):
        menu.orchard=(menu.orchard+(1 if k==pg.K_RIGHT else -1))%3
    if k in (pg.K_e,pg.K_r) or KEY.collidepoint(click):
        if g.meta["orchard_clear"]:
            eq=g.meta["equipped_relic"]
            g.meta["equipped_relic"]="none" if eq=="brass_key" else "brass_key"
            g.meta=save_meta_progress(g.meta)
            g.sfx.play("draft")
        return
    saved=menu.data.get("orchard")
    if k in (pg.K_c,pg.K_TAB) or RESUME.collidepoint(click):
        if saved and not saved.get("complete"):
            g.continue_saved_game(saved)
        return
    for i,r in enumerate(CARDS):
        if r.collidepoint(click) or k==pg.K_1+i or (k in (pg.K_RETURN,pg.K_SPACE) and menu.orchard==i):
            if i==0:
                g.start_challenge("orchard",replay=bool(saved))
            elif str(i) in menu.data.get("orchard_starts",{}):
                g.continue_saved_game(dict(menu.data["orchard_starts"][str(i)],replay=bool(saved)))


def begin_wave(g):
    q=g.quest
    q.nodes=0
    q.orchard_blocked=bool(g.campaign_wave%2)
    q.passage=False
    q.chest_claimed=False
    q.notice_time=0
    q.orchard_timer=4.
    g.attempt=None
    g.event_mgr.reset()
    g.wave_elites_pending=0
    g.stage_banner_title=TITLES[phase(g)].upper()
    g.stage_banner_sub=MISSIONS[phase(g)] if g.campaign_wave%2 else "Encontre o fio dourado antes de derrotar a última praga"
    g.stage_banner_timer=2.6


def spawn(g,enemy_class):
    n=phase(g)
    species=(g.wave_total_spawns-g.wave_pending_spawns)%(n+1)
    sprite=art.critter(species)
    hp=round((24+g.campaign_wave*5+species*5)*g.plague_summary.get("enemy_hp_mult",1)*(1.25 if g.active_relic_id=="dark_scarecrow" else 1))
    m=enemy_class(0,sprite,_make_white_flash(sprite),random.randint(165,1755),108,hp,145+12*n,2.55-.14*n,
                  archetype=("diver","zigzag","tank")[species],name=NAMES[species],score_value=65+species*20,xp_gems=3)
    m.species=("apple","silk","clockwork")[species]
    m.orchard_kind=species
    g.minions.append(m)


def shoot(g,m,projectile):
    i=m.orchard_kind
    for dx in ((0,),(-1,1),(-2,0,2))[i]:
        aim=max(-3,min(3,(g.player_x-m.x)/165))
        g.projectiles.append(projectile("pip",seed(i),m.x,m.y+25,4.3,vx=aim+dx,
                                       sway_amp=36 if i==1 else 0,sway_speed=4,bounces=int(i==2),gravity=.012))


@lru_cache(None)
def seed(i):
    s=pg.Surface((28,32),pg.SRCALPHA)
    for r,c in [(13,art.INK),(10,(art.PEACH,art.MINT,art.GOLD)[i]),(5,art.LIGHT)]:
        pg.draw.circle(s,c,(14,17),r)
    return s


def update(g,dt):
    q=g.quest
    if q.fight:
        return
    n=phase(g)
    q.orchard_timer-=dt
    if q.orchard_timer<=0 and (g.minions or g.wave_pending_spawns):
        q.orchard_timer=(6,5,4.5)[n]
        x=g.player_x
        if n==0:
            g._spawn_collectible()
            q.say("Vento na copa  •  caiu um presente!",1.7)
        else:
            q.say("O canal vai transbordar!" if n==1 else "Raízes sob o vidro!",1.3)
            for a in ([x] if n==1 else [x,1920-x] if abs(x-960)>155 else [x]):
                g.hazard_zones.append(HazardZone("arcane_pillar" if n==1 else "root_spike",a,g._find_safe_floor_y(a),
                                                width=145 if n==1 else 214,height=960 if n==1 else 120,duration=1.55,telegraph=1.05))
    if g.campaign_wave%2:
        if q.nodes<len(GATES[n]):
            x=GATES[n][q.nodes]
            if abs(g.player_x-x)<78 and abs(g.player_y-g._find_safe_floor_y(x))<139:
                q.nodes+=1
                q.orchard_blocked=q.nodes<len(GATES[n])
                g.sfx.play("golden")
                g.add_super_charge(10)
                g.spawn_burst(x,g.player_y-60,[COL_GOLD,COL_CYAN],count=18)
                if not q.orchard_blocked:
                    g.has_shield=True
                    q.say("Circuito completo  •  Escudo ativado",2)
    elif not q.passage:
        x=(125,1795)[n]
        if abs(g.player_x-x)<88 and abs(g.player_y-g._find_safe_floor_y(x))<152:
            q.passage=True
            g.meta["orchard_tapes"] |= 1<<n
            g.meta=save_meta_progress(g.meta)
            g.lives=min(g.max_lives,g.lives+1)
            g.super_charge=g.super_max
            g.sfx.play("jackpot")
            g._scene(SIDE[n])


def draw(g,s):
    q=g.quest
    if q.fight:
        return
    n=phase(g)
    t=q.time if g.settings.get("animations_enabled",True) else 0
    if not g.campaign_wave%2:
        if q.passage:
            return
        x=(125,1795)[n]
        y=int(g._find_safe_floor_y(x))-10
        for i in range(31):
            a=x+(1 if n==0 else -1)*i*14
            b=int(g._find_safe_floor_y(a))-28+int(9*math.sin(i*.6+t*3))
            s.fill(art.GOLD,(a,b,7,5))
        pg.draw.rect(s,art.INK,(x-41,y-113,82,113),border_radius=25)
        pg.draw.rect(s,art.GOLD,(x-41,y-113,82,113),5,border_radius=25)
        draw_text_outlined(s,"?",g.font_title,COL_GOLD,(x,y-55),center=True)
        return
    for i,x in enumerate(GATES[n]):
        y=int(g._find_safe_floor_y(x))-66
        c=art.MINT if i<q.nodes else art.GOLD if i==q.nodes else "#877b91"
        s.fill(art.INK,(x-7,y,14,66))
        pg.draw.circle(s,art.INK,(x,y),38)
        pg.draw.circle(s,c,(x,y),32,6)
        if n:
            for j in range(6):
                a=j*math.pi/3+t*(i<q.nodes)
                pg.draw.line(s,c,(x,y),(x+int(29*math.cos(a)),y+int(29*math.sin(a))),4)
        else:
            s.fill(c,(x-13,y-18,26,36))
            s.fill(art.LIGHT,(x-7,y-12,14,24))
        if i==q.nodes:
            b=y-68+round(6*math.sin(t*5))
            pg.draw.polygon(s,art.GOLD,[(x-18,b),(x+18,b),(x,b+18)])
            draw_text_outlined(s,"TOQUE",g.font_hud,COL_GOLD,(x,b-19),center=True)


def objective(g):
    n=phase(g)
    if g.quest.fight:
        return None
    if g.campaign_wave%2:
        if not g.quest.orchard_blocked:
            return "Circuito completo   •   Derrote as pragas"
        return f"{MISSIONS[n]}   {g.quest.nodes}/{len(GATES[n])}   •   Siga a seta"
    if g.quest.passage:
        return "Fita recuperada   •   Derrote as pragas"
    return "Um fio dourado some à "+("esquerda..." if n==0 else "direita...")


def boss_fire(g,projectile):
    step=g.boss_pattern_step
    g.boss_pattern_step+=1
    rage=g._is_boss_enraged()
    if step%3==2:
        for x in (g.player_x,1920-g.player_x) if rage else (g.player_x,):
            g.hazard_zones.append(HazardZone("root_spike",x,g._find_safe_floor_y(x),width=240,height=115,duration=1.5,telegraph=.96))
    else:
        # Duas metades do mostrador. O intervalo sem sementes gira a cada disparo.
        gap=(step*3)%7-3
        for i in range(-4,5):
            if abs(i-gap)<(1 if rage else 2):
                continue
            g.projectiles.append(projectile("pip",seed(2),g.boss_x,g.boss_y+60,4.6 if rage else 3.8,
                                            vx=i*1.16,gravity=.012,warning_time=.28))
