
# renderer.py — Dijkstra Quest
# Responsible for all drawing: graph, HUD, overlays, menu.

import math
import pygame
from constants import *
from game_state import S, GameState


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        pygame.font.init()
        self._font_name = self._pick_font_name()

        self.f_xs = self._make_font(12)
        self.f_sm = self._make_font(14)
        self.f_med = self._make_font(17, bold=True)
        self.f_lg = self._make_font(24, bold=True)
        self.f_xl = self._make_font(46, bold=True)
        self.f_nid = self._make_font(11)

    def _pick_font_name(self):
        for candidate in ('Segoe UI', 'Tahoma', 'Arial', 'DejaVu Sans', 'Liberation Sans', 'Noto Sans', 'Ubuntu'):
            try:
                if pygame.font.match_font(candidate):
                    return candidate
            except Exception:
                pass
        return None

    def _make_font(self, size, bold=False):
        if self._font_name:
            return pygame.font.SysFont(self._font_name, size, bold=bold)
        return pygame.font.Font(None, size)

    def draw(self, gs):
        self.screen.fill(C_BG)
        if gs.state == S.MENU:
            self._draw_menu(gs)
        elif gs.state == S.INTRO:
            self._draw_intro(gs)
        elif gs.state == S.PLAYING:
            self._draw_game(gs)
        elif gs.state == S.LEVEL_DONE:
            self._draw_game(gs)
            self._overlay_level_done(gs)
        elif gs.state == S.GAME_OVER:
            self._draw_game(gs)
            self._overlay_game_over(gs)
        elif gs.state == S.VICTORY:
            self._draw_victory(gs)

    # ── Game drawing ────────────────────────────────────────────────────
    def _draw_game(self, gs):
        pygame.draw.rect(self.screen, C_AREA_BG, (AREA_X, AREA_Y, AREA_W, AREA_H), border_radius=8)
        pygame.draw.rect(self.screen, C_BORDER, (AREA_X, AREA_Y, AREA_W, AREA_H), 1, border_radius=8)

        g = gs.graph
        reachable = set(gs.reachable_from_player())

        show_weights = gs.cfg.get('show_edge_weights', True)
        for u, v, w in g.raw_edges:
            pu, pv = g.get_pos(u), g.get_pos(v)
            pygame.draw.line(self.screen, C_EDGE, pu, pv, 3)
            if show_weights:
                mx = (pu[0] + pv[0]) // 2
                my = (pu[1] + pv[1]) // 2
                lbl = self.f_xs.render(str(w), True, C_TEXT2)
                self.screen.blit(lbl, (mx - lbl.get_width() // 2, my - lbl.get_height() // 2 - 1))

        if gs.show_hint and getattr(gs, 'level_hint_enabled', True) and gs.hint_path and len(gs.hint_path) >= 2:
            for a, b in zip(gs.hint_path, gs.hint_path[1:]):
                self._dashed_line(g.get_pos(a), g.get_pos(b), C_OPTIMAL, width=3, dash=12, gap=8)

        for m in gs.monsters:
            if m.path_preview and len(m.path_preview) >= 2:
                for a, b in zip(m.path_preview, m.path_preview[1:]):
                    self._dashed_line(g.get_pos(a), g.get_pos(b), C_MONST_E, width=2, dash=9, gap=6)

        for nid in g.node_ids():
            self._draw_node(gs, nid, reachable)

        self._draw_hud(gs)
        if gs.message:
            self._draw_message(gs.message)

    def _draw_node(self, gs, nid, reachable):
        x, y = gs.graph.get_pos(nid)
        is_player = nid == gs.player.node
        monster_here = [m for m in gs.monsters if m.node == nid]
        is_monster = len(monster_here) > 0
        is_exit = nid == gs.exit_node
        is_star = nid in gs.stars
        collected = nid in gs.player.stars_collected
        is_hover = nid == gs.hovered_node and nid in reachable
        is_reach = nid in reachable

        if is_player and is_monster:
            fill = C_BAD
        elif is_player:
            fill = C_PLAYER
        elif is_monster:
            fill = C_MONSTER
        elif is_exit:
            fill = C_EXIT
        elif is_star and not collected:
            fill = C_STAR_NODE
        elif is_hover:
            fill = C_HOVER
        elif is_reach:
            fill = C_REACHABLE
        else:
            fill = C_NODE

        if is_reach and not is_player:
            glow = (*fill, 55)
            surf = pygame.Surface((R_NODE * 4, R_NODE * 4), pygame.SRCALPHA)
            pygame.draw.circle(surf, glow, (R_NODE * 2, R_NODE * 2), R_NODE + 7)
            self.screen.blit(surf, (x - R_NODE * 2, y - R_NODE * 2))

        pygame.draw.circle(self.screen, fill, (x, y), R_NODE)
        pygame.draw.circle(self.screen, C_NODE_RING if fill == C_NODE else fill, (x, y), R_NODE, 2)

        if is_player and is_monster:
            self._draw_player_face((x, y), angry=True)
            self._draw_skull_face((x, y), cracked=True)
        elif is_player:
            self._draw_player_face((x, y))
        elif is_monster:
            offset = 0
            for i, m in enumerate(monster_here):
                ox = x + (-8 + i * 8) if len(monster_here) > 1 else x
                oy = y + (4 if i % 2 else -4) if len(monster_here) > 1 else y
                self._draw_skull_face((ox, oy), tint=(160, 230, 255) if i == 0 else (255, 180, 180) if i == 1 else None)
        else:
            lbl = self.f_nid.render(str(nid), True, C_TEXT)
            self.screen.blit(lbl, (x - lbl.get_width() // 2, y - lbl.get_height() // 2))

        if is_star:
            sy = y - R_NODE - 12
            if collected:
                self._draw_star(x, sy, R_STAR - 3, C_STAR_GREY, C_STAR_GREY)
            else:
                self._draw_star(x, sy, R_STAR, C_STAR, C_STAR_OUT)

        if is_exit:
            elbl = self.f_xs.render('LỐI RA', True, C_EXIT)
            self.screen.blit(elbl, (x - elbl.get_width() // 2, y + R_NODE + 3))

        if False:
            pass

    def _draw_player_face(self, pos, angry=False):
        x, y = pos
        face_r = R_NODE - 4
        pygame.draw.circle(self.screen, (255, 216, 72), (x, y), face_r)
        pygame.draw.circle(self.screen, (210, 160, 20), (x, y), face_r, 2)
        eye_y = y - 5
        eye_dx = 7
        eye_r = 2
        pygame.draw.circle(self.screen, (25, 25, 25), (x - eye_dx, eye_y), eye_r)
        pygame.draw.circle(self.screen, (25, 25, 25), (x + eye_dx, eye_y), eye_r)
        pygame.draw.arc(self.screen, (25, 25, 25), (x - 10, y - 2, 20, 14), math.pi * 0.05, math.pi * 0.95, 2)
        if angry:
            pygame.draw.arc(self.screen, (120, 0, 0), (x - 10, y - 1, 20, 14), math.pi * 0.05, math.pi * 0.95, 1)

    def _draw_skull_face(self, pos, cracked=False, tint=None):
        x, y = pos
        skull_r = R_NODE - 4
        main = tint if tint else (240, 240, 240)
        pygame.draw.circle(self.screen, main, (x, y), skull_r)
        pygame.draw.circle(self.screen, (80, 80, 80), (x, y), skull_r, 2)
        eye_y = y - 4
        eye_dx = 7
        pygame.draw.circle(self.screen, (20, 20, 20), (x - eye_dx, eye_y), 4)
        pygame.draw.circle(self.screen, (20, 20, 20), (x + eye_dx, eye_y), 4)
        pygame.draw.rect(self.screen, (80, 80, 80), (x - 8, y + 4, 16, 8), border_radius=3)
        pygame.draw.line(self.screen, (80, 80, 80), (x - 8, y + 8), (x + 8, y + 8), 2)
        if cracked:
            pygame.draw.line(self.screen, (120, 120, 120), (x - 2, y - 12), (x + 2, y + 12), 2)

    def _draw_star(self, x, y, r, fill, outline):
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            a2 = a + math.pi / 5
            pts.append((x + r * math.cos(a), y - r * math.sin(a)))
            pts.append((x + r * 0.42 * math.cos(a2), y - r * 0.42 * math.sin(a2)))
        pygame.draw.polygon(self.screen, fill, pts)
        pygame.draw.polygon(self.screen, outline, pts, 1)

    def _dashed_line(self, p1, p2, color, width=2, dash=10, gap=7):
        x1, y1 = p1
        x2, y2 = p2
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length == 0:
            return
        ux, uy = dx / length, dy / length
        t = 0.0
        draw = True
        while t < length:
            t2 = min(t + (dash if draw else gap), length)
            if draw:
                sx, sy = int(x1 + ux * t), int(y1 + uy * t)
                ex, ey = int(x1 + ux * t2), int(y1 + uy * t2)
                pygame.draw.line(self.screen, color, (sx, sy), (ex, ey), width)
            t, draw = t2, not draw

    # ── HUD ──────────────────────────────────────────────────────────────
    def _draw_hud(self, gs):
        pygame.draw.rect(self.screen, C_PANEL, (AREA_X, HUD_Y, AREA_W, HUD_H), border_radius=8)
        pygame.draw.rect(self.screen, C_BORDER, (AREA_X, HUD_Y, AREA_W, HUD_H), 1, border_radius=8)

        lx = AREA_X + 18
        y0 = HUD_Y + 12
        title_name = 'Màn ẩn' if gs.is_secret else f'Màn {gs.current_level}'
        t_lv = self.f_lg.render(f'{title_name}  —  {gs.level_name}', True, C_TEXT)
        self.screen.blit(t_lv, (lx, y0))

        star_total = len(gs.stars)
        star_done = len(gs.player.stars_collected)
        t_st = self.f_med.render(f'Sao: {star_done}/{star_total}', True, C_GOLD)
        self.screen.blit(t_st, (AREA_X + AREA_W - 220, y0))

        for i in range(star_total):
            sx = AREA_X + AREA_W - 220 + 115 + i * 26
            sy = y0 + 10
            if i < star_done:
                self._draw_star(sx, sy, 9, C_STAR, C_STAR_OUT)
            else:
                self._draw_star(sx, sy, 9, C_STAR_GREY, C_STAR_GREY)

        if len(gs.monsters) == 1:
            mc = C_BAD
            mt = 'Quái vật đang đuổi! (mỗi lần 1 node)'
        else:
            mt = f'{len(gs.monsters)} quái vật — mỗi con đi 1 node mỗi lượt'
            mc = C_BAD
        t_mon = self.f_med.render(mt, True, mc)
        self.screen.blit(t_mon, (lx, y0 + 32))
        oc_str = f"{gs.shortest_to_exit:.0f}" if gs.shortest_to_exit < 1e8 else "??"
        time_left = max(0.0, gs.time_limit - gs.player.total_time)
        t_info = self.f_sm.render(
            f'Thời gian: {gs.player.total_time:.0f}   |   Giới hạn: {gs.time_limit:.0f}   |   Còn lại: {time_left:.0f}   |   Tối ưu tới cổng: {oc_str}   |   Lượt: {gs.turn_count}',
            True, C_TEXT2)
        self.screen.blit(t_info, (lx, y0 + 58))

        ctrl = self.f_xs.render('[H] bật/tắt gợi ý   [R] chơi lại   [ESC] về menu', True, C_TEXT2)
        self.screen.blit(ctrl, (AREA_X + AREA_W - ctrl.get_width() - 10, HUD_Y + HUD_H - ctrl.get_height() - 6))

        if gs.bonus_time_left > 0:
            r = GameState.bonus_button_rect()
            pygame.draw.rect(self.screen, (45, 110, 170), r, border_radius=10)
            pygame.draw.rect(self.screen, C_BORDER, r, 2, border_radius=10)
            txt = self.f_med.render('+4s', True, C_WHITE)
            self.screen.blit(txt, (r.centerx - txt.get_width() // 2, r.y + 7))
            rem = self.f_xs.render(f'Còn {gs.bonus_time_left}s', True, C_TEXT)
            self.screen.blit(rem, (r.centerx - rem.get_width() // 2, r.y + 31))

    def _draw_message(self, msg):
        surf = self.f_med.render(msg, True, C_WHITE)
        box = pygame.Surface((surf.get_width() + 30, surf.get_height() + 18), pygame.SRCALPHA)
        box.fill((0, 0, 0, 130))
        x = SCREEN_W // 2 - box.get_width() // 2
        y = AREA_Y + 10
        self.screen.blit(box, (x, y))
        self.screen.blit(surf, (x + 15, y + 9))

    # ── Overlays ─────────────────────────────────────────────────────────
    def _overlay_level_done(self, gs):
        self._dim()
        cx = SCREEN_W // 2
        title = 'MÀN ĐÃ XONG!' if not gs.is_secret else 'MÀN ẨN ĐÃ XONG!'
        t = self.f_xl.render(title, True, C_GOOD)
        self.screen.blit(t, (cx - t.get_width() // 2, 170))

        lines = [
            f'Số sao đã thu thập: {len(gs.player.stars_collected)}/{len(gs.stars)}',
            f'Thời gian đã cộng thêm: +{gs.bonus_time_added:.0f}s',
            f'Tổng thời gian đã dùng: {gs.player.total_time:.0f}s',
            f'Số lượt đã đi: {gs.turn_count}',
        ]
        for i, line in enumerate(lines):
            s = self.f_lg.render(line, True, C_TEXT)
            self.screen.blit(s, (cx - s.get_width() // 2, 260 + i * 38))

        if gs.is_secret:
            prompt = 'Nhấn ENTER hoặc bấm nút để quay về menu'
        elif gs.current_level < gs.TOTAL_LEVELS:
            prompt = 'Nhấn ENTER hoặc bấm nút để sang màn tiếp theo'
        else:
            prompt = 'Nhấn ENTER để xem kết quả cuối'
        p = self.f_lg.render(prompt, True, C_GOLD)
        self.screen.blit(p, (cx - p.get_width() // 2, 450))

        next_r = GameState.next_button_rect()
        menu_r = GameState.menu_button_rect()
        pygame.draw.rect(self.screen, (42, 95, 60), next_r, border_radius=12)
        pygame.draw.rect(self.screen, C_BORDER, next_r, 2, border_radius=12)
        pygame.draw.rect(self.screen, (55, 65, 100), menu_r, border_radius=12)
        pygame.draw.rect(self.screen, C_BORDER, menu_r, 2, border_radius=12)
        next_text = 'Tiếp theo' if (not gs.is_secret and gs.current_level < gs.TOTAL_LEVELS) else 'Về menu'
        nt = self.f_lg.render(next_text, True, C_WHITE)
        mt = self.f_lg.render('Về menu', True, C_WHITE)
        self.screen.blit(nt, (next_r.centerx - nt.get_width() // 2, next_r.y + 13))
        self.screen.blit(mt, (menu_r.centerx - mt.get_width() // 2, menu_r.y + 13))

    def _overlay_game_over(self, gs):
        self._dim(alpha=190)
        cx = SCREEN_W // 2
        t = self.f_xl.render('BỊ BẮT RỒI!', True, C_BAD)
        self.screen.blit(t, (cx - t.get_width() // 2, 190))
        reason = gs.fail_reason or 'Quái vật đã bắt được bạn!'
        s = self.f_lg.render(reason, True, C_TEXT)
        self.screen.blit(s, (cx - s.get_width() // 2, 280))
        tip = self.f_med.render('Mẹo: đi nhanh, dùng nút +4s và tránh đường quái vật.', True, C_TEXT2)
        self.screen.blit(tip, (cx - tip.get_width() // 2, 340))
        k = self.f_lg.render('[R] Chơi lại   [M] Về menu', True, C_GOLD)
        self.screen.blit(k, (cx - k.get_width() // 2, 430))

    def _dim(self, alpha=160):
        s = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        s.fill((0, 0, 0, alpha))
        self.screen.blit(s, (0, 0))

    # ── Full screens ────────────────────────────────────────────────────
    def _draw_menu(self, gs):
        cx = SCREEN_W // 2
        title = self.f_xl.render('Dijkstra Quest', True, C_GOLD)
        self.screen.blit(title, (cx - title.get_width() // 2, 105))
        sub = self.f_lg.render('Chọn màn và bắt đầu!', True, C_WHITE)
        self.screen.blit(sub, (cx - sub.get_width() // 2, 175))
        pygame.draw.line(self.screen, C_BORDER, (cx - 360, 225), (cx + 360, 225), 1)

        for level in range(1, gs.TOTAL_LEVELS + 1):
            r = GameState.menu_level_rect(level)
            pygame.draw.rect(self.screen, (34, 48, 78), r, border_radius=12)
            pygame.draw.rect(self.screen, C_BORDER, r, 2, border_radius=12)
            label = self.f_lg.render(f'Màn {level}', True, C_WHITE)
            self.screen.blit(label, (r.centerx - label.get_width() // 2, r.y + 10))
            if gs.selected_level == level:
                pygame.draw.rect(self.screen, C_GOOD, r, 3, border_radius=12)

        dr = GameState.menu_donate_rect()
        pygame.draw.rect(self.screen, (90, 50, 120), dr, border_radius=14)
        pygame.draw.rect(self.screen, C_BORDER, dr, 2, border_radius=14)
        dt = self.f_lg.render('Donate for us', True, C_WHITE)
        self.screen.blit(dt, (dr.centerx - dt.get_width() // 2, dr.y + 16))

        prompt = self.f_lg.render('Bấm vào một màn để chọn', True, C_GOOD)
        self.screen.blit(prompt, (cx - prompt.get_width() // 2, 485))

    def _draw_intro(self, gs):
        cx = SCREEN_W // 2
        title = 'Màn ẩn' if gs.is_secret else f'Màn {gs.current_level}'
        lv = self.f_xl.render(title, True, C_GOLD)
        self.screen.blit(lv, (cx - lv.get_width() // 2, 130))
        nm = self.f_lg.render(gs.level_name, True, C_WHITE)
        self.screen.blit(nm, (cx - nm.get_width() // 2, 200))
        pygame.draw.line(self.screen, C_BORDER, (cx - 340, 255), (cx + 340, 255), 1)

        tip = self.f_med.render(gs.level_tip, True, C_TEXT)
        self.screen.blit(tip, (cx - tip.get_width() // 2, 305))

        quick = self.f_med.render(
            f'{len(gs.cfg["nodes"])} đỉnh   |   {len(gs.cfg.get("stars", []))} sao   |   {gs.monster_count} quái vật   |   {gs.time_limit:.0f}s',
            True, C_WHITE)
        self.screen.blit(quick, (cx - quick.get_width() // 2, 345))

        b1 = GameState.intro_start_rect()
        b2 = GameState.intro_back_rect()
        pygame.draw.rect(self.screen, (42, 95, 60), b1, border_radius=12)
        pygame.draw.rect(self.screen, C_BORDER, b1, 2, border_radius=12)
        pygame.draw.rect(self.screen, (60, 70, 95), b2, border_radius=12)
        pygame.draw.rect(self.screen, C_BORDER, b2, 2, border_radius=12)
        t1 = self.f_lg.render('Bắt đầu', True, C_WHITE)
        t2 = self.f_lg.render('Quay lại', True, C_WHITE)
        self.screen.blit(t1, (b1.centerx - t1.get_width() // 2, b1.y + 12))
        self.screen.blit(t2, (b2.centerx - t2.get_width() // 2, b2.y + 12))

    def _draw_victory(self, gs):
        cx = SCREEN_W // 2
        t = self.f_xl.render('BẠN THẮNG RỒI!', True, C_GOLD)
        self.screen.blit(t, (cx - t.get_width() // 2, 150))
        s = self.f_lg.render('Bạn đã thoát khỏi quái vật qua đủ 10 màn!', True, C_GOOD)
        self.screen.blit(s, (cx - s.get_width() // 2, 235))
        for i in range(5):
            sx = cx - 80 + i * 40
            self._draw_star(sx, 310, 15, C_STAR, C_STAR_OUT)
        for i, line in enumerate([
            'Bạn đã làm chủ thuật toán Dijkstra!',
            'Mấu chốt: luôn chọn cạnh có tổng chi phí nhỏ nhất.',
            'Chọn tham lam đúng sẽ dẫn tới đường đi tối ưu toàn cục.',
        ]):
            s = self.f_med.render(line, True, C_TEXT2)
            self.screen.blit(s, (cx - s.get_width() // 2, 365 + i * 30))
        k = self.f_lg.render('[M] Về menu', True, C_TEXT)
        self.screen.blit(k, (cx - k.get_width() // 2, 480))
