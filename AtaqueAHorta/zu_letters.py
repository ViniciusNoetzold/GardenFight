"""Correspondência opcional do mapa. Cada mundo guarda uma parte da mesma história."""
import pygame as pg
from herbarium import text, wrap, frame, landscape, GOLD, PAPER, FADE
from orchard_art import young_seven
from pixel_art import crop_and_scale

OPEN = pg.Rect(79, 120, 230, 38)
import wind_records
INK = (67,39,41)
LETTERS = (
    ("O envelope bicado", "Encontrei a Josefina ciscando o bolso do seu avô. Tirei de lá seis envelopes e um punhado de milho. A galinha ficou com o milho. Você fica com as cartas.",
     "Na primeira só havia o desenho de um regador com duas pernas. Embaixo, na letra torta do Tonico, dizia “pra Zu não precisar carregar peso”.","K-7  •  PROJETO ORIGINAL LOCALIZADO. EU TINHA RODINHAS."),
    ("Uma rima de cada vez", "Seu avô ensinou o regador a andar no meio das samambaias. Pra marcar o passo, cantava “pé de lata, pé de chão”. Quando esqueceu o verso seguinte, a máquina parou.",
     "Voltei no outro dia e os dois ainda estavam lá. Sentei com eles. “Quem tem sede estende a mão.” Foi a primeira vez que o Sete me deu a dele.","K-7  •  AINDA SEI O SEGUNDO VERSO."),
    ("O troco da feira", "Um sujeito quis comprar o Sete. Ofereceu dinheiro bastante pra gente trocar o telhado. Chovia tanto que eu já dormia com uma bacia nos pés da cama.",
     "Tonico perguntou ao Sete se ele queria ir. O regador apertou a minha mão. Voltamos com três telhas usadas e um amigo.","K-7  •  REGISTRO DE COMPRA. TRÊS TELHAS E UMA BACIA MAIOR."),
    ("A colher de pau", "O alarme da fábrica tem o mesmo som da chaleira. O Sete ouviu e correu até o fogão, feito nos tempos em que ajudava a mexer a geleia de pimenta.",
     "A colher ainda tem um risco preto. Foi onde o fio dele derreteu. Tonico consertou com um pedaço do cabo do rádio. Desde então a voz do Sete pega estação de madrugada.","K-7  •  ÀS TRÊS E DEZ TOCA A VALSA DA ZU."),
    ("O balde vazio", "Nas ruínas, achei o balde que seu avô perdeu no poço. O nó continuava preso. A corda tinha sido cortada de baixo pra cima.",
     "O Sete quis descer. Mandei que esperasse. A gente ouviu uma criança assobiar duas notas e, do lado de cá, seu avô terminou a cantiga sem perceber.","K-7  •  NA FITA, AS DUAS VOZES TÊM O MESMO CHIADO."),
    ("Deixe a luz acesa", "Acendi seis lanternas na noite em que Tonico sumiu. O Sete apagou uma por uma, levou todas até o poço e virou os vidros pra baixo.",
     "Lá no fundo, outra luz piscou seis vezes. Agora entendi por que ele guardou estas cartas. Se o seu avô achar o caminho, quero que saiba quem ficou esperando.","K-7  •  TODA NOITE EU ACENDO A SÉTIMA."),
)


def draw(g,index):
    s,f=g.screen,g.menu_fonts
    shade=pg.Surface(s.get_size(),pg.SRCALPHA)
    shade.fill((13,10,24,196))
    s.blit(shade,(0,0))
    title,one,two,reply=LETTERS[index]
    frame(s,pg.Rect(160,65,960,585),GOLD,(43,29,42))
    frame(s,pg.Rect(181,86,918,391),(170,105,66),(249,221,165))
    text(s,f["small"],f"CARTAS DA VÓ ZU     /     MUNDO {index+1}     •     {index+1} DE 6",640,122,(128,62,50))
    text(s,f["h2"],title,640,163,INK)
    pg.draw.line(s,(202,143,93),(248,191),(1032,191),2)
    art=landscape("zu"+str(index),tuple(g.boss_configs[index]["accent"]))
    art=pg.transform.scale(art,(252,100))
    frame(s,pg.Rect(222,227,268,116),INK,(255,246,209))
    s.blit(art,(230,235))
    text(s,f["body"],g.boss_configs[index]["map_name"],356,377,INK,258)
    y=224
    for part in (one,two):
        for line in wrap(f["body"],part,539):
            text(s,f["body"],line,520,y,INK,539,True)
            y+=23
        y+=14
    text(s,f["hud"],"Com carinho, Vó Zu",936,446,(146,67,51))
    s.blit(crop_and_scale(young_seven(),69),(216,491))
    text(s,f["body"],reply,673,526,(135,240,207),735)
    wind_records.tabs(g,index,False)
