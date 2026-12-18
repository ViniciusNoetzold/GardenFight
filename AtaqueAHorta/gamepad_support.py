import pygame


class GamepadManager:
    """
    Suporte unificado a controles (Xbox / PlayStation / genéricos SDL2):
    - Hot-plug automático (JOYDEVICEADDED / JOYDEVICEREMOVED)
    - Combate 100% jogável (movimento, pulo, queda rápida, tiro, dash, super, horta, pausa)
    - Navegação de menus/draft/lojas traduzindo D-Pad/Analógico/botões em ações e eventos de teclado/cursor
    """

    DEADZONE = 0.30
    NAV_REPEAT_DELAY = 0.28
    NAV_REPEAT_RATE = 0.14

    def __init__(self):
        self.joysticks = {}
        self.active_id = None
        self._nav_dir = (0, 0)
        self._nav_timer = 0.0
        self._prev_rt = False
        self._prev_lt = False
        self._prev_down = False
        self.cursor_x = 640.0
        self.cursor_y = 360.0
        self.using_gamepad = False
        self._init_joysticks()

    def _init_joysticks(self):
        try:
            if not pygame.joystick.get_init():
                pygame.joystick.init()
            for idx in range(pygame.joystick.get_count()):
                js = pygame.joystick.Joystick(idx)
                js.init()
                iid = js.get_instance_id()
                self.joysticks[iid] = js
                if self.active_id is None:
                    self.active_id = iid
        except Exception:
            pass

    def is_connected(self):
        return self.active_id is not None and self.active_id in self.joysticks

    def device_name(self):
        js = self.joysticks.get(self.active_id)
        if js is None:
            return ""
        try:
            return str(js.get_name())
        except Exception:
            return "Controle"

    def active_joystick(self):
        if self.active_id in self.joysticks:
            return self.joysticks[self.active_id]
        if self.joysticks:
            self.active_id = next(iter(self.joysticks.keys()))
            return self.joysticks[self.active_id]
        return None

    def handle_device_event(self, evento):
        """Processa hot-plug de controles. Retorna mensagem de status ou None."""
        if evento.type == pygame.JOYDEVICEADDED:
            try:
                js = pygame.joystick.Joystick(evento.device_index)
                js.init()
                iid = js.get_instance_id()
                self.joysticks[iid] = js
                self.active_id = iid
                self.using_gamepad = True
                return f"Controle conectado: {js.get_name()[:24]}"
            except Exception:
                return None
        if evento.type == pygame.JOYDEVICEREMOVED:
            iid = getattr(evento, "instance_id", None)
            if iid in self.joysticks:
                del self.joysticks[iid]
            if self.active_id == iid:
                self.active_id = next(iter(self.joysticks.keys()), None)
            return "Controle desconectado"
        return None

    def _read_axis(self, js, idx):
        try:
            if idx < js.get_numaxes():
                return float(js.get_axis(idx))
        except Exception:
            pass
        return 0.0

    def _read_hat(self, js):
        try:
            if js.get_numhats() > 0:
                hx, hy = js.get_hat(0)
                return int(hx), int(hy)
        except Exception:
            pass
        return 0, 0

    def _read_button(self, js, idx):
        try:
            if idx < js.get_numbuttons():
                return bool(js.get_button(idx))
        except Exception:
            pass
        return False

    def get_combat_state(self):
        """
        Retorna estado contínuo de combate para o frame atual:
        - move_dir: -1, 0 ou 1
        - shoot_held: bool (X/Square ou RT)
        - dash_trigger_edge: bool (borda de subida do LT)
        - fastfall_edge: bool (borda de subida do analógico/hat para baixo)
        """
        js = self.active_joystick()
        if js is None:
            return {"move_dir": 0, "shoot_held": False, "dash_edge": False, "fastfall_edge": False}

        ax = self._read_axis(js, 0)
        ay = self._read_axis(js, 1)
        hx, hy = self._read_hat(js)

        move_dir = 0
        if hx < 0 or ax < -self.DEADZONE:
            move_dir = -1
        elif hx > 0 or ax > self.DEADZONE:
            move_dir = 1

        # Gatilhos SDL2 (Xbox/PS): axis 4 = LT, axis 5 = RT (vão de -1 a +1)
        lt_val = self._read_axis(js, 4)
        rt_val = self._read_axis(js, 5)
        rt_down = rt_val > 0.25
        lt_down = lt_val > 0.25
        down_now = (hy < 0) or (ay > 0.65)

        shoot_held = self._read_button(js, 2) or rt_down
        dash_edge = lt_down and not self._prev_lt
        fastfall_edge = down_now and not self._prev_down

        self._prev_rt = rt_down
        self._prev_lt = lt_down
        self._prev_down = down_now

        if move_dir != 0 or shoot_held or dash_edge or fastfall_edge:
            self.using_gamepad = True

        return {
            "move_dir": move_dir,
            "shoot_held": shoot_held,
            "dash_edge": dash_edge,
            "fastfall_edge": fastfall_edge,
        }

    def map_combat_button(self, button_idx):
        """Mapeia JOYBUTTONDOWN em combate para uma ação lógica."""
        self.using_gamepad = True
        mapping = {
            0: "JUMP",          # A / Cross
            1: "DASH",          # B / Circle
            2: "SHOOT",         # X / Square
            3: "SUPER",         # Y / Triangle
            4: "CYCLE_PLANT",   # LB / L1
            5: "GARDEN_ACT",    # RB / R1
            6: "TOGGLE_AUTO",   # Back / Share
            7: "PAUSE",         # Start / Options
        }
        return mapping.get(int(button_idx))

    def map_ui_button(self, button_idx, state):
        """
        Traduz JOYBUTTONDOWN fora de combate para um pygame.K_* compatível com os handlers existentes,
        ou 'CONFIRM_CLICK' / 'MODE_PREV' / 'MODE_NEXT'.
        """
        self.using_gamepad = True
        b = int(button_idx)
        if state=="GAME_OVER" and b in (2,3):
            return pygame.K_r if b==2 else pygame.K_k
        if state=="STORY_MAP" and b==8:
            return pygame.K_l
        if state=="STORY_MAP" and b==7:
            return pygame.K_v
        if state in ("STORY_MAP","VICTORY") and b==6:
            return pygame.K_9
        if state=="STORY_MAP" and b==3:
            return pygame.K_c
        if state=="STORY_MAP" and b==9:
            return pygame.K_t
        if b == 0:  # A / Cross
            if state == "MENU":
                return "CONFIRM_CLICK"
            return pygame.K_RETURN
        if b == 1:  # B / Circle
            return pygame.K_ESCAPE
        if b == 2:  # X / Square
            if state in ("STORY_MAP","UPGRADE_DRAFT"):
                return pygame.K_r
            if state == "SKINS":
                return pygame.K_SPACE
            return pygame.K_SPACE
        if b == 3:  # Y / Triangle
            if state == "STORY_CUTSCENE":
                return pygame.K_LEFT
            if state == "UPGRADE_DRAFT":
                return pygame.K_r
            return pygame.K_TAB
        if b == 4:  # LB / L1
            return "TAB_PREV"
        if b == 5:  # RB / R1
            return "TAB_NEXT"
        if b == 7:  # Start
            return pygame.K_RETURN
        return None

    def poll_ui_navigation(self, dt):
        """
        Lê D-Pad / Analógico esquerdo em menus e retorna uma lista de pygame.K_* (UP/DOWN/LEFT/RIGHT)
        com auto-repeat suave para navegar listas, abas e cartas.
        """
        js = self.active_joystick()
        if js is None:
            self._nav_dir = (0, 0)
            self._nav_timer = 0.0
            return []

        ax = self._read_axis(js, 0)
        ay = self._read_axis(js, 1)
        hx, hy = self._read_hat(js)

        dx = -1 if (hx < 0 or ax < -0.55) else (1 if (hx > 0 or ax > 0.55) else 0)
        dy = -1 if (hy > 0 or ay < -0.55) else (1 if (hy < 0 or ay > 0.55) else 0)
        cur_dir = (dx, dy)

        if cur_dir == (0, 0):
            self._nav_dir = (0, 0)
            self._nav_timer = 0.0
            return []

        self.using_gamepad = True
        emit = False
        if cur_dir != self._nav_dir:
            self._nav_dir = cur_dir
            self._nav_timer = self.NAV_REPEAT_DELAY
            emit = True
        else:
            self._nav_timer -= dt
            if self._nav_timer <= 0.0:
                self._nav_timer = self.NAV_REPEAT_RATE
                emit = True

        if not emit:
            return []

        keys = []
        if dx < 0:
            keys.append(pygame.K_LEFT)
        elif dx > 0:
            keys.append(pygame.K_RIGHT)
        if dy < 0:
            keys.append(pygame.K_UP)
        elif dy > 0:
            keys.append(pygame.K_DOWN)
        return keys
