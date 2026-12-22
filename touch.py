"""触摸控制层：只在 Android（或设了 DUSTFALL_TOUCH=1）时启用。

左半屏虚拟摇杆走路，右半屏点哪打哪，右侧一圈按键补上套索 / 死眼 / 互动 / 装填 / 补剂。
桌面键鼠路径完全不经过这里，行为与之前一致。
"""
import os
import sys
import math
import pygame
from pygame.math import Vector2
from data import W, H, CREAM, WEAPONS
import state as S

FINGER_DOWN = getattr(pygame, 'FINGERDOWN', -1)
FINGER_MOTION = getattr(pygame, 'FINGERMOTION', -1)
FINGER_UP = getattr(pygame, 'FINGERUP', -1)
FINGER_EVENTS = (FINGER_DOWN, FINGER_MOTION, FINGER_UP)

STICK_CENTER = Vector2(172, 352)
STICK_R = 92
STICK_GRAB = 240
STICK_MAX_X = int(W * 0.45)
STICK_MAX_Y = 560
DEAD_ZONE = 0.18
SPRINT_AT = 0.92

BTN_R = 46
BUTTONS = [
    ('de', Vector2(1114, 232), BTN_R),
    ('lasso', Vector2(994, 340), BTN_R),
    ('use', Vector2(1114, 448), BTN_R),
    ('reload', Vector2(872, 452), 40),
    ('tonic', Vector2(872, 344), 40),
]
WEAPON_BTNS = [(Vector2(1246 - (len(WEAPONS) - 1 - i) * 62, 548), 22, i) for i in range(len(WEAPONS))]
LABELS = {
    'de': ('死眼', 'DE'),
    'lasso': ('套索', 'ROPE'),
    'use': ('互动', 'USE'),
    'reload': ('装填', 'RLD'),
    'tonic': ('补剂', 'TONIC'),
}
ACTION_KEYS = {
    'de': pygame.K_SPACE,
    'reload': pygame.K_r,
    'tonic': pygame.K_q,
}


def is_touch_device():
    """p4a 启动时会注入 ANDROID_ARGUMENT；浏览器里是 emscripten；本地调试可用环境变量强开。"""
    if (os.environ.get('ANDROID_ARGUMENT') is not None
            or sys.platform.startswith('android')
            or os.environ.get('DUSTFALL_TOUCH') == '1'):
        return True
    if sys.platform.startswith('emscripten'):
        # 网页版打了两份：desktop 那份不要触摸层，否则电脑浏览器里会顶着一套虚拟摇杆
        try:
            import webmode
            return webmode.MODE != 'desktop'
        except Exception:
            return True
    return False


class TouchInput:
    def __init__(self):
        self.active = is_touch_device()
        self.stick_fid = None
        self.stick_origin = Vector2(STICK_CENTER)
        self.stick_vec = Vector2()
        self.aim_fid = None
        self.aim = Vector2(W / 2, H / 2)
        self.fire = False
        self.hold_keys = set()
        self._move_keys = set()
        self._pressed_btns = {}
        self._owned_mouse = False
        self._last_touch_ms = -9999

    def from_touch(self):
        """最近这段时间内有过触摸事件（浏览器会把触摸额外合成鼠标事件，需要丢掉）。"""
        return pygame.time.get_ticks() - self._last_touch_ms < 500

    # ---------- 坐标 ----------
    def to_screen(self, ev):
        """FINGER 事件是 0~1 的窗口归一化坐标，映射回 1280x720 逻辑坐标（含黑边补偿）。"""
        try:
            win_w, win_h = pygame.display.get_window_size()
        except Exception:
            win_w, win_h = W, H
        if win_w <= 0 or win_h <= 0:
            win_w, win_h = W, H
        scale = min(win_w / W, win_h / H)
        ox = (win_w - W * scale) / 2
        oy = (win_h - H * scale) / 2
        x = (ev.x * win_w - ox) / scale
        y = (ev.y * win_h - oy) / scale
        return Vector2(S.clamp(x, 0, W - 1), S.clamp(y, 0, H - 1))

    def _hit_button(self, pos):
        for name, c, r in BUTTONS:
            if (pos - c).length() <= r * 1.15:
                return name
        for c, r, i in WEAPON_BTNS:
            if (pos - c).length() <= r * 1.3:
                return 'weapon%d' % i
        return None

    # ---------- 事件 ----------
    def handle_event(self, ev):
        """返回 True 表示已消费；返回 False 表示交给主循环当点击处理。"""
        self._last_touch_ms = pygame.time.get_ticks()
        if ev.type == FINGER_DOWN:
            pos = self.to_screen(ev)
            if S.state != 'play':
                return False
            for hud in (S.hud_pause, S.hud_audio):
                if hud and hud.collidepoint(pos):
                    return False
            name = self._hit_button(pos)
            if name:
                self._press(name, ev.finger_id)
                return True
            if self.stick_fid is None and pos.x < STICK_MAX_X and pos.y < STICK_MAX_Y:
                self.stick_fid = ev.finger_id
                if (pos - STICK_CENTER).length() <= STICK_R:
                    self.stick_origin = pos
                else:
                    self.stick_origin = STICK_CENTER.copy()
                self.stick_vec = Vector2()
                return True
            if self.aim_fid is None:
                self.aim_fid = ev.finger_id
                self.aim = pos
                self.fire = True
                return True
            return True
        if ev.type == FINGER_MOTION:
            pos = self.to_screen(ev)
            if ev.finger_id == self.stick_fid:
                v = pos - self.stick_origin
                if v.length() > STICK_R:
                    v = v.normalize() * STICK_R
                self.stick_vec = v / STICK_R
                return True
            if ev.finger_id == self.aim_fid:
                self.aim = pos
                return True
            return True
        if ev.type == FINGER_UP:
            if ev.finger_id == self.stick_fid:
                self.stick_fid = None
                self.stick_vec = Vector2()
            if ev.finger_id == self.aim_fid:
                self.aim_fid = None
                self.fire = False
            self._release(ev.finger_id)
            return True
        return False

    def _press(self, name, fid):
        if name.startswith('weapon'):
            S.pressed.add(pygame.K_1 + int(name[-1]))
            return
        if name == 'lasso':
            S.lasso_req = True
            return
        key = ACTION_KEYS.get(name)
        if key is not None:
            S.pressed.add(key)
            return
        if name == 'use':
            S.pressed.add(pygame.K_e)
            self.hold_keys.add(pygame.K_e)
            self._pressed_btns[fid] = pygame.K_e

    def _release(self, fid):
        key = self._pressed_btns.pop(fid, None)
        if key is not None:
            self.hold_keys.discard(key)
            S.held.discard(key)

    def release_all(self):
        self.stick_fid = None
        self.aim_fid = None
        self.stick_vec = Vector2()
        self.fire = False
        if self._owned_mouse:
            S.mouse_down = False
        self._owned_mouse = False
        for k in list(self.hold_keys):
            S.held.discard(k)
        self.hold_keys.clear()
        self._pressed_btns.clear()
        for k in self._move_keys:
            S.held.discard(k)
        self._move_keys = set()

    # ---------- 每帧 ----------
    def update(self):
        if not self.active:
            return
        if S.state != 'play':
            self.release_all()
            return
        v = self.stick_vec
        want = set()
        if v.length() > DEAD_ZONE:
            if v.y < -0.38:
                want.add(pygame.K_w)
            if v.y > 0.38:
                want.add(pygame.K_s)
            if v.x < -0.38:
                want.add(pygame.K_a)
            if v.x > 0.38:
                want.add(pygame.K_d)
            if v.length() > SPRINT_AT:
                want.add(pygame.K_LSHIFT)
        for k in self._move_keys - want:
            S.held.discard(k)
        S.held |= want
        S.held |= self.hold_keys
        self._move_keys = want
        if self.aim_fid is not None:
            # 只有手指真的按在右半屏时才接管准星，桌面浏览器用鼠标时不受影响
            S.mouse = Vector2(self.aim)
            S.mouse_down = True
            self._owned_mouse = True
        elif self._owned_mouse:
            S.mouse_down = False
            self._owned_mouse = False

    # ---------- 绘制 ----------
    def draw(self):
        if not self.active or S.state != 'play':
            return
        surf = S.screen
        stick = pygame.Surface((STICK_R * 2 + 10, STICK_R * 2 + 10), pygame.SRCALPHA, 32)
        c = STICK_R + 5
        pygame.draw.circle(stick, (22, 14, 8, 78), (c, c), STICK_R)
        pygame.draw.circle(stick, (224, 168, 63, 140), (c, c), STICK_R, 2)
        kx = c + self.stick_vec.x * STICK_R * 0.62
        ky = c + self.stick_vec.y * STICK_R * 0.62
        pygame.draw.circle(stick, (239, 223, 188, 60), (c, c), STICK_R * 0.42)
        pygame.draw.circle(stick, (238, 226, 200, 205), (kx, ky), 30)
        pygame.draw.circle(stick, (140, 96, 40, 235), (kx, ky), 30, 2)
        surf.blit(stick, (STICK_CENTER.x - c, STICK_CENTER.y - c))

        for name, pos, r in BUTTONS:
            hot = name == 'use' and pygame.K_e in self.hold_keys
            self._btn(surf, pos, r, LABELS[name], hot)
        for pos, r, i in WEAPON_BTNS:
            ok = S.player is not None and S.player.unlocked[i]
            cur = S.player is not None and S.player.weapon == i and ok
            base = (90, 60, 26, 170) if cur else ((40, 26, 14, 150) if ok else (24, 18, 12, 130))
            pygame.draw.circle(surf, base, (int(pos.x), int(pos.y)), r)
            pygame.draw.circle(surf, (224, 168, 63, 165) if ok else (80, 62, 40, 120), (int(pos.x), int(pos.y)), r, 1)
            self._label(surf, str(i + 1), pos, 12, CREAM if ok else (110, 90, 60))

    def _btn(self, surf, pos, r, label, hot=False):
        layer = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA, 32)
        cc = r + 2
        pygame.draw.circle(layer, (78, 52, 22, 175) if hot else (30, 20, 10, 130), (cc, cc), r)
        pygame.draw.circle(layer, (224, 168, 63, 175), (cc, cc), r, 2)
        surf.blit(layer, (int(pos.x) - cc, int(pos.y) - cc))
        zh, en = label
        self._label(surf, S.T(zh, en), pos, 13, (244, 232, 207))

    def _label(self, surf, s, pos, size, color):
        import gfx
        ts = gfx.text(s, size, color, True)
        surf.blit(ts, (int(pos.x) - ts.get_width() // 2, int(pos.y) - ts.get_height() // 2))
