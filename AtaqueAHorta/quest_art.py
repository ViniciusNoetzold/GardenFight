"""Sprites e cenários das missões da Fazenda Bom Broto."""
import math
import pygame
from bosses import _make_white_flash
from pixel_art import COL_GOLD, COL_OUTLINE, _render_pixel_grid, draw_text_outlined

NAMES = ("CABO RABANETE", "DUQUE SHIITAKE", "CAVALEIRO ABÓBORA",
         "TENENTE MALAGUETA", "CAPATAZ CARÁ", "CONDESSA BETERRABA",
         "ENTITY_0x00", "MELANCIÃO")
KINDS = ("radish", "shiitake", "knight", "chili", "yam", "countess", "zero", "melon")
PALETTE = {"X": COL_OUTLINE, "W": (255, 237, 198), "G": (44, 146, 75), "L": (167, 226, 75),
           "Y": COL_GOLD, "B": (143, 78, 48), "S": (215, 150, 88), "R": (229, 52, 67),
           "P": (207, 49, 123), "V": (119, 35, 134), "A": (72, 169, 208), "C": (70, 245, 239),
           "M": (166, 80, 238), "D": (20, 80, 62), "O": (245, 123, 25)}
GRIDS = (
    """...LL..GG...
....LGGG....
..XXXXXXXX..
.XRRRRRRRRX.
XPPWWPPWWPPX
XPXXPPPPXXPX
XPPWXPPXWPPX
.XPPYYYYPPP X
..XWWXXWWX..
...XWWWWX...
....XWWX....
.....XX.....""",
    """....XXXX....
..XXSSSSXX..
.XSBWBBBSBX.
XBWBBBWBWBBX
XBBBBBBBBBBX
.XXWWWWWWXX.
..XWXWWXWX..
..XWXXXXWX..
...XWWWWX...
..XRRRRRRXX.
.XBWXSSXBRX.
..XX.XX.XX..""",
    """.....GG.....
...XXGXXX...
..XOOYOYOX..
.XOYOOYOOOX.
.XOOOOOOOOX.
.XWWXXXXWWX.
.XOOXXXXOOX.
..XOOOOOOX..
.XAAAYYAAAX.
XWAAXYYXAAWX
.XBBX..XBBX.
.XXXX..XXXX.""",
    """.....GLG....
....XRRRX...
....XAAXAX..
....XRRRX...
...XRRRX....
..XXGGGXXX..
.XRRRWWRRXGG
XRRRRRRRRXGG
XRRRXXRRRRX.
.XBBBBBBBBX.
.XXSSXXSSXX.
..XXXXXX....""",
    """....XXXX....
..XXYYYYXX..
.XYYXWWXYYX.
XOOOXYYXOOOX
.XSSBBBBBSX.
.XBXWBBWXBX.
.XBBXXXXBBX.
..XBBSSBBX..
.XSAAYAASX..
XBSAAAAAASBX
.XXBBXXBBXX.
..XXX..XXX..""",
    """..GGG.LGG...
....LGGG....
...XYYYXX...
..XPPPPPPX..
.XWXXPPXXWX.
.XPWXPPXWPX.
..XPPWWPPX..
...XVVVVX...
..XPPYYPPX..
.XPPVVVVPPX.
XVVPPVVPPVVX
.XXXXXXXXXX.""",
    """..........CC
MM.......CC.
.MMM...CCC..
..VVV.CC....
.....M......
....XMX.....
...XMMMX....
..XMCMMMX...
..XMXMMXX...
..XMMMMMX...
...XVVVX....
....XXX.....""",
    """....GGGL....
..DDLLGGDD..
.DGLDGGDLGD.
DGLDGGGGDLGD
DGLXXGGXXLGD
DGLWWGGWWLGD
DYYDGGGGDLGD
DGLYYXXGDLGD
DGLDGYYYYLGD
.DGLDGGDLYY.
..DDLLGGDD..
....DDDD....""",
)
SLICE = """RRRRRRRRRRRR
RXRRXRRRRXRR
.RRRRRRXRRR.
.WRRXXRRRRW.
..GW RRRRWG..
...GGWWGG...
.....GG....."""
PILOT = """...GGG..
....G...
...RRRR.
...XAAX.
...RRRR.
..RRRX..
.RRRX...
XXX....."""


def sprite(grid, scale):
    return _render_pixel_grid(grid.replace(" ", "").splitlines(), PALETTE, scale)


def make_cast(bosses, font):
    cast = {}
    for n, kind in enumerate(KINDS):
        frame = sprite(GRIDS[n], (8, 10, 10, 11, 10, 10, 12, 17)[n])
        if kind == "melon":
            draw_text_outlined(frame, "CAMPEÃO 1986", font, COL_GOLD, (102, 145), center=True)
            pygame.draw.circle(frame, COL_GOLD, (162, 165), 13)
        w, h = frame.get_size()
        frames = [frame, pygame.transform.scale(frame, (w+4, h-4))]
        base = bosses[n % 6]
        cast[kind] = dict(base, id=kind, pattern=kind, name=NAMES[n], frames=frames,
                          flash_frames=[_make_white_flash(f) for f in frames],
                          accent=PALETTE["RBYOSPMG"[n]], hp=(120, 155, 185, 200, 215, 235, 690, 920)[n],
                          speed=(310, 130, 190, 185, 155, 230, 210, 120)[n],
                          reward=(400+n*100 if n < 6 else 3200), attack_interval=1.35,
                          map_name=("Canteiro Zero" if n == 6 else "Pavilhão da Feira" if n == 7 else base["map_name"]))
    return cast


def paint_arena(g, world, quest):
    if quest.route == "melon":
        world.fill((64, 68, 125), special_flags=pygame.BLEND_RGB_MULT)
        pygame.draw.circle(world, (254, 229, 169), (1550, 210), 87)
        for x in range(0, g.WORLD_W, 60):
            y = 128 + int(42 * math.sin(x / 160))
            pygame.draw.polygon(world, (COL_GOLD, PALETTE["P"], PALETTE["C"])[x//60 % 3],
                                [(x, y), (x+60, y+12), (x+27, y+72)])
        for x in (90, 1470):
            pygame.draw.rect(world, (68, 43, 72), (x, 650, 360, 340))
            for i in range(6):
                pygame.draw.polygon(world, ((181, 61, 93), (225, 176, 106))[i%2],
                                    [(x+180, 468), (x+60*i, 660), (x+60*i+60, 660)])
    elif quest.route == "zero":
        if g.campaign_phase == "WAVES" and g.campaign_wave <= 2:
            world.blit(quest.negative, (0, 0))
        elif g.campaign_phase == "WAVES" and g.campaign_wave < 5:
            world.blit(g.stage_maps[(g.campaign_wave * 2) % 6], (0, 0))
        elif g.boss_alive and g._is_boss_enraged() and not quest.comfort:
            world.blit(g.stage_maps[g.boss_pattern_step % 6], (0, 0))
            world.fill((61, 28, 88), special_flags=pygame.BLEND_RGB_MULT)
        else:
            world.fill((8, 5, 18))
        t = quest.time if g.settings.get("animations_enabled", True) else 0
        for i in range(6):
            x = int(960 + 730 * math.cos(t*.26 + i*math.pi/3))
            y = int(470 + 290 * math.sin(t*.26 + i*math.pi/3))
            world.blit(g.stage_maps[i], (x, y), (450+i*84, 844, 84, 44))
            pygame.draw.line(world, (114, 53, 154), (x-14, y+45), (x+100, y+45), 3)
