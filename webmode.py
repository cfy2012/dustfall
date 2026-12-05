"""网页版打包模式开关。

GitHub Actions 在打两份网页版时会覆盖这个文件的内容：

    desktop  —— 键鼠玩法，不启用触摸层（给电脑浏览器）
    mobile   —— 触屏玩法，虚拟摇杆 + 右侧功能键（给手机 / 平板）
    auto     —— 本地跑、或没覆盖时：浏览器里按“有触摸就开触摸层”的老行为

Android APK 不看这里（ANDROID_ARGUMENT 优先），桌面端源码也不看。
"""

MODE = 'auto'


def is_desktop():
    return MODE == 'desktop'


def is_mobile():
    return MODE == 'mobile'
