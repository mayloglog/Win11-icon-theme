#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按审核结果替换 11 项 Cinnamon 设置图标（Win10 ICO -> Linux PNG），本机 + 远程。"""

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

CONV_DIR = os.path.join(HERE, "converted")
REMOTE_HOST, REMOTE_PORT, REMOTE_USER = "192.168.2.92", 22, "may"
# 密码不入库：部署时从环境变量 WINICON_SSH_PASS 读取，未设置则交互式输入
REMOTE_THEME = "/home/may/.local/share/icons/Win11-dark"

# (审核项名称, Win10 ICO 相对路径, Linux 图标名)
SELECTION = [
    ("特效", "imageres.dll.mun/imageres.dll_g0845.ico", "cs-desktop-effects"),
    ("选择字体", "imageres.dll.mun/imageres.dll_g1114.ico", "cs-fonts"),
    ("主题", "other-mun/themecpl.dll/themecpl.dll_g0001.ico", "cs-themes"),
    ("窗口", "imageres.dll.mun/imageres.dll_g1966.ico", "cs-windows"),
    ("辅助功能", "imageres.dll.mun/imageres.dll_g0820.ico", "cs-universal-access"),
    ("工作区", "imageres.dll.mun/imageres.dll_g1982.ico", "cs-workspaces"),
    ("扩展模块", "imageres.dll.mun/imageres.dll_g1026.ico", "cs-extensions"),
    ("热区", "imageres.dll.mun/imageres.dll_g2230.ico", "cs-overview"),
    ("日期和时间", "imageres.dll.mun/imageres.dll_g1082.ico", "cs-date-time"),
    ("常规", "imageres.dll.mun/imageres.dll_g1058.ico", "cs-general"),
    ("电源管理", "other-mun/powercpl.dll/powercpl.dll_g0007.ico", "cs-power"),
]

# 在本地仓库除 preferences/32 外还存在 apps/scalable 的图标名
APPS_SCALABLE = {
    "cs-fonts", "cs-themes", "cs-windows", "cs-extensions",
    "cs-overview", "cs-date-time", "cs-general", "cs-power",
}


def load_sizes(rel: str) -> dict:
    p = os.path.join(HERE, *rel.split("/"))
    entries = icon_groups_from_ico(open(p, "rb").read())[0].entries
    sizes = {}
    for e in entries:
        png, _, _ = raw_icon_to_png(e.png_data)
        im = Image.open(io.BytesIO(png)).convert("RGBA")
        sizes[e.width] = im
    assert sizes, rel
    tag = os.path.splitext(os.path.basename(rel))[0]
    out = os.path.join(CONV_DIR, tag)
    os.makedirs(out, exist_ok=True)
    for sz, im in sorted(sizes.items()):
        im.save(os.path.join(out, "%dpx.png" % sz))
    return sizes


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


def build_plan() -> dict:
    plan = {}
    for label, rel, name in SELECTION:
        sizes = load_sizes(rel)
        dirs = ["preferences/32"]
        if name in APPS_SCALABLE:
            dirs.append("apps/scalable")
        for d in dirs:
            sz = 256 if d.endswith("scalable") else int(d.split("/")[-1])
            plan[(d, name)] = png_for(sizes, sz)
        print("%-14s %-22s -> %s (%s, %s)" % (label, name, os.path.basename(rel), "px".join(map(str, sorted(sizes))), ", ".join(dirs)))
    return plan


def patch_local(plan: dict):
    removed = 0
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
                    removed += 1
    print("local patched: %d PNGs, removed %d old SVG entries" % (len(plan), removed))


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
        with sftp.open(rdir + "/" + name + ".png", "wb") as fh:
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

    names = sorted({n for _, _, n in SELECTION})
    script = """import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk
t = Gtk.IconTheme.new(); t.set_custom_theme('Win11-dark')
names = __NAMES__
ok = 0
for n in names:
    r = []
    for sz in (16, 22, 32, 48):
        info = t.lookup_icon(n, sz, 0)
        if info:
            p = info.get_filename()
            tag = 'PNG' if p.endswith('.png') else 'SVG'
            if tag == 'PNG': ok += 1
            r.append('%d:%s' % (sz, tag))
        else:
            r.append('%d:MISS' % sz)
    print('%-22s %s' % (n, ' '.join(r)))
print('PNG_HITS', ok, '/', len(names)*4)
""".replace("__NAMES__", repr(names))
    cmd = "gtk-update-icon-cache -f -t %s && python3 - <<'PY'\n%sPY" % (REMOTE_THEME, script)
    _, out, err = c.exec_command(cmd, timeout=120)
    print(out.read().decode("utf-8", "replace"))
    e = err.read().decode("utf-8", "replace")
    if e.strip():
        print("STDERR:", e.strip()[:1000])
    c.close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        wanted = set(sys.argv[1:])
        SELECTION[:] = [x for x in SELECTION if x[2] in wanted]
        assert SELECTION, "无匹配图标名: %s" % ", ".join(sorted(wanted))
    plan = build_plan()
    patch_local(plan)
    patch_remote(plan)
