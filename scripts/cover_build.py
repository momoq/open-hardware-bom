#!/usr/bin/env python3
"""造物工坊 IdeaForge 宣传图生成（读 cover_copy.py 配置出图）。

产物：
- cover-base-v2.png  无字底图 1600x900：渐变底 + 右侧两块板面板（2026-12-25
  泉令：ESP-Mosaico 醒目大图 + ESP32-S3，均为泉用 kaataa3d 制作的高精度
  3D 截图裁主体，标签条留空）。网页文字层 HTML/CSS 叠加，四语共用这一张，
  切语言不换图。板面丝印等模型固有文字除外。
- cover-og-zh.png og 例外静态图（中文版，含文字）：社交抓取不执行 HTML 叠字，
  只能静态图；由同一配置生成，改文案重跑本脚本即可。
用法：python3 cover_build.py [零件图目录] [输出目录]
默认零件图 ~/workspace/open-hardware-bom/assets，输出本目录。
本文件为开源库内副本，默认读写仓库 assets/。
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cover_copy import BRAND, LINKS, COPY
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
# 右侧宣传位两块板（kaataa3d 高精度 3D 截图裁主体，无 UI 框）：
# (文件, x, y, 图宽, 图高)；标签条在图下方 40px，文字走文字层/og 绘制
BOARD_CARDS = [('esp-mosaico-v2.jpg', 916, 170, 578, 340),
               ('esp32-s3-kaataa.jpg', 916, 564, 578, 196)]

SERIF_TTC = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SANS_TTC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SANSB_TTC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
DEJAVU_SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
FACE = {'ja': 0, 'ko': 1, 'zh': 2}  # Noto CJK ttc: JP=0 KR=1 SC=2

INK = (13, 42, 46); TEAL = (14, 159, 143); TEALD = (10, 120, 108)
AMBER = (245, 166, 35); GREY = (92, 112, 114)
W, H = 1600, 900
DX, DY, DW, DH = 880, 80, 650, 725


def font(lang, sz, kind='sans'):
    if lang == 'en':
        p = {'serif': DEJAVU_SERIF_B, 'sans': DEJAVU, 'sansb': DEJAVU_B}[kind]
        return ImageFont.truetype(p, sz)
    p = {'serif': SERIF_TTC, 'sans': SANS_TTC, 'sansb': SANSB_TTC}[kind]
    return ImageFont.truetype(p, sz, index=FACE[lang])


def fit(lang, text, kind, max_w, start_sz, min_sz=12):
    sz = start_sz
    while sz > min_sz:
        f = font(lang, sz, kind)
        if f.getlength(text) <= max_w:
            return f
        sz -= 1
    return font(lang, min_sz, kind)


def thumb(name, w, h):
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)))
    x = (im.width - w) // 2; y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def contain(name, w, h):
    """等比完整放入 w×h（不裁主体），返回 (图, x偏移, y偏移)。"""
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    s = min(w / im.width, h / im.height)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))),
                   Image.LANCZOS)
    return im, (w - im.width) // 2, (h - im.height) // 2


def rr(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)


def base_canvas():
    """渐变底 + 点阵 + 右面板 + 五零件卡（无任何文字）。"""
    t = 0.65
    img = Image.new('RGB', (W, H), (243, 250, 248))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for (cx, cy, r, col, ph) in [(260, 90, 380, (14, 200, 180, 70), 0), (760, 40, 340, (120, 220, 200, 60), 2),
                                 (1450, 120, 360, (90, 180, 230, 55), 4), (1300, 860, 380, (245, 190, 90, 65), 1),
                                 (120, 820, 320, (160, 230, 205, 60), 3)]:
        dx = math.sin(t * 6.283 + ph) * 36; dy = math.cos(t * 6.283 + ph) * 22
        od.ellipse([cx - r + dx, cy - r + dy, cx + r + dx, cy + r + dy], fill=col)
    ov = ov.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(img.convert('RGBA'), ov).convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, 7], fill=TEAL)
    for gx in range(880, 1580, 46):
        for gy in range(60, 870, 46):
            d.ellipse([gx, gy, gx + 5, gy + 5], fill=(14, 140, 128, 110))
    # 右侧两块板面板（框标题/kaataa3d 是文字层，不进底图；进度条无字保留）
    rr(d, [DX, DY, DX + DW, DY + DH], 34, fill=(255, 255, 255, 190), outline=TEAL, width=3)
    d.line([DX + 36, DY + 68, DX + DW - 36, DY + 68], fill=(215, 232, 227), width=6)
    d.line([DX + 36, DY + 68, DX + DW - 36, DY + 68], fill=AMBER, width=6)
    # 两块板卡：深色图区（与截图底色相近）+ 空白标签条（标签文字走 HTML 层）
    for name, (x, y, w, h) in [(c[0], c[1:]) for c in BOARD_CARDS]:
        sh = Image.new('RGBA', (w + 30, h + 70), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        rr(sd, [15, 18, w + 15, h + 58], 18, fill=(20, 70, 66, 60))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        img.paste(sh, (x - 15, y - 12), sh)
        d = ImageDraw.Draw(img, 'RGBA')
        rr(d, [x, y, x + w, y + h + 40], 16, fill=(255, 255, 255, 255))
        rr(d, [x, y, x + w, y + h], 16, fill=(35, 40, 46, 255))
        # 模糊放大版作底衬，消除截图渐变底与图区填充色的接缝
        bg = thumb(name, w, h).filter(ImageFilter.GaussianBlur(28))
        mask = Image.new('L', (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], 16, fill=255)
        img.paste(bg, (x, y), mask)
        im, ox, oy = contain(name, w, h)
        img.paste(im, (x + ox, y + oy))
        d = ImageDraw.Draw(img, 'RGBA')
        rr(d, [x, y, x + w, y + h + 40], 16, outline=(255, 255, 255), width=3)
    return img


def render_og(lang='zh'):
    """og 例外：同配置生成含文字静态图（仅中文版对外）。"""
    c = COPY[lang]
    img = base_canvas()
    d = ImageDraw.Draw(img, 'RGBA')
    rr(d, [84, 72, 470, 132], 30, fill=(255, 255, 255, 225), outline=(190, 220, 213), width=2)
    d.ellipse([112, 94, 130, 112], fill=TEAL)
    d.text((146, 88), BRAND, font=font('zh', 30), fill=INK)
    for i, (line, col) in enumerate(zip(c['title'], [INK, TEALD])):
        d.text((84, 178 + i * 90), line, font=fit(lang, line, 'serif', 740, 76), fill=col)
    d.text((86, 376), c['subtitle'], font=fit(lang, c['subtitle'], 'sans', 740, 27), fill=GREY)
    for i, (big, small) in enumerate(c['badges']):
        x = 84 + i * 252
        rr(d, [x, 438, x + 232, 540], 22, fill=(255, 255, 255, 215), outline=(195, 224, 217), width=2)
        bf = fit('en', big, 'sansb', 184, 46) if big.isdigit() else fit(lang, big, 'serif', 184, 46)
        d.text((x + 24, 456), big, font=bf, fill=TEALD)
        d.text((x + 24, 510), small, font=fit(lang, small, 'sans', 184, 19, 13), fill=GREY)
    rr(d, [84, 578, 824, 678], 50, fill=(255, 255, 255, 215), outline=(195, 224, 217), width=2)
    d.line([140, 640, 768, 640], fill=TEAL, width=6)
    for i, s in enumerate(c['stages']):
        x = 140 + 628 * i / 4
        d.text((x, 600), s, font=fit(lang, s, 'sans', 140, 23), fill=INK, anchor='ma')
        d.ellipse([x - 10, 630, x + 10, 650], fill=TEAL)
    d.ellipse([768 - 17, 623, 768 + 17, 657], fill=(255, 205, 85, 150))
    d.ellipse([768 - 9, 631, 768 + 9, 649], fill=AMBER)
    d.text((86, 716), c['bottom'], font=fit(lang, c['bottom'], 'sans', 740, 25), fill=INK)
    for i, link in enumerate(LINKS):
        d.text((86, 788 + i * 36), link, font=font('en', 23), fill=GREY)
    d.text((DX + 36, DY + 22), c['frame_title'],
           font=fit(lang, c['frame_title'], 'sans', DW - 72 - 170, 30), fill=INK)
    d.text((DX + DW - 36, DY + 28), 'kaataa3d', font=font('en', 28, 'sansb'), fill=TEALD, anchor='ra')
    for label, (_, x, y, w, h) in zip(c['parts'], BOARD_CARDS):
        d.text((x + 14, y + h + 8), label, font=fit(lang, label, 'sans', w - 28, 22, 13), fill=INK)
    return img


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    base = base_canvas()
    p = os.path.join(OUT, 'cover-base-v2.png'); base.save(p)
    print(f'base: {p} {base.width}x{base.height} {os.path.getsize(p)} bytes')
    og = render_og('zh')
    p = os.path.join(OUT, 'cover-v2.png'); og.save(p)  # og 例外静态图（中文版）
    print(f'og-zh: {p} {og.width}x{og.height} {os.path.getsize(p)} bytes')
