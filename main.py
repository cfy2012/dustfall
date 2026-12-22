import os
# 关掉 SDL 的“触摸转鼠标”模拟：安卓上要自己处理多指，否则摇杆会顺带开枪
os.environ.setdefault('SDL_TOUCH_MOUSE_EVENTS', '0')

import asyncio
import time
import pygame, sys, math
from pygame.math import Vector2
from data import *
import state as S
import gfx, world, combat, sim, render
from audio import Audio
from touch import TouchInput, FINGER_EVENTS


def has_next_map():
    return S.map_idx + 1 < len(MAPS)


def start_game(mi=None, carry=False):
    S.held.clear()
    S.mouse_down = False
    keep = None
    if carry and S.player is not None:
        keep = {'money': S.game['money'], 'unlocked': list(S.player.unlocked), 'res': list(S.player.res),
                'tonics': S.player.tonics, 'dmg_mult': S.player.dmg_mult, 'kills': S.game['kills'],
                'shots': S.game['shots'], 'hits': S.game['hits'], 'captures': S.game['captures'],
                'time': S.game['time'], 'bounty': S.game['bounty']}
    if mi is None:
        mi = S.map_idx
    S.map_idx = mi
    world.build_world(mi)
    world.reset_game()
    S.boss = None
    S.lasso = None
    if keep:
        S.game['money'] = keep['money']
        S.game['kills'] = keep['kills']
        S.game['shots'] = keep['shots']
        S.game['hits'] = keep['hits']
        S.game['captures'] = keep['captures']
        S.game['time'] = keep['time']
        S.game['bounty'] = keep['bounty']
        S.player.unlocked = keep['unlocked']
        S.player.res = keep['res']
        S.player.tonics = keep['tonics']
        S.player.dmg_mult = keep['dmg_mult']
        S.player.weapon = max([i for i in range(len(WEAPONS)) if S.player.unlocked[i]] or [0])
        S.player.mags = [WEAPONS[i]['mag'] for i in range(len(WEAPONS))]
    S.state = 'play'
    st = S.wmap['stages'][0]
    combat.show_banner(*(st[:2] if S.CJK else st[2:]))
    combat.add_notif(S.T('左键射击 · 右键/F 套索 · Space 死眼 · E 互动', 'LMB shoot · RMB/F lasso · Space Dead Eye · E interact'))
    world.save_game()
    if S.AU:
        S.AU.play('ui')


def to_title():
    if S.state in ('dead', 'win'):
        world.delete_save()
    S.held.clear()
    S.mouse_down = False
    world.reset_game()
    S.state = 'title'


def to_title_keep():
    S.held.clear()
    S.mouse_down = False
    world.reset_game()
    S.state = 'title'


def pause_game():
    if S.state == 'play':
        S.held.clear()
        S.mouse_down = False
        S.state = 'pause'
        if S.AU:
            S.AU.play('ui')


def resume_game():
    if S.state == 'pause':
        S.held.clear()
        S.state = 'play'
        if S.AU:
            S.AU.play('ui')


def handle_click(pos):
    if S.state == 'title':
        for i, r in enumerate(S.title_maps):
            if r.collidepoint(pos):
                if S.map_idx != i:
                    S.map_idx = i
                    world.build_world(i)
                    world.reset_game()
                if S.AU:
                    S.AU.play('ui')
                return
        for i, r in enumerate(S.title_cards):
            if r.collidepoint(pos):
                S.diff = i
                if S.AU:
                    S.AU.play('ui')
                return
        if S.title_cont and S.title_cont.collidepoint(pos):
            if not world.load_game():
                combat.add_notif(S.T('存档损坏，已清除', 'Corrupt save removed'), True)
            return
        if S.title_start and S.title_start.collidepoint(pos):
            start_game(S.map_idx)
    elif S.state == 'pause':
        for i, r in enumerate(S.pause_btns):
            if r.collidepoint(pos):
                if i == 0:
                    resume_game()
                elif i == 1:
                    world.save_game(False)
                elif i == 2:
                    world.save_game(False)
                    to_title_keep()
                elif i == 3:
                    start_game(S.map_idx)
                else:
                    combat.toggle_audio()
                return
    elif S.state in ('dead', 'win') and S.game['end_delay'] <= 0:
        for i, r in enumerate(S.end_btns):
            if r.collidepoint(pos):
                if i == 0:
                    if S.state == 'win' and has_next_map():
                        start_game(S.map_idx + 1, True)
                    else:
                        start_game(S.map_idx)
                else:
                    to_title()
                return
    elif S.state == 'play':
        if S.hud_audio and S.hud_audio.collidepoint(pos):
            combat.toggle_audio()
            return
        if S.hud_pause and S.hud_pause.collidepoint(pos):
            pause_game()
            return
        S.mouse_down = True


WEB = sys.platform.startswith('emscripten')
ANDROID = 'ANDROID_ARGUMENT' in os.environ or sys.platform.startswith('android')


def force_landscape():
    """安卓的 SDL2 清单默认允许全方向，竖握手机时 16:9 画面会被拉成长条；开局前用 Java 接口锁横屏。"""
    try:
        from jnius import autoclass
        act = autoclass('org.kivy.android.PythonActivity').mActivity
        ai = autoclass('android.content.pm.ActivityInfo')
        act.setRequestedOrientation(ai.SCREEN_ORIENTATION_LANDSCAPE)
    except Exception:
        pass


def boot():
    if ANDROID:
        force_landscape()
        time.sleep(0.9)
    pygame.mixer.pre_init(SR, -16, 1, 512)
    pygame.init()
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(SR, -16, 1, 512)
    except pygame.error:
        pass
    pygame.display.set_caption('尘落镇 · 黑水港 · 白霜岭  DUSTFALL')
    S.touch = TouchInput()
    if WEB:
        # 浏览器里画布尺寸由 pygbag 决定，按实际 surface 校正逻辑分辨率
        S.screen = pygame.display.set_mode((S.W, S.H))
        w, h = S.screen.get_size()
        if w >= 320 and h >= 240 and (w, h) != (S.W, S.H):
            S.W, S.H = w, h
    elif S.touch.active:
        # 手机端：1280x720 逻辑分辨率，等比铺满屏幕（黑边自动留）
        try:
            S.screen = pygame.display.set_mode((S.W, S.H), pygame.SCALED | pygame.FULLSCREEN)
        except Exception:
            S.screen = pygame.display.set_mode((S.W, S.H))
        try:
            pygame.mouse.set_visible(False)
        except Exception:
            pass
    else:
        S.screen = pygame.display.set_mode((S.W, S.H), pygame.RESIZABLE)
    S.clock = pygame.time.Clock()
    # 关掉文本输入：否则中文输入法（微软拼音等）会接管键盘，把 WASD/E 吞在输入法里
    try:
        pygame.key.stop_text_input()
    except Exception:
        pass
    gfx.init_fonts()
    if WEB:
        # Safari 必须要用户手势才让出声，网页版直接静音，避免启动即报错
        S.AU = None
    else:
        try:
            S.AU = Audio()
        except Exception:
            S.AU = None
    world.build_world(S.map_idx)
    gfx.build_overlays()
    world.reset_game()
    S.state = 'title'


def tick():
    dt = min(S.clock.tick(60) / 1000, 0.05)
    S.pressed = set()
    for ev in pygame.event.get():
        if S.touch.active and ev.type in FINGER_EVENTS:
            if not S.touch.handle_event(ev) and ev.type == pygame.FINGERDOWN:
                handle_click(S.touch.to_screen(ev))
            continue
        # 浏览器里触摸会同时合成鼠标事件，短时间内的鼠标事件一律丢掉，
        # 否则摇杆那一下会被当成"点地开枪"
        if S.touch.active and S.touch.from_touch() and ev.type in (
                pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            continue
        if ev.type == pygame.QUIT:
            if S.state in ('play', 'pause'):
                world.save_game()
            pygame.quit()
            sys.exit()
        elif ev.type == pygame.VIDEORESIZE and not WEB and not ANDROID:
            S.W, S.H = max(960, ev.w), max(540, ev.h)
            S.screen = pygame.display.set_mode((S.W, S.H), pygame.RESIZABLE)
            try:
                pygame.key.stop_text_input()
            except Exception:
                pass
            gfx.build_overlays()
        elif ev.type == pygame.KEYDOWN:
            S.pressed.add(ev.key)
            S.held.add(ev.key)
            if ev.key == pygame.K_m:
                combat.toggle_audio()
            elif ev.key == pygame.K_g:
                S.opts['grain'] = not S.opts['grain']
                combat.add_notif(S.T('颗粒特效：开', 'Grain ON') if S.opts['grain'] else S.T('颗粒特效：关', 'Grain OFF'))
            elif ev.key in (pygame.K_ESCAPE, pygame.K_p):
                if S.state == 'play':
                    pause_game()
                elif S.state == 'pause':
                    resume_game()
            elif ev.key == pygame.K_s and S.state == 'pause':
                world.save_game(False)
            elif ev.key == pygame.K_n and S.state == 'title':
                start_game(S.map_idx)
            elif ev.key == pygame.K_RETURN:
                if S.state == 'title':
                    if world.has_save():
                        if not world.load_game():
                            combat.add_notif(S.T('存档损坏，已清除', 'Corrupt save removed'), True)
                    else:
                        start_game(S.map_idx)
                elif S.state == 'pause':
                    start_game(S.map_idx)
                elif S.state in ('dead', 'win') and S.game['end_delay'] <= 0:
                    if S.state == 'win' and has_next_map():
                        start_game(S.map_idx + 1, True)
                    else:
                        start_game(S.map_idx)
            elif ev.key == pygame.K_t and S.state in ('pause', 'dead', 'win'):
                if S.state == 'pause':
                    world.save_game(False)
                    to_title_keep()
                else:
                    to_title()
            elif ev.key == pygame.K_TAB and S.state == 'title':
                S.map_idx = (S.map_idx + 1) % len(MAPS)
                world.build_world(S.map_idx)
                world.reset_game()
                if S.AU:
                    S.AU.play('ui')
            elif S.state == 'title' and ev.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                S.diff = ev.key - pygame.K_1
            elif S.state == 'title' and ev.key in (pygame.K_LEFT, pygame.K_RIGHT):
                S.diff = (S.diff + (1 if ev.key == pygame.K_RIGHT else -1)) % 3
        elif ev.type == pygame.KEYUP:
            S.held.discard(ev.key)
        elif ev.type == getattr(pygame, 'WINDOWFOCUSLOST', -1) or (ev.type == getattr(pygame, 'ACTIVEEVENT', -1) and getattr(ev, 'gain', 1) == 0):
            # 失焦时清空按键状态，避免回来时人物一直往一个方向跑
            S.held.clear()
            S.mouse_down = False
            if S.state == 'play' and not S.focus_hint:
                S.focus_hint = True
                combat.add_notif(S.T('窗口失去焦点：点一下画面恢复键盘', 'Focus lost: click the window to restore keys'))
        elif ev.type == getattr(pygame, 'WINDOWFOCUSGAINED', -1):
            S.held.clear()
            S.focus_hint = False
        elif ev.type == pygame.MOUSEMOTION:
            S.mouse = Vector2(ev.pos)
        elif ev.type == pygame.MOUSEBUTTONDOWN:
            if ev.button == 1:
                handle_click(ev.pos)
            elif ev.button == 3 and S.state == 'play':
                S.lasso_req = True
        elif ev.type == pygame.MOUSEBUTTONUP:
            if ev.button == 1:
                S.mouse_down = False
        elif ev.type == pygame.MOUSEWHEEL and S.state == 'play':
            combat.cycle_weapon(1 if ev.y < 0 else -1)
    S.touch.update()
    if S.state == 'play':
        sim.update_play(dt)
    elif S.state == 'title':
        sim.update_title(dt)
    elif S.state in ('dead', 'win'):
        sim.update_end(dt)
    render.render()


async def amain():
    boot()
    while True:
        tick()
        # 把控制权交还给浏览器，否则标签页会一直转圈
        await asyncio.sleep(0)


def main():
    boot()
    while True:
        tick()


if __name__ == '__main__':
    if WEB:
        asyncio.run(amain())
    else:
        main()
