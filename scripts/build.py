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
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>开源硬件价格检索 · Open Hardware BOM</title>
<meta name="description" content="ESP32 / 树莓派 / XIAO / 传感器零件价格库，带来源与核价日期；整机 BOM 示例与 AI 硬件 DIY 项目索引。">
<style>
:root{--bg:#f7f8f7;--card:#fff;--ink:#17201c;--muted:#5c6a63;--line:#dde4df;--accent:#0e9f8f;--amber:#d98a1f}
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink)}
.wrap{max-width:1180px;margin:0 auto;padding:28px 18px 60px}
h1{font-size:30px;margin:0 0 8px}h2{font-size:22px;margin:38px 0 6px}h3{font-size:16px;margin:22px 0 10px}
.sub{color:var(--muted);line-height:1.7;max-width:760px}
.stats{display:flex;gap:18px;flex-wrap:wrap;margin:16px 0;color:var(--muted)}.stats b{color:var(--ink);font-size:20px}
.bar{display:flex;gap:10px;flex-wrap:wrap;position:sticky;top:0;background:var(--bg);padding:12px 0;z-index:5}
.bar input,.bar select{padding:9px 12px;border:1px solid var(--line);border-radius:10px;background:#fff;font-size:14px}
.bar input{flex:1;min-width:180px}.bar label{display:flex;align-items:center;gap:6px;font-size:14px;color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}
.card img{width:100%;height:150px;object-fit:cover;background:#eef1ef}
.noimg{height:150px;display:flex;align-items:center;justify-content:center;color:var(--muted);background:#eef1ef;font-size:13px}
.body{padding:12px 14px;display:flex;flex-direction:column;gap:5px;flex:1}
.name{font-weight:700}.spec{color:var(--muted);font-size:13px}
.price{font-size:19px;font-weight:800;color:var(--accent)}.price.none{color:var(--muted);font-size:15px}
.tags{display:flex;gap:6px;flex-wrap:wrap}.tag{font-size:11px;padding:2px 8px;border-radius:99px;background:#eef4f2;color:var(--muted)}
.tag.ver{background:#e2f4ef;color:#087a6c;font-weight:700}.tag.warn{background:#fdf0dd;color:var(--amber)}
.note{font-size:12px;color:var(--muted);line-height:1.6}
.src{font-size:12px;margin-top:auto}.src a{color:var(--accent);text-decoration:none}
.proj{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}
.proj .total{font-weight:800;color:var(--accent)}
.bom{font-size:13px;color:var(--muted);line-height:1.8;margin:6px 0 0;padding-left:18px}
.ext{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}
.ext a{color:var(--ink);font-weight:700;text-decoration:none}.ext a:hover{color:var(--accent)}
.meta{font-size:12px;color:var(--muted);line-height:1.7}
footer{margin-top:48px;color:var(--muted);font-size:13px;line-height:1.8;border-top:1px solid var(--line);padding-top:16px}
footer a{color:var(--accent)}
.empty{color:var(--muted);padding:24px 0}
</style>
</head>
<body>
<div class="wrap">
<header>
<h1>开源硬件价格检索 · Open Hardware BOM</h1>
<p class="sub" id="sub"></p>
<div class="stats" id="stats"></div>
</header>

<div class="bar">
<input id="q" type="search" placeholder="搜索零件，如 ESP32 / 麦克风 / 舵机">
<select id="group"></select>
<select id="sort">
<option value="group">按分组</option>
<option value="low">价格从低到高</option>
<option value="high">价格从高到低</option>
</select>
<label><input type="checkbox" id="verOnly"> 只看淘宝实核</label>
</div>
<div class="grid" id="parts"></div>
<p class="empty" id="empty" hidden>没有符合的零件，换个关键词试试。</p>

<h2>整机项目示例（BOM 合计）</h2>
<p class="sub">用上面零件能拼的 AI 硬件项目，按 BOM 合计从便宜到贵。合计只算已计价项，待核实项单独标注，不编价。</p>
<div class="grid" id="examples"></div>

<h2>外部 AI 硬件 DIY 项目索引</h2>
<p class="sub">已核实的开源项目：真实链接、许可证、难度与所用本仓零件。标注非商用的项目只能自用/学习。</p>
<div id="external"></div>

<footer>
<p>数据口径：淘宝实核价为 2026-12-22 登录核价；其余为公开参考价并标注来源；待核实不编价。价格会变动，以购买时为准。</p>
<p>图片为第三方产品图，仅作零件识别示意，不在 MIT 许可范围内，来源见仓库 CREDITS.md，权利人可要求移除。</p>
<p>在线版：<a href="https://tangoai.club/tools/hardware.html">tangoai.club/tools/hardware.html</a></p>
</footer>
</div>
<script>
const DATA = __DATA__;
const parts = DATA.parts, examples = DATA.examples, external = DATA.external;
const partBySlug = Object.fromEntries(parts.map(p => [p.slug, p]));
const money = v => "¥" + (Number.isInteger(v) ? v.toLocaleString() : v.toFixed(2));
const priceText = p => p.priceLow == null ? "价格待核实" :
  (p.priceLow === p.priceHigh ? money(p.priceLow) : money(p.priceLow) + "–" + money(p.priceHigh));
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

document.getElementById("sub").textContent =
  `做 AI 硬件先算账：开发板、传感器、显示、音频、机器人、智能家居到高端 AI 硬件，${parts.length} 项零件带实拍图、规格与价格来源，¥${Math.min(...parts.filter(p=>p.priceLow).map(p=>p.priceLow))}–¥${Math.max(...parts.filter(p=>p.priceHigh).map(p=>p.priceHigh)).toLocaleString()} 全覆盖；${examples.length} 个整机 BOM 示例 + ${external.length} 个外部 DIY 项目索引。查不到的价格标待核实，不编价。`;
document.getElementById("stats").innerHTML =
  `<span><b>${parts.length}</b> 项零件</span><span><b>${parts.filter(p=>p.verified).length}</b> 项淘宝实核价</span>` +
  `<span><b>${parts.filter(p=>p.priceLow==null).length}</b> 项待核实</span><span><b>${external.length}</b> 个外部 DIY 项目</span>`;

const groups = ["全部分组", ...new Set(parts.map(p => p.group))];
document.getElementById("group").innerHTML = groups.map(g => `<option>${esc(g)}</option>`).join("");

function renderParts() {
  const q = document.getElementById("q").value.trim().toLowerCase();
  const g = document.getElementById("group").value;
  const sort = document.getElementById("sort").value;
  const verOnly = document.getElementById("verOnly").checked;
  let list = parts.filter(p =>
    (g === "全部分组" || p.group === g) &&
    (!verOnly || p.verified) &&
    (!q || (p.name + p.spec + p.category + p.slug).toLowerCase().includes(q)));
  if (sort === "low") list.sort((a,b) => (a.priceLow ?? 1e12) - (b.priceLow ?? 1e12));
  if (sort === "high") list.sort((a,b) => (b.priceHigh ?? -1) - (a.priceHigh ?? -1));
  document.getElementById("empty").hidden = list.length > 0;
  document.getElementById("parts").innerHTML = list.map(p => `
    <article class="card">
      ${p.image ? `<img src="${esc(p.image)}" alt="${esc(p.name)} 产品图" loading="lazy">` : `<div class="noimg">暂无图片 · 待补充</div>`}
      <div class="body">
        <div class="name">${esc(p.name)}</div>
        <div class="spec">${esc(p.spec)}</div>
        <div class="price ${p.priceLow==null?"none":""}">${priceText(p)}</div>
        <div class="tags">
          <span class="tag ${p.verified?"ver":(p.priceLow==null?"warn":"")}">${esc(p.kindLabel)}</span>
          <span class="tag">${esc(p.category)}</span>
          ${p.checkedAt ? `<span class="tag">检索 ${esc(p.checkedAt)}</span>` : ""}
        </div>
        ${p.sourceLabel ? `<div class="note">${esc(p.sourceLabel)}</div>` : ""}
        ${p.note ? `<div class="note">${esc(p.note)}</div>` : ""}
        ${p.sourceUrl ? `<div class="src"><a href="${esc(p.sourceUrl)}" target="_blank" rel="noopener">价格来源 ↗</a></div>` : ""}
      </div>
    </article>`).join("");
}
["q","group","sort","verOnly"].forEach(id =>
  document.getElementById(id).addEventListener("input", renderParts));
renderParts();

document.getElementById("examples").innerHTML = examples.map(e => `
  <article class="proj">
    <div class="name">${esc(e.title)}</div>
    <div class="total">${e.totalLow == null ? "价格待核实" :
      money(e.totalLow) + (e.totalHigh !== e.totalLow ? "–" + money(e.totalHigh) : "")}</div>
    <div class="note">${esc(e.pitch)}</div>
    <ul class="bom">${e.bom.map(r =>
      `<li>${esc(r.name)} ×${r.qty} ${r.priceLow == null ? "价格待核实" : money(r.priceLow) + "–" + money(r.priceHigh)}</li>`).join("")}
    </ul>
    <div class="meta">${esc(e.platform)} · ${esc(e.aiCapability)}${e.unpricedCount ? ` · 另 ${e.unpricedCount} 项待核实未计入` : " · BOM 已全部计价"}</div>
  </article>`).join("");

const cats = [...new Set(external.map(x => x.category))];
document.getElementById("external").innerHTML = cats.map(c => `
  <h3>${esc(c)}</h3>
  <div class="grid">${external.filter(x => x.category === c).map(x => `
    <article class="ext">
      <a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.name)} ↗</a>
      <div class="meta">许可证：${esc(x.license)} · 难度 ${"●".repeat(x.difficulty)}${"○".repeat(5-x.difficulty)}</div>
      <div class="note">${esc(x.note)}</div>
      <div class="meta">预算：${esc(x.budget)}</div>
      <div class="meta">所用零件：${x.parts.map(s => esc(partBySlug[s]?.name ?? s)).join("、")}</div>
    </article>`).join("")}
  </div>`).join("");
</script>
</body>
</html>
"""


def main():
    parts_doc = load("parts.json")
    projects = load("projects.json")
    parts = parts_doc["parts"]
    errors = validate(parts, projects)
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(" -", e)
        return 1
    write_csv(parts)
    data = {"parts": parts, "examples": projects["examples"],
            "external": projects["externalProjects"]}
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
