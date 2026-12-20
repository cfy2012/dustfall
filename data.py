import os

W, H = 1280, 720
WW, WH = 2600, 1900
SR = 22050
INK = (26, 15, 9)
PAPER = (239, 223, 188)
CREAM = (244, 232, 207)
GOLD = (224, 168, 63)
GOLD2 = (244, 207, 122)
BLOOD = (179, 55, 43)
BLOOD2 = (224, 74, 53)
GREEN = (111, 174, 92)
STEEL = (154, 160, 170)
DEAD = (212, 58, 47)
ROPE = (206, 182, 138)
SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dustfall_save.json')

DIFFS = [
    {'name': '牛仔', 'en': 'COWBOY', 'hp': 0.8, 'dmg': 0.7, 'spawn': 0.8, 'de': 1.0},
    {'name': '亡命徒', 'en': 'OUTLAW', 'hp': 1.0, 'dmg': 1.0, 'spawn': 1.0, 'de': 1.0},
    {'name': '传奇', 'en': 'LEGEND', 'hp': 1.3, 'dmg': 1.35, 'spawn': 1.3, 'de': 1.35},
]

WEAPONS = [
    {'name': '牧民左轮', 'en': 'CATTLEMAN', 'short': ('左轮', 'REV'), 'dmg': 34, 'mag': 6, 'fire': 0.26, 'reload': 1.15, 'spread': 0.035, 'speed': 950, 'life': 0.85, 'pellets': 1, 'sfx': 'revolver', 'shake': 0.06, 'res0': -1, 'ammo_pick': 0, 'unlock_ammo': 0},
    {'name': '连发步枪', 'en': 'REPEATER', 'short': ('步枪', 'REP'), 'dmg': 26, 'mag': 10, 'fire': 0.15, 'reload': 1.5, 'spread': 0.02, 'speed': 1000, 'life': 1.0, 'pellets': 1, 'sfx': 'rifle', 'shake': 0.06, 'res0': 60, 'ammo_pick': 12, 'unlock_ammo': 40},
    {'name': '双管霰弹枪', 'en': 'SHOTGUN', 'short': ('霰弹', 'SG'), 'dmg': 13, 'mag': 2, 'fire': 0.62, 'reload': 1.6, 'spread': 0.15, 'speed': 850, 'life': 0.32, 'pellets': 5, 'sfx': 'shotgun', 'shake': 0.12, 'res0': 24, 'ammo_pick': 6, 'unlock_ammo': 12},
    {'name': '猎象枪', 'en': 'ELEPHANT GUN', 'short': ('猎象', 'ELE'), 'dmg': 95, 'mag': 2, 'fire': 0.72, 'reload': 2.0, 'spread': 0.045, 'speed': 1250, 'life': 1.3, 'pellets': 1, 'sfx': 'handcannon', 'shake': 0.14, 'res0': 0, 'ammo_pick': 4, 'unlock_ammo': 10},
]

ETYPES = {
    'bandit': {'name': '匪徒', 'en': 'BANDIT', 'hp': 45, 'sp': 165, 'r': 14, 'dmg': 12, 'melee': True, 'cool': 0.9, 'cash': (4, 10), 'coat': (138, 106, 58), 'hat': (74, 58, 34)},
    'outlaw': {'name': '匪帮枪手', 'en': 'OUTLAW', 'hp': 50, 'sp': 140, 'r': 14, 'dmg': 9, 'range': 290, 'fire': 1.5, 'wind': 0.4, 'bsp': 520, 'cash': (5, 12), 'coat': (106, 74, 42), 'hat': (58, 42, 24)},
    'deputy': {'name': '副警长', 'en': 'DEPUTY', 'hp': 75, 'sp': 140, 'r': 14, 'dmg': 11, 'range': 320, 'fire': 1.6, 'wind': 0.42, 'bsp': 540, 'cash': (6, 14), 'coat': (74, 90, 114), 'hat': (58, 58, 68), 'law': True},
    'marshal': {'name': '警长', 'en': 'MARSHAL', 'hp': 115, 'sp': 125, 'r': 15, 'dmg': 17, 'range': 470, 'fire': 2.3, 'wind': 0.55, 'bsp': 640, 'cash': (10, 20), 'coat': (46, 46, 54), 'hat': (216, 208, 192), 'law': True},
    'hunter': {'name': '赏金猎人', 'en': 'BOUNTY HUNTER', 'hp': 160, 'sp': 150, 'r': 15, 'dmg': 7, 'pellets': 4, 'spread': 0.14, 'range': 230, 'fire': 2.2, 'wind': 0.5, 'bsp': 560, 'cash': (14, 26), 'coat': (36, 26, 26), 'hat': (106, 31, 31), 'law': True},
    'bruiser': {'name': '帮派打手', 'en': 'BRUISER', 'hp': 135, 'sp': 152, 'r': 16, 'dmg': 22, 'melee': True, 'cool': 1.0, 'cash': (10, 18), 'coat': (96, 50, 44), 'hat': (42, 30, 28)},
    'sharpshooter': {'name': '神枪手', 'en': 'SHARPSHOOTER', 'hp': 90, 'sp': 122, 'r': 14, 'dmg': 24, 'range': 560, 'fire': 2.6, 'wind': 0.7, 'bsp': 780, 'cash': (16, 28), 'coat': (52, 60, 48), 'hat': (36, 40, 32), 'law': True},
    'boss': {'name': '赏金王', 'en': 'BOUNTY KING', 'hp': 520, 'sp': 132, 'r': 20, 'dmg': 13, 'pellets': 5, 'spread': 0.17, 'range': 300, 'fire': 2.0, 'wind': 0.6, 'bsp': 580, 'cash': (300, 380), 'coat': (24, 20, 22), 'hat': (126, 26, 26), 'law': True, 'boss': True},
}

MAPS = [
    {
        'name': '尘落镇', 'en': 'DUSTFALL', 'sub': '黄昏 · 沙漠小镇', 'suben': 'Dusk desert town',
        'ground': (201, 160, 106), 'patch': [(188, 146, 94), (212, 174, 120), (178, 136, 86)],
        'speck': [(170, 128, 80), (222, 186, 132), (150, 110, 66)],
        'road': (176, 134, 84), 'rut': (158, 116, 70), 'shadow': (150, 112, 68), 'plank': (150, 112, 66),
        'night': 0, 'water': None, 'piers': [], 'hazard': 'train', 'hazard_name': '火车', 'hazard_en': 'TRAIN',
        'prop': 'cactus', 'ambient': 'dust', 'lamps': [],
        'tier': 0, 'unlocks': (1, 2),
        'start': (1000, 1000), 'horse': (930, 690), 'escape': (140, 950), 'escape_name': '边境', 'escape_en': 'BORDER',
        'boss_name': '赏金王 · 科尔', 'boss_en': 'BOUNTY KING COLE',
        'buildings': [
            {'x': 1180, 'y': 700, 'w': 240, 'h': 170, 'name': '酒馆', 'en': 'SALOON', 'roof': (122, 58, 40), 'wall': (90, 58, 34), 'chimney': (1240, 706)},
            {'x': 880, 'y': 760, 'w': 200, 'h': 150, 'name': '杂货铺', 'en': 'GENERAL STORE', 'roof': (140, 74, 44), 'wall': (96, 62, 36)},
            {'x': 1520, 'y': 760, 'w': 170, 'h': 140, 'name': '枪匠铺', 'en': 'GUNSMITH', 'roof': (104, 66, 48), 'wall': (84, 56, 34)},
            {'x': 1230, 'y': 420, 'w': 260, 'h': 180, 'name': '银行', 'en': 'BANK', 'roof': (96, 96, 104), 'wall': (120, 112, 100)},
            {'x': 1560, 'y': 480, 'w': 190, 'h': 150, 'name': '警长办公室', 'en': 'SHERIFF', 'roof': (70, 80, 100), 'wall': (80, 86, 100)},
            {'x': 820, 'y': 480, 'w': 210, 'h': 150, 'name': '马厩', 'en': 'STABLE', 'roof': (110, 80, 44), 'wall': (88, 62, 36)},
            {'x': 1900, 'y': 620, 'w': 140, 'h': 180, 'name': '教堂', 'en': 'CHURCH', 'roof': (150, 140, 120), 'wall': (170, 158, 138)},
            {'x': 600, 'y': 1100, 'w': 150, 'h': 120, 'name': '民居', 'en': 'CABIN', 'roof': (116, 70, 42), 'wall': (92, 62, 38)},
            {'x': 1750, 'y': 1150, 'w': 160, 'h': 120, 'name': '民居', 'en': 'CABIN', 'roof': (116, 70, 42), 'wall': (92, 62, 38)},
        ],
        'zones': [
            {'x': 980, 'y': 945, 'r': 78, 'name': '杂货铺', 'en': 'GENERAL STORE', 'amt': 150, 'dur': 2.2, 'bounty': 150},
            {'x': 2150, 'y': 1055, 'r': 85, 'name': '驿站马车', 'en': 'STAGECOACH', 'amt': 300, 'dur': 3.0, 'bounty': 250},
            {'x': 1360, 'y': 635, 'r': 85, 'name': '银行', 'en': 'BANK', 'amt': 600, 'dur': 4.5, 'bounty': 500},
        ],
        'stages': [
            ('第一幕 · 杂货铺劫案', '前往西侧杂货铺，站定后按住 E', 'ACT I · GENERAL STORE', 'Rob the store. Hold E.'),
            ('第二幕 · 驿站马车', '东侧大道上截下马车，按住 E', 'ACT II · STAGECOACH', 'Rob the coach. Hold E.'),
            ('第三幕 · 银行大劫案', '北侧银行，按住 E 撬开金库', 'ACT III · BANK JOB', 'Crack the bank vault. Hold E.'),
            ('终幕 · 逃往边境', '抵达西侧绿色信号烟处', 'FINALE · RUN WEST', 'Reach the green flare west.'),
        ],
        'spawns': [(300, 300), (2300, 300), (300, 1600), (2300, 1600), (1300, 250), (500, 950), (2100, 950), (1300, 1500), (2400, 1100), (250, 1200)],
        'barrels': [(1160, 900), (1440, 905), (1200, 640), (2100, 1040), (1620, 900), (900, 940), (1750, 700), (620, 1080), (2250, 1300), (1300, 1550)],
        'crates': [(1150, 900), (1460, 890), (860, 660), (2080, 1030), (1620, 660)],
        'fences': [(780, 650, 260), (560, 1240, 220), (1720, 1290, 230)],
        'coach': (2110, 960, 120, 60), 'tower': (2030, 330, 60, 60), 'mill': (2280, 1350),
    },
    {
        'name': '黑水港', 'en': 'BLACKWATER', 'sub': '夜雨 · 河港码头', 'suben': 'Night river docks',
        'ground': (78, 82, 92), 'patch': [(70, 76, 88), (90, 94, 104), (62, 68, 80)],
        'speck': [(64, 70, 82), (104, 110, 122), (54, 60, 72)],
        'road': (66, 70, 80), 'rut': (54, 58, 68), 'shadow': (52, 56, 66), 'plank': (86, 70, 50),
        'night': 78, 'water': 1580, 'piers': [(2040, 1560, 220, 170)], 'hazard': 'ferry', 'hazard_name': '渡轮', 'hazard_en': 'FERRY',
        'prop': 'reed', 'ambient': 'fog', 'lamps': [(1000, 940), (1300, 940), (1600, 940), (1900, 940), (1280, 640), (1280, 1180), (2120, 1080), (760, 940)],
        'tier': 1, 'unlocks': (1, 2),
        'start': (1000, 1000), 'horse': (930, 690), 'escape': (2470, 950), 'escape_name': '接应汽艇', 'escape_en': 'THE BOAT',
        'boss_name': '港口屠夫 · 维克', 'boss_en': 'BUTCHER VIC',
        'buildings': [
            {'x': 1150, 'y': 680, 'w': 250, 'h': 170, 'name': '赌场', 'en': 'CASINO', 'roof': (78, 44, 66), 'wall': (54, 34, 48), 'chimney': (1210, 686)},
            {'x': 820, 'y': 760, 'w': 220, 'h': 150, 'name': '码头仓库', 'en': 'WAREHOUSE', 'roof': (62, 68, 80), 'wall': (46, 52, 62)},
            {'x': 1560, 'y': 780, 'w': 180, 'h': 140, 'name': '船具店', 'en': 'CHANDLERY', 'roof': (58, 64, 76), 'wall': (44, 50, 60)},
            {'x': 1230, 'y': 400, 'w': 240, 'h': 170, 'name': '海关', 'en': 'CUSTOMS', 'roof': (66, 72, 86), 'wall': (50, 56, 68)},
            {'x': 1580, 'y': 460, 'w': 190, 'h': 150, 'name': '警署', 'en': 'POLICE', 'roof': (48, 58, 88), 'wall': (38, 46, 68)},
            {'x': 830, 'y': 460, 'w': 200, 'h': 150, 'name': '马厩', 'en': 'STABLE', 'roof': (68, 58, 46), 'wall': (50, 44, 36)},
            {'x': 1950, 'y': 640, 'w': 150, 'h': 170, 'name': '礼拜堂', 'en': 'CHAPEL', 'roof': (84, 88, 100), 'wall': (64, 68, 80)},
            {'x': 600, 'y': 1120, 'w': 150, 'h': 120, 'name': '工人棚屋', 'en': 'SHACK', 'roof': (60, 54, 46), 'wall': (46, 42, 36)},
            {'x': 1780, 'y': 1140, 'w': 160, 'h': 120, 'name': '工人棚屋', 'en': 'SHACK', 'roof': (60, 54, 46), 'wall': (46, 42, 36)},
            {'x': 2080, 'y': 940, 'w': 140, 'h': 90, 'name': '售票处', 'en': 'TICKETS', 'roof': (72, 62, 50), 'wall': (52, 46, 38)},
        ],
        'zones': [
            {'x': 930, 'y': 945, 'r': 80, 'name': '码头仓库', 'en': 'WAREHOUSE', 'amt': 200, 'dur': 2.4, 'bounty': 180},
            {'x': 2150, 'y': 1065, 'r': 82, 'name': '渡轮售票处', 'en': 'FERRY TICKETS', 'amt': 380, 'dur': 3.2, 'bounty': 300},
            {'x': 1275, 'y': 885, 'r': 88, 'name': '赌场金库', 'en': 'CASINO VAULT', 'amt': 750, 'dur': 5.0, 'bounty': 600},
        ],
        'stages': [
            ('第一幕 · 仓库货赃', '西侧码头仓库，站定后按住 E', 'ACT I · WAREHOUSE', 'Rob the dock warehouse. Hold E.'),
            ('第二幕 · 渡轮票款', '东侧售票处，按住 E', 'ACT II · FERRY TILL', 'Rob the ferry ticket office. Hold E.'),
            ('第三幕 · 赌场金库', '中央赌场，按住 E 撬开金库', 'ACT III · CASINO VAULT', 'Crack the casino vault. Hold E.'),
            ('终幕 · 登上汽艇', '抵达东侧绿色信号烟处', 'FINALE · RUN EAST', 'Reach the green flare east.'),
        ],
        'spawns': [(300, 300), (2300, 300), (300, 1400), (2300, 1400), (1300, 250), (500, 950), (2350, 950), (1300, 1450), (2400, 1200), (250, 1200)],
        'barrels': [(1120, 900), (1420, 900), (1180, 620), (2060, 1060), (1600, 930), (880, 950), (1760, 700), (640, 1090), (2260, 1320), (1300, 1420)],
        'crates': [(1100, 890), (1480, 880), (880, 660), (2040, 1120), (1640, 660), (2160, 1400), (1980, 1420)],
        'fences': [(780, 650, 260), (560, 1260, 220), (1740, 1300, 230)],
        'coach': (2200, 1440, 130, 60), 'tower': (2030, 330, 60, 60), 'mill': (2400, 320),
    },
    {
        'name': '白霜岭', 'en': 'FROST RIDGE', 'sub': '雪后 · 山岭矿镇', 'suben': 'Snowbound mining town',
        'ground': (214, 220, 228), 'patch': [(202, 210, 220), (226, 232, 240), (190, 200, 214)],
        'speck': [(176, 188, 204), (240, 244, 250), (160, 172, 190)],
        'road': (166, 160, 152), 'rut': (146, 140, 134), 'shadow': (150, 158, 172), 'plank': (120, 96, 72),
        'night': 0, 'water': None, 'piers': [], 'hazard': 'train', 'hazard_name': '运煤火车', 'hazard_en': 'COAL TRAIN',
        'prop': 'pine', 'ambient': 'snow', 'lamps': [], 'tumble': False,
        'tier': 2, 'unlocks': (3, -1),
        'start': (1000, 1000), 'horse': (930, 690), 'escape': (140, 950), 'escape_name': '山道', 'escape_en': 'THE PASS',
        'boss_name': '矿主 · 哈兰', 'boss_en': 'MINE LORD HARLAN',
        'buildings': [
            {'x': 1180, 'y': 700, 'w': 240, 'h': 170, 'name': '矿工酒馆', 'en': 'SALOON', 'roof': (96, 62, 58), 'wall': (74, 56, 50), 'chimney': (1240, 706)},
            {'x': 880, 'y': 760, 'w': 200, 'h': 150, 'name': '矿务所', 'en': 'MINE OFFICE', 'roof': (78, 86, 104), 'wall': (62, 68, 84)},
            {'x': 1520, 'y': 760, 'w': 170, 'h': 140, 'name': '铁匠铺', 'en': 'BLACKSMITH', 'roof': (84, 64, 54), 'wall': (66, 52, 44)},
            {'x': 1230, 'y': 420, 'w': 260, 'h': 180, 'name': '矿主宅邸', 'en': 'MANOR', 'roof': (88, 70, 84), 'wall': (104, 90, 100)},
            {'x': 1560, 'y': 480, 'w': 190, 'h': 150, 'name': '警长办公室', 'en': 'SHERIFF', 'roof': (70, 80, 100), 'wall': (80, 86, 100)},
            {'x': 820, 'y': 480, 'w': 210, 'h': 150, 'name': '马厩', 'en': 'STABLE', 'roof': (110, 80, 44), 'wall': (88, 62, 36)},
            {'x': 1900, 'y': 620, 'w': 140, 'h': 180, 'name': '礼拜堂', 'en': 'CHAPEL', 'roof': (110, 114, 126), 'wall': (130, 134, 144)},
            {'x': 600, 'y': 1100, 'w': 150, 'h': 120, 'name': '矿工棚屋', 'en': 'SHACK', 'roof': (104, 86, 74), 'wall': (84, 70, 60)},
            {'x': 1750, 'y': 1150, 'w': 160, 'h': 120, 'name': '矿工棚屋', 'en': 'SHACK', 'roof': (104, 86, 74), 'wall': (84, 70, 60)},
        ],
        'zones': [
            {'x': 980, 'y': 945, 'r': 78, 'name': '矿务所', 'en': 'MINE OFFICE', 'amt': 320, 'dur': 2.6, 'bounty': 260},
            {'x': 2150, 'y': 1055, 'r': 85, 'name': '运金马车', 'en': 'GOLD COACH', 'amt': 520, 'dur': 3.4, 'bounty': 400},
            {'x': 1360, 'y': 635, 'r': 85, 'name': '矿主金库', 'en': 'MANOR VAULT', 'amt': 900, 'dur': 5.2, 'bounty': 700},
        ],
        'stages': [
            ('第一幕 · 矿务所劫案', '前往西侧矿务所，站定后按住 E', 'ACT I · MINE OFFICE', 'Rob the mine office. Hold E.'),
            ('第二幕 · 运金马车', '东侧大道上截下马车，按住 E', 'ACT II · GOLD COACH', 'Rob the gold coach. Hold E.'),
            ('第三幕 · 矿主金库', '北侧宅邸，按住 E 撬开金库', 'ACT III · MANOR VAULT', 'Crack the manor vault. Hold E.'),
            ('终幕 · 逃出雪岭', '抵达西侧绿色信号烟处', 'FINALE · RUN WEST', 'Reach the green flare west.'),
        ],
        'spawns': [(300, 300), (2300, 300), (300, 1600), (2300, 1600), (1300, 250), (500, 950), (2100, 950), (1300, 1500), (2400, 1100), (250, 1200)],
        'barrels': [(1160, 900), (1440, 905), (1200, 640), (2100, 1040), (1620, 900), (900, 940), (1750, 700), (620, 1080), (2250, 1300), (1300, 1550)],
        'crates': [(1150, 900), (1460, 890), (860, 660), (2080, 1030), (1620, 660)],
        'fences': [(780, 650, 260), (560, 1240, 220), (1720, 1290, 230)],
        'coach': (2110, 960, 120, 60), 'tower': (2030, 330, 60, 60), 'mill': (2280, 1350),
    },
]