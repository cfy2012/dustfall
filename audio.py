import pygame, math, random, array
from data import SR
import state as S


class Audio:
    def __init__(self):
        self.ok = pygame.mixer.get_init() is not None
        self.sounds = {}
        self.wind = None
        if self.ok:
            pygame.mixer.set_num_channels(24)
            self.build()

    def mk(self, gen, dur, vol=1.0):
        n = int(SR * dur)
        buf = array.array('h')
        for i in range(n):
            v = gen(i / SR, i / n)
            buf.append(int(S.clamp(v * vol, -1, 1) * 31000))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def shot(self, f, nd, bd, v):
        st = {'lp': 0.0}
        def g(t, p):
            n = random.random() * 2 - 1
            st['lp'] += (n - st['lp']) * 0.35
            return st['lp'] * math.exp(-p * nd) + math.sin(2 * math.pi * f * t) * math.exp(-p * bd) * 0.8
        return self.mk(g, 0.22, v)

    def build(self):
        s = self.sounds
        s['revolver'] = self.shot(150, 14, 9, 0.8)
        s['rifle'] = self.shot(190, 18, 11, 0.7)
        s['shotgun'] = self.shot(95, 8, 6, 0.95)
        s['handcannon'] = self.shot(64, 6, 4, 1.0)
        s['eshot'] = self.shot(210, 16, 10, 0.35)
        s['reload'] = self.mk(lambda t, p: (random.random() * 2 - 1) * (math.exp(-((p % 0.33) * 30)) * 0.5), 0.4, 0.5)
        s['dry'] = self.mk(lambda t, p: (random.random() * 2 - 1) * math.exp(-p * 40), 0.05, 0.4)
        s['hit'] = self.mk(lambda t, p: math.sin(2 * math.pi * 1200 * t) * math.exp(-p * 30), 0.06, 0.35)
        s['kill'] = self.mk(lambda t, p: math.sin(2 * math.pi * (110 - 60 * p) * t) * math.exp(-p * 8), 0.25, 0.6)
        s['hurt'] = self.mk(lambda t, p: math.sin(2 * math.pi * (200 - 120 * p) * t) * math.exp(-p * 7) + (random.random() * 2 - 1) * math.exp(-p * 12) * 0.4, 0.3, 0.6)
        s['boom'] = self.mk(lambda t, p: (random.random() * 2 - 1) * math.exp(-p * 4) * 0.9 + math.sin(2 * math.pi * (60 - 30 * p) * t) * math.exp(-p * 5), 0.7, 0.95)
        s['cash'] = self.mk(lambda t, p: math.sin(2 * math.pi * (1320 if p < 0.4 else 1760) * t) * math.exp(-(p % 0.4) * 8), 0.25, 0.4)
        s['tick'] = self.mk(lambda t, p: math.sin(2 * math.pi * 900 * t) * math.exp(-p * 40), 0.04, 0.25)
        s['dein'] = self.mk(lambda t, p: math.sin(2 * math.pi * (400 - 340 * p) * t) * math.exp(-p * 3), 0.5, 0.5)
        s['deout'] = self.mk(lambda t, p: math.sin(2 * math.pi * (60 + 340 * p) * t) * math.exp(-p * 4), 0.35, 0.4)
        s['heart'] = self.mk(lambda t, p: math.sin(2 * math.pi * 55 * t) * (math.exp(-p * 20) + (0.6 * math.exp(-((p - 0.35) ** 2) * 200) if p > 0.3 else 0)), 0.4, 0.7)
        s['hoof'] = self.mk(lambda t, p: (random.random() * 2 - 1) * math.exp(-p * 25) * 0.7 + math.sin(2 * math.pi * 180 * t) * math.exp(-p * 30), 0.09, 0.4)
        s['whistle'] = self.mk(lambda t, p: math.sin(2 * math.pi * (900 + 500 * math.sin(p * 6)) * t) * math.sin(p * math.pi), 0.4, 0.35)
        s['train'] = self.mk(lambda t, p: (math.sin(2 * math.pi * 620 * t) + math.sin(2 * math.pi * 740 * t) + math.sin(2 * math.pi * 880 * t)) / 3 * math.sin(min(1, p * 4) * math.pi / 2) * math.exp(-p * 1.5), 0.9, 0.35)
        s['chug'] = self.mk(lambda t, p: (random.random() * 2 - 1) * math.exp(-p * 12), 0.12, 0.3)
        s['ui'] = self.mk(lambda t, p: math.sin(2 * math.pi * 800 * t) * math.exp(-p * 30), 0.05, 0.3)
        s['unlock'] = self.mk(lambda t, p: math.sin(2 * math.pi * (440 * (1 + int(p * 3))) * t) * math.exp(-(p % 0.33) * 6), 0.45, 0.4)
        s['tonic'] = self.mk(lambda t, p: math.sin(2 * math.pi * (300 + 200 * p) * t) * math.sin(p * math.pi), 0.3, 0.4)
        s['death'] = self.mk(lambda t, p: math.sin(2 * math.pi * (180 - 140 * p) * t) * math.exp(-p * 2), 1.2, 0.6)
        s['win'] = self.mk(lambda t, p: math.sin(2 * math.pi * (330 * (1 + int(p * 4) * 0.5)) * t) * math.exp(-(p % 0.25) * 5), 1.0, 0.45)
        s['lasso'] = self.mk(lambda t, p: (random.random() * 2 - 1) * math.sin(p * math.pi) * 0.6 + math.sin(2 * math.pi * (700 - 400 * p) * t) * 0.2, 0.3, 0.4)
        s['snap'] = self.mk(lambda t, p: (random.random() * 2 - 1) * math.exp(-p * 22) + math.sin(2 * math.pi * 260 * t) * math.exp(-p * 18), 0.15, 0.5)
        s['hogtie'] = self.mk(lambda t, p: math.sin(2 * math.pi * (150 - 70 * p) * t) * math.exp(-p * 6) + (random.random() * 2 - 1) * math.exp(-p * 16) * 0.4, 0.35, 0.6)
        s['bossin'] = self.mk(lambda t, p: (math.sin(2 * math.pi * 82 * t) + math.sin(2 * math.pi * 123 * t)) * 0.5 * math.exp(-p * 1.6) + (random.random() * 2 - 1) * math.exp(-p * 6) * 0.3, 1.4, 0.6)
        s['fuse'] = self.mk(lambda t, p: (random.random() * 2 - 1) * 0.35 * (0.5 + 0.5 * math.sin(t * 60)), 0.5, 0.35)
        s['save'] = self.mk(lambda t, p: math.sin(2 * math.pi * (660 if p < 0.5 else 990) * t) * math.exp(-(p % 0.5) * 10), 0.3, 0.3)
        for i, f in enumerate([164.8, 196.0, 220.0, 246.9, 293.7]):
            s['pluck%d' % i] = self.mk(lambda t, p, f=f: math.sin(2 * math.pi * f * t) * math.exp(-p * 4) + math.sin(2 * math.pi * f * 2 * t) * math.exp(-p * 7) * 0.3, 1.2, 0.3)
        st = {'lp': 0.0}
        def wg(t, p):
            st['lp'] += ((random.random() * 2 - 1) - st['lp']) * 0.02
            return st['lp'] * (0.6 + 0.4 * math.sin(t * 0.7))
        self.wind = self.mk(wg, 2.0, 0.5)
        self.start_wind()

    def start_wind(self):
        if self.ok and S.audio_on and self.wind:
            self.wind.set_volume(0.06)
            self.wind.play(-1)

    def play(self, name, vol=1.0):
        if self.ok and S.audio_on and name in self.sounds:
            s = self.sounds[name]
            s.set_volume(vol)
            s.play()