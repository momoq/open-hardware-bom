#!/usr/bin/env python3
"""AI 硬件工坊需求拆解服务器中转（Grok）。

前端只调本站 /tools/decompose-api，Key 只在服务器环境文件里，不下发浏览器。
配置（环境变量，systemd EnvironmentFile 指向 root 600 文件）：
  GROK_API_KEY   必填，服务端密钥
  GROK_BASE_URL  默认 https://api.x.ai/v1（OpenAI 兼容中转可改此项）
  GROK_MODEL     默认 grok-4.1-fast
限流：单 IP 10 次/小时、30 次/天；全站 300 次/天；输入 ≤200 字。
失败返回非 200 + error，前端降级本地规则并明示。
"""
import json, os, re, time, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from collections import defaultdict, deque

KEY = os.environ.get("GROK_API_KEY", "")
BASE = os.environ.get("GROK_BASE_URL", "https://api.x.ai/v1").rstrip("/")
MODEL = os.environ.get("GROK_MODEL", "grok-4.1-fast")
PORT = int(os.environ.get("DECOMPOSE_PORT", "8791"))
STATE = os.environ.get("DECOMPOSE_STATE", "/root/hw-decompose-state.json")

PROMPT = (
    "你是硬件点子拆解助手（hardware-idea-decompose）。把用户的一句话想法拆成结构化点子草稿，"
    "只输出一个 JSON 对象，不要 Markdown 代码围栏，不要解释。字段："
    "{titleTemplate,pitchTemplate,scene,aiCapability,platform:{recommended,recommendedBoard,reason,"
    "alternatives:[{platform,board,tradeoff}],tradeoffs},hardware,aiApproach,functions:[string],"
    "parts:[{name,qty,role,optional}],steps:[{stage,title,detail,gate} 共5段：创意/仿真/采购/组装/成品],"
    "risks:[string],scoreSuggestion:{difficulty,feasibility,fun,usefulness},tags}。"
    "parts 用可购买的通用模块名（如 ESP32-S3 开发板、INMP441 麦克风模块），不要写价格"
    "（价格由本地价格册匹配，不编价）；仿真段写 iterx check/build/sim 验证点与采购闸门；"
    "平台推荐要给理由与备选取舍；默认整机 ¥100 内验证，超了说明贵在哪。"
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
            return self.send_json(502, {"error": f"AI 服务返回 HTTP {e.code}，已降级本地规则"})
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

if __name__ == "__main__":
    load_state()
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
