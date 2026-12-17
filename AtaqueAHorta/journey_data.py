"""Marcos independentes dos três percursos da fita. Índices sempre começam em zero."""
KEYS=("dry","fair","door")
TITLES=("Poço seco","Feira das mariposas","A porta vermelha")
FOES=("Broca de barro","Mariposa de vidro","Sentinela do dial")
PRIZES=("Manivela de cobre","Broche de luar","Válvula rubra")
STAGES=(
    ("Boca do poço","Câmara da corda","Raízes gêmeas","Lodo azul","Veio de cobre","A grande comporta"),
    ("Cais das lanternas","Beco dos doces","Varal das asas","Tablado","Espelhos do rio","Balsa de seda","A última barraca"),
    ("Sinal fraco","Antena partida","Ponte do chiado","Casa das bobinas","Frequência fantasma","Relógio mudo","Sala das chaves","Transmissor"),
)
LENGTH=3100


def rounds(index,sector):
    return 3+int(sector>=2)+int(sector==len(STAGES[index])-1)


def clean(raw):
    data={}
    if isinstance(raw,dict):
        for i,key in enumerate(KEYS):
            state=raw.get(key)
            if not isinstance(state,dict):
                continue
            def bounded(name,limit):
                value=state.get(name)
                return value if type(value) is int and 0<=value<=limit else 0
            sector=bounded("sector",len(STAGES[i])-1)
            data[key]=dict(sector=sector,step=bounded("step",rounds(i,sector)),
                           relics=bounded("relics",(1<<len(STAGES[i]))-1),
                           won=state.get("won") is True)
    return data
