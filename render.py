import pygame, math, random
from pygame.math import Vector2
from data import *
import state as S
from gfx import bt, text, glow_sprite, draw_shadow, panel, bar, star, dim, button, draw_arc


def offsets():
    sh = S.cam['trauma'] ** 2 * 14
    return int(S.W / 2 - S.cam['x'] + random.uniform(-sh, sh)), int(S.H / 2 - S.cam['y'] + random.uniform(-sh, sh))


def draw_building(b, ox, oy):
    x, y = b['x'] + ox, b['y'] + oy
    if x > S.W + 40 or y > S.H + 40 or x + b['w'] < -40 or y + b['h'] < -40:
        return
    w, h = b['w'], b['h']
    pygame.draw.rect(S.screen, b['wall'], (x, y + h - 16, w, 16))
    pygame.draw.rect(S.screen, b['roof'], (x - 8, y - 14, w + 16, h - 2))
    for py in range(y - 14, y + h - 16, 14):
        pygame.draw.line(S.screen, (max(0, b['roof'][0] - 22), max(0, b['roof'][1] - 18), max(0, b['roof'][2] - 14)), (x - 8, py), (x + w + 8, py), 1)
    pygame.draw.rect(S.screen, (30, 20, 14), (x + w // 2 - 12, y + h - 16, 24, 16))
    for wx in (x + 24, x + w - 44):
        pygame.draw.rect(S.screen, (255, 200, 110), (wx, y + h - 13, 20, 10))
    sign = pygame.Rect(x + w // 2 - 62, y + h - 46, 124, 24)
    pygame.draw.rect(S.screen, PAPER, sign)
    pygame.draw.rect(S.screen, INK, sign, 2)
    bt(S.screen, S.T(b['name'], b['en']), sign.center, 13, INK, True, 'center')
    if b.get('chimney'):
        cx, cy = b['chimney']
        pygame.draw.rect(S.screen, (70, 50, 40), (cx + ox - 8, cy + oy - 10, 16, 20))


def draw_person(pos, aim, coat, hat, ox, oy, walk=0, flash=0, badge=False, de=False, scale=1.0, tied=False):
    x, y = int(pos.x + ox), int(pos.y + oy)
    draw_shadow(S.screen, x, y, 16 * scale, 8 * scale)
    perp = Vector2(math.cos(aim + math.pi / 2), math.sin(aim + math.pi / 2))
    step = math.sin(walk) * 5
    for s in (-1, 1):
        lp = Vector2(x, y) + perp * (6 * s) + Vector2(math.cos(aim), math.sin(aim)) * step * s
        pygame.draw.circle(S.screen, (50, 34, 22), (int(lp.x), int(lp.y)), max(1, int(4 * scale)))
    pygame.draw.circle(S.screen, coat, (x, y), int(12 * scale))
    pygame.draw.line(S.screen, (230, 210, 170), (int(x - perp.x * 9), int(y - perp.y * 9)), (int(x + perp.x * 9), int(y + perp.y * 9)), 2)
    if not tied:
        gx, gy = x + math.cos(aim) * 20 * scale, y + math.sin(aim) * 20 * scale
        pygame.draw.line(S.screen, (60, 58, 62), (x, y), (int(gx), int(gy)), 3)
    pygame.draw.ellipse(S.screen, hat, (x - int(15 * scale), y - int(11 * scale), int(30 * scale), int(22 * scale)))
    pygame.draw.circle(S.screen, (min(255, hat[0] + 18), min(255, hat[1] + 14), min(255, hat[2] + 10)), (x, y), int(7 * scale))
    if badge:
        pygame.draw.circle(S.screen, GOLD2, (x + 5, y + 4), 2)
    if flash > 0:
        pygame.draw.circle(S.screen, (255, 240, 220), (x, y), int(13 * scale), 2)
    if de:
        pygame.draw.circle(S.screen, DEAD, (x, y), int(17 * scale), 1)
    if tied:
        for i in (-5, 1, 7):
            pygame.draw.line(S.screen, ROPE, (x + i, y - 10), (x + i, y + 10), 2)


def draw_horse(ox, oy):
    x, y = int(S.horse.pos.x + ox), int(S.horse.pos.y + oy)
    draw_shadow(S.screen, x, y, 34, 14)
    spr = pygame.transform.rotate(S.horse_sprite, -math.degrees(S.horse.facing))
    S.screen.blit(spr, spr.get_rect(center=(x, y)))
    perp = Vector2(math.cos(S.horse.facing + math.pi / 2), math.sin(S.horse.facing + math.pi / 2))
    fwd = Vector2(math.cos(S.horse.facing), math.sin(S.horse.facing))
    for i, s in enumerate((-1, 1)):
        for j, t in enumerate((-1, 1)):
            ph = math.sin(S.horse.gallop + i * 1.7 + j * 0.9) * 7
            lp = S.horse.pos + perp * (12 * s) + fwd * (14 * t + ph)
            pygame.draw.circle(S.screen, (60, 40, 24), (int(lp.x + ox), int(lp.y + oy)), 4)
    if S.player.mounted:
        draw_person(S.horse.pos + Vector2(0, -6), S.player.aim, (122, 59, 42), (58, 40, 26), ox, oy, 0, S.player.flash, False, S.player.de_on, 0.85)


def draw_prop(kind, o, ox, oy):
    x, y = int(o['x'] + ox), int(o['y'] + oy)
    if kind == 'barrel':
        pygame.draw.circle(S.screen, (110, 72, 40), (x, y), 14)
        pygame.draw.circle(S.screen, (70, 46, 26), (x, y), 14, 2)
        pygame.draw.line(S.screen, (60, 58, 62), (x - 13, y - 4), (x + 13, y - 4), 2)
        pygame.draw.line(S.screen, (60, 58, 62), (x - 13, y + 4), (x + 13, y + 4), 2)
    elif kind == 'crate':
        pygame.draw.rect(S.screen, (140, 100, 58), (x - 14, y - 14, 28, 28))
        pygame.draw.rect(S.screen, (90, 62, 36), (x - 14, y - 14, 28, 28), 2)
        pygame.draw.line(S.screen, (90, 62, 36), (x - 14, y - 14), (x + 14, y + 14), 2)
    elif kind == 'cactus':
        s = o['s']
        pygame.draw.rect(S.screen, (74, 110, 66), (x - 5, y - s, 10, s * 2))
        pygame.draw.rect(S.screen, (74, 110, 66), (x - 14, y - s // 2, 9, s // 2 + 6))
        pygame.draw.rect(S.screen, (74, 110, 66), (x + 5, y - s // 3, 9, s // 2 + 4))
        pygame.draw.circle(S.screen, (90, 130, 80), (x, y - s), 5)
    elif kind == 'reed':
        s = o['s']
        for i in range(-2, 3):
            sway = math.sin(S.mill_a * 1.4 + i) * 4
            pygame.draw.line(S.screen, (58, 78, 62), (x + i * 4, y + 6), (x + i * 4 + sway, y - s), 2)
            pygame.draw.circle(S.screen, (96, 104, 76), (int(x + i * 4 + sway), int(y - s)), 2)
    elif kind == 'pine':
        s = o['s']
        pygame.draw.rect(S.screen, (72, 50, 32), (x - 3, y - 2, 6, 14))
        for k in range(3):
            yy = y - 2 - k * int(s * 0.55)
            w2 = int(s * (1 - k * 0.24))
            pygame.draw.polygon(S.screen, (38, 78, 62), [(x - w2, yy), (x + w2, yy), (x, yy - int(s * 1.15))])
            pygame.draw.polygon(S.screen, (232, 238, 246), [(x - w2 // 3, yy - 2), (x + w2 // 3, yy - 2), (x, yy - int(s * 0.34))])
    elif kind == 'rock':
        r = o['r']
        pygame.draw.ellipse(S.screen, (110, 106, 100), (x - r, y - r // 2, r * 2, r))
        pygame.draw.ellipse(S.screen, (84, 80, 76), (x - r, y - r // 2, r * 2, r), 2)
    elif kind == 'fence':
        w = o['w']
        for px in range(x, x + w, 40):
            pygame.draw.rect(S.screen, (86, 62, 38), (px, y - 14, 6, 28))
        pygame.draw.line(S.screen, (104, 76, 46), (x, y - 6), (x + w, y - 6), 3)
        pygame.draw.line(S.screen, (104, 76, 46), (x, y + 6), (x + w, y + 6), 3)


def draw_coach(ox, oy):
    c = S.wmap['coach']
    x, y = c[0] + ox, c[1] + oy
    if S.wmap['night']:
        pygame.draw.rect(S.screen, (72, 60, 48), (x, y, c[2], c[3]))
        pygame.draw.rect(S.screen, (120, 112, 96), (x + 12, y - 18, c[2] - 24, 24))
        pygame.draw.rect(S.screen, (44, 36, 28), (x, y, c[2], c[3]), 3)
        pygame.draw.rect(S.screen, (52, 44, 36), (x + c[2] // 2 - 8, y - 44, 16, 30))
        bt(S.screen, S.T('渡轮', 'FERRY'), (x + c[2] // 2, y + 30), 13, PAPER, True, 'center')
    else:
        pygame.draw.rect(S.screen, (120, 60, 36), (x, y, c[2], c[3]))
        pygame.draw.rect(S.screen, (210, 190, 150), (x + 10, y - 14, 100, 22))
        pygame.draw.rect(S.screen, (70, 44, 26), (x, y, c[2], c[3]), 3)
        for wx in (x + 22, x + 98):
            pygame.draw.circle(S.screen, (60, 40, 24), (wx, y + 60), 14)
            pygame.draw.circle(S.screen, (110, 80, 46), (wx, y + 60), 14, 3)
        bt(S.screen, S.T('驿站', 'STAGE'), (x + 60, y + 30), 13, PAPER, True, 'center')


def draw_tower(ox, oy):
    x, y = 2060 + ox, 360 + oy
    if S.wmap['night']:
        pygame.draw.rect(S.screen, (58, 54, 50), (x - 10, y - 70, 20, 110))
        pygame.draw.line(S.screen, (76, 70, 62), (x - 60, y + 30), (x, y - 60), 5)
        pygame.draw.line(S.screen, (76, 70, 62), (x + 40, y + 30), (x, y - 60), 5)
        pygame.draw.line(S.screen, (90, 84, 74), (x, y - 60), (x + 70, y - 30), 4)
        pygame.draw.line(S.screen, (60, 56, 50), (x + 70, y - 30), (x + 70, y + 20), 2)
        pygame.draw.rect(S.screen, (110, 96, 60), (x + 60, y + 20, 20, 18))
    else:
        for dx in (-22, 22):
            pygame.draw.line(S.screen, (90, 62, 36), (x + dx, y + 30), (x + dx // 2, y - 30), 5)
        pygame.draw.ellipse(S.screen, (110, 76, 44), (x - 34, y - 62, 68, 40))
        pygame.draw.polygon(S.screen, (80, 54, 32), [(x - 36, y - 58), (x, y - 84), (x + 36, y - 58)])


def draw_mill(ox, oy):
    mx, my = S.wmap['mill']
    x, y = mx + ox, my + oy
    if S.wmap['night']:
        pygame.draw.polygon(S.screen, (72, 74, 84), [(x - 24, y + 90), (x + 24, y + 90), (x + 14, y - 40), (x - 14, y - 40)])
        pygame.draw.rect(S.screen, (48, 50, 60), (x - 18, y - 62, 36, 24))
        pygame.draw.polygon(S.screen, (90, 40, 40), [(x - 20, y - 62), (x, y - 84), (x + 20, y - 62)])
        beam_a = S.mill_a * 0.6
        for k in (-0.16, 0.16):
            a = beam_a + k
            tip = Vector2(x, y - 50) + Vector2(math.cos(a), math.sin(a)) * 620
            pygame.draw.polygon(S.screen, (58, 62, 74), [(x, y - 50), (int(tip.x), int(tip.y)), (int(tip.x + math.cos(a + 1.57) * 26), int(tip.y + math.sin(a + 1.57) * 26))])
        S.screen.blit(glow_sprite(26, (255, 236, 170)), (x - 26, y - 76), special_flags=pygame.BLEND_ADD)
    else:
        pygame.draw.polygon(S.screen, (100, 70, 42), [(x - 18, y + 40), (x + 18, y + 40), (x + 6, y - 60), (x - 6, y - 60)])
        hub = Vector2(x, y - 66)
        for i in range(8):
            a = S.mill_a + i * math.tau / 8
            tip = hub + Vector2(math.cos(a), math.sin(a)) * 34
            pygame.draw.line(S.screen, (180, 170, 150), (int(hub.x), int(hub.y)), (int(tip.x), int(tip.y)), 3)
            pygame.draw.circle(S.screen, (150, 140, 120), (int(tip.x), int(tip.y)), 3)
        pygame.draw.circle(S.screen, (80, 60, 40), (int(hub.x), int(hub.y)), 5)


def draw_lamps(ox, oy):
    for lx, ly in S.wmap['lamps']:
        x, y = lx + ox, ly + oy
        if -60 < x < S.W + 60 and -80 < y < S.H + 80:
            pygame.draw.line(S.screen, (40, 40, 46), (x, y + 10), (x, y - 40), 4)
            pygame.draw.rect(S.screen, (60, 56, 50), (x - 7, y - 54, 14, 16))
            pygame.draw.rect(S.screen, (255, 214, 140), (x - 5, y - 52, 10, 12))


def draw_lamp_glow(ox, oy):
    for lx, ly in S.wmap['lamps']:
        x, y = lx + ox, ly + oy - 46
        if -120 < x < S.W + 120 and -120 < y < S.H + 120:
            S.screen.blit(glow_sprite(74, (255, 190, 110)), (x - 74, y - 74), special_flags=pygame.BLEND_ADD)


def draw_hazard(ox, oy):
    t = S.game['train']
    if not t:
        return
    x, d = t['x'], t['dir']
    y = 1720 + oy
    lx = x + ox
    if S.wmap['hazard'] == 'ferry':
        pygame.draw.polygon(S.screen, (56, 50, 44), [(lx - 100, y - 34), (lx + 90, y - 34), (lx + 130 * d, y), (lx + 90, y + 34), (lx - 100, y + 34)])
        pygame.draw.rect(S.screen, (86, 74, 58), (lx - 70, y - 52, 120, 26))
        pygame.draw.rect(S.screen, (40, 36, 32), (lx - 20, y - 82, 22, 34))
        pygame.draw.circle(S.screen, (70, 60, 50), (int(lx - 90 * d), y), 26, 4)
        for i in range(6):
            a = S.mill_a * 3 + i * math.tau / 6
            p = Vector2(lx - 90 * d, y) + Vector2(math.cos(a), math.sin(a)) * 26
            pygame.draw.line(S.screen, (90, 78, 62), (int(lx - 90 * d), y), (int(p.x), int(p.y)), 3)
        S.screen.blit(glow_sprite(34, (255, 220, 150)), (int(lx + d * 110 - 34), int(y - 44)), special_flags=pygame.BLEND_ADD)
        for i in range(1, 4):
            cx = lx - d * (i * 150 + 60)
            pygame.draw.rect(S.screen, (64, 56, 46), (cx - 70, y - 28, 140, 56))
            pygame.draw.rect(S.screen, (40, 34, 28), (cx - 70, y - 28, 140, 56), 3)
    else:
        pygame.draw.rect(S.screen, (30, 26, 24), (lx - 85, y - 30, 170, 60))
        pygame.draw.polygon(S.screen, (60, 54, 48), [(lx + d * 85, y - 24), (lx + d * 120, y), (lx + d * 85, y + 24)])
        pygame.draw.rect(S.screen, (80, 60, 40), (lx - 60, y - 44, 50, 18))
        S.screen.blit(glow_sprite(40, (255, 230, 150)), (int(lx + d * 100 - 40), int(y - 40)), special_flags=pygame.BLEND_ADD)
        for i in range(1, 6):
            cx = lx - d * (i * 140 + 40)
            pygame.draw.rect(S.screen, (96, 62, 38), (cx - 65, y - 26, 130, 52))
            pygame.draw.rect(S.screen, (60, 40, 26), (cx - 65, y - 26, 130, 52), 3)
            for wx in (-40, 40):
                pygame.draw.circle(S.screen, (40, 34, 30), (int(cx + wx), int(y + 28)), 9)


def draw_lasso(ox, oy):
    if not S.lasso:
        return
    a = S.horse.pos if S.player.mounted else S.player.pos
    b = S.lasso['pos'] if S.lasso['state'] == 'fly' else S.lasso['target'].pos
    d = b - a
    ln = d.length()
    if ln < 1:
        return
    perp = Vector2(-d.y, d.x) / ln
    sag = 16 if S.lasso['state'] == 'fly' else max(3, 16 - ln * 0.03)
    tense = S.lasso['state'] == 'hold' and ln > 300
    col = (220, 140, 110) if tense else ROPE
    pts = []
    for i in range(13):
        t = i / 12
        p = a.lerp(b, t) + perp * (math.sin(math.pi * t) * sag + math.sin(t * 9 + pygame.time.get_ticks() / 90) * 2)
        pts.append((int(p.x + ox), int(p.y + oy)))
    pygame.draw.lines(S.screen, col, False, pts, 2)
    bx, by = int(b.x + ox), int(b.y + oy)
    pygame.draw.ellipse(S.screen, col, (bx - 12, by - 9, 24, 18), 2)


def draw_bombs(ox, oy):
    for b in S.bombs:
        x, y = int(b['pos'].x + ox), int(b['pos'].y + oy)
        if not b['landed']:
            lift = math.sin(S.clamp(b['t'] / b['fly'], 0, 1) * math.pi) * 40
            pygame.draw.rect(S.screen, (150, 50, 40), (x - 4, int(y - lift - 8), 8, 16))
            S.screen.blit(glow_sprite(6, (255, 200, 90)), (x - 6, int(y - lift - 14)), special_flags=pygame.BLEND_ADD)
            pygame.draw.circle(S.screen, (60, 40, 30), (x, y), 4, 1)
        else:
            k = 1 - S.clamp(b['fuse'] / 1.05, 0, 1)
            pygame.draw.circle(S.screen, (200, 60, 40), (x, y), int(130 * k), 2)
            pygame.draw.circle(S.screen, (150, 50, 40), (x, y), 6)
            pygame.draw.rect(S.screen, (150, 50, 40), (x - 4, y - 10, 8, 16))
            S.screen.blit(glow_sprite(8, (255, 210, 110)), (x - 8, y - 18), special_flags=pygame.BLEND_ADD)


def draw_world():
    ox, oy = offsets()
    S.screen.blit(S.ground, (ox, oy))
    S.screen.blit(S.decals, (ox, oy))
    if S.wmap['water']:
        wy = S.wmap['water'] + oy
        if wy < S.H:
            for i in range(10):
                yy = wy + 18 + i * 30
                if 0 < yy < S.H:
                    off = math.sin(pygame.time.get_ticks() / 700 + i) * 26
                    pygame.draw.line(S.screen, (48, 70, 96), (off, yy), (S.W, yy), 1)
    ex, ey = S.wmap['escape']
    if S.game['stage'] == 3:
        gx, gy = int(ex + ox), int(ey + oy)
        pulse = 1 + math.sin(S.game['time'] * 4) * 0.1
        pygame.draw.circle(S.screen, GREEN, (gx, gy), int(95 * pulse), 3)
        S.screen.blit(glow_sprite(60, (90, 200, 110)), (gx - 60, gy - 60), special_flags=pygame.BLEND_ADD)
        bt(S.screen, S.T(S.wmap['escape_name'], S.wmap['escape_en']), (gx, gy - 110), 16, GREEN, True, 'center')
    import sim
    z = sim.active_zone()
    if z and S.state != 'title':
        zx, zy = int(z['x'] + ox), int(z['y'] + oy)
        pulse = 1 + math.sin(S.game['time'] * 3) * 0.08
        pygame.draw.circle(S.screen, GOLD, (zx, zy), int(z['r'] * pulse), 2)
        bt(S.screen, '$', (zx, zy - z['r'] - 14), 22, GOLD2, True, 'center')
    dl = []
    for b in S.wmap['buildings']:
        dl.append((b['y'] + b['h'], lambda b=b: draw_building(b, ox, oy)))
    for o in S.barrels:
        dl.append((o['y'] + 14, lambda o=o: draw_prop('barrel', o, ox, oy)))
    for o in S.crates:
        dl.append((o['y'] + 14, lambda o=o: draw_prop('crate', o, ox, oy)))
    for o in S.cacti:
        dl.append((o['y'] + o['s'], lambda o=o: draw_prop(S.wmap['prop'], o, ox, oy)))
    for o in S.rocks:
        dl.append((o['y'] + o['r'], lambda o=o: draw_prop('rock', o, ox, oy)))
    for o in S.fences:
        dl.append((o['y'] + 14, lambda o=o: draw_prop('fence', o, ox, oy)))
    dl.append((S.wmap['coach'][1] + 60, lambda: draw_coach(ox, oy)))
    dl.append((390, lambda: draw_tower(ox, oy)))
    dl.append((S.wmap['mill'][1] + 90, lambda: draw_mill(ox, oy)))
    if S.wmap['lamps']:
        dl.append((1, lambda: draw_lamps(ox, oy)))
    dl.append((S.horse.pos.y + 20, lambda: draw_horse(ox, oy)))
    for e in S.enemies:
        dl.append((e.pos.y + e.r, lambda e=e: draw_enemy(e, ox, oy)))
    if not S.player.mounted and S.state != 'title':
        dl.append((S.player.pos.y + 13, lambda: draw_person(S.player.pos, S.player.aim, (122, 59, 42), (58, 40, 26), ox, oy, S.player.walk, S.player.flash, False, S.player.de_on)))
    for p in S.pickups:
        dl.append((p['pos'].y, lambda p=p: draw_pickup(p, ox, oy)))
    if S.game['train']:
        dl.append((1760, lambda: draw_hazard(ox, oy)))
    dl.sort(key=lambda d: d[0])
    for _, f in dl:
        f()
    draw_lasso(ox, oy)
    draw_bombs(ox, oy)
    if not S.wmap['night'] and S.wmap.get('tumble', True):
        for w in S.tumble:
            x, y = int(w['x'] + ox), int(w['y'] + oy)
            if -30 < x < S.W + 30 and -30 < y < S.H + 30:
                pygame.draw.circle(S.screen, (150, 120, 70), (x, y), 12, 1)
                for i in range(4):
                    a = w['rot'] + i * 1.3
                    pygame.draw.line(S.screen, (150, 120, 70), (x, y), (int(x + math.cos(a) * 11), int(y + math.sin(a) * 11)), 1)
    for b in S.bullets:
        x, y = b['pos'].x + ox, b['pos'].y + oy
        tail = b['pos'] - b['vel'] * 0.02
        pygame.draw.line(S.screen, b['color'], (int(tail.x + ox), int(tail.y + oy)), (int(x), int(y)), 2)
        S.screen.blit(glow_sprite(5, b['color']), (int(x - 5), int(y - 5)), special_flags=pygame.BLEND_ADD)
    for p in S.parts:
        x, y = int(p['x'] + ox), int(p['y'] + oy)
        a = S.clamp(p['t'] / p['life'], 0, 1)
        if p['kind'] in ('flash', 'fire', 'spark'):
            s = glow_sprite(max(2, p['size'] * (1 if p['kind'] == 'flash' else a)), p['color'])
            S.screen.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2), special_flags=pygame.BLEND_ADD)
        elif p['kind'] == 'ring':
            pygame.draw.circle(S.screen, p['color'], (x, y), int(10 + (1 - a) * 100), 2)
        elif p['kind'] == 'smoke':
            c = tuple(int(v * a + 100 * (1 - a)) for v in p['color'])
            pygame.draw.circle(S.screen, c, (x, y), max(1, int(p['size'])))
        elif p['kind'] == 'hat':
            pygame.draw.ellipse(S.screen, p['color'], (x - 8, y - 5, 16, 10))
        elif p['kind'] == 'shell':
            pygame.draw.rect(S.screen, p['color'], (x - 1, y - 2, 3, 5))
        elif p['kind'] == 'cash':
            pygame.draw.rect(S.screen, p['color'], (x - 3, y - 2, 6, 4))
        else:
            pygame.draw.circle(S.screen, p['color'], (x, y), max(1, int(p['size'] * a)))
    for f in S.floaters:
        x, y = int(f['x'] + ox), int(f['y'] + oy)
        bt(S.screen, f['s'], (x + 1, y + 1), f['size'], INK, True, 'center')
        bt(S.screen, f['s'], (x, y), f['size'], f['c'], True, 'center')
    for b in S.birds:
        bx = 1300 + math.cos(b['a']) * b['r'] + ox
        by = 500 + math.sin(b['a']) * b['r'] * 0.6 + oy
        flap = math.sin(pygame.time.get_ticks() / 120 + b['a']) * 4
        col = (190, 196, 206) if S.wmap['night'] else (40, 30, 24)
        pygame.draw.line(S.screen, col, (bx - 8, by + flap), (bx, by), 2)
        pygame.draw.line(S.screen, col, (bx, by), (bx + 8, by + flap), 2)
    for m in S.motes:
        x, y = int(m['x'] + ox), int(m['y'] + oy)
        if 0 < x < S.W and 0 < y < S.H:
            S.screen.set_at((x, y), (255, 180, 90) if S.wmap['night'] else ((248, 250, 255) if S.wmap['ambient'] == 'snow' else (230, 200, 140)))
    if S.state == 'play':
        px, py = int(S.player.pos.x + ox), int(S.player.pos.y + oy)
        if S.game['rob'] > 0:
            pygame.draw.circle(S.screen, (60, 40, 20), (px, py), 30, 3)
            draw_arc(S.screen, (px, py), 30, S.game['rob'], GOLD2, 3)
        if S.player.reload_t > 0:
            w = WEAPONS[S.player.weapon]
            draw_arc(S.screen, (px, py), 24, 1 - S.player.reload_t / w['reload'], STEEL, 2)
    return ox, oy


def draw_fog(ox, oy):
    for f in S.fogs:
        x, y = int(f['x'] + ox), int(f['y'] + oy)
        if -300 < x < S.W + 300 and -200 < y < S.H + 200:
            s = pygame.transform.scale(S.fog_spr, (f['s'] * 2, f['s']))
            s.set_alpha(f['a'])
            S.screen.blit(s, (x - f['s'], y - f['s'] // 2))


def draw_enemy(e, ox, oy):
    tied = bool(S.lasso and S.lasso.get('target') is e)
    if e.wind > 0 and not e.c.get('melee'):
        col = (255, 70, 40) if e.c.get('boss') else (200, 60, 40)
        pygame.draw.line(S.screen, col, (int(e.pos.x + ox), int(e.pos.y + oy)), (int(S.player.pos.x + ox), int(S.player.pos.y + oy)), 2 if e.c.get('boss') else 1)
    if e.charge_t > 0:
        tip = e.pos + e.charge_dir * 200
        pygame.draw.line(S.screen, (255, 120, 40), (int(e.pos.x + ox), int(e.pos.y + oy)), (int(tip.x + ox), int(tip.y + oy)), 3)
    aim = math.atan2(S.player.pos.y - e.pos.y, S.player.pos.x - e.pos.x)
    if e.c.get('boss'):
        x, y = int(e.pos.x + ox), int(e.pos.y + oy)
        draw_shadow(S.screen, x, y, 26, 12)
        pygame.draw.circle(S.screen, (16, 12, 14), (x, y), 22)
        draw_person(e.pos, aim, e.c['coat'], e.c['hat'], ox, oy, pygame.time.get_ticks() / 80, e.flash, True, S.player.de_on, 1.5, tied)
        pygame.draw.circle(S.screen, (150, 30, 26), (x, y), 27, 2)
        if e.phase == 2:
            pygame.draw.circle(S.screen, (255, 90, 40), (x, y), 30, 1)
    else:
        draw_person(e.pos, aim, e.c['coat'], e.c['hat'], ox, oy, pygame.time.get_ticks() / 90, e.flash, e.c.get('law', False), S.player.de_on, 1.0, tied)
    if e.hp < e.maxhp and not e.c.get('boss'):
        x, y = int(e.pos.x + ox), int(e.pos.y + oy)
        pygame.draw.rect(S.screen, (40, 20, 14), (x - 14, y - 26, 28, 4))
        pygame.draw.rect(S.screen, BLOOD2, (x - 14, y - 26, int(28 * S.clamp(e.hp / e.maxhp, 0, 1)), 4))
    if e.stun > 0 and not tied:
        x, y = int(e.pos.x + ox), int(e.pos.y + oy)
        bt(S.screen, '✦', (x, y - 30), 14, GOLD2, True, 'center')
    if e.wind > 0 and e.c.get('melee'):
        x, y = int(e.pos.x + ox), int(e.pos.y + oy)
        pygame.draw.circle(S.screen, BLOOD2, (x, y), 20, 2)


def draw_pickup(p, ox, oy):
    x, y = int(p['pos'].x + ox), int(p['pos'].y + oy + math.sin(S.game['time'] * 3 + p['seed']) * 3)
    c = {'cash': GOLD2, 'ammo': STEEL, 'tonic': GREEN, 'de': DEAD}[p['kind']]
    S.screen.blit(glow_sprite(10, c), (x - 10, y - 10), special_flags=pygame.BLEND_ADD)
    pygame.draw.circle(S.screen, c, (x, y), 5)
    pygame.draw.circle(S.screen, INK, (x, y), 5, 1)


def draw_boss_bar():
    if not S.boss or S.boss.dead:
        return
    bw = min(460, S.W - 460)
    r = pygame.Rect(S.W // 2 - bw // 2, 80, bw, 40)
    panel(r, (150, 30, 26))
    nm = S.T(S.wmap['boss_name'], S.wmap['boss_en'])
    bt(S.screen, nm, (r.centerx, r.y + 12), 14, (255, 140, 110), True, 'center')
    bar(r.x + 12, r.y + 22, bw - 24, 10, S.boss.hp / S.boss.maxhp, (200, 40, 30))
    ph = S.T('阶段 %d' % S.boss.phase, 'PHASE %d' % S.boss.phase)
    bt(S.screen, ph, (r.right - 14, r.y + 12), 11, GOLD2, False, 'midright')


def draw_hud():
    r = pygame.Rect(14, 14, 190, 40)
    panel(r)
    bt(S.screen, S.T('钱财', 'CASH'), (26, 22), 11, GOLD2)
    bt(S.screen, '$%d' % S.game['money'], (192, 34), 22, GOLD2, True, 'midright')
    r = pygame.Rect(14, 60, 190, 36)
    panel(r, BLOOD)
    bt(S.screen, S.T('悬赏', 'BOUNTY'), (26, 66), 11, GOLD2)
    for i in range(5):
        star(80 + i * 16, 78, 7, BLOOD2 if i < math.ceil(S.game['wanted']) else (70, 44, 30))
    bt(S.screen, '$%d' % S.game['bounty'], (192, 78), 13, BLOOD2, True, 'midright')
    st = S.wmap['stages'][S.game['stage']]
    title, desc = (st[0], st[1]) if S.CJK else (st[2], st[3])
    ow = min(460, max(240, S.W - 440))
    r = pygame.Rect(S.W // 2 - ow // 2, 14, ow, 58)
    panel(r)
    bt(S.screen, title, (r.centerx, 28), 15, GOLD2, True, 'center')
    bt(S.screen, desc, (r.centerx, 48), 12, CREAM, False, 'center')
    if S.game['rob'] > 0:
        bar(r.x + 12, 62, r.w - 24, 4, S.game['rob'], GOLD2)
    draw_boss_bar()
    S.hud_audio = pygame.Rect(S.W - 130, 14, 116, 28)
    panel(S.hud_audio)
    bt(S.screen, S.T('M 音效:%s' % ('开' if S.audio_on else '关'), 'M AUDIO:%s' % ('ON' if S.audio_on else 'OFF')), S.hud_audio.center, 12, CREAM, False, 'center')
    S.hud_pause = pygame.Rect(S.W - 130, 48, 116, 28)
    panel(S.hud_pause)
    bt(S.screen, S.T('Esc 暂停', 'Esc PAUSE'), S.hud_pause.center, 12, CREAM, False, 'center')
    draw_minimap()
    y = 110
    for n in S.notifs:
        ts = text(n['s'], 13, INK)
        r = pygame.Rect(14, y, ts.get_width() + 22, 26)
        pygame.draw.rect(S.screen, PAPER, r)
        pygame.draw.rect(S.screen, BLOOD2 if n['warn'] else GOLD, (r.x, r.y, 4, r.h))
        S.screen.blit(ts, (r.x + 12, r.y + 5))
        y += 32
    bw = min(300, int(S.W * 0.42))
    r = pygame.Rect(14, S.H - 142, bw, 128)
    panel(r)
    bt(S.screen, S.T('生命', 'HP'), (r.x + 12, r.y + 14), 11, GOLD2)
    bar(r.x + 52, r.y + 12, bw - 66, 13, S.player.hp / 100, BLOOD2)
    bt(S.screen, S.T('体力', 'STA'), (r.x + 12, r.y + 36), 11, GOLD2)
    bar(r.x + 52, r.y + 36, bw - 66, 7, S.player.stamina / 100, GOLD)
    bt(S.screen, S.T('死眼', 'DE'), (r.x + 12, r.y + 54), 11, GOLD2)
    bar(r.x + 52, r.y + 54, bw - 66, 10, S.player.de / 100, DEAD)
    bt(S.screen, S.T('套索', 'ROPE'), (r.x + 12, r.y + 76), 11, GOLD2)
    bar(r.x + 52, r.y + 76, bw - 66, 7, 1 - S.clamp(S.player.lasso_cool / 1.1, 0, 1), ROPE)
    bt(S.screen, S.T('Q 补剂 ×%d' % S.player.tonics, 'Q TONIC x%d' % S.player.tonics), (r.x + 12, r.y + 100), 13, GREEN, True)
    if S.player.dmg_mult > 1.0:
        bt(S.screen, S.T('伤害 +%d%%' % round((S.player.dmg_mult - 1) * 100), 'DMG +%d%%' % round((S.player.dmg_mult - 1) * 100)), (r.x + bw - 12, r.y + 100), 12, GOLD2, True, 'midright')
    elif S.player.de_on:
        bt(S.screen, S.T('死眼启动', 'DEAD EYE'), (r.x + bw - 12, r.y + 100), 13, DEAD, True, 'midright')
    wr = pygame.Rect(S.W - 250, S.H - 130, 236, 116)
    panel(wr)
    w = WEAPONS[S.player.weapon]
    bt(S.screen, S.T(w['name'], w['en']), (wr.x + 12, wr.y + 14), 15, GOLD2, True)
    res = '∞' if S.player.res[S.player.weapon] == -1 else str(S.player.res[S.player.weapon])
    bt(S.screen, '%d / %s' % (S.player.mags[S.player.weapon], res), (wr.x + 12, wr.y + 44), 28, CREAM, True)
    for i in range(w['mag']):
        cx = wr.x + 130 + (i % 6) * 16
        cy = wr.y + 40 + (i // 6) * 16
        pygame.draw.circle(S.screen, GOLD2 if i < S.player.mags[S.player.weapon] else (60, 40, 22), (cx, cy), 6)
        pygame.draw.circle(S.screen, INK, (cx, cy), 6, 1)
    nw = len(WEAPONS)
    swp = (236 - 24 - (nw - 1) * 6) // nw
    for i in range(nw):
        sx = wr.x + 12 + i * (swp + 6)
        sr = pygame.Rect(sx, wr.y + 84, swp, 22)
        ok = S.player.unlocked[i]
        pygame.draw.rect(S.screen, (60, 40, 22) if not ok else ((90, 60, 26) if i == S.player.weapon else (40, 26, 14)), sr)
        pygame.draw.rect(S.screen, GOLD if i == S.player.weapon else (70, 46, 26), sr, 1)
        sh = WEAPONS[i].get('short', (WEAPONS[i]['name'][:2], WEAPONS[i]['en'][:3]))
        label = S.T(sh[0], sh[1]) if ok else S.T('锁', 'LOCK')
        bt(S.screen, '%d %s' % (i + 1, label), sr.center, 11, CREAM if ok else (110, 80, 50), False, 'center')
    if S.player.reload_t > 0:
        bt(S.screen, S.T('装填中…', 'RELOADING…'), (wr.centerx, wr.y + 68), 12, STEEL, False, 'center')
    if S.prompt_text:
        ts = text(S.prompt_text, 14, INK, True)
        r = pygame.Rect(S.W // 2 - ts.get_width() // 2 - 16, S.H - 64, ts.get_width() + 32, 30)
        pygame.draw.rect(S.screen, PAPER, r)
        pygame.draw.rect(S.screen, GOLD, r, 2)
        S.screen.blit(ts, (r.x + 16, r.y + 7))
    if S.game['hintT'] > 0:
        bt(S.screen, S.T('左键射击 · 右键/F 套索 · Shift 疾跑 · Space 死眼 · E 互动/骑马 · R 装填 · Q 补剂 · G 颗粒', 'LMB shoot · RMB/F lasso · Shift sprint · Space Dead Eye · E interact · R reload · Q tonic · G grain'), (S.W // 2, S.H - 24), 12, (220, 200, 160), False, 'center')
    if S.banner:
        a = S.clamp(S.banner['t'] / 0.4, 0, 1)
        bh = int(64 * S.clamp((3.0 - S.banner['t']) / 0.5, 0, 1) * a)
        pygame.draw.rect(S.screen, (8, 4, 2), (0, 0, S.W, bh))
        pygame.draw.rect(S.screen, (8, 4, 2), (0, S.H - bh, S.W, bh))
        bt(S.screen, S.banner['title'], (S.W // 2, int(S.H * 0.38)), 40, CREAM, True, 'center')
        bt(S.screen, S.banner['sub'], (S.W // 2, int(S.H * 0.38) + 44), 16, GOLD2, False, 'center')


def draw_minimap():
    mx, my, mw, mh = S.W - 184, 84, 168, 124
    r = pygame.Rect(mx, my, mw, mh)
    panel(r)
    sx, sy = (mw - 8) / WW, (mh - 8) / WH
    if S.wmap['water']:
        pygame.draw.rect(S.screen, (26, 40, 60), (mx + 4, my + 4 + S.wmap['water'] * sy, mw - 8, mh - 8 - S.wmap['water'] * sy))
    for b in S.wmap['buildings']:
        pygame.draw.rect(S.screen, (106, 74, 44), (mx + 4 + b['x'] * sx, my + 4 + b['y'] * sy, max(2, b['w'] * sx), max(2, b['h'] * sy)))
    pygame.draw.line(S.screen, (90, 70, 50), (mx + 4, my + 4 + 1720 * sy), (mx + mw - 4, my + 4 + 1720 * sy), 1)
    for e in S.enemies:
        col = (255, 90, 60) if e.c.get('boss') else BLOOD2
        pygame.draw.circle(S.screen, col, (int(mx + 4 + e.pos.x * sx), int(my + 4 + e.pos.y * sy)), 4 if e.c.get('boss') else 2)
    pygame.draw.circle(S.screen, (150, 100, 60), (int(mx + 4 + S.horse.pos.x * sx), int(my + 4 + S.horse.pos.y * sy)), 2)
    import sim
    z = sim.active_zone()
    if z:
        pygame.draw.circle(S.screen, GOLD2, (int(mx + 4 + z['x'] * sx), int(my + 4 + z['y'] * sy)), 4, 1)
    if S.game['stage'] == 3:
        ex, ey = S.wmap['escape']
        pygame.draw.circle(S.screen, GREEN, (int(mx + 4 + ex * sx), int(my + 4 + ey * sy)), 4)
    px, py = mx + 4 + S.player.pos.x * sx, my + 4 + S.player.pos.y * sy
    pts = []
    for i in range(3):
        a = S.player.aim + i * math.tau / 3
        pts.append((px + math.cos(a) * 5, py + math.sin(a) * 5))
    pygame.draw.polygon(S.screen, GOLD2, pts)
    if S.game['trainWarn'] > 0 and int(S.game['trainWarn'] * 6) % 2 == 0:
        pygame.draw.line(S.screen, BLOOD2, (mx + 4, my + 4 + 1720 * sy), (mx + mw - 4, my + 4 + 1720 * sy), 3)


def draw_crosshair():
    mx, my = int(S.mouse.x), int(S.mouse.y)
    hover = False
    ox, oy = S.W / 2 - S.cam['x'], S.H / 2 - S.cam['y']
    for e in S.enemies:
        if (Vector2(e.pos.x + ox, e.pos.y + oy) - S.mouse).length() < e.r + 6:
            hover = True
            break
    c = BLOOD2 if hover else CREAM
    gap = 6 + S.player.bloom * 14 + S.cross_pulse * 20
    for a in (0, math.pi / 2, math.pi, math.pi * 1.5):
        p1 = (mx + math.cos(a) * gap, my + math.sin(a) * gap)
        p2 = (mx + math.cos(a) * (gap + 7), my + math.sin(a) * (gap + 7))
        pygame.draw.line(S.screen, c, p1, p2, 2)
    pygame.draw.circle(S.screen, c, (mx, my), 2)
    if S.player.mounted and S.player.lasso_cool <= 0 and not S.lasso:
        pygame.draw.circle(S.screen, ROPE, (mx, my), int(gap + 13), 1)


def draw_title():
    dim(130)
    bt(S.screen, S.T(' · '.join(m['name'] for m in MAPS), 'DUSTFALL'), (S.W // 2, int(S.H * 0.11)), 48, CREAM, True, 'center')
    bt(S.screen, '   —   '.join(' '.join(m['en']) for m in MAPS), (S.W // 2, int(S.H * 0.11) + 44), 16, GOLD2, True, 'center')
    cn = ['零', '一', '两', '三', '四', '五']
    en_n = ['Zero', 'One', 'Two', 'Three', 'Four', 'Five']
    bt(S.screen, S.T('%s章亡命路 · 套索 · 赏金王 · 存档续玩' % cn[min(len(MAPS), 5)], '%s chapters · Lasso · Bounty King · Save & continue' % en_n[min(len(MAPS), 5)]), (S.W // 2, int(S.H * 0.11) + 72), 14, (220, 200, 160), False, 'center')
    S.title_maps = []
    nm = len(MAPS)
    mw2, mh2 = min(250, (S.W - 100 - (nm - 1) * 16) // nm), 62
    x0 = S.W // 2 - (mw2 * nm + 16 * (nm - 1)) // 2
    for i, m in enumerate(MAPS):
        r = pygame.Rect(x0 + i * (mw2 + 16), int(S.H * 0.31), mw2, mh2)
        S.title_maps.append(r)
        sel = i == S.map_idx
        pygame.draw.rect(S.screen, (46, 30, 16) if sel else (30, 20, 12), r)
        pygame.draw.rect(S.screen, GOLD2 if sel else (90, 60, 30), r, 2 if sel else 1)
        bt(S.screen, S.T(m['name'], m['en']), (r.centerx, r.y + 20), 20, GOLD2 if sel else CREAM, True, 'center')
        bt(S.screen, S.T(m['sub'], m['suben']), (r.centerx, r.y + 44), 12, (200, 180, 140), False, 'center')
    S.title_cards = []
    cw, ch = 170, 54
    x0 = S.W // 2 - (cw * 3 + 24) // 2
    for i, d in enumerate(DIFFS):
        r = pygame.Rect(x0 + i * (cw + 12), int(S.H * 0.47), cw, ch)
        S.title_cards.append(r)
        pygame.draw.rect(S.screen, (40, 26, 14), r)
        pygame.draw.rect(S.screen, GOLD2 if i == S.diff else (90, 60, 30), r, 2 if i == S.diff else 1)
        bt(S.screen, S.T(d['name'], d['en']), (r.centerx, r.y + 18), 17, GOLD2 if i == S.diff else CREAM, True, 'center')
        bt(S.screen, S.T(['轻松上手', '标准西部', '子弹不长眼'][i], ['Easy', 'Normal', 'Brutal'][i]), (r.centerx, r.y + 38), 11, (200, 180, 140), False, 'center')
    S.title_cont = None
    if world.has_save():
        S.title_cont = pygame.Rect(S.W // 2 - 270, int(S.H * 0.63), 260, 46)
        button(S.title_cont, S.T('继续亡命（Enter）', 'CONTINUE (Enter)'), True)
        S.title_start = pygame.Rect(S.W // 2 + 10, int(S.H * 0.63), 260, 46)
        button(S.title_start, S.T('新的征程（N）', 'NEW RUN (N)'), False)
    else:
        S.title_start = pygame.Rect(S.W // 2 - 130, int(S.H * 0.63), 260, 46)
        button(S.title_start, S.T('踏上亡命路（Enter）', 'START (Enter)'), True)
    bt(S.screen, S.T('Tab 切换地图 · 1/2/3 或 ←/→ 选难度', 'Tab: map · 1/2/3 or arrows: difficulty'), (S.W // 2, int(S.H * 0.735)), 12, (190, 170, 135), False, 'center')
    lines = S.T('WASD 移动 · 左键射击 · 右键/F 套索 · Shift 疾跑 · Space 死眼 · E 互动/上下马 · R 装填 · Q 补剂 · 1-3 武器 · M 音效 · G 颗粒 · Esc 暂停',
                'WASD · LMB shoot · RMB/F lasso · Shift sprint · Space Dead Eye · E interact · R reload · Q tonic · 1-3 weapons · M audio · G grain · Esc pause')
    bt(S.screen, lines, (S.W // 2, int(S.H * 0.83)), 12, (220, 200, 160), False, 'center')
    bt(S.screen, S.T('马上甩套索拖行 2 秒即可捆缚，赏金翻倍。抢完三票，赏金王就会找上门。', 'Lasso from horseback and drag 2s to hogtie for double bounty. The King comes after the third job.'), (S.W // 2, int(S.H * 0.88)), 13, GOLD2, False, 'center')


def draw_pause():
    dim(165)
    bt(S.screen, S.T('暂停', 'PAUSED'), (S.W // 2, int(S.H * 0.24)), 46, CREAM, True, 'center')
    S.pause_btns = []
    labels = [S.T('继续（Esc）', 'RESUME (Esc)'), S.T('保存进度（S）', 'SAVE (S)'),
              S.T('保存并回标题（T）', 'SAVE & TITLE (T)'), S.T('重新开始（Enter）', 'RESTART (Enter)'),
              S.T('音效开关（M）', 'AUDIO (M)')]
    for i, lb in enumerate(labels):
        r = pygame.Rect(S.W // 2 - 150, int(S.H * 0.36) + i * 54, 300, 44)
        S.pause_btns.append(r)
        button(r, lb, i == 0)


def draw_end():
    dim(175)
    won = S.state == 'win'
    nextmap = won and S.map_idx + 1 < len(MAPS)
    nxt = MAPS[S.map_idx + 1] if nextmap else None
    if won:
        if nextmap:
            cn = ['一', '二', '三', '四', '五', '六']
            rn = ['I', 'II', 'III', 'IV', 'V', 'VI']
            title = S.T('第%s章 · 逃出生天' % cn[min(S.map_idx, 5)], 'CHAPTER %s · ESCAPED' % rn[min(S.map_idx, 5)])
        else:
            title = S.T('传奇落幕', 'THE LEGEND ENDS')
    else:
        title = S.T('你死在了' + S.wmap['name'], 'YOU DIED IN ' + S.wmap['en'])
    bt(S.screen, title, (S.W // 2, int(S.H * 0.15)), 44, GOLD2 if won else BLOOD2, True, 'center')
    if nextmap:
        flavor = S.T('%s还在前头 —— 带着钱和枪，继续下一章。' % nxt['name'], '%s still waits. Take the money and ride on.' % nxt['en'])
    elif won:
        flavor = S.T('%d章亡命路走到尽头，通缉令会一直贴着。' % len(MAPS), 'All %d chapters done. The posters stay up.' % len(MAPS))
    else:
        flavor = S.T('终结你的：%s' % S.game['killer'], 'Killed by: %s' % S.game['killer'])
    bt(S.screen, flavor, (S.W // 2, int(S.H * 0.15) + 44), 15, CREAM, False, 'center')
    acc = S.game['hits'] / S.game['shots'] * 100 if S.game['shots'] else 0
    t = int(S.game['time'])
    rows = [
        (S.T('钱财', 'Money'), '$%d' % S.game['money']),
        (S.T('悬赏', 'Bounty'), '$%d' % S.game['bounty']),
        (S.T('击杀 / 捆缚', 'Kills / Hogtied'), '%d / %d' % (S.game['kills'], S.game['captures'])),
        (S.T('命中率', 'Accuracy'), '%d%%' % acc),
        (S.T('用时', 'Time'), '%d:%02d' % (t // 60, t % 60)),
        (S.T('进度', 'Progress'), '%s %d/3' % (S.T(S.wmap['name'], S.wmap['en']), min(3, S.game['stage']))),
    ]
    r = pygame.Rect(S.W // 2 - 190, int(S.H * 0.31), 380, 190)
    panel(r)
    for i, (k, v) in enumerate(rows):
        yy = r.y + 22 + i * 27
        bt(S.screen, k, (r.x + 24, yy), 15, GOLD2)
        bt(S.screen, v, (r.x + r.w - 24, yy), 15, CREAM, True, 'midright')
    if won:
        score = S.game['money'] + S.game['kills'] * 15 + S.game['captures'] * 25 + acc * 8 - S.game['time'] * 1.2
        rank = 'S' if score >= 2600 else 'A' if score >= 1900 else 'B' if score >= 1200 else 'C'
        rr = pygame.Rect(r.right + 26, r.y + 30, 90, 90)
        pygame.draw.rect(S.screen, BLOOD, rr, 4)
        bt(S.screen, rank, rr.center, 56, BLOOD2, True, 'center')
    S.end_btns = []
    if nextmap:
        labs = [S.T('前往%s（Enter）' % nxt['name'], 'ON TO %s (Enter)' % nxt['en']), S.T('返回标题（T）', 'TITLE (T)')]
    else:
        labs = [S.T('再来一次（Enter）', 'RESTART (Enter)'), S.T('返回标题（T）', 'TITLE (T)')]
    for i, lb in enumerate(labs):
        rr = pygame.Rect(S.W // 2 - 300 + i * 310, int(S.H * 0.79), 290, 46)
        S.end_btns.append(rr)
        button(rr, lb, i == 0)


def render():
    S.screen.fill((16, 9, 5) if not S.wmap['night'] else (8, 10, 16))
    ox, oy = draw_world()
    if S.wmap['night']:
        S.night_surf.set_alpha(S.wmap['night'])
        S.screen.blit(S.night_surf, (0, 0))
        draw_lamp_glow(ox, oy)
        draw_fog(ox, oy)
    if S.player.de_on and S.state == 'play':
        S.screen.blit(S.de_tint, (0, 0))
        S.screen.blit(S.de_overlay, (0, 0))
    if S.dmg_flash > 0:
        S.flash_surf.set_alpha(int(S.dmg_flash * 200))
        S.screen.blit(S.flash_surf, (0, 0))
    S.screen.blit(S.vignette, (0, 0))
    if S.opts['grain']:
        gx, gy = random.randrange(128), random.randrange(128)
        for x in range(-gx, S.W, 128):
            for y in range(-gy, S.H, 128):
                S.screen.blit(S.grain, (x, y))
    if S.state in ('play', 'pause'):
        draw_hud()
        if S.state == 'play':
            draw_crosshair()
    if S.state == 'title':
        draw_title()
    elif S.state == 'pause':
        draw_pause()
    elif S.state in ('dead', 'win') and S.game['end_delay'] <= 0:
        draw_end()
    if S.touch:
        S.touch.draw()
    pygame.display.flip()


import world