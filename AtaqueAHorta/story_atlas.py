"""Ícones e vinhetas em pixel art para o mapa da campanha."""
from functools import lru_cache

import pygame
from pixel_art import _render_pixel_grid

TILES = {
    "village": (
        "...............","..........OO...",".........OBO...",".......OOOOO...",
        "......ORRROO...",".....ORWRRRO...","....ORRRRRRRO..","...ORRRRRRRRRO.",
        "..OOOOOOOOOOOO.","...OBGWBOGBO...","...OBWWBOGBO...","...OBBBOOGBO...",
        "...OBGBOOGBO...","..OOOOOOOOOOO..","...............",
    ),
    "orchard": (
        "...............",".....OOOOO.....","...OOETTTEOO...","..OETTTTTEEEO..",
        ".OTTTTEETTTEEO.",".OETRRETREEEO.",".OERWROERRETO.","..OEEREEEREO...",
        "...OOETTEOO....",".....OBOBO.....",".....OBBO......",".....OBBO......",
        "...OOOBBOO.....","..OEEBOBOEEO...","..OOOOOOOOOO...",
    ),
    "fire": (
        "...............","...............","........O......",".......OO...O..",
        "......OFO..OO..","......OFFOOFO..","..O..OFFFOFFO..","..OOOFFGFFFGO..",
        "..OFFFGGGFGGO..","...OFGGWGGGO...","...OOFGGGOOO...","..OBBOOOOOBOO..",
        ".OBBBOOBBOBBOO.","..OOOOOBBOOOO..","...............",
    ),
    "mystery": (
        "...............","......OOOO.....",".....OEETTO....","....OEEETTTO...",
        "....OETTWWTO...","...OETWWTTTO...","...OTTWWTEEO...","...OTEETTEO....",
        "....OTEEEO.....",".....OEEEO.....","....OOOOOOO....","...OBBBBBBBO...",
        "...OBGGGGBBO...","....OOOOOOO....","...............",
    ),
    "proof": (
        "...............","..OOOOOOOOOO...","..OWWWWWWWWOO..","..OWCCCCCCWWO..",
        "..OWWWWWWWWWO..","..OWCWOOOWWWO..","..OWWOTTTOCWO..","..OWOTTTTOWWO..",
        "..OWWOTGOOCWO..","..OWWWOOOBOOO..","..OWWWWWWWOBO..","..OWCCCCCWOBOO.",
        "..OOOOOOOOO.OO.","...............","...............",
    ),
    "elite": (
        "...............","..OO.......OO..","..OCO.....OCO..","...OCO...OCO...",
        "....OCO.OCO....",".....OCGCO.....","....OOOGOCO....","...OFROGROFO...",
        "...OFWOROWFO...","....OFOOOFO....","....OBWWGBO....",".....OBBBO.....",
        "......OOO......","...............","...............",
    ),
    "shop": (
        "...............","....OOOOOOO....","...ORWRWRWRO...","..ORRWRWRWRRO..",
        ".ORRRWRWRWRRRO.",".OOOOOOOOOOOOO.","..OBWOROROWBO..","..OBWGGGGGWBO..",
        "..OBWOGGROWBO..","..OBBBBBBBBBO..","..OBOWWWWWOBO..","..OBOWGWWWOBO..",
        "..OOOOOOOOOOO..","...............","...............",
    ),
    "memory": (
        "...............","...............",".OOOOOO.OOOOOO.",".OWWGGWOGGWWWO.",
        ".OWBWBWOWBWGWO.",".OWWWWGOWWWWWO.",".OWGWBWOWBWBWO.",".OWWWWWOWWWWWO.",
        ".OWBWBWOWGGBWO.",".OWWWWWOWWWWWO.",".OBWWWWOWWWBBO.",".OOOBWWOWWBOOO.",
        "....OOOCOOO....",".......O.......","...............",
    ),
    "garden": (
        "...............","...OO..........","..OETOO...OOO..","...OEEEO.OETO..",
        "....OOETOETOO..","......OOEOO....",".......OEO.....",".......OEO.....",
        "....OOOOEOOO...","...OBWWWWBBO...","...OBBBBBBBO...","....OBBBBOO....",
        "....OBBBBO.....",".....OOOO......","...............",
    ),
    "forge": (
        "...............","..OO.......OO..","...OF.....FO...","....OFF.FFO....",
        ".....OFGFO.....","....OFGWGFO....","...OOOFOFOOO...","..OBWWWWWWBOO..",
        ".OOCCCCCWWCO...","...OOOOCCOO....","......OCO......","....OOOCOOO....",
        "...OBCCCCCOO...","...OOOOOOOOO...","...............",
    ),
    "roots": (
        "...............",".....OOOOO.....","...OOBBBBBOO...","..OBBOOOOBBOO..",
        "..OBOTTTOBBO...","..OBOTETOBO....","..OBOTTOBOBO...","..OBBOOBOEBO...",
        "...OBBBOEEBO...","..OEOBBBOBOO...","..OEOOEOBBOO...",".OEBOEEBOBEO...",
        ".OOOOOOOOOOOO..","...............","...............",
    ),
    "shrine": (
        "...............",".......O.......","......OTO......",".....OTWTO.....",
        "....OTWTTTO....","....OTTTCEO....",".....OCTEO.....","......OEO......",
        ".......O.......","....OOOOOOO....","...OBGGGGGBO...","...OBBBBBBBO...",
        "..OOOOOOOOOOO..","..OGGGGGGGGGO..","..OOOOOOOOOOO..",
    ),
}
COLORS = dict(O=(41,25,35), B=(158,91,56), F=(239,100,45), G=(255,211,111),
              W=(255,244,206), E=(81,157,102), T=(132,218,184), C=(114,161,171),
              R=(184,60,89))
NAMES = (("fire","mystery","proof","elite"),("shop","memory","garden","shrine"))


@lru_cache(None)
def icon(key):
    return _render_pixel_grid(TILES[key],COLORS,3)


def draw_terrain(surface, world, seed):
    """Detalhes na margem. Trabalha na grade de meia resolução do mapa."""
    import random

    rng = random.Random(seed)
    palette = (
        ((122,138,85),(94,105,65),(182,141,83)),
        ((121,147,102),(76,108,80),(163,172,112)),
        ((177,106,76),(145,81,60),(205,143,91)),
        ((167,93,72),(121,66,60),(215,123,70)),
        ((139,111,88),(104,84,79),(180,139,105)),
        ((143,115,140),(94,70,112),(185,137,146)),
    )[world]
    for left, y, width in ((43,193,125),(235,145,210),(418,250,171),(235,216,178)):
        for i in range(11):
            x=left+round(i*width/11)+rng.randint(-3,3)
            base=y+rng.randint(-7,6)
            h=rng.randint(9,22)
            if world in (2,3,4):
                pts=[(x-16,base),(x-7,base-h+5),(x,base-h),(x+7,base-h+3),(x+18,base)]
                pygame.draw.polygon(surface,palette[0],pts)
                pygame.draw.lines(surface,palette[1],False,pts,1)
                pygame.draw.line(surface,palette[2],(x-6,base-h+8),(x+9,base-h+8))
            else:
                pygame.draw.rect(surface,palette[1],(x-1,base-8,3,9))
                pygame.draw.polygon(surface,palette[0],[(x-9,base-5),(x-6,base-h+6),
                                                        (x,base-h),(x+8,base-5)])
                pygame.draw.line(surface,palette[2],(x-5,base-8),(x,base-h+3))
    for x,y in ((48,150),(326,207),(555,182),(292,252)):
        pygame.draw.rect(surface,palette[1],(x-9,y-8,19,13))
        pygame.draw.polygon(surface,palette[0],[(x-14,y-8),(x,y-19),(x+15,y-8)])
        pygame.draw.rect(surface,palette[2],(x+2,y-6,4,6))
