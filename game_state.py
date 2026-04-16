# game_state.py — Dijkstra Quest
# Center state machine: load levels, process input, and drive game logic.

import pygame
from constants import *
from graph import Graph
from entities import Player, Monster
from levels import get_level, get_donate_level


class S:
    MENU = 'menu'
    INTRO = 'intro'
    PLAYING = 'playing'
    LEVEL_DONE = 'level_done'
    GAME_OVER = 'game_over'
    VICTORY = 'victory'


class GameState:
    TOTAL_LEVELS = 10

    def __init__(self):
        self.current_level = 1
        self.is_secret = False
        self.show_hint = True
        self.hovered_node = None
        self._msg = ''
        self._msg_timer = 0
        self.fail_reason = ''
        self.state = S.MENU
        self.selected_level = 1
        self.level_hint_enabled = True
        self.level_weighted = True
        self.prev_player_node = None
        self.monster_sleep_turns = 2
        self.monster_sleep_left = self.monster_sleep_turns
        self._load_level(1)

    # ── Layout helpers ───────────────────────────────────────────────────
    @staticmethod
    def menu_level_rect(level):
        cols = 5
        idx = level - 1
        row = idx // cols
        col = idx % cols
        x0 = 165
        y0 = 250
        w = 144
        h = 62
        gapx = 16
        gapy = 18
        x = x0 + col * (w + gapx)
        y = y0 + row * (h + gapy)
        return pygame.Rect(x, y, w, h)

    @staticmethod
    def menu_donate_rect():
        return pygame.Rect(405, 430, 290, 58)

    @staticmethod
    def intro_start_rect():
        return pygame.Rect(390, 548, 320, 56)

    @staticmethod
    def intro_back_rect():
        return pygame.Rect(150, 548, 180, 56)

    @staticmethod
    def bonus_button_rect():
        return pygame.Rect(AREA_X + AREA_W - 136, AREA_Y + 12, 118, 54)

    @staticmethod
    def next_button_rect():
        return pygame.Rect(610, 450, 210, 56)

    @staticmethod
    def menu_button_rect():
        return pygame.Rect(280, 450, 210, 56)

    # ── Level loading ────────────────────────────────────────────────────
    def _load_level(self, n=None, secret=False):
        if secret:
            cfg = get_donate_level()
            self.current_level = 0
            self.is_secret = True
        else:
            cfg = get_level(n if n is not None else self.current_level)
            self.current_level = n if n is not None else self.current_level
            self.is_secret = False

        self.cfg = cfg
        self.graph = Graph(cfg['nodes'], cfg['edges'])
        self.player = Player(cfg['player_start'])

        if 'monster_starts' in cfg:
            starts = list(cfg['monster_starts'])
        elif 'monster_start' in cfg:
            starts = [cfg['monster_start']]
        else:
            starts = []

        # Monster nay di 1 node moi luot, khong con co che tang toc.
        self.monsters = [Monster(s) for s in starts]

        self.stars = set(cfg.get('stars', []))
        self.exit_node = cfg['exit']
        self.level_name = cfg['name']
        self.level_tip = cfg['tip']
        self.turn_count = 0
        self.fail_reason = ''
        self.bonus_time_added = 0
        self.bonus_time_left = 20 if not cfg.get('secret') else 0
        self.bonus_used_clicks = 0
        self.time_limit_fixed = cfg.get('time_limit_fixed')
        self.level_hint_enabled = cfg.get('show_hint_path', True)
        self.level_weighted = cfg.get('weighted', True)
        self.prev_player_node = self.player.node
        self._refresh_path_info()
        self.monster_sleep_left = self.monster_sleep_turns

        if self.time_limit_fixed is not None:
            self.base_time_limit = float(self.time_limit_fixed)
        else:
            self.base_time_limit = self.shortest_to_exit + 6 if self.shortest_to_exit < 1e8 else float('inf')
        self.level_time_limit = self.base_time_limit + self.bonus_time_added

    def _refresh_path_info(self):
        if self.level_weighted:
            shortest_fn = self.graph.shortest_path
            avoid_fn = self.graph.shortest_path_avoiding
        else:
            shortest_fn = self.graph.shortest_path_unweighted
            avoid_fn = self.graph.shortest_path_unweighted

        self.shortest_to_exit, self.shortest_path = shortest_fn(self.player.node, self.exit_node)

        if not self.level_hint_enabled:
            self.hint_cost, self.hint_path = self.shortest_to_exit, []
            return

        forbidden = set()
        for m in self.monsters:
            if m.node != self.player.node:
                c, p = shortest_fn(m.node, self.player.node)
                if p:
                    forbidden.update(p)
                    forbidden.add(m.node)

        self.hint_cost, self.hint_path = avoid_fn(
            self.player.node, self.exit_node, forbidden=forbidden
        )
        if self.hint_cost == float('inf') or not self.hint_path:
            self.hint_cost, self.hint_path = self.shortest_to_exit, self.shortest_path

    # ── Event handling ───────────────────────────────────────────────────
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_node = self._node_at(event.pos)

        if self.state == S.MENU:
            self._handle_menu(event)
        elif self.state == S.INTRO:
            self._handle_intro(event)
        elif self.state == S.PLAYING:
            self._handle_playing(event)
        elif self.state == S.LEVEL_DONE:
            self._handle_level_done(event)
        elif self.state in (S.GAME_OVER, S.VICTORY):
            self._handle_end(event)

    def _handle_menu(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for level in range(1, self.TOTAL_LEVELS + 1):
                if self.menu_level_rect(level).collidepoint(ev.pos):
                    self.selected_level = level
                    self._load_level(level)
                    self.state = S.INTRO
                    return
            if self.menu_donate_rect().collidepoint(ev.pos):
                self.selected_level = 0
                self._load_level(secret=True)
                self.state = S.INTRO
                return

        if ev.type == pygame.KEYDOWN:
            if pygame.K_1 <= ev.key <= pygame.K_9:
                level = ev.key - pygame.K_0
                if level <= self.TOTAL_LEVELS:
                    self.selected_level = level
                    self._load_level(level)
                    self.state = S.INTRO
            elif ev.key == pygame.K_0:
                self.selected_level = 10
                self._load_level(10)
                self.state = S.INTRO
            elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.selected_level = 1
                self._load_level(1)
                self.state = S.INTRO

    def _handle_intro(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.intro_back_rect().collidepoint(ev.pos):
                self.state = S.MENU
                return
            if self.intro_start_rect().collidepoint(ev.pos):
                self.state = S.PLAYING
                return
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.state = S.PLAYING
            elif ev.key == pygame.K_ESCAPE:
                self.state = S.MENU

    def _handle_playing(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_h:
                self.show_hint = not self.show_hint
            elif ev.key == pygame.K_r:
                if self.is_secret:
                    self._load_level(secret=True)
                else:
                    self._load_level(self.current_level)
                self.state = S.INTRO
            elif ev.key == pygame.K_ESCAPE:
                self.state = S.MENU

        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.bonus_time_left > 0 and self.bonus_button_rect().collidepoint(ev.pos):
                self._add_bonus_time()
                return
            node = self._node_at(ev.pos)
            if node is not None:
                self._try_move(node)

    def _handle_level_done(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.next_button_rect().collidepoint(ev.pos):
                if not self.is_secret and self.current_level < self.TOTAL_LEVELS:
                    self.current_level += 1
                    self._load_level(self.current_level)
                    self.state = S.INTRO
                else:
                    self.state = S.MENU
                return
            if self.menu_button_rect().collidepoint(ev.pos):
                self.state = S.MENU
                return
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_SPACE):
            if not self.is_secret and self.current_level < self.TOTAL_LEVELS:
                self.current_level += 1
                self._load_level(self.current_level)
                self.state = S.INTRO
            else:
                self.state = S.MENU

    def _handle_end(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_r:
                if self.is_secret:
                    self._load_level(secret=True)
                else:
                    self._load_level(self.current_level)
                self.state = S.INTRO
            elif ev.key == pygame.K_m:
                self.current_level = 1
                self._load_level(1)
                self.state = S.MENU
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.menu_button_rect().collidepoint(ev.pos):
                self.current_level = 1
                self._load_level(1)
                self.state = S.MENU

    def _add_bonus_time(self):
        if self.bonus_time_left <= 0:
            return
        add = min(4, self.bonus_time_left)
        self.bonus_time_left -= add
        self.bonus_time_added += add
        self.level_time_limit = self.base_time_limit + self.bonus_time_added
        self.bonus_used_clicks += 1
        self._show_msg(f'Đã cộng thêm +{add:.0f}s thời gian!', 1500)

    # ── Core move logic ────────────────────────────────────────────────
    def _try_move(self, target):
        if target == self.player.node:
            return
        neighbors = [n for n, _ in self.graph.neighbors(self.player.node)]
        if target not in neighbors:
            return

        old_player_node = self.player.node
        w = self.player.move(self.graph, target)
        if w is None:
            return
        self.prev_player_node = old_player_node
        self.turn_count += 1

        if self.player.total_time > self.level_time_limit:
            self.fail_reason = f'Hết thời gian! Giới hạn của màn này là {self.level_time_limit:.0f}s.'
            self.state = S.GAME_OVER
            return

        if any(m.node == self.player.node for m in self.monsters):
            self.fail_reason = 'Quái vật đã bắt được bạn!'
            self.state = S.GAME_OVER
            return

        if self.player.try_collect_star(self.stars):
            collected = len(self.player.stars_collected)
            total = len(self.stars)
            self._show_msg(f'★ Đã nhặt ngôi sao! ({collected}/{total})', 1600)

        self._refresh_path_info()

        # Màn hoàn thành ngay khi chạm cổng thoát, không cần đủ sao.
        if target == self.exit_node:
            self.state = S.LEVEL_DONE
            return

        if self._advance_monsters():
            self.fail_reason = 'Quái vật đã bắt được bạn!'
            self.state = S.GAME_OVER
            return

        if self.player.total_time > self.level_time_limit:
            self.fail_reason = f'Hết thời gian! Giới hạn của màn này là {self.level_time_limit:.0f}s.'
            self.state = S.GAME_OVER
            return

    def _advance_monsters(self):
        # Quái vật chỉ ngủ 2 lượt đầu của màn chơi.
        # Sau đó chúng đi 1 node mỗi lượt của người chơi, không ngủ lại nữa.
        if not self.monsters:
            return False

        if self.monster_sleep_left > 0:
            self.monster_sleep_left -= 1
            return False

        chase_target = self.player.node
        if len(self.monsters) == 1:
            m = self.monsters[0]
            next_node = m.next_step(self.graph, chase_target)
            if next_node is not None:
                old = m.node
                m.node = next_node
                m.path_preview = [old, m.node]
            else:
                m.path_preview = [m.node]
            return m.node == self.player.node

        occupied = {m.node for m in self.monsters}
        reserved = set()
        caught = False

        for m in self.monsters:
            occupied.discard(m.node)
            forbidden = occupied | reserved
            next_node = m.next_step(self.graph, chase_target, forbidden=forbidden)
            if next_node is None:
                next_node = m.next_step(self.graph, chase_target)

            if next_node is not None and next_node not in reserved:
                old = m.node
                m.node = next_node
                reserved.add(next_node)
                m.path_preview = [old, m.node]
            else:
                m.path_preview = [m.node]

            occupied.add(m.node)
            if m.node == self.player.node:
                caught = True

        return caught

    # ── Update ──────────────────────────────────────────────────────────
    def update(self, dt):
        if self._msg_timer > 0:
            self._msg_timer -= dt
            if self._msg_timer <= 0:
                self._msg = ''

    # ── Helpers ─────────────────────────────────────────────────────────
    def _node_at(self, pos, r=28):
        mx, my = pos
        for nid, (nx, ny) in self.graph.pos.items():
            if (mx - nx) ** 2 + (my - ny) ** 2 <= r * r:
                return nid
        return None

    def _show_msg(self, text, ms=2000):
        self._msg = text
        self._msg_timer = ms

    # ── Public accessors ────────────────────────────────────────────────
    @property
    def message(self):
        return self._msg if self._msg_timer > 0 else ''

    @property
    def time_limit(self):
        return self.level_time_limit

    @property
    def time_left(self):
        return max(0.0, self.level_time_limit - self.player.total_time)

    @property
    def monster(self):
        return self.monsters[0]

    @property
    def monster_count(self):
        return len(self.monsters)

    @property
    def collected_stars(self):
        return len(self.player.stars_collected)

    def reachable_from_player(self):
        return [n for n, _ in self.graph.neighbors(self.player.node)]
