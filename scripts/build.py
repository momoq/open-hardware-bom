#!/usr/bin/env python3
"""Regenerate index.html and data/parts.csv from data/parts.json + data/projects.json.

Standard library only. Data is embedded into index.html so the page works
both on GitHub Pages and opened as a local file (file://), where fetch()
of local JSON would be blocked.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    with open(ROOT / "data" / name, encoding="utf-8") as f:
        return json.load(f)


def validate(parts, projects):
    errors = []
    slugs = [p["slug"] for p in parts]
    if len(slugs) != len(set(slugs)):
        errors.append("duplicate part slugs")
    for p in parts:
        if p["priceLow"] is None and p["priceKind"] != "unverified":
            errors.append(f"{p['name']}: null price but kind={p['priceKind']}")
        if p["priceLow"] is not None and p["priceHigh"] is not None and p["priceLow"] > p["priceHigh"]:
            errors.append(f"{p['name']}: priceLow > priceHigh")
        if p["verified"] and not p["sourceUrl"]:
            errors.append(f"{p['name']}: verified but no sourceUrl")
        if p["image"] and not (ROOT / p["image"]).exists():
            errors.append(f"{p['name']}: image missing {p['image']}")
    known = set(slugs)
    for proj in projects["externalProjects"]:
        for slug in proj["parts"]:
            if slug not in known:
                errors.append(f"{proj['name']}: unknown part slug {slug}")
    # BOM closure: every part named in an example BOM must exist in parts.json
    names = {p["name"] for p in parts}
    for ex in projects["examples"]:
        for row in ex["bom"]:
            if row["name"] not in names:
                errors.append(f"{ex['title']}: BOM part not in parts.json: {row['name']}")
    return errors


def write_csv(parts):
    cols = ["id", "name", "slug", "category", "group", "spec", "priceLow", "priceHigh",
            "currency", "priceKind", "verified", "kindLabel", "sourceLabel", "sourceUrl",
            "checkedAt", "note", "image"]
    with open(ROOT / "data" / "parts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for p in parts:
            w.writerow({c: p.get(c) for c in cols})


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>开源硬件价格检索 · Open Hardware BOM</title>
<meta name="description" content="开源硬件零件价格库：开发板、传感器、显示、音频、机器人、智能家居到高端 AI 硬件，带实拍图、规格与价格来源；整机 BOM 示例与 AI 硬件 DIY 项目索引。">
<script>
// 主题预置：避免首屏闪烁。偏好 light/dark/system，默认 system。
(function(){try{var p=localStorage.getItem("ohb-theme")||"system";
var dark=p==="dark"||(p==="system"&&matchMedia("(prefers-color-scheme: dark)").matches);
document.documentElement.dataset.theme=dark?"dark":"light";
document.documentElement.dataset.themePref=p;}catch(e){}})();
</script>
<style>
:root{
  --topbar-h:61px;
  --bg:#f4f6f5;--surface:#fff;--surface2:#eef2f0;--ink:#16211c;--muted:#52625a;
  --line:#d9e1dc;--accent:#0b7a6e;--accent-ink:#fff;--accent-soft:#e0f2ee;
  --amber:#9a5b00;--amber-soft:#fdf0d7;--red:#b3261e;--red-soft:#fdecea;
  --blue:#1d4ed8;--blue-soft:#e3ebfd;--imgbg:#fbfcfb;--shadow:0 1px 2px rgba(20,40,32,.05);
  --shadow-hover:0 8px 24px rgba(20,40,32,.12);--radius:14px;
}
html[data-theme="dark"]{
  --bg:#0e1316;--surface:#171e23;--surface2:#1f282f;--ink:#edf3f0;--muted:#a9bab1;
  --line:#2a363e;--accent:#2dd4bf;--accent-ink:#06231f;--accent-soft:#123b35;
  --amber:#fbbf24;--amber-soft:#3a2c07;--red:#f87171;--red-soft:#3d1714;
  --blue:#93c5fd;--blue-soft:#1b2c4d;--imgbg:#f4f6f5;--shadow:none;
  --shadow-hover:0 8px 24px rgba(0,0,0,.45);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",system-ui,sans-serif;
  line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:var(--accent)}
button,input,select{font:inherit;color:inherit}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:6px}
.wrap{max-width:1280px;margin:0 auto;padding:0 18px 64px}

/* ---------- 顶栏 ---------- */
.topbar{position:sticky;top:0;z-index:50;background:var(--bg);
  backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.topbar-in{max-width:1280px;margin:0 auto;padding:6px 18px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.brand{font-weight:800;font-size:17px;color:var(--ink);text-decoration:none;white-space:nowrap}
.brand i{color:var(--accent);font-style:normal}
.topnav{display:flex;gap:4px;margin-right:auto}
.topnav a{color:var(--muted);text-decoration:none;font-size:14px;padding:8px 10px;border-radius:8px;min-height:40px;display:inline-flex;align-items:center}
.topnav a:hover{background:var(--surface2);color:var(--ink)}
.topbtn{white-space:nowrap;flex:none;display:inline-flex;align-items:center;gap:6px;min-height:36px;padding:6px 12px;border-radius:10px;
  border:1px solid var(--line);background:var(--surface);color:var(--ink);text-decoration:none;font-size:14px;font-weight:600}
.topbtn:hover{border-color:var(--accent);color:var(--accent)}
.deploy{position:relative}
.deploy summary{list-style:none;cursor:pointer}
.deploy summary::-webkit-details-marker{display:none}
.deploy-menu{position:absolute;right:0;top:calc(100% + 8px);min-width:220px;background:var(--surface);
  border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow-hover);padding:8px;z-index:60}
.deploy-menu a{display:flex;justify-content:space-between;gap:12px;padding:10px 12px;border-radius:8px;
  color:var(--ink);text-decoration:none;font-size:14px;min-height:40px;align-items:center}
.deploy-menu a:hover{background:var(--surface2)}
.deploy-menu small{color:var(--muted)}
.seg{flex:none;display:inline-flex;background:var(--surface2);border:1px solid var(--line);border-radius:11px;padding:3px;gap:2px}
.seg button{border:0;background:transparent;color:var(--muted);padding:5px 10px;border-radius:8px;
  cursor:pointer;font-size:13px;min-height:30px;white-space:nowrap;font-weight:600}
.seg button[aria-pressed="true"]{background:var(--surface);color:var(--ink);box-shadow:var(--shadow)}

/* ---------- 头部 ---------- */
.hero{padding:10px 0 2px}
h1{font-size:clamp(22px,3vw,28px);margin:0 0 4px;letter-spacing:-.01em}
.sub{color:var(--muted);max-width:820px;margin:0;line-height:1.75}
.stats{display:flex;gap:8px;flex-wrap:nowrap;overflow-x:auto;margin:10px 0 2px;padding-bottom:2px;scrollbar-width:none}
.hero .sub,h1+p.sub{display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden;line-height:1.5;font-size:14px;max-width:none}
.stat{flex:1 0 auto;display:flex;align-items:baseline;gap:6px;white-space:nowrap;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:6px 12px;box-shadow:var(--shadow)}
.stat b{font-size:17px;display:inline;line-height:1.2;font-variant-numeric:tabular-nums}
.stat span{font-size:12px;color:var(--muted)}
h2{font-size:22px;margin:42px 0 6px;scroll-margin-top:76px}
h3.cat{font-size:16px;margin:26px 0 12px;color:var(--muted)}

/* ---------- 布局：筛选栏 + 主区 ---------- */
.layout{display:grid;grid-template-columns:260px 1fr;gap:18px;align-items:start;margin-top:8px}
aside.filters{position:sticky;top:calc(var(--topbar-h) + 11px);z-index:30;max-height:calc(100dvh - var(--topbar-h) - 23px);overflow-y:auto;overscroll-behavior:contain;scrollbar-gutter:stable;background:var(--surface);border:1px solid var(--line);
  border-radius:var(--radius);padding:12px;box-shadow:var(--shadow)}
.filters h3{font-size:13px;margin:12px 0 6px;color:var(--muted);letter-spacing:.04em}
.filters h3:first-child{margin-top:0}
.fbtn{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;line-height:1.45;overflow-wrap:anywhere;width:100%;text-align:left;
  border:0;background:transparent;padding:6px 10px;border-radius:9px;cursor:pointer;font-size:14px;min-height:34px;color:var(--ink)}
.fbtn:hover{background:var(--surface2)}
.fbtn[aria-pressed="true"]{background:var(--accent-soft);color:var(--accent);font-weight:700}
.fbtn .n{flex:none;padding-top:2px;font-size:12px;color:var(--muted);font-variant-numeric:tabular-nums}
.fbtn[aria-pressed="true"] .n{color:var(--accent)}
.chips{display:flex;flex-wrap:wrap;gap:7px}
.chip{border:1px solid var(--line);background:var(--surface);color:var(--muted);border-radius:999px;
  padding:6px 11px;font-size:13px;cursor:pointer;min-height:34px;font-weight:600}
.chip:hover{border-color:var(--accent);color:var(--accent)}
.chip[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}
.clearbtn{width:100%;margin-top:18px;min-height:42px;border-radius:10px;border:1px dashed var(--line);
  background:transparent;color:var(--muted);cursor:pointer;font-size:14px}
.clearbtn:hover{color:var(--red);border-color:var(--red)}
.filter-toggle{display:none}

/* ---------- 工具栏 ---------- */
.toolbar{position:sticky;top:var(--topbar-h);z-index:45;background:var(--bg);border-bottom:1px solid var(--line);
  backdrop-filter:blur(10px);padding:6px 0;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.search{flex:1;min-width:200px;position:relative}
.search input{width:100%;min-height:40px;padding:8px 14px 8px 38px;border:1px solid var(--line);
  border-radius:12px;background:var(--surface);font-size:15px;box-shadow:var(--shadow)}
.search input::placeholder{color:var(--muted)}
.search svg{position:absolute;left:13px;top:50%;transform:translateY(-50%);color:var(--muted);pointer-events:none}
.toolbar select{min-height:40px;padding:8px 10px;border:1px solid var(--line);border-radius:12px;
  background:var(--surface);font-size:14px;box-shadow:var(--shadow)}
.count{color:var(--muted);font-size:13px;margin:6px 0 8px;font-variant-numeric:tabular-nums}
.count b{color:var(--ink)}

/* ---------- 零件卡片（网格） ---------- */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(228px,1fr));gap:12px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;
  display:flex;flex-direction:column;box-shadow:var(--shadow);transition:transform .16s ease,box-shadow .16s ease,border-color .16s ease}
.card:hover{transform:translateY(-3px);box-shadow:var(--shadow-hover);border-color:var(--accent)}
.thumb{background:var(--imgbg);height:108px;flex:none;display:flex;align-items:center;justify-content:center;padding:4px}
.thumb img{width:100%;height:100%;object-fit:contain}
.noimg{color:#7a8a81;font-size:13px;text-align:center}
.cbody{padding:8px 10px 9px;display:flex;flex-direction:column;gap:3px;flex:1}
.name{font-weight:700;font-size:15px;line-height:1.35;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.spec{color:var(--muted);font-size:13px;line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;
  -webkit-box-orient:vertical;overflow:hidden;min-height:0}
.price{font-size:18px;font-weight:800;color:var(--accent);font-variant-numeric:tabular-nums;line-height:1.25}
.price.none{color:var(--amber);font-size:16px}
.tags{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.tag{font-size:11px;font-weight:700;padding:3px 8px;border-radius:999px;background:var(--surface2);color:var(--muted)}
.tag.ver{background:var(--accent-soft);color:var(--accent)}
.tag.ref{background:var(--blue-soft);color:var(--blue)}
.tag.warn{background:var(--amber-soft);color:var(--amber)}
.tag.cat{font-weight:600}
.tag.date,.card .meta .date{display:none}
.note{font-size:12px;color:var(--muted);line-height:1.5;display:-webkit-box;-webkit-line-clamp:1;
  -webkit-box-orient:vertical;overflow:hidden}
.src{margin-top:auto;padding-top:4px;justify-content:flex-end;font-size:12px;color:var(--muted);display:flex;justify-content:space-between;gap:8px;align-items:center}
.src a{color:var(--accent);text-decoration:none;font-weight:600;white-space:nowrap}
.src a:hover{text-decoration:underline}

/* ---------- 紧凑列表视图 ---------- */
.grid.list{grid-template-columns:1fr;gap:8px}
.grid.list .card{flex-direction:row;align-items:stretch}
.grid.list .thumb{width:96px;flex:0 0 96px;height:auto;min-height:104px;padding:8px}
.grid.list .cbody{display:grid;grid-template-columns:1.4fr 1.6fr auto;gap:4px 18px;align-items:center;padding:10px 16px}
.grid.list .name{grid-column:1}
.grid.list .spec{grid-column:2;grid-row:1;min-height:0;-webkit-line-clamp:2}
.grid.list .price{grid-column:3;grid-row:1;text-align:right;font-size:19px}
.grid.list .tags{grid-column:1}
.grid.list .note{display:none}
.grid.list .src{grid-column:2/4;margin:0;padding:0;justify-content:flex-end;gap:16px}

/* ---------- 项目区 ---------- */
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.proj,.ext{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  padding:16px;box-shadow:var(--shadow);transition:transform .16s ease,box-shadow .16s ease,border-color .16s ease}
.proj:hover,.ext:hover{transform:translateY(-2px);box-shadow:var(--shadow-hover);border-color:var(--accent)}
.proj-head{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.proj .total{font-weight:800;color:var(--accent);white-space:nowrap;font-variant-numeric:tabular-nums}
.bom{list-style:none;margin:10px 0 4px;padding:0;font-size:13px}
.bom li{display:flex;justify-content:space-between;gap:12px;padding:4px 0;border-top:1px dashed var(--line);color:var(--muted)}
.bom li b{color:var(--ink);font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}
.meta{font-size:12px;color:var(--muted);line-height:1.7}
.ext a.title{color:var(--ink);font-weight:700;text-decoration:none;font-size:15px}
.ext a.title:hover{color:var(--accent)}
.lic{font-size:11px;font-weight:700;padding:3px 8px;border-radius:999px;background:var(--accent-soft);color:var(--accent)}
.lic.copyleft{background:var(--amber-soft);color:var(--amber)}
.lic.noncom{background:var(--red-soft);color:var(--red)}
.lic.unknown{background:var(--surface2);color:var(--muted)}
.stars{color:var(--amber);letter-spacing:2px;font-size:13px}
.empty{color:var(--muted);padding:40px 0;text-align:center}
.sim-badge{display:inline-block;font-size:11px;font-weight:700;padding:3px 8px;border-radius:999px;background:var(--surface2);color:var(--muted)}
.sim-badge.pass{background:var(--accent-soft);color:var(--accent)}
.sim-badge.mid{background:var(--amber-soft);color:var(--amber)}
.flow{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:16px}
.flow .step{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px;box-shadow:var(--shadow)}
.flow .step b{color:var(--accent)}
.flow .who{font-size:12px;color:var(--muted);margin:6px 0}
.gate{margin-top:16px;padding:12px 16px;border:1px solid var(--amber);background:var(--amber-soft);border-radius:var(--radius);font-size:14px}
.simtable{width:100%;border-collapse:collapse;margin-top:16px;font-size:14px}
.simtable th,.simtable td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
.stages{display:flex;gap:4px;flex-wrap:wrap;margin:8px 0}
.stages span{font-size:11px;padding:3px 8px;border-radius:999px;background:var(--surface2);color:var(--muted)}
.stages span.done{background:var(--accent-soft);color:var(--accent);font-weight:700}
.stages span.pending{background:var(--amber-soft);color:var(--amber);font-weight:700}
footer{margin-top:52px;border-top:1px solid var(--line);padding-top:18px;color:var(--muted);font-size:13px;line-height:1.85}
footer a{color:var(--accent)}

/* ---------- 移动端 ---------- */
@media (max-width:900px){
  .layout{grid-template-columns:1fr}
  aside.filters{position:static;display:none}
  aside.filters.open{display:block;max-height:70vh;overflow-y:auto;overscroll-behavior:contain}
  .filters .chips{flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px;scrollbar-width:none}
  .filters .chip{flex:none}
  .filter-toggle{display:inline-flex}
  .toolbar{top:var(--topbar-h)}
  .topnav{display:none}
}
@media (max-width:560px){
  .wrap{padding:0 12px 48px}
  .grid{grid-template-columns:repeat(2,1fr);gap:10px}
  .grid.list{grid-template-columns:1fr}
  .grid.list .thumb{width:72px;flex-basis:72px}
  .grid.list .cbody{grid-template-columns:1fr auto}
  .grid.list .spec{display:none}
  .grid.list .price{grid-column:2}
  .grid.list .src{grid-column:1/3}
  .pgrid{grid-template-columns:1fr}
  .price{font-size:18px}
  .spec{min-height:0}
  .brand{font-size:15px}
  h1{font-size:20px}
  .stats{margin:6px 0 0}
  .stat{padding:4px 10px}
  .count{margin:4px 0 6px}
  .brand i{display:none}
  .topbar-in{gap:8px;padding:6px 12px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
  .seg button{padding:5px 8px;font-size:12px}
  .hero{padding:10px 0 0}
  .toolbar{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
  .search{min-width:118px}
  .toolbar select{max-width:104px}
  .thumb{height:100px}
  .grid:not(.list) .note{display:none}
  .spec{-webkit-line-clamp:1}
  .tags .tag:not(.ver):not(.ref):not(.warn){display:none}
  .card .meta .cat-tag,.card .meta span:not(.badge):not(.cat-tag){display:none}
  .topbtn{padding:8px 10px}
}

.spark{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px;box-shadow:var(--shadow);margin-top:16px}
.spark-slots{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:12px 0}
.spark-slot label{display:block;font-size:12px;color:var(--muted);margin-bottom:6px;font-weight:700}
.spark-slot select{width:100%;min-height:44px;padding:10px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--ink);font-size:15px}
.spark-actions{display:flex;gap:10px;flex-wrap:wrap}
.sparkbtn{min-height:44px;padding:10px 18px;border-radius:10px;border:1px solid var(--accent);background:var(--accent);color:#fff;font-weight:700;cursor:pointer}
.sparkbtn.ghost{background:transparent;color:var(--accent)}
.spark-out{margin-top:14px;border-top:1px dashed var(--line);padding-top:12px;line-height:1.7}
.idea .scores{display:grid;grid-template-columns:1fr 1fr;gap:4px 14px;margin:10px 0;font-size:12px;color:var(--muted)}
.scorebar{display:flex;align-items:center;gap:6px}.scorebar .segs{display:flex;gap:2px}
.scorebar i{width:14px;height:8px;border-radius:2px;background:var(--surface2);display:inline-block}
.scorebar i.on{background:var(--accent)}
.stagebar{display:flex;gap:4px;margin:10px 0}
.stagebar div{flex:1;text-align:center;font-size:10px;color:var(--muted)}
.stagebar i{display:block;height:4px;border-radius:2px;background:var(--surface2);margin-bottom:3px}
.stagebar .done{color:var(--accent);font-weight:700}.stagebar .done i{background:var(--accent)}
.stagebar .current{color:var(--amber,#d98a1f);font-weight:700}.stagebar .current i{background:var(--amber,#d98a1f)}
.idea details{margin-top:8px}.idea summary{cursor:pointer;color:var(--accent);font-weight:700;min-height:32px}
.idea .detail{font-size:13px;line-height:1.7;color:var(--muted);white-space:pre-wrap}
@media (prefers-reduced-motion:reduce){
  *{transition:none!important;scroll-behavior:auto!important}
}
</style>
</head>
<body>
<div class="topbar"><div class="topbar-in">
  <a class="brand" href="#">开源硬件价格检索 <i>Open Hardware BOM</i></a>
  <nav class="topnav" aria-label="页面导航">
    <a href="#spark-sec">火花碰撞器</a><a href="#ideas-sec">创意库</a><a href="#parts-sec">零件</a><a href="#examples-sec">整机 BOM</a><a href="#external-sec">DIY 项目</a><a href="#sim-sec">买前验证</a>
  </nav>
  <a class="topbtn" href="https://github.com/momoq/open-hardware-bom" target="_blank" rel="noopener">GitHub</a>
  <details class="deploy">
    <summary class="topbtn" aria-label="一键部署选项">一键部署 ▾</summary>
    <div class="deploy-menu">
      <a href="https://vercel.com/new/clone?repository-url=https://github.com/momoq/open-hardware-bom" target="_blank" rel="noopener">Vercel <small>一键克隆部署</small></a>
      <a href="https://app.netlify.com/start/deploy?repository=https://github.com/momoq/open-hardware-bom" target="_blank" rel="noopener">Netlify <small>一键克隆部署</small></a>
      <a href="https://deploy.workers.cloudflare.com/?url=https://github.com/momoq/open-hardware-bom" target="_blank" rel="noopener">Cloudflare <small>Workers 部署</small></a>
      <a href="https://momoq.github.io/open-hardware-bom/" target="_blank" rel="noopener">GitHub Pages <small>已上线</small></a>
    </div>
  </details>
  <div class="seg" role="group" aria-label="主题切换">
    <button type="button" data-theme-btn="light" aria-pressed="false">浅色</button>
    <button type="button" data-theme-btn="dark" aria-pressed="false">深色</button>
    <button type="button" data-theme-btn="system" aria-pressed="false">跟随系统</button>
  </div>
</div></div>

<div class="wrap">
<header class="hero">
  <h1>做 AI 硬件，先算账</h1>
  <p class="sub" id="sub"></p>
  <div class="stats" id="stats"></div>
</header>


<h2 id="spark-sec">火花碰撞器</h2>
<p class="sub">平台 × AI 能力 × 场景，三槽组合撞灵感——与工作台同词表。命中创意库已有组合直接展示对应点子；未命中生成草稿骨架（公开版本地模板生成，不调用模型、不保存；工作台版可由 AI 展开成完整点子并入库存档）。</p>
<div class="spark" id="spark">
  <div class="spark-slots">
    <div class="spark-slot"><label for="slotPlatform">平台</label><select id="slotPlatform"></select></div>
    <div class="spark-slot"><label for="slotAi">AI 能力</label><select id="slotAi"></select></div>
    <div class="spark-slot"><label for="slotScene">场景</label><select id="slotScene"></select></div>
  </div>
  <div class="spark-actions">
    <button type="button" class="sparkbtn" id="sparkRoll">🎲 随机撞一下</button>
    <button type="button" class="sparkbtn ghost" id="sparkGo">用这个组合生成草稿</button>
  </div>
  <div class="spark-out" id="sparkOut" aria-live="polite"></div>
</div>

<h2 id="ideas-sec">创意库（25 个点子全量）</h2>
<p class="sub">工作台创意库全量同步：平台 / AI 能力 / 场景、可行性 · 趣味 · 实用 · 成本四维评分（成本分由 BOM 中位价推导）、状态与五段进度。点开每张卡看硬件方案、AI 路线、MVP 步骤、BOM 明细与风险。</p>
<div class="pgrid" id="ideas" style="margin-top:16px"></div>

<h2 id="parts-sec-title">BOM 价格册</h2>
<div class="layout" id="parts-sec">
  <aside class="filters" id="filters" aria-label="零件筛选">
    <h3>价格区间</h3>
    <div class="chips" id="priceChips"></div>
    <h3>分组</h3>
    <div id="groupList"></div>
    <h3>价格状态</h3>
    <div class="chips">
      <button type="button" class="chip" id="verOnly" aria-pressed="false">只看淘宝实核</button>
      <button type="button" class="chip" id="pricedOnly" aria-pressed="false">只看有价</button>
    </div>
    <button type="button" class="clearbtn" id="clearFilters">清除全部筛选</button>
  </aside>

  <main>
    <div class="toolbar">
      <button type="button" class="topbtn filter-toggle" id="filterToggle" aria-expanded="false" aria-controls="filters">筛选</button>
      <div class="search">
        <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg>
        <input id="q" type="search" placeholder="搜索零件：ESP32 / 麦克风 / 舵机 / 杜邦线…" aria-label="搜索零件">
      </div>
      <select id="sort" aria-label="排序方式">
        <option value="default">默认排序</option>
        <option value="low">价格低 → 高</option>
        <option value="high">价格高 → 低</option>
        <option value="name">按名称</option>
      </select>
      <div class="seg" role="group" aria-label="视图切换">
        <button type="button" data-view-btn="grid" aria-pressed="true">网格</button>
        <button type="button" data-view-btn="list" aria-pressed="false">列表</button>
      </div>
    </div>
    <p class="count" id="count" role="status"></p>
    <div class="grid" id="parts"></div>
    <p class="empty" id="empty" hidden>没有符合的零件，试试清除筛选或换个关键词。</p>
  </main>
</div>

<h2 id="examples-sec">整机项目示例（BOM 合计）</h2>
<p class="sub">用上面零件能拼的 AI 硬件项目，按 BOM 合计从便宜到贵。合计只算已计价项，待核实项单独标注，不编价。第一梯队点子带「仿真验证」状态位——未仿真通过的点子不进采购清单（见<a href="#sim-sec">买前验证流程</a>）。</p>
<div class="pgrid" id="examples" style="margin-top:16px"></div>

<h2 id="external-sec">外部 AI 硬件 DIY 项目索引</h2>
<p class="sub">已核实的开源项目：真实链接、许可证、难度与所用本仓零件。标注非商用的项目只能自用/学习；GPL 类项目产品化注意传染性。</p>
<div id="external"></div>

<h2 id="sim-sec">五段流程：创意 → 仿真 → 采购 → 组装 → 成品</h2>
<p class="sub" id="sim-principle"></p>
<div class="flow" id="sim-flow"></div>
<div class="gate">🚧 采购闸门：<b>未仿真通过的点子不进采购清单</b>。仿真验逻辑与接线，验不了音质、功耗、WiFi 稳定性——实物到手再测，别拿仿真通过当整机通过。</div>
<h3 style="margin-top:26px">25 个点子五段进度全量</h3>
<table class="simtable"><thead><tr><th>点子</th><th>五段进度</th><th>仿真状态</th><th>结果</th></tr></thead><tbody id="sim-status"></tbody></table>
<h3 style="margin-top:26px">组装指导模板（步骤+图片，含焊接）</h3>
<p class="sub" id="asm-note"></p>
<div class="flow" id="asm-steps"></div>
<p class="sub" style="margin-top:10px">状态口径：未验证 → 已建项目 → 编译通过 → 仿真通过。INMP441 / MAX98357 目录有件可录入，查不到的裸模块用虚拟件自定义针脚。仿真由 iterx 驱动（Apache-2.0，github.com/iterxlab/iterx-cli）。</p>

<footer>
  <p>数据口径：淘宝实核价为登录淘宝逐项核得的常见成交区间；其余为公开参考价并标注来源与检索日期；查不到可信价格的标「价格待核实」，不编价。价格随促销与规格浮动，下单前请到商品页复核。</p>
  <p>图片为第三方产品图，仅作零件识别示意，不在 MIT 许可范围内，来源见仓库 CREDITS.md，权利人可要求移除。</p>
  <p>开源仓库 <a href="https://github.com/momoq/open-hardware-bom" target="_blank" rel="noopener">github.com/momoq/open-hardware-bom</a>（MIT）· 网站版 <a href="https://tangoai.club/tools/hardware.html">tangoai.club/tools/hardware.html</a></p>
</footer>
</div>

<script>
const DATA = __DATA__;
const parts = DATA.parts, examples = DATA.examples, external = DATA.external, sim = DATA.sim || {flow:[],statuses:[]};
const ideas = (DATA.ideasDoc||{}).ideas || [], sparkVocab = (DATA.ideasDoc||{}).sparkCollider || {}, simRecords = (DATA.ideasDoc||{}).simRecords || [];
const partBySlug = Object.fromEntries(parts.map(p => [p.slug, p]));
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const money = v => "¥" + (Number.isInteger(v) ? v.toLocaleString() : v.toFixed(2));
const priceText = p => p.priceLow == null ? "价格待核实" :
  (money(p.priceLow) === money(p.priceHigh) ? money(p.priceLow)
   : money(p.priceLow) + "–" + money(p.priceHigh));
const GROUP_LABEL = {"暂缓（贵，先不碰）": "贵档精选"};
const groupLabel = g => GROUP_LABEL[g] || g;

/* ---------- 头部统计（动态数字） ---------- */
const priced = parts.filter(p => p.priceLow != null);
$("sub").title = $("sub").textContent =
  `开发板、传感器、显示、音频、机器人、智能家居到高端 AI 硬件，${parts.length} 项零件带实拍图、规格与价格来源，` +
  `${money(Math.min(...priced.map(p=>p.priceLow)))}–${money(Math.max(...priced.map(p=>p.priceHigh)))} 全覆盖；` +
  `${ideas.length} 个创意点子 + 火花碰撞器 + 五段流程（创意→仿真→采购→组装→成品），${examples.length} 个整机 BOM 示例 + ${external.length} 个外部 DIY 项目索引。查不到的价格标待核实，不编价。`;
$("stats").innerHTML = [
  [parts.length, "项零件"], [priced.length, "项有价格"], [parts.filter(p=>p.priceLow==null).length, "项待核实"],
  [ideas.length, "个创意点子"], [examples.length, "个整机 BOM"], [external.length, "个外部 DIY 项目"]
].map(([n,t]) => `<div class="stat"><b>${n}</b><span>${t}</span></div>`).join("");

/* ---------- 主题切换 ---------- */
const themeBtns = document.querySelectorAll("[data-theme-btn]");
function applyTheme(pref) {
  const dark = pref === "dark" ||
    (pref === "system" && matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  document.documentElement.dataset.themePref = pref;
  themeBtns.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.themeBtn === pref)));
  try { localStorage.setItem("ohb-theme", pref); } catch (e) {}
}
themeBtns.forEach(b => b.addEventListener("click", () => applyTheme(b.dataset.themeBtn)));
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
  if (document.documentElement.dataset.themePref === "system") applyTheme("system");
});
applyTheme(document.documentElement.dataset.themePref || "system");

/* ---------- 视图切换 ---------- */
const viewBtns = document.querySelectorAll("[data-view-btn]");
function applyView(view) {
  $("parts").classList.toggle("list", view === "list");
  viewBtns.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.viewBtn === view)));
  try { localStorage.setItem("ohb-view", view); } catch (e) {}
}
viewBtns.forEach(b => b.addEventListener("click", () => applyView(b.dataset.viewBtn)));
try { applyView(localStorage.getItem("ohb-view") || "grid"); } catch (e) { applyView("grid"); }

/* ---------- 筛选状态 ---------- */
const state = { q: "", group: "", range: "", verOnly: false, pricedOnly: false, sort: "default" };
const RANGES = [
  ["", "全部价格"], ["0-10", "¥10 内"], ["10-50", "¥10–50"], ["50-100", "¥50–100"],
  ["100-500", "¥100–500"], ["500-", "¥500+"]
];
const groups = [...new Set(parts.map(p => p.group))]
  .sort((a,b) => parts.filter(p=>p.group===b).length - parts.filter(p=>p.group===a).length);
$("groupList").innerHTML =
  `<button type="button" class="fbtn" data-group="" aria-pressed="true">全部分组<span class="n">${parts.length}</span></button>` +
  groups.map(g => `<button type="button" class="fbtn" data-group="${esc(g)}" aria-pressed="false">` +
    `${esc(groupLabel(g))}<span class="n">${parts.filter(p=>p.group===g).length}</span></button>`).join("");
$("priceChips").innerHTML = RANGES.map(([v,t]) =>
  `<button type="button" class="chip" data-range="${v}" aria-pressed="${v===""}">${t}</button>`).join("");

function inRange(p) {
  if (!state.range) return true;
  if (p.priceLow == null) return false;
  const [lo, hi] = state.range.split("-");
  return p.priceLow >= Number(lo) && (hi === "" || p.priceLow < Number(hi));
}
function badge(p) {
  if (p.verified) return `<span class="tag ver">${esc(p.kindLabel)}</span>`;
  if (p.priceLow == null) return `<span class="tag warn">${esc(p.kindLabel)}</span>`;
  return `<span class="tag ref">${esc(p.kindLabel)}</span>`;
}
function card(p) {
  return `<article class="card">
    <div class="thumb">${p.image
      ? `<img src="${esc(p.image)}" alt="${esc(p.name)} 产品图" loading="lazy">`
      : `<div class="noimg">暂无图片</div>`}</div>
    <div class="cbody">
      <div class="name">${esc(p.name)}</div>
      <div class="spec" title="${esc(p.spec)}">${esc(p.spec)}</div>
      <div class="price ${p.priceLow==null?"none":""}">${priceText(p)}</div>
      <div class="tags">${badge(p)}<span class="tag cat">${esc(p.category)}</span>${p.checkedAt ? `<span class="tag date">检索 ${esc(p.checkedAt)}</span>` : ""}</div>
      ${p.note ? `<div class="note" title="${esc(p.note)}">${esc(p.note)}</div>` : ""}
      <div class="src">${p.sourceUrl ? `<a href="${esc(p.sourceUrl)}" target="_blank" rel="noopener">价格来源 ↗</a>` : ""}</div>
    </div>
  </article>`;
}
function renderParts() {
  const tokens = state.q.toLowerCase().split(/\s+/).filter(Boolean);
  let list = parts.filter(p =>
    (!state.group || p.group === state.group) &&
    (!state.verOnly || p.verified) &&
    (!state.pricedOnly || p.priceLow != null) &&
    inRange(p) &&
    tokens.every(t => (p.name + " " + p.spec + " " + p.category + " " + p.group + " " + p.slug)
      .toLowerCase().includes(t)));
  const byPrice = (a,b) => (a.priceLow ?? 1e12) - (b.priceLow ?? 1e12);
  if (state.sort === "low") list.sort(byPrice);
  else if (state.sort === "high") list.sort((a,b) =>
    (b.priceHigh ?? -1) - (a.priceHigh ?? -1) || byPrice(a,b));
  else if (state.sort === "name") list.sort((a,b) => a.name.localeCompare(b.name, "zh"));
  else list.sort((a,b) => groupLabel(a.group).localeCompare(groupLabel(b.group), "zh") || byPrice(a,b));
  $("parts").innerHTML = list.map(card).join("");
  $("empty").hidden = list.length > 0;
  const active = [state.q, state.group, state.range, state.verOnly, state.pricedOnly].filter(Boolean).length;
  $("count").innerHTML = `显示 <b>${list.length}</b> / ${parts.length} 项` +
    (active ? ` · 已启用 ${active} 个筛选条件` : "");
}
$("q").addEventListener("input", e => { state.q = e.target.value.trim(); renderParts(); });
$("sort").addEventListener("change", e => { state.sort = e.target.value; renderParts(); });
$("groupList").addEventListener("click", e => {
  const btn = e.target.closest("[data-group]"); if (!btn) return;
  state.group = btn.dataset.group;
  document.querySelectorAll("#groupList .fbtn").forEach(b =>
    b.setAttribute("aria-pressed", String(b === btn)));
  renderParts();
});
$("priceChips").addEventListener("click", e => {
  const btn = e.target.closest("[data-range]"); if (!btn) return;
  state.range = btn.dataset.range;
  document.querySelectorAll("#priceChips .chip").forEach(b =>
    b.setAttribute("aria-pressed", String(b === btn)));
  renderParts();
});
[["verOnly","verOnly"],["pricedOnly","pricedOnly"]].forEach(([id,key]) => {
  $(id).addEventListener("click", () => {
    state[key] = !state[key];
    $(id).setAttribute("aria-pressed", String(state[key]));
    renderParts();
  });
});
$("clearFilters").addEventListener("click", () => {
  Object.assign(state, { q:"", group:"", range:"", verOnly:false, pricedOnly:false, sort:"default" });
  $("q").value = ""; $("sort").value = "default";
  document.querySelectorAll("#groupList .fbtn").forEach(b =>
    b.setAttribute("aria-pressed", String(b.dataset.group === "")));
  document.querySelectorAll("#priceChips .chip").forEach(b =>
    b.setAttribute("aria-pressed", String(b.dataset.range === "")));
  $("verOnly").setAttribute("aria-pressed", "false");
  $("pricedOnly").setAttribute("aria-pressed", "false");
  renderParts();
});
$("filterToggle").addEventListener("click", () => {
  const open = $("filters").classList.toggle("open");
  $("filterToggle").setAttribute("aria-expanded", String(open));
});
renderParts();


/* ---------- 创意库 + 火花碰撞器 + 五段推导（与工作台同口径） ---------- */
const STATUS_LABEL = {idea:"灵感",evaluating:"评估中",want:"想做",building:"在做",done:"已完成",dropped:"已放弃"};
const SIM_LABEL = {unverified:"仿真未验证",project_created:"已建 iterx 项目",build_passed:"编译通过",sim_passed:"仿真通过"};
const PROCURE_LABEL = {not_started:"未开始",pricing:"待淘宝核价",ordered:"已下单",arrived:"已到货"};
function bomTotals(bom){let low=0,high=0,priced=0,unpriced=0;for(const r of bom||[]){if(r.priceLow==null||r.priceHigh==null)unpriced++;else{priced++;low+=r.priceLow*r.qty;high+=r.priceHigh*r.qty;}}return{low,high,priced,unpriced};}
function costScore(bom){const{low,high,priced}=bomTotals(bom);if(!priced)return null;const mid=(low+high)/2;return mid<=100?5:mid<=300?4:mid<=800?3:mid<=2000?2:1;}
function ideaStages(idea){
  const simDone=idea.simStatus==="sim_passed", procureDone=idea.procureStatus==="arrived", finished=!!idea.finishedAt;
  return [
    {label:"创意",state:"done",detail:"已立项进创意库"},
    {label:"仿真验证",state:simDone?"done":"current",detail:SIM_LABEL[idea.simStatus]+(idea.simCheckedAt?" · "+idea.simCheckedAt:"")},
    {label:"采购",state:procureDone?"done":(idea.procureStatus!=="not_started"||simDone)?"current":"todo",detail:simDone?PROCURE_LABEL[idea.procureStatus]:"未仿真通过，不进采购"},
    {label:"组装",state:finished?"done":procureDone?"current":"todo",detail:finished?"组装完成":(idea.assemblySteps||[]).length?idea.assemblySteps.length+" 步指导已备":"步骤+图片指导待备"},
    {label:"成品",state:finished?"done":"todo",detail:finished?"验收 "+idea.finishedAt:"点亮验收+记录"}];
}
const stageBar = idea => `<div class="stagebar" role="img" aria-label="五段进度">${ideaStages(idea).map(st=>
  `<div class="${st.state}" title="${esc(st.label)}：${esc(st.detail)}"><i></i>${esc(st.label)}${st.state==="done"?" ✓":""}</div>`).join("")}</div>`;
const scoreBar = (label,v) => `<div class="scorebar"><span>${label}</span><span class="segs">${[1,2,3,4,5].map(i=>`<i class="${v!=null&&i<=v?"on":""}"></i>`).join("")}</span><b>${v??"?"}</b></div>`;
$("ideas").innerHTML = ideas.map(idea=>{
  const t=bomTotals(idea.bom), cost=costScore(idea.bom);
  const dims=[idea.feasibility,idea.fun,idea.usefulness,...(cost!=null?[cost]:[])];
  const composite=(dims.reduce((a,b)=>a+b,0)/dims.length).toFixed(1);
  const rec=simRecords.find(r=>r.ideaId===idea.id);
  return `<article class="proj idea" id="idea-${idea.id}">
    <div class="proj-head"><div class="name">${esc(idea.title)}</div>
      <div class="total">${t.priced?money(t.low)+(t.high!==t.low?"–"+money(t.high):""):"待核实"}</div></div>
    <div class="tags" style="margin:8px 0"><span class="tag cat">${esc(idea.platform)}</span><span class="tag cat">${esc(idea.aiCapability)}</span><span class="tag cat">${esc(idea.scene)}</span><span class="tag ${idea.simStatus==="sim_passed"?"ver":"warn"}">${esc(SIM_LABEL[idea.simStatus])}</span><span class="tag date">${esc(STATUS_LABEL[idea.status]||idea.status)} · 综合 ${composite}</span></div>
    <div class="note" style="-webkit-line-clamp:3">${esc(idea.pitch)}</div>
    <div class="scores">${scoreBar("可行",idea.feasibility)}${scoreBar("趣味",idea.fun)}${scoreBar("实用",idea.usefulness)}${scoreBar("成本",cost)}</div>
    ${stageBar(idea)}
    <div class="meta">难度 ${"★".repeat(idea.difficulty)}${"☆".repeat(5-idea.difficulty)}${t.unpriced?` · BOM 另 ${t.unpriced} 项待核实未计入`:" · BOM 已全部计价"}</div>
    <details><summary>方案 / BOM / 风险详情</summary><div class="detail">硬件：${esc(idea.hardware)}
AI 路线：${esc(idea.aiApproach)}
MVP 步骤：
${esc(idea.mvpSteps)}
BOM 明细：
${(idea.bom||[]).map(r=>`· ${r.name} ×${r.qty} ${r.priceLow==null?"价格待核实":money(r.priceLow)+"–"+money(r.priceHigh)}（${r.sourceLabel||""} ${r.checkedAt||""}）`).join("\n")}
风险：${esc(idea.risks)}${idea.simNote?`\n仿真记录：${esc(idea.simNote)}`:""}${idea.procureNote?`\n采购：${esc(idea.procureNote)}`:""}${(idea.assemblySteps||[]).length?`\n组装指导（${idea.assemblySteps.length} 步）：\n`+idea.assemblySteps.map((st,i)=>`${i+1}. ${st.title}——${st.detail}（${st.image}${st.solder?"；焊接："+st.solder:""}）`).join("\n"):""}${idea.solderNotes?`\n焊接注意：${esc(idea.solderNotes)}`:""}${idea.finishedNote?`\n成品记录：${esc(idea.finishedNote)}`:""}</div>
    ${rec?`<div style="margin-top:8px"><img src="${esc(rec.wiringImage)}" alt="${esc(rec.ideaTitle)} 接线图" loading="lazy" style="max-width:320px;width:100%;border:1px solid var(--line);border-radius:10px;background:#fff"><div class="meta">屏幕/串口输出：${esc(rec.screenOutput)}</div></div>`:""}
    </details>
  </article>`;}).join("");

/* 火花碰撞器 */
const fillSelect=(id,vals,def)=>{$(id).innerHTML=vals.map(v=>`<option ${v===def?"selected":""}>${esc(v)}</option>`).join("");};
fillSelect("slotPlatform",sparkVocab.platforms||[],"ESP32");
fillSelect("slotAi",sparkVocab.aiCapabilities||[],"大模型对话");
fillSelect("slotScene",sparkVocab.scenes||[],"桌面");
function sparkRender(){
  const p=$("slotPlatform").value,a=$("slotAi").value,sc=$("slotScene").value;
  const hits=ideas.filter(i=>i.platform===p&&i.aiCapability===a&&i.scene===sc);
  const near=ideas.filter(i=>[i.platform===p,i.aiCapability===a,i.scene===sc].filter(Boolean).length===2);
  $("sparkOut").innerHTML = `<b>${esc(p)} × ${esc(a)} × ${esc(sc)}</b>` + (hits.length
    ? `<div>创意库已有 ${hits.length} 个同组合点子：${hits.map(i=>`<a href="#idea-${i.id}">${esc(i.title)}</a>`).join("、")}</div>`
    : `<div>新组合，草稿骨架：用 ${esc(p)} 做${esc(sc)}场景的「${esc(a)}」设备——先从价格册挑主控与关键模块组 BOM 算账，再进 iterx 仿真验证，未仿真通过不进采购。</div>`)
    + (near.length?`<div class="meta">相邻组合参考：${near.slice(0,4).map(i=>`<a href="#idea-${i.id}">${esc(i.title)}</a>`).join("、")}</div>`:"");
}
$("sparkGo").addEventListener("click",sparkRender);
$("sparkRoll").addEventListener("click",()=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  $("slotPlatform").value=pick(sparkVocab.platforms);$("slotAi").value=pick(sparkVocab.aiCapabilities);$("slotScene").value=pick(sparkVocab.scenes);
  sparkRender();
});
sparkRender();

/* ---------- 整机 BOM ---------- */
$("examples").innerHTML = examples.map(e => `
  <article class="proj">
    <div class="proj-head"><div class="name">${esc(e.title)}</div>
      <div class="total">${e.totalLow == null ? "价格待核实" :
        money(e.totalLow) + (e.totalHigh !== e.totalLow ? "–" + money(e.totalHigh) : "")}</div></div>
    ${(()=>{const st=sim.statuses.find(x=>e.title.includes(x.match));return st?`<div style="margin:8px 0"><span class="sim-badge ${st.status==="仿真通过"?"pass":st.status==="未验证"?"":"mid"}">仿真验证：${esc(st.status)}${st.date?" · "+esc(st.date):""}</span><div class="stages">${(st.stageStates||[]).map((v,i)=>`<span class="${v}">${v==="done"?"✓ ":""}${esc(sim.flow[i]?.step||"")}</span>`).join("")}</div></div>`:"";})()}
    <div class="note" style="-webkit-line-clamp:3">${esc(e.pitch)}</div>
    <ul class="bom">${e.bom.map(r =>
      `<li><span>${esc(r.name)} ×${r.qty}</span><b>${r.priceLow == null ? "待核实" :
        money(r.priceLow) + (r.priceHigh !== r.priceLow ? "–" + money(r.priceHigh) : "")}</b></li>`).join("")}
    </ul>
    <div class="meta">${esc(e.platform)} · ${esc(e.aiCapability)} · ${esc(e.scene || "")}` +
    `${e.unpricedCount ? ` · 另 ${e.unpricedCount} 项待核实未计入` : " · BOM 已全部计价"}</div>
  </article>`).join("");

/* ---------- 买前验证 ---------- */
$("sim-principle").textContent = sim.principle || "";
$("sim-flow").innerHTML = sim.flow.map((f,i)=>`
  <article class="step"><b>${i+1}. ${esc(f.step)}</b>
    <div class="who">${esc(f.who)}</div><div class="meta">${esc(f.detail)}</div></article>`).join("");
const stageNames = sim.flow.map(f=>f.step);
const stagesHtml = x => `<div class="stages">${(x.stageStates||[]).map((st,i)=>
  `<span class="${st}" title="${esc((x.stageNotes||[])[i]||"")}">${st==="done"?"✓ ":""}${esc(stageNames[i]||"")}</span>`).join("")}</div>`;
$("sim-status").innerHTML = ideas.map(idea=>{
  const rec=simRecords.find(r=>r.ideaId===idea.id);
  const result = idea.simNote || (idea.simStatus==="unverified" ? "待建 iterx 项目验证。" : SIM_LABEL[idea.simStatus]);
  return `<tr><td><a href="#idea-${idea.id}">${esc(idea.title)}</a></td>
  <td>${stageBar(idea)}</td>
  <td><span class="sim-badge ${idea.simStatus==="sim_passed"?"pass":idea.simStatus==="unverified"?"":"mid"}">${esc(SIM_LABEL[idea.simStatus])}${idea.simCheckedAt?" · "+esc(idea.simCheckedAt):""}</span></td>
  <td>${esc(result)}${rec?simArtHtml(rec):""}</td></tr>`;}).join("");
function simArtHtml(rec){
  const a=rec.artifacts; if(!a) return `<div style="margin-top:8px"><img src="${esc(rec.wiringImage)}" alt="接线图" loading="lazy" style="max-width:320px;width:100%;border:1px solid var(--line);border-radius:10px;background:#fff"></div><div class="meta">屏幕/串口输出：${esc(rec.screenOutput)}</div>`;
  const kb=n=>(n/1024).toFixed(0)+" KB";
  return `<details style="margin-top:10px"><summary style="cursor:pointer;font-weight:700">仿真产物与过程（${esc(a.date)} · ${esc(a.tool)}）</summary>
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin:10px 0">${a.stages.map(s=>`<span class="sim-badge pass">✓ ${esc(s.name)} · ${s.seconds}s</span>`).join("")}</div>
  <div class="meta">编译产物：固件 ${kb(a.build.firmwareBytes)} · Flash ${kb(a.build.flashUsed)}/${kb(a.build.flashMax)}（${a.build.flashPercent}%）· RAM ${kb(a.build.ramUsed)}/${kb(a.build.ramMax)}（${a.build.ramPercent}%）· ${esc(a.build.fqbn)}</div>
  <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:10px">
    <figure style="margin:0"><img src="${esc(a.oled.gif)}" alt="OLED 仿真帧动图（重建）" loading="lazy" style="width:256px;max-width:100%;border:1px solid var(--line);border-radius:10px;background:#050a0c"><figcaption class="meta">OLED 屏幕（帧动图）</figcaption></figure>
    <figure style="margin:0"><img src="${esc(a.wiring)}" alt="接线图" loading="lazy" style="width:256px;max-width:100%;border:1px solid var(--line);border-radius:10px;background:#fff"><figcaption class="meta">接线图（iterx render）</figcaption></figure>
  </div>
  <div class="meta" style="margin-top:6px">${esc(a.oled.note)}</div>
  <h4 style="margin:14px 0 6px">仿真过程时间线</h4>
  <ol style="margin:0;padding-left:20px;line-height:1.9">${a.timeline.map(t=>`<li><b>${esc(t.t)}</b> ${esc(t.event)}</li>`).join("")}</ol>
  <h4 style="margin:14px 0 6px">串口日志</h4>
  <pre style="background:var(--surface2);padding:10px;border-radius:10px;overflow:auto;font-size:12px;line-height:1.6">${esc(a.serial.join("\n"))}</pre>
  <div class="meta">边界：${esc(a.boundary)}</div></details>`;
}
$("asm-note").textContent = (sim.assemblyTemplate||{}).note || "";
$("asm-steps").innerHTML = ((sim.assemblyTemplate||{}).steps||[]).map((f,i)=>`
  <article class="step"><b>${i+1}. ${esc(f.title)}</b>
    <div class="who">🖼 ${esc(f.image)}</div><div class="meta">${esc(f.detail)}</div>
    ${f.soldering?`<div class="meta" style="margin-top:6px">🔥 焊接注意：${esc(f.soldering)}</div>`:""}</article>`).join("");

/* ---------- 外部项目 ---------- */
function licClass(lic) {
  const s = String(lic || "");
  if (/noncommercial|非商用|CC BY-NC/i.test(s)) return "noncom";
  if (/GPL|AGPL|EUPL/i.test(s)) return "copyleft";
  if (/MIT|Apache|BSD/i.test(s)) return "";
  return "unknown";
}
const cats = [...new Set(external.map(x => x.category))];
$("external").innerHTML = cats.map(c => `
  <h3 class="cat">${esc(c)} · ${external.filter(x=>x.category===c).length} 个</h3>
  <div class="pgrid">${external.filter(x => x.category === c).map(x => `
    <article class="ext">
      <a class="title" href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.name)} ↗</a>
      <div class="tags" style="margin:8px 0">
        <span class="lic ${licClass(x.license)}">${esc(x.license)}</span>
        <span class="stars" role="img" aria-label="难度 ${x.difficulty} / 5">${"★".repeat(x.difficulty)}${"☆".repeat(5-x.difficulty)}</span>
      </div>
      <div class="note" style="-webkit-line-clamp:3" title="${esc(x.note)}">${esc(x.note)}</div>
      <div class="meta" style="margin-top:8px">预算：${esc(x.budget)}</div>
      <div class="meta">所用零件：${x.parts.map(s => esc(partBySlug[s]?.name ?? s)).join("、")}</div>
    </article>`).join("")}
  </div>`).join("");

// 搜索栏紧贴顶栏下沿：顶栏高度随换行变化，动态同步偏移，内容永不从缝隙穿出
(function(){var bar=document.querySelector('.topbar');if(!bar)return;
function sync(){document.documentElement.style.setProperty('--topbar-h',bar.offsetHeight+'px');}
sync();window.addEventListener('resize',sync);
if(window.ResizeObserver)new ResizeObserver(sync).observe(bar);})();
</script>
</body>
</html>
"""


def main():
    parts_doc = load("parts.json")
    projects = load("projects.json")
    sim = load("sim-validation.json")
    ideas_doc = load("ideas.json")
    parts = parts_doc["parts"]
    errors = validate(parts, projects)
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(" -", e)
        return 1
    write_csv(parts)
    data = {"parts": parts, "examples": projects["examples"],
            "external": projects["externalProjects"], "sim": sim, "ideasDoc": ideas_doc}
    embedded = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    (ROOT / "index.html").write_text(TEMPLATE.replace("__DATA__", embedded), encoding="utf-8")
    print(f"OK: {len(parts)} parts ({sum(p['verified'] for p in parts)} verified, "
          f"{sum(p['priceLow'] is None for p in parts)} unverified, "
          f"{sum(bool(p['image']) for p in parts)} with image), "
          f"{len(projects['examples'])} examples, {len(projects['externalProjects'])} external projects")
    print("Wrote index.html and data/parts.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
