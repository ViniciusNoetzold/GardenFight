"""Encontros da campanha. Prévia e confirmação usam a mesma oferta."""
import random
from phase_stars import PATHS, secret
from upgrades import UPGRADE_BY_ID

NAMES = (("Fogueira", "Mistério", "Elite"), ("Mercador", "Memória", "Santuário"))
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
                ("Você encontra uma cesta coberta de orvalho.", [("Abrir   +1 vida e escudo","heal")])])
        return "Um rival extra vigia a trilha. O bônus vale nas ondas 3 e 4.", [
            ("Enfrentar   +1 elite e +50% XP","wild")]
    if choice == 0:
        return f"O mercador aceita pontos da partida. Saldo de {g.score} pontos.", [
            ("500 pts   " + item,power if g.score >= 500 else None),
            ("Seguir sem comprar","pass")]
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
    g.trail = effect
    if effect=="harvest":
        g.lives=min(g.max_lives,g.lives+1)
        g.has_shield=True
        g.super_charge=g.super_max
    elif effect=="trial":
        g.wave_elites_pending+=2
    elif effect in ("shield","heal"):
        g.has_shield = True
        if effect == "heal":
            g.lives = min(g.max_lives,g.lives+1)
    elif effect == "wild":
        g.wave_elites_pending += 1
    elif effect == "charge":
        g.super_charge = g.super_max
    elif effect == "gold":
        g.score += 750
    elif effect != "pass":
        g.build.add(effect)
    return True
