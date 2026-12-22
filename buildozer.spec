[app]

# 应用信息
title = DUSTFALL
package.name = dustfall
package.domain = com.cfy2012

source.dir = .
source.include_exts = py,png,jpg,jpeg,ttf,otf
source.exclude_dirs = docs,.git,.github,.idea,__pycache__,bin,.buildozer
source.exclude_patterns = dustfall_save.json,*/__pycache__/*,*.pyc

version = 1.0.0

# Python 依赖（pygame 由 recipes/pygame 本地配方编译）
requirements = python3,pygame

# 图标与启动图
icon.filename = %(source.dir)s/docs/icon.png

orientation = landscape
fullscreen = 1

# Android
android.permissions =
android.api = 33
android.minapi = 21
android.ndk = 25b
android.ndk_api = 21
android.archs = arm64-v8a, armeabi-v7a, x86_64
android.accept_sdk_license = True
android.allow_backup = True

# python-for-android：固定版本保证可复现
# v2024.01.21 == Python 3.11.5 + NDK 25b
p4a.branch = v2024.01.21
p4a.local_recipes = ./recipes

[buildozer]
log_level = 2
warn_on_root = 1
