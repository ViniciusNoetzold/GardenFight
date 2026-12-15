"""Cartas e inventário de Relíquias da Horta."""
from copy import deepcopy
from functools import lru_cache
import math
import random
import pygame
from field_notes import NOTES
from upgrades import ALL_CARDS_BY_ID as CARDS, RARITY_STYLES, RECIPE_BY_PART
from replay_systems import RELIC_BY_ID

INK, PANEL, GOLD = (15,13,30), (33,29,49), (255,205,102)
PAPER, MINT, FADE = (255,241,208), (131,240,190), (196,183,208)
BOOK = pygame.Rect(1004, 612, 242, 42)
CLOSE = pygame.Rect(1002, 55, 186, 40)
TABS = [pygame.Rect(92 + i*232, 119, 218, 42) for i in range(2)]


def text(s, f, value, x, y, color=PAPER, width=1000, left=False):
    img = f.render(value, True, color)
    if img.get_width() > width:
        img = pygame.transform.smoothscale(img, (width, img.get_height()))
    s.blit(img, img.get_rect(midleft=(x, y)) if left else img.get_rect(center=(x, y)))


def wrap(f, value, width):
    lines = []
    for word in value.split():
        if not lines or f.size(lines[-1] + " " + word)[0] > width:
            lines.append(word)
        else:
            lines[-1] += " " + word
    return lines


def paragraph(s, f, value, x, y, width, color, step=21):
    for i, line in enumerate(wrap(f, value, width)):
        text(s, f, line, x, y+i*step, color, width)


def frame(s, box, color, fill=PANEL):
    pygame.draw.rect(s, INK, box.move(0, 5))
    pygame.draw.rect(s, fill, box)
    pygame.draw.rect(s, color, box, 2)
    for x in (box.left, box.right-6):
        for y in (box.top, box.bottom-6):
            pygame.draw.rect(s, INK, (x,y,6,6))
            pygame.draw.rect(s, color, (x+1,y+1,4,4))


def button(s, box, f, label, hot):
    frame(s, box, GOLD if hot else (111,97,134), (91,59,56) if hot else PANEL)
    text(s, f, label, *box.center, GOLD if hot else PAPER, box.w-14)


@lru_cache(maxsize=64)
def landscape(uid, color):
    # Desenho em baixa resolução e gerador próprio para não alterar os sorteios.
    sky = pygame.Surface((116, 46))
    rng = random.Random(uid)
    def tint(k):
        return tuple(int(a+(b-a)*k) for a,b in zip(INK,color))
    for y in range(46):
        sky.fill(tint(.12+.48*(y//5)/9), (0,y,116,1))
    for r in (21,17,13):
        pygame.draw.circle(sky,tint(.66-r*.014),(58,23),r)
    for _ in range(40):
        sky.set_at((rng.randrange(116),rng.randrange(32)),tint(rng.uniform(.4,1)))
    for layer in range(3):
        shade = tint(.29-.12*layer)
        phase = rng.random()*6
        for x in range(116):
            y = round(30+layer*5+4*math.sin(phase+x*.1)-abs(58-x)*.09)
            sky.fill(shade,(x,y,1,46-y))
    # A mesma fazenda vista do pomar, da varanda e do lago.
    scene = {"firefly":0, "thread":1, "chime":2, "dew":3,
             "evo_beacon":0, "evo_rain":3}.get(uid, rng.randrange(4))
    if scene == 0:
        sky.fill(INK,(11,25,19,14))
        sky.fill(INK,(24,16,3,8))
        pygame.draw.polygon(sky, INK, [(7,26),(20,15),(33,26)])
        for x in (13,24):
            sky.fill(GOLD,(x,27,4,5))
            sky.fill(INK,(x+2,27,1,5))
        sky.fill(tint(.55),(19,28,3,9))
        for x in (81,89,97,105,113):
            sky.fill(INK,(x,30,2,10))
        sky.fill(INK,(80,33,36,2))
    elif scene == 1:
        for x,y in [(6,5),(109,4)]:
            sky.fill(INK,(x,y,2,38))
        for x in range(116):
            y = int(4+8*math.sin(math.pi*x/116))
            sky.set_at((x,y),INK)
            if x%12==8:
                sky.fill(INK,(x,y,1,3))
                sky.fill(GOLD,(x-1,y+3,3,3))
                sky.set_at((x,y+4),PAPER)
        for x in (17,93,102):
            sky.fill(INK,(x,31,2,8))
            pygame.draw.circle(sky,tint(.16),(x,28),6)
    elif scene == 2:
        for x,y in [(8,23),(22,19),(92,23),(109,18)]:
            sky.fill(INK,(x-1,y,3,22))
            for dx,dy,r in [(-4,1,5),(4,1,5),(0,-3,6)]:
                pygame.draw.circle(sky,tint(.11),(x+dx,y+dy),r)
            for dx,dy in [(-4,1),(1,-4),(5,2)]:
                sky.fill(GOLD,(x+dx,y+dy,2,2))
    else:
        pygame.draw.circle(sky,PAPER,(89,10),7)
        pygame.draw.circle(sky,tint(.19),(86,8),6)
        sky.fill(tint(.32),(0,34,116,10))
        for _ in range(25):
            sky.fill(tint(.74),(rng.randrange(112),rng.randrange(35,44),rng.randrange(2,9),1))
    for x in (3,9,33,82,102,113):
        h = rng.randrange(5,16)
        sky.fill(INK,(x,42-h,1,h))
        for y in range(40,43-h,-3):
            d = rng.choice((-1,1))
            pygame.draw.line(sky,INK,(x,y),(x+4*d,y-3),2)
        pygame.draw.circle(sky,tint(.86),(x,41-h),2)
        sky.set_at((x,41-h),PAPER)
    for x in range(116):
        sky.fill(INK,(x,rng.randint(42,45),1,5))
    return pygame.transform.scale(sky,(348,138))


def illustration(s, uid, center, icon, t):
    color = RARITY_STYLES[CARDS[uid]["rarity"]]["color"]
    bg = landscape(uid,color)
    s.blit(bg,bg.get_rect(center=center))
    cx,cy = center
    for i in range(9):
        x = cx + (-1 if i%2 else 1)*(57+i*11)
        y = cy + int(math.sin(i*42+t*1.8)*31)-15
        pygame.draw.rect(s, PAPER if i%3==0 else color,(x-1,y-1,3,3))
        if math.sin(t*3+i*6.7)>.45:
            pygame.draw.line(s,color,(x-4,y),(x+4,y))
            pygame.draw.line(s,color,(x,y-5),(x,y+5))
    pygame.draw.ellipse(s,INK,(cx-39,cy+47,78,9))
    art = pygame.transform.scale(icon,(96,96))
    s.blit(art,art.get_rect(center=(cx,cy-4+round(3*math.sin(t*2.6)))))


def stat(uid, b, lives):
    n = b.lv(uid)
    return {
        "multishot": ("Tiros / dano", f"{b.shot_count} / {b.shot_damage}"),
        "homing": ("Força de atração", b.homing_strength),
        "pierce": ("Perfurações", b.pierce_count),
        "bounce_shots": ("Rebotes", b.bounce_count),
        "explosive": ("Raio em px", b.explosive_radius),
        "orbitals": ("Escudos / dano", f"{b.orbital_count} / {b.orbital_damage if n else 0}"),
        "lightning": ("Acertos por raio", b.lightning_every_n or "—"),
        "dash_nova": ("Sementes no dash", 1+n if n else 0),
        "jump_shot": ("Sementes no salto", 1+n if n else 0),
        "scythe_boomerang": ("Intervalo em s", b.scythe_interval or "—"),
        "vine_whip": ("Intervalo em s", b.whip_interval or "—"),
        "spore_cloud": ("Intervalo em s", b.spore_interval or "—"),
        "heavy_caliber": ("Dano base", b.shot_damage),
        "rapid_fire": ("Cadência", f"{1/b.fire_interval_mult:.0%}"),
        "crit_strike": ("Crítico base", f"{b.crit_chance:.0%}"),
        "lifesteal": ("Acertos por cura", b.lifesteal_hits_needed or "—"),
        "magnet": ("Atração em px", b.magnet_radius),
        "max_hp": ("Vida máxima", lives),
        "regen_shield": ("Recarga em s", b.regen_shield_interval or "—"),
        "super_boost": ("Carga base", f"{b.super_charge_mult:.0%}"),
        "greed": ("Pontos", f"{b.score_mult:.0%}"),
        "fertilizer": ("Crescimento", f"{b.garden_growth_mult:.0%}"),
        "auto_water": ("Rega em s", b.auto_water_interval or "—"),
        "swift_boots": ("Velocidade", f"{b.move_speed_mult:.0%}"),
        "thorns_armor": ("Aparar", f"{b.thorns_block_chance:.0%}"),
        "area_lens": ("Área", f"{b.area_mult:.0%}"),
        "air_jump": ("Saltos no ar", min(3,n+int(b.has_relic_air_jump))),
        "firefly": ("Carga por dash", b.dash_charge),
        "thread": ("Proteção em s", b.cast_guard),
        "chime": ("Desconto em s", b.crystal_refund),
        "dew": ("Carga por cristal", n),
    }[uid]


def preview(card, build, lives):
    if card.get("is_bonus"):
        return {"bonus_heal":"+1 vida e escudo", "bonus_super":"Ultimate cheia e +400 pontos",
                "bonus_spoils":"+25 Espólios"}[card["id"]]
    if card.get("is_evolution"):
        return "Fusão  •  libera 1 espaço"
    uid = card["id"]
    after = deepcopy(build)
    after.add(uid)
    label, a = stat(uid,build,lives)
    _, b = stat(uid,after,min(9,lives+1) if uid=="max_hp" else lives)
    def fmt(v):
        return f"{v:.2f}".rstrip("0").rstrip(".").replace(".",",") if isinstance(v,float) else str(v)
    return f"{label}   {fmt(a)} → {fmt(b)}"


def draft(ui, s, choices, build, title, sub, rerolls, fonts, mouse, anim, lives):
    t = pygame.time.get_ticks()/1000 if anim else 0
    shade = pygame.Surface(s.get_size())
    shade.fill((12,10,23))
    shade.set_alpha(239)
    s.blit(shade,(0,0))
    text(s,fonts["h2"],title,640,34,GOLD,1110)
    text(s,fonts["body"],sub,640,66,PAPER,1120)
    rects = ui.get_card_rects(len(choices))
    stamp = (tuple(c["id"] for c in choices),tuple(build.levels.items()),
             frozenset(build.evolutions),build.has_relic_air_jump,lives)
    if getattr(ui,"preview_stamp",None) != stamp:
        ui.previews = [preview(c,build,lives) for c in choices]
        ui.preview_stamp = stamp
    for i,(box,c) in enumerate(zip(rects,choices)):
        uid = c["id"]
        style = RARITY_STYLES[c["rarity"]]
        color = style["color"]
        hot = box.collidepoint(mouse)
        r = box.move(0,-round(6*ui.hover_vals[i]) if anim else 0)
        x,y = r.centerx,r.y
        frame(s,r,GOLD if hot else color,style["bg"])
        pygame.draw.rect(s,INK,r.inflate(-12,-12))
        if hot:
            pygame.draw.rect(s,GOLD,r.inflate(6,6),2)
        cat = {"ATTACK":"ATAQUE","PASSIVE":"PASSIVA"}.get(c.get("category"),"BÔNUS")
        text(s,fonts["hud"],str(i+1),r.x+23,y+23,GOLD)
        text(s,fonts["small"],style["label"]+"   •   "+cat,x,y+23,color)
        illustration(s,uid,(x,y+111),ui.icons[uid],t+i)
        text(s,fonts["h2"],c["name"],x,y+205,PAPER,336)
        n = build.lv(uid)+1
        cap = c.get("max_level",1)
        level = "USO IMEDIATO" if c.get("is_bonus") else f"NÍVEL {n} / {cap}"
        text(s,fonts["small"],level,x,y+232,color)
        for d in (-1,1):
            for j in range(cap):
                pygame.draw.rect(s,color if j<n else (66,57,81),(x+d*(58+j*13)-5,y+230,10,5))
        paragraph(s,fonts["body"]," ".join(c["lines"]),x,y+262,324,PAPER)
        pygame.draw.rect(s,style["bg"],(r.x+14,y+322,r.w-28,36))
        text(s,fonts["body"],ui.previews[i],x,y+340,MINT,326)
        paragraph(s,fonts["small"],NOTES[uid][0],x,y+380,315,FADE,18)
        hint = "Sem receita de fusão"
        for e in RECIPE_BY_PART.get(uid,()):
            if e["id"] in build.evolutions:
                continue
            other = e["partner"] if e["primary"]==uid else e["primary"]
            if e.get("secret") and e["id"] not in ui.discovered:
                hint = "Fusão secreta  •  par equipado" if build.lv(other) else "Fusão secreta  •  consulte o caderno"
            else:
                hint = "Fusão  •  "+e["name"]
                if all(build.lv(k)+int(k==uid)>=CARDS[k]["max_level"] for k in (e["primary"],e["partner"])) and (
                        not e.get("catalyst") or build.lv(e["catalyst"]) or uid==e["catalyst"]):
                    hint = "Completa a receita  •  abra um baú"
            break
        if c.get("is_bonus"):
            hint = "Não ocupa espaço"
        text(s,fonts["small"],hint,x,y+438,color,332)
    rr = ui.get_reroll_rect()
    button(s,rr,fonts["body"],f"[R]   Trocar cartas  ({rerolls})" if rerolls else "Sem trocas",rerolls and rr.collidepoint(mouse))
    button(s,BOOK,fonts["body"],"[I]   Inventário",BOOK.collidepoint(mouse))
    ui._draw_slots_strip(s,build,fonts)
    text(s,fonts["small"],"1 / 2 / 3   Escolher       •       Setas e Enter   Confirmar       •       Valores base das cartas",640,692,FADE)
    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if any(r.collidepoint(mouse) for r in [*rects,BOOK,rr]) else pygame.SYSTEM_CURSOR_ARROW)


class Inventory:
    def __init__(self, game):
        self.tab = self.index = 0
        self.return_state = game.state
        self.equipped = [game.active_relic_id, *game.build.levels, *sorted(game.build.evolutions)]
        seen = set(game.meta["discovered_evolutions"]) | game.build.evolutions
        self.catalog = [k for k,c in CARDS.items() if not c.get("is_evolution") or k in seen]

    @property
    def items(self):
        return self.catalog if self.tab else self.equipped

    def rows(self):
        start = self.index//8*8
        return [(i,pygame.Rect(92,180+53*(i-start),451,47)) for i in range(start,min(start+8,len(self.items)))]

    def event(self,g,e):
        key = e.key if e.type==pygame.KEYDOWN else None
        click = g.to_virtual_pos(e.pos) if e.type==pygame.MOUSEBUTTONDOWN and e.button==1 else None
        if key in (pygame.K_i,pygame.K_ESCAPE,pygame.K_p) or (click and CLOSE.collidepoint(click)):
            g.inventory = None
            g.state = self.return_state
            if g.state=="UPGRADE_DRAFT":
                g.draft_ready = pygame.time.get_ticks()+250
                g.draft_pressed = None
            g._sync_campaign_music()
            g.sfx.play("click")
            return
        if key in (pygame.K_TAB,pygame.K_LEFT,pygame.K_RIGHT):
            self.tab = 1-self.tab
            self.index = 0
        if click:
            for i,r in enumerate(TABS):
                if r.collidepoint(click):
                    self.tab,self.index = i,0
            for i,r in self.rows():
                if r.collidepoint(click):
                    self.index = i
            if self.prev.collidepoint(click):
                key = pygame.K_PAGEUP
            if self.next.collidepoint(click):
                key = pygame.K_PAGEDOWN
        if key in (pygame.K_PAGEUP,pygame.K_PAGEDOWN):
            self.index = 8*((self.index//8 + (1 if key==pygame.K_PAGEDOWN else -1)) % math.ceil(len(self.items)/8))
        step = -e.y if e.type==pygame.MOUSEWHEEL else {pygame.K_UP:-1,pygame.K_DOWN:1}.get(key,0)
        self.index = (self.index+step)%len(self.items)

    prev = pygame.Rect(92,616,94,36)
    next = pygame.Rect(449,616,94,36)

    def draw(self,g):
        s, f, b = g.screen,g.menu_fonts,g.build
        mouse = g.get_virtual_mouse()
        s.fill(INK)
        frame(s,pygame.Rect(60,30,1160,660),(117,94,115),(25,21,39))
        text(s,f["h2"],"CADERNO DE TONICO",93,74,GOLD,left=True)
        text(s,f["body"],f"Ataques {b.used_attack_slots()}/5    •    Passivas {b.used_passive_slots()}/5    •    Fusões {len(b.evolutions)}",674,74,MINT)
        button(s,CLOSE,f["body"],"Voltar  [Esc]",CLOSE.collidepoint(mouse))
        for i,r in enumerate(TABS):
            button(s,r,f["body"],("Na mochila","Coleção")[i],self.tab==i)
        for i,r in self.rows():
            uid = self.items[i]
            c = CARDS.get(uid) or RELIC_BY_ID[uid]
            col = c.get("accent") or RARITY_STYLES[c["rarity"]]["color"]
            sel = i==self.index
            frame(s,r,col if sel else (76,64,93),(59,48,73) if sel or r.collidepoint(mouse) else PANEL)
            if uid in CARDS:
                s.blit(pygame.transform.scale(g.draft_ui.icons[uid],(32,32)),(r.x+9,r.y+7))
            else:
                text(s,f["h2"],"R",r.x+25,r.centery,GOLD)
            text(s,f["body"],c["name"],r.x+55,r.centery,col if sel else PAPER,280,True)
            tag = "Relíquia" if uid not in CARDS else ("Fundido" if b.is_consumed(uid) else (f"Nv. {b.lv(uid)}" if b.lv(uid) else ""))
            text(s,f["small"],tag,r.right-54,r.centery,FADE)
        button(s,self.prev,f["body"],"<",self.prev.collidepoint(mouse))
        button(s,self.next,f["body"],">",self.next.collidepoint(mouse))
        text(s,f["body"],f"Página {self.index//8+1} de {math.ceil(len(self.items)/8)}",316,634)
        text(s,f["small"],"Setas para navegar    •    Tab para mudar de lista    •    I para voltar",640,672,FADE)
        uid = self.items[self.index]
        c = CARDS.get(uid) or RELIC_BY_ID[uid]
        col = c.get("accent") or RARITY_STYLES[c["rarity"]]["color"]
        frame(s,pygame.Rect(570,119,619,533),col)
        x = 880
        if uid in CARDS:
            t = pygame.time.get_ticks()/1000 if g.settings.get("animations_enabled",True) else 0
            illustration(s,uid,(x,208),g.draft_ui.icons[uid],t)
            desc = " ".join(c["lines"])
            tag = RARITY_STYLES[c["rarity"]]["label"]
        else:
            text(s,f["h2"],"RELÍQUIA INICIAL",x,188,GOLD)
            text(s,f["body"],c["tag"],x,229,FADE)
            desc = c["bonus"]+" "+c["tradeoff"]
            tag = "EQUIPAMENTO"
        text(s,f["h2"],c["name"],x,305,PAPER)
        text(s,f["small"],tag,x,332,col)
        paragraph(s,f["body"],desc,x,364,552,MINT)
        pygame.draw.line(s,(102,84,110),(606,414),(1152,414),2)
        paragraph(s,f["body"]," ".join(NOTES[uid]),x,443,548,PAPER,23)
        if c.get("is_evolution"):
            recipe = " + ".join(CARDS[c[k]]["name"] for k in ("primary","partner","catalyst") if c.get(k))
            paragraph(s,f["small"],recipe,x,572,558,GOLD)
            text(s,f["small"],"Efeitos dos dois ingredientes preservados",x,618,FADE)
        elif RECIPE_BY_PART.get(uid):
            for i,evo in enumerate(RECIPE_BY_PART[uid]):
                ready = evo in b.available_evolutions()
                hidden = evo.get("secret") and evo["id"] not in g.meta["discovered_evolutions"] and not b.has_evo(evo["id"])
                if hidden:
                    hint = "Luz na varanda e um fio de Zu" if evo["id"]=="evo_beacon" else "Uma gota e um som no pomar"
                    title = "RECEITA SECRETA"
                else:
                    title = evo["name"]
                    parts = [evo["primary"],evo["partner"]]
                    hint = "  +  ".join(f"{CARDS[k]['name']} {b.lv(k)}/{CARDS[k]['max_level']}" for k in parts)
                    if evo.get("catalyst"):
                        k = evo["catalyst"]
                        hint += f"  +  {CARDS[k]['name']} {min(1,b.lv(k))}/1"
                status = "Ativa" if b.has_evo(evo["id"]) else ("Abra um baú!" if ready else "Complete e abra um baú")
                text(s,f["small"],title+"   •   "+status,x,561+i*43,GOLD)
                text(s,f["small"],hint,x,582+i*43,FADE,568)
        else:
            text(s,f["small"],"Sem receita de fusão",x,588,FADE)
