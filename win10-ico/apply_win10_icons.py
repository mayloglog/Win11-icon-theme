#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""将选定的 Win10 ICO 转成 Linux PNG 并替换到本机工程与远程主题。"""

from __future__ import annotations

import io
import os
import sys
from datetime import datetime

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from pe_icons import icon_groups_from_ico, raw_icon_to_png

ICO_DIR = os.path.join(HERE, "imageres.dll.mun")
CONV_DIR = os.path.join(HERE, "converted")
REMOTE_HOST, REMOTE_PORT, REMOTE_USER = "192.168.2.92", 22, "may"
# 密码不入库：部署时从环境变量 WINICON_SSH_PASS 读取，未设置则交互式输入
REMOTE_THEME = "/home/may/.local/share/icons/Win11-dark"

# Win10 imageres.dll.mun 组 ID -> 语义图标名
ICON_MAP = {
    "0009": ["folder", "folder-open"],                                    # 黄色文件夹（打开）
    "0176": ["preferences-desktop", "preferences-system", "gnome-settings"],  # 设置
    "0477": ["printer"],                                                  # 打印机
    "1724": ["system-users", "user-identity", "mintsysadm-users", "cs-user-accounts"],  # 用户
    "2700": ["mintbackup", "preferences-system-backup"],                  # 备份工具
    "1342": ["utilities-system-monitor", "gnome-system-monitor",
             "org.gnome.SystemMonitor", "deepin-system-monitor"],         # 任务管理器
}
CATEGORY = {
    "folder": "places", "folder-open": "places", "user-identity": "places",
    "printer": "devices",
}
DIR_SIZES = {
    "places": ["16", "22", "24", "scalable"],
    "devices": ["16", "22", "24", "32", "scalable"],
    "apps": ["22", "32", "scalable"],
    "actions": ["16", "22", "24", "32"],
    "preferences": ["22", "32"],
}
EXTRA_DIRS = {
    "preferences-desktop": ["actions/16", "preferences/32"],
    "preferences-system": ["actions/16", "preferences/32"],
    "system-users": ["actions/16", "actions/22", "actions/24", "actions/32", "preferences/32"],
    "user-identity": ["actions/16", "actions/22", "actions/24"],
    "preferences-system-backup": ["preferences/32"],
    "cs-user-accounts": ["preferences/32"],
}


def load_sources() -> dict:
    """每个组 ID -> {size: RGBA Image}。"""
    out = {}
    for gid in ICON_MAP:
        p = os.path.join(ICO_DIR, "imageres.dll_g%s.ico" % gid)
        entries = icon_groups_from_ico(open(p, "rb").read())[0].entries
        sizes = {}
        for e in entries:
            png, _, _ = raw_icon_to_png(e.png_data)
            im = Image.open(io.BytesIO(png)).convert("RGBA")
            sizes[e.width] = im
        out[gid] = sizes
        os.makedirs(os.path.join(CONV_DIR, "g" + gid), exist_ok=True)
        for sz, im in sorted(sizes.items()):
            im.save(os.path.join(CONV_DIR, "g" + gid, "%dpx.png" % sz))
    return out


def png_for(sizes: dict, target: int) -> bytes:
    if target in sizes:
        src = sizes[target]
    else:
        bigger = [s for s in sizes if s >= target]
        src = sizes[min(bigger)] if bigger else sizes[max(sizes)]
        if src.size != (target, target):
            src = src.resize((target, target), Image.LANCZOS)
    buf = io.BytesIO()
    src.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def targets(sources: dict) -> dict:
    """(rel_dir, name) -> PNG bytes。"""
    plan = {}
    for gid, names in ICON_MAP.items():
        sizes = sources[gid]
        for name in names:
            cat = CATEGORY.get(name, "apps")
            dirs = [cat + "/" + d for d in DIR_SIZES[cat]] + EXTRA_DIRS.get(name, [])
            for d in dirs:
                sz = 256 if d.endswith("scalable") else int(d.split("/")[-1])
                plan[(d, name)] = png_for(sizes, sz)
    return plan


def patch_local(plan: dict):
    changed = 0
    for (d, name), data in plan.items():
        src_dir = os.path.join(REPO, "src", *d.split("/"))
        link_dir = os.path.join(REPO, "links", *d.split("/"))
        os.makedirs(src_dir, exist_ok=True)
        with open(os.path.join(src_dir, name + ".png"), "wb") as fh:
            fh.write(data)
        for base in (src_dir, link_dir):
            for ext in (".svg", ".SVG"):
                old = os.path.join(base, name + ext)
                if os.path.isfile(old):
                    os.remove(old)
                    changed += 1
    print("local patched: %d PNGs, removed %d old SVG entries" % (len(plan), changed))


def patch_remote(plan: dict):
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

    removed = []
    for (d, name), data in plan.items():
        rdir = REMOTE_THEME + "/" + d
        try:
            sftp.stat(rdir)
        except IOError:
            sftp.mkdir(rdir)
        target = rdir + "/" + name + ".png"
        with sftp.open(target, "wb") as fh:
            fh.write(data)
        for ext in (".svg", ".SVG"):
            old = rdir + "/" + name + ext
            try:
                sftp.stat(old)
                sftp.remove(old)
                removed.append(old.replace(REMOTE_THEME + "/", ""))
            except IOError:
                pass
    sftp.close()
    print("remote installed: %d PNGs, removed %d old SVGs" % (len(plan), len(removed)))

    # 刷新缓存并做 GTK 查找校验
    cmd = "gtk-update-icon-cache -f -t %s && python3 - <<'PY'\n" % REMOTE_THEME
    cmd += """import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk
t = Gtk.IconTheme.get_default()
t.set_custom_theme('Win11-dark')
names = __NAMES__
ok = 0
for n in names:
    for sz in (16, 32, 48, 64):
        info = t.lookup_icon(n, sz, 0)
        if info:
            p = info.get_filename()
            tag = 'PNG' if p.endswith('.png') else 'SVG'
            if tag == 'PNG': ok += 1
            print('%-28s %2d -> %s [%s]' % (n, sz, p.replace('/home/may/.local/share/icons/Win11-dark/',''), tag))
        else:
            print('%-28s %2d -> MISS' % (n, sz))
print('PNG_HITS', ok)
PY""".replace("__NAMES__", repr(sorted({n for names in ICON_MAP.values() for n in names})))
    _, out, err = c.exec_command(cmd, timeout=120)
    print(out.read().decode("utf-8", "replace"))
    e = err.read().decode("utf-8", "replace")
    if e.strip():
        print("STDERR:", e.strip()[:1000])
    c.close()


if __name__ == "__main__":
    sources = load_sources()
    plan = targets(sources)
    patch_local(plan)
    patch_remote(plan)
