import pygame, math, random
from pygame.math import Vector2
from data import *
import state as S
from entities import Enemy
from gfx import glow_sprite
import world


def add_notif(s, warn=False):
    S.notifs.append({'s': s, 't': 4.2, 'warn': warn})
    if len(S.notifs) > 5:
        S.notifs.pop(0)


def show_banner(title, sub):
    S.banner = {'title': title, 'sub': sub, 't': 3.0}


def toggle_audio():
    S.audio_on = not S.audio_on
    if S.AU and S.AU.ok:
        pygame.mixer.stop()
        if S.audio_on:
            S.AU.start_wind()
    add_notif(S.T('音效：开', 'Audio: ON') if S.audio_on else S.T('音效：关', 'Audio: OFF'))


def burst(x, y, n, kind, color, sp=120, life=0.5, size=3):
    for _ in range(n):
        a = random.uniform(0, math.tau)
        v = random.uniform(sp * 0.3, sp)
        S.parts.append({'x': x, 'y': y, 'vx': math.cos(a) * v, 'vy': math.sin(a) * v, 't': life * random.uniform(0.6, 1.2), 'life': life, 'size': size * random.uniform(0.6, 1.4), 'color': color, 'kind': kind, 'g': 0, 'rot': random.uniform(0, 6), 'vr': random.uniform(-8, 8)})
    if len(S.parts) > 620:
        del S.parts[:len(S.parts) - 620]


def floater(x, y, s, color=CREAM, size=14):
    S.floaters.append({'x': x, 'y': y, 's': s, 'c': color, 't': 1.0, 'size': size})
    if len(S.floaters) > 40:
        S.floaters.pop(0)


def stamp_blood(x, y, big=False):
    for _ in range(5 if big else 3):
        dx, dy = random.uniform(-14, 14), random.uniform(-10, 10)
        r = random.randint(3, 8 if big else 5)
        pygame.draw.circle(S.decals, (120, 24, 16, 150), (int(x + dx), int(y + dy)), r)


def stamp_corpse(e):
    x, y = int(e.pos.x), int(e.pos.y)
    pygame.draw.ellipse(S.decals, (*e.c['coat'], 200), (x - 16, y - 9, 32, 18))
    pygame.draw.circle(S.decals, (*e.c['hat'], 220), (x + random.randint(-22, 22), y + random.randint(-16, 16)), 7)
    stamp_blood(x, y, True)


def stamp_tied(e):
    x, y = int(e.pos.x), int(e.pos.y)
    pygame.draw.ellipse(S.decals, (*e.c['coat'], 210), (x - 15, y - 8, 30, 16))
    for i in (-6, 0, 6):
        pygame.draw.line(S.decals, (*ROPE, 220), (x + i, y - 9), (x + i, y + 9), 2)
    pygame.draw.circle(S.decals, (*e.c['hat'], 220), (x + 20, y + 10), 6)


def damage_player(dmg, killer):
    if S.state != 'play':
        return
    S.player.hp -= dmg
    S.player.flash = 0.12
    S.dmg_flash = min(1, S.dmg_flash + 0.6)
    S.cam['trauma'] = min(1, S.cam['trauma'] + 0.3)
    burst(S.player.pos.x, S.player.pos.y, 6, 'blood', (150, 30, 20), 100, 0.4, 3)
    if S.AU:
        S.AU.play('hurt', 0.7)
    if S.player.hp <= 0:
        die(killer)


def die(killer):
    if S.state != 'play':
        return
    S.state = 'dead'
    S.player.de_on = False
    S.lasso = None
    S.game['killer'] = killer
    S.game['end_delay'] = 0.9
    burst(S.player.pos.x, S.player.pos.y, 24, 'blood', (150, 30, 20), 200, 0.8, 4)
    stamp_blood(S.player.pos.x, S.player.pos.y, True)
    S.cam['trauma'] = 1
    world.delete_save()
    if S.AU:
        S.AU.play('death')


def win():
    if S.state != 'play':
        return
    S.state = 'win'
    S.player.de_on = False
    S.lasso = None
    S.game['end_delay'] = 1.0
    ex, ey = S.wmap['escape']
    for _ in range(40):
        burst(ex, ey, 1, 'cash', GOLD2, 220, 1.2, 4)
    S.cam['trauma'] = 0.4
    world.delete_save()
    if S.AU:
        S.AU.play('win')


def damage_enemy(e, dmg, src):
    if e.dead:
        return
    crit = random.random() < 0.12
    if crit:
        dmg *= 1.8
    if e.c.get('boss'):
        dmg *= 0.82
    e.hp -= dmg
    e.flash = 0.1
    d = e.pos - src
    if d.length_squared() > 0:
        e.knock += d.normalize() * (24 if e.c.get('boss') else 90)
    burst(e.pos.x, e.pos.y, 5, 'blood', (150, 30, 20), 110, 0.4, 3)
    stamp_blood(e.pos.x, e.pos.y)
    floater(e.pos.x, e.pos.y - 20, str(int(dmg)), GOLD2 if crit else CREAM, 16 if crit else 13)
    S.game['hits'] += 1
    if S.AU:
        S.AU.play('hit', 0.5)
    if e.hp <= 0:
        kill_enemy(e)


def kill_enemy(e):
    if e.dead:
        return
    e.dead = True
    S.game['kills'] += 1
    S.player.de = min(100, S.player.de + 12)
    if S.lasso and S.lasso.get('target') is e:
        S.lasso = None
    stamp_corpse(e)
    burst(e.pos.x, e.pos.y, 12, 'blood', (150, 30, 20), 180, 0.6, 4)
    S.parts.append({'x': e.pos.x, 'y': e.pos.y, 'vx': random.uniform(-60, 60), 'vy': random.uniform(-120, -60), 't': 0.9, 'life': 0.9, 'size': 7, 'color': e.c['hat'], 'kind': 'hat', 'g': 200, 'rot': 0, 'vr': random.uniform(-10, 10)})
    a, b = e.c['cash']
    S.pickups.append({'pos': e.pos + Vector2(random.uniform(-8, 8), random.uniform(-8, 8)), 'kind': 'cash', 'val': random.randint(a, b), 'seed': random.uniform(0, 6)})
    if e.c.get('boss'):
        S.boss = None
        S.game['boss_done'] = True
        S.game['slowmo'] = 0.9
        S.game['money'] += 400
        S.player.dmg_mult += 0.2
        S.player.tonics = min(4, S.player.tonics + 2)
        S.player.de = 100
        S.cam['trauma'] = 1
        burst(e.pos.x, e.pos.y, 30, 'fire', (255, 170, 60), 260, 0.8, 6)
        show_banner(S.T('赏金王已倒下', 'THE KING IS DOWN'), S.T('传说左轮：伤害 +20% · 赏金 +$400', 'Legendary revolver: +20% damage · +$400'))
        add_notif(S.T('伤害永久 +20%，补剂 +2', 'Permanent +20% damage, +2 tonics'))
        if S.AU:
            S.AU.play('boom')
            S.AU.play('unlock')
        world.save_game()
    else:
        r = random.random()
        if r < 0.12:
            S.pickups.append({'pos': e.pos + Vector2(14, 0), 'kind': 'tonic', 'val': 1, 'seed': random.uniform(0, 6)})
        elif r < 0.42:
            S.pickups.append({'pos': e.pos + Vector2(-14, 0), 'kind': 'ammo', 'val': 1, 'seed': random.uniform(0, 6)})
        elif r < 0.57:
            S.pickups.append({'pos': e.pos + Vector2(0, 14), 'kind': 'de', 'val': 40, 'seed': random.uniform(0, 6)})
    if e.c.get('law'):
        S.game['bounty'] += 40
        S.game['wanted'] = min(5, S.game['wanted'] + 0.2)
        S.game['heat'] = 0
    S.cross_pulse = 0.15
    if S.AU:
        S.AU.play('kill', 0.6)


def hogtie(e):
    if e.dead:
        return
    e.dead = True
    S.lasso = None
    S.game['captures'] += 1
    S.game['kills'] += 1
    cash = e.c['cash'][1] * 2 + 20
    S.game['money'] += cash
    S.player.de = min(100, S.player.de + 22)
    stamp_tied(e)
    burst(e.pos.x, e.pos.y, 8, 'dust', (190, 155, 105), 110, 0.6, 4)
    floater(e.pos.x, e.pos.y - 24, S.T('捆缚 +$%d' % cash, 'HOGTIED +$%d' % cash), ROPE, 17)
    if e.c.get('law'):
        S.game['bounty'] += 25
        S.game['heat'] = 0
    if S.AU:
        S.AU.play('hogtie')


def explode_barrel(b):
    if b in S.barrels:
        S.barrels.remove(b)
    pygame.draw.circle(S.decals, (26, 16, 10, 180), (int(b['x']), int(b['y'])), 52)
    burst(b['x'], b['y'], 34, 'fire', (255, 150, 40), 340, 0.7, 7)
    burst(b['x'], b['y'], 18, 'smoke', (70, 60, 50), 120, 1.4, 10)
    burst(b['x'], b['y'], 14, 'spark', (255, 220, 120), 420, 0.5, 3)
    S.parts.append({'x': b['x'], 'y': b['y'], 'vx': 0, 'vy': 0, 't': 0.45, 'life': 0.45, 'size': 12, 'color': (255, 200, 90), 'kind': 'ring', 'g': 0, 'rot': 0, 'vr': 0})
    S.parts.append({'x': b['x'], 'y': b['y'], 'vx': 0, 'vy': 0, 't': 0.3, 'life': 0.3, 'size': 12, 'color': (255, 255, 220), 'kind': 'ring', 'g': 0, 'rot': 0, 'vr': 0})
    S.cam['trauma'] = min(1, S.cam['trauma'] + 0.7)
    if S.AU:
        S.AU.play('boom')
        S.AU.play('snap', 0.5)
    for e in S.enemies[:]:
        d = (e.pos - Vector2(b['x'], b['y'])).length()
        if d < 150:
            damage_enemy(e, 150 * (1 - d / 170), Vector2(b['x'], b['y']))
            if not e.dead:
                e.stun = max(e.stun, 0.6)
                dd = e.pos - Vector2(b['x'], b['y'])
                if dd.length_squared() > 0:
                    e.knock += dd.normalize() * 320
    d = (S.player.pos - Vector2(b['x'], b['y'])).length()
    if d < 120:
        damage_player(70 * (1 - d / 150), S.T('炸药桶', 'a powder keg'))
    for ob in S.barrels[:]:
        if (Vector2(ob['x'], ob['y']) - Vector2(b['x'], b['y'])).length() < 130 and ob['fuse'] < 0:
            ob['fuse'] = 0.14


def spawn_enemy(kind, pos):
    p = Vector2(pos) + Vector2(random.uniform(-50, 50), random.uniform(-50, 50))
    p.x = S.clamp(p.x, 40, WW - 40)
    p.y = S.clamp(p.y, 40, WH - 40)
    for r in S.solids:
        if r.inflate(40, 40).collidepoint(p.x, p.y):
            return None
    e = Enemy(kind, p)
    S.enemies.append(e)
    return e


def spawn_boss():
    pts = [p for p in S.wmap['spawns'] if 420 < (Vector2(p) - S.player.pos).length() < 1100]
    pos = random.choice(pts) if pts else (S.player.pos.x + 500, S.player.pos.y)
    S.boss = Enemy('boss', pos)
    S.boss.maxhp = ETYPES['boss']['hp'] * DIFFS[S.diff]['hp'] * (1 + 0.25 * S.wmap.get('tier', 0))
    S.boss.hp = S.boss.maxhp
    S.enemies.append(S.boss)
    show_banner(S.T(S.wmap['boss_name'] + ' 来了', S.wmap['boss_en'] + ' ARRIVES'), S.T('甩套索对他无效 —— 用枪说话', 'Ropes do not work on him. Use lead.'))
    add_notif(S.T('赏金王出现！小心炸药与冲锋', 'Bounty King! Watch for dynamite and charges'), True)
    S.cam['trauma'] = 0.6
    if S.AU:
        S.AU.play('bossin')


def throw_dynamite(e):
    lead = S.player.vel * 0.35 if not S.player.mounted else S.horse.vel * 0.35
    tgt = S.player.pos + lead
    S.bombs.append({'from': e.pos.copy(), 'pos': e.pos.copy(), 'to': tgt, 't': 0, 'fly': 0.75, 'fuse': 1.05, 'landed': False})
    if S.AU:
        S.AU.play('fuse', 0.5)


def update_bombs(wdt):
    for b in S.bombs:
        if not b['landed']:
            b['t'] += wdt
            k = S.clamp(b['t'] / b['fly'], 0, 1)
            b['pos'] = b['from'].lerp(b['to'], k)
            if k >= 1:
                b['landed'] = True
        else:
            b['fuse'] -= wdt
            if b['fuse'] <= 0:
                b['dead'] = True
                burst(b['pos'].x, b['pos'].y, 22, 'fire', (255, 160, 50), 280, 0.6, 6)
                burst(b['pos'].x, b['pos'].y, 10, 'smoke', (70, 62, 54), 100, 1.2, 8)
                S.parts.append({'x': b['pos'].x, 'y': b['pos'].y, 'vx': 0, 'vy': 0, 't': 0.35, 'life': 0.35, 'size': 10, 'color': (255, 190, 80), 'kind': 'ring', 'g': 0, 'rot': 0, 'vr': 0})
                pygame.draw.circle(S.decals, (28, 18, 12, 150), (int(b['pos'].x), int(b['pos'].y)), 30)
                S.cam['trauma'] = min(1, S.cam['trauma'] + 0.45)
                if S.AU:
                    S.AU.play('boom')
                d = (S.player.pos - b['pos']).length()
                if d < 130:
                    damage_player(48 * (1 - d / 130), S.T('炸药', 'dynamite'))
                for e in S.enemies[:]:
                    dd = (e.pos - b['pos']).length()
                    if dd < 130 and not e.c.get('boss'):
                        damage_enemy(e, 70 * (1 - dd / 130), b['pos'])
    S.bombs[:] = [b for b in S.bombs if not b.get('dead')]


def pick_kind():
    s = int(S.game['wanted'])
    s = min(5, s + S.wmap.get('tier', 0))
    if s <= 0:
        return random.choice(['bandit', 'bandit', 'outlaw'])
    if s == 1:
        return random.choice(['bandit', 'outlaw', 'outlaw', 'deputy'])
    if s == 2:
        return random.choice(['outlaw', 'deputy', 'deputy', 'marshal'])
    if s == 3:
        return random.choice(['deputy', 'deputy', 'marshal', 'hunter', 'bruiser'])
    if s == 4:
        return random.choice(['deputy', 'marshal', 'hunter', 'hunter', 'bruiser', 'sharpshooter'])
    return random.choice(['marshal', 'hunter', 'hunter', 'bruiser', 'sharpshooter'])


def queue_spawn(kind, pos, delay):
    S.game['queue'].append([kind, pos[0], pos[1], delay])


def response_wave(stage):
    if stage == 0:
        kinds = ['deputy', 'outlaw']
        org = (1650, 660)
    elif stage == 1:
        kinds = ['bandit', 'bandit', 'outlaw']
        org = (2150, 1000)
    else:
        kinds = ['deputy', 'marshal']
        org = (1360, 700)
    add_notif(S.T('援兵正在赶来！', 'Reinforcements incoming!'), True)
    for i, k in enumerate(kinds):
        queue_spawn(k, org, 1.2 + i * 1.6)


def complete_rob(z):
    S.game['money'] += z['amt']
    S.game['bounty'] += z['bounty']
    S.game['wanted'] = min(5, S.game['wanted'] + 1.5)
    S.game['heat'] = 0
    S.game['rob'] = 0
    S.game['stage'] += 1
    floater(S.player.pos.x, S.player.pos.y - 30, '+$%d' % z['amt'], GOLD2, 22)
    burst(S.player.pos.x, S.player.pos.y, 24, 'cash', GOLD2, 200, 0.9, 4)
    S.cam['trauma'] = min(1, S.cam['trauma'] + 0.2)
    if S.AU:
        S.AU.play('cash')
    response_wave(S.game['stage'] - 1)
    unlocks = S.wmap.get('unlocks', (1, 2))
    if S.game['stage'] in (1, 2):
        wi = unlocks[S.game['stage'] - 1]
        if 0 <= wi < len(WEAPONS):
            w = WEAPONS[wi]
            fresh = not S.player.unlocked[wi]
            S.player.unlocked[wi] = True
            S.player.res[wi] += w.get('unlock_ammo', 12) if fresh else w.get('ammo_pick', 6) * 2
            S.player.weapon = wi
            S.player.mags[wi] = w['mag']
            if fresh:
                add_notif(S.T('获得：%s（按 %d 切换）' % (w['name'], wi + 1), 'UNLOCKED: %s (key %d)' % (w['en'], wi + 1)))
                if S.AU:
                    S.AU.play('unlock')
    if S.game['stage'] == 3:
        S.game['wanted'] = 4
        S.game['bossT'] = 10
        add_notif(S.T('全镇通缉！逃往' + S.wmap['escape_name'] + '！', 'WANTED! Run for ' + S.wmap['escape_en'] + '!'), True)
    st = S.wmap['stages'][S.game['stage']]
    show_banner(*(st[:2] if S.CJK else st[2:]))
    world.save_game()


def start_reload():
    w = WEAPONS[S.player.weapon]
    if S.player.reload_t <= 0 and S.player.mags[S.player.weapon] < w['mag'] and S.player.res[S.player.weapon] != 0:
        S.player.reload_t = w['reload']
        if S.AU:
            S.AU.play('reload', 0.6)


def finish_reload():
    w = WEAPONS[S.player.weapon]
    need = w['mag'] - S.player.mags[S.player.weapon]
    if S.player.res[S.player.weapon] == -1:
        S.player.mags[S.player.weapon] = w['mag']
    else:
        take = min(need, S.player.res[S.player.weapon])
        S.player.mags[S.player.weapon] += take
        S.player.res[S.player.weapon] -= take


def fire():
    w = WEAPONS[S.player.weapon]
    spread = w['spread'] + S.player.bloom * 0.05 + (0.05 if S.player.mounted else 0)
    for _ in range(w['pellets']):
        a = S.player.aim + random.uniform(-spread, spread)
        S.bullets.append({'pos': S.player.pos + Vector2(math.cos(a), math.sin(a)) * 20, 'vel': Vector2(math.cos(a), math.sin(a)) * w['speed'],
                          'life': w['life'], 'dmg': w['dmg'] * S.player.dmg_mult, 'from': 'p', 'color': (255, 220, 130), 'homing': S.player.de_on})
    S.player.mags[S.player.weapon] -= 1
    S.player.cool = w['fire']
    S.player.bloom = min(1, S.player.bloom + 0.25)
    S.game['shots'] += w['pellets']
    mx, my = S.player.pos.x + math.cos(S.player.aim) * 24, S.player.pos.y + math.sin(S.player.aim) * 24
    S.parts.append({'x': mx, 'y': my, 'vx': 0, 'vy': 0, 't': 0.06, 'life': 0.06, 'size': 16, 'color': (255, 210, 110), 'kind': 'flash', 'g': 0, 'rot': 0, 'vr': 0})
    S.parts.append({'x': S.player.pos.x, 'y': S.player.pos.y, 'vx': math.cos(S.player.aim + 1.8) * 80, 'vy': math.sin(S.player.aim + 1.8) * 80 - 40, 't': 0.5, 'life': 0.5, 'size': 2, 'color': GOLD, 'kind': 'shell', 'g': 260, 'rot': 0, 'vr': 12})
    S.cam['trauma'] = min(1, S.cam['trauma'] + w.get('shake', 0.06))
    if S.AU:
        S.AU.play(w.get('sfx', 'revolver'), 0.8)


def switch_weapon(i):
    if i == S.player.weapon:
        return
    if not S.player.unlocked[i]:
        add_notif(S.T('尚未解锁', 'Not unlocked yet'))
        return
    if S.player.mounted and i != 0:
        add_notif(S.T('马上只能使用左轮', 'Revolver only on horseback'))
        return
    S.player.weapon = i
    S.player.reload_t = 0
    S.player.cool = 0.15
    if S.AU:
        S.AU.play('ui')


def cycle_weapon(d):
    n = len(WEAPONS)
    for k in range(1, n + 1):
        i = (S.player.weapon + d * k) % n
        if S.player.unlocked[i]:
            switch_weapon(i)
            return


def toggle_de():
    if S.player.de_on:
        S.player.de_on = False
        if S.AU:
            S.AU.play('deout')
    elif S.player.de > 12:
        S.player.de_on = True
        if S.AU:
            S.AU.play('dein')


def use_tonic():
    if S.player.tonics > 0 and S.player.hp < 100:
        S.player.tonics -= 1
        S.player.hp = min(100, S.player.hp + 45)
        burst(S.player.pos.x, S.player.pos.y, 10, 'spark', GREEN, 90, 0.6, 3)
        floater(S.player.pos.x, S.player.pos.y - 24, '+45', GREEN, 16)
        if S.AU:
            S.AU.play('tonic')


def mount():
    S.player.mounted = True
    S.horse.mode = 'ridden'
    if S.player.weapon != 0:
        S.player.weapon = 0
        S.player.reload_t = 0
        add_notif(S.T('马上只能使用左轮，可甩套索', 'Revolver only, but you can lasso'))
    if S.AU:
        S.AU.play('hoof', 0.8)


def dismount():
    S.player.mounted = False
    S.horse.mode = 'idle'
    S.horse.vel *= 0.2
    if S.lasso and S.lasso['state'] == 'hold':
        S.lasso = None
    off = Vector2(math.cos(S.horse.facing + math.pi / 2), math.sin(S.horse.facing + math.pi / 2)) * 42
    S.player.pos = S.horse.pos + off
    import sim
    sim.collide_move(S.player, 0, 0)


def throw_lasso():
    if S.lasso or S.player.lasso_cool > 0:
        return
    rng_ = 320 if S.player.mounted else 210
    sp = 900
    a = S.player.aim
    origin = S.horse.pos if S.player.mounted else S.player.pos
    S.lasso = {'state': 'fly', 'pos': origin + Vector2(math.cos(a), math.sin(a)) * 24,
               'vel': Vector2(math.cos(a), math.sin(a)) * sp, 'life': rng_ / sp, 'target': None, 'drag': 0, 'hold': 0}
    S.player.lasso_cool = 1.1
    if S.AU:
        S.AU.play('lasso', 0.7)


def update_lasso(wdt):
    if not S.lasso:
        return
    anchor = S.horse.pos if S.player.mounted else S.player.pos
    if S.lasso['state'] == 'fly':
        S.lasso['pos'] += S.lasso['vel'] * wdt
        S.lasso['life'] -= wdt
        for r in S.brects:
            if r.collidepoint(S.lasso['pos'].x, S.lasso['pos'].y):
                S.lasso = None
                return
        for e in S.enemies:
            if e.dead:
                continue
            if (e.pos - S.lasso['pos']).length() < e.r + 10:
                if e.c.get('boss'):
                    add_notif(S.T('他挣断了套索！', 'He snapped the rope!'), True)
                    e.stun = 0.3
                    if S.AU:
                        S.AU.play('snap')
                    S.lasso = None
                    return
                S.lasso['state'] = 'hold'
                S.lasso['target'] = e
                e.stun = 0
                if S.AU:
                    S.AU.play('snap', 0.6)
                if not S.player.mounted:
                    e.stun = 1.6
                return
        if S.lasso['life'] <= 0 or (S.lasso['pos'] - anchor).length() > 400:
            S.lasso = None
        return
    e = S.lasso['target']
    if e is None or e.dead:
        S.lasso = None
        return
    d = e.pos - anchor
    if d.length() > 400:
        add_notif(S.T('套索断了', 'The rope snapped'))
        e.stun = 0.6
        if S.AU:
            S.AU.play('snap')
        S.lasso = None
        return
    if S.player.mounted:
        back = Vector2(math.cos(S.horse.facing + math.pi), math.sin(S.horse.facing + math.pi))
        want = anchor + back * 52
        e.pos = e.pos.lerp(want, S.clamp(7 * wdt, 0, 1))
        e.hp -= 16 * wdt
        if S.player.speed > 70:
            S.lasso['drag'] += wdt
            if random.random() < 0.4:
                burst(e.pos.x, e.pos.y, 1, 'dust', (185, 150, 100), 60, 0.5, 4)
        if S.lasso['drag'] >= 2.0 or e.hp <= 0:
            hogtie(e)
    else:
        want = anchor + (Vector2(math.cos(S.player.aim), math.sin(S.player.aim)) * 52)
        e.pos = e.pos.lerp(want, S.clamp(6 * wdt, 0, 1))
        e.stun = 1.2
        S.lasso['hold'] += wdt
        if S.lasso['hold'] > 2.2:
            S.lasso = None