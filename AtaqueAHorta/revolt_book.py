"""Caderno de campo. As pistas são legíveis antes do primeiro encontro."""
from herbarium import frame, text, paragraph, landscape, button, PAPER, MINT, FADE, GOLD
from revolt import IDS, COLORS, NAMES, FORMS, reward

NOTES = {
    "boss_carrot":"Tonico amarrou uma fita na primeira raiz que brotou sozinha. Hoje ela usa a fita na testa e exige que chamem aquilo de coroa.",
    "boss_broccoli":"Cada árvore da mata guarda um nome na casca. O rei decorou todos. Na noite da revolta, fez a chamada e faltou uma muda.",
    "boss_onion":"O Barão chorou sete dias pelo pomar. No oitavo, K-7 achou um mapa das comportas desenhado com sal no fundo da bacia.",
    "boss_pepper":"O General cuidava do fogão de Tonico. Ainda apaga uma boca ao meio-dia, a única em que o velho esquentava o café.",
    "boss_potato":"Dormi à sombra de uma pedra. Quando acordei, ela tinha me levado até em casa. Reconheci as pegadas anos depois. — Tonico",
    "boss_eggplant":"Na gravação da revolta, o Lorde pede silêncio. A fita chia. Bem baixinho, alguém debaixo da terra responde pelo nome de Tonico.",
    "armored_beetle":"A primeira couraça era uma colher de chá. Tonico ainda procura a outra metade do faqueiro.",
    "healer_bee":"Carrega pólen da última flor do inverno. Tratei uma asa dela com linha de pipa. Agora ela costura um exército. — Tonico",
    "mole":"K-7 gravou pancadas sob a cama. Devolvi três com o calcanhar. Desde então, ela bate antes de entrar. — Tonico",
    "floater":"Nasciam presos ao barbante do varal. Na manhã da revolta, alguém cortou todos os nós à mesma altura.",
    "diver":"Aprendeu o rasante fugindo das andorinhas. Até hoje, ao cair, abre as folhas como quem espera ganhar asas.",
    "tank":"O primeiro guarda ficou de vigia sobre um ovo vazio. Quando a casca rachou, ele pôs a metade maior na cabeça.",
}

# Nome, tipo, relato, pista de combate.
PAGES = (
    ("HORDA • ÁCIDO","A renda da janela amanheceu cheia de furos. Segui o desenho até o canteiro. Era um aviso para tirar os pés dali. — Tonico","Marca o chão sob seus pés. Saia da poça antes de virar verde."),
    ("HORDA • BRASA","Tonico guardava o último carvão do inverno numa lata. Um dia a lata espirrou e saiu andando.","A brasa quica uma vez. Cruze por baixo dela depois do primeiro salto."),
    ("HORDA • GELO","K-7 marcou três graus abaixo de zero dentro do pote. Ao abrir a tampa, ouviu o barulho de dois patins no vidro.","Os cristais oscilam em pares. Espere que se cruzem antes de avançar."),
    ("RARA • TESOURO","Cada pinta é uma moeda do troco da feira. Tonico deixou a última de propósito, só para ver se ela voltava.","Foge ao disparar. Corte a fuga pelo flanco. Cada vitória vale mais 12 Espólios."),
    ("SECRETO • ONDA 3","Quando a Madre abriu as asas, li a carta que nunca mandei ao meu neto. Ela tinha comido até a assinatura. — Tonico","Use F no selo esquerdo da onda 3. Na meia-vida, desvie da seda e saia do ácido."),
    ("SECRETO • ONDA 5","K-7 tirou o badalo do sino. Às seis, o chão tocou sozinho. Lá embaixo, o Sineiro ensaiava com os dois punhos.","Use F no selo direito da onda 5. Fique entre os espinhos que avançam para fora."),
    ("ELITE • RESSONÂNCIA","K-7 ouviu a própria voz vindo da plantação. A cópia errou uma palavra. Onde ele dizia “volte”, ela dizia “fique”.","Além do ataque normal, solta dois ecos ondulantes. Abra distância."),
    ("ELITE • TREMOR","Tem um pedacinho do sino na barriga. A cada toque, uma raiz acorda e tenta descobrir quem chamou.","Troque de posição quando o solo pulsar. As raízes miram seu último passo."),
    ("POMAR • VARAL","Tonico marcava a altura do neto na macieira. Agora a fruta insiste em pular até o risco mais alto.","Espere o início do mergulho e use o dash para sair da trajetória."),
    ("POMAR • CANAL","Um fio de seda salvou a fita de K-7 da correnteza. O outro ainda está preso à asa de quem a puxou.","As sementes seguem curvas. Atravesse depois que o par se abrir."),
    ("POMAR • ESTUFA","O Vigia parou às seis em ponto. K-7 deu corda uma vez. Desde então, toda hora é hora de fechar a estufa.","A rajada se abre em três e volta do chão. Procure um vão lateral."),
    ("CHEFE • POMAR","Tonico gravou o próprio assobio para a Sentinela abrir a porta. K-7 guardou a melodia, mas perdeu o último sopro.","Leia o Pêndulo das Seis e espere a abertura entre as sequências."),
)
KEYS=IDS+("apple","silk","clockwork","boss_orchard")
TITLES=NAMES+("Maçã Saltadora","Mariposa do Canal","Vigia de Corda","Sentinela do Pomar")
PALETTE=COLORS+((255,120,110),(150,221,255),(255,189,99),(145,242,179))
EXTRA=[dict(id=k,name=TITLES[i],kind=kind,accent=PALETTE[i],tip=tip,behavior=lore)
       for i,(k,(kind,lore,tip)) in enumerate(zip(KEYS,PAGES))]


def habitat(k):
    if k in ("apple","silk","clockwork","boss_orchard"):
        return "Pomar  •  "+{"apple":"Varal de Luzes","silk":"Água ao Contrário","clockwork":"Estufa das Seis","boss_orchard":"Sentinela"}[k]
    if k.startswith("boss_"):
        return "Mundo "+str(list(FORMS).index(k[5:])+1)+"  •  Arena do chefe"
    if k in ("healer_bee","armored_beetle","mole"):
        return "Mundo 2 em diante  •  História"
    if k in ("abbess","bell"):
        return "História  •  Selo da onda "+("3" if k=="abbess" else "5")
    if k in ("eco","sismico"):
        return "História  •  Elites das ondas 4 e 5"
    if k in IDS:
        return "História  •  Ondas 2 a 5"
    return "História  •  Hordas dos primeiros mundos"


def draw(ui,s,f,lay,meta,mouse,entries):
    kills=meta.get("bestiary_kills",{})
    button(s,lay["filter"],f["small"],"Mostrar todas [F]" if ui.unknown_only else "Sem registro [F]",
           ui.unknown_only or lay["filter"].collidepoint(mouse))
    if not entries:
        text(s,f["h2"],"Caderno completo!",640,333,GOLD)
        text(s,f["body"],"Você registrou todas as criaturas. Pressione F para rever as fichas.",640,380,PAPER)
        return
    page=ui.bestiary_idx//12
    for offset,r in enumerate(lay["b_cards"]):
        i=page*12+offset
        if i>=len(entries):
            break
        b=entries[i]
        key=b["id"]
        c=tuple(b["accent"])
        hot=i==ui.bestiary_idx
        count=kills.get(key,0)
        frame(s,r,c if hot else (104,86,122) if r.collidepoint(mouse) else (68,56,86),
              (57,42,72) if hot else (33,27,47))
        img=ui.bestiary_icons_sm.get(key)
        if img:
            s.blit(img,img.get_rect(center=(r.x+34,r.y+53)))
        for y,font,value,color in ((23,"small",b["kind"],c),(50,"body",b["name"],PAPER),
                                   (78,"small",f"{count} derrotas" if count else "Sem registro",MINT if count else FADE)):
            text(s,f[font],value,r.x+63,r.y+y,color,r.w-73,True)
    b=entries[ui.bestiary_idx]
    k=b["id"]
    c=tuple(b["accent"])
    r=lay["detail"]
    x,y=r.centerx,r.y
    frame(s,r,c)
    s.blit(landscape(k,c),(r.x+14,y+14))
    img=ui.bestiary_icons_lg.get(k)
    if img:
        s.blit(img,img.get_rect(center=(x,y+80)))
    text(s,f["h2"],b["name"],x,y+171,c,344)
    form=FORMS.get(k.removeprefix("boss_"))
    caption="25%  •  "+form[0] if form and kills.get(k) else habitat(k)
    text(s,f["small"],caption,x,y+196,GOLD)
    paragraph(s,f["body"],NOTES.get(k,b["behavior"]),x,y+224,340,PAPER,20)
    text(s,f["small"],"COMO ENFRENTAR",x,y+317,c)
    paragraph(s,f["body"],form[1] if form else b["tip"].removeprefix("Dica: "),x,y+343,338,FADE,20)
    footer=f"Derrotas registradas  •  {kills.get(k,0)}"
    if k in KEYS:
        footer=("Recebido" if kills.get(k) else "1ª vitória")+f"  •  +{reward(k)} Espólios"
        if k in ("abbess","bell"):
            footer+=" + baú por vitória"
    text(s,f["body"],footer,x,y+426,MINT,340)
    for i,(key,title) in enumerate((("trophy_prev","I   •   A Horta"),("trophy_next","II   •   A Revolta"))):
        if ui.unknown_only:
            if i*12>=len(entries):
                continue
            title=f"{i*12+1} a {min(len(entries),12*i+12)} de {len(entries)}"
        button(s,lay[key],f["body"],title,page==i or lay[key].collidepoint(mouse))
