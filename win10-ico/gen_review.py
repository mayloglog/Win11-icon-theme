#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 Cinnamon 系统设置各项的 Win10 图标推荐审核页。"""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))

def I(g):
    return "imageres.dll.mun/imageres.dll_g%s.ico" % g
def S(g):
    return "shell32.dll.mun/shell32.dll_g%s.ico" % g
def O(lib, g):
    return "other-mun/%s/%s_g%s.ico" % (lib, lib, g)

# (分组, 名称, 推荐图标, 推荐理由, 备选图标)
ITEMS = [
 ("外观","背景", O("themecpl.dll","0001"), "Win10 主题/壁纸设置", I("0613")),
 ("外观","特效", I("0845"), "彩色显示效果", I("2616")),
 ("外观","选择字体", I("1114"), "A 字母文档", O("cttune.exe","0001")),
 ("外观","主题", O("themecpl.dll","0001"), "主题配色面板", I("0621")),

 ("首选项","菜单操作", S("0001"), "列表/菜单项", I("1447")),
 ("首选项","常规", O("dsuiext.dll","0023"), "蓝色齿轮（通用设置）", S("2412")),
 ("首选项","窗口", I("1966"), "四窗格窗口", I("1010")),
 ("首选项","辅助功能", O("accessibilitycpl.dll","0001"), "Win10 轻松使用（人物圆环）", O("Magnify.exe","0001")),
 ("首选项","工作区", I("1982"), "多窗口平铺", I("1974")),
 ("首选项","开机自启动程序", S("0488"), "电源按钮", I("0820")),
 ("首选项","扩展模块", I("1026"), "彩色模块方块", I("2350")),
 ("首选项","面板", I("1966"), "多窗格布局", I("0920")),
 ("首选项","面板小工具", I("0920"), "顶部面板条", I("1982")),
 ("首选项","默认应用程序", I("0597"), "文档+齿轮", I("0589")),
 ("首选项","屏幕保护程序", I("0629"), "风景画屏保", I("0845")),
 ("首选项","热区", I("2230"), "四角/箭头触发", I("0920")),
 ("首选项","日期和时间", I("1082"), "时钟+日历", I("2038")),
 ("首选项","手势", S("0306"), "手指操作", S("0850")),
 ("首选项","输入法", I("1114"), "字符/字体输入", O("intl.cpl","0001")),
 ("首选项","通知", O("ActionCenterCPL.dll","0001"), "Win10 操作中心气泡", O("ActionCenterCPL.dll","0005")),
 ("首选项","夜灯", I("2593"), "太阳（色温）", O("powercpl.dll","0035")),
 ("首选项","隐私", O("wscui.cpl","0001"), "安全盾牌", I("0661")),
 ("首选项","语言", O("intl.cpl","0001"), "地球+时钟（区域语言）", I("2030")),
 ("首选项","在线账户", O("authui.dll","0001"), "显示器+地球账户", I("2700")),
 ("首选项","账号详情", I("1812"), "单人头像", O("authui.dll","0003")),
 ("首选项","桌面", I("1018"), "蓝色桌面", I("0986")),
 ("首选项","桌面小工具", I("1026"), "彩色小组件", I("1982")),

 ("硬件","磁盘", S("0124"), "硬盘", I("2510")),
 ("硬件","打印机", O("compstui.dll","0022"), "打印机+设置齿轮", I("0477")),
 ("硬件","电源管理", O("powercpl.dll","0001"), "绿色电池", O("powercpl.dll","0004")),
 ("硬件","绘图板", I("0994"), "绘图板/演示板", O("mspaint.exe","0001")),
 ("硬件","键盘", S("1032"), "蓝色键盘", I("0920")),
 ("硬件","蓝牙", S("2181"), "无线设备信号", O("DevicePairing.dll","0001")),
 ("硬件","色彩", O("colorui.dll","0062"), "色三角校准", O("colorui.dll","0066")),
 ("硬件","声音", O("mmsys.cpl","0009"), "扬声器", O("SndVolSSO.dll","0001")),
 ("硬件","鼠标和触摸板", O("main.cpl","0017"), "鼠标", I("1548")),
 ("硬件","网络", O("netshell.dll","0018"), "显示器+地球", O("WlanMM.dll","0051")),
 ("硬件","系统信息", O("sysdm.cpl","0001"), "系统属性", O("Taskmgr.exe","0001")),
 ("硬件","显示", O("dccw.exe","0001"), "显示器校准", I("0977")),
 ("硬件","Thunderbolt", I("2581"), "无专用闪电图标，以高速信号条近似", S("2181")),

 ("系统管理","登录窗口", O("authui.dll","0001"), "账户认证", I("0320")),
 ("系统管理","防火墙", O("FirewallControlPanel.dll","0011"), "防火墙盾牌", I("0661")),
 ("系统管理","驱动管理", O("newdev.dll","0003"), "设备检测/驱动", I("0960")),
 ("系统管理","软件源", O("appwiz.cpl","0052"), "程序安装/更新", O("appwiz.cpl","0001")),
 ("系统管理","系统管理", S("2412"), "蓝色设置齿轮", O("dsuiext.dll","0027")),
 ("系统管理","用户", I("1724"), "双人头像（已应用）", I("1812")),
 ("系统管理","指纹", O("Vault.dll","0001"), "无专用指纹图标，以安全保险箱近似", I("2599")),
]

rows = []
for group, name, main, why, alt in ITEMS:
    assert os.path.isfile(os.path.join(HERE, *main.split("/"))), main
    assert os.path.isfile(os.path.join(HERE, *alt.split("/"))), alt
    rows.append({"group": group, "name": name, "main": main, "why": why, "alt": alt})

with open(os.path.join(HERE, "review-data.js"), "w", encoding="utf-8") as f:
    f.write("window.REVIEW_ITEMS = ")
    json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))
    f.write(";\n")

page = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cinnamon 设置项 Win10 图标推荐审核</title><style>
:root{--bg:#f6f7f9;--card:#fff;--line:#e3e6ec;--fg:#1f2430;--muted:#6b7280;--accent:#2563eb}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 "Segoe UI",system-ui,sans-serif}
header{position:sticky;top:0;background:var(--card);border-bottom:1px solid var(--line);padding:12px 20px;z-index:5}
h1{margin:0 0 8px;font-size:17px}.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
input,select,button{font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:#fff;color:var(--fg)}
button{cursor:pointer}button.primary{background:var(--accent);color:#fff;border-color:var(--accent)}
.meta{margin-left:auto;color:var(--muted);font-size:12px}
main{padding:14px 20px 40px}table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden}
th,td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:#fafbfd;font-size:12px;color:var(--muted);position:sticky;top:92px}
tr.sel{background:#eff6ff}.grp{font-size:11px;color:var(--muted);background:#f1f3f6;padding:1px 6px;border-radius:4px}
.cell{display:flex;align-items:center;gap:9px}.cell img{width:44px;height:44px;object-fit:contain;background:linear-gradient(45deg,#fafafa 25%,#f0f2f5 25%,#f0f2f5 50%,#fafafa 50%,#fafafa 75%,#f0f2f5 75%);background-size:12px 12px;border-radius:5px}
.path{font:11px/1.35 Consolas,monospace;color:var(--muted);word-break:break-all}.why{font-size:11px;color:var(--muted)}
button.pick{font-size:11px;padding:3px 7px}
</style></head><body>
<header><h1>Cinnamon 系统设置项 → Win10 图标推荐审核 <span id="stat" class="meta"></span></h1>
<div class="bar"><input id="q" type="search" placeholder="搜索设置项或图标路径"><select id="grp"><option value="">全部分组</option></select>
<button id="allBtn">全选推荐</button><button id="clearBtn">清空</button><button id="copyBtn" class="primary">复制已选清单（名称 → 路径）</button><button id="dlBtn">导出审核结果</button>
<span id="selStat" class="meta"></span></div></header>
<main><table><thead><tr><th style="width:36px">选</th><th style="width:130px">设置项</th><th style="width:46%">推荐图标</th><th>备选图标</th></tr></thead><tbody id="tb"></tbody></table></main>
<script src="review-data.js"></script><script>
const data=window.REVIEW_ITEMS||[], chosen=new Map();
const $=id=>document.getElementById(id);
[...new Set(data.map(r=>r.group))].forEach(g=>{let o=document.createElement('option');o.value=g;o.textContent=g;$('grp').appendChild(o)});
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function render(){
 const q=$('q').value.trim().toLowerCase(), g=$('grp').value;
 const list=data.filter(r=>(!g||r.group===g)&&(!q||(r.name+' '+r.main+' '+r.alt+' '+r.why).toLowerCase().includes(q)));
 $('stat').textContent=`共 ${data.length} 项，显示 ${list.length} 项`;
 $('tb').innerHTML=list.map(r=>{
  const key=r.name, c=chosen.get(key)||r.main;
  return `<tr class="${chosen.has(key)?'sel':''}"><td><input type="checkbox" data-k="${esc(key)}" ${chosen.has(key)?'checked':''}></td>
  <td><span class="grp">${esc(r.group)}</span><br><b>${esc(r.name)}</b></td>
  <td><div class="cell"><img src="${encodeURI(c)}" loading="lazy"><div><div><button class="pick" data-k="${esc(key)}" data-p="${esc(r.main)}">推荐</button> <button class="pick" data-k="${esc(key)}" data-p="${esc(r.alt)}">备选</button></div><div class="path">${esc(c)}</div><div class="why">${esc(r.why)}</div></div></div></td>
  <td><div class="cell"><img src="${encodeURI(r.alt)}" loading="lazy"><div><div class="path">${esc(r.alt)}</div><div class="why">点击左侧「备选」切换</div></div></div></td></tr>`;
 }).join('');
 $('tb').querySelectorAll('input[type=checkbox]').forEach(el=>el.onchange=()=>{el.checked?chosen.set(el.dataset.k,chosen.get(el.dataset.k)||data.find(x=>x.name===el.dataset.k).main):chosen.delete(el.dataset.k);render()});
 $('tb').querySelectorAll('button.pick').forEach(el=>el.onclick=()=>{chosen.set(el.dataset.k,el.dataset.p);render()});
 $('selStat').textContent=`已选 ${chosen.size} 项`;
}
function summary(){return data.filter(r=>chosen.has(r.name)).map(r=>`${r.name} -> ${chosen.get(r.name)}`).join('\\n')}
$('q').oninput=render;$('grp').onchange=render;
$('allBtn').onclick=()=>{data.forEach(r=>chosen.set(r.name,chosen.get(r.name)||r.main));render()};
$('clearBtn').onclick=()=>{chosen.clear();render()};
$('copyBtn').onclick=()=>navigator.clipboard.writeText(summary());
$('dlBtn').onclick=()=>{let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([summary()],{type:'text/plain;charset=utf-8'}));a.download='settings-icon-review.txt';a.click()};
render();
</script></body></html>"""
open(os.path.join(HERE, "review-settings.html"), "w", encoding="utf-8").write(page)
print("rows", len(rows), "-> review-settings.html")
