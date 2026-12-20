import pygame, math, random
from pygame.math import Vector2
from data import *
import state as S
import combat
import world


def in_water(pos):
    wy = S.wmap['water']
    if not wy or pos.y < wy:
        return False
    for p in S.wmap['piers']:
        if p[0] < pos.x < p[0] + p[2] and p[1] < pos.y < p[1] + p[3]:
            return False
    return True


def collide_move(ent, dx, dy):
    ent.pos.x += dx
    for s in S.solids:
        if ent.pos.x + ent.r > s.left and ent.pos.x - ent.r < s.right and ent.pos.y + ent.r > s.top and ent.pos.y - ent.r < s.bottom:
            ent.pos.x = s.left - ent.r if dx > 0 else s.right + ent.r
    ent.pos.y += dy
    for s in S.solids:
        if ent.pos.x + ent.r > s.left and ent.pos.x - ent.r < s.right and ent.pos.y + ent.r > s.top and ent.pos.y - ent.r < s.bottom:
            ent.pos.y = s.top - ent.r if dy > 0 else s.bottom + ent.r
    ent.pos.x = S.clamp(ent.pos.x, ent.r, WW - ent.r)
    ent.pos.y = S.clamp(ent.pos.y, ent.r, WH - ent.r)


def los(a, b):
    d = (b - a).length()
    n = max(1, int(d / 22))
    for i in range(1, n):
        p = a.lerp(b, i / n)
        for r in S.brects:
            if r.collidepoint(p.x, p.y):
                return False
    return True


def active_zone():
    if S.game['stage'] < 3:
        return S.wmap['zones'][S.game['stage']]
    return None


def mouse_world():
    return Vector2(S.mouse.x - S.W / 2 + S.cam['x'], S.mouse.y - S.H / 2 + S.cam['y'])


def down(keys, k):
    """按键是否按住：硬件轮询 + 事件记录，两者取并集。"""
    try:
        if keys[k]:
            return True
    except (IndexError, TypeError):
        pass
    return k in S.held


def update_player(pdt, dt, keys):
    mv = Vector2()
    if down(keys, pygame.K_w) or down(keys, pygame.K_UP):
        mv.y -= 1
    if down(keys, pygame.K_s) or down(keys, pygame.K_DOWN):
        mv.y += 1
    if down(keys, pygame.K_a) or down(keys, pygame.K_LEFT):
        mv.x -= 1
    if down(keys, pygame.K_d) or down(keys, pygame.K_RIGHT):
        mv.x += 1
    if mv.length_squared() > 0:
        mv = mv.normalize()
    sprint = (down(keys, pygame.K_LSHIFT) or down(keys, pygame.K_RSHIFT)) and S.player.stamina > 0 and mv.length_squared() > 0
    wade = 0.45 if in_water(S.player.pos) else 1.0
    if not S.player.mounted:
        sp = (330 if sprint else 225) * wade
        S.player.vel = mv * sp
        collide_move(S.player, S.player.vel.x * pdt, S.player.vel.y * pdt)
        S.player.speed = S.player.vel.length()
        S.player.walk += S.player.speed * pdt * 0.05
    else:
        sp = (560 if sprint else 430) * (0.62 if wade < 1 else 1.0)
        target = mv * sp
        S.horse.vel = S.horse.vel.lerp(target, S.clamp(6 * pdt, 0, 1))
        if S.horse.vel.length() > 20:
            S.horse.facing = S.ang_lerp(S.horse.facing, math.atan2(S.horse.vel.y, S.horse.vel.x), S.clamp(8 * pdt, 0, 1))
        collide_move(S.horse, S.horse.vel.x * pdt, S.horse.vel.y * pdt)
        S.player.pos = S.horse.pos.copy()
        S.player.vel = S.horse.vel
        S.player.speed = S.horse.vel.length()
        S.horse.gallop += S.player.speed * pdt * 0.04
        for e in S.enemies:
            if not e.dead and e.trample <= 0 and S.player.speed > 200 and (e.pos - S.horse.pos).length() < S.horse.r + e.r + 4:
                e.trample = 0.6
                if S.horse.vel.length() > 0:
                    e.knock += S.horse.vel.normalize() * (80 if e.c.get('boss') else 350)
                combat.damage_enemy(e, 55, S.horse.pos - S.horse.vel)
                combat.burst(e.pos.x, e.pos.y, 8, 'dust', (180, 140, 90), 140, 0.5, 5)
    if sprint:
        S.player.stamina = max(0, S.player.stamina - (30 if S.player.mounted else 26) * dt)
    else:
        S.player.stamina = min(100, S.player.stamina + 20 * dt)
    mw = mouse_world()
    S.player.aim = math.atan2(mw.y - S.player.pos.y, mw.x - S.player.pos.x)
    S.player.cool -= pdt
    S.player.lasso_cool -= dt
    S.player.bloom = max(0, S.player.bloom - 1.6 * pdt)
    S.player.flash -= dt
    S.player.whistle -= dt
    if S.player.reload_t > 0:
        S.player.reload_t -= pdt
        if S.player.reload_t <= 0:
            combat.finish_reload()
    if S.mouse_down and S.player.cool <= 0 and S.player.reload_t <= 0:
        if S.player.mags[S.player.weapon] > 0:
            combat.fire()
        elif S.player.res[S.player.weapon] != 0:
            combat.start_reload()
        else:
            S.player.cool = 0.3
            if S.AU:
                S.AU.play('dry')
    if S.lasso_req or pygame.K_f in S.pressed:
        combat.throw_lasso()
    S.lasso_req = False
    if pygame.K_SPACE in S.pressed:
        combat.toggle_de()
    if pygame.K_q in S.pressed:
        combat.use_tonic()
    if pygame.K_r in S.pressed:
        combat.start_reload()
    for i in range(len(WEAPONS)):
        if pygame.K_1 + i in S.pressed:
            combat.switch_weapon(i)
    if S.player.de_on:
        S.player.de -= 20 * DIFFS[S.diff]['de'] * dt
        if S.player.de <= 0:
            S.player.de = 0
            S.player.de_on = False
            if S.AU:
                S.AU.play('deout')
    S.prompt_text = ''
    z = active_zone()
    if z and (S.player.pos - Vector2(z['x'], z['y'])).length() < z['r']:
        if S.player.mounted:
            S.prompt_text = S.T('下马后才能抢劫', 'Dismount to rob')
            S.game['rob'] = max(0, S.game['rob'] - dt * 2)
        else:
            S.prompt_text = S.T('按住 E 抢劫%s（$%d）' % (z['name'], z['amt']), 'Hold E to rob %s ($%d)' % (z['en'], z['amt']))
            if down(keys, pygame.K_e) and S.player.speed < 40:
                S.game['rob'] += dt / z['dur']
                S.game['tickT'] -= dt
                if S.game['tickT'] <= 0:
                    S.game['tickT'] = 0.25
                    if S.AU:
                        S.AU.play('tick', 0.5)
                if S.game['rob'] >= 1:
                    combat.complete_rob(z)
            else:
                S.game['rob'] = max(0, S.game['rob'] - dt * 1.5)
    else:
        S.game['rob'] = max(0, S.game['rob'] - dt * 2)
        if pygame.K_e in S.pressed:
            if S.player.mounted:
                combat.dismount()
            elif (S.player.pos - S.horse.pos).length() < 85:
                combat.mount()
            elif S.player.whistle <= 0:
                S.player.whistle = 1.0
                S.horse.mode = 'come'
                if S.AU:
                    S.AU.play('whistle')
                combat.add_notif(S.T('你吹了声口哨，马正在赶来', 'You whistle. Horse incoming.'))
        elif not S.player.mounted and (S.player.pos - S.horse.pos).length() < 85:
            S.prompt_text = S.T('按 E 上马', 'Press E to mount')
        elif S.player.mounted:
            S.prompt_text = S.T('按 E 下马 · 右键/F 甩套索', 'E dismount · RMB/F lasso')
    if S.player.speed > 100:
        S.player.dust -= dt
        if S.player.dust <= 0:
            S.player.dust = 0.1 if S.player.mounted else 0.16
            col = (150, 160, 175) if S.wmap['night'] else (185, 145, 95)
            combat.burst(S.player.pos.x, S.player.pos.y + 8, 2 if S.player.mounted else 1, 'dust', col, 50, 0.6, 5 if S.player.mounted else 3)


def update_horse(wdt):
    if S.player.mounted:
        return
    if S.horse.mode == 'come':
        d = S.player.pos - S.horse.pos
        if d.length() < 70:
            S.horse.mode = 'idle'
            S.horse.vel *= 0.2
        else:
            target = d.normalize() * 380
            S.horse.vel = S.horse.vel.lerp(target, S.clamp(5 * wdt, 0, 1))
            if S.horse.vel.length() > 1:
                S.horse.facing = S.ang_lerp(S.horse.facing, math.atan2(S.horse.vel.y, S.horse.vel.x), S.clamp(8 * wdt, 0, 1))
            collide_move(S.horse, S.horse.vel.x * wdt, S.horse.vel.y * wdt)
            S.horse.gallop += S.horse.vel.length() * wdt * 0.04
    else:
        S.horse.vel *= max(0, 1 - 4 * wdt)


def boss_ai(e, wdt, to, dist, dirn):
    ph = 1 if e.hp > e.maxhp * 0.55 else 2
    if ph != e.phase:
        e.phase = ph
        if ph == 2:
            combat.show_banner(S.T('他撕开了外套', 'HE SHEDS THE COAT'), S.T('第二阶段 · 炸药与冲锋', 'PHASE II · DYNAMITE & CHARGES'))
            S.cam['trauma'] = 0.7
            if S.AU:
                S.AU.play('bossin', 0.7)
            if not e.summoned:
                e.summoned = True
                for k in ['deputy', 'hunter']:
                    combat.spawn_enemy(k, (e.pos.x + random.uniform(-90, 90), e.pos.y + random.uniform(-90, 90)))
    sp = e.c['sp'] * (1.3 if e.phase == 2 else 1.0)
    mv = Vector2()
    if e.charge_t > 0:
        e.charge_t -= wdt
        mv = e.charge_dir * 400
        if dist < e.r + S.player.r + 10:
            combat.damage_player(26 * DIFFS[S.diff]['dmg'], S.T(S.wmap['boss_name'], S.wmap['boss_en']))
            e.charge_t = 0
            e.cool = 1.2
        if random.random() < 0.5:
            combat.burst(e.pos.x, e.pos.y, 1, 'dust', (170, 140, 100), 60, 0.4, 4)
    elif e.wind > 0:
        e.wind -= wdt
        if e.wind <= 0:
            if los(e.pos, S.player.pos):
                base = math.atan2(to.y, to.x)
                for _ in range(e.c['pellets'] + (2 if e.phase == 2 else 0)):
                    a = base + random.uniform(-e.c['spread'], e.c['spread'])
                    S.bullets.append({'pos': e.pos + Vector2(math.cos(a), math.sin(a)) * 24, 'vel': Vector2(math.cos(a), math.sin(a)) * e.c['bsp'],
                                      'life': 1.4, 'dmg': e.c['dmg'] * DIFFS[S.diff]['dmg'], 'from': 'e', 'color': (255, 110, 60), 'homing': False})
                if S.AU:
                    S.AU.play('shotgun', 0.5)
            e.cool = e.c['fire'] * (0.75 if e.phase == 2 else 1.0)
    else:
        see = los(e.pos, S.player.pos)
        if not see or dist > 300:
            mv = dirn * sp
        elif dist < 170:
            mv = -dirn * sp * 0.7
        else:
            mv = Vector2(-dirn.y, dirn.x) * e.orbit * sp * 0.8
        if see and dist < 340 and e.cool <= 0:
            e.wind = e.c['wind']
        e.chargeT -= wdt
        if e.chargeT <= 0 and 140 < dist < 460 and see:
            e.chargeT = 6.5 if e.phase == 1 else 4.5
            e.charge_t = 0.6
            e.charge_dir = dirn
            if S.AU:
                S.AU.play('hoof', 0.7)
    if e.phase == 2:
        e.bombT -= wdt
        if e.bombT <= 0 and dist < 560:
            e.bombT = 4.2
            combat.throw_dynamite(e)
    return mv


def update_enemies(wdt):
    for e in S.enemies:
        if e.dead:
            continue
        e.flash -= wdt
        e.cool -= wdt
        e.trample -= wdt
        e.flip -= wdt
        if e.flip <= 0:
            e.flip = random.uniform(1, 2.5)
            e.orbit *= -1
        if e.knock.length_squared() > 1:
            collide_move(e, e.knock.x * wdt, e.knock.y * wdt)
            e.knock *= max(0, 1 - 6 * wdt)
        if S.lasso and S.lasso.get('target') is e:
            continue
        if e.stun > 0:
            e.stun -= wdt
            continue
        to = S.player.pos - e.pos
        dist = to.length()
        dirn = to.normalize() if dist > 0 else Vector2()
        c = e.c
        if c.get('boss'):
            mv = boss_ai(e, wdt, to, dist, dirn)
        elif c.get('melee'):
            mv = Vector2()
            if e.wind > 0:
                e.wind -= wdt
                if e.wind <= 0:
                    if dist < 52:
                        combat.damage_player(c['dmg'] * DIFFS[S.diff]['dmg'], S.T(c['name'], c['en']))
                    e.cool = c['cool']
            else:
                mv = dirn * c['sp']
                if dist < 44 and e.cool <= 0:
                    e.wind = 0.35
        else:
            mv = Vector2()
            if e.wind > 0:
                e.wind -= wdt
                if e.wind <= 0:
                    if los(e.pos, S.player.pos):
                        base = math.atan2(to.y, to.x)
                        sp = c.get('spread', 0.09) + min(0.06, dist / 6000)
                        crowd = 1 + max(0, len(S.enemies) - 3) * 0.15
                        for _ in range(c.get('pellets', 1)):
                            a = base + random.uniform(-sp, sp)
                            S.bullets.append({'pos': e.pos + Vector2(math.cos(a), math.sin(a)) * 18, 'vel': Vector2(math.cos(a), math.sin(a)) * c['bsp'],
                                              'life': 1.4, 'dmg': c['dmg'] * DIFFS[S.diff]['dmg'], 'from': 'e', 'color': (255, 120, 70), 'homing': False})
                        if S.AU:
                            S.AU.play('eshot', 0.5)
                        e.cool = c['fire'] * random.uniform(0.85, 1.2) * crowd
                    else:
                        e.cool = 0.4
            else:
                see = los(e.pos, S.player.pos)
                if see:
                    e.react -= wdt
                if not see or dist > c['range']:
                    mv = dirn * c['sp']
                elif dist < c['range'] * 0.55:
                    mv = -dirn * c['sp'] * 0.8
                else:
                    mv = Vector2(-dirn.y, dirn.x) * e.orbit * c['sp'] * 0.7
                if see and e.react <= 0 and dist < c['range'] * 1.05 and e.cool <= 0:
                    e.wind = c['wind']
        for o in S.enemies:
            if o is not e and not o.dead:
                d = e.pos - o.pos
                dd = d.length()
                if 0 < dd < e.r + o.r:
                    mv += d.normalize() * 80
        if in_water(e.pos):
            mv *= 0.5
        before = e.pos.copy()
        collide_move(e, mv.x * wdt, mv.y * wdt)
        if mv.length_squared() > 100 and (e.pos - before).length() < 1:
            e.stuck += wdt
            if e.stuck > 0.35:
                e.stuck = 0
                e.orbit *= -1
                collide_move(e, -dirn.y * e.orbit * 60 * wdt, dirn.x * e.orbit * 60 * wdt)
        else:
            e.stuck = 0
    S.enemies[:] = [e for e in S.enemies if not e.dead]


def update_bullets(pdt, wdt):
    for b in S.bullets:
        dt = pdt if b['from'] == 'p' else wdt
        if b['homing'] and S.player.de_on:
            best, bd = None, 260
            for e in S.enemies:
                if e.dead:
                    continue
                d = (e.pos - b['pos']).length()
                if d < bd:
                    bd = d
                    best = e
            if best:
                cur = math.atan2(b['vel'].y, b['vel'].x)
                want = math.atan2(best.pos.y - b['pos'].y, best.pos.x - b['pos'].x)
                da = (want - cur + math.pi) % (2 * math.pi) - math.pi
                if abs(da) < 0.4:
                    na = cur + da * S.clamp(5 * dt, 0, 1)
                    sp = b['vel'].length()
                    b['vel'] = Vector2(math.cos(na), math.sin(na)) * sp
        b['pos'] += b['vel'] * dt
        b['life'] -= dt
        if b['life'] <= 0 or not (0 <= b['pos'].x <= WW and 0 <= b['pos'].y <= WH):
            b['life'] = -1
            continue
        hit = False
        for r in S.solids:
            if r.collidepoint(b['pos'].x, b['pos'].y):
                hit = True
                break
        if hit:
            combat.burst(b['pos'].x, b['pos'].y, 3, 'spark', (220, 190, 130), 80, 0.25, 2)
            b['life'] = -1
            continue
        for ob in S.barrels[:]:
            if (Vector2(ob['x'], ob['y']) - b['pos']).length() < 22:
                ob['hp'] -= b['dmg']
                combat.burst(b['pos'].x, b['pos'].y, 3, 'spark', (255, 200, 90), 90, 0.3, 2)
                b['life'] = -1
                if ob['hp'] <= 0:
                    combat.explode_barrel(ob)
                break
        if b['life'] < 0:
            continue
        if b['from'] == 'p':
            for e in S.enemies:
                if not e.dead and (e.pos - b['pos']).length() < e.r + 3:
                    combat.damage_enemy(e, b['dmg'], b['pos'] - b['vel'])
                    b['life'] = -1
                    break
        else:
            if (S.player.pos - b['pos']).length() < S.player.r + 3:
                combat.damage_player(b['dmg'], S.T('枪火', 'gunfire'))
                b['life'] = -1
    S.bullets[:] = [b for b in S.bullets if b['life'] > 0]


def update_pickups(wdt):
    for p in S.pickups:
        d = S.player.pos - p['pos']
        dd = d.length()
        if 0 < dd < 80:
            p['pos'] += d.normalize() * (260 * (1 - dd / 80) + 60) * wdt
        if dd < 26:
            p['dead'] = True
            if p['kind'] == 'cash':
                S.game['money'] += p['val']
                combat.floater(S.player.pos.x, S.player.pos.y - 20, '+$%d' % p['val'], GOLD2)
                if S.AU:
                    S.AU.play('cash', 0.4)
            elif p['kind'] == 'ammo':
                for i in range(1, len(WEAPONS)):
                    S.player.res[i] += WEAPONS[i].get('ammo_pick', 6)
                combat.floater(S.player.pos.x, S.player.pos.y - 20, S.T('弹药', 'AMMO'), STEEL)
                if S.AU:
                    S.AU.play('tick')
            elif p['kind'] == 'tonic':
                S.player.tonics = min(4, S.player.tonics + 1)
                combat.floater(S.player.pos.x, S.player.pos.y - 20, S.T('补剂+1', 'TONIC+1'), GREEN)
                if S.AU:
                    S.AU.play('tick')
            elif p['kind'] == 'de':
                S.player.de = min(100, S.player.de + 40)
                combat.floater(S.player.pos.x, S.player.pos.y - 20, S.T('死眼+40', 'DEAD EYE+40'), DEAD)
                if S.AU:
                    S.AU.play('tick')
    S.pickups[:] = [p for p in S.pickups if not p.get('dead')]


def update_parts(wdt):
    for p in S.parts:
        p['t'] -= wdt
        p['x'] += p['vx'] * wdt
        p['y'] += p['vy'] * wdt
        p['vy'] += p['g'] * wdt
        p['vx'] *= max(0, 1 - 2 * wdt)
        p['rot'] += p['vr'] * wdt
        if p['kind'] == 'smoke':
            p['size'] += 8 * wdt
    S.parts[:] = [p for p in S.parts if p['t'] > 0]
    for f in S.floaters:
        f['t'] -= wdt
        f['y'] -= 40 * wdt
    S.floaters[:] = [f for f in S.floaters if f['t'] > 0]


def update_director(dt):
    S.game['heat'] += dt
    minw = 3 if S.game['stage'] == 3 else 0
    if S.game['heat'] > 14 and S.game['wanted'] > minw:
        S.game['wanted'] = max(minw, S.game['wanted'] - 1)
        S.game['heat'] = 0
    cap = S.clamp(2 + int(S.game['wanted']) + S.game['stage'] // 2, 3, 7)
    for q in S.game['queue'][:]:
        q[3] -= dt
        if q[3] <= 0:
            S.game['queue'].remove(q)
            if len(S.enemies) < cap:
                combat.spawn_enemy(q[0], (q[1], q[2]))
    S.game['spawnT'] -= dt
    if S.game['spawnT'] <= 0:
        S.game['spawnT'] = 8.0 / (1 + S.game['wanted'] * 0.18) / DIFFS[S.diff]['spawn']
        if len(S.enemies) + len(S.game['queue']) < cap:
            pts = [p for p in S.wmap['spawns'] if (Vector2(p) - S.player.pos).length() > 560]
            if pts:
                combat.queue_spawn(combat.pick_kind(), random.choice(pts), 0)
    if S.game['stage'] == 3:
        if not S.game['boss_done'] and S.boss is None:
            S.game['bossT'] -= dt
            if S.game['bossT'] <= 0:
                combat.spawn_boss()
        S.game['escT'] -= dt
        if S.game['escT'] <= 0 and len(S.enemies) + len(S.game['queue']) < cap + 1:
            S.game['escT'] = 20
            pts = [p for p in S.wmap['spawns'] if (Vector2(p) - S.player.pos).length() > 560]
            if pts:
                combat.queue_spawn('hunter', random.choice(pts), 0)


def update_hazard(wdt, dt):
    if S.game['train'] is None:
        if S.game['trainWarn'] > 0:
            S.game['trainWarn'] -= dt
            if S.game['trainWarn'] <= 0:
                d = random.choice([1, -1])
                S.game['train'] = {'x': -700 if d > 0 else WW + 700, 'dir': d}
        else:
            S.game['trainT'] -= dt
            if S.game['trainT'] <= 0:
                S.game['trainWarn'] = 2.2
                S.game['trainT'] = 38 + random.uniform(0, 16)
                if S.AU:
                    S.AU.play('train')
                combat.add_notif(S.T(S.wmap['hazard_name'] + '来袭！离开轨道！', S.wmap['hazard_en'] + '! Clear the tracks!'), True)
    else:
        t = S.game['train']
        t['x'] += t['dir'] * 620 * wdt
        front = t['x']
        rear = t['x'] - t['dir'] * 820
        lo, hi = min(front, rear), max(front, rear)
        if abs(S.player.pos.y - 1720) < 42 and lo < S.player.pos.x < hi:
            combat.die(S.T(S.wmap['hazard_name'], S.wmap['hazard_en']))
        for e in S.enemies:
            if not e.dead and not e.c.get('boss') and abs(e.pos.y - 1720) < 42 and lo < e.pos.x < hi:
                combat.kill_enemy(e)
        if random.random() < 0.5:
            lx = t['x'] - t['dir'] * 40
            S.parts.append({'x': lx, 'y': 1690, 'vx': random.uniform(-20, 20), 'vy': -60, 't': 1.4, 'life': 1.4, 'size': 8, 'color': (80, 72, 64), 'kind': 'smoke', 'g': 0, 'rot': 0, 'vr': 0})
        if (t['dir'] > 0 and rear > WW + 100) or (t['dir'] < 0 and front < -100):
            S.game['train'] = None


def update_ambient(dt):
    S.mill_a += dt * (0.5 if S.wmap['night'] else 1.2)
    for w in S.tumble:
        w['x'] += w['v'] * dt
        w['rot'] += w['v'] * dt * 0.05
        w['y'] += math.sin(w['rot'] * 0.7) * 12 * dt
        if w['x'] > WW + 60:
            w['x'] = -60
            w['y'] = random.randrange(200, 1450)
    for b in S.birds:
        b['a'] += b['sp'] * dt
    for m in S.motes:
        m['x'] += m['vx'] * dt
        m['y'] += m['vy'] * dt
        if m['x'] > WW:
            m['x'] = 0
        if m['y'] < 0:
            m['y'] = WH
        if m['y'] > WH:
            m['y'] = 0
    for f in S.fogs:
        f['x'] += f['v'] * dt
        if f['x'] > WW + 200:
            f['x'] = -200
    S.smoke_t -= dt
    if S.smoke_t <= 0:
        S.smoke_t = 0.3
        for b in S.wmap['buildings']:
            if b.get('chimney'):
                cx, cy = b['chimney']
                S.parts.append({'x': cx, 'y': cy, 'vx': random.uniform(5, 20), 'vy': -30, 't': 2.0, 'life': 2.0, 'size': 5, 'color': (90, 82, 74), 'kind': 'smoke', 'g': 0, 'rot': 0, 'vr': 0})
    if S.game['stage'] == 3 and random.random() < 0.4:
        ex, ey = S.wmap['escape']
        S.parts.append({'x': ex + random.uniform(-10, 10), 'y': ey, 'vx': random.uniform(-15, 15), 'vy': -70, 't': 1.6, 'life': 1.6, 'size': 7, 'color': (90, 200, 110), 'kind': 'smoke', 'g': 0, 'rot': 0, 'vr': 0})
    for ob in S.barrels[:]:
        if ob['fuse'] > 0:
            ob['fuse'] -= dt
            if ob['fuse'] <= 0:
                combat.explode_barrel(ob)


def update_camera(dt):
    look = (mouse_world() - S.player.pos) * 0.18
    if look.length() > 140:
        look = look.normalize() * 140
    target = S.player.pos + look
    S.cam['x'] = S.lerp(S.cam['x'], target.x, S.clamp(8 * dt, 0, 1))
    S.cam['y'] = S.lerp(S.cam['y'], target.y, S.clamp(8 * dt, 0, 1))
    S.cam['x'] = S.clamp(S.cam['x'], S.W / 2, WW - S.W / 2) if WW > S.W else WW / 2
    S.cam['y'] = S.clamp(S.cam['y'], S.H / 2, WH - S.H / 2) if WH > S.H else WH / 2
    S.cam['trauma'] = max(0, S.cam['trauma'] - 1.8 * dt)


def update_audio_timers(dt):
    if S.player.de_on:
        S.hb_t -= dt
        if S.hb_t <= 0:
            S.hb_t = 0.62
            if S.AU:
                S.AU.play('heart', 0.6)
    if S.player.mounted and S.player.speed > 60:
        S.hoof_t -= dt
        if S.hoof_t <= 0:
            S.hoof_t = S.clamp(0.36 - S.player.speed / 2400, 0.12, 0.36)
            if S.AU:
                S.AU.play('hoof', 0.35)
    if S.game['train']:
        S.chug_t -= dt
        if S.chug_t <= 0:
            S.chug_t = 0.28
            if S.AU:
                S.AU.play('chug', 0.25)
    S.mus_t -= dt
    if S.mus_t <= 0:
        S.mus_t = random.uniform(1.6, 3.4)
        if S.AU:
            S.AU.play('pluck%d' % random.randrange(5), 0.06 if S.player.de_on else (0.12 if S.boss else 0.18))


def update_play(dt):
    S.game['time'] += dt
    S.game['hintT'] -= dt
    if S.game['slowmo'] > 0:
        S.game['slowmo'] -= dt
    ts = 0.3 if S.player.de_on else 1.0
    if S.game['slowmo'] > 0:
        ts *= 0.4
    wdt = dt * ts
    pdt = dt * (0.85 if S.player.de_on else 1.0)
    keys = pygame.key.get_pressed()
    update_player(pdt, dt, keys)
    update_horse(wdt)
    combat.update_lasso(wdt)
    update_enemies(wdt)
    update_bullets(pdt, wdt)
    combat.update_bombs(wdt)
    update_pickups(wdt)
    update_parts(wdt)
    update_director(dt)
    update_hazard(wdt, dt)
    update_ambient(dt)
    update_camera(dt)
    update_audio_timers(dt)
    S.dmg_flash = max(0, S.dmg_flash - 1.6 * dt)
    S.cross_pulse = max(0, S.cross_pulse - dt)
    S.save_t -= dt
    if S.save_t <= 0:
        S.save_t = 25.0
        world.save_game()
    for n in S.notifs:
        n['t'] -= dt
    S.notifs[:] = [n for n in S.notifs if n['t'] > 0]
    if S.banner:
        S.banner['t'] -= dt
        if S.banner['t'] <= 0:
            S.banner = None
    ex, ey = S.wmap['escape']
    if S.game['stage'] == 3 and (S.player.pos - Vector2(ex, ey)).length() < 95:
        combat.win()


def update_title(dt):
    update_ambient(dt)
    update_parts(dt)
    t = pygame.time.get_ticks() / 1000
    S.cam['x'] = 1300 + math.cos(t * 0.06) * 320
    S.cam['y'] = 900 + math.sin(t * 0.045) * 200
    S.cam['trauma'] = 0


def update_end(dt):
    update_parts(dt)
    update_camera(dt)
    S.game['end_delay'] -= dt
    for n in S.notifs:
        n['t'] -= dt
    S.notifs[:] = [n for n in S.notifs if n['t'] > 0]