import pygame
from pygame.math import Vector2
from data import MAPS, W, H

screen = None
clock = None
ground = None
decals = None
vignette = None
de_overlay = None
de_tint = None
flash_surf = None
night_surf = None
scrim = None
grain = None
fog_spr = None
horse_sprite = None
wmap = MAPS[0]
_ground_cache = {}
FONT_PATH = None
CJK = False
_fcache = {}
_tcache = {}
_glow = {}
_shadow = {}
solids = []
brects = []
barrels = []
crates = []
cacti = []
rocks = []
fences = []
tumble = []
birds = []
motes = []
fogs = []
enemies = []
bullets = []
bombs = []
parts = []
pickups = []
floaters = []
notifs = []
banner = None
player = None
horse = None
boss = None
lasso = None
game = {}
opts = {'grain': True}
cam = {'x': 1000.0, 'y': 1000.0, 'trauma': 0.0}
state = 'title'
diff = 1
map_idx = 0
audio_on = True
mouse = Vector2(W / 2, H / 2)
mouse_down = False
lasso_req = False
pressed = set()
held = set()
focus_hint = False
prompt_text = ''
dmg_flash = 0.0
cross_pulse = 0.0
mill_a = 0.0
smoke_t = 0.0
mus_t = 2.0
hb_t = 0.0
hoof_t = 0.0
chug_t = 0.0
save_t = 25.0
title_cards = []
title_maps = []
title_start = None
title_cont = None
end_btns = []
pause_btns = []
hud_audio = None
hud_pause = None
AU = None
touch = None


def clamp(v, a, b):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def ang_lerp(a, b, t):
    d = (b - a + math.pi) % (2 * math.pi) - math.pi
    return a + d * t


def T(zh, en):
    return zh if CJK else en


import math