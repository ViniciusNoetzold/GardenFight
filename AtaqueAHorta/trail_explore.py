"""Encontros opcionais. Todas as recompensas pertencem à partida em curso."""
import math
import random
import pygame as pg
from pixel_art import draw_text_outlined, COL_OUTLINE, COL_CREAM
from village import villager

JOBS = (
    (2, "Cida", "Os badalos sumiram", "badalos"),
    (3, "Nilo", "Minhas mudas ficaram presas", "mudas"),
    (1, "K-7", "Perdi as fitas no poente", "fitas"),
    (1, "K-7", "Meu radiador ferveu", "válvulas"),
    (3, "Nilo", "A remessa caiu nas raízes", "mapas"),
    (2, "Cida", "O sino precisa de luz", "pavios"),
)
EVENTS = (
    ("Chuva no barril de Zu", ("Encher • +2 águas", "Germinar • +2 sementes")),
    ("Dínamo de K-7", ("Girar • +15 carga", "1 água por 40 carga")),
    ("A última cesta da feira", ("Levar • +1 semente", "2 sementes por 1 vida")),
)
GOLD = (255, 212, 92)
MINT = (107, 249, 207)


class Trail:
    def __init__(self, path, game, seed, saved):
        self.job = JOBS[game.stage_index]
        self.sprite = villager(self.job[0])
        self.start = path.section
        self.ground = game.GROUND_Y
        self.tint = path.accent
        rng = random.Random(seed + 486)
        data = (saved or {}).get("trail") or {}
        self.event = int(data.get("event", rng.randrange(len(EVENTS)))) % len(EVENTS)
        self.flags = set(data.get("flags", ()))
        self.crates = []
        for dx in (345, 825, 1370):
            x = self.start + dx
            y = min([self.ground] + [p.rect.top for p in path.platforms
                                    if p.solid and p.rect.left-28 <= x <= p.rect.right+28])
            self.crates.append(pg.Rect(x-27, y-54, 54, 54))
        # O passadiço passa por cima do feno. Só sustenta o jogador na descida.
        self.bridge = [pg.Rect(self.start+x, self.ground-h, w, 14)
                       for x, h, w in ((730, 145, 205), (975, 243, 210), (1235, 296, 285))]

    def dump(self):
        return dict(event=self.event, flags=sorted(self.flags))

    def support(self, feet):
        return [r for r in self.bridge if "box1" in self.flags and feet <= r.top+1]

    def hit(self, g, rect):
        for i, box in enumerate(self.crates):
            key = f"box{i}"
            if key not in self.flags and box.colliderect(rect):
                self.flags.add(key)
                g.spawn_burst(*box.center, [GOLD, self.tint])
                g.add_super_charge(3)
                g.sfx.play("pickup")
                g.checkpoint()
                return True
        return False

    def progress(self, g):
        if "accepted" not in self.flags or "paid" in self.flags:
            return None
        missing = [r.centerx for i,r in enumerate(self.crates) if f"box{i}" not in self.flags]
        target = min(missing, key=lambda x: abs(x-g.player_x)) if missing else self.start+1770
        action = "Caixa" if missing else "Entregar no fogo"
        arrow = "→" if target > g.player_x else "←"
        return f"{self.job[1]}  •  {self.job[3].capitalize()} {3-len(missing)}/3     {action}  {arrow}"

    def choices(self, g):
        title, labels = EVENTS[self.event]
        if self.event == 0:
            water, seeds = min(2,9-g.garden_water), min(2,9-g.garden_seeds)
            return title, [(f"Água +{water}" if water else "Cantil cheio", water>0),
                           (f"Sementes +{seeds}" if seeds else "Bolsa cheia", seeds>0)]
        if self.event == 1:
            if g.super_charge >= g.super_max:
                return title, [("Ultimate cheia", False), ("Ultimate cheia", False)]
            return title, [(labels[0],True),(labels[1] if g.garden_water else "Falta 1 água",g.garden_water>0)]
        reason = "Vida cheia" if g.lives>=g.max_lives else "Faltam sementes" if g.garden_seeds<2 else ""
        return title, [(labels[0] if g.garden_seeds<9 else "Bolsa cheia",g.garden_seeds<9),
                       (reason or labels[1],not reason)]

    def offer(self, g):
        dx = g.player_x-self.start
        _, who, line, item = self.job
        done = sum(f"box{i}" in self.flags for i in range(3))
        if abs(dx-60)<105 and "accepted" not in self.flags:
            return "accepted", f"{who} • {line}", [(f"Buscar 3 {item} nas caixas e levar ao fogo", True)]
        if abs(dx-1410)<100 and g.player_y <= self.bridge[-1].top+8 and "box1" in self.flags and "cache" not in self.flags:
            items = []
            if g.garden_water < 9:
                items.append("1 água")
            if g.garden_seeds < 9:
                items.append("1 semente")
            label = "Levar " + " e ".join(items) if items else "Bolsa e cantil cheios"
            return "cache", "Esconderijo de Tonico • uma reserva para a volta", [(label, bool(items))]
        if abs(dx-1090)<95 and "choice" not in self.flags and g.player_y > self.ground-200:
            return "choice", *self.choices(g)
        if abs(dx-1770)<105:
            if "accepted" in self.flags and done==3 and "paid" not in self.flags:
                thanks = "Obrigada" if who == "Cida" else "Obrigado"
                return "paid", f"{who} • {thanks} pela ajuda!", [("Entregar • +25 carga e 1 semente", True)]
            if "camp" not in self.flags:
                water = min(2,9-g.garden_water)
                heal = g.lives<g.max_lives
                return "camp", "Acampamento • escolha uma vez", [
                    ("Descansar • +1 vida" if heal else "Vida cheia", heal),
                    (f"Abastecer • água +{water}" if water else "Cantil cheio", water>0)]
        for i, box in enumerate(self.crates):
            if f"box{i}" not in self.flags and abs(g.player_x-box.centerx)<85 and abs(g.player_y-box.bottom)<130:
                return f"box{i}", "Madeira rachada • atire ou abra", [("Quebrar", True)]
        return None

    def take(self, g, offer, index):
        key = offer[0]
        if key.startswith("box"):
            return self.hit(g, self.crates[int(key[-1])])
        self.flags.add(key)
        if key == "cache":
            g.garden_water += 1
            g.garden_seeds += 1
        elif key == "paid":
            g.garden_seeds += 1
            g.add_super_charge(25)
        elif key == "camp":
            if index:
                g.garden_water += 2
            else:
                g.lives += 1
        elif key == "choice":
            if self.event == 0:
                g.garden_water += 2*(1-index)
                g.garden_seeds += 2*index
            elif self.event == 1:
                g.garden_water -= index
                g.add_super_charge(40 if index else 15)
            elif index:
                g.garden_seeds -= 2
                g.lives += 1
            else:
                g.garden_seeds += 1
        g.garden_water = min(9, g.garden_water)
        g.garden_seeds = min(9, g.garden_seeds)
        g.sfx.play("pickup")
        g.checkpoint()
        return True

    def draw(self, g, s):
        x, y = self.start, self.ground
        t = pg.time.get_ticks()/240 if g.settings.get("animations_enabled",True) else 0
        bob = int(4*math.sin(t))
        def label(word, cx, cy):
            draw_text_outlined(s, word, g.font_hud, COL_CREAM, (cx,cy), center=True, offset=2)

        def block(color, a, b, w, h):
            pg.draw.rect(s, color, (a,b,w,h))

        pg.draw.ellipse(s,COL_OUTLINE,(x+27,y-8,66,10))
        s.blit(self.sprite, self.sprite.get_rect(midbottom=(x+60,y-abs(bob))))
        label(self.job[1]+(" !" if "accepted" not in self.flags else ""), x+60, y-105)
        if "box1" in self.flags:
            if "cache" not in self.flags:
                label("Pule nas tábuas", self.bridge[0].centerx,self.bridge[0].top-30)
            for r in self.bridge:
                block(COL_OUTLINE,r.x,r.y,r.w,18)
                for a in range(r.x+3,r.right-22,24):
                    block((150,88,60),a,r.y,21,14)
                    block(self.tint,a,r.y,21,4)
                    block(GOLD,a+8,r.y+7,4,4)
            if "cache" not in self.flags:
                a,b=x+1410,self.bridge[-1].top
                block(COL_OUTLINE,a-30,b-44,60,44)
                block((158,75,45),a-26,b-40,52,36)
                block(GOLD,a-26,b-27,52,6)
                block(GOLD,a-6,b-26,12,13)
                label("RESERVA DE TONICO",a,b-65+bob)
        for i,r in enumerate(self.crates):
            if f"box{i}" in self.flags:
                continue
            pg.draw.rect(s,COL_OUTLINE,r)
            # Madeira escura, cantoneiras e selo em losango. O feno usa cordas.
            seal = MINT if i==1 else GOLD
            for j in range(3):
                block((129,58,48),r.x+4,r.y+4+j*16,46,14)
                block((184,92,54),r.x+4,r.y+4+j*16,46,4)
            for u in (r.left+4,r.right-11):
                block((65,45,61),u,r.top+4,7,46)
                for v in (r.top+5,r.bottom-10):
                    block(seal,u+1,v,5,5)
            a,b=r.center
            for size,color in ((19,COL_OUTLINE),(14,seal),(7,(96,45,45))):
                pg.draw.polygon(s,color,[(a-size,b),(a,b-size),(a+size,b),(a,b+size)])
            if i==1:
                for step in range(3):
                    w=24-8*step
                    block(MINT,r.centerx-w//2,r.top-12-5*step+bob,w,5)
        if "choice" not in self.flags:
            a=x+1090
            b=g._find_safe_floor_y(a)
            block(COL_OUTLINE,a-5,b-83,10,83)
            block(COL_OUTLINE,a-28,b-104,56,53)
            block(self.tint,a-23,b-99,46,43)
            label("?",a,b-78)
            label(("BARRIL","DÍNAMO","CESTA")[self.event],a,b-128)
        a=x+1770
        pg.draw.ellipse(s,COL_OUTLINE,(a-173,y-12,212,16))
        # Tenda de lona com uma lateral fria e a aba acesa pela fogueira.
        pg.draw.polygon(s,COL_OUTLINE,[(a-171,y),(a-120,y-99),(a-76,y-99),(a-22,y)])
        pg.draw.polygon(s,(45,102,105),[(a-161,y-5),(a-116,y-93),(a-81,y-93),(a-124,y-5)])
        pg.draw.polygon(s,(121,209,181),[(a-119,y-5),(a-75,y-93),(a-31,y-5)])
        pg.draw.polygon(s,COL_OUTLINE,[(a-101,y),(a-75,y-68),(a-49,y)])
        pg.draw.line(s,COL_CREAM,(a-76,y-93),(a-33,y-6),4)
        for d in (0,1):
            block((91,55,53),a-34+d*29,y-15,37,14)
            block((190,116,75),a-32+d*29,y-14,28,4)
        if "camp" not in self.flags:
            from biomes import shine
            shine(s,a,y-36,(255,133,48),95,.55+.08*math.sin(2*t))
            for j in range(-2,3):
                h=55-abs(j)*13+int(7*math.sin(t*2+j))
                block((249,85,37),a+j*10,y-13-h,10,h)
                block(GOLD,a+j*10,y-13-h//2,10,h//2)
                block(GOLD,a+j*9+bob,y-74-int((t*8+j*11)%37),4,4)
        label("ACAMPAMENTO",a-45,y-127)
