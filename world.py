import pygame, random, json, os
from pygame.math import Vector2
from data import *
import state as S
from entities import Player, Horse, Enemy


def build_world(mi):
    S.wmap = MAPS[mi]
    rng = random.Random(9001 + mi)
    if mi in S._ground_cache:
        S.ground = S._ground_cache[mi]
    else:
        g = pygame.Surface((WW, WH)).convert()
        base = S.wmap['ground']
        g.fill(base)
        for x in range(0, WW, 40):
            k = 1 - x / WW
            c = (S.clamp(int(base[0] + 12 * k), 0, 255), S.clamp(int(base[1] + 8 * k), 0, 255), S.clamp(int(base[2] + 5 * k), 0, 255))
            pygame.draw.rect(g, c, (x, 0, 40, WH))
        for _ in range(70):
            x, y = rng.randrange(WW), rng.randrange(WH)
            rx, ry = rng.randint(40, 160), rng.randint(20, 70)
            pygame.draw.ellipse(g, rng.choice(S.wmap['patch']), (x - rx, y - ry, rx * 2, ry * 2))
        for _ in range(2400):
            g.set_at((rng.randrange(WW), rng.randrange(WH)), rng.choice(S.wmap['speck']))
        pygame.draw.rect(g, S.wmap['road'], (0, 950, WW, 110))
        pygame.draw.rect(g, S.wmap['road'], (1280, 350, 110, 1250))
        for x in range(0, WW, 60):
            pygame.draw.line(g, S.wmap['rut'], (x, 985), (x + 40, 985), 2)
            pygame.draw.line(g, S.wmap['rut'], (x, 1025), (x + 40, 1025), 2)
        for b in S.wmap['buildings']:
            pygame.draw.rect(g, S.wmap['plank'], (b['x'] - 20, b['y'] + b['h'], b['w'] + 40, 26))
            for px in range(b['x'] - 20, b['x'] + b['w'] + 20, 16):
                pygame.draw.line(g, S.wmap['rut'], (px, b['y'] + b['h']), (px, b['y'] + b['h'] + 26), 1)
        if S.wmap['water']:
            wy = S.wmap['water']
            pygame.draw.rect(g, (24, 38, 58), (0, wy, WW, WH - wy))
            for i in range(14):
                yy = wy + 12 + i * 22
                pygame.draw.line(g, (30, 48 + i, 72 + i), (0, yy), (WW, yy), 2)
            pygame.draw.line(g, (96, 84, 62), (0, wy), (WW, wy), 5)
            for p in S.wmap['piers']:
                pygame.draw.rect(g, (92, 74, 52), p)
                for px in range(p[0], p[0] + p[2], 15):
                    pygame.draw.line(g, (68, 54, 38), (px, p[1]), (px, p[1] + p[3]), 1)
            for x in range(0, WW, 28):
                pygame.draw.rect(g, (58, 46, 34), (x, 1720 - 22, 18, 44))
            pygame.draw.rect(g, (86, 92, 100), (0, 1714, WW, 5))
            pygame.draw.rect(g, (86, 92, 100), (0, 1729, WW, 5))
        else:
            for x in range(0, WW, 28):
                pygame.draw.rect(g, (96, 70, 44), (x, 1720 - 22, 18, 44))
            pygame.draw.rect(g, (120, 124, 130), (0, 1706, WW, 5))
            pygame.draw.rect(g, (120, 124, 130), (0, 1729, WW, 5))
        ex, ey = S.wmap['escape']
        pygame.draw.ellipse(g, S.wmap['patch'][0], (ex - 110, ey - 95, 220, 190))
        for b in S.wmap['buildings']:
            pygame.draw.rect(g, S.wmap['shadow'], (b['x'] + 18, b['y'] + 14, b['w'], b['h']))
        c = S.wmap['coach']
        pygame.draw.rect(g, S.wmap['shadow'], (c[0] + 18, c[1] + 14, c[2], c[3]))
        t = S.wmap['tower']
        pygame.draw.rect(g, S.wmap['shadow'], (t[0] + 18, t[1] + 14, t[2], t[3]))
        S.ground = g
        S._ground_cache[mi] = g
    S.decals = pygame.Surface((WW, WH), pygame.SRCALPHA, 32)
    S.brects = [pygame.Rect(b['x'], b['y'], b['w'], b['h']) for b in S.wmap['buildings']]
    coach = pygame.Rect(*S.wmap['coach'])
    tower = pygame.Rect(*S.wmap['tower'])
    S.solids = S.brects + [coach, tower]
    for lst in (S.cacti, S.rocks, S.crates, S.fences, S.tumble, S.birds, S.motes, S.fogs):
        lst.clear()
    for _ in range(14):
        x, y = rng.choice([(rng.randrange(100, 700), rng.randrange(100, 1500)), (rng.randrange(1900, 2500), rng.randrange(100, 1500)), (rng.randrange(700, 1900), rng.randrange(1300, 1500))])
        S.cacti.append({'x': x, 'y': y, 's': rng.randint(16, 26)})
    for _ in range(8):
        x, y = rng.randrange(150, WW - 150), rng.randrange(150, 1500)
        if not any(r.collidepoint(x, y) for r in S.brects):
            S.rocks.append({'x': x, 'y': y, 'r': rng.randint(16, 30)})
    for c in S.cacti:
        S.solids.append(pygame.Rect(c['x'] - 8, c['y'] - 8, 16, 16))
    for r in S.rocks:
        S.solids.append(pygame.Rect(r['x'] - r['r'], r['y'] - r['r'] // 2, r['r'] * 2, r['r']))
    for x, y in S.wmap['crates']:
        S.crates.append({'x': x, 'y': y})
    for x, y, w in S.wmap['fences']:
        S.fences.append({'x': x, 'y': y, 'w': w})
    for i in range(3):
        S.tumble.append({'x': rng.randrange(WW), 'y': rng.randrange(200, 1450), 'v': rng.uniform(45, 100), 'rot': rng.uniform(0, 6)})
    for i in range(2):
        S.birds.append({'a': rng.uniform(0, 6), 'r': 260 + i * 90, 'sp': 0.14 + i * 0.05})
    if S.wmap['ambient'] == 'snow':
        for i in range(46):
            S.motes.append({'x': rng.randrange(WW), 'y': rng.randrange(WH), 'vx': rng.uniform(-14, 14), 'vy': rng.uniform(26, 62)})
    else:
        for i in range(28):
            S.motes.append({'x': rng.randrange(WW), 'y': rng.randrange(WH), 'vx': rng.uniform(8, 24), 'vy': rng.uniform(-14, -2) if S.wmap['night'] else rng.uniform(-6, 6)})
    if S.wmap['ambient'] == 'fog':
        for i in range(7):
            S.fogs.append({'x': rng.randrange(WW), 'y': rng.randrange(300, WH - 100), 'v': rng.uniform(10, 26), 's': rng.randint(160, 300), 'a': rng.randint(16, 30)})
    S.horse_sprite = pygame.Surface((90, 56), pygame.SRCALPHA, 32)
    pygame.draw.ellipse(S.horse_sprite, (96, 62, 36), (10, 14, 62, 28))
    pygame.draw.ellipse(S.horse_sprite, (110, 74, 44), (58, 10, 26, 20))
    pygame.draw.circle(S.horse_sprite, (110, 74, 44), (80, 18), 9)
    pygame.draw.polygon(S.horse_sprite, (60, 40, 24), [(60, 12), (70, 4), (74, 14)])
    pygame.draw.line(S.horse_sprite, (60, 40, 24), (12, 26), (2, 34), 4)
    pygame.draw.ellipse(S.horse_sprite, (70, 44, 26), (30, 18, 26, 20))
    pygame.draw.circle(S.horse_sprite, (40, 26, 16), (84, 16), 2)


def reset_barrels():
    S.barrels.clear()
    for x, y in S.wmap['barrels']:
        S.barrels.append({'x': x, 'y': y, 'hp': 20, 'fuse': -1})


def reset_game():
    S.player = Player()
    S.horse = Horse()
    for lst in (S.enemies, S.bullets, S.bombs, S.parts, S.pickups, S.floaters, S.notifs):
        lst.clear()
    S.banner = None
    S.boss = None
    S.lasso = None
    S.dmg_flash = 0
    S.prompt_text = ''
    S.save_t = 25.0
    reset_barrels()
    S.decals.fill((0, 0, 0, 0))
    S.game = {'money': 0, 'bounty': 0, 'wanted': 0.0, 'heat': 0, 'kills': 0, 'shots': 0, 'hits': 0, 'time': 0, 'stage': 0,
              'captures': 0, 'rob': 0, 'spawnT': 3, 'escT': 12, 'trainT': 30, 'trainWarn': 0, 'train': None,
              'bossT': 10, 'boss_done': False, 'slowmo': 0, 'end_delay': 0, 'killer': '', 'hintT': 16, 'tickT': 0, 'queue': []}
    S.cam['x'], S.cam['y'], S.cam['trauma'] = S.player.pos.x, S.player.pos.y, 0


def has_save():
    return os.path.exists(SAVE_PATH)


def delete_save():
    try:
        if os.path.exists(SAVE_PATH):
            os.remove(SAVE_PATH)
    except OSError:
        pass


def save_game(quiet=True):
    if S.state != 'play' or S.player is None:
        return
    keys = ('money', 'bounty', 'wanted', 'heat', 'kills', 'shots', 'hits', 'time', 'stage', 'captures', 'bossT', 'boss_done', 'trainT', 'escT')
    data = {
        'v': 4, 'map': S.map_idx, 'diff': S.diff, 'opts': S.opts,
        'player': {'x': S.player.pos.x, 'y': S.player.pos.y, 'hp': S.player.hp, 'stamina': S.player.stamina, 'de': S.player.de,
                   'tonics': S.player.tonics, 'weapon': S.player.weapon, 'mags': S.player.mags, 'res': S.player.res,
                   'unlocked': S.player.unlocked, 'dmg_mult': S.player.dmg_mult},
        'horse': [S.horse.pos.x, S.horse.pos.y],
        'game': {k: S.game[k] for k in keys},
        'enemies': [[e.kind, e.pos.x, e.pos.y, e.hp] for e in S.enemies if not e.dead and not e.c.get('boss')],
        'boss': [S.boss.pos.x, S.boss.pos.y, S.boss.hp, S.boss.phase] if S.boss and not S.boss.dead else None,
        'barrels': [[b['x'], b['y'], b['hp']] for b in S.barrels],
    }
    try:
        with open(SAVE_PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f)
        if not quiet:
            import combat
            combat.add_notif(S.T('进度已保存', 'Progress saved'))
            if S.AU:
                S.AU.play('save')
    except OSError:
        if not quiet:
            import combat
            combat.add_notif(S.T('存档写入失败', 'Save failed'), True)


def load_game():
    try:
        with open(SAVE_PATH, encoding='utf-8') as f:
            d = json.load(f)
        if d.get('v') != 4:
            return False
        S.map_idx = S.clamp(int(d['map']), 0, len(MAPS) - 1)
        S.diff = S.clamp(int(d['diff']), 0, 2)
        S.opts.update(d.get('opts', {}))
        build_world(S.map_idx)
        reset_game()
        p = d['player']
        S.player.pos = Vector2(p['x'], p['y'])
        S.player.hp = p['hp']
        S.player.stamina = p['stamina']
        S.player.de = p['de']
        S.player.tonics = p['tonics']
        S.player.weapon = p['weapon']
        S.player.mags = p['mags']
        S.player.res = p['res']
        S.player.unlocked = p['unlocked']
        S.player.dmg_mult = p.get('dmg_mult', 1.0)
        S.horse.pos = Vector2(d['horse'])
        S.game.update(d['game'])
        S.game['queue'] = []
        S.game['train'] = None
        S.game['trainWarn'] = 0
        S.game['hintT'] = 6
        S.barrels.clear()
        for x, y, hp in d['barrels']:
            S.barrels.append({'x': x, 'y': y, 'hp': hp, 'fuse': -1})
        for k, x, y, hp in d['enemies']:
            if k in ETYPES:
                S.enemies.append(Enemy(k, (x, y), hp))
        if d.get('boss'):
            bx, by, bhp, ph = d['boss']
            S.boss = Enemy('boss', (bx, by), bhp)
            S.boss.phase = ph
            S.enemies.append(S.boss)
        S.cam['x'], S.cam['y'] = S.player.pos.x, S.player.pos.y
        S.lasso = None
        S.state = 'play'
        S.held.clear()
        S.mouse_down = False
        import combat
        st = S.wmap['stages'][S.game['stage']]
        combat.show_banner(*(st[:2] if S.CJK else st[2:]))
        combat.add_notif(S.T('读取存档：' + S.wmap['name'], 'Loaded: ' + S.wmap['en']))
        return True
    except Exception:
        delete_save()
        return False