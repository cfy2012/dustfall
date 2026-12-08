# 尘落镇 · 黑水港 DUSTFALL

[![Android APK](https://github.com/cfy2012/dustfall/actions/workflows/android.yml/badge.svg)](https://github.com/cfy2012/dustfall/actions/workflows/android.yml)
[![Web Build](https://github.com/cfy2012/dustfall/actions/workflows/web.yml/badge.svg)](https://github.com/cfy2012/dustfall/actions/workflows/web.yml)
[![手机网页版](https://img.shields.io/badge/play-手机版%20Mobile-e0a83f)](https://cfy2012.github.io/dustfall/mobile/)
[![电脑网页版](https://img.shields.io/badge/play-电脑版%20Desktop-e0a83f)](https://cfy2012.github.io/dustfall/desktop/)
[![下载 APK](https://img.shields.io/badge/download-APK%20v1.0.0-e0a83f)](https://github.com/cfy2012/dustfall/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-black.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-black)
![pygame](https://img.shields.io/badge/pygame-2.6-black)

一个西部题材的 2D 俯视角抢劫射击小游戏。两张地图、三把枪、套索捆人、死眼慢放、抢完三票被全镇通缉，然后骑着马逃到边境。

工程只有一个 `pygame` 依赖：**没有任何美术素材**（建筑、人物、地面、光照全部用代码画），**没有任何音频文件**（枪声、马蹄、口哨、风声都是启动时用波形合成的）。源码在 Windows / Linux / macOS 上直接跑，也能用这份仓库自带的 GitHub Actions 一键编译成 Android APK。

> **直接玩（推荐）**：**[cfy2012.github.io/dustfall](https://cfy2012.github.io/dustfall/)** —— 网页版，打开就分流到对应版本，不用装任何东西（iPhone 装不了 APK，走这条路）。
> - 手机 / 平板 → [手机版（触屏）](https://cfy2012.github.io/dustfall/mobile/)：左半屏摇杆、右半屏点射、右侧功能圆钮
> - 电脑 → [电脑版（键鼠）](https://cfy2012.github.io/dustfall/desktop/)：WASD 走位、鼠标瞄准射击
>
> **Android**：到 [Releases](https://github.com/cfy2012/dustfall/releases/latest) 取 `dustfall-1.0.0-arm64-v8a_x86_64-debug.apk`（双架构，手机和 x86 模拟器都能装），Android 7.0+ 可直接安装。

## 截图

| 标题页 | 尘落镇（白天） |
| --- | --- |
| ![标题页](docs/title.png) | ![尘落镇](docs/play.png) |

| 黑水港（夜雨） | 应用图标 |
| --- | --- |
| ![黑水港](docs/night.png) | ![图标](docs/icon.png) |

## 玩法

**两张地图，各自一套流程**

- **尘落镇 DUSTFALL**：黄昏的沙漠小镇。危险事件是横穿街道的**火车**。
- **黑水港 BLACKWATER**：夜雨的河港码头。路灯、雾、水面，危险事件是**渡轮**。

**每张地图四幕**

1. 抢杂货铺 / 码头仓库
2. 截驿站马车 / 渡轮票款
3. 撬银行金库 / 赌场金库
4. 全镇通缉 —— 杀出重围跑到绿色信号烟处逃往边境

抢完第一票解锁**连发步枪**，第二票解锁**双管霰弹枪**（左轮子弹无限，另两把要自己买弹）。

**核心机制**

- **死眼**：按 `Space` 进入慢放，命中率提升，消耗死眼槽；捆人、击杀会回槽。
- **套索**：右键 / `F` 甩出，拖住目标约 2 秒完成**捆缚**，赏金翻倍，捆到执法者还能清零热度。
- **马**：靠近按 `E` 上马，速度翻倍，冲撞可直接撞死匪徒；吹口哨可以把马叫回来。
- **通缉**：抢劫会推高悬赏星级；热度攒满就来一波增援，三票抢完**赏金王**（Boss，每张地图一位）亲自上门。
- **难度**：牛仔 / 亡命徒 / 传奇，分别影响敌人血量、伤害、刷新速度和死眼消耗。
- **存档**：`dustfall_save.json`，标题页可直接续玩；死亡或通关会清档。

## 操作

### 桌面（键鼠）

| 操作 | 按键 |
| --- | --- |
| 移动 | `W` `A` `S` `D` / 方向键 |
| 疾跑 | `Shift`（消耗体力） |
| 射击 | 鼠标左键 |
| 套索 | 鼠标右键 / `F` |
| 死眼 | `Space` |
| 互动（抢劫/上马/下马） | 按住 `E` |
| 装填 / 补剂 | `R` / `Q` |
| 切换武器 | `1` `2` `3` / 滚轮 |
| 暂停 | `Esc` / `P` |
| 音效开关 / 颗粒特效 | `M` / `G` |

### 手机（触屏）

| 操作 | 手势 |
| --- | --- |
| 移动 / 疾跑 | 左半屏虚拟摇杆，推到底自动疾跑 |
| 瞄准 + 射击 | 右半屏点住目标位置，按住持续开火 |
| 死眼 / 套索 / 互动 / 装填 / 补剂 | 右侧圆形按钮 |
| 换武器 | 右下角 1 / 2 / 3 |
| 菜单 | 直接点按钮 |

触摸层只在 Android 上启用，桌面端代码路径没有变化。

## 运行源码

```bash
python -m pip install -r requirements.txt
python main.py
```

需要 Python 3.9+（开发环境 3.11 / 3.13 都跑过）和 pygame 2.6。

## 打包 Android APK

**不需要在本机装 Android SDK / NDK。** APK 全部在 GitHub Actions 里编译：

1. push 到 `main`，或在 Actions 页手动 `Run workflow`；
2. 构建完成后在 **Actions → 对应 run → Artifacts → `dustfall-apk`** 下载 zip，里面是 `dustfall-1.0.0-arm64-v8a_x86_64-debug.apk`；
3. 打 `v*` 标签推送，会自动把 APK 挂到 **Releases**。

配置要点（`buildozer.spec` + `recipes/`）：

- `p4a.branch = v2024.01.21` —— 固定 python-for-android 版本，对应 Python 3.11.5 + NDK 25b，保证可复现；
- `recipes/pygame/` —— **本地覆盖配方**，把 pygame 从 p4a 自带的 2.1.0 提到 2.6.1。2.1.0 在 Python 3.11 下编不过，这是目前最省事的修法；
- `android.archs = arm64-v8a, x86_64` —— 真机（arm64）+ x86_64 模拟器各一份，打进同一个 APK；
- `android.api = 33`、`minapi = 24`（Android 7.0+）。

想在本地编（Linux 或 WSL，需要自己装 SDK/NDK）：

```bash
pip install "buildozer==1.5.0" "cython==0.29.36"
buildozer android debug      # 产物在 bin/
```

## 网页版（iPhone / iPad / 电脑浏览器直接玩）

**地址：<https://cfy2012.github.io/dustfall/>**

入口页会按 User-Agent 自动分流，也可以左下角「切换版本」手动换：

| 版本 | 地址 | 玩的方式 |
| --- | --- | --- |
| 手机版 | [`/mobile/`](https://cfy2012.github.io/dustfall/mobile/) | 触屏：左半屏摇杆 + 右半屏点射 + 右侧功能圆钮 |
| 电脑版 | [`/desktop/`](https://cfy2012.github.io/dustfall/desktop/) | 键鼠：WASD、鼠标瞄准、空格死眼、E 互动 |

两个版本是**同一份源码打的两次包**，差别只由 `webmode.py` 的 `MODE` 决定（`mobile` / `desktop`）。`mobile` 会启用 `touch.py` 那套虚拟摇杆，`desktop` 干脆不装触摸层——否则电脑浏览器里也会顶着一套摇杆。

pygame 通过 [pygbag](https://pygame-web.github.io/) 编译成 WebAssembly，在浏览器里跑完整的 CPython 3.12 + pygame-ce 2.5.7。构建和发布全在 GitHub Actions 里（`.github/workflows/web.yml`）：push 到 `main` → pygbag 打包两份 → 打补丁 → 拼成 `site/{mobile,desktop}` → 部署到 GitHub Pages。

```bash
# 本地想自己打一份（需要 Python 3.12）
pip install "pygbag==0.9.3"
mkdir webapp && cp *.py webapp/ && cp docs/icon.png webapp/favicon.png
printf "MODE = 'mobile'\n" > webapp/webmode.py     # 或者 'desktop'
python -m pygbag --build --width 1280 --height 720 --app_name dustfall --ume_block 0 --package dustfall webapp
python tools/patch_web.py webapp/build/web
python -m http.server 8765 --directory webapp/build/web   # 用 127.0.0.1:8765 打开，不要用 localhost
```

`tools/patch_web.py` 做了三件事：

1. **把运行时 CDN 换到 jsDelivr 镜像**。pygbag 默认从 `pygame-web.github.io` 拉约 21 MB 的 CPython + SDL2 运行时，国内这条线被限速到几十 KB/s，页面基本加载不完；换成同一批文件的 jsDelivr 镜像后实测能到 400 KB/s 左右。
2. 把 pygame 的 wasm 轮子（约 1.5 MB）的包索引 `PYGPI` 也指到镜像，不然它仍然走慢线路。
3. 写入中文标题、viewport、canvas 铺满的 CSS，以及左下角的版本切换入口。

**要知道的几点**

- 第一次打开要下 **约 21 MB** 运行时，慢网下需要 1–3 分钟，进度条走完才开始；之后浏览器会缓存，再打开就快了。加载卡住时可以刷新一次。手机版和电脑版各自缓存一份（同源同 CDN，浏览器可能已经存过了）。
- **网页版是静音的**：iOS Safari 不允许没有用户手势就出声，所以 `main.py` 在 `emscripten` 下直接把 `S.AU` 置空。
- 触屏操作和安卓版一致：左半屏摇杆移动（推到底疾跑）、右半屏点住瞄准开火、右侧圆钮死眼 / 套索 / 互动 / 装填 / 补剂、右下 1·2·3 换枪。
- 游戏是 1280×720 横屏，**手机上请横过来玩**。
- iOS 中文系统字体可用，但为和 APK 保持一致，界面仍是英文。

## 目录结构

```
dustfall/
├── main.py          # 入口：窗口、事件循环、标题页/暂停/结算的点击分发
├── state.py         # 全局状态容器（画面、实体表、相机、输入状态）
├── data.py          # 全部数据：配色、三把武器、敌人类型、两张地图、三幕剧本
├── entities.py      # 玩家 / 马 / 敌人 的数据结构
├── world.py         # 地图生成（地面、建筑、掩体、可破坏物）、碰撞体、存档读写
├── sim.py           # 每帧逻辑：玩家移动与操作、敌人 AI、Boss AI、危险事件
├── combat.py        # 战斗：射击、伤害、击杀、捆缚、套索、死眼、炸弹、抢劫结算
├── render.py        # 渲染：世界、HUD、准星、小地图、标题/暂停/结算界面
├── gfx.py           # 字体、文字缓存、发光/阴影贴图、暗角与叠加层
├── audio.py         # 音效合成（无音频文件，启动时用波形生成）
├── touch.py         # 触摸控制层（虚拟摇杆 + 点射 + 功能键，Android / 手机网页版共用）
├── webmode.py       # 网页版档位开关（mobile / desktop / auto，CI 打包时覆盖）
├── tools/patch_web.py  # pygbag 产物的落地补丁（换 CDN 镜像、PYGPI、标题、CSS、版本切换）
├── web/index.html   # Pages 入口页：按 UA 分流到 mobile/ 或 desktop/
├── recipes/pygame/  # python-for-android 本地 pygame 配方（2.6.1）
├── docs/            # 截图与图标
└── .github/workflows/
    ├── android.yml  # 一键出 APK
    └── web.yml      # 一键出两个网页版并发布 GitHub Pages
```

## 技术说明

- **无素材**：地面用逐像素噪点 + 椭圆色斑生成，建筑是矩形叠色块，人物是圆形 + 简单几何；光照用 `SRCALPHA` 叠加与径向渐变的发光贴图。
- **无音频文件**：`audio.py` 用 `array` 直接生成 16bit PCM 送进 `pygame.mixer.Sound(buffer=...)`，枪声是低通噪声 + 正弦衰减，风声是滤波噪声长音。
- **渲染**：固定 1280×720 逻辑分辨率，桌面可缩放窗口；Android 用 `SCALED | FULLSCREEN` 等比铺满、自动补黑边，触摸坐标按黑边反算回逻辑坐标。
- **状态机**：`title / play / pause / dead / win`，全部在 `state.py` 里共享，靠 `S.state` 切换。

## 已知限制

- Android 上系统没有中文字体（没有 msyh / Noto CJK），游戏会自动退回**英文界面**。想显示中文：把任意 CJK 字体放进工程，并在 `gfx.init_fonts()` 的候选路径里加一条。
- 网页版**没有声音**（iOS 禁止无手势自动播放），且首次加载要下 21 MB 运行时。
- 移动端是后期适配的触摸操作，桌面键鼠才是原始手感。
- APK 覆盖 `arm64-v8a` 和 `x86_64`；很老的 32 位设备（armeabi-v7a）装不上（网页版不受此限制）。

## 许可

[MIT](LICENSE) © 2026 cfy2012

代码、画面、音效全部由本项目自己生成，没有使用任何第三方美术或音频素材。
