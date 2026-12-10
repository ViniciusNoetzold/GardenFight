import pygame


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
        "pants": tuple(base.get_at((7, 21))[:3]),
        "pants_d": tuple(base.get_at((5, 20))[:3]),
        "boot": tuple(base.get_at((9, 23))[:3]),
        "boot_d": tuple(base.get_at((5, 22))[:3]),
        "boot_o": tuple(base.get_at((4, 24))[:3]),
        "spark": (164, 246, 112),
        "eye_w": (250, 246, 236),
    }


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
    """Desenha braço conectado ao ombro com manga vermelha + mão bege fiel ao original."""
    o, r, rd, s, ss = pal["outline"], pal["shirt"], pal["shirt_d"], pal["skin"], pal["skin_s"]
    if raised:
        # Braço erguido para cima conectado ao ombro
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
    # Balanço natural conectado ao tronco
    ax = x + dx
    ay = y + dy
    _rect_px(surf, o, ax - 1, ay - 1, 4, 6)
    _rect_px(surf, r if side == "front" else rd, ax, ay, 2, 2)
    _rect_px(surf, s if side == "front" else ss, ax, ay + 2, 2, 2)


def _draw_leg(surf, pal, base, x, y, is_front=True, knee_up=False, stride=0):
    """Desenha perna azul + bota marrom exata da sprite original."""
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


def _close_eyes(surf, pal, hx=2, hy=4):
    """Fecha os olhos na cabeça para animação natural de piscar."""
    s, e = pal["skin"], pal["eye"]
    for ex in (7 + hx, 11 + hx):
        _rect_px(surf, s, ex, 7 + hy)
        _rect_px(surf, e, ex, 8 + hy)


def _eyes_up(surf, pal, hx=2, hy=4):
    """Olhar focado para cima ao atirar sementes."""
    s, e = pal["skin"], pal["eye"]
    for ex in (7 + hx, 11 + hx):
        _rect_px(surf, e, ex, 6 + hy, 1, 2)
        _rect_px(surf, s, ex, 8 + hy)
    _rect_px(surf, e, 8 + hx, 10 + hy, 2, 1)


def _eyes_focus(surf, pal, hx=2, hy=4):
    """Olhos semicerrados focado para Dash."""
    s, e = pal["skin"], pal["eye"]
    for ex in (7 + hx, 11 + hx):
        _rect_px(surf, s, ex, 7 + hy)
        _rect_px(surf, e, ex, 8 + hy)


def _hurt_face(surf, pal, hx=2, hy=4):
    """Expressão de susto/dano (olhos arregalados + boca aberta)."""
    e, ew = pal["eye"], pal["eye_w"]
    for ex in (7 + hx, 11 + hx):
        _rect_px(surf, ew, ex - 1, 7 + hy, 1, 2)
        _rect_px(surf, e, ex, 7 + hy, 1, 2)
    _rect_px(surf, e, 8 + hx, 10 + hy, 2, 2)


def _happy_face(surf, pal, hx=2, hy=4):
    """Sorriso alegre fiel ao estilo do personagem."""
    e = pal["eye"]
    _rect_px(surf, e, 8 + hx, 10 + hy, 3, 1)
    _rect_px(surf, e, 11 + hx, 9 + hy, 1, 1)


def load_player_animations(raw_player_surf, scale=4):
    """
    Cria todo o conjunto de animações do herói (idle, piscar, andar, pular,
    cair, atirar, dash, dano e vitória) fiel à sprite nativa original.
    """
    base = _extract_native_base(raw_player_surf)
    pal = _sample_palette(base)

    # Canvas 19x29: base 15x25 em (ox=2, oy=4), solas das botas exatamente em y=28
    CW, CH = 19, 29

    def _new_canvas():
        return pygame.Surface((CW, CH), pygame.SRCALPHA)

    def _draw_torso_core(dst, tx=6, ty=17):
        _blit_region(dst, base, 4, 13, 7, 9, tx, ty)

    def _draw_head(dst, hx=2, hy=4):
        _blit_region(dst, base, 0, 0, 15, 13, hx, hy)

    # 1. Idle (0: original exato, 1: respirando 1px abaixo mantendo pés fixos, 2: piscando)
    idle_0 = _new_canvas()
    idle_0.blit(base, (2, 4))

    idle_1 = _new_canvas()
    # Pernas/botas fixas na base, cabeça e tronco descem 1px
    _blit_region(idle_1, base, 0, 22, 15, 3, 2, 26)
    _draw_torso_core(idle_1, 6, 18)
    _blit_region(idle_1, base, 0, 14, 4, 7, 2, 19)
    _blit_region(idle_1, base, 11, 14, 4, 7, 13, 19)
    _draw_head(idle_1, 2, 5)

    idle_blink = idle_0.copy()
    _close_eyes(idle_blink, pal, 2, 4)

    # 2. Walk (4 frames com pernas + braços alternados e conectados ao tronco)
    def _make_walk(step_mode):
        s = _new_canvas()
        if step_mode in (1, 3):
            s.blit(base, (2, 4))
            return s
        head_y = 3
        body_y = 16
        if step_mode == 0:
            # Passo A: perna direita avança, esquerda atrás; braço traseiro vai à frente, dianteiro vai atrás
            _draw_leg(s, pal, base, 5, 24, is_front=False, stride=-1)
            _draw_leg(s, pal, base, 10, 24, is_front=True, stride=2)
            _draw_arm(s, pal, 4, body_y + 2, dx=1, dy=0, side="back")
            _draw_torso_core(s, 6, body_y)
            _draw_arm(s, pal, 11, body_y + 2, dx=-1, dy=0, side="front")
            _draw_head(s, 2, head_y)
        else:
            # Passo B: perna esquerda avança, direita atrás; braço traseiro vai atrás, dianteiro à frente
            _draw_leg(s, pal, base, 5, 24, is_front=False, stride=2)
            _draw_leg(s, pal, base, 10, 24, is_front=True, stride=-2)
            _draw_arm(s, pal, 4, body_y + 2, dx=-1, dy=0, side="back")
            _draw_torso_core(s, 6, body_y)
            _draw_arm(s, pal, 11, body_y + 2, dx=2, dy=0, side="front")
            _draw_head(s, 2, head_y)
        return s

    walk_frames = [_make_walk(0), _make_walk(1), _make_walk(2), _make_walk(3)]

    # 3. Jump (subindo: joelho da frente dobrado, braço da frente erguido, sorriso alegre)
    jump_f = _new_canvas()
    _draw_leg(jump_f, pal, base, 5, 24, is_front=False, stride=-1)
    _draw_leg(jump_f, pal, base, 10, 22, is_front=True, knee_up=True, stride=1)
    _draw_arm(jump_f, pal, 4, 16, spread=-1, side="back")
    _draw_torso_core(jump_f, 6, 15)
    _draw_arm(jump_f, pal, 13, 16, raised=True, side="front")
    _draw_head(jump_f, 2, 2)
    _happy_face(jump_f, pal, 2, 2)

    # 4. Fall (descendo: braços abertos para equilíbrio)
    fall_f = _new_canvas()
    _draw_leg(fall_f, pal, base, 5, 24, is_front=False, stride=-1)
    _draw_leg(fall_f, pal, base, 10, 24, is_front=True, stride=1)
    _draw_arm(fall_f, pal, 4, 17, spread=-2, side="back")
    _draw_torso_core(fall_f, 6, 16)
    _draw_arm(fall_f, pal, 13, 17, spread=2, side="front")
    _draw_head(fall_f, 2, 3)

    # 5. Shoot Idle & Shoot Walk (braço da frente erguido mirando para o chefe + faísca)
    def _make_shoot(base_pose, bx=2, by=4):
        s = base_pose.copy()
        s.fill((0, 0, 0, 0), pygame.Rect(13, 13, 6, 10))
        _rect_px(s, pal["shirt"], 12, by + 13, 1, 3)
        _draw_arm(s, pal, 13, by + 13, raised=True, side="front")
        _rect_px(s, pal["spark"], 13, by + 7, 2, 2)
        _eyes_up(s, pal, bx, by)
        return s

    shoot_idle = _make_shoot(idle_0, 2, 4)
    shoot_walk = [
        _make_shoot(walk_frames[0], 2, 3),
        _make_shoot(walk_frames[2], 2, 3),
    ]

    # 6. Dash (inclinado para frente em alta velocidade + cabelo ao vento)
    dash_f = _new_canvas()
    _draw_leg(dash_f, pal, base, 4, 24, is_front=False, stride=-1)
    _draw_leg(dash_f, pal, base, 11, 22, is_front=True, knee_up=True, stride=1)
    _draw_arm(dash_f, pal, 5, 18, spread=-2, side="back")
    _draw_torso_core(dash_f, 7, 16)
    _draw_arm(dash_f, pal, 13, 17, spread=2, side="front")
    _draw_head(dash_f, 3, 3)
    _eyes_focus(dash_f, pal, 3, 3)
    _rect_px(dash_f, pal["outline"], 1, 6, 2, 1)
    _rect_px(dash_f, pal["hair"], 2, 5, 2, 1)

    # 7. Hurt (dano: recuo + susto)
    hurt_f = _new_canvas()
    _draw_leg(hurt_f, pal, base, 5, 24, is_front=False, stride=-1)
    _draw_leg(hurt_f, pal, base, 10, 24, is_front=True, stride=1)
    _draw_arm(hurt_f, pal, 3, 18, spread=-2, side="back")
    _draw_torso_core(hurt_f, 5, 17)
    _draw_arm(hurt_f, pal, 12, 18, spread=2, side="front")
    _draw_head(hurt_f, 1, 4)
    _hurt_face(hurt_f, pal, 1, 4)

    # 8. Celebrate (vitória sobre o boss! Braços erguidos + sorriso + pulinho)
    def _make_celebrate(hop_y):
        s = _new_canvas()
        _draw_leg(s, pal, base, 5, 24 - hop_y, is_front=False, stride=0)
        _draw_leg(s, pal, base, 10, 24 - hop_y, is_front=True, stride=0)
        _draw_arm(s, pal, 4, 17 - hop_y, raised=True, side="back")
        _draw_torso_core(s, 6, 17 - hop_y)
        _draw_arm(s, pal, 13, 17 - hop_y, raised=True, side="front")
        _draw_head(s, 2, 4 - hop_y)
        _happy_face(s, pal, 2, 4 - hop_y)
        return s

    celebrate_frames = [_make_celebrate(0), _make_celebrate(1)]

    native_right = {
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
        "right": _convert_dict(flip_x=False),
        "left": _convert_dict(flip_x=True),
        "native_right": native_right,
        "palette": pal,
    }
