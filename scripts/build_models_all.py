#!/usr/bin/env python3
"""Generate GLB for every part not covered by build_models.py (55 board-class).

Route: photo-template — product photo (assets/*.jpg, credits in CREDITS.md)
as top texture over a shape template chosen by category/keywords; typical
dimensions estimated from the part class. All models are 3D reconstructions,
not official renders. Deterministic per slug. Merges into data/models.json
keeping the existing 55 + assembly entries untouched.
"""
import json, math, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from build_models import GLB, photo_texture, pcb_texture, ROOT, OUT

# ---------- classification ----------
def classify(p):
    if p["slug"] == "m5stack-chain-captain": return "box"  # 整机控制器，官方 56x40x17mm，照片贴图示意
    n, c = p["name"], p["category"]
    def has(*ks): return any(k in n for k in ks)
    if has("机械臂", "myCobot", "SO-101", "SO-ARM"): return "arm"
    if has("机器狗", "四足", "Go2", "Pupper"): return "dog"
    if has("无人机", "Mini 4K", "Pocket 3"): return "drone"
    if has("眼镜", "XREAL", "Quest"): return "glasses"
    if has("手环", "手表"): return "watch"
    if has("底盘", "小车", "履带"): return "chassis"
    if has("灯带", "灯串", "霓虹", "光纤灯"): return "strip"
    if has("杜邦线", "数据线", "排线", "HDMI 线", "连接线", "鳄鱼夹", "延长线", "OTG", "取电线", "插头线", "控制线", "漏水绳", "导电线", "探头线"): return "cable"
    if has("耗材", "PLA", "PETG", "TPU") and has("耗材"): return "spool"
    if has("18650", "21700", "锂电池", "电芯", "镍氢", "纽扣电池") and not has("盒", "模块", "保护", "充电器", "平衡"): return "battery"
    if has("舵机") and not has("驱动", "云台"): return "servo"
    if has("步进电机", "NEMA", "28BYJ"): return "stepper"
    if has("电机", "马达", "气泵", "推杆", "电磁铁", "振子", "振动"): return "motor"
    if has("喇叭", "扬声器", "耳机单元", "骨传导"): return "speaker"
    if has("风扇"): return "fan"
    if has("轮") and not has("驱动"): return "wheel"
    if has("轴承", "联轴器", "齿轮", "同步轮", "磁铁", "弹簧", "拉簧", "万向节", "链轮"): return "roundpart"
    if has("丝杆", "光轴", "导轨", "铝型材", "同步带", "链条"): return "rail"
    if has("DHT22", "DHT11"): return "smallbox"
    if has("18650") and has("TP4056"): return "battery"
    if has("摄像头", "相机", "Camera", "镜头", "LIDAR", "Livox", "RealSense", "OAK", "热成像", "Lepton", "MLX90640", "RPLIDAR"): return "camera"
    if c == "显示" or has("墨水屏", "OLED", "TFT", "LCD", "数码管", "点阵", "显示屏", "价签", "BOOX", "文石"): return "display"
    if has("太阳能板"): return "panel"
    if has("面包板", "洞洞板", "万用板", "亚克力", "碳纤维板", "模型板", "发泡板", "KT板", "镜面玻璃", "柔性 PCB", "FPC", "加热膜", "加热片", "散热片", "导热"): return "sheet"
    if has("外壳", "项目盒", "巢箱", "喂鸟器", "电池盒", "手柄", "键盘", "遥控器", "门锁"): return "box"
    if c in ("工具耗材",) or has("电烙铁", "热风枪", "剥线钳", "压线钳", "斜口钳", "镊子", "螺丝刀", "胶枪", "吸锡", "第三只手", "万用表", "示波器", "逻辑分析仪", "信号发生器", "雕刻机", "CNC", "打印机", "Bambu", "拓竹", "投影仪", "冰箱", "空调", "逆变器", "充电宝", "适配器", "记录仪", "定位器", "开关 单键", "开关 双键", "智能插座", "温湿度计", "检测仪", "温度计", "HackRF", "RTL-SDR", "Saleae", "DSLogic", "Mac mini", "迷你主机", "SE5", "盒子"): return "box"
    if has("探头", "土壤", "NPK", "EC/pH", "风速", "风向", "雨量", "流量", "浮球", "水位", "TDS", "热电偶", "DS18B20"): return "probe"
    if has("天线"): return "antenna"
    if has("扎带", "螺丝包", "胶", "砂纸", "热缩", "胶带", "焊锡", "助焊", "松香", "硅脂", "棉棒", "端子", "排针", "连接器", "插座", "座", "开关", "按键", "编码器", "摇杆", "蜂鸣器", "LED 灯珠", "电阻包", "电容包", "保险丝", "铜柱", "microSD", "SD 卡", "雾化片", "吸盘", "滴灌"): return "smallbox"
    return "module"

DIMS = {  # W,L,H mm typical
 "module": (28, 42, 8), "display": (40, 60, 6), "box": (70, 100, 35),
 "smallbox": (30, 45, 18), "battery": (18, 65, 18), "servo": (23, 32, 28),
 "stepper": (42, 42, 40), "motor": (25, 45, 25), "speaker": (40, 40, 18),
 "fan": (50, 50, 15), "wheel": (65, 65, 28), "roundpart": (30, 30, 14),
 "rail": (20, 160, 12), "camera": (38, 38, 30), "panel": (110, 160, 4),
 "sheet": (90, 130, 5), "probe": (20, 90, 16), "antenna": (12, 110, 8),
 "cable": (90, 110, 14), "strip": (14, 170, 5), "spool": (200, 200, 70),
 "arm": (120, 200, 160), "dog": (110, 260, 140), "drone": (140, 180, 60),
 "glasses": (150, 160, 50), "watch": (26, 46, 12), "chassis": (160, 220, 60),
 "tool": (35, 160, 35),
}
CAT_DIMS = {"贵档计算": (90, 110, 30), "贵档视觉定位": (55, 90, 35),
            "贵档仪器通信": (130, 180, 60), "智能家居成品（参照）": (55, 85, 30),
            "汽车电子": (55, 90, 28), "可穿戴健康": (30, 45, 10),
            "农业户外": (35, 70, 30), "家居执行": (40, 60, 35)}

def dims(p, form):
    if p["slug"] == "m5stack-chain-captain": return (56, 40, 17)  # 官方外形尺寸，3D 为重建示意
    n = p["name"]
    m = re.search(r"(\d+(?:\.\d+)?)\s*寸", n)
    if form == "display" and m:
        d = float(m.group(1)) * 25.4
        return (round(d * 0.62), round(d * 0.95), 6)
    if "18650" in n and form == "battery": return (18, 65, 18)
    if "21700" in n: return (21, 70, 21)
    if "CR2032" in n and form == "battery": return (20, 20, 3.2)
    if "AA" in n and form == "battery": return (14, 50, 14)
    if form in ("module", "box") and p["category"] in CAT_DIMS:
        return CAT_DIMS[p["category"]]
    return DIMS[form]

# ---------- builders ----------
def top_photo(g, p, W, L, y):
    g.box("photo", 0, y, 0, W * 0.98, 1.2, L * 0.98)
    g.tex("photo", photo_texture(p, W, L))

def build(p, form, W, L, H):
    g = GLB(); hot = []
    spec = (p.get("spec") or "")[:120]
    def HS(id_, name, desc, x, y, z, side="front"):
        hot.append({"id": id_, "no": len(hot) + 1, "side": side, "name": name,
                    "desc": desc, "posMm": [round(x,1), round(y,1), round(z,1)]})
    if form == "module":
        g.box("plastic", 0, 0, 0, W, 1.6, L)
        top_photo(g, p, W, L, 1.4)
        g.box("chip", 0, 3.2, -L*0.08, W*0.42, 2.4, L*0.3)
        g.box("metal", 0, 3.0, L/2-4, min(W*0.4,9), 3.0, 7)
        for side in (-1, 1):
            for i in range(max(3, int(L/5))):
                g.box("gold", side*(W/2-1.6), 1.2, -L/2+4+i*5, 1.8, 0.8, 1.6)
        HS("main", "主器件 / 模块本体", spec, 0, 7, -L*0.08)
        HS("iface", "接口 / 排针", "接口与针脚定义以官方文档/接线图为准。", W/2-2, 5, L*0.25)
        HS("back", "背面", "背面焊点与丝印示意。", 0, -4, 0, "back")
    elif form == "display":
        g.box("plastic", 0, 0, 0, W, 4, L)
        top_photo(g, p, W, L, 2.6)
        g.box("chip", 0, -3.4, 0, W*0.4, 2.6, L*0.3)
        for i in range(6):
            g.box("gold", -W/2+4+i*(W-8)/5, -2.6, L/2-2, 1.6, 1.2, 2.4)
        HS("screen", "显示面", spec, 0, 7, 0)
        HS("iface", "接口排针", "SPI/I2C/HDMI 等接口以规格为准。", 0, 4, L/2-3)
        HS("back", "驱动板背面", "驱动芯片与排线示意。", 0, -6, 0, "back")
    elif form in ("box", "smallbox"):
        g.box("white", 0, 0, 0, W, H, L)
        top_photo(g, p, W, L, H/2+0.6)
        g.box("plastic", 0, -H/2+2, L/2-1, W*0.3, 4, 2)
        HS("body", "本体", spec, 0, H/2+6, 0)
        HS("iface", "接口 / 按键", "接口位置示意，以实物为准。", W/2-4, H/2+3, L*0.3)
        HS("back", "背面 / 底座", "底座与铭牌示意。", 0, -H/2-4, 0, "back")
    elif form == "battery":
        r = W/2
        if L <= 22:  # coin cell
            g.cyl("metal", 0, 0, 0, r, H, 28)
            HS("cell", "纽扣电池", spec, 0, 6, 0)
        else:
            g.cyl("battery", 0, 0, 0, r, L, 24, axis="x")
            g.cyl("metal", L/2+1, 0, 0, r*0.35, 2.5, 16, axis="x")
            g.cyl("plastic", -L/2+4, 0, 0, r+0.3, 7, 24, axis="x")
            HS("cell", "电芯本体", spec, 0, r+5, 0)
            HS("pole", "正极端", "注意极性与保护板，勿短路。", L/2, r+4, 0)
        HS("back", "负极 / 标签", "容量与规格以标签为准。", -L/4, -r-4, 0, "back")
    elif form in ("servo", "stepper", "motor"):
        if form == "servo":
            g.box("plastic", 0, 0, 0, W, H, L*0.72)
            g.box("white", 0, H/2+3, -L*0.2, 16, 6, 16)
            g.cyl("metal", 0, H/2+7, -L*0.2, 3, 4, 12)
            g.box("white", 0, H/2+9.5, -L*0.2, 34, 2, 6)  # horn
            top_photo(g, p, W, L*0.7, H/2+0.6)
            HS("horn", "舵盘 / 输出轴", spec, 0, H/2+14, -L*0.2)
            HS("body", "舵机本体", "三线：电源/地/信号，电压以规格为准。", W/2-3, H/2+4, L*0.2)
        elif form == "stepper":
            g.box("plastic", 0, 0, 0, W, H, L)
            g.cyl("metal", 0, H/2+7, 0, 2.5, 14, 12)
            g.cyl("shield", 0, H/2+1.5, 0, 11, 3, 20)
            top_photo(g, p, W, L, H/2+0.6)
            HS("shaft", "输出轴", spec, 0, H/2+16, 0)
            HS("body", "电机本体", "相线接驱动板，电流以规格为准。", W/2-4, H/2+4, 0)
        else:
            g.cyl("metal", 0, 0, 0, W/2, L*0.7, 24, axis="x")
            g.cyl("gold", L*0.42, 0, 0, 2.2, L*0.3, 10, axis="x")
            g.box("plastic", -L*0.42, 0, 0, 8, W*0.8, W*0.8)
            HS("shaft", "输出轴", spec, L*0.5, W/2+4, 0)
            HS("body", "电机本体", "供电电压/电流以规格为准。", 0, W/2+5, 0)
        HS("back", "引线 / 底座", "引线颜色定义以规格为准。", 0, -H/2-4, 0, "back")
    elif form == "speaker":
        g.cyl("plastic", 0, 0, 0, W/2, H, 32)
        g.cyl("chip", 0, H/2+1, 0, W*0.36, 3, 32)
        g.cyl("metal", 0, H/2+3, 0, W*0.16, 2.5, 24)
        HS("cone", "振膜 / 防尘帽", spec, 0, H/2+8, 0)
        HS("term", "接线端子", "注意正负极与阻抗匹配功放。", W/2-3, 2, 0)
        HS("back", "磁钢背面", "磁路结构示意。", 0, -H/2-4, 0, "back")
    elif form == "fan":
        g.box("plastic", 0, 0, 0, W, H, L)
        g.cyl("chip", 0, H/2+0.5, 0, W*0.4, 2, 28)
        for i in range(7):
            a = i * 2 * math.pi / 7
            g.box("white", math.cos(a)*W*0.26, H/2+1.2, math.sin(a)*W*0.26, W*0.3, 1.6, W*0.16)
        g.cyl("metal", 0, H/2+2, 0, W*0.14, 3, 20)
        HS("blade", "扇叶", spec, 0, H/2+8, 0)
        HS("frame", "边框 / 安装孔", "四角安装孔示意。", W/2-4, H/2+3, L/2-4)
    elif form == "wheel":
        g.cyl("plastic", 0, 0, 0, W/2, H, 36, axis="x")
        g.cyl("white", 0, 0, 0, W*0.3, H+2, 24, axis="x")
        g.cyl("metal", 0, 0, 0, 4, H+6, 12, axis="x")
        for i in range(12):
            a = i * math.pi / 6
            g.box("chip", 0, math.cos(a)*W*0.46, math.sin(a)*W*0.46, H*0.9, 5, 5)
        HS("tire", "轮胎 / 轮体", spec, 0, W/2+5, 0)
        HS("hub", "轮毂 / 轴孔", "轴孔规格以规格为准。", H/2+4, 6, 0)
    elif form == "roundpart":
        g.cyl("metal", 0, 0, 0, W/2, H, 32)
        g.cyl("chip", 0, 0, 0, W*0.22, H+2, 20)
        top_photo(g, p, W*0.9, L*0.9, H/2+1.2)
        HS("body", "本体", spec, 0, H/2+7, 0)
        HS("bore", "内孔 / 配合面", "配合尺寸以规格为准。", W/2-3, H/2+3, 0)
    elif form == "rail":
        g.box("metal", 0, 0, 0, W, H, L)
        g.box("chip", 0, H/2+3, 0, W*1.7, 7, 34)
        top_photo(g, p, W, L*0.5, H/2+0.6)
        HS("rail", "导轨 / 型材本体", spec, 0, H/2+6, -L*0.3)
        HS("slider", "滑块 / 螺母", "滑块位置示意，可沿轨移动。", 0, H/2+10, 0)
    elif form == "camera":
        g.box("plastic", 0, 0, 0, W, H*0.55, L)
        top_photo(g, p, W, L, H*0.28+0.6)
        g.cyl("chip", 0, H*0.42, 0, W*0.3, H*0.45, 28)
        g.cyl("screen", 0, H*0.68, 0, W*0.2, 2.5, 28)
        HS("lens", "镜头", spec, 0, H*0.75+5, 0)
        HS("board", "传感器板", "排线/接口以规格为准。", W/2-3, 6, L*0.3)
        HS("back", "背面接口", "CSI/USB/网口示意。", 0, -H*0.3-4, 0, "back")
    elif form == "panel":
        g.box("plastic", 0, 0, 0, W, 3, L)
        top_photo(g, p, W, L, 2.2)
        g.box("white", 0, -3.5, L*0.3, 24, 5, 18)
        HS("cells", "光伏板面", spec, 0, 8, 0)
        HS("jbox", "接线盒", "正负极引出线示意。", 0, -8, L*0.3, "back")
    elif form == "sheet":
        g.box("white", 0, 0, 0, W, H, L)
        top_photo(g, p, W, L, H/2+0.6)
        HS("sheet", "板材 / 本体", spec, 0, H/2+6, 0)
        HS("edge", "边缘 / 孔位", "裁切与孔位以实物为准。", W/2-4, H/2+3, L/2-4)
    elif form == "probe":
        g.cyl("metal", 0, 0, -L*0.18, W*0.22, L*0.64, 16, axis="x")
        g.box("plastic", -L*0.42, 0, -L*0.18, 16, H, W)
        top_photo(g, p, W, L*0.4, H/2+0.6)
        for i in range(14):  # cable tail
            t = i / 13
            g.box("red", -L*0.5 + t*L*0.1, math.sin(t*2.2)*7, L*0.18 + t*L*0.3, 3.4, 3.4, 3.4)
        HS("tip", "探头 / 传感端", spec, L*0.16, 8, -L*0.18)
        HS("body", "本体 / 变送", "接线定义以规格为准。", -L*0.42, H/2+5, -L*0.18)
    elif form == "antenna":
        g.cyl("plastic", 0, L*0.28, 0, 5.5, L*0.72, 14)
        g.cyl("metal", 0, -L*0.14, 0, 7, 14, 14)
        g.box("chip", 0, -L*0.26, 0, 22, 16, 22)
        HS("rod", "天线振子", spec, 0, L*0.66, 0)
        HS("base", "底座 / 接口", "SMA/IPEX 接口以规格为准。", 0, -L*0.26+12, 0)
    elif form == "cable":
        cols = ["red", "gold", "copper", "chip", "white"]
        for k in range(4):
            off = (k - 1.5) * 9
            for i in range(26):
                t = i / 25
                x = -L/2 + t * L
                z = off + math.sin(t * math.pi * 1.6 + k) * 16
                g.box(cols[k % len(cols)], x, 2 + math.sin(t*math.pi)*4, z, 5.2, 3.6, 3.6)
        g.box("plastic", -L/2-4, 2, -14, 12, 8, 16)
        g.box("plastic", L/2+4, 2, 14, 12, 8, 16)
        HS("cable", "线缆本体", spec, 0, 14, 0)
        HS("conn", "连接器", "针数/接口类型以规格为准。", L/2+4, 10, 14)
    elif form == "strip":
        g.box("white", 0, 0, 0, W, 2.5, L)
        for i in range(16):
            g.box("gold" if i % 2 else "red", 0, 2.6, -L/2+6+i*(L-12)/15, W*0.55, 2.4, 5)
        HS("leds", "LED 灯珠阵列", spec, 0, 9, 0)
        HS("pads", "焊盘 / 供电端", "电压与数据方向以丝印为准。", 0, 6, L/2-4)
    elif form == "spool":
        g.cyl("plastic", 0, -H/2+3, 0, W/2, 6, 40)
        g.cyl("plastic", 0, H/2-3, 0, W/2, 6, 40)
        g.cyl("red", 0, 0, 0, W*0.42, H-10, 40)
        g.cyl("chip", 0, 0, 0, W*0.14, H+2, 24)
        HS("filament", "耗材卷", spec, W*0.3, H/2+6, 0)
        HS("hub", "中心孔", "适配料架轴径以规格为准。", 0, H/2+8, 0)
    elif form == "arm":
        g.cyl("plastic", 0, -H/2+10, 0, 42, 20, 28)
        g.box("white", 0, -H/2+52, 0, 34, 66, 34)
        g.box("white", 26, -H/2+104, 0, 78, 26, 26)
        g.box("plastic", 62, -H/2+132, 0, 24, 52, 24)
        g.box("chip", 62, -H/2+166, 0, 30, 18, 14)
        for (x, y) in [(0, -H/2+84), (58, -H/2+110)]:
            g.cyl("metal", x, y, 0, 13, 30, 20, axis="x")
        HS("base", "底座 / 关节", spec, 0, -H/2+24, 30)
        HS("arm", "大臂 / 小臂", "自由度与负载以规格为准。", 30, -H/2+120, 0)
        HS("gripper", "末端夹爪", "夹爪行程示意。", 62, -H/2+180, 0)
    elif form == "dog":
        g.box("plastic", 0, 10, 0, W*0.72, 62, L*0.62)
        top_photo(g, p, W*0.7, L*0.6, 42)
        g.box("chip", 0, 22, -L*0.42, 54, 40, 34)
        for sx in (-1, 1):
            for sz in (-1, 1):
                g.box("metal", sx*W*0.36, -34, sz*L*0.26, 16, 74, 16)
                g.cyl("chip", sx*W*0.36, -72, sz*L*0.26, 13, 14, 18, axis="x")
        HS("body", "机身", spec, 0, 52, 0)
        HS("head", "头部 / 传感器", "感知模组示意。", 0, 50, -L*0.42)
        HS("leg", "腿部关节", "步态与负载以规格为准。", W*0.36, -20, L*0.26)
    elif form == "drone":
        g.box("white", 0, 0, 0, 62, 30, 96)
        top_photo(g, p, 60, 94, 15.6)
        for sx in (-1, 1):
            for sz in (-1, 1):
                g.box("plastic", sx*52, 4, sz*52, 52, 8, 14)
                g.cyl("chip", sx*76, 8, sz*52, 9, 10, 14)
                g.box("chip", sx*76, 15, sz*52, 58, 2, 7)
        g.cyl("screen", 0, -20, -38, 11, 16, 18)
        HS("body", "机身", spec, 0, 24, 0)
        HS("rotor", "旋翼", "桨叶尺寸以规格为准。", 76, 24, -52)
        HS("gimbal", "云台相机", "云台行程示意。", 0, -32, -38, "back")
    elif form == "glasses":
        for sx in (-1, 1):
            g.box("screen", sx*36, 0, -30, 58, 44, 5)
            g.box("plastic", sx*68, 6, 28, 10, 14, 118)
        g.box("plastic", 0, 16, -30, 150, 10, 8)
        HS("lens", "镜片 / 显示", spec, -36, 32, -30)
        HS("temple", "镜腿 / 主控", "电池与主控位置示意。", 68, 22, 28)
    elif form == "watch":
        g.box("plastic", 0, 0, 0, W, H, L)
        top_photo(g, p, W, L, H/2+0.6)
        for sz in (-1, 1):
            g.box("chip", 0, -2, sz*(L/2+34), W*0.78, 3.5, 68)
        HS("face", "表盘 / 屏幕", spec, 0, H/2+7, 0)
        HS("strap", "表带", "表带材质以规格为准。", 0, 4, L/2+40)
    elif form == "chassis":
        g.box("plastic", 0, 8, 0, W, 10, L)
        top_photo(g, p, W, L, 13.6)
        for sx in (-1, 1):
            for sz in (-1, 1):
                g.cyl("chip", sx*(W/2+6), -12, sz*L*0.34, 30, 22, 28, axis="x")
                g.cyl("metal", sx*(W/2+6), -12, sz*L*0.34, 11, 24, 18, axis="x")
        g.box("chip", 0, 20, -L*0.2, 50, 14, 50)
        HS("deck", "底盘板", spec, 0, 24, L*0.25)
        HS("wheel", "驱动轮", "电机与轮径以规格为准。", W/2+8, 16, L*0.34)
    else:
        g.box("white", 0, 0, 0, W, H, L); top_photo(g, p, W, L, H/2+0.6)
        HS("body", "本体", spec, 0, H/2+6, 0)
    return g, hot

def main():
    parts = json.load(open(ROOT / "data/parts.json"))["parts"]
    doc = json.load(open(ROOT / "data/models.json"))
    models = doc["models"]
    todo = [p for p in parts if p["slug"] not in models]
    print("todo", len(todo))
    from collections import Counter
    forms = Counter()
    for p in todo:
        form = classify(p); W, L, H = dims(p, form)
        g, hot = build(p, form, W, L, H)
        size = g.write(OUT / f"{p['slug']}.glb",
                       {"slug": p["slug"], "route": "photo", "form": form,
                        "note": "3D reconstruction (photo texture + shape template), not an official render",
                        "hotspots": hot})
        models[p["slug"]] = {
            "file": f"assets/models/{p['slug']}.glb", "bytes": size, "route": "photo",
            "source": ("照片贴图+盒体模板重建示意：官方外形 56x40x17mm，产品图见 CREDITS.md，非官方渲染"
                       if p["slug"] == "m5stack-chain-captain" else
                       "照片贴图+形状模板重建：产品图见 CREDITS.md，尺寸为典型值估算"),
            "dimsMm": [W, L], "form": form, "hotspots": hot}
        forms[form] += 1
    doc["meta"] = {"note": "3D 重建示意、非官方渲染；ref=官方尺寸/参考设计，photo=照片贴图+形状模板；参数以官方文档/BOM为准",
                   "count": len(models)}
    json.dump(doc, open(ROOT / "data/models.json", "w"), ensure_ascii=False, indent=1)
    print("forms", dict(forms))
    print("total models", len(models))
    total = sum(m["bytes"] for m in models.values())
    print("total MB", round(total/1e6, 1), "avg KB", round(total/len(models)/1024))

if __name__ == "__main__":
    main()
