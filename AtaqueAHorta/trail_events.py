"""Encontros da campanha. Prévia e confirmação usam a mesma oferta."""
import random
from phase_stars import PATHS, secret
from upgrades import UPGRADE_BY_ID
import pygame
from pixel_art import COL_CREAM, COL_GOLD, draw_text_outlined

NAMES = (("Fogueira", "Mistério", "Elite", "Posto do Alecrim"),
         ("Mercador", "Memória", "Santuário", "Horta de Tonico"))
ORDERED_STOPS = ((0, 1, 4, 2), (0, 1, 4, 2))
MEMORIES = (
    "Vô Tonico assobiava duas vezes antes de abrir o galinheiro.",
    "No vidro da estufa, o dedo do Vô desenhou uma folha.",
    "Na hora do poente, Vó Zu chamava todo mundo pra mesa.",
    "Tonico guardava sementes até nas cinzas mais quentes.",
    "O Vô dizia que a raiz se lembra de cada gota de chuva.",
    "Sob a lua, o jardim ainda guarda as pegadas de Tonico.",
)


def offer(g, fork, choice):
    uid = next((u for u in ("rapid_fire","magnet","crit_strike","pierce","multishot")
                if g.build.can_pick_base(u)), None)
    item = "+1 " + UPGRADE_BY_ID[uid]["name"] if uid else "Ultimate cheia"
    power = uid or "charge"
    if choice == 4:
        if fork == 1:
            return "Alecrim deixou uma pista para quem cruza a trilha.", [
                ("Anotar a pista   +350 pontos","clue")]
        return "As sementes de Tonico brotaram ao lado do regador.", [
            ("Recolher   +2 sementes","seeds"), ("Encher o regador   +2 de água","water")]
    if fork==2 and choice==3:
        if not secret(g,g.stage_index):
            return "Trilha fechada.", [("Faltam estrelas",None)]
        return PATHS[g.stage_index]+"   •   O Vô deixou um canteiro escondido.", [
            ("Colher   +1 vida, escudo e Ultimate","harvest"),
            ("Desafiar   +2 elites e XP em dobro","trial")]
    if fork == 1:
        if choice == 0:
            return "As brasas ainda estão quentes. O que fazer?", [
                ("Descansar   +1 vida e escudo","heal"), (item,power)]
        if choice == 1:
            return random.Random(g.map_seed + g.stage_index).choice([
                ("Um pote de mel vibra dentro do tronco.", [("Provar   Ultimate cheia","charge")]),
                ("Uma joaninha guarda um botão dourado.", [("Pegar   +750 pontos","gold")]),
                ("Você encontra uma cesta coberta de orvalho.", [("Abrir   +1 vida e escudo","heal")]),
                ("O lampião do Vô Tonico ainda tem uma faísca.", [("Acender   Ultimate cheia","charge")]),
                ("Um espantalho sem chapéu aponta para um saco de grãos.", [("Recolher   +750 pontos","gold")]),
                ("Um vaga-lume revela a alavanca de um velho regador.", [("Abrir a válvula   +2 de água","water")]),
                ("Uma galinha deixou sementes no ninho vazio.", [("Guardar   +2 sementes","seeds")]),
                ("Um bilhete de Vó Zu veio preso a um pano de enxugar louça.", [
                    ("Guardar o bilhete   Escudo","shield"), ("Ler em voz alta   Ultimate cheia","charge")])])
        return "A patrulha de elite deixou uma reserva de sementes.", [
            ("Recolher   +50% XP nesta fase","wild")]
    if choice == 0:
        offers=[("500 pts   " + item,power if g.score >= 500 else None), ("Seguir","pass")]
        from battle_objectives import RULES
        if RULES[g.stage_index][0]=="dash":
            return f"{g.score} pts  •  Guarde o dash para os selos lunares.", offers
        return f"{g.score} pts  •  Contrato opcional: onda sem dash vale baú", offers+[("Sem dash","contract")]
    if choice == 1:
        return MEMORIES[g.stage_index], [("Recordar   Ultimate cheia","charge")]
    return "A raiz pede uma vida em troca de poder. É preciso ter pelo menos duas.", [
        ("Bênção   Escudo","shield"),
        ("−1 vida   " + item,power if g.lives > 1 else None)]


def grant(g, fork, choice, action):
    effect = offer(g,fork,choice)[1][action][1]
    if not effect:
        return False
    if (fork,choice,action) == (2,0,0):
        g.score -= 500
    if (fork,choice,action) == (2,2,1):
        g.lives -= 1
    if effect in ("trial","wild"):
        g.trail = effect
    if effect=="contract":
        g.no_dash_contract=True
    elif effect=="harvest":
        g.lives=min(g.max_lives,g.lives+1)
        g.has_shield=True
        g.super_charge=g.super_max
    elif effect in ("shield","heal"):
        g.has_shield = True
        if effect == "heal":
            g.lives = min(g.max_lives,g.lives+1)
    elif effect == "charge":
        g.super_charge = g.super_max
    elif effect == "gold":
        g.score += 750
    elif effect == "clue":
        g.score += 350
    elif effect == "water":
        g.garden_water += 2
    elif effect == "seeds":
        g.garden_seeds += 2
    elif effect not in ("pass", "trial", "wild"):
        g.build.add(effect)
    return True

BONUSES = (
    ("Garrafa de Vó Zu", "Água +1", "garden_water"),
    ("Saco de Tonico", "Semente +1", "garden_seeds"),
    ("Lampião de vaga-lumes", "Carga +20", None),
)


def site_name(g, site):
    fork, choice = site
    if choice == 3:
        return PATHS[g.stage_index]
    return NAMES[fork-1][3 if choice == 4 else choice]


def draw_site(g, surface, x, kind):
    y = g.GROUND_Y
    ink = (39,25,32)
    wood = (124,80,51)
    fire = (250,110,44)
    green = (116,191,101)
    blue = (118,211,225)
    draw = pygame.draw
    draw.ellipse(surface,(66,43,40),(x-115,y-13,230,24))
    if kind == "fogueira":
        # O braseiro ilumina as pedras e os bancos.
        glow = pygame.Surface((246,184), pygame.SRCALPHA)
        for radius, alpha in ((116,22),(84,27),(51,44)):
            draw.circle(glow,(248,145,49,alpha),(123,115),radius)
        surface.blit(glow,(x-123,y-183))
        for dx in (-104,62):
            draw.rect(surface,ink,(x+dx,y-35,44,35))
            draw.rect(surface,wood,(x+dx+4,y-32,36,10))
        for dx in (-40,-22,-4,14,32):
            draw.ellipse(surface,(143,124,107),(x+dx,y-16,22,14))
        t = g.anim_t if g.settings.get("animations_enabled",True) else 0
        tip = int(t*9)%3*5
        draw.polygon(surface,fire,[(x-31,y-14),(x-30,y-42),(x-15,y-28),
                                   (x+tip,y-83),(x+18,y-46),(x+30,y-58),(x+36,y-15)])
        draw.polygon(surface,COL_GOLD,[(x-19,y-16),(x-8,y-43),(x+5,y-29),
                                       (x+11,y-53),(x+24,y-18)])
    elif kind == "mercador":
        for dx in (-92,84):
            draw.rect(surface,wood,(x+dx,y-128,10,128))
        draw.rect(surface,ink,(x-109,y-137,218,39))
        for i in range(6):
            draw.rect(surface,fire if i%2 else COL_CREAM,(x-104+i*35,y-133,35,32))
        draw.rect(surface,ink,(x-91,y-54,182,54))
        draw.rect(surface,wood,(x-85,y-49,170,8))
        for dx in (-56,0,55):
            draw.rect(surface,COL_GOLD,(x+dx-12,y-68,24,17),2)
    elif kind == "posto do alecrim":
        for dx in (-86,72):
            draw.rect(surface,wood,(x+dx,y-102,14,102))
        draw.rect(surface,ink,(x-100,y-117,200,49),border_radius=3)
        draw.rect(surface,wood,(x-95,y-112,190,39),2)
        draw.circle(surface,COL_CREAM,(x-8,y-95),11,4)
        draw.line(surface,COL_GOLD,(x+1,y-86),(x+22,y-72),6)
        draw.rect(surface,blue,(x-19,y-103,5,5))
    elif kind == "horta de tonico":
        draw.rect(surface,ink,(x-96,y-37,192,36))
        draw.rect(surface,wood,(x-91,y-32,182,19))
        for dx in (-62,-19,23,65):
            draw.rect(surface,green,(x+dx,y-65,6,35))
            draw.ellipse(surface,green,(x+dx-14,y-58,18,9))
            draw.ellipse(surface,(174,211,99),(x+dx+4,y-66,16,9))
        draw.rect(surface,blue,(x+110,y-34,34,32))
        draw.line(surface,blue,(x+139,y-23),(x+156,y-38),7)
    elif kind in ("memória","santuário"):
        draw.rect(surface,ink,(x-63,y-19,126,19))
        draw.rect(surface,(108,92,115),(x-47,y-93,94,78))
        draw.polygon(surface,blue if kind=="memória" else green,
                     [(x,y-115),(x+31,y-80),(x,y-47),(x-31,y-80)])
        draw.line(surface,COL_CREAM,(x-11,y-77),(x+12,y-77),3)
        draw.line(surface,COL_CREAM,(x,y-91),(x,y-64),3)
    elif kind == "travessia":
        for dx in range(-126,127,25):
            draw.rect(surface,wood,(x+dx,y-33,8,32))
        for height in (15,31):
            draw.line(surface,ink,(x-130,y-height),(x+133,y-height),5)
            draw.line(surface,COL_GOLD,(x-130,y-height-2),(x+133,y-height-2),2)
    elif kind == "portão":
        draw.lines(surface,ink,False,[(x-72,y),(x-72,y-103),(x,y-151),
                                    (x+72,y-103),(x+72,y)],13)
        draw.lines(surface,wood,False,[(x-72,y),(x-72,y-103),(x,y-151),
                                     (x+72,y-103),(x+72,y)],6)
        draw.polygon(surface,fire,[(x-26,y-125),(x+27,y-125),(x+27,y-60),(x,y-71),(x-26,y-60)])
    elif kind == "elite":
        draw.rect(surface,wood,(x-3,y-109,6,109))
        draw.polygon(surface,(172,58,83),[(x+3,y-104),(x+71,y-104),
                                         (x+52,y-80),(x+71,y-55),(x+3,y-55)])
        for dx in (-75,58):
            draw.rect(surface,ink,(x+dx,y-54,28,54))
            draw.rect(surface,wood,(x+dx+4,y-49,20,10))
    else:
        draw.rect(surface,ink,(x-40,y-47,80,47))
        draw.rect(surface,wood,(x-36,y-43,72,37))
        draw.rect(surface,COL_GOLD,(x-8,y-35,16,18),3)
        for dx in (-57,53):
            draw.rect(surface,green,(x+dx,y-22,5,22))
            draw.circle(surface,green,(x+dx+3,y-24),9)
    label = kind.upper()
    draw_text_outlined(surface,label,g.font_hud,COL_CREAM,(x,y-158),center=True)
