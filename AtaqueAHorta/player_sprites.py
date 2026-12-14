import pygame


# Catálogo oficial de skins do personagem (todas com visuais únicos de casaco/chapéu + projétil exclusivo)
PLAYER_SKINS = [
    {
        "id": "classic",
        "name": "Clássico",
        "tag": "ORIGINAL",
        "desc": "O visual clássico do defensor da horta: camiseta vermelha, jeans e botas.",
        "accent": (228, 72, 54),
        "hat": None,
        "coat": None,
        "colors": {},
        "projectile": {
            "kind": "seed",
            "name": "Semente Viva",
            "attack_style": "standard",
            "effect": "Tiro equilibrado rápido e confiável da horta.",
            "damage_mult": 1.0,
            "speed_mult": 1.02,
            "pierce_bonus": 0,
            "bounce_bonus": 0,
            "homing_bonus": 0.0,
            "crit_bonus": 0.0,
            "splash_radius": 0,
            "slow_duration": 0.0,
            "knockback": 0.0,
            "spoils_mult": 1.0,
            "spin_speed": 0.0,
            "colors": [(164, 246, 112), (244, 250, 232)],
        },
        "ultimate": {
            "id": "heal_aura",
            "name": "Bênção da Horta",
            "desc": "Cura +2 Corações com onda verde em área, limpa tiros e empurra pragas!",
            "color": (118, 246, 128),
        },
        "synergy": {"name": "Raiz Firme", "desc": "Curas concedem +15% de carga no Ultimate!"},
    },
    {
        "id": "straw_farmer",
        "name": "Chapéu de Palha",
        "tag": "CHAPÉU + COLETE",
        "desc": "Chapéu de palha largo com fita vermelha e colete rústico de fazendeiro.",
        "accent": (244, 200, 74),
        "hat": "straw",
        "coat": "farmer_vest",
        "colors": {
            "shirt": (152, 92, 46),
            "shirt_d": (110, 62, 28),
            "pants": (34, 72, 128),
            "pants_d": (22, 48, 90),
            "boot": (96, 46, 20),
            "boot_d": (64, 28, 12),
            "spark": (255, 226, 98),
        },
        "projectile": {
            "kind": "rake",
            "name": "Ancinho Bumerangue",
            "attack_style": "boomerang",
            "effect": "Atira ancinhos giratórios que vão e voltam perfurando pragas!",
            "damage_mult": 1.18,
            "speed_mult": 0.92,
            "pierce_bonus": 2,
            "bounce_bonus": 0,
            "homing_bonus": 0.0,
            "crit_bonus": 0.04,
            "splash_radius": 0,
            "slow_duration": 0.0,
            "knockback": 24.0,
            "spoils_mult": 1.0,
            "spin_speed": 640.0,
            "boomerang": True,
            "colors": [(232, 186, 98), (196, 208, 224)],
        },
        "ultimate": {
            "id": "rake_storm",
            "name": "Tempestade de Ancinhos",
            "desc": "Lança 12 ancinhos bumerangue gigantes e puxa todo XP da arena!",
            "color": (244, 200, 74),
        },
        "synergy": {"name": "Colheita Farta", "desc": "Cristais de XP carregam +20% mais Ultimate!"},
    },
    {
        "id": "explorer",
        "name": "Explorador",
        "tag": "JAQUETA + SAFARI",
        "desc": "Jaqueta verde de expedição com gola de pele e chapéu safari com óculos.",
        "accent": (118, 212, 92),
        "hat": "safari",
        "coat": "explorer_jacket",
        "colors": {
            "shirt": (72, 126, 66),
            "shirt_d": (48, 88, 44),
            "pants": (128, 104, 68),
            "pants_d": (92, 72, 46),
            "boot": (86, 52, 26),
            "boot_d": (58, 34, 16),
            "spark": (152, 246, 118),
        },
        "projectile": {
            "kind": "knife",
            "name": "Facas de Arremesso",
            "attack_style": "knives",
            "effect": "Arremessa 2 facas rápidas em leque curto com +14% Crítico!",
            "damage_mult": 0.78,
            "speed_mult": 1.26,
            "fire_rate_mult": 1.12,
            "extra_shots": 1,
            "pierce_bonus": 0,
            "bounce_bonus": 0,
            "homing_bonus": 0.0,
            "crit_bonus": 0.14,
            "splash_radius": 0,
            "slow_duration": 0.0,
            "knockback": 0.0,
            "spoils_mult": 1.0,
            "spin_speed": 720.0,
            "colors": [(220, 236, 248), (118, 232, 96)],
        },
        "ultimate": {
            "id": "dagger_barrage",
            "name": "Chuva de Adagas",
            "desc": "Dispara 18 facas teleguiadas perfurantes que caçam toda a horda!",
            "color": (152, 246, 118),
        },
        "synergy": {"name": "Olho de Caçador", "desc": "Críticos ativam +1.5s de Turbo de Velocidade!"},
    },
    {
        "id": "winter_parka",
        "name": "Casaco de Inverno",
        "tag": "PARKA + GORRO",
        "desc": "Parka acolchoada azul com gola de pele, cachecol vermelho e gorro com pompom.",
        "accent": (96, 212, 248),
        "hat": "beanie",
        "coat": "parka",
        "colors": {
            "shirt": (46, 128, 174),
            "shirt_d": (30, 88, 128),
            "pants": (42, 52, 74),
            "pants_d": (28, 34, 52),
            "boot": (74, 48, 36),
            "boot_d": (48, 30, 22),
            "spark": (132, 236, 255),
        },
        "projectile": {
            "kind": "ice_shard",
            "name": "Lança de Gelo",
            "attack_style": "pierce_lance",
            "effect": "Tiro que VARA até 3 inimigos e congela reduzindo velocidade!",
            "damage_mult": 1.12,
            "speed_mult": 1.18,
            "pierce_bonus": 2,
            "bounce_bonus": 0,
            "homing_bonus": 0.0,
            "crit_bonus": 0.0,
            "splash_radius": 0,
            "slow_duration": 2.8,
            "knockback": 0.0,
            "spoils_mult": 1.0,
            "spin_speed": 0.0,
            "colors": [(112, 226, 255), (234, 252, 255)],
        },
        "ultimate": {
            "id": "blizzard",
            "name": "Nevasca Absoluta",
            "desc": "Congela inimigos por 3.5s e invoca uma chuva de estacas de gelo!",
            "color": (122, 236, 255),
        },
        "synergy": {"name": "Frio Cortante", "desc": "+25% de dano extra contra inimigos congelados!"},
    },
    {
        "id": "detective",
        "name": "Detetive",
        "tag": "SOBRETUDO + FEDORA",
        "desc": "Sobretudo caramelo com cinto e chapéu fedora para investigar a praga.",
        "accent": (218, 168, 102),
        "hat": "fedora",
        "coat": "trench",
        "colors": {
            "shirt": (196, 150, 94),
            "shirt_d": (146, 106, 62),
            "pants": (58, 50, 48),
            "pants_d": (38, 32, 32),
            "boot": (52, 36, 28),
            "boot_d": (34, 22, 18),
            "spark": (255, 224, 124),
        },
        "projectile": {
            "kind": "magnifier",
            "name": "Lupa Teleguiada",
            "attack_style": "homing",
            "effect": "Disparos teleguiados que fazem curva e perseguem inimigos!",
            "damage_mult": 1.08,
            "speed_mult": 1.05,
            "pierce_bonus": 0,
            "bounce_bonus": 0,
            "homing_bonus": 6.4,
            "crit_bonus": 0.08,
            "splash_radius": 0,
            "slow_duration": 0.0,
            "knockback": 0.0,
            "spoils_mult": 1.0,
            "spin_speed": 0.0,
            "colors": [(244, 198, 96), (146, 234, 255)],
        },
        "ultimate": {
            "id": "case_closed",
            "name": "Caso Encerrado",
            "desc": "Marca até 10 alvos e dispara raios críticos certeiros (3x dano)!",
            "color": (255, 224, 124),
        },
        "synergy": {"name": "Pista Certeira", "desc": "A cada 5 tiros, +35% chance de Crítico!"},
    },
    {
        "id": "cowboy",
        "name": "Xerife da Horta",
        "tag": "COWBOY + JAQUETA",
        "desc": "Chapéu de cowboy, jaqueta de couro com estrela dourada e bandana vermelha.",
        "accent": (232, 138, 56),
        "hat": "cowboy",
        "coat": "cowboy_jacket",
        "colors": {
            "shirt": (122, 68, 38),
            "shirt_d": (86, 44, 24),
            "pants": (44, 86, 140),
            "pants_d": (28, 58, 100),
            "boot": (124, 58, 22),
            "boot_d": (84, 36, 14),
            "spark": (255, 198, 72),
        },
        "projectile": {
            "kind": "pistol_bullet",
            "name": "Duas Pistolas",
            "attack_style": "dual_pistols",
            "effect": "Atira 2 balas paralelas ultra-rápidas com ricochete e +10% Crítico!",
            "damage_mult": 0.74,
            "speed_mult": 1.32,
            "fire_rate_mult": 1.18,
            "dual_guns": True,
            "pierce_bonus": 0,
            "bounce_bonus": 1,
            "homing_bonus": 0.0,
            "crit_bonus": 0.10,
            "splash_radius": 0,
            "slow_duration": 0.0,
            "knockback": 4.0,
            "spoils_mult": 1.0,
            "spin_speed": 0.0,
            "colors": [(255, 224, 84), (255, 146, 56)],
        },
        "ultimate": {
            "id": "high_noon",
            "name": "Meio-Dia em Ponto",
            "desc": "Rajada furiosa de 16 balas douradas com +3 ricochetes pela arena!",
            "color": (255, 198, 72),
        },
        "synergy": {"name": "Ricochete Mortal", "desc": "Críticos disparam 1 bala ricocheteadora extra!"},
    },
    {
        "id": "wizard",
        "name": "Mago Botânico",
        "tag": "MANTO + CHAPÉU MAGO",
        "desc": "Chapéu pontudo encantado, manto violeta com bordas douradas e capa mágica.",
        "accent": (182, 122, 255),
        "hat": "wizard",
        "coat": "wizard_robe",
        "colors": {
            "shirt": (104, 56, 168),
            "shirt_d": (70, 34, 122),
            "pants": (48, 34, 86),
            "pants_d": (32, 22, 60),
            "boot": (74, 44, 96),
            "boot_d": (48, 28, 66),
            "spark": (196, 146, 255),
        },
        "projectile": {
            "kind": "arcane_orb",
            "name": "Orbes Arcanos",
            "attack_style": "arcane_orb",
            "effect": "Lança orbes mágicos que explodem em energia arcana em área!",
            "damage_mult": 1.16,
            "speed_mult": 0.96,
            "pierce_bonus": 0,
            "bounce_bonus": 0,
            "homing_bonus": 1.4,
            "crit_bonus": 0.0,
            "splash_radius": 62,
            "slow_duration": 0.0,
            "knockback": 0.0,
            "spoils_mult": 1.0,
            "spin_speed": 360.0,
            "colors": [(186, 118, 255), (126, 250, 178)],
        },
        "ultimate": {
            "id": "arcane_vortex",
            "name": "Singularidade Arcana",
            "desc": "Abre um vórtice gigante que puxa pragas e explode em cadeia!",
            "color": (196, 134, 255),
        },
        "synergy": {"name": "Eco Arcano", "desc": "Explosões recarregam seu Dash 25% mais rápido!"},
    },
    {
        "id": "royal_lord",
        "name": "Lorde da Horta",
        "tag": "CARTOLA + CASACO REAL",
        "desc": "Cartola preta elegante com fita dourada e casaco de gala bordô real.",
        "accent": (244, 188, 62),
        "hat": "tophat",
        "coat": "royal_coat",
        "colors": {
            "shirt": (156, 32, 54),
            "shirt_d": (108, 20, 38),
            "pants": (36, 34, 46),
            "pants_d": (22, 20, 30),
            "boot": (38, 30, 34),
            "boot_d": (22, 16, 20),
            "spark": (255, 220, 96),
        },
        "projectile": {
            "kind": "royal_crown",
            "name": "Coroa Perfurante",
            "attack_style": "royal_blade",
            "effect": "Vara inimigos com +25% Dano Real e +15% Espólios na run!",
            "damage_mult": 1.25,
            "speed_mult": 1.10,
            "pierce_bonus": 1,
            "bounce_bonus": 0,
            "homing_bonus": 0.0,
            "crit_bonus": 0.08,
            "splash_radius": 0,
            "slow_duration": 0.0,
            "knockback": 12.0,
            "spoils_mult": 1.15,
            "spin_speed": 260.0,
            "colors": [(255, 214, 72), (236, 56, 86)],
        },
        "ultimate": {
            "id": "royal_decree",
            "name": "Decreto Real",
            "desc": "8 pilares de luz dourada caem do céu + 3s de invulnerabilidade!",
            "color": (255, 218, 78),
        },
        "synergy": {"name": "Tributo Real", "desc": "+20% Pontos e +15% Espólios em abates!"},
    },
    {
        "id": "scarecrow_legend",
        "name": "Espantalho Lendário",
        "tag": "TROFÉU • ONDA 45",
        "desc": "Skin Secreta! Chapéu remendado de espantalho e manto de palha incendiária.",
        "accent": (248, 178, 54),
        "hat": "scarecrow",
        "coat": "scarecrow_cloak",
        "colors": {
            "shirt": (168, 114, 48),
            "shirt_d": (118, 74, 28),
            "pants": (92, 62, 42),
            "pants_d": (58, 38, 24),
            "boot": (78, 46, 24),
            "boot_d": (48, 28, 14),
            "spark": (255, 198, 72),
        },
        "projectile": {
            "kind": "crow",
            "name": "Bando de Corvos",
            "attack_style": "crows",
            "effect": "Corvos sombrios teleguiados que atravessam e explodem em brasas!",
            "damage_mult": 1.18,
            "speed_mult": 1.08,
            "pierce_bonus": 1,
            "bounce_bonus": 0,
            "homing_bonus": 4.2,
            "crit_bonus": 0.06,
            "splash_radius": 42,
            "slow_duration": 0.0,
            "knockback": 8.0,
            "spoils_mult": 1.10,
            "spin_speed": 0.0,
            "colors": [(255, 196, 62), (248, 92, 42)],
        },
        "ultimate": {
            "id": "harvest_curse",
            "name": "Maldição da Colheita",
            "desc": "Revoada de 14 corvos flamejantes drena +1 HP e retarda a horda!",
            "color": (255, 168, 54),
        },
        "synergy": {"name": "Terror do Campo", "desc": "+20% de dano contra pragas próximas!"},
    },
    {
        "id": "pumpkin_knight",
        "name": "Cavaleiro Abóbora",
        "tag": "TROFÉU • CHEFE S/ DANO",
        "desc": "Skin Secreta! Elmo de abóbora sombria com armadura espectral da colheita.",
        "accent": (255, 128, 34),
        "hat": "pumpkin",
        "coat": "pumpkin_armor",
        "colors": {
            "shirt": (72, 44, 92),
            "shirt_d": (46, 26, 62),
            "pants": (42, 34, 52),
            "pants_d": (26, 20, 34),
            "boot": (58, 38, 28),
            "boot_d": (36, 22, 16),
            "spark": (255, 142, 48),
        },
        "projectile": {
            "kind": "pumpkin_blade",
            "name": "Abóbora Explosiva",
            "attack_style": "pumpkin_bomb",
            "effect": "Quica, vara inimigos e detona em explosões flamejantes!",
            "damage_mult": 1.16,
            "speed_mult": 1.06,
            "pierce_bonus": 1,
            "bounce_bonus": 1,
            "homing_bonus": 0.0,
            "crit_bonus": 0.06,
            "splash_radius": 48,
            "slow_duration": 0.0,
            "knockback": 14.0,
            "spoils_mult": 1.0,
            "spin_speed": 600.0,
            "colors": [(255, 134, 34), (116, 232, 88)],
        },
        "ultimate": {
            "id": "pumpkin_meteor",
            "name": "Meteoro de Halloween",
            "desc": "Chuva de 10 abóboras meteóricas gigantes explodindo toda a tela!",
            "color": (255, 128, 34),
        },
        "synergy": {"name": "Brasa Espectral", "desc": "Dash libera onda de fogo que queima pragas!"},
    },
    {
        "id": "cyber_gardener",
        "name": "Jardineiro Cyber",
        "tag": "TROFÉU • 8.000 PRAGAS",
        "desc": "Skin Secreta! Visor holográfico ciano e traje futurista da horta estelar.",
        "accent": (72, 236, 255),
        "hat": "cyber_visor",
        "coat": "cyber_suit",
        "colors": {
            "shirt": (34, 72, 98),
            "shirt_d": (20, 46, 66),
            "pants": (28, 38, 56),
            "pants_d": (18, 24, 38),
            "boot": (42, 92, 118),
            "boot_d": (24, 56, 76),
            "spark": (96, 246, 255),
        },
        "projectile": {
            "kind": "plasma_bolt",
            "name": "Feixe Plasma",
            "attack_style": "plasma_beam",
            "effect": "Raios neon ultra-rápidos que varam 2 alvos com +10% Crítico!",
            "damage_mult": 1.14,
            "speed_mult": 1.35,
            "pierce_bonus": 2,
            "bounce_bonus": 0,
            "homing_bonus": 0.0,
            "crit_bonus": 0.10,
            "splash_radius": 0,
            "slow_duration": 0.0,
            "knockback": 0.0,
            "spoils_mult": 1.0,
            "spin_speed": 0.0,
            "colors": [(78, 238, 255), (224, 255, 255)],
        },
        "ultimate": {
            "id": "orbital_overload",
            "name": "Sobrecarga Orbital",
            "desc": "14 raios orbitais de plasma fritam toda a arena e apagam tiros!",
            "color": (72, 236, 255),
        },
        "synergy": {"name": "Overclock Neon", "desc": "Combo x3+ aumenta cadência de tiro em +15%!"},
    },
    {
        "id": "debug_stickman",
        "name": "ENTITY_0x00",
        "tag": "EASTER EGG • 100%",
        "easter_egg": True,
        "desc": "Personagem secreto de debug! Palito com hitboxes expostas, TP glitch e poder absoluto.",
        "accent": (72, 255, 118),
        "hat": None,
        "coat": None,
        "colors": {},
        "projectile": {
            "kind": "binary_bit",
            "name": "Código Binário 0/1",
            "attack_style": "binary",
            "effect": "+45% Dano, +42% Vel., +28% Cadência, +2 Perfuração e +15% Crítico!",
            "damage_mult": 1.45,
            "speed_mult": 1.42,
            "fire_rate_mult": 1.28,
            "pierce_bonus": 2,
            "bounce_bonus": 0,
            "homing_bonus": 0.0,
            "crit_bonus": 0.15,
            "splash_radius": 0,
            "slow_duration": 0.0,
            "knockback": 8.0,
            "spoils_mult": 1.0,
            "spin_speed": 0.0,
            "colors": [(72, 255, 118), (0, 238, 255)],
        },
        "ultimate": {
            "id": "system_wipe",
            "name": "SYSTEM.KILL_ALL()",
            "desc": "Explosão de glitch total: limpa a tela e ELIMINA TUDO, inclusive Chefes!",
            "color": (72, 255, 118),
        },
        "synergy": {"name": "DEV_MODE", "desc": "Vê todas as hitboxes, +22% Vel. e Dash vira Teleporte Glitch!"},
    },
]

SKIN_BY_ID = {skin["id"]: skin for skin in PLAYER_SKINS}
VALID_SKIN_IDS = tuple(skin["id"] for skin in PLAYER_SKINS)
STANDARD_SKINS = tuple(skin for skin in PLAYER_SKINS if not skin.get("easter_egg", False))
STANDARD_SKIN_IDS = tuple(skin["id"] for skin in STANDARD_SKINS)


def get_skin_info(skin_id):
    return SKIN_BY_ID.get(skin_id, PLAYER_SKINS[0])


def _extract_native_base(raw_player_surf):
    """Extrai a grade nativa exata 15x25 (sem a sombra inferior) de recursos/mainChracter.png."""
    bbox = raw_player_surf.get_bounding_rect()
    cropped = pygame.transform.flip(raw_player_surf.subsurface(bbox), True, False)
    w, h = cropped.get_size()
    gw, gh_full = 15, 27
    base = pygame.Surface((gw, 25), pygame.SRCALPHA)
    for r in range(25):
        cy = min(h - 1, int((r + 0.5) * h / gh_full))
        for c in range(gw):
            cx = min(w - 1, int((c + 0.5) * w / gw))
            col = cropped.get_at((cx, cy))
            if col[3] >= 128:
                base.set_at((c, r), (col[0], col[1], col[2], 255))
    return base


def _sample_palette(base):
    """Lê as cores originais diretamente da sprite extraída para máxima fidelidade."""
    return {
        "outline": tuple(base.get_at((0, 3))[:3]),
        "eye": tuple(base.get_at((7, 7))[:3]),
        "hair": tuple(base.get_at((6, 2))[:3]),
        "hair_d": tuple(base.get_at((2, 6))[:3]),
        "skin": tuple(base.get_at((8, 8))[:3]),
        "skin_s": tuple(base.get_at((3, 18))[:3]),
        "shirt": tuple(base.get_at((8, 16))[:3]),
        "shirt_d": tuple(base.get_at((6, 15))[:3]),
        "pants": tuple(base.get_at((5, 20))[:3]),
        "pants_d": tuple(base.get_at((6, 20))[:3]),
        "boot": tuple(base.get_at((9, 23))[:3]),
        "boot_d": tuple(base.get_at((5, 22))[:3]),
        "boot_o": tuple(base.get_at((4, 24))[:3]),
        "spark": (164, 246, 112),
        "eye_w": (250, 246, 236),
    }


def _apply_skin_recolor(base, pal, skin):
    """Recolore camisa/mangas, calça e botas da sprite base 15x25 conforme a skin."""
    colors = skin.get("colors") or {}
    if not colors:
        return base.copy(), dict(pal)

    recolored = base.copy()
    new_pal = dict(pal)
    for k in ("shirt", "shirt_d", "pants", "pants_d", "boot", "boot_d", "spark"):
        if k in colors:
            new_pal[k] = colors[k]

    shirt_c = new_pal["shirt"]
    shirt_d = new_pal["shirt_d"]
    pants_c = new_pal["pants"]
    pants_d = new_pal["pants_d"]
    boot_c = new_pal["boot"]
    boot_d = new_pal["boot_d"]

    w, h = recolored.get_size()
    for y in range(h):
        for x in range(w):
            r, g, b, a = recolored.get_at((x, y))
            if a < 128:
                continue
            # Região da camiseta e mangas (y=12..19): vermelho vivo ou vermelho sombreado
            if 12 <= y <= 19:
                if r >= 150 and g <= 90 and b <= 75:
                    recolored.set_at((x, y), (*shirt_c, 255))
                    continue
                if 85 <= r < 150 and g <= 45 and b <= 35:
                    recolored.set_at((x, y), (*shirt_d, 255))
                    continue
            # Região da calça (y=19..21): tons azulados
            if 19 <= y <= 21:
                if b > r + 15 and b >= 50:
                    col = pants_c if b >= 115 else pants_d
                    recolored.set_at((x, y), (*col, 255))
                    continue
            # Região das botas (y=22..24): marrom (mantém contorno muito escuro intacto)
            if y >= 22:
                if r >= 72 and g >= 24 and b <= 35:
                    col = boot_c if r >= 98 else boot_d
                    recolored.set_at((x, y), (*col, 255))
                    continue

    return recolored, new_pal


def _rect_px(surf, color, x, y, w=1, h=1):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if 0 <= xx < surf.get_width() and 0 <= yy < surf.get_height():
                surf.set_at((xx, yy), (*color[:3], 255))


def _blit_region(dst, src, sx, sy, sw, sh, dx, dy):
    for yy in range(sh):
        for xx in range(sw):
            c = src.get_at((sx + xx, sy + yy))
            if c[3] >= 128:
                px, py = dx + xx, dy + yy
                if 0 <= px < dst.get_width() and 0 <= py < dst.get_height():
                    dst.set_at((px, py), c)


def _draw_arm(surf, pal, x, y, dx=0, dy=0, raised=False, spread=0, side="front"):
    """Desenha braço conectado ao ombro com manga da skin + mão bege."""
    o, r, rd, s, ss = pal["outline"], pal["shirt"], pal["shirt_d"], pal["skin"], pal["skin_s"]
    if raised:
        _rect_px(surf, o, x - 1, y - 5, 4, 7)
        _rect_px(surf, s, x, y - 4, 2, 3)
        _rect_px(surf, r if side == "front" else rd, x, y - 1, 2, 3)
        return
    if spread != 0:
        sx = x + spread
        x_min = min(x, sx)
        x_max = max(x, sx) + 2
        _rect_px(surf, o, x_min - 1, y - 1, (x_max - x_min) + 2, 4)
        _rect_px(surf, r, x, y, 2, 2)
        _rect_px(surf, s, sx, y, 2, 2)
        return
    ax = x + dx
    ay = y + dy
    _rect_px(surf, o, ax - 1, ay - 1, 4, 6)
    _rect_px(surf, r if side == "front" else rd, ax, ay, 2, 2)
    _rect_px(surf, s if side == "front" else ss, ax, ay + 2, 2, 2)


def _draw_leg(surf, pal, base, x, y, is_front=True, knee_up=False, stride=0):
    """Desenha perna + bota conforme a skin."""
    o, b, bd = pal["outline"], pal["pants"], pal["pants_d"]
    lx = x + stride
    if knee_up:
        _rect_px(surf, o, lx - 1, y - 1, 5, 4)
        _rect_px(surf, b, lx, y, 3, 2)
        if is_front:
            _blit_region(surf, base, 8, 22, 5, 3, lx, y + 1)
        else:
            _blit_region(surf, base, 3, 22, 4, 3, lx, y + 1)
        return
    _rect_px(surf, o, lx - 1, y - 1, 5, 3)
    _rect_px(surf, b, lx, y, 2, 2)
    _rect_px(surf, bd, lx + 2, y, 1, 2)
    if is_front:
        _blit_region(surf, base, 8, 22, 5, 3, lx - 1, y + 2)
    else:
        _blit_region(surf, base, 3, 22, 4, 3, lx, y + 2)


def _close_eyes(surf, pal, hx, hy):
    """Fecha os olhos na cabeça para animação natural de piscar."""
    s, e = pal["skin"], pal["eye"]
    for ex in (7 + hx, 11 + hx):
        _rect_px(surf, s, ex, 7 + hy)
        _rect_px(surf, e, ex, 8 + hy)


def _eyes_up(surf, pal, hx, hy):
    """Olhar focado para cima ao atirar sementes."""
    s, e = pal["skin"], pal["eye"]
    for ex in (7 + hx, 11 + hx):
        _rect_px(surf, e, ex, 6 + hy, 1, 2)
        _rect_px(surf, s, ex, 8 + hy)
    _rect_px(surf, e, 8 + hx, 10 + hy, 2, 1)


def _eyes_focus(surf, pal, hx, hy):
    """Olhos semicerrados focado para Dash."""
    s, e = pal["skin"], pal["eye"]
    for ex in (7 + hx, 11 + hx):
        _rect_px(surf, s, ex, 7 + hy)
        _rect_px(surf, e, ex, 8 + hy)


def _hurt_face(surf, pal, hx, hy):
    """Expressão de susto/dano (olhos arregalados + boca aberta)."""
    e, ew = pal["eye"], pal["eye_w"]
    for ex in (7 + hx, 11 + hx):
        _rect_px(surf, ew, ex - 1, 7 + hy, 1, 2)
        _rect_px(surf, e, ex, 7 + hy, 1, 2)
    _rect_px(surf, e, 8 + hx, 10 + hy, 2, 2)


def _happy_face(surf, pal, hx, hy):
    """Sorriso alegre fiel ao estilo do personagem."""
    e = pal["eye"]
    _rect_px(surf, e, 8 + hx, 10 + hy, 3, 1)
    _rect_px(surf, e, 11 + hx, 9 + hy, 1, 1)


# --- Overlays de Casacos, Capas e Acessórios no Tronco ---
def _draw_back_cloak(surf, pal, coat_type, tx, ty, pose="idle"):
    """Desenha capa/cachecol traseiro (atrás do tronco e braço traseiro)."""
    o = pal["outline"]
    wind = 2 if pose == "dash" else (1 if pose in ("jump", "fall") else 0)

    if coat_type == "parka":
        # Ponta esvoaçante do cachecol vermelho atrás do ombro
        sc_r = (218, 48, 44)
        sc_d = (158, 28, 28)
        sx = tx - 3 - wind
        sy = ty + 1
        _rect_px(surf, o, sx - 1, sy - 1, 4 + wind, 4)
        _rect_px(surf, sc_r, sx, sy, 3 + wind, 2)
        _rect_px(surf, sc_d, sx, sy + 1, 2, 1)
    elif coat_type == "wizard_robe":
        # Capa curta violeta atrás das costas
        cp = (94, 42, 152)
        cp_d = (62, 24, 108)
        gold = (246, 206, 78)
        sx = tx - 3 - wind
        _rect_px(surf, o, sx - 1, ty, 5 + wind, 8)
        _rect_px(surf, cp, sx, ty + 1, 4 + wind, 6)
        _rect_px(surf, cp_d, sx, ty + 3, 2 + wind, 4)
        _rect_px(surf, gold, sx, ty + 6, 4 + wind, 1)
    elif coat_type == "royal_coat":
        # Capa curta real bordô atrás dos ombros
        cp = (132, 22, 42)
        gold = (248, 204, 72)
        sx = tx - 2 - wind
        _rect_px(surf, o, sx - 1, ty, 4 + wind, 7)
        _rect_px(surf, cp, sx, ty + 1, 3 + wind, 5)
        _rect_px(surf, gold, sx, ty + 5, 3 + wind, 1)
    elif coat_type == "scarecrow_cloak":
        cp = (164, 108, 44)
        st = (232, 192, 82)
        sx = tx - 3 - wind
        _rect_px(surf, o, sx - 1, ty, 5 + wind, 8)
        _rect_px(surf, cp, sx, ty + 1, 4 + wind, 6)
        _rect_px(surf, st, sx, ty + 6, 4 + wind, 1)
    elif coat_type == "pumpkin_armor":
        cp = (54, 30, 74)
        orng = (248, 128, 34)
        sx = tx - 3 - wind
        _rect_px(surf, o, sx - 1, ty, 5 + wind, 8)
        _rect_px(surf, cp, sx, ty + 1, 4 + wind, 6)
        _rect_px(surf, orng, sx, ty + 6, 4 + wind, 1)
    elif coat_type == "cyber_suit":
        cp = (28, 58, 82)
        cy = (78, 236, 255)
        sx = tx - 2 - wind
        _rect_px(surf, o, sx - 1, ty, 4 + wind, 7)
        _rect_px(surf, cp, sx, ty + 1, 3 + wind, 5)
        _rect_px(surf, cy, sx, ty + 5, 3 + wind, 1)


def _draw_coat_overlay(surf, pal, coat_type, tx, ty, pose="idle"):
    """Desenha detalhes do casaco/colete/sobretudo alinhados ao tronco (tx, ty)."""
    if not coat_type:
        return
    o = pal["outline"]
    wind = 1 if pose == "dash" else 0

    if coat_type == "farmer_vest":
        # Camisa creme por baixo + colete marrom aberto + cinto com fivela dourada
        cream = (242, 232, 204)
        cream_d = (212, 198, 168)
        vest = (152, 92, 46)
        vest_d = (108, 60, 26)
        belt = (72, 36, 18)
        gold = (248, 204, 72)
        # Abertura frontal da camisa creme
        _rect_px(surf, cream, tx + 3, ty, 2, 5)
        _rect_px(surf, cream_d, tx + 4, ty + 1, 1, 4)
        # Bordas do colete com botões
        _rect_px(surf, vest_d, tx + 2, ty, 1, 5)
        _rect_px(surf, vest, tx + 1, ty, 1, 5)
        _rect_px(surf, vest_d, tx + 5, ty, 1, 5)
        _rect_px(surf, gold, tx + 2, ty + 2, 1, 1)
        _rect_px(surf, gold, tx + 2, ty + 4, 1, 1)
        # Cinto rústico
        _rect_px(surf, belt, tx + 1, ty + 5, 6, 1)
        _rect_px(surf, gold, tx + 3, ty + 5, 2, 1)

    elif coat_type == "parka":
        # Casacão acolchoado com gola de pele branca, cachecol vermelho e barra fofinha
        fur = (244, 246, 250)
        fur_d = (196, 208, 224)
        sc_r = (224, 52, 48)
        sc_d = (164, 30, 30)
        coat = (46, 128, 174)
        coat_l = (76, 162, 208)
        coat_d = (28, 84, 122)
        gold = (246, 212, 94)
        # Gola de pele + cachecol vermelho
        _rect_px(surf, o, tx, ty - 1, 7, 3)
        _rect_px(surf, fur, tx + 1, ty - 1, 5, 1)
        _rect_px(surf, sc_r, tx + 1, ty, 5, 2)
        _rect_px(surf, sc_d, tx + 1, ty + 1, 2, 1)
        # Zíper central + gomos acolchoados
        _rect_px(surf, coat_l, tx + 1, ty + 2, 2, 1)
        _rect_px(surf, coat_d, tx + 1, ty + 3, 5, 1)
        _rect_px(surf, coat, tx + 1, ty + 4, 5, 2)
        _rect_px(surf, gold, tx + 4, ty + 2, 1, 4)
        # Barra de pele fofa na cintura (casaco mais largo e quentinho)
        _rect_px(surf, o, tx - 1, ty + 6, 9, 2)
        _rect_px(surf, fur, tx, ty + 6, 7, 1)
        _rect_px(surf, fur_d, tx, ty + 7, 7, 1)

    elif coat_type == "trench":
        # Sobretudo (trench coat) caramelo comprido com gola levantada, gravata e cinto
        coat = (196, 150, 94)
        coat_l = (224, 180, 122)
        coat_d = (140, 100, 56)
        shirt = (242, 236, 222)
        tie = (182, 42, 42)
        belt = (96, 62, 34)
        gold = (246, 204, 78)
        # Gola alta + lapelas + gravata
        _rect_px(surf, o, tx, ty - 1, 7, 2)
        _rect_px(surf, coat_l, tx + 1, ty - 1, 2, 2)
        _rect_px(surf, shirt, tx + 3, ty, 2, 2)
        _rect_px(surf, tie, tx + 4, ty + 1, 1, 2)
        _rect_px(surf, coat_l, tx + 5, ty - 1, 2, 2)
        # Botões duplos
        _rect_px(surf, coat_d, tx + 2, ty + 2, 1, 1)
        _rect_px(surf, coat_d, tx + 2, ty + 4, 1, 1)
        _rect_px(surf, coat_d, tx + 5, ty + 2, 1, 1)
        _rect_px(surf, coat_d, tx + 5, ty + 4, 1, 1)
        # Cinto com fivela dourada
        _rect_px(surf, belt, tx, ty + 5, 7, 1)
        _rect_px(surf, gold, tx + 3, ty + 5, 2, 1)
        # Aba comprida do sobretudo sobre a calça
        _rect_px(surf, o, tx - 1 - wind, ty + 6, 9 + wind, 3)
        _rect_px(surf, coat, tx - wind, ty + 6, 7 + wind, 2)
        _rect_px(surf, coat_d, tx + 3, ty + 6, 1, 2)

    elif coat_type == "cowboy_jacket":
        # Jaqueta de couro + bandana vermelha triangular + estrela de xerife + cinto
        bandana = (214, 44, 40)
        bandana_d = (154, 24, 24)
        shirt = (232, 214, 178)
        leather = (122, 68, 38)
        leather_l = (156, 92, 54)
        gold = (252, 212, 74)
        belt = (70, 36, 18)
        # Bandana no pescoço
        _rect_px(surf, o, tx + 1, ty - 1, 6, 3)
        _rect_px(surf, bandana, tx + 2, ty, 4, 1)
        _rect_px(surf, bandana, tx + 3, ty + 1, 2, 1)
        _rect_px(surf, bandana_d, tx + 2, ty + 1, 1, 1)
        # Camisa clara sob a jaqueta + estrela de xerife
        _rect_px(surf, shirt, tx + 3, ty + 2, 2, 3)
        _rect_px(surf, leather_l, tx + 1, ty + 2, 2, 3)
        _rect_px(surf, leather, tx + 5, ty + 2, 2, 3)
        _rect_px(surf, gold, tx + 2, ty + 2, 1, 1)
        # Cinto texano com fivela grande dourada
        _rect_px(surf, belt, tx, ty + 5, 7, 2)
        _rect_px(surf, gold, tx + 3, ty + 5, 2, 2)

    elif coat_type == "wizard_robe":
        # Manto roxo comprido com faixas e fechos dourados
        robe = (104, 56, 168)
        robe_d = (70, 34, 122)
        gold = (248, 208, 76)
        gem = (106, 244, 146)
        # Gola dourada + broche esmeralda
        _rect_px(surf, gold, tx + 1, ty, 5, 1)
        _rect_px(surf, gem, tx + 3, ty, 2, 1)
        # Faixa dourada vertical + cinto místico
        _rect_px(surf, gold, tx + 3, ty + 1, 2, 5)
        _rect_px(surf, robe_d, tx + 1, ty + 2, 2, 3)
        _rect_px(surf, robe, tx + 5, ty + 2, 2, 3)
        _rect_px(surf, gold, tx, ty + 5, 7, 1)
        # Barra do manto
        _rect_px(surf, o, tx - 1 - wind, ty + 6, 9 + wind, 3)
        _rect_px(surf, robe, tx - wind, ty + 6, 7 + wind, 2)
        _rect_px(surf, gold, tx + 3, ty + 6, 2, 2)
        _rect_px(surf, gold, tx - wind, ty + 7, 7 + wind, 1)

    elif coat_type == "explorer_jacket":
        # Jaqueta verde-musgo com gola de pele caramelo, bolsos e alça transversal
        fur = (214, 174, 118)
        fur_d = (168, 128, 76)
        jk = (72, 126, 66)
        jk_d = (48, 88, 44)
        strap = (112, 66, 32)
        gold = (244, 204, 82)
        # Gola caramelo fofa
        _rect_px(surf, o, tx, ty - 1, 7, 2)
        _rect_px(surf, fur, tx + 1, ty - 1, 5, 1)
        _rect_px(surf, fur_d, tx + 1, ty, 5, 1)
        # Alça diagonal de expedição + bolsos
        _rect_px(surf, strap, tx + 1, ty + 1, 1, 1)
        _rect_px(surf, strap, tx + 2, ty + 2, 1, 1)
        _rect_px(surf, strap, tx + 3, ty + 3, 1, 1)
        _rect_px(surf, strap, tx + 4, ty + 4, 1, 1)
        _rect_px(surf, jk_d, tx + 1, ty + 3, 2, 2)
        _rect_px(surf, jk_d, tx + 5, ty + 3, 2, 2)
        _rect_px(surf, gold, tx + 5, ty + 3, 1, 1)
        # Cinto com fivela
        _rect_px(surf, strap, tx, ty + 5, 7, 1)
        _rect_px(surf, gold, tx + 3, ty + 5, 2, 1)
        _rect_px(surf, jk, tx, ty + 6, 7, 1)

    elif coat_type == "royal_coat":
        # Casaco de gala bordô com gola branca, ombreiras douradas, botões de ouro e abas
        coat = (156, 32, 54)
        coat_d = (108, 20, 38)
        white = (246, 244, 236)
        gold = (250, 208, 74)
        gold_d = (198, 148, 36)
        # Gola alta branca + ombreiras de ouro
        _rect_px(surf, white, tx + 2, ty - 1, 3, 2)
        _rect_px(surf, o, tx - 1, ty - 1, 3, 3)
        _rect_px(surf, gold, tx, ty, 2, 1)
        _rect_px(surf, o, tx + 5, ty - 1, 3, 3)
        _rect_px(surf, gold, tx + 5, ty, 2, 1)
        # Botões duplos dourados + faixa dourada
        _rect_px(surf, coat, tx + 1, ty + 1, 5, 4)
        _rect_px(surf, white, tx + 3, ty + 1, 1, 2)
        _rect_px(surf, gold, tx + 2, ty + 2, 1, 1)
        _rect_px(surf, gold, tx + 5, ty + 2, 1, 1)
        _rect_px(surf, gold, tx + 2, ty + 4, 1, 1)
        _rect_px(surf, gold, tx + 5, ty + 4, 1, 1)
        _rect_px(surf, gold_d, tx, ty + 5, 7, 1)
        _rect_px(surf, gold, tx + 3, ty + 5, 2, 1)
        # Abas longas de fraque
        _rect_px(surf, o, tx - 1 - wind, ty + 6, 9 + wind, 3)
        _rect_px(surf, coat_d, tx - wind, ty + 6, 3 + wind, 2)
        _rect_px(surf, coat, tx + 4, ty + 6, 3, 2)
        _rect_px(surf, gold, tx - wind, ty + 7, 2, 1)
        _rect_px(surf, gold, tx + 5, ty + 7, 2, 1)

    elif coat_type == "scarecrow_cloak":
        straw = (242, 202, 86)
        straw_d = (194, 148, 46)
        cl = (156, 98, 42)
        pat = (118, 178, 66)
        _rect_px(surf, o, tx, ty - 1, 7, 2)
        _rect_px(surf, straw, tx + 1, ty - 1, 5, 1)
        _rect_px(surf, cl, tx + 1, ty + 1, 5, 4)
        _rect_px(surf, pat, tx + 4, ty + 2, 2, 2)
        _rect_px(surf, straw_d, tx, ty + 5, 7, 1)
        _rect_px(surf, straw, tx - wind, ty + 6, 7 + wind, 2)

    elif coat_type == "pumpkin_armor":
        arm = (78, 52, 102)
        arm_d = (48, 30, 68)
        orng = (255, 134, 34)
        _rect_px(surf, o, tx - 1, ty - 1, 3, 3)
        _rect_px(surf, orng, tx, ty, 2, 1)
        _rect_px(surf, o, tx + 5, ty - 1, 3, 3)
        _rect_px(surf, orng, tx + 5, ty, 2, 1)
        _rect_px(surf, arm, tx + 1, ty + 1, 5, 4)
        _rect_px(surf, orng, tx + 3, ty + 2, 2, 2)
        _rect_px(surf, arm_d, tx, ty + 5, 7, 2)

    elif coat_type == "cyber_suit":
        suit = (34, 72, 98)
        suit_d = (20, 46, 66)
        neon = (78, 238, 255)
        _rect_px(surf, neon, tx + 1, ty, 5, 1)
        _rect_px(surf, suit, tx + 1, ty + 1, 5, 4)
        _rect_px(surf, neon, tx + 3, ty + 2, 2, 2)
        _rect_px(surf, suit_d, tx, ty + 5, 7, 1)
        _rect_px(surf, neon, tx + 1, ty + 6, 5, 1)


# --- Overlays de Chapéus na Cabeça ---
def _draw_hat_overlay(surf, pal, hat_type, hx, hy, pose="idle"):
    """Desenha chapéu em pixel art ancorado exatamente à cabeça (hx, hy), sem cobrir os olhos."""
    if not hat_type:
        return
    o = pal["outline"]

    if hat_type == "straw":
        # Chapéu de Palha largo com fita vermelha
        st_l = (252, 224, 118)
        st_m = (232, 190, 74)
        st_d = (184, 138, 42)
        rib = (212, 48, 44)
        rib_d = (152, 26, 26)
        # Copa arredondada
        _rect_px(surf, o, hx + 3, hy - 3, 9, 1)
        _rect_px(surf, o, hx + 2, hy - 2, 11, 4)
        _rect_px(surf, st_l, hx + 4, hy - 2, 7, 1)
        _rect_px(surf, st_m, hx + 3, hy - 1, 9, 2)
        _rect_px(surf, st_d, hx + 3, hy, 2, 1)
        # Fita vermelha + pontinha atrás
        _rect_px(surf, rib, hx + 3, hy + 1, 9, 1)
        _rect_px(surf, rib_d, hx + 2, hy + 1, 2, 1)
        # Aba bem larga
        _rect_px(surf, o, hx - 2, hy + 2, 19, 3)
        _rect_px(surf, st_l, hx - 1, hy + 2, 17, 1)
        _rect_px(surf, st_m, hx - 1, hy + 3, 17, 1)
        _rect_px(surf, st_d, hx - 1, hy + 3, 4, 1)
        _rect_px(surf, st_d, hx + 12, hy + 3, 4, 1)
        # Detalhe da fita pendurada atrás
        _rect_px(surf, o, hx - 1, hy + 4, 3, 2)
        _rect_px(surf, rib, hx, hy + 4, 1, 1)

    elif hat_type == "beanie":
        # Gorro de lã azul-marinho com dobra branca fofa e pompom
        hat_l = (66, 134, 196)
        hat_m = (42, 92, 148)
        hat_d = (26, 58, 102)
        cuff = (244, 246, 250)
        cuff_d = (196, 208, 224)
        # Pompom no topo
        _rect_px(surf, o, hx + 5, hy - 5, 5, 3)
        _rect_px(surf, cuff, hx + 6, hy - 4, 3, 2)
        _rect_px(surf, cuff_d, hx + 6, hy - 3, 1, 1)
        # Corpo do gorro
        _rect_px(surf, o, hx + 2, hy - 3, 11, 5)
        _rect_px(surf, hat_l, hx + 4, hy - 2, 7, 1)
        _rect_px(surf, hat_m, hx + 3, hy - 1, 9, 2)
        _rect_px(surf, hat_d, hx + 3, hy - 1, 2, 2)
        _rect_px(surf, hat_d, hx + 7, hy - 2, 1, 3)
        _rect_px(surf, hat_d, hx + 10, hy - 1, 1, 2)
        # Dobra branca canelada na testa
        _rect_px(surf, o, hx + 1, hy + 1, 13, 4)
        _rect_px(surf, cuff, hx + 2, hy + 2, 11, 2)
        for rx in (hx + 4, hx + 7, hx + 10):
            _rect_px(surf, cuff_d, rx, hy + 2, 1, 2)

    elif hat_type == "fedora":
        # Chapéu Fedora clássico caramelo com faixa escura
        fd_l = (212, 166, 108)
        fd_m = (176, 130, 78)
        fd_d = (128, 88, 48)
        band = (58, 36, 24)
        # Copa com vinco central no topo
        _rect_px(surf, o, hx + 3, hy - 3, 3, 1)
        _rect_px(surf, o, hx + 9, hy - 3, 3, 1)
        _rect_px(surf, o, hx + 2, hy - 2, 11, 4)
        _rect_px(surf, fd_l, hx + 3, hy - 2, 3, 1)
        _rect_px(surf, fd_d, hx + 6, hy - 2, 3, 1)
        _rect_px(surf, fd_l, hx + 9, hy - 2, 3, 1)
        _rect_px(surf, fd_m, hx + 3, hy - 1, 9, 2)
        _rect_px(surf, fd_d, hx + 3, hy - 1, 2, 2)
        # Faixa escura
        _rect_px(surf, band, hx + 3, hy + 1, 9, 1)
        # Aba estilosa levemente inclinada pra frente
        _rect_px(surf, o, hx - 1, hy + 2, 17, 3)
        _rect_px(surf, fd_l, hx, hy + 2, 15, 1)
        _rect_px(surf, fd_m, hx, hy + 3, 15, 1)
        _rect_px(surf, fd_d, hx, hy + 3, 4, 1)
        _rect_px(surf, o, hx + 13, hy + 4, 3, 1)

    elif hat_type == "cowboy":
        # Chapéu de Cowboy com pontas viradas pra cima e fivela dourada
        cb_l = (168, 98, 52)
        cb_m = (132, 70, 34)
        cb_d = (92, 46, 20)
        band = (58, 28, 16)
        gold = (252, 212, 74)
        # Copa alta curvada
        _rect_px(surf, o, hx + 3, hy - 4, 4, 1)
        _rect_px(surf, o, hx + 8, hy - 4, 4, 1)
        _rect_px(surf, o, hx + 2, hy - 3, 11, 5)
        _rect_px(surf, cb_l, hx + 3, hy - 3, 3, 1)
        _rect_px(surf, cb_d, hx + 6, hy - 3, 3, 1)
        _rect_px(surf, cb_l, hx + 9, hy - 3, 3, 1)
        _rect_px(surf, cb_m, hx + 3, hy - 2, 9, 3)
        _rect_px(surf, cb_d, hx + 3, hy - 2, 2, 3)
        # Faixa + emblema dourado
        _rect_px(surf, band, hx + 3, hy + 1, 9, 1)
        _rect_px(surf, gold, hx + 8, hy + 1, 2, 1)
        # Aba curvada para cima nas pontas!
        _rect_px(surf, o, hx - 2, hy + 1, 3, 3)
        _rect_px(surf, o, hx + 14, hy + 1, 3, 3)
        _rect_px(surf, o, hx - 1, hy + 2, 17, 3)
        _rect_px(surf, cb_l, hx - 1, hy + 2, 2, 1)
        _rect_px(surf, cb_l, hx + 14, hy + 2, 2, 1)
        _rect_px(surf, cb_m, hx, hy + 3, 15, 1)
        _rect_px(surf, cb_d, hx, hy + 3, 3, 1)

    elif hat_type == "wizard":
        # Chapéu pontudo de Mago roxo com aba larga, faixa dourada e estrela mágica
        wz_l = (146, 86, 224)
        wz_m = (104, 52, 172)
        wz_d = (66, 30, 118)
        gold = (252, 212, 74)
        star = (132, 250, 168)
        tip_shift = -1 if pose == "dash" else 0
        # Ponta curvada
        _rect_px(surf, o, hx + 3 + tip_shift, hy - 6, 4, 2)
        _rect_px(surf, wz_l, hx + 4 + tip_shift, hy - 5, 2, 1)
        _rect_px(surf, star, hx + 3 + tip_shift, hy - 6, 1, 1)
        # Cone do chapéu
        _rect_px(surf, o, hx + 4, hy - 5, 5, 2)
        _rect_px(surf, wz_m, hx + 5, hy - 4, 3, 2)
        _rect_px(surf, o, hx + 3, hy - 3, 8, 2)
        _rect_px(surf, wz_l, hx + 5, hy - 3, 4, 2)
        _rect_px(surf, wz_d, hx + 4, hy - 3, 1, 2)
        _rect_px(surf, o, hx + 2, hy - 1, 11, 3)
        _rect_px(surf, wz_m, hx + 3, hy - 1, 9, 2)
        _rect_px(surf, wz_d, hx + 3, hy - 1, 2, 2)
        # Faixa dourada + gema esmeralda
        _rect_px(surf, gold, hx + 3, hy + 1, 9, 1)
        _rect_px(surf, star, hx + 8, hy + 1, 2, 1)
        # Aba larga pontuda
        _rect_px(surf, o, hx - 2, hy + 2, 19, 3)
        _rect_px(surf, wz_l, hx - 1, hy + 2, 17, 1)
        _rect_px(surf, wz_m, hx - 1, hy + 3, 17, 1)
        _rect_px(surf, wz_d, hx - 1, hy + 3, 4, 1)

    elif hat_type == "safari":
        # Chapéu de Explorador verde-oliva com óculos de aviador (goggles) na testa
        sf_l = (118, 158, 92)
        sf_m = (84, 122, 66)
        sf_d = (56, 86, 44)
        strap = (96, 56, 28)
        brass = (232, 184, 72)
        lens = (118, 232, 250)
        lens_h = (224, 252, 255)
        # Copa arredondada
        _rect_px(surf, o, hx + 3, hy - 3, 9, 1)
        _rect_px(surf, o, hx + 2, hy - 2, 11, 4)
        _rect_px(surf, sf_l, hx + 4, hy - 2, 7, 1)
        _rect_px(surf, sf_m, hx + 3, hy - 1, 9, 2)
        _rect_px(surf, sf_d, hx + 3, hy - 1, 2, 2)
        # Faixa de couro + óculos de aviador brilhantes!
        _rect_px(surf, strap, hx + 3, hy + 1, 9, 1)
        _rect_px(surf, o, hx + 5, hy - 1, 8, 3)
        _rect_px(surf, brass, hx + 6, hy, 2, 2)
        _rect_px(surf, lens, hx + 6, hy, 2, 1)
        _rect_px(surf, lens_h, hx + 7, hy, 1, 1)
        _rect_px(surf, brass, hx + 10, hy, 2, 2)
        _rect_px(surf, lens, hx + 10, hy, 2, 1)
        _rect_px(surf, lens_h, hx + 11, hy, 1, 1)
        _rect_px(surf, brass, hx + 8, hy, 2, 1)
        # Aba safari
        _rect_px(surf, o, hx - 1, hy + 2, 17, 3)
        _rect_px(surf, sf_l, hx, hy + 2, 15, 1)
        _rect_px(surf, sf_m, hx, hy + 3, 15, 1)
        _rect_px(surf, sf_d, hx, hy + 3, 3, 1)

    elif hat_type == "tophat":
        # Cartola preta elegante com brilho cinza e fita dourada
        th_l = (74, 72, 88)
        th_m = (42, 40, 52)
        th_d = (24, 22, 30)
        gold = (252, 208, 74)
        gold_d = (196, 146, 36)
        # Cilindro alto da cartola
        _rect_px(surf, o, hx + 3, hy - 6, 9, 8)
        _rect_px(surf, th_m, hx + 4, hy - 5, 7, 6)
        _rect_px(surf, th_l, hx + 5, hy - 5, 2, 5)
        _rect_px(surf, th_d, hx + 9, hy - 5, 2, 5)
        # Fita dourada brilhante
        _rect_px(surf, gold, hx + 4, hy + 1, 7, 1)
        _rect_px(surf, gold_d, hx + 4, hy + 1, 2, 1)
        # Aba elegante curvada
        _rect_px(surf, o, hx, hy + 2, 15, 3)
        _rect_px(surf, th_l, hx + 1, hy + 2, 13, 1)
        _rect_px(surf, th_m, hx + 1, hy + 3, 13, 1)
        _rect_px(surf, th_d, hx + 1, hy + 3, 3, 1)

    elif hat_type == "scarecrow":
        sc_l = (204, 138, 66)
        sc_m = (158, 98, 42)
        sc_d = (112, 66, 26)
        straw = (248, 212, 86)
        patch = (106, 174, 64)
        _rect_px(surf, o, hx + 5, hy - 6, 5, 3)
        _rect_px(surf, sc_m, hx + 6, hy - 5, 3, 2)
        _rect_px(surf, o, hx + 3, hy - 4, 9, 6)
        _rect_px(surf, sc_l, hx + 4, hy - 3, 7, 3)
        _rect_px(surf, patch, hx + 8, hy - 2, 2, 2)
        _rect_px(surf, straw, hx + 3, hy + 1, 9, 1)
        _rect_px(surf, o, hx - 2, hy + 2, 19, 3)
        _rect_px(surf, sc_d, hx - 1, hy + 2, 17, 2)
        _rect_px(surf, straw, hx - 1, hy + 3, 3, 1)
        _rect_px(surf, straw, hx + 13, hy + 3, 3, 1)

    elif hat_type == "pumpkin":
        pk_l = (255, 156, 48)
        pk_m = (232, 108, 24)
        pk_d = (168, 66, 14)
        stem = (68, 168, 54)
        glow = (255, 224, 92)
        _rect_px(surf, o, hx + 6, hy - 6, 3, 3)
        _rect_px(surf, stem, hx + 7, hy - 5, 2, 2)
        _rect_px(surf, o, hx + 1, hy - 3, 13, 6)
        _rect_px(surf, pk_m, hx + 2, hy - 2, 11, 4)
        _rect_px(surf, pk_l, hx + 5, hy - 2, 5, 3)
        _rect_px(surf, pk_d, hx + 2, hy - 1, 2, 3)
        _rect_px(surf, pk_d, hx + 11, hy - 1, 2, 3)
        _rect_px(surf, glow, hx + 6, hy + 1, 1, 1)
        _rect_px(surf, glow, hx + 9, hy + 1, 1, 1)

    elif hat_type == "cyber_visor":
        hm_m = (48, 72, 98)
        hm_d = (28, 44, 66)
        neon = (78, 238, 255)
        neon_h = (224, 255, 255)
        _rect_px(surf, o, hx + 2, hy - 3, 11, 5)
        _rect_px(surf, hm_m, hx + 3, hy - 2, 9, 3)
        _rect_px(surf, hm_d, hx + 3, hy - 2, 2, 3)
        _rect_px(surf, neon, hx + 6, hy - 3, 3, 1)
        _rect_px(surf, o, hx + 4, hy + 1, 10, 3)
        _rect_px(surf, neon, hx + 5, hy + 2, 8, 1)
        _rect_px(surf, neon_h, hx + 9, hy + 2, 3, 1)


def _draw_stickman_frame(scale, pose="idle", frame_i=0):
    """Desenha um personagem palito pixel-art dentro de sua própria caixa de HITBOX verde neon."""
    w, h = 21 * scale, 31 * scale
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    cx = w // 2
    lw = max(2, scale)
    white = (242, 255, 246)
    neon = (72, 255, 118)
    cyan = (72, 242, 255)
    mag = (255, 72, 186)

    # Caixa de HITBOX wireframe em volta do palito + cantoneiras ciano
    hb = pygame.Rect(scale * 2, scale * 2, w - scale * 4, h - scale * 3)
    pygame.draw.rect(s, (72, 255, 118, 28), hb)
    pygame.draw.rect(s, neon, hb, max(1, scale // 2))
    cs = scale * 3
    for (bx, by, dx, dy) in (
        (hb.left, hb.top, 1, 1),
        (hb.right - 1, hb.top, -1, 1),
        (hb.left, hb.bottom - 1, 1, -1),
        (hb.right - 1, hb.bottom - 1, -1, -1),
    ):
        pygame.draw.line(s, cyan, (bx, by), (bx + dx * cs, by), max(1, scale // 2))
        pygame.draw.line(s, cyan, (bx, by), (bx, by + dy * cs), max(1, scale // 2))

    # Posições do esqueleto do palito conforme a pose
    bob = -scale if (pose == "idle" and frame_i == 1) else 0
    if pose == "jump":
        bob = -scale * 2
    elif pose == "hurt":
        bob = scale
    head_y = scale * 8 + bob
    neck_y = head_y + scale * 4
    hip_y = scale * 19 + bob
    foot_y = h - scale * 3

    # Cabeça redonda vazada de palito (com olhos glitch)
    pygame.draw.circle(s, white, (cx, head_y), scale * 3, lw)
    if pose == "hurt":
        pygame.draw.rect(s, mag, (cx - scale, head_y - scale, scale * 2, scale * 2))
    elif not (pose == "idle" and frame_i == 2):
        pygame.draw.rect(s, neon, (cx + scale // 2, head_y - scale // 2, max(2, scale), max(2, scale)))

    # Tronco
    lean = scale * 2 if pose == "dash" else (-scale if pose == "hurt" else 0)
    pygame.draw.line(s, white, (cx + lean, neck_y), (cx, hip_y), lw)

    # Pernas
    if pose == "walk":
        strides = ((-4, 4), (0, 0), (4, -4), (0, 0))[frame_i % 4]
        pygame.draw.line(s, white, (cx, hip_y), (cx + strides[0] * scale, foot_y), lw)
        pygame.draw.line(s, white, (cx, hip_y), (cx + strides[1] * scale, foot_y), lw)
    elif pose in ("jump", "fall"):
        pygame.draw.line(s, white, (cx, hip_y), (cx - scale * 3, hip_y + scale * 5), lw)
        pygame.draw.line(s, white, (cx, hip_y), (cx + scale * 4, hip_y + scale * 4), lw)
    else:
        pygame.draw.line(s, white, (cx, hip_y), (cx - scale * 3, foot_y), lw)
        pygame.draw.line(s, white, (cx, hip_y), (cx + scale * 3, foot_y), lw)

    # Braços
    sh_y = neck_y + scale * 2
    if pose == "celebrate":
        arm_dy = -scale * 5 if frame_i % 2 == 0 else -scale * 3
        pygame.draw.line(s, white, (cx, sh_y), (cx - scale * 5, sh_y + arm_dy), lw)
        pygame.draw.line(s, white, (cx, sh_y), (cx + scale * 5, sh_y + arm_dy), lw)
    elif pose in ("shoot_idle", "shoot_walk"):
        pygame.draw.line(s, white, (cx, sh_y), (cx + scale * 5, sh_y), lw)
        pygame.draw.line(s, white, (cx, sh_y), (cx - scale * 3, sh_y + scale * 3), lw)
    else:
        pygame.draw.line(s, white, (cx + lean, sh_y), (cx - scale * 4, sh_y + scale * 4), lw)
        pygame.draw.line(s, white, (cx + lean, sh_y), (cx + scale * 4, sh_y + scale * 4), lw)

    return s


def _build_debug_stickman_animations(scale):
    idle = [_draw_stickman_frame(scale, "idle", i) for i in range(3)]
    walk = [_draw_stickman_frame(scale, "walk", i) for i in range(4)]
    jump = _draw_stickman_frame(scale, "jump", 0)
    fall = _draw_stickman_frame(scale, "fall", 0)
    shoot_idle = _draw_stickman_frame(scale, "shoot_idle", 0)
    shoot_walk = [_draw_stickman_frame(scale, "shoot_walk", i) for i in range(2)]
    dash = _draw_stickman_frame(scale, "dash", 0)
    hurt = _draw_stickman_frame(scale, "hurt", 0)
    celebrate = [_draw_stickman_frame(scale, "celebrate", i) for i in range(2)]

    def _flip_pack(pack):
        out = {}
        for k, v in pack.items():
            out[k] = [pygame.transform.flip(f, True, False) for f in v] if isinstance(v, list) else pygame.transform.flip(v, True, False)
        return out

    right = {
        "idle": idle,
        "walk": walk,
        "jump": jump,
        "fall": fall,
        "shoot_idle": shoot_idle,
        "shoot_walk": shoot_walk,
        "dash": dash,
        "hurt": hurt,
        "celebrate": celebrate,
        "run": walk, "run_fire": shoot_walk,
        "rest": [idle[1], idle[2], idle[0]], "apex": jump,
        "land": [idle[1], idle[0]], "brake": fall, "collect": celebrate[0],
        "cast": [shoot_idle, celebrate[1]], "win": [idle[1], *celebrate, celebrate[0]],
    }
    return {"right": right, "left": _flip_pack(right)}


def load_player_animations(raw_player_surf, scale=4, skin_id="classic"):
    """
    Cria todo o conjunto de animações do herói (idle, piscar, andar, pular,
    cair, atirar, dash, dano e vitória) fiel à sprite nativa original,
    com suporte completo a skins (casacos, capas e chapéus).
    """
    if skin_id == "debug_stickman":
        return _build_debug_stickman_animations(scale)
    skin = get_skin_info(skin_id)
    coat_type = skin.get("coat")
    hat_type = skin.get("hat")

    raw_base = _extract_native_base(raw_player_surf)
    raw_pal = _sample_palette(raw_base)
    base, pal = _apply_skin_recolor(raw_base, raw_pal, skin)

    # Canvas 23x35: base 15x25 em (OX=4, OY=10), solas exatamente em y=34.
    # Espaço extra garante que chapéus altos/largos e capas/cachecóis não cortem em nenhum frame.
    CW, CH = 23, 35
    DX, DY = 2, 6  # deslocamento em relação à grade antiga 19x29 (base ia em 2, 4)

    def _new_canvas():
        return pygame.Surface((CW, CH), pygame.SRCALPHA)

    def _draw_torso_core(dst, tx, ty, pose="idle"):
        _draw_back_cloak(dst, pal, coat_type, tx, ty, pose=pose)
        _blit_region(dst, base, 4, 13, 7, 9, tx, ty)
        _draw_coat_overlay(dst, pal, coat_type, tx, ty, pose=pose)

    def _draw_head(dst, hx, hy, pose="idle", face_fn=None):
        _blit_region(dst, base, 0, 0, 15, 13, hx, hy)
        if face_fn is not None:
            face_fn(dst, pal, hx, hy)
        _draw_hat_overlay(dst, pal, hat_type, hx, hy, pose=pose)

    def _draw_base_standing(dst, pose="idle", face_fn=None):
        hx, hy = 2 + DX, 4 + DY
        tx, ty = 6 + DX, 17 + DY
        _draw_back_cloak(dst, pal, coat_type, tx, ty, pose=pose)
        dst.blit(base, (hx, hy))
        _draw_coat_overlay(dst, pal, coat_type, tx, ty, pose=pose)
        # Mantém as mãos por cima da barra do casaco para profundidade natural
        _blit_region(dst, base, 0, 16, 4, 4, hx, hy + 16)
        _blit_region(dst, base, 11, 16, 4, 4, hx + 11, hy + 16)
        if face_fn is not None:
            face_fn(dst, pal, hx, hy)
        _draw_hat_overlay(dst, pal, hat_type, hx, hy, pose=pose)

    # 1. Idle (0: parado, 1: respirando 1px abaixo mantendo pés fixos, 2: piscando)
    idle_0 = _new_canvas()
    _draw_base_standing(idle_0, pose="idle")

    idle_1 = _new_canvas()
    _blit_region(idle_1, base, 0, 22, 15, 3, 2 + DX, 26 + DY)
    _draw_torso_core(idle_1, 6 + DX, 18 + DY, pose="idle")
    _blit_region(idle_1, base, 0, 14, 4, 7, 2 + DX, 19 + DY)
    _blit_region(idle_1, base, 11, 14, 4, 7, 13 + DX, 19 + DY)
    _draw_head(idle_1, 2 + DX, 5 + DY, pose="idle")

    idle_blink = _new_canvas()
    _draw_base_standing(idle_blink, pose="idle", face_fn=_close_eyes)

    # 2. Walk (4 frames com pernas + braços alternados e conectados ao tronco)
    def _make_walk(step_mode):
        s = _new_canvas()
        if step_mode in (1, 3):
            _draw_base_standing(s, pose="walk")
            return s
        head_y = 3 + DY
        body_y = 16 + DY
        if step_mode == 0:
            _draw_leg(s, pal, base, 5 + DX, 24 + DY, is_front=False, stride=-1)
            _draw_leg(s, pal, base, 10 + DX, 24 + DY, is_front=True, stride=2)
            _draw_back_cloak(s, pal, coat_type, 6 + DX, body_y, pose="walk")
            _draw_arm(s, pal, 4 + DX, body_y + 2, dx=1, dy=0, side="back")
            _blit_region(s, base, 4, 13, 7, 9, 6 + DX, body_y)
            _draw_coat_overlay(s, pal, coat_type, 6 + DX, body_y, pose="walk")
            _draw_arm(s, pal, 11 + DX, body_y + 2, dx=-1, dy=0, side="front")
            _draw_head(s, 2 + DX, head_y, pose="walk")
        else:
            _draw_leg(s, pal, base, 5 + DX, 24 + DY, is_front=False, stride=2)
            _draw_leg(s, pal, base, 10 + DX, 24 + DY, is_front=True, stride=-2)
            _draw_back_cloak(s, pal, coat_type, 6 + DX, body_y, pose="walk")
            _draw_arm(s, pal, 4 + DX, body_y + 2, dx=-1, dy=0, side="back")
            _blit_region(s, base, 4, 13, 7, 9, 6 + DX, body_y)
            _draw_coat_overlay(s, pal, coat_type, 6 + DX, body_y, pose="walk")
            _draw_arm(s, pal, 11 + DX, body_y + 2, dx=2, dy=0, side="front")
            _draw_head(s, 2 + DX, head_y, pose="walk")
        return s

    walk_frames = [_make_walk(0), _make_walk(1), _make_walk(2), _make_walk(3)]

    # 3. Jump (subindo: joelho da frente dobrado, braço da frente erguido, sorriso alegre)
    jump_f = _new_canvas()
    _draw_leg(jump_f, pal, base, 5 + DX, 24 + DY, is_front=False, stride=-1)
    _draw_leg(jump_f, pal, base, 10 + DX, 22 + DY, is_front=True, knee_up=True, stride=1)
    _draw_back_cloak(jump_f, pal, coat_type, 6 + DX, 15 + DY, pose="jump")
    _draw_arm(jump_f, pal, 4 + DX, 16 + DY, spread=-1, side="back")
    _blit_region(jump_f, base, 4, 13, 7, 9, 6 + DX, 15 + DY)
    _draw_coat_overlay(jump_f, pal, coat_type, 6 + DX, 15 + DY, pose="jump")
    _draw_arm(jump_f, pal, 13 + DX, 16 + DY, raised=True, side="front")
    _draw_head(jump_f, 2 + DX, 2 + DY, pose="jump", face_fn=_happy_face)

    # 4. Fall (descendo: braços abertos para equilíbrio)
    fall_f = _new_canvas()
    _draw_leg(fall_f, pal, base, 5 + DX, 24 + DY, is_front=False, stride=-1)
    _draw_leg(fall_f, pal, base, 10 + DX, 24 + DY, is_front=True, stride=1)
    _draw_back_cloak(fall_f, pal, coat_type, 6 + DX, 16 + DY, pose="fall")
    _draw_arm(fall_f, pal, 4 + DX, 17 + DY, spread=-2, side="back")
    _blit_region(fall_f, base, 4, 13, 7, 9, 6 + DX, 16 + DY)
    _draw_coat_overlay(fall_f, pal, coat_type, 6 + DX, 16 + DY, pose="fall")
    _draw_arm(fall_f, pal, 13 + DX, 17 + DY, spread=2, side="front")
    _draw_head(fall_f, 2 + DX, 3 + DY, pose="fall")

    # 5. Shoot Idle & Shoot Walk (braço da frente erguido mirando para o chefe + faísca)
    def _make_shoot(base_pose, bx, by):
        s = base_pose.copy()
        s.fill((0, 0, 0, 0), pygame.Rect(13 + DX, 13 + DY, 6, 10))
        _rect_px(s, pal["shirt"], 12 + DX, by + 13, 1, 3)
        _draw_arm(s, pal, 13 + DX, by + 13, raised=True, side="front")
        _rect_px(s, pal["spark"], 13 + DX, by + 7, 2, 2)
        _eyes_up(s, pal, bx, by)
        _draw_hat_overlay(s, pal, hat_type, bx, by, pose="shoot")
        return s

    shoot_idle = _make_shoot(idle_0, 2 + DX, 4 + DY)
    shoot_walk = [
        _make_shoot(walk_frames[0], 2 + DX, 3 + DY),
        _make_shoot(walk_frames[2], 2 + DX, 3 + DY),
    ]

    # 6. Dash (inclinado para frente em alta velocidade + cabelo/capa ao vento)
    dash_f = _new_canvas()
    _draw_leg(dash_f, pal, base, 4 + DX, 24 + DY, is_front=False, stride=-1)
    _draw_leg(dash_f, pal, base, 11 + DX, 22 + DY, is_front=True, knee_up=True, stride=1)
    _draw_back_cloak(dash_f, pal, coat_type, 7 + DX, 16 + DY, pose="dash")
    _draw_arm(dash_f, pal, 5 + DX, 18 + DY, spread=-2, side="back")
    _blit_region(dash_f, base, 4, 13, 7, 9, 7 + DX, 16 + DY)
    _draw_coat_overlay(dash_f, pal, coat_type, 7 + DX, 16 + DY, pose="dash")
    _draw_arm(dash_f, pal, 13 + DX, 17 + DY, spread=2, side="front")
    _draw_head(dash_f, 3 + DX, 3 + DY, pose="dash", face_fn=_eyes_focus)
    if not hat_type:
        _rect_px(dash_f, pal["outline"], 1 + DX, 6 + DY, 2, 1)
        _rect_px(dash_f, pal["hair"], 2 + DX, 5 + DY, 2, 1)

    # 7. Hurt (dano: recuo + susto)
    hurt_f = _new_canvas()
    _draw_leg(hurt_f, pal, base, 5 + DX, 24 + DY, is_front=False, stride=-1)
    _draw_leg(hurt_f, pal, base, 10 + DX, 24 + DY, is_front=True, stride=1)
    _draw_back_cloak(hurt_f, pal, coat_type, 5 + DX, 17 + DY, pose="hurt")
    _draw_arm(hurt_f, pal, 3 + DX, 18 + DY, spread=-2, side="back")
    _blit_region(hurt_f, base, 4, 13, 7, 9, 5 + DX, 17 + DY)
    _draw_coat_overlay(hurt_f, pal, coat_type, 5 + DX, 17 + DY, pose="hurt")
    _draw_arm(hurt_f, pal, 12 + DX, 18 + DY, spread=2, side="front")
    _draw_head(hurt_f, 1 + DX, 4 + DY, pose="hurt", face_fn=_hurt_face)

    # 8. Celebrate (vitória sobre o boss! Braços erguidos + sorriso + pulinho)
    def _make_celebrate(hop_y):
        s = _new_canvas()
        _draw_leg(s, pal, base, 5 + DX, 24 + DY - hop_y, is_front=False, stride=0)
        _draw_leg(s, pal, base, 10 + DX, 24 + DY - hop_y, is_front=True, stride=0)
        _draw_back_cloak(s, pal, coat_type, 6 + DX, 17 + DY - hop_y, pose="celebrate")
        _draw_arm(s, pal, 4 + DX, 17 + DY - hop_y, raised=True, side="back")
        _blit_region(s, base, 4, 13, 7, 9, 6 + DX, 17 + DY - hop_y)
        _draw_coat_overlay(s, pal, coat_type, 6 + DX, 17 + DY - hop_y, pose="celebrate")
        _draw_arm(s, pal, 13 + DX, 17 + DY - hop_y, raised=True, side="front")
        _draw_head(s, 2 + DX, 4 + DY - hop_y, pose="celebrate", face_fn=_happy_face)
        return s

    celebrate_frames = [_make_celebrate(0), _make_celebrate(1)]

    # Poses articuladas na mesma grade, com as botas ancoradas na base.
    def action(body, lean, legs, arms, face=None, pose="walk"):
        frame = _new_canvas()
        for front, (stride,lift) in enumerate(legs):
            _draw_leg(frame, pal, base, (10 if front else 5)+DX, 24+DY-lift,
                      is_front=bool(front), knee_up=lift>0, stride=stride)
        x, y = 6+DX+lean, body+DY
        _draw_torso_core(frame, x, y, pose=pose)
        _draw_head(frame, x-4, y-13, pose=pose, face_fn=face)
        for front, gesture in enumerate(arms):
            _draw_arm(frame, pal, x+(7 if front else -2), y+1,
                      raised=gesture=="up", spread=gesture if isinstance(gesture,int) else 0,
                      side="front" if front else "back")
        return frame

    run = [
        action(16,1,((-2,1),(2,0)),(1,-2)),
        action(17,1,((-1,2),(0,0)),(0,-1)),
        action(15,1,((1,2),(-1,1)),(-2,1)),
        action(16,1,((2,0),(-2,1)),(-2,2)),
        action(17,1,((0,0),(-1,2)),(-1,0)),
        action(15,1,((-1,1),(1,2)),(1,-1)),
    ]
    land = [action(19,1,((-1,0),(1,0)),(-2,1),_close_eyes),
            action(18,0,((-1,0),(1,0)),(-1,1),_eyes_focus)]
    salute = action(17,0,((0,0),(0,0)),(0,"up"),_happy_face)
    native_right = {
        "run": run,
        "run_fire": [_make_shoot(f,3+DX,h+DY) for f,h in zip(run,(3,4,2,3,4,2))],
        "apex": action(15,0,((-1,2),(1,2)),(-2,2),_eyes_up,"jump"),
        "land": land,
        "brake": action(18,-1,((0,0),(2,0)),(-1,2),_eyes_focus,"dash"),
        "collect": salute,
        "cast": [action(18,0,((-1,0),(1,0)),(-1,1),_eyes_focus),
                 action(16,0,((-1,0),(1,0)),("up","up"),_eyes_up,"celebrate")],
        "rest": [action(17,0,((0,0),(0,0)),(0,0),_eyes_up),
                 action(18,0,((0,0),(0,0)),(0,0),_close_eyes),idle_0],
        "win": [land[0],_make_celebrate(1),_make_celebrate(3),salute],
        "idle": [idle_0, idle_1, idle_blink],
        "walk": walk_frames,
        "jump": jump_f,
        "fall": fall_f,
        "shoot_idle": shoot_idle,
        "shoot_walk": shoot_walk,
        "dash": dash_f,
        "hurt": hurt_f,
        "celebrate": celebrate_frames,
    }

    def _scale_up(surf, flip_x=False):
        target = pygame.transform.flip(surf, True, False) if flip_x else surf
        return pygame.transform.scale(target, (CW * scale, CH * scale))

    def _convert_dict(flip_x=False):
        out = {}
        for k, v in native_right.items():
            if isinstance(v, list):
                out[k] = [_scale_up(f, flip_x=flip_x) for f in v]
            else:
                out[k] = _scale_up(v, flip_x=flip_x)
        return out

    return {
        "skin_id": skin["id"],
        "skin_info": skin,
        "right": _convert_dict(flip_x=False),
        "left": _convert_dict(flip_x=True),
        "native_right": native_right,
        "palette": pal,
    }


def _render_proj_grid(grid, palette, scale):
    h = len(grid)
    w = len(grid[0])
    surf = pygame.Surface((w * scale, h * scale), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = palette.get(ch)
            if col is not None:
                pygame.draw.rect(surf, col, (x * scale, y * scale, scale, scale))
    return surf


def make_skin_projectile_sprites(skin_id):
    """Gera sprites pixel-art exclusivos (normal, grande, super e ícone) do projétil de cada skin."""
    skin = get_skin_info(skin_id)
    kind = skin.get("projectile", {}).get("kind", "seed")
    outline = (42, 22, 16)

    if kind == "corn":
        # Espiga de milho dourada com folhinhas na base
        grid = [
            "...OO...",
            "..OYYO..",
            ".OYWWYO.",
            ".OYYYYO.",
            ".OYDYYO.",
            ".OYYDYO.",
            ".OGYYGO.",
            "OGGYYGGO",
            ".OOGGOO.",
            "...OO...",
        ]
        pal = {
            "O": outline,
            "Y": (250, 208, 62),
            "W": (255, 246, 178),
            "D": (208, 152, 28),
            "G": (78, 178, 56),
        }
    elif kind == "leaf_blade":
        # Bumerangue/Lâmina Folha giratória
        grid = [
            "...OOOO..",
            "..OGLLGO.",
            ".OGWLLGO.",
            "OGGLLGOO.",
            "OGLLGO...",
            "OGGGO....",
            ".OGLO....",
            "..OO.....",
        ]
        pal = {
            "O": outline,
            "G": (52, 158, 56),
            "L": (122, 232, 92),
            "W": (228, 255, 198),
        }
    elif kind == "ice_shard":
        # Cristal de Gelo afiado azul-ciano
        grid = [
            "...OO...",
            "..OSSO..",
            "..OCWCO.",
            ".OCWWCO.",
            ".OCCWCO.",
            ".OBCCBO.",
            "..OBBO..",
            "..OBBO..",
            "...OO...",
        ]
        pal = {
            "O": (26, 48, 86),
            "S": (182, 244, 255),
            "W": (244, 252, 255),
            "C": (96, 212, 252),
            "B": (46, 146, 214),
        }
    elif kind == "magnifier":
        # Lupa Investigadora dourada com lente brilhante
        grid = [
            "..OOOO..",
            ".OGYYGO.",
            "OGWCCWGO",
            "OGCCCCGO",
            "OGCCBCGO",
            ".OGYYGO.",
            "..OYYO..",
            "...ODO..",
            "...ODO..",
            "...OO...",
        ]
        pal = {
            "O": outline,
            "G": (188, 134, 48),
            "Y": (244, 196, 84),
            "C": (132, 228, 250),
            "B": (72, 174, 218),
            "W": (242, 252, 255),
            "D": (118, 66, 34),
        }
    elif kind == "sheriff_star":
        # Estrela de Xerife dourada
        grid = [
            "....OO....",
            "...OYYO...",
            "OOOYWWYOOO",
            "OYYYYYYYYO",
            ".OOYWWYOO.",
            "..OYYYYO..",
            ".OYYOOYYO.",
            ".OO....OO.",
        ]
        pal = {
            "O": outline,
            "Y": (252, 206, 62),
            "W": (255, 248, 196),
        }
    elif kind == "arcane_orb":
        # Orbe Arcano violeta com núcleo esmeralda brilhante
        grid = [
            "..OOOO..",
            ".OPPPPO.",
            "OPWGGWPO",
            "OPGWWGPO",
            "OPPGPPPO",
            "ODPPPPDO",
            ".ODPPDO.",
            "..OOOO..",
        ]
        pal = {
            "O": (36, 16, 66),
            "P": (162, 92, 246),
            "D": (102, 46, 178),
            "G": (116, 248, 162),
            "W": (236, 255, 244),
        }
    elif kind == "royal_crown":
        # Coroa Dourada Real com rubis brilhantes
        grid = [
            "O..OO..O",
            "OYOYYOYO",
            "OYYYYYYO",
            "OYRYYRYO",
            "OYYWWYYO",
            "ODDDDDDO",
            ".OOOOOO.",
        ]
        pal = {
            "O": outline,
            "Y": (254, 212, 68),
            "W": (255, 248, 198),
            "D": (204, 146, 28),
            "R": (232, 44, 76),
        }
    elif kind == "straw_flame":
        grid = [
            "..OYYO..",
            ".OYFFYO.",
            "OYFWWFYO",
            "OFRWWFRO",
            ".ORRFFO.",
            "..OYYO..",
            "...OO...",
        ]
        pal = {
            "O": outline,
            "Y": (255, 214, 74),
            "F": (255, 128, 34),
            "R": (228, 52, 38),
            "W": (255, 248, 210),
        }
    elif kind == "pumpkin_blade":
        grid = [
            ".OO..OO.",
            "OGGOFFFO",
            "OFFFFFFO",
            ".OFWWFO.",
            "OFFFFFFO",
            "OFFOGGGO",
            ".OO..OO.",
        ]
        pal = {
            "O": outline,
            "F": (255, 134, 34),
            "G": (108, 228, 82),
            "W": (255, 242, 198),
        }
    elif kind == "rake":
        # Ancinho de ferro com cabo de madeira (estilo bumerangue giratório)
        grid = [
            "O.O.O.O.",
            "OMMMMMMO",
            ".OOOOOO.",
            "...OWO..",
            "...OWO..",
            "...OWO..",
            "...ODO..",
            "...OO...",
        ]
        pal = {
            "O": outline,
            "M": (196, 210, 224),
            "W": (194, 134, 66),
            "D": (132, 82, 36),
        }
    elif kind == "knife":
        # Faca de arremesso afiada com lâmina brilhante
        grid = [
            "...OO...",
            "..OWMO..",
            "..OWMO..",
            ".OWMMO..",
            ".OYYYO..",
            "..ODO...",
            "..ODO...",
            "...O....",
        ]
        pal = {
            "O": outline,
            "W": (244, 252, 255),
            "M": (166, 192, 210),
            "Y": (244, 196, 72),
            "D": (118, 72, 38),
        }
    elif kind == "pistol_bullet":
        # Bala dourada de revólver com rastro brilhante
        grid = [
            "..OO..",
            ".OWYO.",
            "OYYYYO",
            "OYDDYO",
            ".OYYO.",
            ".OFFO.",
            "..OO..",
        ]
        pal = {
            "O": outline,
            "W": (255, 252, 214),
            "Y": (255, 206, 62),
            "D": (206, 134, 28),
            "F": (255, 118, 42),
        }
    elif kind == "crow":
        # Corvo sombrio com olhos brilhantes laranja
        grid = [
            "O......O",
            "OPO..OPO",
            ".OPPPPO.",
            ".OPFYPO.",
            "..OPPO..",
            "..OYYO..",
            "...OO...",
        ]
        pal = {
            "O": outline,
            "P": (56, 44, 78),
            "F": (255, 134, 34),
            "Y": (255, 218, 74),
        }
    elif kind == "binary_bit":
        # Dígito binário neon verde brilhante ("1" / "0")
        grid = [
            "..OOO...",
            ".OGGGO..",
            "OGWOGGO.",
            "OG.OGGO.",
            "OG.OGGO.",
            "OGGOGGO.",
            ".OGGGO..",
            "..OOO...",
        ]
        pal = {
            "O": (12, 28, 18),
            "G": (72, 255, 118),
            "W": (220, 255, 232),
        }
    elif kind == "plasma_bolt":
        grid = [
            "...OO...",
            "..OCCO..",
            ".OCWWCO.",
            "OCWWWWCO",
            ".OCWWCO.",
            "..OCCO..",
            "...OO...",
        ]
        pal = {
            "O": (22, 36, 56),
            "C": (78, 238, 255),
            "W": (232, 255, 255),
        }
    else:
        # Semente Clássica
        grid = [
            "..OO..",
            ".OGGO.",
            "OGWWGO",
            "OGGGOO",
            ".OGGO.",
            ".OYYO.",
            "..OO..",
        ]
        pal = {
            "O": outline,
            "G": (116, 224, 78),
            "W": (232, 255, 196),
            "Y": (250, 218, 84),
        }

    normal = _render_proj_grid(grid, pal, 3)
    big = _render_proj_grid(grid, pal, 4)

    # Versão Super: maior e com aura dourada brilhante
    super_core = _render_proj_grid(grid, pal, 4)
    sw, sh = super_core.get_size()
    super_surf = pygame.Surface((sw + 10, sh + 10), pygame.SRCALPHA)
    pygame.draw.ellipse(super_surf, (255, 220, 74, 130), (0, 0, sw + 10, sh + 10))
    pygame.draw.ellipse(super_surf, (255, 248, 196, 185), (2, 2, sw + 6, sh + 6), 2)
    super_surf.blit(super_core, (5, 5))

    return {
        "normal": normal,
        "big": big,
        "super": super_surf,
        "icon": _render_proj_grid(grid, pal, 3),
    }


def make_skin_weapon_sprite(skin_id):
    """Cria a sprite pixel-art da arma de cada personagem (apontada para a direita, pronta para girar 360°)."""
    if skin_id == "debug_stickman":
        # Arma inexistente: apenas a caixa de HITBOX wireframe da arma!
        w, h = 44, 18
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(s, (255, 72, 186, 48), (1, 1, w - 2, h - 2))
        pygame.draw.rect(s, (255, 72, 186), (1, 1, w - 2, h - 2), 2)
        pygame.draw.line(s, (72, 255, 118), (4, h // 2), (w - 4, h // 2), 1)
        pygame.draw.line(s, (72, 242, 255), (w - 8, 3), (w - 2, h // 2), 2)
        pygame.draw.line(s, (72, 242, 255), (w - 8, h - 4), (w - 2, h // 2), 2)
        return {"right": s, "left": pygame.transform.flip(s, False, True), "dual": False}
    outline = (24, 16, 14)
    if skin_id == "cowboy":
        # Revólver Dourado do Xerife (desenhado em par — Duas Pistolas!)
        grid = [
            "....OOOOOOOOO.",
            "...OMMMMMMMYYO",
            "..OYYMMMMMMOOO",
            "..ODDOOO......",
            ".ODDO.........",
            ".OOO..........",
        ]
        pal = {"O": outline, "M": (204, 214, 224), "Y": (254, 212, 68), "D": (132, 74, 34)}
    elif skin_id == "wizard":
        # Cajado Arcano com orbe brilhante na ponta
        grid = [
            "..........OOOO",
            ".........OPGGO",
            "OOOOOOOOOOGWGO",
            "ODDDDDDDDOPGGO",
            "OOOOOOOO..OOOO",
        ]
        pal = {"O": outline, "D": (118, 66, 36), "P": (176, 98, 248), "G": (118, 248, 162), "W": (240, 255, 246)}
    elif skin_id == "straw_farmer":
        # Ancinho de ferro com cabo de madeira
        grid = [
            "...........OO.",
            "..........OMMO",
            "OOOOOOOOOOMMO.",
            "OWWWWWWWWWMOO.",
            "OOOOOOOOOOMMO.",
            "..........OMMO",
            "...........OO.",
        ]
        pal = {"O": outline, "W": (188, 128, 62), "M": (196, 210, 224)}
    elif skin_id == "explorer":
        # Faca de caça prateada
        grid = [
            ".....OOOOOO...",
            "OOOOOWWWWWWO..",
            "ODDDYMMMMMMMO.",
            "OOOOOOMMMMMO..",
            ".....OOOOOO...",
        ]
        pal = {"O": outline, "D": (112, 68, 34), "Y": (244, 198, 72), "W": (244, 252, 255), "M": (162, 188, 206)}
    elif skin_id == "winter_parka":
        # Cajado / Lança de Gelo
        grid = [
            "..........OOO.",
            ".........OCWCO",
            "OOOOOOOOOCWWCO",
            "OBBBBBBBBOCWCO",
            "OOOOOOOO..OOO.",
        ]
        pal = {"O": outline, "B": (68, 146, 196), "C": (112, 228, 255), "W": (242, 252, 255)}
    elif skin_id == "detective":
        # Revólver Investigador clássico
        grid = [
            "....OOOOOOOO..",
            "...OMMMMMMMMO.",
            "..ODDMMMMMMOO.",
            "..ODDOO.......",
            ".ODDO.........",
            ".OOO..........",
        ]
        pal = {"O": outline, "M": (132, 142, 156), "D": (146, 94, 52)}
    elif skin_id == "royal_lord":
        # Espada Real Dourada com rubi
        grid = [
            "....OO........",
            "OOOOYYOOOOOOOO",
            "ORRYWWWWWWWWWO",
            "OOOOYYOOOOOOO.",
            "....OO........",
        ]
        pal = {"O": outline, "Y": (254, 212, 68), "R": (232, 48, 78), "W": (255, 250, 212)}
    elif skin_id == "scarecrow_legend":
        # Foice Sombria Flamejante
        grid = [
            "..........OOOO",
            ".........OYYFO",
            "OOOOOOOOOOFRO.",
            "ODDDDDDDD.OO..",
            "OOOOOOOO......",
        ]
        pal = {"O": outline, "D": (96, 62, 36), "Y": (255, 214, 72), "F": (255, 128, 34), "R": (224, 52, 38)}
    elif skin_id == "pumpkin_knight":
        # Canhão de Abóbora Flamejante
        grid = [
            "..OOOOOOOOOO..",
            ".OFFFOOOFFFYO.",
            "OFFFFFYYFFFFYO",
            "OFFFFFYYFFFFYO",
            ".OFFFOOOFFFYO.",
            "..OOOOOOOOOO..",
        ]
        pal = {"O": outline, "F": (246, 122, 32), "Y": (255, 222, 78)}
    elif skin_id == "cyber_gardener":
        # Rifle de Plasma Neon Ciano
        grid = [
            "....OOOOOOOOOO",
            "..OOBBCCCCCCWO",
            "OOBBCCCCCCCCWO",
            "OOBBBBBBBBOOOO",
            "..OOBB........",
        ]
        pal = {"O": (20, 30, 46), "B": (52, 98, 134), "C": (78, 238, 255), "W": (236, 255, 255)}
    else:
        # Clássico: Lança-Sementes Verde da Horta
        grid = [
            "....OOOOOOOO..",
            "..OOGGGGGGGYO.",
            "OOWWGGGGGWWYO.",
            "OOWWGGGGGGGO..",
            "..OOWW........",
        ]
        pal = {"O": outline, "W": (162, 102, 48), "G": (78, 198, 72), "Y": (244, 214, 74)}

    spr_r = _render_proj_grid(grid, pal, 3)
    spr_l = pygame.transform.flip(spr_r, False, True)
    return {"right": spr_r, "left": spr_l, "dual": (skin_id == "cowboy")}
