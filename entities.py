import random
from pygame.math import Vector2
from data import ETYPES, DIFFS
import state as S


class Player:
    def __init__(self):
        self.pos = Vector2(S.wmap['start'])
        self.vel = Vector2()
        self.r = 13
        self.hp = 100
        self.stamina = 100
        self.de = 100
        self.de_on = False
        self.tonics = 2
        self.weapon = 0
        self.mags = [6, 10, 2]
        self.res = [-1, 60, 24]
        self.unlocked = [True, False, False]
        self.dmg_mult = 1.0
        self.cool = 0
        self.reload_t = 0
        self.bloom = 0
        self.mounted = False
        self.aim = 0
        self.walk = 0
        self.flash = 0
        self.whistle = 0
        self.dust = 0
        self.speed = 0
        self.lasso_cool = 0


class Horse:
    def __init__(self):
        self.pos = Vector2(S.wmap['horse'])
        self.vel = Vector2()
        self.r = 24
        self.facing = 0
        self.mode = 'idle'
        self.gallop = 0


class Enemy:
    def __init__(self, kind, pos, hp=None):
        c = ETYPES[kind]
        self.kind = kind
        self.c = c
        self.pos = Vector2(pos)
        self.vel = Vector2()
        self.r = c['r']
        scale = DIFFS[S.diff]['hp'] * (1 + S.game.get('wanted', 0) * 0.05) * (1.22 if S.map_idx else 1.0)
        self.maxhp = c['hp'] * scale
        self.hp = self.maxhp if hp is None else hp
        self.cool = random.uniform(0.3, 1.2)
        self.wind = 0
        self.orbit = random.choice([-1, 1])
        self.flip = random.uniform(1, 2.5)
        self.flash = 0
        self.knock = Vector2()
        self.trample = 0
        self.stuck = 0
        self.stun = 0
        self.react = random.uniform(0.5, 1.1)
        self.dead = False
        self.phase = 1
        self.bombT = 3.0
        self.chargeT = 5.0
        self.charge_t = 0
        self.charge_dir = Vector2(1, 0)
        self.summoned = False