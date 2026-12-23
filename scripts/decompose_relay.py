#!/usr/bin/env python3
"""AI 硬件工坊需求拆解服务器中转（任意 OpenAI 兼容厂商：Grok/DeepSeek/OpenAI/通义/智谱/Kimi/自定义）。

前端只调本站 /tools/decompose-api，Key 只在服务器环境文件里，不下发浏览器。
配置（环境变量，systemd EnvironmentFile 指向 root 600 文件）：
  AI_API_KEY    必填，服务端密钥（兼容旧名 GROK_API_KEY）
  AI_BASE_URL   默认 https://api.x.ai/v1（兼容旧名 GROK_BASE_URL；DeepSeek 填
                https://api.deepseek.com/v1，通义填 https://dashscope.aliyuncs.com/compatible-mode/v1，
                智谱填 https://open.bigmodel.cn/api/paas/v4，Kimi 填 https://api.moonshot.cn/v1，
                OpenAI 填 https://api.openai.com/v1）
  AI_MODEL      默认 grok-4.1-fast（兼容旧名 GROK_MODEL）
用途：浏览器直连被 CORS 拦截的厂商，经本中转转发；前端接口地址填中转地址即可。
限流：单 IP 10 次/小时、30 次/天；全站 300 次/天；输入 ≤200 字。
失败返回非 200 + error，前端降级本地规则并明示。
"""
import html as _html, ipaddress, json, os, re, socket, time, urllib.parse, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from collections import defaultdict, deque

KEY = os.environ.get("AI_API_KEY") or os.environ.get("GROK_API_KEY", "")
BASE = (os.environ.get("AI_BASE_URL") or os.environ.get("GROK_BASE_URL")
        or "https://api.x.ai/v1").rstrip("/")
MODEL = os.environ.get("AI_MODEL") or os.environ.get("GROK_MODEL") or "grok-4.1-fast"
PORT = int(os.environ.get("DECOMPOSE_PORT", "8791"))
STATE = os.environ.get("DECOMPOSE_STATE", "/root/hw-decompose-state.json")

PROMPT = (
    "你是硬件点子拆解助手（hardware-idea-decompose）。把用户的一句话想法拆成结构化点子草稿，"
    "只输出一个 JSON 对象，不要 Markdown 代码围栏，不要解释。字段："
    "{titleTemplate,pitchTemplate,scene,aiCapability,platform:{recommended,recommendedBoard,reason,"
    "alternatives:[{platform,board,tradeoff}],tradeoffs},hardware,aiApproach,functions:[string],"
    "parts:[{name,qty,kind,role,optional}],steps:[{stage,title,detail,gate} 共5段：创意/仿真/采购/组装/成品],"
    "risks:[string],scoreSuggestion:{difficulty,feasibility,fun,usefulness},tags}。"
    "枚举词表（只能从中选，不得自创）：platform.recommended 与 alternatives[].platform ∈ "
    "[ESP32,树莓派,Arduino,Jetson,RK3588/国产AI板,M5Stack,Seeed XIAO,micro:bit,智能眼镜,"
    "AI 摄像头模组,语音模块,机器人套件,可穿戴设备,其他]，具体板型写 recommendedBoard/board；"
    "scene ∈ [桌面,家居,阳台/户外,可穿戴,机器人,教育/娱乐,办公,出行]；"
    "aiCapability ∈ [大模型对话,视觉识别,离线语音,本地大模型,多模态理解,内容生成,传感分析,"
    "动作识别,健康分析]。"
    "parts 每项必须带 kind 与 role：kind ∈ [core,aux,optional]，core=核心件（主控/核心输入输出/"
    "驱动/供电/必需结构）、aux=辅料（面包板/杜邦线/螺丝/支架等）、optional=可选件（扩容/升级/备选），"
    "且 optional 布尔与 kind=optional 保持一致（kind=optional 时 optional=true，其余 false）；"
    "role 写该件用途。BOM 要闭包：主控、输入、输出、驱动、供电、结构、辅料不漏。"
    "parts 用可购买的通用模块全名（如 ESP32-S3 开发板、INMP441 麦克风模块、MAX98357 功放模块、"
    "腔体喇叭（带音腔）、0.96寸 OLED 显示屏、18650 锂电池+TP4056 充电模块、防水外壳/项目盒、"
    "AM312 PIR 人体感应模块、门磁开关 MC-38），不要写价格（价格由本地价格册按名匹配，"
    "匹配不上标待核实，不编价）；不要编造冷门型号名。"
    "预算口径：便宜档优先验证，能用便宜平台先验核心链路就不先上贵档；确需贵档在 tradeoffs "
    "说明贵在哪（哪件占大头、为什么绕不开）与便宜替代的取舍，不设整机价格硬上限。"
    "复合场景按安全/失效模式优先：涉及开锁/门禁/安防时以门禁为主框架（失效安全、断电断网状态、"
    "误开防护），视觉识别只是输入子系统；穿戴贴身电池、水电同场（浇花水泵）安全从严，"
    "优先于便宜与方便。需要双主控时（如 MaixCAM 识别+ESP32-S3 执行）在 hardware/aiApproach 写明"
    "分工（视觉板只输出识别事件、执行主控管锁体/继电器/推送/日志）、通信接口与心跳超时不执行、"
    "两板分别供电与共地，parts 中两块主控都列 core。"
    "仿真段写 iterx check/build/sim 验证点与采购闸门（未仿真通过不采购；树莓派/Jetson/RK3588 "
    "标注未仿真、等价验证）；平台推荐要给理由与备选取舍；risks 覆盖精度、供电、云端费用、"
    "机械外壳、隐私安全。"
)

hits = defaultdict(deque)          # ip -> deque[timestamps]
day_count = {"day": "", "n": 0, "ips": {}}

def load_state():
    try:
        d = json.load(open(STATE))
        day_count.update(d)
    except Exception:
        pass

def save_state():
    try:
        tmp = STATE + ".tmp"
        json.dump(day_count, open(tmp, "w"))
        os.replace(tmp, STATE)
    except Exception:
        pass

def rate_ok(ip):
    now = time.time()
    today = time.strftime("%Y-%m-%d")
    if day_count["day"] != today:
        day_count.update({"day": today, "n": 0, "ips": {}})
    q = hits[ip]
    while q and q[0] < now - 3600:
        q.popleft()
    if len(q) >= 10:
        return "请求太频繁：单 IP 每小时最多 10 次 AI 拆解，稍后再试或用本地规则。"
    if day_count["ips"].get(ip, 0) >= 30:
        return "今日 AI 拆解次数已用完（单 IP 每天 30 次），本地规则仍可用。"
    if day_count["n"] >= 300:
        return "今日全站 AI 拆解额度已用完，本地规则仍可用。"
    q.append(now)
    day_count["n"] += 1
    day_count["ips"][ip] = day_count["ips"].get(ip, 0) + 1
    save_state()
    return ""

# ---- 粘贴链接做同款：只抓公开页面元信息（标题/描述/预览图） ----
# SSRF 防护：仅 http/https、解析后 IP 必须为公网、重定向逐跳复检、
# 响应限 512KB / 8 秒、只接受 text/html；不带 cookie、不绕登录与反爬。
link_hits = defaultdict(deque)

def _public_host(host):
    try:
        infos = socket.getaddrinfo(host, None)
    except Exception:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global:
            return False
    return bool(infos)

def fetch_link_meta(url):
    for _ in range(4):
        u = urllib.parse.urlparse(url)
        if u.scheme not in ("http", "https") or not u.hostname or u.username or u.password:
            raise ValueError("链接不合法")
        if u.port and u.port not in (80, 443):
            raise ValueError("只支持标准端口链接")
        if not _public_host(u.hostname):
            raise ValueError("该地址不可达或非公网")
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (compatible; OpenHardwareWorkshop/1.0; +https://tangoai.club/tools/hardware.html)",
            "Accept": "text/html"})
        opener = urllib.request.build_opener(_NoRedirect)
        try:
            with opener.open(req, timeout=8) as r:
                ctype = r.headers.get("Content-Type", "")
                if "text/html" not in ctype:
                    raise ValueError("链接不是网页")
                raw = r.read(512 * 1024)
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                url = urllib.parse.urljoin(url, e.headers["Location"])
                continue
            raise ValueError(f"页面返回 HTTP {e.code}（可能需登录或拦截）")
        text = raw.decode("utf-8", "ignore")
        def pick(pat):
            m = re.search(pat, text, re.I | re.S)
            return _html.unescape(m.group(1)).strip()[:300] if m else ""
        meta = {
            "title": pick(r"""<meta[^>]+property=["']og:title["'][^>]+content=["']([^"']*)""") or pick(r"<title[^>]*>([^<]*)"),
            "description": pick(r"""<meta[^>]+property=["']og:description["'][^>]+content=["']([^"']*)""") or pick(r"""<meta[^>]+name=["']description["'][^>]+content=["']([^"']*)"""),
            "image": pick(r"""<meta[^>]+property=["']og:image["'][^>]+content=["']([^"']*)"""),
            "url": url,
        }
        if meta["image"]:
            meta["image"] = urllib.parse.urljoin(url, meta["image"])
        if not meta["title"] and not meta["description"]:
            raise ValueError("页面没给出标题/描述")
        return meta
    raise ValueError("重定向次数过多")

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass  # 不记录输入与密钥

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.rstrip("/") in ("/health", ""):
            self.send_json(200, {"ok": True, "configured": bool(KEY), "model": MODEL})
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path.rstrip("/") == "/link-meta":
            return self.do_link_meta()
        if self.path.rstrip("/") not in ("/decompose", ""):
            return self.send_json(404, {"error": "not found"})
        if not KEY:
            return self.send_json(503, {"error": "网站 AI 未配置密钥"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 4096:
                return self.send_json(413, {"error": "输入过长"})
            data = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return self.send_json(400, {"error": "请求格式不对"})
        text = str(data.get("input") or "").strip()
        if not text:
            return self.send_json(400, {"error": "先描述你的想法"})
        if len(text) > 200:
            return self.send_json(400, {"error": "想法请控制在 200 字内"})
        ip = (self.headers.get("X-Real-IP") or self.client_address[0]).split(",")[0].strip()
        err = rate_ok(ip)
        if err:
            return self.send_json(429, {"error": err})
        t0 = time.time()
        req = urllib.request.Request(
            BASE + "/chat/completions",
            data=json.dumps({
                "model": MODEL, "temperature": 0.4,
                "messages": [{"role": "system", "content": PROMPT},
                             {"role": "user", "content": text}],
            }).encode(),
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + KEY})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                resp = json.load(r)
        except urllib.error.HTTPError as e:
            try:
                detail = e.read().decode("utf-8", "ignore")[:200]
            except Exception:
                detail = ""
            return self.send_json(502, {"error": f"AI 服务返回 HTTP {e.code}，已降级本地规则",
                                        "detail": detail})
        except Exception:
            return self.send_json(502, {"error": "AI 服务连不上，已降级本地规则"})
        try:
            content = resp["choices"][0]["message"]["content"]
            m = re.search(r"\{[\s\S]*\}", content)
            result = json.loads(m.group(0))
        except Exception:
            return self.send_json(502, {"error": "AI 返回格式异常，已降级本地规则"})
        self.send_json(200, {"result": result, "model": MODEL,
                             "ms": int((time.time() - t0) * 1000)})

    def do_link_meta(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 4096:
                return self.send_json(413, {"error": "输入过长"})
            data = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return self.send_json(400, {"error": "请求格式不对"})
        url = str(data.get("url") or "").strip()
        if len(url) > 500:
            return self.send_json(400, {"error": "链接过长"})
        ip = (self.headers.get("X-Real-IP") or self.client_address[0]).split(",")[0].strip()
        now = time.time(); q = link_hits[ip]
        while q and q[0] < now - 3600:
            q.popleft()
        if len(q) >= 30:
            return self.send_json(429, {"error": "链接解析太频繁，稍后再试"})
        q.append(now)
        try:
            self.send_json(200, fetch_link_meta(url))
        except ValueError as e:
            self.send_json(422, {"error": str(e)})
        except Exception:
            self.send_json(502, {"error": "链接抓取失败"})

if __name__ == "__main__":
    load_state()
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
