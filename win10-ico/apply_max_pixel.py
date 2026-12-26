#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""统一将已替换的 Linux PNG 重建为对应 Win10 ICO 的最大原始像素，并加入本轮 3 项。"""

from __future__ import annotations

import io
import os
import subprocess
import sys
from datetime import datetime

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from pe_icons import icon_groups_from_ico, raw_icon_to_png

REMOTE_HOST, REMOTE_PORT, REMOTE_USER = "192.168.2.92", 22, "may"
REMOTE_THEME = "/home/may/.local/share/icons/Win11-dark"
# 密码不入库：部署时从环境变量 WINICON_SSH_PASS 读取，未设置则交互式输入

ICO = {
    # 第一批 6 组
    "0009": "imageres.dll.mun/imageres.dll_g0009.ico",
    "0176": "imageres.dll.mun/imageres.dll_g0176.ico",
    "0477": "imageres.dll.mun/imageres.dll_g0477.ico",
    "1724": "imageres.dll.mun/imageres.dll_g1724.ico",
    "2700": "imageres.dll.mun/imageres.dll_g2700.ico",
    "1342": "imageres.dll.mun/imageres.dll_g1342.ico",
    # 第二批 11 项（含 14:48 修订）
    "0845": "imageres.dll.mun/imageres.dll_g0845.ico",
    "1114": "imageres.dll.mun/imageres.dll_g1114.ico",
    "themecpl": "other-mun/themecpl.dll/themecpl.dll_g0001.ico",
    "1966": "imageres.dll.mun/imageres.dll_g1966.ico",
    "0820": "imageres.dll.mun/imageres.dll_g0820.ico",
    "1982": "imageres.dll.mun/imageres.dll_g1982.ico",
    "1026": "imageres.dll.mun/imageres.dll_g1026.ico",
    "2230": "imageres.dll.mun/imageres.dll_g2230.ico",
    "1082": "imageres.dll.mun/imageres.dll_g1082.ico",
    "1058": "imageres.dll.mun/imageres.dll_g1058.ico",
    "powercpl": "other-mun/powercpl.dll/powercpl.dll_g0007.ico",
    # 本轮 3 项
    "netcenter": "other-mun/netcenter.dll/netcenter.dll_g0061.ico",
    "notepad": "other-mun/notepad.exe/notepad.exe_g0009.ico",
    "netshell": "other-mun/netshell.dll/netshell.dll_g0569.ico",
    # 本轮 6 项
    "bt": "other-mun/netshell.dll/netshell.dll_g0484.ico",
    "baobab": "other-mun/netshell.dll/netshell.dll_g0430.ico",
    "printer2": "other-mun/colorui.dll/colorui.dll_g0035.ico",
    "scanner": "other-mun/colorui.dll/colorui.dll_g0048.ico",
    "firewall": "other-mun/ActionCenterCPL.dll/ActionCenterCPL.dll_g0047.ico",
    "extensions": "other-mun/dfrgui.exe/dfrgui.exe_g0007.ico",
    # 15:14 新增
    "mintupdate": "other-mun/appwiz.cpl/appwiz.cpl_g0061.ico",
    "notifications": "other-mun/accessibilitycpl.dll/accessibilitycpl.dll_g0423.ico",
    "mouse": "other-mun/accessibilitycpl.dll/accessibilitycpl.dll_g0140.ico",
    # 15:24 新增
    "ddo121": "other-mun/DDORes.dll/DDORes.dll_g0121.ico",
    "dfr20": "other-mun/dfrgui.exe/dfrgui.exe_g0020.ico",
    "ddo225": "other-mun/DDORes.dll/DDORes.dll_g0225.ico",
    "ddo009": "other-mun/DDORes.dll/DDORes.dll_g0009.ico",
    "kbd2": "other-mun/accessibilitycpl.dll/accessibilitycpl.dll_g0311.ico",
}

NAME_TO_ICO = {
    "folder": "0009", "folder-open": "0009",
    "preferences-desktop": "0176", "preferences-system": "0176", "gnome-settings": "0176",
    "printer": "printer2",  # 15:02 改选 colorui.dll_g0035
    "system-users": "1724", "user-identity": "1724",
    "mintsysadm-users": "1724", "cs-user-accounts": "1724",
    "mintbackup": "2700", "preferences-system-backup": "2700",
    "utilities-system-monitor": "1342", "gnome-system-monitor": "1342",
    "org.gnome.SystemMonitor": "1342", "deepin-system-monitor": "1342",
    "cs-desktop-effects": "0845",
    "cs-fonts": "1114",
    "cs-themes": "themecpl",
    "cs-windows": "1966",
    "cs-universal-access": "0820",
    "cs-workspaces": "1982",
    "cs-extensions": "1026",  # 15:24 改回 imageres.dll_g1026
    "cs-overview": "2230",
    "cs-date-time": "dfr20",  # 15:24 改选 dfrgui.exe_g0020
    "cs-general": "1058",
    "cs-power": "powercpl",
    # 本轮新增
    "mintsysadm": "netcenter", "cs-cat-admin": "netcenter",
    "accessories-text-editor": "notepad", "xed": "notepad",
    "text-editor": "notepad", "gnome-text-editor": "notepad",
    "utilities-text-editor": "notepad", "xedit": "notepad",
    "cs-network": "netshell", "preferences-system-network": "netshell",
    # 本轮 6 项
    "cs-bluetooth": "bt", "preferences-system-bluetooth": "bt",
    "bluetooth": "bt", "blueman": "bt",
    "org.gnome.baobab": "baobab", "baobab": "baobab",
    "scanner": "scanner", "org.gnome.SimpleScan": "scanner", "xsane": "scanner",
    "preferences-system-firewall": "firewall", "firewall": "firewall",
    "cs-printer": "printer2",  # 15:06 Cinnamon 设置项实际使用 cs-printer
    "cs-firewall": "firewall", "gufw": "firewall",  # 15:08 Cinnamon 设置项实际使用 cs-firewall
    "gnome-power-statistics": "ddo121",  # 15:24 改选 DDORes.dll_g0121
    "mintupdate": "mintupdate",
    "cs-notifications": "notifications",
    "cs-mouse": "mouse",
    # 15:24 键盘 / 输入法 / 声音
    "cs-keyboard": "kbd2",  # 15:25 键盘改选 accessibilitycpl.dll_g0311；输入法仍用 ddo225
    "cs-input-method": "ddo225",
    "cs-sound": "ddo009", "preferences-desktop-sound": "ddo009",
    "preferences-system-sound": "ddo009",
}

# 本轮新增的 (目录, 图标名)
NEW_TARGETS = [
    ("apps/scalable", "mintsysadm"),
    ("apps/scalable", "cs-cat-admin"), ("preferences/32", "cs-cat-admin"),
    ("apps/scalable", "accessories-text-editor"), ("apps/22", "accessories-text-editor"),
    ("actions/16", "accessories-text-editor"),
    ("apps/scalable", "xed"), ("apps/scalable", "text-editor"),
    ("apps/scalable", "gnome-text-editor"), ("apps/scalable", "utilities-text-editor"),
    ("apps/scalable", "xedit"),
    ("apps/scalable", "cs-network"), ("preferences/32", "cs-network"),
    ("apps/scalable", "preferences-system-network"), ("preferences/32", "preferences-system-network"),
]
NEW_TARGETS += [
    # 蓝牙
    ("preferences/32", "cs-bluetooth"), ("apps/scalable", "cs-bluetooth"),
    ("preferences/32", "preferences-system-bluetooth"), ("apps/scalable", "preferences-system-bluetooth"),
    ("apps/scalable", "bluetooth"), ("devices/16", "bluetooth"), ("devices/22", "bluetooth"),
    ("devices/24", "bluetooth"), ("devices/scalable", "bluetooth"),
    ("apps/scalable", "blueman"), ("devices/16", "blueman"), ("devices/22", "blueman"),
    ("devices/24", "blueman"), ("devices/scalable", "blueman"),
    # baobab 磁盘占用分析器
    ("apps/scalable", "org.gnome.baobab"), ("apps/scalable", "baobab"),
    # 打印机
    ("apps/scalable", "printer"),
    # 扫描仪
    ("apps/scalable", "scanner"), ("devices/16", "scanner"), ("devices/scalable", "scanner"),
    ("apps/scalable", "org.gnome.SimpleScan"), ("apps/scalable", "xsane"),
    # 防火墙
    ("preferences/32", "preferences-system-firewall"), ("apps/scalable", "preferences-system-firewall"),
    ("apps/scalable", "firewall"),
    # 15:06 打印机设置项实际图标名
    ("preferences/32", "cs-printer"), ("apps/scalable", "cs-printer"), ("devices/scalable", "cs-printer"),
    # 15:08 防火墙设置项与电源统计
    ("preferences/32", "cs-firewall"), ("apps/scalable", "cs-firewall"),
    ("preferences/32", "gufw"), ("apps/scalable", "gufw"),
    ("apps/scalable", "gnome-power-statistics"),
    # 15:14 更新管理器 / 通知 / 鼠标
    ("apps/scalable", "mintupdate"),
    ("preferences/32", "cs-notifications"), ("apps/scalable", "cs-notifications"),
    ("preferences/32", "cs-mouse"), ("devices/scalable", "cs-mouse"),
    ("apps/scalable", "cs-mouse"),  # 让 GTK 与 cs-power 等设置项走同一 scalable 缩放路径
    # 15:24 扩展模块 / 电源统计 / 日期时间 / 键盘 / 输入法 / 声音
    ("preferences/32", "cs-extensions"), ("apps/scalable", "cs-extensions"),
    ("apps/scalable", "gnome-power-statistics"),
    ("preferences/32", "cs-date-time"), ("apps/scalable", "cs-date-time"),
    ("preferences/32", "cs-keyboard"), ("apps/scalable", "cs-keyboard"),
    ("preferences/32", "cs-input-method"), ("apps/scalable", "cs-input-method"),
    ("preferences/32", "cs-sound"), ("apps/scalable", "cs-sound"),
    ("preferences/32", "preferences-desktop-sound"), ("apps/scalable", "preferences-desktop-sound"),
    ("preferences/32", "preferences-system-sound"), ("apps/scalable", "preferences-system-sound"),
]

# Cinnamon 分类图标按 Gtk.IconSize.BUTTON 渲染，PNG 不缩放会显示过大；
# 用 SVG 容器内嵌 ICO 最大帧原始 PNG，既保持最大像素又可正常缩放。
EMBED_SVG = {
    ("preferences/32", "cs-cat-admin"), ("apps/scalable", "cs-cat-admin"),
    ("devices/scalable", "cs-mouse"),  # scalable 目录 256px PNG 会按原尺寸显示，用 SVG 容器缩放
}


def svg_embed(png: bytes, size: int = 32) -> bytes:
    import base64
    im = Image.open(io.BytesIO(png))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="%d" height="%d" viewBox="0 0 %d %d">'
        '<image xlink:href="data:image/png;base64,%s" width="%d" height="%d"/></svg>\n'
        % (size, size, im.width, im.height,
           base64.b64encode(png).decode("ascii"), im.width, im.height)
    ).encode("utf-8")


def png_for_target(d: str, name: str, blob: dict) -> bytes:
    return blob[NAME_TO_ICO[name]]


def max_png(rel: str) -> bytes:
    p = os.path.join(HERE, *rel.split("/"))
    entries = icon_groups_from_ico(open(p, "rb").read())[0].entries
    best = max(entries, key=lambda e: e.width)
    png, _, _ = raw_icon_to_png(best.png_data)
    assert Image.open(io.BytesIO(png)).size == (best.width, best.height)
    return png, best.width


def collect_existing() -> set:
    out = subprocess.check_output(["git", "status", "--short"], cwd=REPO, text=True).splitlines()
    found = set()
    for l in out:
        if l.startswith("?? src/") and l.endswith(".png"):
            rel = l[3:][len("src/"):]
            d, n = os.path.split(rel)
            name = n[:-4]
            if name in NAME_TO_ICO:
                found.add((d, name))
    return found


def patch_local(targets: set, blob: dict):
    removed = 0
    for d, name in sorted(targets):
        base_src = os.path.join(REPO, "src", *d.split("/"))
        base_link = os.path.join(REPO, "links", *d.split("/"))
        os.makedirs(base_src, exist_ok=True)
        is_svg = (d, name) in EMBED_SVG
        payload = png_for_target(d, name, blob)
        if is_svg:
            payload = svg_embed(payload)
            old = os.path.join(base_src, name + ".png")
            if os.path.isfile(old):
                os.remove(old)
        with open(os.path.join(base_src, name + (".svg" if is_svg else ".png")), "wb") as fh:
            fh.write(payload)
        for base in (base_src, base_link):
            for ext in ((".png",) if is_svg else (".svg", ".SVG")):
                old = os.path.join(base, name + ext)
                if os.path.isfile(old):
                    os.remove(old)
                    removed += 1
    print("local: %d PNGs written (max pixel), %d old SVG removed" % (len(targets), removed))


def patch_remote(targets: set, blob: dict, sizes: dict):
    import paramiko
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    import getpass
    password = os.environ.get("WINICON_SSH_PASS") or getpass.getpass("SSH password: ")
    c.connect(REMOTE_HOST, REMOTE_PORT, REMOTE_USER, password, timeout=20)
    sftp = c.open_sftp()
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = REMOTE_THEME + ".bak." + ts
    _, out, _ = c.exec_command("cp -a %s %s && echo BACKUP_OK" % (REMOTE_THEME, bak))
    assert "BACKUP_OK" in out.read().decode(), "远程备份失败"
    print("remote backup:", bak)

    removed = 0
    for d, name in sorted(targets):
        rdir = REMOTE_THEME + "/" + d
        try:
            sftp.stat(rdir)
        except IOError:
            sftp.mkdir(rdir)
        is_svg = (d, name) in EMBED_SVG
        payload = png_for_target(d, name, blob)
        if is_svg:
            payload = svg_embed(payload)
            # 先删除可能已存在的同名软链接，避免写入被重定向
            for ext in (".svg", ".png"):
                try:
                    sftp.remove(rdir + "/" + name + ext)
                    removed += 1
                except IOError:
                    pass
        with sftp.open(rdir + "/" + name + (".svg" if is_svg else ".png"), "wb") as fh:
            fh.write(payload)
        if not is_svg:
            for ext in (".svg", ".SVG"):
                old = rdir + "/" + name + ext
                try:
                    sftp.stat(old)
                    sftp.remove(old)
                    removed += 1
                except IOError:
                    pass
    sftp.close()
    print("remote: %d PNGs written, %d old SVG removed" % (len(targets), removed))

    names = sorted({n for _, n in targets})
    script = """import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk
t = Gtk.IconTheme.new(); t.set_custom_theme('Win11-dark')
names = __NAMES__
ok = 0
for n in names:
    r = []
    for sz in (16, 32, 48):
        i = t.lookup_icon(n, sz, 0)
        if i:
            p = i.get_filename()
            tag = 'PNG' if p.endswith('.png') else 'SVG'
            if tag == 'PNG': ok += 1
            r.append('%d:%s' % (sz, tag))
        else: r.append('%d:MISS' % sz)
    print('%-28s %s' % (n, ' '.join(r)))
print('PNG_HITS', ok, '/', len(names)*3)
""".replace("__NAMES__", repr(names))
    cmd = "gtk-update-icon-cache -f -t %s && python3 - <<'PY'\n%sPY" % (REMOTE_THEME, script)
    _, out, err = c.exec_command(cmd, timeout=120)
    print(out.read().decode("utf-8", "replace"))
    e = err.read().decode("utf-8", "replace")
    if e.strip():
        print("STDERR:", e.strip()[:800])
    c.close()


if __name__ == "__main__":
    blob, sizes = {}, {}
    for k, rel in ICO.items():
        blob[k], sizes[k] = max_png(rel)
    print("ICO max sizes:", {k: sizes[k] for k in ICO})
    targets = collect_existing() | set(NEW_TARGETS)
    print("targets:", len(targets), "PNGs,", len({n for _, n in targets}), "names")
    patch_local(targets, blob)
    patch_remote(targets, blob, sizes)
