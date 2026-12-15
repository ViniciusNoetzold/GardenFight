"""Comportamento e animação das pragas da horta, em coordenadas do mundo."""
import math
import pygame

GUARD = (116, 219, 255)
BLOOM = (144, 248, 121)
INK = (46, 22, 40)
DANGER = (255, 97, 70)
COLORS = ((233,159,54),(117,211,94),(255,166,85),(255,91,48),(98,221,195),(193,143,246))
RADIUS = 238
GROW_TIME = 1.6
MODS = ("veloz","blindado","divisor","guardião","florido","eco","sismico")

# Centro dos olhos, distância entre eles e tamanho na arte original.
EYES = {
    "sprout_carrot": (4,2,14,4), "winged_aphid": (0,3,18,4), "radish_tank": (0,-6,18,5),
    "spore_floret": (0,-4,30,6), "leaf_moth": (0,0,17,4), "cauliflower_tank": (0,-4,24,5),
    "weeping_onion": (0,2,30,5), "sunset_wasp": (0,2,24,4), "noble_garlic": (3,0,24,6),
    "ember_pepper": (0,-3,24,5), "malagueta_dart": (0,-3,17,4), "volcano_mortar": (0,0,24,6),
    "stone_spud": (0,-5,32,6), "root_beetle": (0,-3,24,5), "armored_cassava": (0,-6,24,5),
    "specter_eggplant": (4,5,30,5), "garden_bat": (0,-3,18,4), "royal_guard": (0,-6,18,4),
    "acid_slug": (12,-9,10,3), "hopper": (13,-5,10,3), "boom_ant": (12,0,9,3),
    "pill_bug": (-4,-3,10,3), "healer_bee": (0,-2,10,3), "armored_beetle": (0,1,12,4),
}


def drift(m, player_x):
    """Velocidade lateral durante o voo normal. Mantém o sentido real da armadura."""
    wave = math.sin(m.phase*.55)
    side = 1 if m.vx>0 else -1
    dx = player_x-m.x
    if m.kind_idx==0:  # Breve parada para mirar, fácil de ler no tutorial.
        return m.vx*(.22 if m.fire_timer<.42 else 1)
    if m.kind_idx==1:  # Mariposas e esporos oscilam em rajadas.
        return m.vx*(.92+.64*wave)
    if m.kind_idx==2:  # Os atiradores procuram o flanco aberto.
        return m.vx*(1.42 if abs(dx)<270 and dx*side<0 else .9)
    if m.kind_idx==3:  # Arrancada após disparar.
        return m.vx*(1.65 if m.after_shot>0 else .84)
    if m.kind_idx==4:  # As sentinelas se firmam antes de disparar.
        return 0 if m.fire_timer<=.5 else m.vx
    return m.vx*(1.45 if dx*side>0 else .68)


def linked(guard, ally):
    return (guard.elite_mod=="guardião" and guard.hp>0 and not ally.is_elite
            and ally.elite_mod!="blindado" and not hasattr(ally,"piece")
            and (guard.x-ally.x)**2+(guard.y-ally.y)**2 <= RADIUS**2)


def protected(m, group):
    return any(linked(guard,m) for guard in group)


def grow(m,dt):
    if m.elite_mod!="florido" or m.bloom_used or m.hp<=0:
        return False
    if m.bloom_left is None:
        if m.hp*2>m.max_hp:
            return False
        m.bloom_left=GROW_TIME
    m.bloom_left=max(0,m.bloom_left-dt)
    if m.bloom_left>0:
        return False
    m.bloom_used=True
    m.hp=min(m.max_hp,m.hp+max(1,m.max_hp//4))
    return True


def face(m,sprite,defeated=False):
    if m.species not in EYES:
        return sprite
    dx,dy,gap,r = EYES[m.species]
    img=sprite.copy()
    scale=1.32 if m.is_elite else .85 if m.elite_split_child else 1
    for d in (-1,1):
        x=img.get_width()//2+round((dx+d*gap/2)*scale)
        y=img.get_height()//2+round(dy*scale)
        for color,w in (((255,232,175),5),(INK,3)):
            for sign in (-1,1):
                start=(x-r,y+sign*r)
                end=(x+r,y-sign*r) if defeated else (x+d*r,y)
                if not defeated:
                    start=(x-d*r,y+sign*r)
                pygame.draw.line(img,color,start,end,w)
    return img


# Segundo quadro desenhado na grade de 12 colunas dos sprites de bosses.py.
WINGS = {
    "winged_aphid": (
        "............","............","...OOOOOO...","..OGGGGGGO..",
        ".OGWOGGOWGO.","OOWGGGGGGWOO","OWWOOMMOOWWO",".OO.OOOO.OO."),
    "sunset_wasp": (
        "............","............","..OOOOOOOO..",".OPPPYYPPPO.",
        "OOROYOOYOROO","OYYYYPPYYYYO","OWWRRRRRRWWO",".OO.O..O.OO."),
    "leaf_moth": (
        "............","............","....OOOO....","..OOOYYOOO..",
        ".OLLOOOOLLO.","OGLGGGGGGLGO","OGGOOOOOOGGO",".OO......OO."),
    "garden_bat": (
        "............","....OOOO....","..OOYOOYOO..",".OPPPPPPPPO.",
        "OPPOMMMMPPOO","OOO......OOO"),
}


def wings(m):
    if m.species not in WINGS:
        return None
    from pixel_art import _render_pixel_grid, COL_OUTLINE, COL_GOLD, COL_RED
    palette = {"O":COL_OUTLINE,"Y":COL_GOLD,"R":COL_RED,"W":(224,248,255),
               "G":(106,204,68),"M":(32,82,26),"P":(162,64,178)}
    if m.species=="leaf_moth":
        palette.update(G=(56,152,62),L=(144,228,92))
    elif m.species=="garden_bat":
        palette.update(P=(118,46,162),M=(244,228,255))
    return pygame.transform.scale(_render_pixel_grid(WINGS[m.species],palette,1),m.sprite.get_size())


def pose(m,sprite):
    if not m.species:
        return sprite
    if m.wing_frame is not None and sprite is m.sprite and int(m.phase*2)%2:
        sprite=m.wing_frame
    if m.hurt>0:
        sprite=face(m,sprite)
    if m.age<.34:
        u=m.age/.34
        scale=.65+.35*u+.23*math.sin(math.pi*u)
        return pygame.transform.scale_by(sprite,scale)
    if m.hurt>0:
        return pygame.transform.rotate(sprite,round(math.sin(math.pi*m.hurt/.19)*9))
    if m.diving:
        return pygame.transform.rotate(sprite, -23 if m.dive_vx>0 else 23)
    if m.telegraph_timer>0 or m.lunge_telegraph>0:
        return pygame.transform.scale_by(sprite,(1.13,.83))
    if m.archetype=="pill_bug":
        return sprite
    bob=math.sin(m.phase)
    if m.is_ground_melee():
        return pygame.transform.scale_by(sprite,(1+.06*bob,1-.09*bob))
    if m.archetype=="tank":
        return pygame.transform.scale_by(sprite,(1.08,.91)) if m.after_shot>.24 else sprite
    return pygame.transform.rotate(sprite,round(bob*6))


def defeated(g,m):
    if m.species and g.settings.get("animations_enabled",True):
        g.fallen.append((face(m,m.sprite,True),m.x,m.y,m.kind_idx,1 if m.vx>0 else -1,0.))
        del g.fallen[:-20]


def update_fallen(g,dt):
    g.fallen=[(img,x,y,k,d,t+dt) for img,x,y,k,d,t in g.fallen if t+dt<.42]


def draw_fallen(g,s):
    for img,x,y,k,d,t in g.fallen:
        u=t/.42
        frame=pygame.transform.rotozoom(img,-d*u*98,1-.82*u*u)
        frame.set_alpha(round(255*(1-u*u)))
        pos=(round(x+d*u*58),round(y-210*u+280*u*u))
        s.blit(frame,frame.get_rect(center=pos))
        if g.settings.get("particles_enabled",True):
            for i in range(5):
                a=math.tau*i/5
                px=round(x+math.cos(a)*85*u)
                py=round(y+math.sin(a)*76*u+40*u*u)
                pygame.draw.rect(s,COLORS[k],(px,py,int(11*(1-u)),int(7*(1-u))))


def signals(g,s,m,rect,animated):
    x,y=rect.center
    if m.age<.34 and animated and m.species:
        r=round(18+60*m.age/.34)
        for i in range(4):
            a=i*math.pi/2+m.age*4
            pygame.draw.arc(s,COLORS[m.kind_idx],(x-r,y-r,r*2,r*2),a,a+.9,4)
    if m.archetype=="boom_ant" and m.lunge_telegraph>0:
        pygame.draw.circle(s,INK,(x,y),125,5)
        pygame.draw.circle(s,DANGER,(x,y),125,3)
    if m.elite_mod=="guardião":
        for a in g.minions:
            if linked(m,a):
                pygame.draw.line(s,GUARD,(x,y),(int(a.x),int(a.y)),2)
    elif m.bloom_left and not m.bloom_used:
        r=max(rect.size)//2+12
        pygame.draw.arc(s,BLOOM,(x-r,y-r,2*r,2*r),0,math.tau*(1-m.bloom_left/GROW_TIME),6)
        pygame.draw.rect(s,BLOOM,(x+r-8,y-3,17,7))
        pygame.draw.rect(s,BLOOM,(x+r-3,y-8,7,17))
    if m.telegraph_timer>0:
        goal=pygame.Vector2(m.dive_target)
        start=pygame.Vector2(x,y)
        vec=goal-start
        n=max(1,int(vec.length()/29))
        for j in range(n):
            a=start+vec*(j/n)
            b=a+vec*(.58/n)
            pygame.draw.line(s,INK,a,b,6)
            pygame.draw.line(s,DANGER,a,b,3)
        pygame.draw.circle(s,INK,goal,22,6)
        pygame.draw.circle(s,DANGER,goal,21,3)
