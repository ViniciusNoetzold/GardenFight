import math
import random
import pygame

from pixel_art import (
    COL_CREAM,
    COL_CYAN,
    COL_GOLD,
    COL_GREEN,
    COL_GREEN_LIGHT,
    COL_MUTED,
    COL_OUTLINE,
    COL_PURPLE,
    COL_RED,
    COL_RED_LIGHT,
    COL_WHITE,
    COL_WOOD_DARK,
    COL_WOOD_LIGHT,
    COL_WOOD_MID,
    _render_pixel_grid,
    draw_pixel_button,
    draw_text_outlined,
)

# --- Cores e Pesos das Raridades (estilo Hades / Seraph's Last Stand) ---
RARITY_STYLES = {
    "COMUM": {
        "color": (126, 212, 92),
        "bg": (28, 42, 26),
        "weight": 48,
        "label": "COMUM",
    },
    "RARO": {
        "color": (76, 214, 250),
        "bg": (20, 38, 52),
        "weight": 30,
        "label": "RARO",
    },
    "ÉPICO": {
        "color": (196, 114, 252),
        "bg": (40, 22, 54),
        "weight": 15,
        "label": "ÉPICO",
    },
    "LENDÁRIO": {
        "color": (255, 212, 54),
        "bg": (54, 40, 16),
        "weight": 7,
        "label": "LENDÁRIO",
    },
    "EVOLUÇÃO": {
        "color": (255, 118, 68),
        "bg": (58, 18, 28),
        "weight": 0,
        "label": "FUSÃO MÁX.",
    },
}


# --- Ícones Pixel-Art 16x16 (64x64 nativo em scale=4) ---
def _make_icon_multishot():
    # Leque de Sementes: 3 sementes em leque saindo de um clarão dourado
    grid = [
        "..OOO......OOO..",
        ".OGWGO....OLWLO.",
        ".OGGGO....OLLLO.",
        "..OGYO....OYLO..",
        "...OYO.OO.OYO...",
        "....OOOGWGOO....",
        ".....OGGGGO.....",
        "....OOOGYO......",
        "...OYYOGOOYYO...",
        "..OYWWYO.OYWWO..",
        "...OYYO...OYYO..",
        "....OO..OO..OO..",
        ".......OYYO.....",
        "......OYWWYO....",
        ".......OYYO.....",
        "........OO......",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "G": (62, 188, 72),
            "L": (132, 236, 92),
            "W": COL_WHITE,
            "Y": COL_GOLD,
        },
        4,
    )


def _make_icon_homing():
    # Semente Teleguiada: mira de precisão ciano/ouro travando em semente luminosa
    grid = [
        "......OOOO......",
        "...OOOCWWCOOO...",
        "..OCWCCCCCCWCO..",
        ".OCW...OO...WCO.",
        ".OC..OOYYOO..CO.",
        "OC..OYGGGGYO..CO",
        "OW.OYGWWWWGYO.WO",
        "OC.OYGWCCWGYO.CO",
        "OW.OYGWWWWGYO.WO",
        "OC..OYGGGGYO..CO",
        ".OC..OOYYOO..CO.",
        ".OCW...OO...WCO.",
        "..OCWCCCCCCWCO..",
        "...OOOCWWCOOO...",
        "......OOOO......",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "C": COL_CYAN,
            "W": COL_WHITE,
            "Y": COL_GOLD,
            "G": COL_GREEN_LIGHT,
        },
        4,
    )


def _make_icon_pierce():
    # Espinho Perfurante: lança diagonal cristalina atravessando anel metálico
    grid = [
        "..........OOOOO.",
        ".........OCWWWO.",
        "........OCCWWWO.",
        "..OOOO.OGCCWWO..",
        ".OSSSOOGGCCCWO..",
        "OSWWSSOGGGCCO...",
        "OSW.OOGGGYO.....",
        "OS..OGGGYO..SSO.",
        "OS.OGGGYO...SSSO",
        ".OOGGYO....OWWSO",
        "..OGYO.OOOOSSSO.",
        ".OGWO..OSSSOOO..",
        "OWWO............",
        "OWO.............",
        "OO..............",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "C": COL_CYAN,
            "W": COL_WHITE,
            "G": (72, 206, 96),
            "Y": COL_GOLD,
            "S": (152, 174, 196),
        },
        4,
    )


def _make_icon_bounce():
    # Ricochete Solar: orbe dourado quicando em zigue-zague entre duas paredes
    grid = [
        "OO............OO",
        "OAO..........OAO",
        "OAO..OOOO....OAO",
        "OAO.OYWWYO...OAO",
        "OAO.OYYYYO...OAO",
        "OAO..OOOOYYO.OAO",
        "OAO.....OYYO.OAO",
        "OAO....OYYO..OAO",
        "OAO..OOYYO...OAO",
        "OAO.OYYO.....OAO",
        "OAO.OYYOOOO..OAO",
        "OAO..OOYWWYO.OAO",
        "OAO...OYYYYO.OAO",
        "OAO....OOOO..OAO",
        "OAO..........OAO",
        "OO............OO",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "A": (224, 134, 42),
            "Y": COL_GOLD,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_heavy():
    # Pedra de Amolar: bloco cinza-azulado com lâmina afiando e faíscas
    grid = [
        "..........OOOOO.",
        ".........OSWWWO.",
        "........OSSSWO..",
        ".......OSSSWO...",
        "..OOOOOSSSWO....",
        ".OBBBBOSSWO.YY..",
        "OBLLBBOSWO.YWWY.",
        "OBBBBBOSSO..YY..",
        "OBBBBBOOOOO..Y..",
        "ODBBBBOSSSSO....",
        ".ODBBBODBBSSO...",
        "..ODBBBODBBBO...",
        "...ODBBBOOO.....",
        "....ODBBBO......",
        ".....OOOO.......",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "B": (96, 118, 146),
            "L": (146, 174, 206),
            "D": (58, 72, 92),
            "S": (184, 200, 218),
            "W": COL_WHITE,
            "Y": COL_GOLD,
        },
        4,
    )


def _make_icon_rapid():
    # Ampulheta Verde: moldura ouro/madeira com areia esmeralda fluindo
    grid = [
        "..OOOOOOOOOOOO..",
        "..OYYYYYYYYYYO..",
        "..OCCCCCCCCCCO..",
        "...OCWWGGGGCO...",
        "....OCGGGGCO....",
        ".....OCGGCO.....",
        "......OGGO......",
        "......OGGO......",
        "......OGGO......",
        ".....OCGGCO.....",
        "....OCWGGWCO....",
        "...OCGGGGGGCO...",
        "..OCCCCCCCCCCO..",
        "..OYYYYYYYYYYO..",
        "..OOOOOOOOOOOO..",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "C": (178, 224, 240),
            "W": COL_WHITE,
            "G": COL_GREEN_LIGHT,
        },
        4,
    )


def _make_icon_crit():
    # Trevo Solar: 4 folhas douradas radiantes com haste verde e gema central
    grid = [
        "...OOO....OOO...",
        "..OYYYO..OYYYO..",
        ".OYWWYYOOYYYYYO.",
        ".OYYYYYOOYYYYYO.",
        "..OYYYYWWYYYYO..",
        "...OOYYWWYYOO...",
        "..OOOYWWWWYOOO..",
        ".OYYYYWWWWYYYYO.",
        "OYWWYYWWWWYYYYYO",
        "OYYYYYYWWYYYYYYO",
        ".OYYYYOOOOYYYYO.",
        "..OOO.OGGO.OOO..",
        "......OGGO......",
        ".....OGGO.......",
        ".....OOO........",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "W": COL_WHITE,
            "G": (68, 198, 78),
        },
        4,
    )


def _make_icon_explosive():
    # Bomba de Pimenta: pimenta vermelha bojuda com pavio verde e faísca dourada
    grid = [
        "...........Y.W..",
        "....OOOO..WYYYW.",
        "...OGGGGO.OYWY..",
        "..OGGGGGGOOO....",
        "..OOORRROO......",
        "...ORWWWRRO.....",
        "..ORRWWWRRRO....",
        "..ORRRRRRRRRO...",
        "..ORRRRRRRRRO...",
        "...ORRRRRDDRO...",
        "...ORRRRRDDRO...",
        "....ORRRDDRO....",
        ".....ORRDDRO....",
        "......ORRDRO....",
        ".......OOOO.....",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "G": (64, 192, 68),
            "R": COL_RED,
            "D": (152, 22, 28),
            "W": COL_WHITE,
            "Y": COL_GOLD,
        },
        4,
    )


def _make_icon_orbitals():
    # Escudos Orbitais: núcleo solar cercado por órbita ciano e 3 mini-escudos
    grid = [
        "......OOOO......",
        ".....OCWWCO.....",
        ".....OCCDCO.....",
        "...OO.OOOO.OO...",
        "..OC........CO..",
        ".OC...OOOO...CO.",
        "OC...OYWWYO...CO",
        "OC...OYYYYO...CO",
        "OC...OYYYYO...CO",
        "OOOO..OOOO..OOOO",
        "OCWCO......OCWCO",
        "OCCDO......OCCDO",
        ".OOO...OO...OOO.",
        "....OOCCCCOO....",
        "......OOOO......",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "C": COL_CYAN,
            "D": (42, 128, 178),
            "W": COL_WHITE,
            "Y": COL_GOLD,
        },
        4,
    )


def _make_icon_lightning():
    # Fúria de Zeus: nuvem escura no topo disparando raio dourado e branco
    grid = [
        "...OOOO..OOOO...",
        "..OBBBBOOBBBBO..",
        ".OBBBBBBBBBBBBO.",
        ".OBDDDDDDDDDDBO.",
        "..OOOOOYYOOOOO..",
        "......OYYYO.....",
        ".....OYWWYO.....",
        "....OYYWYYO.....",
        "...OYYYYYYYO....",
        "....OOOOYWWYO...",
        ".......OYYYO....",
        "......OYWYO.....",
        ".....OYYYO......",
        "....OYYO........",
        "....OOO.........",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "B": (88, 108, 138),
            "D": (54, 68, 92),
            "Y": COL_GOLD,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_dash_nova():
    # Dash Explosivo: flecha supersônica ciano explodindo em onda estelar
    grid = [
        ".......OO.......",
        "......OCWO......",
        "..OO..OCCO..OO..",
        ".OCWO.OCCO.OWCO.",
        "..OCCOOWWOOCCO..",
        "...OCWWWWWWCO...",
        "OO.OCWWYYWWCO.OO",
        "OCWWWWYYYYWWWWCO",
        "OO.OCWWYYWWCO.OO",
        "...OCWWWWWWCO...",
        "..OCCOOWWOOCCO..",
        ".OCWO.OCCO.OWCO.",
        "..OO..OCCO..OO..",
        "......OCWO......",
        ".......OO.......",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "C": COL_CYAN,
            "W": COL_WHITE,
            "Y": COL_GOLD,
        },
        4,
    )


def _make_icon_jump_shot():
    # Salto Rajada: asas em chevron para cima lançando 3 sementes no ar
    grid = [
        "..OO...OO...OO..",
        ".OGWO.OYWO.OWGO.",
        ".OGGO.OYYO.OGGO.",
        "..OO...OO...OO..",
        "......OOOO......",
        ".....OGWWGO.....",
        "....OGGGGGGO....",
        "...OGGYOOYGGO...",
        "..OGGO....OGGO..",
        ".OGGO.OOOO.OGGO.",
        "..OO.OWWWWO.OO..",
        "....OWWWWWWO....",
        ".....OOOOOO.....",
        "................",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "G": COL_GREEN_LIGHT,
            "W": COL_WHITE,
            "Y": COL_GOLD,
        },
        4,
    )


def _make_icon_lifesteal():
    # Frasco de Seiva: frasco de alquimia com rolha, brilho e líquido rubi borbulhante
    grid = [
        ".....OOOOOO.....",
        ".....OBBBBO.....",
        ".....OOOOOO.....",
        "......OCCO......",
        "......OCCO......",
        "....OOOCCOOO....",
        "...OCWWCCCCCO...",
        "..OCWCRRRRRRCO..",
        "..OCWRRWRRRRCO..",
        ".OCWWRRRRRWWRCO.",
        ".OCWRRRWRRRRRCO.",
        ".OCRRRRRRRRRRCO.",
        "..OCRRRRRRRRCO..",
        "...OCCCCCCCCO...",
        "....OOOOOOOO....",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "B": (164, 102, 52),
            "C": (182, 224, 240),
            "W": COL_WHITE,
            "R": (232, 42, 78),
        },
        4,
    )


def _make_icon_magnet():
    # Ímã da Horta: ferradura vermelha com pontas prateadas e arco elétrico ciano
    grid = [
        "...CC......CC...",
        "..CWWC....CWWC..",
        ".OOOOO....OOOOO.",
        ".OSSSO....OSSSO.",
        ".OSSSO....OSSSO.",
        ".ORRRRO..ORRRRO.",
        ".ORRRRO..ORRRRO.",
        ".ORRRRO..ORRRRO.",
        ".ORRRRO..ORRRRO.",
        ".ORRRRO..ORRRRO.",
        ".ORRRRROORRRRRO.",
        "..ORRRRRRRRRRO..",
        "...ORRRRRRRRO...",
        "....OOOOOOOO....",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "R": COL_RED,
            "S": (208, 222, 236),
            "C": COL_CYAN,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_max_hp():
    # Coração Titânico: coração rubi reforçado com borda e brasão dourado
    grid = [
        "..OOOO....OOOO..",
        ".OYYYYOOOOYYYYO.",
        "OYRRRRYYYYRRRRYO",
        "OYRWWWRYYRRRRRYO",
        "OYRWWRRRRRRRRRYO",
        "OYRRRRRRRRRRRRYO",
        "OYRRRRRRRRDRRRYO",
        ".OYRRRRRRDDRRYO.",
        "..OYRRRRDDDRYO..",
        "...OYRRDDDRYO...",
        "....OYRDDRYO....",
        ".....OYDRYO.....",
        "......OYYO......",
        ".......OO.......",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "R": (236, 48, 76),
            "D": (154, 20, 42),
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_air_jump():
    # Botas Aladas: asa celestial ciano e dourada para saltos no ar
    grid = [
        "........OOOO....",
        "......OOWWWWO...",
        ".....OWWWCCCWO..",
        "....OWWCCWWWWWO.",
        "...OWWCCWCCCWO..",
        "..OWWCCWCCWO....",
        ".OYYCCWWWO......",
        ".OYYYYYYO.......",
        "..OYYYYYO.......",
        "..OYYWWYO.......",
        ".OYYYYYYYO......",
        ".OYYDDDDYO......",
        ".OYYYYYYYO......",
        ".OOOOOOOOO......",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "W": COL_WHITE,
            "C": COL_CYAN,
            "Y": COL_GOLD,
            "D": (186, 118, 28),
        },
        4,
    )


def _make_icon_regen_shield():
    # Égide de Cristal: escudo heráldico facetado de cristal ciano com borda dourada
    grid = [
        "..OOOOOOOOOOOO..",
        ".OYYYYYYYYYYYYO.",
        ".OYCCWWWWWWCCYO.",
        ".OYCWWCCCCWWCYO.",
        ".OYCWCCYYCCWCYO.",
        ".OYCCCCYYCCCCYO.",
        ".OYCCCCCCCCCCYO.",
        ".OYCCCCDDCCCCYO.",
        "..OYCCCDDDCCYO..",
        "...OYCCDDCCYO...",
        "....OYCDDCYO....",
        ".....OYCCYO.....",
        "......OYYO......",
        ".......OO.......",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "C": COL_CYAN,
            "D": (42, 138, 186),
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_super():
    # Bateria Solar: célula dourada de energia com barras luminosas e centelha
    grid = [
        "......Y..Y......",
        ".....OOOOOO.....",
        ".....OYYYYO.....",
        "...OOOOOOOOOO...",
        "...OBBBBBBBBO...",
        "...OBWWWWWWBO...",
        "...OBWYYYYWBO...",
        "...OBBBBBBBBO...",
        "...OBWYYYYWBO...",
        "...OBWYYYYWBO...",
        "...OBBBBBBBBO...",
        "...OBWYYYYWBO...",
        "...OYYYYYYYYO...",
        "...OOOOOOOOOO...",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "W": COL_WHITE,
            "B": (188, 104, 34),
        },
        4,
    )


def _make_icon_greed():
    # Coroa da Colheita: coroa real de 3 pontas douradas com gemas rubi e esmeralda
    grid = [
        ".......OO.......",
        ".OO...OYYO...OO.",
        "OYYO..OYYO..OYYO",
        "OYYO.OYYYYO.OYYO",
        "OYYYOYYYYYYOYYYO",
        "OYYYYYYYYYYYYYYO",
        "OYWYYYYWWYYYYWYO",
        "OYYYYYYYYYYYYYYO",
        "OYYYYYYYYYYYYYYO",
        "OYGGOYYRROYYGGO.",
        "OYGGOYYRROYYGGO.",
        "OYYYYYYYYYYYYYYO",
        "ODDDDDDDDDDDDDDO",
        ".OOOOOOOOOOOOOO.",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "W": COL_WHITE,
            "D": (196, 134, 18),
            "G": COL_GREEN_LIGHT,
            "R": COL_RED,
        },
        4,
    )


# --- Ícones Pixel-Art 16x16 Exclusivos das Fusões ---
def _make_icon_evo_gatling():
    # Tempestade Solar: 3 rajadas douradas/esmeralda saindo de um halo solar
    grid = [
        ".OO....OO....OO.",
        "OYWO..OYWO..OWYO",
        "OYYO..OYYO..OYYO",
        ".OGOO.OYYO.OOGO.",
        "..OGGOOGGOOGGO..",
        "...OYYYYYYYYO...",
        "..OYWWWWWWWWYO..",
        ".OYYWWYYYYWWYYO.",
        ".OYYWYYYYYYWYYO.",
        "..OYYYYYYYYYYO..",
        "...OGGGGGGGGO...",
        "..OGGGOOOOGGGO..",
        "..OOOO....OOOO..",
        "................",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "W": COL_WHITE,
            "G": COL_GREEN_LIGHT,
        },
        4,
    )


def _make_icon_evo_lance():
    # Lança Supernova: ponta de lança de plasma branco em anel flamejante
    grid = [
        ".......OO.......",
        "......OWWO......",
        "...OOOWWWWOOO...",
        "..ORROWWWWORRO..",
        ".ORFFOWWWWOFFRO.",
        "ORFFYOWWWWOWFFRO",
        "ORFYOOWWWWOOYFRO",
        "ORFYOOWWWWOOYFRO",
        ".ORFFOWWWWOFFRO.",
        "..ORROOWWWOORRO.",
        "...OO.OWWO.OOO..",
        ".....OYYYYO.....",
        "....OYYWWYYO....",
        ".....OYYYYO.....",
        "......OOOO......",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "W": COL_WHITE,
            "Y": COL_GOLD,
            "F": (255, 128, 36),
            "R": (232, 46, 62),
        },
        4,
    )


def _make_icon_evo_supernova():
    return _make_icon_evo_lance()


def _make_icon_evo_prism():
    # Ciclone Prismático: 3 lâminas prismáticas giratórias ciano/roxo/ouro
    grid = [
        "...OOOOOOO......",
        "..OCWWCCCCOO....",
        ".OCWCCOOOOCCO...",
        ".OCCO..YY..OOO..",
        "..OO..YWWY..OPO.",
        ".....YWYYWYOPWPO",
        "..OO.OYYYYOOPPPO",
        ".OPPO.OOOO.OPPPO",
        "OPWWPO....OPPO..",
        "OPPPPO...OOO....",
        ".OOOO..OYYYO....",
        "...OOOCWWCCCO...",
        "..OCCCCCCWCCO...",
        "...OOOOOOOOO....",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "C": COL_CYAN,
            "P": COL_PURPLE,
            "Y": COL_GOLD,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_evo_olympus():
    # Égide do Olimpo: escudo grego dourado coroado com raios de Zeus
    grid = [
        "..YY...OO...YY..",
        ".YWWY.OYYO.YWWY.",
        "..OYYOYYYYOYYO..",
        ".OOOOOOOOOOOOOO.",
        ".OYYYYYYYYYYYYO.",
        ".OYCCWWYYWWCCYO.",
        ".OYCWWYYYYWWCYO.",
        ".OYCCYYYYYYCCYO.",
        ".OYYCCWWWWCCYYO.",
        "..OYYCCCCCCYYO..",
        "...OYYCCCCYYO...",
        "....OYYYYYYO....",
        ".....OYYYYO.....",
        "......OOOO......",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "C": COL_CYAN,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_evo_bastion():
    return _make_icon_evo_olympus()


def _make_icon_evo_harvest():
    # Ceifa Carmesim: foice dupla sangrenta entrelaçada com espinhos e orbes rubi
    grid = [
        "..OOOOOO..OOOOO.",
        ".ORWWWRROORRWRO.",
        "ORRWOOORRORRO...",
        "ORRO.OGGOGGO....",
        ".OO..OGWWO.OO...",
        "....OOGGGORYYO..",
        "...ORWROOGORYO..",
        "...ORRROOGGYO...",
        "....OOOOGGO.....",
        ".......OGGO.OOO.",
        "......OGGOORWWRO",
        ".....OGGOORRRRRO",
        "....OGGO..OOOOO.",
        "...OOO..........",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "R": (228, 38, 72),
            "W": (255, 214, 224),
            "G": (68, 192, 74),
            "Y": COL_GOLD,
        },
        4,
    )


def _make_icon_fertilizer():
    # Adubo Ancestral: saco amarrado com terra dourada e broto verde estampado
    grid = [
        ".....OOOOOO.....",
        "....OYYGGYYO....",
        ".....OYYYYO.....",
        "....OBBBBBBO....",
        "...OBBBBBBBBO...",
        "..OBBBOOOOBBBO..",
        "..OBBOGWWGOBBO..",
        "..OBBOGGGGOBBO..",
        ".OBBBBOYYOBBBBO.",
        ".OBBBBOGGOBBBBO.",
        ".OBBBBOGGOBBBBO.",
        ".OBBBBBBBBBBBBO.",
        "..ODDDDDDDDDDO..",
        "...OOOOOOOOOO...",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "B": (156, 108, 62),
            "D": (108, 70, 36),
            "G": (82, 208, 68),
            "Y": COL_GOLD,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_auto_water():
    # Regador Místico: regador azul/ciano mágico com alça, bico e gotas
    grid = [
        "......OOOOO.....",
        ".....OCWWCCO....",
        ".....OC...CO....",
        ".OO..OC...CO....",
        "OCCO.OCCCCCOO...",
        ".OCCOCCCCCCCCO..",
        "..OCCCCCCCCWWCO.",
        "...OCCCCCCCCCCO.",
        "....OCCCCCCCCCO.",
        ".C..OCCCCCCCCO..",
        "CWC..OOOOOOOO...",
        ".C...C......C...",
        "....CWC....CWC..",
        ".....C......C...",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "C": COL_CYAN,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_evo_vortex():
    # Vórtice da Fortuna: espiral cósmica ciano-ouro giratória puxando moedas
    grid = [
        "..YY...OOOOOO...",
        ".YWWYOOCCCCCCOO.",
        "..OOOCWWWWCCCCCO",
        "....OCCOOOOOWCCO",
        "..OOCC..OYYO.CCO",
        ".OCCO..OYWWYO...",
        "OCCO..OYWWWWYO..",
        "OCCO.OCYWYYWYCO.",
        "OCCO.OCYWWWWYCO.",
        ".OCC..OYYWWYYO..",
        "..CCO..OYYYYO...",
        ".OCWO...OOOO.YY.",
        "OCCCCCCWWCCOOYWO",
        ".OOCCCCCCOO..OO.",
        "...OOOOOO.......",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "C": COL_CYAN,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_evo_meteor():
    # Cataclismo Tóxico: meteoro em chamas descendo com rastro verde tóxico e roxo
    grid = [
        ".OO...OO........",
        "OGGO.OPPO.......",
        ".OGGOOPPO.OO....",
        "..OGGOPPOOGGO...",
        "..OPPOGGOPPO....",
        "...OPPOOOYYO....",
        "....OOORFFYYO...",
        ".....ORFFWWYO...",
        "....ORFFWWWRO...",
        "....ORWWWWWRRO..",
        "....ORRWWWWRRO..",
        ".....ORRRRRRO...",
        "......OOOOOO....",
        "................",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "F": (255, 134, 34),
            "R": COL_RED,
            "W": COL_WHITE,
            "G": COL_GREEN_LIGHT,
            "P": COL_PURPLE,
        },
        4,
    )


def _make_icon_evo_eden():
    # Jardim do Éden: flor de lótus dourada/esmeralda sobre cálice cristalino
    grid = [
        "......OOOO......",
        "..OOOOGWWGOOOO..",
        ".OGGGOOGGOGGGGO.",
        ".OGWGGOGGOGGWGO.",
        "..OGGGYYYYGGGO..",
        "...OGYWWWWYGO...",
        "..OOCYYYYYYCOO..",
        ".OCWWCCCCCCWWCO.",
        "..OCCCCCCCCCCO..",
        "...OCCCCCCCCO...",
        "....OOYYYYOO....",
        ".....OYYYYO.....",
        "....OYYYYYYO....",
        ".....OOOOOO.....",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "G": COL_GREEN_LIGHT,
            "Y": COL_GOLD,
            "C": COL_CYAN,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_scythe():
    # Foice Bumerangue: lâmina curva prata-esmeralda em cabo de madeira/ouro
    grid = [
        "....OOOOOOOOO...",
        "..OOSWWWWWWWWO..",
        ".OSSWWGGGGGGGO..",
        ".OSSWOOOOOGGO...",
        ".OSSOO...OYO....",
        "..OO....OYBO....",
        ".......OYBO.....",
        "......OYBO......",
        ".....OYBO.......",
        "....OYBO........",
        "...OYBO.........",
        "..OYBO..........",
        ".OYBO...........",
        ".OOO............",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "S": (182, 206, 224),
            "G": COL_GREEN_LIGHT,
            "W": COL_WHITE,
            "Y": COL_GOLD,
            "B": (146, 88, 42),
        },
        4,
    )


def _make_icon_whip():
    # Chicote de Cipó: cipó enrolado verde com espinhos carmesim e estalo branco
    grid = [
        ".........OOOO...",
        "........OGWWWO..",
        ".......OGGWOOO..",
        "......OGGO..RO..",
        "..OOOOOGRO......",
        ".OGGGGGGO.......",
        "OGGOGGGO........",
        "OG.OGGO.RO......",
        ".OOOGGGGGO......",
        "...OOGGGGGO.....",
        "....ROOGGGRO....",
        "......OGGGO.....",
        ".....OYBO.......",
        "....OYBO........",
        "....OOO.........",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "G": COL_GREEN_LIGHT,
            "W": COL_WHITE,
            "R": COL_RED_LIGHT,
            "Y": COL_GOLD,
            "B": (132, 82, 38),
        },
        4,
    )


def _make_icon_spore():
    # Nuvem de Esporos: cogumelo roxo pontilhado liberando nuvem tóxica verde
    grid = [
        "..OOOO...OOOO...",
        ".OGGGGO.OGWWGO..",
        "OGWWGGGOOGGGGGO.",
        ".OGGGGGOOGGGGO..",
        "..OOOO...OOOO...",
        "....OOOOOOOO....",
        "..OOPPWWPPPPOO..",
        ".OPWWPPPPPPWWPO.",
        "OPPPPPWWWWPPPPPO",
        ".OOOOOOOOOOOOOO.",
        ".....OCCCCO.....",
        ".....OCCWCO.....",
        ".....OCCCCO.....",
        ".....OCCCCO.....",
        "......OOOO......",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "P": COL_PURPLE,
            "G": COL_GREEN_LIGHT,
            "W": COL_WHITE,
            "C": (224, 214, 198),
        },
        4,
    )


def _make_icon_boots():
    # Botas do Vento: bota turquesa e ouro com asa branca emplumada no calcanhar
    grid = [
        ".OO...OOOOOO....",
        "OWWO..OCCCCO....",
        "OWWWO.OCCWCO....",
        ".OWWWOOCWCCO....",
        "..OWWOCCCCCOOO..",
        "...OOCCCCCCCCCO.",
        "....OCCCCCCCCCWO",
        "....OYYYYYYYYYYO",
        "....OOOOOOOOOOOO",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "C": COL_CYAN,
            "W": COL_WHITE,
            "Y": COL_GOLD,
        },
        4,
    )


def _make_icon_thorns():
    # Armadura de Espinhos: peitoral/broquel esmeralda cravejado de espinhos bronze
    grid = [
        ".O....OOOO....O.",
        "OYO..OGGGGO..OYO",
        ".OYOOGGGGGGOOYO.",
        "..OOGGWWWWGGOO..",
        "OOOGGWGGGGWGGOOO",
        "OYYOGGGYYGGGOYYO",
        ".OOGGGYYYYGGGOO.",
        "..OGGGGYYGGGGO..",
        "OOOGGGGGGGGGGOOO",
        "OYYOGGGGGGGGOYYO",
        ".OO.OGGGGGGO.OO.",
        "....OYOOOOYO....",
        "...OYO....OYO...",
        "...OO......OO...",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "G": (64, 168, 56),
            "Y": COL_GOLD,
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_lens():
    # Lente de Aumento: lupa com aro dourado, vidro ciano brilhante e cabo madeira
    grid = [
        "...OOOOOO.......",
        "..OYYYYYYO......",
        ".OYYCCCCYYO.....",
        "OYCCWWWWCCYO....",
        "OYCWWCCCCWYO....",
        "OYCWCCCCCCYO....",
        "OYCCCCCCCCYO....",
        ".OYYCCCCYYO.....",
        "..OYYYYYYYO.....",
        "...OOOOOOOYO....",
        "........OYBO....",
        ".........OYBO...",
        "..........OYBO..",
        "...........OYBO.",
        "............OOO.",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "C": COL_CYAN,
            "W": COL_WHITE,
            "Y": COL_GOLD,
            "B": (146, 88, 42),
        },
        4,
    )


def _make_icon_bonus_heal():
    # Poção da Horta: poção rubi com rolha, folha verde e brilho branco
    grid = [
        ".....OOOOOO.....",
        "....OGOBBBBO....",
        "...OGGOOOOOO....",
        "....OO.OCCO.....",
        "......OCCO......",
        "....OOOCCOOO....",
        "...ORRRRRRRRO...",
        "..ORRWWWRRRRRO..",
        "..ORRWWRRRRRRO..",
        "..ORRRRRRRRRRO..",
        "..ORRRRRRRRDRO..",
        "...ORRRRRDDRO...",
        "....ORRRDDRO....",
        ".....OOOOOO.....",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "G": COL_GREEN_LIGHT,
            "B": (164, 102, 52),
            "C": (182, 224, 240),
            "R": (232, 42, 74),
            "D": (152, 20, 42),
            "W": COL_WHITE,
        },
        4,
    )


def _make_icon_bonus_spoils():
    # Saco de Espólios: saco dourado cheio com moedas brilhantes saindo pela boca
    grid = [
        "....OOOOOOOO....",
        "...OYYWOOYYWO...",
        "....OYYYYYYO....",
        ".....OOOOOO.....",
        "....OBYYYYBO....",
        "...OBBBBBBBBO...",
        "..OBBYYYYYYBBO..",
        ".OBBBYYWWYYBBBO.",
        ".OBBBYYYYYYBBBO.",
        ".OBBBYYDDYYBBBO.",
        ".OBBBBBBBBBBBBO.",
        "..ODDDDDDDDDDO..",
        "...OOOOOOOOOO...",
        "................",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "W": COL_WHITE,
            "B": (168, 114, 58),
            "D": (118, 74, 34),
        },
        4,
    )


def _make_icon_bonus_super():
    # Energia Solar: orbe solar radiante com raios nas 8 direções
    grid = [
        ".......OO.......",
        "..OO..OYYO..OO..",
        ".OYYO.OYYO.OYYO.",
        "..OO.OYYYYO.OO..",
        "....OYWWWWYO....",
        ".OOOYWYYYYWYOOO.",
        "OYYYWYYYYYYWYYYO",
        "OYYYWYYYYYYWYYYO",
        ".OOOYWYYYYWYOOO.",
        "....OYWWWWYO....",
        "..OO.OYYYYO.OO..",
        ".OYYO.OYYO.OYYO.",
        "..OO..OYYO..OO..",
        ".......OO.......",
        "................",
        "................",
    ]
    return _render_pixel_grid(
        grid,
        {
            "O": COL_OUTLINE,
            "Y": COL_GOLD,
            "W": COL_WHITE,
        },
        4,
    )


# --- Cartas Táticas Bônus (fallback quando todos os espaços elegíveis estão no máximo) ---
BONUS_DRAFT_CARDS = [
    {
        "id": "bonus_heal",
        "name": "Poção da Horta",
        "rarity": "COMUM",
        "is_bonus": True,
        "lines": ["Recupera +1 Coração", "imediatamente e ativa", "um Escudo protetor!"],
        "icon_fn": _make_icon_bonus_heal,
    },
    {
        "id": "bonus_spoils",
        "name": "Saco de Espólios",
        "rarity": "RARO",
        "is_bonus": True,
        "spoils_extra": 25,
        "lines": ["Ganha +25 Espólios", "extras na hora para a", "Loja da Horta!"],
        "icon_fn": _make_icon_bonus_spoils,
    },
    {
        "id": "bonus_super",
        "name": "Energia Solar",
        "rarity": "ÉPICO",
        "is_bonus": True,
        "lines": ["Carrega 100% do seu", "Especial [E] e concede", "+400 pontos bônus!"],
        "icon_fn": _make_icon_bonus_super,
    },
]


# --- Catálogo: 12 Ataques + 14 Passivas/Relíquias (Limite de 5 Ataques + 5 Passivas) ---
UPGRADE_DEFS = [
    # --- 12 ATAQUES ---
    {
        "id": "multishot",
        "category": "ATTACK",
        "name": "Leque de Sementes",
        "rarity": "RARO",
        "max_level": 5,
        "lines": ["Dispara projéteis extras", "em leque (+1 nos níveis", "1, 3 e 5) e +6% dano/2 nvs."],
        "icon_fn": _make_icon_multishot,
    },
    {
        "id": "homing",
        "category": "ATTACK",
        "name": "Semente Teleguiada",
        "rarity": "ÉPICO",
        "max_level": 5,
        "lines": ["Seus tiros curvam no ar", "buscando inimigos e", "Chefes automaticamente."],
        "icon_fn": _make_icon_homing,
    },
    {
        "id": "pierce",
        "category": "ATTACK",
        "name": "Espinho Perfurante",
        "rarity": "RARO",
        "max_level": 5,
        "lines": ["Tiros atravessam +1 alvo", "extra por nível, acertando", "fileiras de inimigos!"],
        "icon_fn": _make_icon_pierce,
    },
    {
        "id": "bounce_shots",
        "category": "ATTACK",
        "name": "Ricochete Solar",
        "rarity": "RARO",
        "max_level": 5,
        "lines": ["Tiros ricocheteiam nas", "bordas e no teto para", "acertar de volta!"],
        "icon_fn": _make_icon_bounce,
    },
    {
        "id": "explosive",
        "category": "ATTACK",
        "name": "Bomba de Pimenta",
        "rarity": "ÉPICO",
        "max_level": 5,
        "lines": ["Tiros explodem ao acertar", "causando dano em área", "nos inimigos próximos!"],
        "icon_fn": _make_icon_explosive,
    },
    {
        "id": "orbitals",
        "category": "ATTACK",
        "name": "Escudos Orbitais",
        "rarity": "ÉPICO",
        "max_level": 5,
        "lines": ["Invoca escudos giratórios", "(até 4) que bloqueiam tiros", "e cortam inimigos próximos."],
        "icon_fn": _make_icon_orbitals,
    },
    {
        "id": "lightning",
        "category": "ATTACK",
        "name": "Fúria de Zeus",
        "rarity": "LENDÁRIO",
        "max_level": 5,
        "lines": ["A cada série de acertos,", "invoca um RAIO do céu", "no inimigo ou Chefe!"],
        "icon_fn": _make_icon_lightning,
    },
    {
        "id": "dash_nova",
        "category": "ATTACK",
        "name": "Dash Explosivo",
        "rarity": "RARO",
        "max_level": 5,
        "lines": ["Usar Dash dispara rajada", "de sementes e apaga", "projéteis muito próximos!"],
        "icon_fn": _make_icon_dash_nova,
    },
    {
        "id": "jump_shot",
        "category": "ATTACK",
        "name": "Salto Rajada",
        "rarity": "COMUM",
        "max_level": 5,
        "lines": ["Cada Pulo Duplo dispara", "uma rajada tática de", "sementes para cima!"],
        "icon_fn": _make_icon_jump_shot,
    },
    {
        "id": "scythe_boomerang",
        "category": "ATTACK",
        "name": "Foice Bumerangue",
        "rarity": "RARO",
        "max_level": 5,
        "lines": ["Lança foices giratórias que", "cortam hordas na ida e", "retornam até você!"],
        "icon_fn": _make_icon_scythe,
    },
    {
        "id": "vine_whip",
        "category": "ATTACK",
        "name": "Chicote de Cipó",
        "rarity": "COMUM",
        "max_level": 5,
        "lines": ["Chicoteia os lados com cipós", "que empurram inimigos e", "destroem tiros próximos!"],
        "icon_fn": _make_icon_whip,
    },
    {
        "id": "spore_cloud",
        "category": "ATTACK",
        "name": "Nuvem de Esporos",
        "rarity": "ÉPICO",
        "max_level": 5,
        "lines": ["Solta nuvens tóxicas sobre", "grupos de inimigos dando", "dano contínuo + lentidão!"],
        "icon_fn": _make_icon_spore,
    },
    # --- 14 PASSIVAS / RELÍQUIAS ---
    {
        "id": "heavy_caliber",
        "category": "PASSIVE",
        "name": "Pedra de Amolar",
        "rarity": "COMUM",
        "max_level": 5,
        "lines": ["+14% dano em TODOS os", "ataques e tiros mais", "largos contra chefões."],
        "icon_fn": _make_icon_heavy,
    },
    {
        "id": "rapid_fire",
        "category": "PASSIVE",
        "name": "Ampulheta Verde",
        "rarity": "COMUM",
        "max_level": 5,
        "lines": ["+11% velocidade de ataque", "global (tiros, foices,", "chicotes e nuvens!)."],
        "icon_fn": _make_icon_rapid,
    },
    {
        "id": "crit_strike",
        "category": "PASSIVE",
        "name": "Trevo Solar",
        "rarity": "RARO",
        "max_level": 5,
        "lines": ["+8% chance de CRÍTICO", "e aumenta multiplicador", "crítico (+0,12x/nível)."],
        "icon_fn": _make_icon_crit,
    },
    {
        "id": "lifesteal",
        "category": "PASSIVE",
        "name": "Frasco de Seiva",
        "rarity": "ÉPICO",
        "max_level": 4,
        "lines": ["Recupera +1 coração após", "uma série de acertos", "(85 / 68 / 54 / 42 hits)."],
        "icon_fn": _make_icon_lifesteal,
    },
    {
        "id": "magnet",
        "category": "PASSIVE",
        "name": "Ímã da Horta",
        "rarity": "COMUM",
        "max_level": 4,
        "lines": ["Atrai automaticamente", "frutas, corações, poderes", "e cristais de XP!"],
        "icon_fn": _make_icon_magnet,
    },
    {
        "id": "max_hp",
        "category": "PASSIVE",
        "name": "Coração Titânico",
        "rarity": "COMUM",
        "max_level": 4,
        "lines": ["+1 Coração Máximo e", "recupera +1 coração", "imediatamente!"],
        "icon_fn": _make_icon_max_hp,
    },
    {
        "id": "regen_shield",
        "category": "PASSIVE",
        "name": "Égide de Cristal",
        "rarity": "LENDÁRIO",
        "max_level": 3,
        "lines": ["Gera um Escudo Mágico", "automaticamente a cada", "28s / 22s / 17s."],
        "icon_fn": _make_icon_regen_shield,
    },
    {
        "id": "super_boost",
        "category": "PASSIVE",
        "name": "Bateria Solar",
        "rarity": "RARO",
        "max_level": 4,
        "lines": ["Super carrega +25% mais", "rápido e lança +2 super", "sementes extras!"],
        "icon_fn": _make_icon_super,
    },
    {
        "id": "greed",
        "category": "PASSIVE",
        "name": "Coroa da Colheita",
        "rarity": "COMUM",
        "max_level": 4,
        "lines": ["+20% pontos em tudo e", "itens bônus caem com", "mais frequência do céu!"],
        "icon_fn": _make_icon_greed,
    },
    {
        "id": "fertilizer",
        "category": "PASSIVE",
        "name": "Adubo Ancestral",
        "rarity": "RARO",
        "max_level": 4,
        "lines": ["+35% crescimento nos canteiros,", "+25% poder das plantas e", "+30% Espólios ao colher!"],
        "icon_fn": _make_icon_fertilizer,
    },
    {
        "id": "auto_water",
        "category": "PASSIVE",
        "name": "Regador Místico",
        "rarity": "ÉPICO",
        "max_level": 4,
        "lines": ["Rega canteiros sozinho a cada", "7s / 5s / 3,5s / 2,5s e gera", "sementes extras!"],
        "icon_fn": _make_icon_auto_water,
    },
    {
        "id": "swift_boots",
        "category": "PASSIVE",
        "name": "Botas do Vento",
        "rarity": "COMUM",
        "max_level": 4,
        "lines": ["+10% velocidade de movimento,", "+5% altura de pulo e Dash", "recarrega 12% mais rápido!"],
        "icon_fn": _make_icon_boots,
    },
    {
        "id": "thorns_armor",
        "category": "PASSIVE",
        "name": "Armadura de Espinhos",
        "rarity": "RARO",
        "max_level": 4,
        "lines": ["+10% chance de aparar dano,", "+0,25s invulnerabilidade e", "libera explosão de espinhos!"],
        "icon_fn": _make_icon_thorns,
    },
    {
        "id": "area_lens",
        "category": "PASSIVE",
        "name": "Lente de Aumento",
        "rarity": "RARO",
        "max_level": 4,
        "lines": ["+16% tamanho e alcance em", "explosões, foices, chicote,", "nuvens e dash explosivo!"],
        "icon_fn": _make_icon_lens,
    },
    {
        "id": "air_jump",
        "category": "PASSIVE",
        "name": "Botas Aladas",
        "rarity": "RARO",
        "max_level": 3,
        "lines": ["Concede +1 Pulo no Ar!", "Acumula até 3 pulos no ar", "para manobras aéreas!"],
        "icon_fn": _make_icon_air_jump,
    },
]

# --- 8 FUSÕES ESTILO VAMPIRE SURVIVORS (6 Uniões de Ataque c/ Passiva + 2 Relíquias Supremas) ---
EVOLUTION_DEFS = [
    {
        "id": "evo_gatling_storm",
        "evo_kind": "ATTACK_UNION",
        "category": "ATTACK",
        "name": "Tempestade Solar",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "multishot",
        "partner": "homing",
        "catalyst": "rapid_fire",
        "lines": ["+2 tiros teleguiados, +22% cadência", "e a cada 4º disparo solta", "uma RAJADA DOURADA TURBO!"],
        "icon_fn": _make_icon_evo_gatling,
    },
    {
        "id": "evo_plasma_lance",
        "evo_kind": "ATTACK_UNION",
        "category": "ATTACK",
        "name": "Lança Supernova",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "pierce",
        "partner": "explosive",
        "catalyst": "heavy_caliber",
        "lines": ["+35% dano, explosões gigantes,", "tiros DESTROEM projéteis e", "críticos viram SUPERNOVA!"],
        "icon_fn": _make_icon_evo_lance,
    },
    {
        "id": "evo_prism_seeker",
        "evo_kind": "ATTACK_UNION",
        "category": "ATTACK",
        "name": "Ciclone Prismático",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "bounce_shots",
        "partner": "scythe_boomerang",
        "catalyst": "area_lens",
        "lines": ["3 Foices Prismáticas que", "ricocheteiam na arena toda e", "tiros miram alvos no rebote!"],
        "icon_fn": _make_icon_evo_prism,
    },
    {
        "id": "evo_thunder_lord",
        "evo_kind": "ATTACK_UNION",
        "category": "ATTACK",
        "name": "Égide do Olimpo",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "orbitals",
        "partner": "lightning",
        "catalyst": "regen_shield",
        "lines": ["6 Orbitais Sagrados (22 dano),", "Raios em cadeia (3 alvos) e", "Escudo regenera 30% mais rápido!"],
        "icon_fn": _make_icon_evo_olympus,
    },
    {
        "id": "evo_crimson_harvest",
        "evo_kind": "ATTACK_UNION",
        "category": "ATTACK",
        "name": "Ceifa Carmesim",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "vine_whip",
        "partner": "dash_nova",
        "catalyst": "lifesteal",
        "lines": ["Chicote 360° e Dash Carmesim", "sugam vida em área e reduzem", "em 45% os hits para curar!"],
        "icon_fn": _make_icon_evo_harvest,
    },
    {
        "id": "evo_acrobat_meteor",
        "evo_kind": "ATTACK_UNION",
        "category": "ATTACK",
        "name": "Cataclismo Tóxico",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "jump_shot",
        "partner": "spore_cloud",
        "catalyst": "thorns_armor",
        "lines": ["Pulo Duplo e Queda criam", "ONDA DE IMPACTO meteórica +", "nuvens tóxicas douradas!"],
        "icon_fn": _make_icon_evo_meteor,
    },
    {
        "id": "evo_fortune_vortex",
        "evo_kind": "PASSIVE_UNION",
        "category": "PASSIVE",
        "name": "Vórtice da Fortuna",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "magnet",
        "partner": "greed",
        "catalyst": None,
        "lines": ["Atrai TUDO na tela inteira", "e converte XP coletado em", "chuva constante de Espólios!"],
        "icon_fn": _make_icon_evo_vortex,
    },
    {
        "id": "evo_eden_bloom",
        "evo_kind": "PASSIVE_UNION",
        "category": "PASSIVE",
        "name": "Jardim do Éden",
        "rarity": "EVOLUÇÃO",
        "is_evolution": True,
        "max_level": 1,
        "primary": "fertilizer",
        "partner": "auto_water",
        "catalyst": None,
        "lines": ["Canteiros crescem +80% rápido,", "auto-regam a cada 2s e cada", "colheita devolve +1 Semente!"],
        "icon_fn": _make_icon_evo_eden,
    },
]

UPGRADE_BY_ID = {u["id"]: u for u in UPGRADE_DEFS}
EVOLUTION_BY_ID = {e["id"]: e for e in EVOLUTION_DEFS}
BONUS_BY_ID = {b["id"]: b for b in BONUS_DRAFT_CARDS}
ALL_CARDS_BY_ID = {**UPGRADE_BY_ID, **EVOLUTION_BY_ID, **BONUS_BY_ID}

# Mapeia cada ataque ou passiva às receitas de fusão em que participa
RECIPE_BY_PART = {}
for _evo in EVOLUTION_DEFS:
    RECIPE_BY_PART.setdefault(_evo["primary"], []).append(_evo)
    RECIPE_BY_PART.setdefault(_evo["partner"], []).append(_evo)
    if _evo.get("catalyst"):
        RECIPE_BY_PART.setdefault(_evo["catalyst"], []).append(_evo)


class PlayerBuild:
    """Mantém limite de 5 Ataques + 5 Passivas, Uniões (2 Ataques MÁX + Passiva) e status balanceados."""

    MAX_ATTACK_SLOTS = 5
    MAX_PASSIVE_SLOTS = 5
    MAX_SLOTS = MAX_ATTACK_SLOTS + MAX_PASSIVE_SLOTS

    def __init__(self):
        self.levels = {}
        self.evolutions = set()
        self.consumed_upgrades = set()
        self.hits_for_lifesteal = 0
        self.hits_for_lightning = 0
        self.lightning_cooldown = 0.0
        self.shot_volley_counter = 0
        self.regen_shield_timer = 0.0
        self.has_relic_air_jump = False

    def reset(self):
        self.levels.clear()
        self.evolutions.clear()
        self.consumed_upgrades.clear()
        self.hits_for_lifesteal = 0
        self.hits_for_lightning = 0
        self.lightning_cooldown = 0.0
        self.shot_volley_counter = 0
        self.regen_shield_timer = 0.0
        self.has_relic_air_jump = False

    def used_attack_slots(self):
        base_cnt = sum(1 for uid in self.levels if UPGRADE_BY_ID.get(uid, {}).get("category") == "ATTACK")
        evo_cnt = sum(1 for eid in self.evolutions if EVOLUTION_BY_ID.get(eid, {}).get("category") == "ATTACK")
        return base_cnt + evo_cnt

    def used_passive_slots(self):
        base_cnt = sum(1 for uid in self.levels if UPGRADE_BY_ID.get(uid, {}).get("category") == "PASSIVE")
        evo_cnt = sum(1 for eid in self.evolutions if EVOLUTION_BY_ID.get(eid, {}).get("category") == "PASSIVE")
        return base_cnt + evo_cnt

    def free_attack_slots(self):
        return max(0, self.MAX_ATTACK_SLOTS - self.used_attack_slots())

    def free_passive_slots(self):
        return max(0, self.MAX_PASSIVE_SLOTS - self.used_passive_slots())

    def used_slots(self):
        return self.used_attack_slots() + self.used_passive_slots()

    def free_slots(self):
        return self.free_attack_slots() + self.free_passive_slots()

    def slot_lv(self, uid):
        return self.levels.get(uid, 0)

    def is_consumed(self, uid):
        return uid in self.consumed_upgrades

    def can_pick_base(self, uid):
        cfg = UPGRADE_BY_ID.get(uid)
        if not cfg or uid in self.consumed_upgrades:
            return False
        if uid == "jump_shot" and self.lv("air_jump") <= 0 and not self.has_relic_air_jump:
            return False
        cur = self.levels.get(uid, 0)
        if cur >= cfg["max_level"]:
            return False
        if uid in self.levels:
            return True
        if cfg["category"] == "ATTACK":
            return self.free_attack_slots() > 0
        return self.free_passive_slots() > 0

    def lv(self, uid):
        if uid in EVOLUTION_BY_ID:
            return 1 if uid in self.evolutions else 0
        if uid in self.consumed_upgrades and uid in UPGRADE_BY_ID:
            return UPGRADE_BY_ID[uid]["max_level"]
        return self.levels.get(uid, 0)

    def has_evo(self, eid):
        return eid in self.evolutions

    def is_maxed(self, uid):
        cfg = UPGRADE_BY_ID.get(uid)
        if not cfg:
            return False
        return uid in self.levels and self.levels[uid] >= cfg["max_level"]

    def add(self, uid):
        if uid in EVOLUTION_BY_ID:
            evo = EVOLUTION_BY_ID[uid]
            self.evolutions.add(uid)
            # Consome apenas os dois ingredientes principais (nunca a Passiva catalisadora!)
            for part in (evo["primary"], evo["partner"]):
                self.levels.pop(part, None)
                self.consumed_upgrades.add(part)
            return 1
        cfg = UPGRADE_BY_ID.get(uid)
        if not cfg:
            return 0
        if uid in self.consumed_upgrades:
            return cfg["max_level"]
        if uid not in self.levels:
            if cfg["category"] == "ATTACK" and self.free_attack_slots() <= 0:
                return 0
            if cfg["category"] == "PASSIVE" and self.free_passive_slots() <= 0:
                return 0
        cur = self.levels.get(uid, 0)
        if cur < cfg["max_level"]:
            self.levels[uid] = cur + 1
        return self.levels[uid]

    def total_upgrades(self):
        consumed_lvs = sum(
            UPGRADE_BY_ID[u]["max_level"]
            for u in self.consumed_upgrades
            if u in UPGRADE_BY_ID
        )
        return sum(self.levels.values()) + consumed_lvs + len(self.evolutions)

    def available_evolutions(self):
        """
        Retorna fusões prontas para forjar no Baú:
        - Ataques Unidos: Ataque 1 MÁX + Ataque 2 MÁX + Passiva catalisadora Nv.1+
        - Relíquias Supremas: Passiva 1 MÁX + Passiva 2 MÁX
        """
        ready = []
        for evo in EVOLUTION_DEFS:
            if evo["id"] in self.evolutions:
                continue
            if not (self.is_maxed(evo["primary"]) and self.is_maxed(evo["partner"])):
                continue
            cat_id = evo.get("catalyst")
            if cat_id and self.lv(cat_id) < 1:
                continue
            ready.append(evo)
        return ready

    def near_evolution_hints(self):
        """Retorna dicas de fusões em andamento para exibir na tela de Pausa."""
        hints = []
        for evo in EVOLUTION_DEFS:
            if evo["id"] in self.evolutions:
                continue
            p_id, s_id = evo["primary"], evo["partner"]
            cat_id = evo.get("catalyst")
            p_lv, s_lv = self.slot_lv(p_id), self.slot_lv(s_id)
            cat_lv = self.lv(cat_id) if cat_id else 1
            if p_lv > 0 or s_lv > 0 or (cat_id and cat_lv > 0):
                p_cfg = UPGRADE_BY_ID[p_id]
                s_cfg = UPGRADE_BY_ID[s_id]
                cat_ok = (cat_id is None) or (cat_lv >= 1)
                ready = self.is_maxed(p_id) and self.is_maxed(s_id) and cat_ok
                cat_txt = f" + {UPGRADE_BY_ID[cat_id]['name']} ({'OK' if cat_ok else '0/1'})" if cat_id else ""
                hints.append(
                    {
                        "evo": evo,
                        "primary_txt": f"{p_cfg['name']} {p_lv}/{p_cfg['max_level']}",
                        "partner_txt": f"{s_cfg['name']} {s_lv}/{s_cfg['max_level']}",
                        "cat_txt": cat_txt,
                        "ready": ready,
                        "progress": (p_lv / p_cfg["max_level"]) + (s_lv / s_cfg["max_level"]) + (0.45 if (cat_id and cat_ok) else 0.0),
                    }
                )
        hints.sort(key=lambda x: (-int(x["ready"]), -x["progress"]))
        return hints

    # --- Propriedades derivadas (balanceadas p/ 5 Ataques + 5 Passivas!) ---
    @property
    def shot_count(self):
        lv = self.lv("multishot")
        base = 1 + (1 if lv >= 1 else 0) + (1 if lv >= 3 else 0) + (1 if lv >= 5 else 0)
        if self.has_evo("evo_gatling_storm"):
            base += 2
        return base

    @property
    def shot_damage(self):
        mult = 1.0 + 0.14 * self.lv("heavy_caliber") + 0.06 * (self.lv("multishot") // 2)
        if self.has_evo("evo_plasma_lance"):
            mult *= 1.35
        return int(round(10 * mult))

    @property
    def fire_interval_mult(self):
        speed = 1.0 + 0.11 * self.lv("rapid_fire")
        if self.has_evo("evo_gatling_storm"):
            speed *= 1.22
        return 1.0 / speed

    @property
    def crit_chance(self):
        base = 0.08 * self.lv("crit_strike")
        if self.has_evo("evo_plasma_lance"):
            base += 0.12
        return min(0.60, base)

    @property
    def crit_mult(self):
        return 1.65 + 0.12 * self.lv("crit_strike") + (0.35 if self.has_evo("evo_plasma_lance") else 0.0)

    @property
    def homing_strength(self):
        lv = self.lv("homing")
        if lv <= 0:
            return 0.0
        base = 3.4 + 1.8 * (lv - 1)
        if self.has_evo("evo_gatling_storm"):
            base += 2.8
        if self.has_evo("evo_prism_seeker"):
            base += 2.6
        return base

    @property
    def pierce_count(self):
        base = self.lv("pierce")
        if self.has_evo("evo_plasma_lance"):
            base += 2
        return base

    @property
    def bounce_count(self):
        base = self.lv("bounce_shots")
        if self.has_evo("evo_prism_seeker"):
            base += 2
        return base

    @property
    def area_mult(self):
        return 1.0 + 0.16 * self.lv("area_lens")

    @property
    def explosive_radius(self):
        lv = self.lv("explosive")
        if lv <= 0:
            return 0
        base_r = 92 if self.has_evo("evo_plasma_lance") else (40 + 11 * (lv - 1))
        return int(round(base_r * self.area_mult))

    @property
    def orbital_count(self):
        if self.has_evo("evo_thunder_lord"):
            return 6
        return {0: 0, 1: 1, 2: 2, 3: 2, 4: 3, 5: 4}.get(self.lv("orbitals"), 4)

    @property
    def orbital_damage(self):
        if self.has_evo("evo_thunder_lord"):
            return 22
        lv = self.lv("orbitals")
        return 10 + 2 * max(0, lv - 1)

    @property
    def lightning_every_n(self):
        l = self.lv("lightning")
        if l <= 0:
            return 0
        if self.has_evo("evo_thunder_lord"):
            return 5
        return {1: 13, 2: 11, 3: 9, 4: 8, 5: 7}.get(l, 7)

    @property
    def lightning_damage(self):
        base = 22 + 9 * max(0, self.lv("lightning") - 1)
        if self.has_evo("evo_thunder_lord"):
            base = int(round(base * 1.40))
        return int(round(base * (1.0 + 0.10 * self.lv("heavy_caliber"))))

    @property
    def lifesteal_hits_needed(self):
        l = self.lv("lifesteal")
        if l <= 0:
            return 0
        base = {1: 85, 2: 68, 3: 54, 4: 42}.get(l, 42)
        if self.has_evo("evo_crimson_harvest"):
            base = max(20, int(round(base * 0.55)))
        return base

    @property
    def magnet_radius(self):
        if self.has_evo("evo_fortune_vortex"):
            return 2000
        l = self.lv("magnet")
        return 0 if l == 0 else int(round((140 + 70 * (l - 1)) * self.area_mult))

    @property
    def move_speed_mult(self):
        return 1.0 + 0.10 * self.lv("swift_boots")

    @property
    def dash_cd_mult(self):
        return max(0.50, 1.0 - 0.12 * self.lv("swift_boots"))

    @property
    def jump_vel_mult(self):
        return 1.0 + 0.05 * self.lv("swift_boots")

    @property
    def thorns_block_chance(self):
        return 0.10 * self.lv("thorns_armor")

    @property
    def thorns_invuln_bonus(self):
        return 0.25 * self.lv("thorns_armor")

    @property
    def scythe_interval(self):
        lv = self.lv("scythe_boomerang")
        if lv <= 0:
            return 0.0
        base = max(1.15, 2.55 - 0.25 * (lv - 1))
        if self.has_evo("evo_prism_seeker"):
            base *= 0.78
        return max(0.85, base * self.fire_interval_mult)

    @property
    def whip_interval(self):
        lv = self.lv("vine_whip")
        if lv <= 0:
            return 0.0
        base = max(0.95, 2.10 - 0.22 * (lv - 1))
        if self.has_evo("evo_crimson_harvest"):
            base *= 0.80
        return max(0.65, base * self.fire_interval_mult)

    @property
    def spore_interval(self):
        lv = self.lv("spore_cloud")
        if lv <= 0:
            return 0.0
        base = max(1.50, 3.20 - 0.30 * (lv - 1))
        if self.has_evo("evo_acrobat_meteor"):
            base *= 0.82
        return max(1.10, base * self.fire_interval_mult)

    @property
    def garden_growth_mult(self):
        mult = 1.0 + 0.35 * self.lv("fertilizer")
        if self.has_evo("evo_eden_bloom"):
            mult *= 1.80
        return mult

    @property
    def garden_power_mult(self):
        mult = 1.0 + 0.25 * self.lv("fertilizer")
        if self.has_evo("evo_eden_bloom"):
            mult *= 1.55
        return mult

    @property
    def garden_harvest_spoils_mult(self):
        mult = 1.0 + 0.30 * self.lv("fertilizer")
        if self.has_evo("evo_eden_bloom"):
            mult *= 1.60
        return mult

    @property
    def auto_water_interval(self):
        if self.has_evo("evo_eden_bloom"):
            return 2.0
        return {0: 0.0, 1: 7.0, 2: 5.0, 3: 3.5, 4: 2.5}.get(self.lv("auto_water"), 2.5)

    @property
    def garden_range_mult(self):
        mult = 1.0 + 0.18 * self.lv("auto_water")
        if self.has_evo("evo_eden_bloom"):
            mult *= 1.35
        return mult

    @property
    def score_mult(self):
        return 1.0 + 0.20 * self.lv("greed")

    @property
    def super_charge_mult(self):
        base = 1.0 + 0.25 * self.lv("super_boost")
        if self.has_evo("evo_thunder_lord"):
            base *= 1.30
        return base

    @property
    def super_extra_shots(self):
        return 2 * self.lv("super_boost")

    @property
    def regen_shield_interval(self):
        l = self.lv("regen_shield")
        if l <= 0:
            return 0.0
        base = {1: 28.0, 2: 22.0, 3: 17.0}.get(l, 17.0)
        if self.has_evo("evo_thunder_lord"):
            base *= 0.70
        return base

    def roll_choices(self, count=3, rare_luck_mult=1.0, guarantee_evo=False):
        """
        Sorteia até 3 cartas base respeitando 5 Ataques + 5 Passivas e banimento pós-fusão.
        Evoluções/Fusões NÃO aparecem no draft normal — apenas ao abrir um Baú!
        """
        chosen = []
        available = [u for u in UPGRADE_DEFS if self.can_pick_base(u["id"])]
        while len(chosen) < count and available:
            weights = []
            for u in available:
                uid = u["id"]
                w = float(RARITY_STYLES[u["rarity"]]["weight"])
                if u["rarity"] != "COMUM" and rare_luck_mult > 1.0:
                    w *= rare_luck_mult
                cur_lv = self.slot_lv(uid)
                if cur_lv > 0:
                    w *= 1.75
                for evo in RECIPE_BY_PART.get(uid, ()):
                    if evo["id"] in self.evolutions:
                        continue
                    cat_id = evo.get("catalyst")
                    if uid == cat_id:
                        has_p = self.slot_lv(evo["primary"]) > 0
                        has_s = self.slot_lv(evo["partner"]) > 0
                        if has_p and has_s:
                            w *= 3.4
                        elif has_p or has_s:
                            w *= 2.2
                    else:
                        other_id = evo["partner"] if evo["primary"] == uid else evo["primary"]
                        if self.is_maxed(other_id):
                            w *= 3.0
                        elif self.slot_lv(other_id) > 0:
                            w *= 2.3
                weights.append(w)
            pick = random.choices(available, weights=weights, k=1)[0]
            chosen.append(pick)
            available.remove(pick)

        bonus_pool = list(BONUS_DRAFT_CARDS)
        while len(chosen) < count and bonus_pool:
            pick = bonus_pool.pop(0)
            chosen.append(pick)
        return chosen


class UpgradeDraftUI:
    """Tela de escolha de 3 cartas estilo Vampire Survivors com 5 Ataques + 5 Passivas e receitas de união."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.icons = {u["id"]: u["icon_fn"]() for u in UPGRADE_DEFS}
        for e in EVOLUTION_DEFS:
            self.icons[e["id"]] = e["icon_fn"]()
        for b in BONUS_DRAFT_CARDS:
            self.icons[b["id"]] = b["icon_fn"]()
        self.hover_vals = [0.0, 0.0, 0.0]

    def get_card_rects(self, num_cards):
        card_w, card_h = 284, 390
        gap = 28
        total_w = num_cards * card_w + max(0, num_cards - 1) * gap
        start_x = (self.width - total_w) // 2
        y = 136
        return [pygame.Rect(start_x + i * (card_w + gap), y, card_w, card_h) for i in range(num_cards)]

    def get_reroll_rect(self):
        return pygame.Rect(self.width // 2 - 135, 540, 270, 42)

    def update(self, dt, choices, mouse_pos):
        rects = self.get_card_rects(len(choices))
        for i in range(len(choices)):
            target = 1.0 if rects[i].collidepoint(mouse_pos) else 0.0
            self.hover_vals[i] += (target - self.hover_vals[i]) * min(1.0, dt * 16.0)

    def _get_synergy_hint(self, upg, build):
        """Retorna (texto_dica, cor) destacando Uniões (Ataque+Ataque+Passiva) ou Relíquias."""
        uid = upg["id"]
        for evo in RECIPE_BY_PART.get(uid, ()):
            if evo["id"] in build.evolutions:
                continue
            cat_id = evo.get("catalyst")
            if uid == cat_id:
                p_max = build.is_maxed(evo["primary"])
                s_max = build.is_maxed(evo["partner"])
                if p_max and s_max:
                    return (f"LIBERA BAÚ -> {evo['name'].upper()}!", COL_GOLD)
                if build.slot_lv(evo["primary"]) > 0 or build.slot_lv(evo["partner"]) > 0:
                    return (f"CATALISA: {evo['name'].upper()}", COL_CYAN)
                return ("RELÍQUIA CATALISADORA DE FUSÃO", (180, 224, 245))

            other_id = evo["partner"] if evo["primary"] == uid else evo["primary"]
            if other_id in build.consumed_upgrades:
                continue
            other_cfg = UPGRADE_BY_ID[other_id]
            next_lv = build.slot_lv(uid) + 1
            cat_ok = (cat_id is None) or (build.lv(cat_id) >= 1)
            if build.is_maxed(other_id) and next_lv >= upg["max_level"] and cat_ok:
                return (f"MÁX! BAÚ -> {evo['name'].upper()}", COL_GOLD)
            if cat_id:
                if build.slot_lv(other_id) > 0:
                    return (f"UNIÃO: {other_cfg['name']} (+PAS)", COL_GREEN_LIGHT)
                return (f"FUNDE c/ {other_cfg['name']} (+PAS)", (224, 198, 128))
            if build.slot_lv(other_id) > 0:
                return (f"FUNDE c/ {other_cfg['name']} (Baú!)", COL_GREEN_LIGHT)
            return (f"FUNDE c/ {other_cfg['name']} (MÁX)", (224, 198, 128))
        return None

    def _draw_slots_strip(self, surface, build, fonts):
        """Desenha os 5 espaços de Ataque (esq.) e 5 de Passiva (dir.) acima do rodapé."""
        slot_w, slot_h = 58, 52
        gap = 6
        grp_w = 5 * slot_w + 4 * gap
        mid_gap = 46
        total_w = grp_w * 2 + mid_gap
        sx_atk = (self.width - total_w) // 2
        sx_pas = sx_atk + grp_w + mid_gap
        lbl_y = 594
        sy = 612

        draw_text_outlined(
            surface,
            f"ATAQUES ({build.used_attack_slots()}/{build.MAX_ATTACK_SLOTS})",
            fonts["small"],
            (255, 168, 96),
            (sx_atk + grp_w // 2, lbl_y),
            center=True,
            offset=1,
        )
        draw_text_outlined(
            surface,
            f"PASSIVAS ({build.used_passive_slots()}/{build.MAX_PASSIVE_SLOTS})",
            fonts["small"],
            COL_CYAN,
            (sx_pas + grp_w // 2, lbl_y),
            center=True,
            offset=1,
        )

        atk_entries = [("EVO", e) for e in sorted(build.evolutions) if EVOLUTION_BY_ID[e]["category"] == "ATTACK"]
        atk_entries += [("BASE", u) for u in build.levels if UPGRADE_BY_ID[u]["category"] == "ATTACK"]
        pas_entries = [("EVO", e) for e in sorted(build.evolutions) if EVOLUTION_BY_ID[e]["category"] == "PASSIVE"]
        pas_entries += [("BASE", u) for u in build.levels if UPGRADE_BY_ID[u]["category"] == "PASSIVE"]

        for base_x, entries, empty_lbl in ((sx_atk, atk_entries, "ATQ"), (sx_pas, pas_entries, "PAS")):
            for i in range(5):
                r = pygame.Rect(base_x + i * (slot_w + gap), sy, slot_w, slot_h)
                if i < len(entries):
                    kind, cid = entries[i]
                    if kind == "EVO":
                        pygame.draw.rect(surface, (52, 24, 18), r)
                        pygame.draw.rect(surface, COL_OUTLINE, r, 3)
                        pygame.draw.rect(surface, COL_GOLD, r.inflate(-4, -4), 2)
                        spr = pygame.transform.scale(self.icons[cid], (32, 32))
                        surface.blit(spr, spr.get_rect(center=(r.centerx, r.top + 18)))
                        draw_text_outlined(surface, "MÁX!", fonts["small"], COL_GOLD, (r.centerx, r.top + 42), center=True, offset=1)
                    else:
                        cfg = UPGRADE_BY_ID[cid]
                        lv = build.slot_lv(cid)
                        maxed = lv >= cfg["max_level"]
                        rc = COL_GOLD if maxed else RARITY_STYLES[cfg["rarity"]]["color"]
                        pygame.draw.rect(surface, (28, 22, 34), r)
                        pygame.draw.rect(surface, COL_OUTLINE, r, 3)
                        pygame.draw.rect(surface, rc, r.inflate(-4, -4), 2)
                        spr = pygame.transform.scale(self.icons[cid], (32, 32))
                        surface.blit(spr, spr.get_rect(center=(r.centerx, r.top + 18)))
                        lv_lbl = "MÁX" if maxed else f"{lv}/{cfg['max_level']}"
                        draw_text_outlined(
                            surface,
                            lv_lbl,
                            fonts["small"],
                            COL_GREEN_LIGHT if maxed else COL_CREAM,
                            (r.centerx, r.top + 42),
                            center=True,
                            offset=1,
                        )
                else:
                    pygame.draw.rect(surface, (18, 15, 24), r)
                    pygame.draw.rect(surface, COL_OUTLINE, r, 2)
                    pygame.draw.rect(surface, (54, 48, 66), r.inflate(-4, -4), 1)
                    draw_text_outlined(surface, empty_lbl, fonts["small"], (102, 96, 118), r.center, center=True, offset=1)

    def draw(
        self,
        surface,
        choices,
        build,
        title_text,
        subtitle_text,
        rerolls_left,
        fonts,
        mouse_pos=None,
        animations_enabled=True,
    ):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((10, 8, 14, 200))
        surface.blit(dim, (0, 0))

        t = pygame.time.get_ticks() / 1000.0
        draw_text_outlined(surface, title_text, fonts["title"], COL_GOLD, (self.width // 2, 52), center=True)
        draw_text_outlined(surface, subtitle_text, fonts["body"], COL_CREAM, (self.width // 2, 92), center=True, offset=1)

        rects = self.get_card_rects(len(choices))
        mouse = mouse_pos if mouse_pos is not None else pygame.mouse.get_pos()

        for i, upg in enumerate(choices):
            hv = self.hover_vals[i]
            is_evo = bool(upg.get("is_evolution", False))
            is_bonus = bool(upg.get("is_bonus", False))
            rarity = RARITY_STYLES[upg["rarity"]]
            col = rarity["color"]
            bg = rarity["bg"]

            bob = math.sin(t * 2.8 + i * 1.4) * (4.0 if is_evo else 2.5) if animations_enabled else 0.0
            lift = hv * 12.0
            rect = rects[i].move(0, int(round(bob - lift)))

            if hv > 0.15 or upg["rarity"] in ("LENDÁRIO", "ÉPICO", "EVOLUÇÃO"):
                pulse = (math.sin(t * 5.0) * 0.5 + 0.5) if (is_evo and animations_enabled) else 0.0
                glow_pad = int(12 + hv * 8 + pulse * 6)
                glow = pygame.Surface((rect.width + glow_pad * 2, rect.height + glow_pad * 2), pygame.SRCALPHA)
                alpha = int((85 if is_evo else 52) + hv * 90 + pulse * 40)
                glow_col = COL_GOLD if (is_evo and int(t * 4) % 2 == 0) else col
                pygame.draw.rect(glow, (*glow_col, min(220, alpha)), glow.get_rect(), border_radius=10)
                surface.blit(glow, (rect.left - glow_pad, rect.top - glow_pad))

            pygame.draw.rect(surface, (8, 6, 8), rect.move(0, 8))
            pygame.draw.rect(surface, bg, rect)
            top_bar = pygame.Rect(rect.left + 4, rect.top + 4, rect.width - 8, 34)
            pygame.draw.rect(surface, (34, 14, 18) if is_evo else (18, 14, 18), top_bar)
            pygame.draw.line(surface, COL_GOLD if is_evo else col, (top_bar.left, top_bar.bottom), (top_bar.right, top_bar.bottom), 2)

            pygame.draw.rect(surface, COL_OUTLINE, rect, 4)
            pygame.draw.rect(surface, COL_GOLD if is_evo else col, rect.inflate(-6, -6), 3)

            if is_evo:
                top_lbl = rarity["label"]
            elif is_bonus:
                top_lbl = f"BÔNUS • {rarity['label']}"
            else:
                cat_tag = "ATAQUE" if upg.get("category") == "ATTACK" else "PASSIVA"
                top_lbl = f"{cat_tag} • {rarity['label']}"
            draw_text_outlined(surface, top_lbl, fonts["small"], COL_GOLD if is_evo else col, (rect.left + 12, top_bar.top + 8), offset=1)
            draw_text_outlined(surface, f"[{i + 1}]", fonts["hud"], COL_WHITE, (rect.right - 36, top_bar.top + 6), offset=1)

            icon_box = pygame.Rect(rect.centerx - 42, rect.top + 48, 84, 84)
            pygame.draw.rect(surface, (28, 12, 16) if is_evo else (18, 14, 16), icon_box)
            pygame.draw.rect(surface, (52, 26, 30) if is_evo else (32, 26, 34), icon_box.inflate(-6, -6), 1)
            pygame.draw.rect(surface, COL_GOLD if is_evo else col, icon_box, 2)
            for cx, cy in ((icon_box.left + 3, icon_box.top + 3), (icon_box.right - 6, icon_box.top + 3), (icon_box.left + 3, icon_box.bottom - 6), (icon_box.right - 6, icon_box.bottom - 6)):
                pygame.draw.rect(surface, COL_GOLD if is_evo else col, (cx, cy, 3, 3))
            icon_spr = self.icons[upg["id"]]
            icon_big = icon_spr if icon_spr.get_size() == (64, 64) else pygame.transform.scale(icon_spr, (64, 64))
            surface.blit(icon_big, icon_big.get_rect(center=icon_box.center))

            draw_text_outlined(surface, upg["name"], fonts["btn"], COL_GOLD if is_evo else COL_WHITE, (rect.centerx, rect.top + 154), center=True, offset=1)

            if is_evo:
                p_name = UPGRADE_BY_ID[upg["primary"]]["name"]
                s_name = UPGRADE_BY_ID[upg["partner"]]["name"]
                draw_text_outlined(
                    surface,
                    f"{p_name} + {s_name}",
                    fonts["small"],
                    (255, 214, 146),
                    (rect.centerx, rect.top + 180),
                    center=True,
                    offset=1,
                )
            elif is_bonus:
                draw_text_outlined(surface, "BÔNUS TÁTICO", fonts["small"], COL_CYAN, (rect.centerx, rect.top + 180), center=True, offset=1)
            else:
                cur_lv = build.slot_lv(upg["id"])
                lv_txt = f"NOVO! (NV. 1/{upg['max_level']})" if cur_lv == 0 else f"NV. {cur_lv} -> NV. {cur_lv + 1}/{upg['max_level']}"
                draw_text_outlined(surface, lv_txt, fonts["small"], COL_GOLD, (rect.centerx, rect.top + 180), center=True, offset=1)

            for li, line in enumerate(upg["lines"]):
                draw_text_outlined(surface, line, fonts["small"], COL_CREAM, (rect.centerx, rect.top + 212 + li * 21), center=True, offset=1)

            syn_box = pygame.Rect(rect.left + 12, rect.bottom - 86, rect.width - 24, 26)
            if is_evo:
                pygame.draw.rect(surface, (52, 22, 14), syn_box)
                pygame.draw.rect(surface, COL_GOLD, syn_box, 1)
                draw_text_outlined(surface, ">> EVOLUÇÃO DE NÍVEL MÁXIMO <<", fonts["small"], COL_GOLD, syn_box.center, center=True, offset=1)
            elif not is_bonus:
                hint = self._get_synergy_hint(upg, build)
                if hint is not None:
                    h_txt, h_col = hint
                    pygame.draw.rect(surface, (20, 16, 22), syn_box)
                    pygame.draw.rect(surface, h_col, syn_box, 1)
                    draw_text_outlined(surface, h_txt, fonts["small"], h_col, syn_box.center, center=True, offset=1)

            foot = pygame.Rect(rect.left + 18, rect.bottom - 46, rect.width - 36, 30)
            foot_accent = COL_GOLD if is_evo else col
            pygame.draw.rect(surface, foot_accent if (hv > 0.4 or is_evo) else (34, 28, 30), foot)
            pygame.draw.rect(surface, COL_OUTLINE, foot, 2)
            ft_col = COL_OUTLINE if (hv > 0.4 or is_evo) else foot_accent
            foot_lbl = "EVOLUIR BUILD!" if is_evo else "ESCOLHER"
            draw_text_outlined(surface, foot_lbl, fonts["small"], ft_col, foot.center, center=True, offset=0 if (hv > 0.4 or is_evo) else 1)

        rr = self.get_reroll_rect()
        rr_lbl = f"TROCAR CARTAS ({rerolls_left}) [R]" if rerolls_left > 0 else "SEM TROCAS RESTANTES"
        draw_pixel_button(
            surface,
            rr,
            rr_lbl,
            fonts["hud"],
            hovered=rr.collidepoint(mouse),
            style="cyan",
            disabled=rerolls_left <= 0,
        )

        # Tira dividida 5 Ataques + 5 Passivas
        self._draw_slots_strip(surface, build, fonts)

        foot_bar = pygame.Rect(self.width // 2 - 380, self.height - 38, 760, 26)
        ready_evos = build.available_evolutions()
        pygame.draw.rect(surface, (38, 24, 14) if ready_evos else (16, 12, 18), foot_bar)
        pygame.draw.rect(surface, COL_GOLD if ready_evos else COL_WOOD_MID, foot_bar, 2 if ready_evos else 1)
        if ready_evos:
            foot_msg = f"FUSÃO PRONTA ({ready_evos[0]['name'].upper()})! PEGUE UM BAÚ PARA FUNDIR!  |  [1/2/3]"
            foot_col = COL_GOLD
        else:
            foot_msg = (
                f"Ataques: {build.used_attack_slots()}/{build.MAX_ATTACK_SLOTS}  •  "
                f"Passivas: {build.used_passive_slots()}/{build.MAX_PASSIVE_SLOTS}  •  "
                f"Fusões: {len(build.evolutions)}  •  Só no BAÚ! | [1/2/3]"
            )
            foot_col = COL_CREAM
        draw_text_outlined(
            surface,
            foot_msg,
            fonts["small"],
            foot_col,
            foot_bar.center,
            center=True,
            offset=1,
        )

        hover_any = any(r.collidepoint(mouse) for r in rects) or (rerolls_left > 0 and rr.collidepoint(mouse))
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hover_any else pygame.SYSTEM_CURSOR_ARROW)
