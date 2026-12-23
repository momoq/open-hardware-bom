#!/usr/bin/env python3
"""造物工坊 IdeaForge 宣传图文案配置（单一事实源）。

2026-12-23 泉定：文字可配置、图片只做贴图，不要把文字做进图片。
- 网页（tangoai.club 首页 Hero / 开源叙事 Hero）：无字底图 cover-base.png
  + HTML/CSS 文字层，文字走四语 i18n（网站 data-ifl 键 / 开源 EXACT·JA·KO 字典），
  切语言只换文字不换图。本文件文案与两处 i18n 字典须保持一致，改文案先改这里再同步字典。
- 例外 og 图：社交分享抓取不执行 HTML 叠字，只能用静态图。og 由 cover_build.py
  读本配置生成中文版静态图（ideaforge-cover.png / 开源 assets/cover.png），
  这是唯一把文字做进图片的产物，注明例外。
- README 封面：markdown 无法叠字，用无字底图 + README 正文文字说明。
"""
BRAND = '造物工坊 · IdeaForge'
LINKS = ['tangoai.club/tools/hardware.html', 'github.com/momoq/open-hardware-bom']

COPY = {
    'zh': dict(
        title=('把想法，', '做成真的。'),
        subtitle='做硬件应该像做软件一样简单',
        badges=[('598', '项元器件 · 全部 3D'), ('89', '项 Amazon 美元价已核'), ('五段', '创意到成品流水线')],
        stages=['创意', '仿真', '采购', '组装', '成品'],
        bottom='一句话拆解创意 → 方案 + BOM 预估单',
        frame_title='桌面 AI 助手 · 组装完成 ✓',
        parts=['ESP32-S3  ¥10.4–18', 'OLED 屏', 'INMP441 麦克风', 'DHT22 温湿度', '3W 喇叭'],
    ),
    'en': dict(
        title=('Ideas,', 'made real.'),
        subtitle='Building hardware should be as easy as building software',
        badges=[('598', 'parts · all in 3D'), ('89', 'Amazon prices checked'), ('5 steps', 'idea to finished product')],
        stages=['Idea', 'Simulate', 'Buy', 'Build', 'Done'],
        bottom='Describe it in one line → plan + BOM estimate',
        frame_title='Desktop AI assistant · assembled ✓',
        parts=['ESP32-S3  ¥10.4–18', 'OLED display', 'INMP441 microphone', 'DHT22 temp+humidity', '3W speaker'],
    ),
    'ja': dict(
        title=('アイデアを、', '本物に。'),
        subtitle='ハードウェア作りは、ソフトウェア作りと同じくらい簡単に',
        badges=[('598', '部品 · すべて3D'), ('89', 'Amazon価格を確認済み'), ('5段階', 'アイデアから完成品まで')],
        stages=['アイデア', '検証', '購入', '組立', '完成'],
        bottom='一文で伝える → 方案 + BOM見積もり',
        frame_title='デスクトップAIアシスタント · 組立完了 ✓',
        parts=['ESP32-S3  ¥10.4–18', 'OLEDディスプレイ', 'INMP441 マイク', 'DHT22 温湿度', '3W スピーカー'],
    ),
    'ko': dict(
        title=('아이디어를', '진짜로。'),
        subtitle='하드웨어 만들기는 소프트웨어 만들기만큼 쉬워야 합니다',
        badges=[('598', '부품 · 전부 3D'), ('89', 'Amazon 가격 확인 완료'), ('5단계', '아이디어에서 완성품까지')],
        stages=['아이디어', '검증', '구매', '조립', '완성'],
        bottom='한 문장으로 설명 → 계획 + BOM 견적',
        frame_title='데스크톱 AI 어시스턴트 · 조립 완료 ✓',
        parts=['ESP32-S3  ¥10.4–18', 'OLED 디스플레이', 'INMP441 마이크', 'DHT22 온습도', '3W 스피커'],
    ),
}
