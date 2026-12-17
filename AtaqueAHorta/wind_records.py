"""Os seis sinos de barro que Tonico fez com o Sete."""
import math
import pygame as pg
from herbarium import text, wrap, frame, button, GOLD, MINT, PAPER, FADE
from pixel_art import draw_text_outlined
from biomes import shine

TAB = pg.Rect(688,579,350,46)
BACK = pg.Rect(242,579,350,46)
RECORDS = (
    ("A caneca lascada", "Escuta, Sete. Essa aqui tem voz de chuva.",
     "Tonico furou a alça da minha caneca de barro e passou um fio. Bateu de leve com a colher. A galinha veio correndo. Achou que era almoço.",
     "Fizemos mais cinco. Se o vento mudasse, eu saberia em qual canteiro ia chover. Naquela tarde, a Josefina almoçou seis vezes."),
    ("O som das folhas", "Tem uma gota aí que tá caindo fora do compasso.",
     "Contei 312 pingos. O de número 313 não chegava ao chão. Segui o barulho até uma folha enrolada. Tinha um bem-te-vi lá dentro.",
     "Tonico desatou o sino e fez um telhadinho pro ninho. Anotei no caderno que a chuva agora tinha um intervalo de três ovos."),
    ("Dois lugares no banco", "Chega um tiquinho pra lá, que esse sol é dos dois.",
     "Eu passava toda tarde girando o banco de costas pro sol pra não esquentar o assento do Tonico. Ele vinha e virava de volta.",
     "Na quarta-feira ele trouxe uma almofada pro meu lado. Foi a primeira vez que desliguei o motor antes de acabar o serviço."),
    ("O forno", "Pode deixar sua marca, ué. O barro ainda tá mole.",
     "Ele apertou o dedão no sino. Eu encostei a ponta do bico. Na manhã seguinte o forno nos devolveu duas marcas e um apito.",
     "Era só soprar no furinho. Tonico tentou até ficar roxo. Eu soprei uma vez. Lá na cozinha a Zu respondeu com a chaleira."),
    ("Lá embaixo", "Se a corda esticar duas vezes, puxa que sou eu.",
     "Desci o sino pelo poço. A corda esticou uma vez. Depois outra. Puxei com tanta força que a manivela veio junto.",
     "Só voltou o sino. Tinha terra vermelha na alça e uma impressão de dedo por cima da antiga. Ainda estava úmida."),
    ("A sétima voz", "Seis sinos já dão conta da horta. E você, quem chama?",
     "Guardei essa pergunta quarenta anos. Hoje a ventania tocou os seis sinos de uma vez. Esperei o vento passar e bati a colher na minha barriga.",
     "Duas batidas subiram pelo cano do poço. Desta vez deixei a manivela quieta. Puxei o banco pra perto e contei a ele como foi meu dia."),
)


def bell(g):
    if (g.selected_mode!="CAMPAIGN" or g.quest.route or g.walkway or g.campaign_phase!="WAVES"
            or g.boss_alive or g.stage_index in g.meta["wind_records"]):
        return None
    x=(373,1510,325,1560,398,1490)[g.stage_index]
    t=g.ambient_life.t if g.settings.get("animations_enabled",True) else 0
    return pg.Rect(x+round(18*math.sin(t*1.5))-42,395,84,96)


def icon(s,x,y):
    ink=(58,29,37)
    for color,w,h,dy in ((ink,13,12,-32),(ink,31,27,-3),((178,73,43),25,24,-3),
                         ((237,136,68),17,20,-6),(ink,39,10,19),((251,175,79),34,5,18)):
        s.fill(color,(x-w,y+dy-h,2*w,2*h))
    s.fill(ink,(x-6,y+28,12,10))
    s.fill(GOLD,(x-4,y+30,8,6))
    s.fill((255,214,130),(x-18,y-24,9,15))
    for d in (-1,1):
        pg.draw.polygon(s,MINT,[(x,y-32),(x+15*d,y-49),(x+31*d,y-49),(x+19*d,y-35)])


def draw(g,s):
    box=bell(g)
    if not box:
        return
    x,y=box.center
    pg.draw.line(s,(76,52,47),((373,1510,325,1560,398,1490)[g.stage_index],0),(x,y-30),5)
    shine(s,x,y,GOLD,102,.68)
    icon(s,x,y)
    draw_text_outlined(s,"ATIRE NO SINO",g.font_hud,GOLD,(x,y+62),center=True)


def strike(g,shot):
    box=bell(g)
    if not box or not box.colliderect(shot):
        return
    g.meta["wind_records"].append(g.stage_index)
    from meta_progression import save_meta_progress
    g.meta=save_meta_progress(g.meta)
    g.sfx.play("pickup")
    g.wind_time=5.
    g.dialogue_voice.begin("VÔ TONICO",RECORDS[g.stage_index][1])
    if g.settings.get("particles_enabled",True):
        g.spawn_burst(*box.center,[GOLD,MINT,(219,112,76)],count=16,size=6)


def banner(g,s):
    if g.wind_time>0:
        line="Vô Tonico  •  "+RECORDS[g.stage_index][1]
        w=g.font_body.size(line)[0]+36
        rect=pg.Rect(640-w//2,157,w,58)
        frame(s,rect,GOLD,(44,28,39))
        text(s,g.font_body,line,640,176,PAPER)
        text(s,g.font_small,"SINO RECUPERADO    •    Mapa  [L]    /    Fita de K-7  [Tab]",640,199,MINT)


def tabs(g,index,tape):
    s,f=g.screen,g.menu_fonts
    mouse=g.get_virtual_mouse()
    button(s,BACK,f["body"],"Voltar ao mapa  [Esc]",BACK.collidepoint(mouse))
    title="Carta da Vó Zu" if tape else "Fita de K-7" if index in g.meta["wind_records"] else "Pista do Sete"
    button(s,TAB,f["body"],title+"  [Tab]",TAB.collidepoint(mouse))
    pg.mouse.set_cursor(pg.SYSTEM_CURSOR_HAND if BACK.collidepoint(mouse) or TAB.collidepoint(mouse) else pg.SYSTEM_CURSOR_ARROW)


def tape(g,index):
    s,f=g.screen,g.menu_fonts
    shade=pg.Surface(s.get_size(),pg.SRCALPHA)
    shade.fill((15,11,27,197))
    s.blit(shade,(0,0))
    frame(s,pg.Rect(160,65,960,585),MINT,(26,25,39))
    frame(s,pg.Rect(181,86,918,468),(107,76,69),(44,33,46))
    found=index in g.meta["wind_records"]
    title,line,one,two=RECORDS[index]
    text(s,f["small"],f"ARQUIVO DE K-7     /     MUNDO {index+1}     •     {len(g.meta['wind_records'])} DE 6 SINOS",640,120,MINT)
    text(s,f["h2"],title if found else "Um som no vento",640,167,GOLD)
    # Fita com dois carretéis. As marcas acompanham o tempo do mapa.
    frame(s,pg.Rect(222,235,252,162),GOLD,(133,63,44))
    frame(s,pg.Rect(234,248,228,94),PAPER,(246,193,113))
    s.fill((41,27,41),(249,274,198,42))
    t=g.story_menu.elapsed if g.settings.get("animations_enabled",True) else 0
    for x in (284,413):
        pg.draw.circle(s,PAPER,(x,295),29)
        pg.draw.circle(s,(48,36,42),(x,295),18)
        for k in range(6):
            a=t*1.7+k*math.pi/3
            pg.draw.circle(s,PAPER,(round(x+14*math.sin(a)),round(295+14*math.cos(a))),4)
    for i in range(6):
        col=MINT if i in g.meta["wind_records"] else (81,52,48)
        s.fill(col,(267+29*i,359,16,17))
    text(s,f["hud"],"LADO A    /    1983",348,426,GOLD)
    if not found:
        one="Procure um sino de barro pendurado do lado "+("direito" if index%2 else "esquerdo")+" da arena durante as ondas deste mundo."
        two="Acerte o sino com um tiro. A fita fica guardada aqui, mesmo se você perder a partida."
    y=227
    for paragraph in (one,two):
        for row in wrap(f["body"],paragraph,542):
            text(s,f["body"],row,516,y,PAPER,542,True)
            y+=23
        y+=14
    from continuations import available
    if available(g.meta,"home"):
        found_notes=g.meta.get("home",[])
        hints=(("arrival","K-7 ouviu duas batidas. Volte à Praça da Vila."),
               ("porch","Na mesa de Tonico, reforme a varanda para receber os recados."),
               ("bell_tape","Cida pediu quatro notas. Comece pela mais grave."),
               ("soil","Alecrim encontrou barro sob a mesa. Procure uma pegada."),
               ("waltz","Ajude a Zu a lembrar a volta da valsa."),
               ("dry","Desça pelas raízes quando o sino tocar."),
               ("fair","Procure uma asa no reflexo da feira."),
               ("song","Os dois versos já estão na mesa. Ouça a cantiga."),
               ("door","Leve o rádio até a porta vermelha. O eco marca a passagem."))
        hint=next((clue for flag,clue in hints if flag not in found_notes),"O sino novo da Praça toca a valsa inteira.")
        text(s,f["small"],"Caderno do Sete   •   "+hint,640,475,GOLD,825)
    elif len(g.meta["wind_records"])==6:
        text(s,f["small"],"Faixa oculta   /   K-7   •   Reservei o lado B pra sua voz, "+g.player_name+".",640,475,GOLD,825)
    text(s,f["body"],"Vô Tonico   •   "+line if found else "K-7   •   Ainda lembro onde ele amarrou a corda.",640,515,MINT,842)
    tabs(g,index,True)
