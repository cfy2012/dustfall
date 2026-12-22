import pygame, math, random, os, glob, sys
from data import *
import state as S


def init_fonts():
    paths = ['C:/Windows/Fonts/msyh.ttc', 'C:/Windows/Fonts/msyh.ttf', 'C:/Windows/Fonts/simhei.ttf', 'C:/Windows/Fonts/simsun.ttc',
             '/System/Library/Fonts/PingFang.ttc', '/System/Library/Fonts/STHeiti Light.ttc', '/Library/Fonts/Arial Unicode.ttf']
    paths += glob.glob('/usr/share/fonts/**/NotoSansCJK*.tt*', recursive=True)
    paths += glob.glob('/usr/share/fonts/**/wqy*.tt*', recursive=True)
    for p in paths:
        if os.path.exists(p):
            try:
                pygame.font.Font(p, 16).render('测试', True, (255, 255, 255))
                S.FONT_PATH = p
                S.CJK = True
                return
            except Exception:
                pass
    # 安卓 / 浏览器里没有 fc-list，pygame 的 sysfont 会尝试跑子进程然后抛 PermissionError，
    # 找不到字体文件就直接用 pygame 自带的默认字体。
    android = sys.platform.startswith('android') or 'ANDROID_ARGUMENT' in os.environ
    m = None
    if not android:
        try:
            m = pygame.font.match_font('microsoftyahei,simhei,notosanscjksc,wenquanyimicrohei,pingfangsc,heitisc,arialunicodems')
        except Exception:
            m = None
    if m:
        S.FONT_PATH = m
        S.CJK = True
    else:
        S.FONT_PATH = None


def font(size, bold=False):
    k = (size, bold)
    if k not in S._fcache:
        if S.FONT_PATH:
            f = pygame.font.Font(S.FONT_PATH, size)
            f.set_bold(bold)
        else:
            f = pygame.font.Font(None, size)
        f.set_bold(bold)
        S._fcache[k] = f
    return S._fcache[k]


def text(s, size=16, color=CREAM, bold=False):
    k = (s, size, color, bold)
    if k not in S._tcache:
        if len(S._tcache) > 700:
            S._tcache.clear()
        S._tcache[k] = font(size, bold).render(s, True, color)
    return S._tcache[k]


def bt(surf, s, pos, size=16, color=CREAM, bold=False, anchor='topleft'):
    ts = text(s, size, color, bold)
    r = ts.get_rect()
    setattr(r, anchor, pos)
    surf.blit(ts, r)
    return r


def glow_sprite(r, color):
    r = max(2, int(r))
    k = (r, color)
    if k not in S._glow:
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA, 32)
        for i in range(r, 0, -1):
            a = int(210 * (1 - (i - 1) / r) ** 2)
            pygame.draw.circle(s, (*color, a), (r, r), i)
        S._glow[k] = s
    return S._glow[k]


def shadow_sprite(rx, ry):
    k = (max(1, int(rx)), max(1, int(ry)))
    if k not in S._shadow:
        s = pygame.Surface((k[0] * 2, k[1] * 2), pygame.SRCALPHA, 32)
        pygame.draw.ellipse(s, (14, 8, 4, 78), s.get_rect())
        S._shadow[k] = s
    return S._shadow[k]


def draw_shadow(surf, x, y, rx, ry):
    s = shadow_sprite(rx, ry)
    surf.blit(s, (int(x + 10 - rx), int(y + 8 - ry)))


def build_overlays():
    small = pygame.Surface((160, 100), pygame.SRCALPHA, 32)
    de = pygame.Surface((160, 100), pygame.SRCALPHA, 32)
    for y in range(100):
        for x in range(160):
            dx, dy = (x - 80) / 80, (y - 50) / 50
            d = min(1.0, math.hypot(dx, dy * 1.05))
            a = int(S.clamp((d - 0.5) / 0.5, 0, 1) ** 1.6 * 165)
            small.set_at((x, y), (12, 5, 2, a))
            de.set_at((x, y), (110, 12, 6, int(a * 0.9)))
    S.vignette = pygame.transform.smoothscale(small, (S.W, S.H))
    S.de_overlay = pygame.transform.smoothscale(de, (S.W, S.H))
    S.flash_surf = S.de_overlay.copy()
    S.de_tint = pygame.Surface((S.W, S.H), pygame.SRCALPHA, 32)
    S.de_tint.fill((150, 25, 12, 26))
    S.night_surf = pygame.Surface((S.W, S.H), pygame.SRCALPHA, 32)
    S.night_surf.fill((14, 22, 48, 255))
    S.scrim = pygame.Surface((S.W, S.H), pygame.SRCALPHA, 32)
    S.scrim.fill((10, 5, 2, 255))
    S.grain = pygame.Surface((128, 128), pygame.SRCALPHA, 32)
    for _ in range(600):
        v = random.randrange(80, 160)
        S.grain.set_at((random.randrange(128), random.randrange(128)), (v, v, v, random.randrange(4, 10)))
    S.fog_spr = pygame.Surface((256, 128), pygame.SRCALPHA, 32)
    for i in range(24, 0, -1):
        pygame.draw.ellipse(S.fog_spr, (176, 190, 210, 3), (128 - i * 5, 64 - i * 2, i * 10, i * 4))


def panel(rect, border=GOLD):
    pygame.draw.rect(S.screen, (28, 17, 10), rect)
    pygame.draw.rect(S.screen, border, rect, 1)
    pygame.draw.rect(S.screen, (60, 40, 22), rect.inflate(-4, -4), 1)


def bar(x, y, w, h, frac, color):
    pygame.draw.rect(S.screen, (20, 11, 6), (x, y, w, h))
    pygame.draw.rect(S.screen, color, (x, y, int(w * S.clamp(frac, 0, 1)), h))
    pygame.draw.rect(S.screen, (70, 46, 26), (x, y, w, h), 1)


def star(cx, cy, r, color):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    pygame.draw.polygon(S.screen, color, pts)


def dim(a=150):
    S.scrim.set_alpha(a)
    S.screen.blit(S.scrim, (0, 0))


def button(rect, label, hot=False):
    pygame.draw.rect(S.screen, (90, 60, 26) if hot else (40, 26, 14), rect)
    pygame.draw.rect(S.screen, GOLD2 if hot else GOLD, rect, 2)
    bt(S.screen, label, rect.center, 16, CREAM, True, 'center')


def draw_arc(surf, center, r, frac, color, width):
    frac = S.clamp(frac, 0, 1)
    if frac <= 0:
        return
    pts = []
    steps = max(2, int(24 * frac))
    for i in range(steps + 1):
        a = -math.pi / 2 + math.tau * frac * i / steps
        pts.append((center[0] + math.cos(a) * r, center[1] + math.sin(a) * r))
    pygame.draw.lines(surf, color, False, pts, width)