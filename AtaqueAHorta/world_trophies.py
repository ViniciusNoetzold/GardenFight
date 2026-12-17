"""Histórico dos chefes principais e vitrine das recompensas S."""
import math
import pygame as pg
from herbarium import frame, text, paragraph, button, GOLD, MINT, FADE, PAPER
from pixel_art import crop_and_scale

EXTRA=pg.Rect(914,565,304,33)
OPEN=pg.Rect(926,122,217,38)
BACK=pg.Rect(52,36,173,49)
PLAY=pg.Rect(787,601,435,65)
EQUIP=pg.Rect(57,601,506,65)
TILES=[pg.Rect(54+j%3*178,146+j//3*201,162,184) for j in range(6)]
COLORS=((255,142,57),(105,239,141),(191,153,255),(255,85,59),(255,204,93),(131,224,255),
        (255,190,72),(80,220,208),(247,143,215),(255,100,99))
TRAILS=("Folha de cobre","Broto de jade","Pétala lilás","Rastro de brasa","Âmbar antigo","Coroa lunar",
        "Bronze da valsa","Gota do moinho","Pó de luar","Ponteiro rubro")
HINTS=("Quando a terra marcar seus pés, faça a Cenoura errar a investida. Volte atirando na brecha.",
       "O cerco da estufa deixa pouco espaço. Guarde o dash para cruzar a última marca.",
       "As lágrimas caem em sequência. Dê passos curtos e espere a última coluna antes de voltar.",
       "Salte sobre a onda baixa da fornalha. Espere o chão esfriar antes de pousar.",
       "O abalo sísmico pode vir em dobro. Pouse entre os saltos e economize o dash.",
       "O espelho real cria uma segunda silhueta. Observe as marcas no chão para encontrar a saída.")
LETTERS="SABC"
REACTIONS=(
    ("Nem uma folha amassada?!","Ainda acertei umas boas…"),
    ("Nem encostei na sua coroa…","Pelo menos defendi meu trono."),
    ("Nem uma lágrima sua.","Essas lágrimas ardem, não é?"),
    ("Nem chamuscou o chapéu?!","Sentiu o calor, hein?"),
    ("Que jogo de cintura!","Belo treino, hein?"),
    ("Impecável. Quase irritante.","Custou caro, não foi?"),
)

def clean(raw):
    out={}
    if isinstance(raw,dict):
        for n in range(6):
            r=raw.get(str(n))
            if not isinstance(r,dict) or r.get("best") not in tuple(LETTERS):
                continue
            out[str(n)]={"best":r["best"]}
            for k in ("wins","ms","hits","perfect","missed"):
                v=r.get(k)
                out[str(n)][k]=v if type(v) is int and 0<=v<=99999999 else 0
    return out

def grade(meta,i):
    if 6<=i<10:
        return meta.get("duel_ranks",{}).get(str(i-6))
    return meta.get("world_records",{}).get(str(i),{}).get("best")

def eligible(g):
    return g.selected_mode=="CAMPAIGN" and not (g.quest.route or g.quest.fight or g.register)

class Attempt:
    def __init__(self,data=None):
        data=data if isinstance(data,dict) else {}
        for k in ("hits","perfect","missed","ms"):
            v=data.get(k,0)
            setattr(self,k,v if type(v) is int and 0<=v<=99999999 else 0)
        self.time=self.ms/1000
        self.connected=data.get("connected") is True
        self.slow=0.
        self.pulse=0.

    def dump(self):
        return dict(hits=self.hits,perfect=self.perfect,missed=self.missed,
                    ms=round(self.time*1000),connected=self.connected)

    def tick(self,g,dt,was_open,phase):
        self.time+=dt
        self.pulse=max(0.,self.pulse-dt)
        if g.duel.phase!=phase:
            self.pulse=.64
        if was_open and not g.duel.exposed:
            if not self.connected:
                self.missed+=1
            self.connected=False

    def finish(self,g):
        from meta_progression import grant_instant_spoils
        i=g.stage_index
        data=g.meta.setdefault("world_records",{})
        prev=data.get(str(i),{})
        pts=100-14*self.hits-5*self.missed+min(9,self.perfect*3)
        rank="S" if not self.hits and not self.missed else "A" if pts>=80 else "B" if pts>=55 else "C"
        best=min(rank,prev.get("best","C"),key=LETTERS.index)
        prize=rank=="S" and prev.get("best")!="S"
        if prize:
            grant_instant_spoils(g.meta,100)
        ms=round(self.time*1000)
        old=prev.get("ms",0)
        data[str(i)]=dict(best=best,wins=prev.get("wins",0)+1,ms=min(ms,old) if ms and old else ms or old,
                          hits=self.hits,perfect=self.perfect,missed=self.missed)
        return (i,rank,prize,self.hits,self.perfect,self.missed)

def result(g):
    if not g.world_result:
        return
    i,rank,prize,hits,perfect,missed=g.world_result
    if g.scene_key!="post"+str(i+1):
        return
    line=f"Nota {rank}    •    Danos {hits}    •    Esquivas perfeitas {perfect}    •    Brechas perdidas {missed}"
    if prize:
        line+=f"    •    +100 Espólios e {TRAILS[i]}"
    frame(g.screen,pg.Rect(133,78,1014,44),GOLD if rank=="S" else MINT)
    text(g.screen,g.menu_fonts["body"],line,640,100,PAPER,990)

def trail(g,s,x,y,side,t):
    i=g.meta.get("s_trail",-1)
    if i<0 or not g.settings.get("particles_enabled",True) or not g.settings.get("animations_enabled",True):
        return
    for j in range(12):
        a=j*.62+9*t
        u=x-side*(15+j*10)
        v=y+math.sin(a)*(10+1.5*j)
        r=7-j//2
        if i in (0,1):
            pg.draw.ellipse(s,COLORS[i],(u-r,v-r,3*r,2*r))
            pg.draw.line(s,PAPER,(u-r,v),(u+r,v-r),1)
        elif i in (2,7):
            pg.draw.circle(s,COLORS[i],(u,v),r,2)
        elif i in (3,9):
            pg.draw.polygon(s,COLORS[i],[(u-r,v+r),(u+side*r,v-2*r),(u+r,v+r)])
        elif i==4:
            s.fill(COLORS[i],(u-r,v-r,2*r,2*r))
        else:
            pg.draw.polygon(s,COLORS[i],[(u-r,v),(u,v-r*2),(u+r,v),(u,v+r*2)])
        if j%3==0:
            pg.draw.circle(s,PAPER,(u,v),2)

def event(menu,g,e):
    k=e.key if e.type==pg.KEYDOWN else None
    if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
        p=g.to_virtual_pos(e.pos)
        for i,b in enumerate(TILES):
            if b.collidepoint(p):
                menu.gallery=i
        if BACK.collidepoint(p):
            k=pg.K_ESCAPE
        elif PLAY.collidepoint(p):
            k=pg.K_RETURN
        elif EQUIP.collidepoint(p):
            k=pg.K_e
    i=menu.gallery
    if k in (pg.K_ESCAPE,pg.K_g):
        menu.gallery=None
    elif k in (pg.K_LEFT,pg.K_RIGHT,pg.K_UP,pg.K_DOWN):
        menu.gallery=(i+(-1 if k==pg.K_LEFT else 1 if k==pg.K_RIGHT else 3))%6
        g.sfx.play("click")
    elif k in (pg.K_e,pg.K_c) and grade(g.meta,i)=="S":
        equip(g,i)
    elif k in (pg.K_RETURN,pg.K_SPACE) and str(i) in menu.data.get("bosses",{}):
        menu.gallery=None
        menu.world=i
        menu.focus=i*3+2
        replay(menu,g,i)

def equip(g,i):
    from meta_progression import save_meta_progress
    if grade(g.meta,i)=="S":
        g.meta=save_meta_progress(dict(g.meta,s_trail=-1 if g.meta.get("s_trail")==i else i))
        g.sfx.play("pickup")

def replay(menu,g,i):
    entry=menu.data["bosses"][str(i)]
    g.continue_saved_game(dict(entry,replay=True,replay_boss=True,retry_entry=None,world_attempt=None))
    g._scene(f"pre{i+1}")

def draw(menu,g):
    from boss_duel import PROFILES
    s,f=g.screen,g.menu_fonts
    i=menu.gallery
    pad=g.gamepad.using_gamepad
    mouse=g.get_virtual_mouse()
    t=menu.elapsed if g.settings.get("animations_enabled",True) else 0
    if getattr(menu,"gallery_bg",None)!=i:
        menu.gallery_bg=i
        menu.gallery_art=pg.transform.scale(g.stage_maps[i],(1280,720))
        menu.gallery_art.fill((50,47,63),special_flags=pg.BLEND_RGB_MULT)
    s.blit(menu.gallery_art,(0,0))
    button(s,BACK,f["body"],"Voltar [B]" if pad else "Voltar [Esc]",BACK.collidepoint(mouse))
    text(s,f["h2"],"GALERIA DOS CHEFES",640,56,GOLD)
    total=sum(grade(g.meta,j)=="S" for j in range(6))
    text(s,f["hud"],f"NOTAS S   {total} / 6",1100,58,MINT)
    bosses=menu.data.get("bosses",{})
    for j,r in enumerate(TILES):
        rank=grade(g.meta,j)
        active=j==i
        c=COLORS[j]
        frame(s,r,GOLD if active else c if rank else FADE)
        text(s,f["small"],f"MUNDO {j+1}",r.centerx,r.y+23,GOLD if active else PAPER)
        if active:
            pg.draw.rect(s,GOLD,r.inflate(8,8),2,border_radius=7)
        image=menu.bosses[j]
        s.blit(image,image.get_rect(center=(r.centerx,r.y+89)))
        text(s,f["hud"],rank or ("Duelo" if str(j) in bosses else "—"),r.centerx,r.y+151,GOLD if rank=="S" else MINT)
    cfg=g.boss_configs[i]
    c=COLORS[i]
    r=g.meta["world_records"].get(str(i),{})
    frame(s,pg.Rect(606,122,617,446),c)
    text(s,f["hud"],cfg["name"],917,158,c,560)
    img=crop_and_scale(cfg["frames"][int(t*5)%len(cfg["frames"])],148)
    for j in range(18):
        a=math.tau*j/18+t*.5
        pg.draw.circle(s,c,(756+107*math.cos(a),293+93*math.sin(a)),3)
    s.blit(img,img.get_rect(center=(756,295+round(5*math.sin(4*t)))))
    ms=r.get("ms",0)
    for j,line in enumerate((f"Melhor nota   {r.get('best','—')}",f"Vitórias registradas   {r.get('wins',0)}",
                            f"Recorde   {ms/1000:.1f} s" if ms else "Recorde   —",
                            f"Esquivas na última   {r.get('perfect',0)}")):
        text(s,f["body"],line,1043,222+j*43,PAPER)
    text(s,f["hud"],PROFILES[cfg["id"]][1],915,412,GOLD)
    paragraph(s,f["body"],HINTS[i],915,456,555,PAPER,23)
    text(s,f["body"],"S   •   "+TRAILS[i]+"   +   100 Espólios",915,534,c)
    text(s,f["body"],"S   •   Sem sofrer dano nem perder brechas",315,565,GOLD)
    ready=grade(g.meta,i)=="S"
    label="Retirar" if g.meta["s_trail"]==i else "Equipar"
    button(s,EQUIP,f["body"],(label+" rastro "+("[Y]" if pad else "[E]")) if ready else "Rastro bloqueado",ready)
    can=str(i) in bosses
    button(s,PLAY,f["body"],("Rejogar [A]" if pad else "Rejogar [Enter]") if can else "Encontre o chefe na História",can)
    trail_id=g.meta.get("s_trail",-1)
    current=TRAILS[trail_id] if trail_id>=0 else "nenhum"
    text(s,f["small"],"Rastro ativo • "+current+"      /      Rejogar preserva o ponto salvo da História.",640,692,FADE)
