"""网页版打包档位。

GitHub Actions 打包时会**整个文件覆盖**成一行 `MODE = 'desktop'` 或 `MODE = 'mobile'`，
所以这里不要放别的逻辑，读档位的地方统一用 `webmode.MODE` 比较。

    desktop  —— 键鼠玩法，不启用触摸层（电脑浏览器）
    mobile   —— 触屏玩法，虚拟摇杆 + 右侧功能键（手机 / 平板）
    auto     —— 本地跑 / 没被覆盖时：浏览器里按“有触摸就开触摸层”处理

Android APK 不看这里（ANDROID_ARGUMENT 先命中），桌面端源码也不看。
"""

MODE = 'auto'
