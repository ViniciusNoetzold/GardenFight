"""Encenação da campanha em coordenadas virtuais de 1280 x 720."""
import math
import pygame

from pixel_art import COL_CREAM, COL_GOLD, COL_OUTLINE, crop_and_scale, draw_text_outlined

DURATION = 2.15
# Título, deslocamento inicial, salto, giro de entrada e giro na derrota.
ROLES = {
    "orchard": ("O último turno", 0, -430, 80, 92, -120),
    "carrot": ("Sargento Karola", 0, 400, 60, -35, -105),
    "broccoli": ("Soberano da Salada", 0, -420, 0, 15, 48),
    "onion": ("Poeta das Mil Camadas", -420, -80, 120, 40, 220),
    "pepper": ("Comandante do Vulcão", 730, 120, 140, -48, -290),
    "potato": ("Gigante Adormecido", 0, 460, 0, 8, 88),
    "eggplant": ("Senhor do Jardim Noturno", 0, -80, 75, -12, -36),
    "trapo": ("Mercador do Santuário", -380, 50, 90, 25, -300),
    "radish": ("Sentinela do Galinheiro", -410, 240, 320, 330, 420),
    "shiitake": ("Conselheiro da Estufa", 0, -340, 45, 65, 65),
    "knight": ("Sir Jacó Moranga", 580, 0, 140, -30, -90),
    "chili": ("Piloto do Tomatanque", -550, 0, 12, 0, 145),
    "yam": ("Mestre das Escavações", 180, 400, 15, -85, -180),
    "countess": ("Dama da Guarda Real", 520, -260, 0, 15, -55),
    "zero": ("O Broto Esquecido", 0, 0, 0, 0, 0),
    "melon": ("Campeão da Grande Feira", -600, 170, 210, 450, 0),
}
BIOMES = ((255,164,49),(138,226,96),(203,157,255),(255,83,45),(208,150,92),(161,97,237))


def caption(s,font,value,color,x,y):
    draw_text_outlined(s,value,font,color,(int(x),int(y)),center=True,offset=2)


def motes(s,kind,color,x,y,r,t,count):
    for i in range(count):
        a = math.tau*i/count+t*.48
        u = (i*.38197+t*.43)%1
        radius = r*(.84+u*.46)
        px,py = round(x+radius*math.cos(a)),round(y+radius*.85*math.sin(a))
        if kind=="zero":
            pygame.draw.rect(s,BIOMES[i%6],(px,py,13,8))
        elif kind=="trapo":
            pygame.draw.ellipse(s,COL_GOLD,(px,py,4+round(7*abs(math.cos(i+t*5))),14))
        elif kind in ("onion","shiitake"):
            pygame.draw.line(s,(156,228,255),(px,py),(px-4,py+10),3)
        elif kind in ("pepper","chili"):
            pygame.draw.polygon(s,(255,100+int(130*u),47),[(px-5,py),(px+5,py),(px+3,py-17)])
        elif kind in ("potato","yam"):
            pygame.draw.rect(s,(176,116,75),(px,py,9,7))
        elif kind in ("eggplant","countess","knight"):
            pygame.draw.polygon(s,color,[(px,py-10),(px+5,py),(px,py+10),(px-5,py)])
        elif kind=="melon":
            pygame.draw.ellipse(s,(35,20,33),(px,py,8,13))
        else:
            pygame.draw.polygon(s,(157,226,83),[(px-7,py+4),(px-3,py-5),(px+8,py-6),(px+4,py+2)])


def entrance(game,s,t):
    cfg = game.current_boss()
    k = cfg["id"]
    title,dx,dy,jump,spin,_ = ROLES[k]
    color = cfg["accent"]
    bright = tuple(min(255,v+48) for v in color[:3])
    p = min(1,t/.64)
    q = (1-p)**3
    fade = min(1,t/.16,max(0,(DURATION-t)/.25))
    wall = pygame.Surface((1280,720),pygame.SRCALPHA)
    wall.fill((15,10,23,170))
    for i in range(18):
        a = i*math.tau/18+t*.1
        pygame.draw.polygon(wall,(*color[:3],48),[(350,353)]+[
            (350+int(1100*math.cos(b)),353+int(1100*math.sin(b))) for b in (a,a+.12)])
    for y in (0,620):
        pygame.draw.rect(wall,(16,12,22),(0,y,1280,100))
    for y in (98,620):
        pygame.draw.line(wall,color,(0,y),(1280,y),4)
    target = s
    s = wall
    location = cfg["map_name"] if game.quest.route else game.boss_configs[game.stage_index]["map_name"]
    header = location.upper() if game.quest.route else f"MUNDO {game.stage_index+1}    /    {location.upper()}"
    caption(s,game.font_h2,header,bright,640,50)
    old = s.get_clip()
    s.set_clip((0,102,1280,518))
    x = 350+round(dx*q)
    y = 356+round(dy*q-jump*math.sin(math.pi*p)+6*math.sin(t*6))
    if k=="zero" and p<1:
        x += int(74*(1-p)*math.sin(70*t))
    if k=="shiitake":
        spin_angle = spin*q+24*math.sin(max(0,t-.6)*math.pi)
    else:
        spin_angle = spin*q
    if k=="melon":
        spin_angle = spin*(1-p)**2
    if k=="carrot" and t>.65:
        spin_angle = -10*max(0,math.sin((t-.65)*5))
    size = 316 if k!="trapo" else 290
    pose = crop_and_scale(cfg["frames"][int(t*4)%len(cfg["frames"])], max(1,int(size*(1-q*.7))))
    if abs(spin_angle)>1:
        pose = pygame.transform.rotate(pose,spin_angle)
    pygame.draw.ellipse(s,(25,17,24),(171,514,370,28))
    motes(s,k,bright,350,356,196,t,18)
    if k in ("eggplant","zero"):
        for side in (-1,1):
            ghost=pose.copy()
            ghost.set_alpha(80)
            s.blit(ghost,ghost.get_rect(center=(x+side*round(145*q+22),y)))
    if getattr(game,"world_attempt",None):
        from harvest_weather import NAMES
        caption(s,game.font_body,NAMES[game.stage_index].upper(),COL_CREAM,900,510)
        for j in range(6):
            a=t*2+j*math.pi/3
            r=185+int(60*q)
            px,py=x+round(r*math.cos(a)),y+round(.8*r*math.sin(a))
            pygame.draw.polygon(s,bright,[(px,py-10),(px+6,py),(px,py+10),(px-6,py)])
    s.blit(pose,pose.get_rect(center=(x,y)))
    if k=="carrot" and .65<t<1.6:
        lift = min(1,(t-.65)*6,(1.6-t)*6)
        glove = [(x-58,y+65),(x-126,y+66-int(lift*56)),(x-61,y+54-int(lift*105))]
        pygame.draw.lines(s,COL_OUTLINE,False,glove,27)
        pygame.draw.lines(s,(255,149,38),False,glove,14)
        pygame.draw.line(s,COL_CREAM,glove[-1],(glove[-1][0]+23,glove[-1][1]+5),11)
    offset = int(760*max(0,1-(t-.12)/.48)**3)
    mid = 901+offset
    points=[(mid-270,248),(mid+430,248),(mid+430,466),(mid-323,466)]
    pygame.draw.polygon(s,(22,16,27),points)
    pygame.draw.lines(s,bright,False,points,4)
    pygame.draw.line(s,bright,points[0],points[-1],8)
    role = {"orchard":"GUARDIÃ DO POMAR","zero":"CANTEIRO ZERO","melon":"SUPERCHEFE","trapo":"CONFRONTO FINAL"}.get(
        k, "MINICHEFE" if game.quest.fight else "CHEFE")
    caption(s,game.font_hud,role,bright,mid,287)
    name = game.font_title.render(cfg["name"],True,COL_CREAM)
    width = min(534,round(name.get_width()*1.45))
    name = pygame.transform.scale(name,(width,round(name.get_height()*width/name.get_width())))
    s.blit(name,name.get_rect(center=(mid,352)))
    caption(s,game.font_h2,title,COL_GOLD,mid,422)
    s.set_clip(old)
    caption(s,game.font_body,"PULAR   [ESPAÇO]",COL_CREAM,1130,664)
    pygame.draw.rect(s,bright,(70,662,int(925*t/DURATION),4))
    wall.set_alpha(int(255*fade))
    target.blit(wall,(0,0))


def passage(game,s):
    idx = game.transition_target_stage
    cfg = game.boss_configs[idx]
    color = cfg["accent"]
    y = 354
    x = 640+int((255-game.transition_alpha)*(.48 if game.transition_phase=="OUT" else -.48))
    for side in (-1,1):
        pygame.draw.line(s,color,(x+side*74,y),(x+side*240,y),3)
        pygame.draw.circle(s,COL_GOLD,(x+side*74,y),5)
    img = game.story_menu.bosses[idx]
    s.blit(img,img.get_rect(center=(x,y)))
    caption(s,game.font_hud,f"MUNDO {idx+1}",COL_GOLD,x,y-86)
    caption(s,game.font_title,cfg["map_name"].upper(),COL_CREAM,x,y+87)
    for i in range(6):
        pygame.draw.circle(s,COL_GOLD if i<=idx else (98,78,70),(x-75+i*30,y+136),7 if i==idx else 4)


# Centro da boca em pixels, relativo ao centro de cada retrato.
MOUTHS = {
    "DEFENSOR":(7,-8), "CENOURA FURIOSA":(6,17), "REI BRÓCOLIS":(1,10),
    "BARÃO CEBOLA":(0,21), "GENERAL PIMENTÃO":(0,16), "TITÃ BATATA":(-2,16),
    "LORDE BERINJELA":(3,22), "SEU TRAPO":(0,-9), "CABO RABANETE":(0,22),
    "DUQUE SHIITAKE":(0,13), "CAVALEIRO ABÓBORA":(5,3), "TENENTE MALAGUETA":(-8,21),
    "CAPATAZ CARÁ":(0,13), "CONDESSA BETERRABA":(0,11), "MELANCIÃO":(0,4),
}


def expression(g,s,box,bob):
    who = g.story_speaker
    t = g.story_elapsed
    line = "".join(g.story_lines)
    if who in MOUTHS and g._visible_letters()<g.story_length and int(t*11)%2:
        dx,dy = MOUTHS[who]
        x,y = box.centerx+dx,box.centery+dy+bob
        w = 4 if who in ("DEFENSOR","CAVALEIRO ABÓBORA") else 8
        h = 6 if "!" in line else 4
        pygame.draw.rect(s,(46,17,29),(x-w,y-h,w*2,h*2))
        pygame.draw.rect(s,(242,97,98),(x-w+2,y+1,w*2-4,h-1))
    if who in MOUTHS and "!" in line and t<.7:
        # Sobrancelhas acompanham a exclamação nos seis retratos principais.
        eyes = {"CENOURA FURIOSA":(6,-3,9), "REI BRÓCOLIS":(2,-13,20),
                "BARÃO CEBOLA":(0,-8,19), "GENERAL PIMENTÃO":(0,-15,16),
                "TITÃ BATATA":(0,-17,20), "LORDE BERINJELA":(4,-5,15)}
        if who in eyes:
            dx,dy,r = eyes[who]
            x,y = box.centerx+dx,box.centery+dy+bob
            for side in (-1,1):
                pygame.draw.line(s,COL_OUTLINE,(x+side*(r+6),y-4),(x+side*(r-6),y+2),4)
    if who=="NARRAÇÃO" or t>1.35:
        return
    mark = next((c for c in ("♥","?","!") if c in line),None)
    if mark:
        x,y = box.right-19,box.y+22+int(4*math.sin(t*8))
        if mark=="♥":
            for a in (-4,4):
                pygame.draw.circle(s,(255,96,117),(x+a,y),5)
            pygame.draw.polygon(s,(255,96,117),[(x-9,y+1),(x+9,y+1),(x,y+11)])
        else:
            caption(s,g.font_h2,mark,COL_GOLD,x,y)
    elif line.startswith(("…","...")):
        for i in range(min(3,int(t*5)+1)):
            pygame.draw.rect(s,COL_CREAM,(box.right-35+i*8,box.y+18,5,5))


def atmosphere(g,s,beat):
    """Detalhes nos limites da arena, atrás dos projéteis e do jogador."""
    stage = g.stage_index
    if g.quest.route=="zero":
        stage = 5
    elif g.quest.route=="melon":
        stage = 0
    color = BIOMES[stage]
    intensity = (1-beat%1)**2
    for n in range(18 if g._is_boss_enraged() or g.quest.split else 9):
        u = (beat*.095+n*.618)%1
        x = (n*421+int(62*math.sin(beat*.39+n)))%g.WORLD_W
        y = 150+int(700*u)
        size = int(3+4*intensity)
        if stage in (0,1):
            pygame.draw.ellipse(s,(146,217,89),(x,y,size*2,size))
        elif stage==2:
            pygame.draw.line(s,(159,211,252),(x,y),(x-size*3,y+9),3)
        elif stage==3:
            pygame.draw.rect(s,(255,180,57),(x,990-y,size,size*2))
        elif stage==4:
            pygame.draw.rect(s,color,(x,880-int(32*intensity)+n%12,size*2,size))
        else:
            pygame.draw.line(s,color,(x-size,y),(x+size,y),2)
            pygame.draw.line(s,color,(x,y-size),(x,y+size),2)


def charged_sprite(frame,accent,beat):
    # A luz pulsa na própria silhueta sem modificar os frames compartilhados.
    sprite = frame.copy()
    gain = .10+.16*(1-beat%1)**3
    sprite.fill(tuple(int(c*gain) for c in accent[:3]),special_flags=pygame.BLEND_RGB_ADD)
    return sprite


def fury(s,cfg,rect,beat,elapsed):
    k = cfg["id"]
    x,y = rect.center
    pulse = (1-beat%1)**3
    r = max(rect.size)//2+12
    color = cfg["accent"]
    if elapsed<.56:
        pygame.draw.circle(s,color,(x,y),int(r+elapsed*168),max(1,int(9-16*elapsed)))
    motes(s,k,color,x,y,r+10*pulse,beat,10)
    if k in ("broccoli","eggplant","countess"):
        top = rect.top-14-int(pulse*6)
        pygame.draw.lines(s,COL_GOLD,False,[(x-22,top-13),(x-12,top),(x,top-19),
                                            (x+12,top),(x+22,top-13)],5)
    elif k in ("carrot","radish","pepper","chili"):
        for side in (-1,1):
            for i in range(3):
                px,py = x+side*(r-4+i*6),y+8-i*13
                pygame.draw.line(s,COL_GOLD,(px,py),(px+side*10,py-10-int(10*pulse)),4)
    elif k in ("yam","potato"):
        for side in (-1,1):
            pygame.draw.lines(s,(255,196,91),False,[(x+side*r,y),(x+side*(r+18),y+12),
                               (x+side*(r+12),y+20),(x+side*(r+int(40*pulse)),y+31)],4)
    elif k=="zero":
        for i in range(6):
            pygame.draw.rect(s,BIOMES[i],(x-r,y-r+int((i/6+beat*.3)%1*r*2),r*2,3))


def surrender(s,cfg,center,p):
    k = cfg["id"]
    x,y = center
    frame = cfg["frames"][0]
    if k in ("carrot","broccoli","onion","pepper","potato","eggplant"):
        pygame.draw.ellipse(s,cfg["accent"],(x-180*p,y+54-30*p,360*p+2,60*p+3),3)
        frame=pygame.transform.rotate(frame,round(22*math.sin(3*math.pi*p)*(1-p)))
    if k=="melon":
        # As fatias já foram recolhidas. Só restam sementes e a faixa.
        motes(s,k,COL_GOLD,x,y,30+160*p,p*3,24)
        pygame.draw.rect(s,COL_GOLD,(x-56,y+int(150*p*p),112,12))
        return
    if k=="zero":
        for i in range(6):
            a=i*math.pi/3+3*p
            r=150*(1-p)
            pygame.draw.circle(s,BIOMES[i],(int(x+r*math.cos(a)),int(y+r*math.sin(a))),6)
        frame=crop_and_scale(frame,int(28+76*(1-p)))
    elif k=="pepper":
        for i in range(8):
            px=x+int((i-3.5)*52*p)
            py=y+int((200+i*9)*p*p-125*math.sin(p*math.pi))
            pygame.draw.rect(s,COL_CREAM,(px,py,16,22))
            pygame.draw.line(s,COL_OUTLINE,(px+3,py+6),(px+13,py+6),2)
    else:
        motes(s,k,cfg["accent"],x,y,40+108*p,p*3,14)
    if k in ("potato","yam","carrot"):
        frame=pygame.transform.scale(frame,(int(frame.get_width()*(1+.35*p)),
                                            max(2,int(frame.get_height()*(1-.8*p)))))
    if k=="eggplant":
        shade=frame.copy()
        shade.set_alpha(int(140*(1-p)))
        for side in (-1,1):
            s.blit(shade,shade.get_rect(center=(x+side*int(190*p),y)))
    dx = {"onion":-220,"chili":240,"knight":-110,"countess":160}.get(k,0)
    leap = 130 if k in ("radish","pepper","knight") else 28
    pose=pygame.transform.rotate(frame,int(ROLES[k][5]*p))
    pose.set_alpha(int(255*min(1,2*(1-p))))
    s.blit(pose,pose.get_rect(center=(x+int(dx*p),y+int(155*p*p-leap*math.sin(p*math.pi)))))
