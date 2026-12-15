"""Objetivos da campanha. Cada conquista ocupa um bit e só paga uma vez."""
import math
import pygame

from campaign_map import phase_number, PHASES
from meta_progression import grant_instant_spoils, save_meta_progress
from pixel_art import COL_CREAM, COL_GOLD, COL_GREEN_LIGHT, COL_OUTLINE, draw_text_outlined

CLEAR, GOAL, CLEAN = 1, 2, 4
GOALS = (
    ("air",2), ("score",1200), ("super",1),
    ("score",950), ("air",4), ("dodge",1),
    ("super",1), ("dodge",1), ("opening",40),
    ("air",5), ("score",2100), ("super",2),
    ("dodge",2), ("air",6), ("opening",65),
    ("score",2400), ("super",2), ("opening",90),
    ("air",5), ("dodge",2), ("opening",80),
)
LABELS = {"air":"Derrote inimigos enquanto salta", "score":"Ganhe pontos na fase",
          "super":"Use a Ultimate", "dodge":"Atravesse projéteis com o dash",
          "opening":"Cause dano durante a brecha"}
PERKS = ((6,"+8% de carga da Ultimate"), (15,"−6% de recarga do dash"),
         (30,"+8% de XP"), (45,"+6% de velocidade dos disparos"),
         (54,"+5% de velocidade de movimento"))
PATHS = ("Pomar oculto","Estufa antiga","Poço de luar","Fonte termal","Gruta de âmbar","Jardim real")


def index(g):
    world = 6 if g.quest.route=="zero" else g.stage_index
    return world*3 + phase_number(g.campaign_wave)-1


def clear_reward(world):
    return 6 + 2 * world


def mask(g,i):
    return g.meta["phase_stars"].get(str(i),0)


def total(g):
    return sum(value.bit_count() for value in g.meta["phase_stars"].values())


def secret(g,world):
    return sum(mask(g,world*3+j).bit_count() for j in (0,1))>=5


def migrate(g,data):
    # Somente vitórias dedutíveis do mapa antigo, sem inventar resultados opcionais.
    if g.meta["stars_migrated"]:
        return
    n = min(18,max(0,int(data.get("furthest",0))))
    if g.meta["campaign_clear"]:
        n = 18
    last = data.get("last") or {}
    if "stage_index" in last:
        phase = phase_number(last.get("campaign_wave",1))
        done = last.get("campaign_phase")=="EXIT" or (
            str(last.get("after","")).startswith(("post","won")) and last["after"]!="post6")
        n = max(n,min(18,3*last["stage_index"]+phase-1+int(done)))
    zero = data.get("zero") or {}
    z = 3 if g.meta["true_end"] or zero.get("after")=="zero_end" else phase_number(zero.get("campaign_wave",1))-1
    for i in [*range(n),*range(18,18+z)]:
        g.meta["phase_stars"].setdefault(str(i),CLEAR)
    g.meta["stars_migrated"] = True
    if n or z:
        g.meta = save_meta_progress(g.meta)


class Attempt:
    def __init__(self,g,eligible=True):
        self.idx = index(g)
        self.metric,self.target = GOALS[self.idx]
        self.value = 0
        self.clean = eligible
        self.eligible = eligible
        self.finished = False

    def count(self,kind,n=1):
        if self.metric==kind and not self.finished and self.eligible:
            self.value = min(self.target,self.value+n)

    def dump(self):
        return dict(idx=self.idx,value=self.value,clean=self.clean,
                    eligible=self.eligible,finished=self.finished)

    def restore(self,data):
        if data and data.get("idx")==self.idx:
            self.value = max(0,min(self.target,int(data.get("value",0))))
            self.clean = bool(data.get("clean"))
            self.eligible = bool(data.get("eligible"))
            self.finished = bool(data.get("finished"))

    def finish(self,g):
        if self.finished or self.idx!=index(g) or g.quest.route=="melon":
            return
        self.finished = True
        result = CLEAR
        if self.eligible and self.value>=self.target:
            result |= GOAL
        if self.eligible and self.clean:
            result |= CLEAN
        before = mask(g,self.idx)
        new = result & ~before
        bonus = (10 if new & GOAL else 0)+(20 if new & CLEAN else 0)
        if new & CLEAR:
            bonus += clear_reward(self.idx // 3)
        old_total = total(g)
        g.meta["phase_stars"][str(self.idx)] = before | result
        if bonus:
            grant_instant_spoils(g.meta,bonus)
            g.run_bonus_spoils += bonus
        if new:
            g.meta = save_meta_progress(g.meta)
        for count,label in PERKS:
            if old_total<count<=total(g):
                g.ach_toasts.append({"ach":{"name":f"{count} ESTRELAS NA CAMPANHA","desc":label},"timer":6.})
        g.star_result = (self.idx,result,bonus)
        g.sfx.play("jackpot" if result==7 else "level_up")

    def hud(self,g,s):
        if self.finished or not self.eligible:
            return
        complete = self.value>=self.target
        potential = (CLEAN if self.clean else 0) | (GOAL if complete else 0)
        if g.campaign_phase=="WAVES":
            prefix = f"Estrela • {LABELS[self.metric]}   {self.value}/{self.target}"
            width = g.font_small.size(prefix)[0]
            pygame.draw.rect(s,(29,24,36),(16,106,width+87,40),border_radius=5)
            stars(s,48,125,potential,8)
            draw_text_outlined(s,prefix,g.font_small,COL_GREEN_LIGHT if complete else COL_CREAM,
                               (width//2+85,117),center=True,offset=1)
            draw_text_outlined(s,"Sem dano" if self.clean else "Com dano",g.font_small,
                               COL_GOLD if self.clean else (227,184,169),(122,134),center=True,offset=1)
            return
        stars(s,459,695,potential,10)
        draw_text_outlined(s,LABELS[self.metric],g.font_body,COL_GREEN_LIGHT if complete else COL_CREAM,
                           (677,684),center=True,offset=1)
        status = "Sem dano" if self.clean else "Atingido"
        draw_text_outlined(s,f"{self.value}/{self.target}    •    {status}",g.font_small,
                           COL_GOLD if self.clean else (227,184,169),(677,705),center=True,offset=1)


def stars(s,x,y,bits,r=12):
    for j in range(3):
        cx = x+(j-1)*(2*r+5)
        for size,col in ((r+2,COL_OUTLINE),(r,COL_GOLD if bits&(1<<j) else (117,100,85))):
            pts = []
            for k in range(10):
                a = math.pi*k/5
                d = size if k%2==0 else size*.5
                pts.append((cx+round(d*math.sin(a)),y-round(d*math.cos(a))))
            pygame.draw.polygon(s,col,pts)
        if bits&(1<<j):
            pygame.draw.rect(s,(255,247,183),(cx-3,y-3,4,3))


def result_bar(g,s,y):
    if not g.star_result:
        return
    i,bits,bonus = g.star_result
    box = pygame.Rect(365,y-18,550,36)
    pygame.draw.rect(s,(37,23,22),box,border_radius=6)
    pygame.draw.rect(s,COL_GOLD,box,2,border_radius=6)
    stars(s,427,y,bits,11)
    reward = f"+{bonus} espólios" if bonus else f"{mask(g,i).bit_count()}/3 no mapa"
    draw_text_outlined(s,f"Fase {i//3+1}-{i%3+1} concluída   •   {reward}",g.font_body,
                       COL_CREAM,(683,y),center=True,offset=1)


BOOK = pygame.Rect(37,14,264,73)
PREV = pygame.Rect(92,116,66,50)
NEXT = pygame.Rect(1122,116,66,50)
CLOSE = pygame.Rect(935,594,230,52)
ROWS = [pygame.Rect(98,230+100*i,680,88) for i in range(3)]


def ledger(menu,g):
    from pixel_art import draw_wooden_panel,draw_pixel_button
    s = g.screen
    world = menu.page
    mouse = g.get_virtual_mouse()
    score = total(g)
    def txt(value,x,y,color=COL_CREAM,font=None):
        draw_text_outlined(s,value,font or g.font_body,color,(x,y),center=True,offset=1)
    draw_wooden_panel(s,pygame.Rect(60,62,1160,612),bg_alpha=252,border_color=COL_GOLD)
    name = "CANTEIRO ZERO" if world==6 else g.boss_configs[world]["map_name"].upper()
    txt(f"MUNDO {world+1}   /   {name}",640,124,COL_GOLD,g.font_title)
    txt(f"1   Concluir (+{clear_reward(world)})    •    2   Objetivo (+10)    •    3   Sem perder vida (+20)    •    Espólios por estrela nova",640,186)
    pointer = False
    back = "B" if g.gamepad.using_gamepad else "ESC"
    for box,caption in ((PREV,"<"),(NEXT,">"),(CLOSE,f"VOLTAR [{back}]")):
        pointer |= box.collidepoint(mouse)
        draw_pixel_button(s,box,caption,g.font_btn,hovered=box.collidepoint(mouse),style="wood")
    for j,box in enumerate(ROWS):
        i = world*3+j
        unlocked = menu.zero_open(g,j) if world==6 else i<=menu.limit(g)
        hover = unlocked and box.collidepoint(mouse)
        pointer |= hover
        focused = menu.row==j or hover
        pygame.draw.rect(s,(49,55,37) if focused and unlocked else (41,30,34),box,border_radius=6)
        pygame.draw.rect(s,COL_GOLD if focused else (118,83,53),box,2,border_radius=6)
        stars(s,166,box.centery,mask(g,i),13)
        col = COL_CREAM if unlocked else (176,155,140)
        metric,target = GOALS[i]
        txt(f"{world+1}-{j+1}   {PHASES[world][j]}",471,box.y+26,col,g.font_btn)
        txt(f"{LABELS[metric]}   •   {target}",471,box.y+58,
            COL_GREEN_LIGHT if mask(g,i)&GOAL else col)
        txt("JOGAR" if unlocked else "FECHADA",729,box.centery,col,g.font_small)
    txt(f"ESTRELAS   {score}/63",988,254,COL_GOLD,g.font_h2)
    for j,(goal,label) in enumerate(PERKS):
        col = COL_GREEN_LIGHT if score>=goal else (198,182,159)
        txt(f"{goal}   {label}",986,306+j*41,col)
    if world<6:
        found = secret(g,world)
        line = f"Trilha secreta   •   {PATHS[world]}   •   Escolha a opção 4 antes de {world+1}-3" if found else "Trilha secreta   •   Ganhe 5 estrelas nas duas primeiras fases deste mundo."
    else:
        line = "Canteiro Zero   •   Termine a história e encontre as seis páginas do diário."
    txt(line,640,553,COL_GOLD)
    controls = "Direcional para escolher   •   A para jogar" if g.gamepad.using_gamepad else "Setas para escolher   •   Enter para jogar"
    txt(controls+"   •   Cada prêmio vale uma vez por fase",508,620)
    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if pointer else pygame.SYSTEM_CURSOR_ARROW)
