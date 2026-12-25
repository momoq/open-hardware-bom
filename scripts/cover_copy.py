#!/usr/bin/env python3
"""造物工坊 IdeaForge 宣传图文案配置（单一事实源）。

2026-12-23 泉定：文字可配置、图片只做贴图，不要把文字做进图片。
- 网页（tangoai.club 首页 Hero / 开源叙事 Hero）：无字底图 cover-base.png
  + HTML/CSS 文字层，文字走四语 i18n（网站 data-ifl 键 / 开源 EXACT·JA·KO 字典），
  切语言只换文字不换图。本文件文案与两处 i18n 字典须保持一致，改文案先改这里再同步字典。
- 例外 og 图：社交分享抓取不执行 HTML 叠字，只能用静态图。og 由 cover_build.py
  读本配置生成中文版静态图（ideaforge-cover.png / 开源 assets/cover.png），
  这是唯一把文字做进图片的产物，注明例外。
- README 封面：markdown 无法叠字，用带字版 cover.png（同 og 例外，
  2026-12-25 泉令）+ README 正文文字说明（图片+文字）。
- 右侧宣传位（2026-12-25 泉令）：ESP-Mosaico（醒目大图）+ ESP32-S3
  两块板，图为泉用 kaataa3d 制作的高精度 3D 截图裁主体（无 UI 框）；
  板名/价格标签走文字层，不进无字底图。
"""
BRAND = '造物工坊 · IdeaForge'
LINKS = ['tangoai.club/tools/hardware.html', 'github.com/momoq/open-hardware-bom']

COPY = {
    'zh': dict(
        title=('把想法，', '做成真的。'),
        subtitle='做硬件应该像做软件一样简单',
        badges=[('600', '项元器件 · 全部 3D'), ('89', '项 Amazon 美元价已核'), ('五段', '创意到成品流水线')],
        stages=['创意', '仿真', '采购', '组装', '成品'],
        bottom='一句话拆解创意 → 方案 + BOM 预估单',
        frame_title='高精度 3D · 泉用 kaataa3d 制作',
        parts=['ESP-Mosaico · ESP32-S31  ¥425–648', 'ESP32-S3 开发板  ¥10.4–18'],
    ),
    'en': dict(
        title=('Ideas,', 'made real.'),
        subtitle='Building hardware should be as easy as building software',
        badges=[('600', 'parts · all in 3D'), ('89', 'Amazon prices checked'), ('5 steps', 'idea to finished product')],
        stages=['Idea', 'Simulate', 'Buy', 'Build', 'Done'],
        bottom='Describe it in one line → plan + BOM estimate',
        frame_title='High-detail 3D · made by Quan with kaataa3d',
        parts=['ESP-Mosaico · ESP32-S31  ¥425–648', 'ESP32-S3 dev board  ¥10.4–18'],
    ),
    'ja': dict(
        title=('アイデアを、', '本物に。'),
        subtitle='ハードウェア作りは、ソフトウェア作りと同じくらい簡単に',
        badges=[('600', '部品 · すべて3D'), ('89', 'Amazon価格を確認済み'), ('5段階', 'アイデアから完成品まで')],
        stages=['アイデア', '検証', '購入', '組立', '完成'],
        bottom='一文で伝える → 方案 + BOM見積もり',
        frame_title='高精度3D · 泉がkaataa3dで制作',
        parts=['ESP-Mosaico · ESP32-S31  ¥425–648', 'ESP32-S3 開発ボード  ¥10.4–18'],
    ),
    'ko': dict(
        title=('아이디어를', '진짜로。'),
        subtitle='하드웨어 만들기는 소프트웨어 만들기만큼 쉬워야 합니다',
        badges=[('600', '부품 · 전부 3D'), ('89', 'Amazon 가격 확인 완료'), ('5단계', '아이디어에서 완성품까지')],
        stages=['아이디어', '검증', '구매', '조립', '완성'],
        bottom='한 문장으로 설명 → 계획 + BOM 견적',
        frame_title='고정밀 3D · Quan이 kaataa3d로 제작',
        parts=['ESP-Mosaico · ESP32-S31  ¥425–648', 'ESP32-S3 개발보드  ¥10.4–18'],
    ),
}
