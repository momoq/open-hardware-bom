#!/usr/bin/env python3
"""Procedural GLB models for the 55 board-class parts + Xiaozhi assembly.

Two routes, labelled per item in data/models.json:
- ref:   board outline from official published dimensions (source cited),
         procedural PCB texture (traces + silkscreen), template components.
- photo: no public reference design found; product photo (assets/*.jpg,
         credits in CREDITS.md) trimmed and used as board-top texture over
         a template shape. Dimensions are typical-size estimates.
Models are 3D reconstructions, not official renders. Units: metres in GLB,
mm in hotspot data. Deterministic per slug.
"""
import json, struct, io, math, random, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "models"
OUT.mkdir(parents=True, exist_ok=True)

# slug: (Wmm, Lmm, form, color, route, source-note)
# form: devkit|sbc|xiao|pico|hat|round|box|stick|module|display
B = {
 "esp32-s3": (25.4,62.7,"devkit","black","ref","Espressif ESP32-S3-DevKitC-1 PCB V1.1 layout PDF (62.74x25.40mm)"),
 "esp32-cam": (27,40.5,"module","black","ref","Ai-Thinker ESP32-CAM spec 40.5x27mm"),
 "raspberry-pi-5": (56,85,"sbc","green","ref","Raspberry Pi 5 official mechanical drawing 85x56mm"),
 "pi-zero-2w": (30,65,"sbc","green","ref","Raspberry Pi Zero 2 W official 65x30mm"),
 "arduino-uno-r4": (53.4,68.6,"sbc","teal","ref","Arduino Uno R4 WiFi official 68.6x53.4mm"),
 "jetson-orin-nano": (90,103,"sbc","green","photo",""),
 "orange-pi-5": (62,100,"sbc","black","ref","Orange Pi 5 official 100x62mm"),
 "m5stack-cores3": (54,54,"box","white","ref","M5Stack CoreS3 official 54x54x15.5mm"),
 "xiao-esp32s3-sense": (17.5,21,"xiao","black","ref","Seeed XIAO form factor 21x17.5mm"),
 "microbit-v2": (42,52,"sbc","black","ref","micro:bit V2 official 52x42mm"),
 "max98357": (18,19,"module","blue","photo",""),
 "relay-module": (26,50,"module","blue","photo",""),
 "raspberry-pi-pico-2": (21,51,"pico","green","ref","Raspberry Pi Pico 2 official 51x21mm"),
 "pi-27w-power-supply": (45,45,"box","white","photo",""),
 "pi5-active-cooler": (56,65,"hat","silver","photo",""),
 "pi5-official-case": (70,98,"box","redwhite","photo",""),
 "ai-hat-hailo8l": (56,65,"hat","green","ref","Raspberry Pi AI HAT+ HAT form factor 65x56mm"),
 "esp32-s3-box-3": (42,105,"box","white","photo",""),
 "voice-pe-hardware": (84,84,"round","white","photo",""),
 "sensecap-watcher": (45,60,"box","white","photo",""),
 "watchy-board": (38,45,"display","black","photo",""),
 "esp32-c6-board": (25.4,62.7,"devkit","black","ref","Espressif ESP32-C6-DevKitC-1 62.74x25.40mm class"),
 "esp32-p4-board": (70,100,"sbc","black","photo",""),
 "raspberry-pi-pico-2w": (21,51,"pico","green","ref","Raspberry Pi Pico 2 W official 51x21mm"),
 "raspberry-pi-pico-w": (21,51,"pico","green","ref","Raspberry Pi Pico W official 51x21mm"),
 "coral-usb-tpu": (30,65,"stick","white","photo",""),
 "sense-hat": (56,65,"hat","green","ref","Raspberry Pi Sense HAT 65x56mm HAT form factor"),
 "weather-hat": (56,65,"hat","black","photo",""),
 "pi-zero-case": (35,70,"box","redwhite","photo",""),
 "nvme-hat-ssd": (56,65,"hat","green","photo",""),
 "large-storage-drive": (22,80,"stick","black","photo",""),
 "esp32-c3-supermini": (18,22.5,"xiao","black","photo",""),
 "xiao-esp32c6": (17.5,21,"xiao","black","ref","Seeed XIAO form factor 21x17.5mm"),
 "waveshare-esp32-p4": (60,90,"sbc","black","photo",""),
 "esp8266-nodemcu": (31,58,"devkit","black","ref","NodeMCU ESP-12E typical 58x31mm"),
 "arduino-nano-every": (18,45,"pico","teal","ref","Arduino Nano Every official 45x18mm"),
 "stm32-blue-pill": (22,53,"pico","blue","ref","STM32 Blue Pill typical 53x22mm"),
 "rp2040-zero": (18,23.5,"xiao","black","photo",""),
 "xiao-rp2040": (17.5,21,"xiao","black","ref","Seeed XIAO form factor 21x17.5mm"),
 "xiao-nrf52840-sense": (17.5,21,"xiao","black","ref","Seeed XIAO form factor 21x17.5mm"),
 "m5stickc-plus2": (24,48,"display","black","ref","M5StickC Plus2 official 48x24mm class"),
 "m5atoms3": (24,24,"box","white","ref","M5AtomS3 official 24x24mm class"),
 "lilygo-t-display-s3": (25,68,"display","black","photo",""),
 "waveshare-esp32s3-touch-128": (38,38,"round","black","photo",""),
 "orange-pi-zero-3": (35,55,"sbc","black","ref","Orange Pi Zero 3 official 55x35mm"),
 "radxa-zero-3w": (30,65,"sbc","black","ref","Radxa Zero 3W official 65x30mm"),
 "banana-pi-bpi-m5": (60,92,"sbc","green","ref","Banana Pi BPI-M5 official 92x60mm"),
 "hezhou-esp32c3": (20,30,"xiao","black","photo",""),
 "ttgo-t-display": (25,51,"display","black","photo",""),
 "lilygo-t-embed": (33,75,"display","black","photo",""),
 "waveshare-esp32s3-round": (38,38,"round","black","photo",""),
 "raspberry-pi-4": (56,85,"sbc","green","ref","Raspberry Pi 4 official mechanical drawing 85x56mm"),
 "xiao-esp32c3": (17.5,21,"xiao","black","ref","Seeed XIAO form factor 21x17.5mm"),
 "heltec-wifi-lora32-v3": (25.5,50.2,"devkit","black","ref","Heltec WiFi LoRa 32 V3 official 50.2x25.5mm"),
 "lilygo-t-beam": (35,100,"devkit","black","photo",""),
}
COLORS = {"black":(24,26,28),"green":(18,92,52),"teal":(0,130,140),"blue":(20,60,140),
          "white":(235,236,238),"silver":(170,174,178),"redwhite":(200,40,50)}
MATCOL = {"chip":(0.08,0.08,0.09,1),"shield":(0.72,0.74,0.76,1),"metal":(0.78,0.80,0.82,1),
          "gold":(0.83,0.65,0.25,1),"plastic":(0.12,0.12,0.13,1),"white":(0.93,0.93,0.94,1),
          "red":(0.78,0.16,0.20,1),"screen":(0.05,0.10,0.16,1),"copper":(0.72,0.45,0.25,1),
          "battery":(0.25,0.45,0.75,1),"bread":(0.92,0.90,0.85,1)}

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

class GLB:
    def __init__(self): self.groups={}; self.textures={}
    def tex(self,name,im):
        buf=io.BytesIO(); im.convert("RGB").save(buf,"JPEG",quality=82)
        self.textures[name]=buf.getvalue()
    def box(self,mat,cx,cy,cz,dx,dy,dz):
        g=self.groups.setdefault(mat,{"pos":[],"norm":[],"uv":[],"idx":[]})
        x0,x1=(cx-dx/2)/1000,(cx+dx/2)/1000; z0,z1=(cz-dz/2)/1000,(cz+dz/2)/1000
        y0,y1=(cy-dy/2)/1000,(cy+dy/2)/1000
        faces=[((0,1,0),[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],[(0,1),(1,1),(1,0),(0,0)]),
               ((0,-1,0),[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],[(0,0),(1,0),(1,1),(0,1)]),
               ((0,0,1),[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(0,1),(1,1),(1,0),(0,0)]),
               ((0,0,-1),[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],[(0,1),(1,1),(1,0),(0,0)]),
               ((1,0,0),[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],[(0,1),(1,1),(1,0),(0,0)]),
               ((-1,0,0),[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],[(0,1),(1,1),(1,0),(0,0)])]
        for n,cs,uvs in faces:
            base=len(g["pos"])
            for c,uv in zip(cs,uvs): g["pos"].append(c); g["norm"].append(n); g["uv"].append(uv)
            g["idx"]+=[base,base+1,base+2,base,base+2,base+3]
    def cyl(self,mat,cx,cy,cz,r,h,seg=20,axis="y"):
        g=self.groups.setdefault(mat,{"pos":[],"norm":[],"uv":[],"idx":[]})
        for i in range(seg):
            a0,a1=2*math.pi*i/seg,2*math.pi*(i+1)/seg
            pts=[]
            for a,yy in [(a0,-h/2),(a1,-h/2),(a1,h/2),(a0,h/2)]:
                if axis=="y": p=((cx+r*math.cos(a))/1000,(cy+yy)/1000,(cz+r*math.sin(a))/1000); n=(math.cos(a),0,math.sin(a))
                else: p=((cx+yy)/1000,(cy+r*math.cos(a))/1000,(cz+r*math.sin(a))/1000); n=(0,math.cos(a),math.sin(a))
                pts.append((p,n))
            base=len(g["pos"])
            for p,n in pts: g["pos"].append(p); g["norm"].append(n); g["uv"].append((0,0))
            g["idx"]+=[base,base+1,base+2,base,base+2,base+3]
        for sgn in (1,-1):
            base=len(g["pos"]); c=((cx)/1000,(cy+sgn*h/2)/1000,cz/1000) if axis=="y" else ((cx+sgn*h/2)/1000,cy/1000,cz/1000)
            g["pos"].append(c); g["norm"].append((0,sgn,0) if axis=="y" else (sgn,0,0)); g["uv"].append((0,0))
            ring=[]
            for i in range(seg+1):
                a=2*math.pi*i/seg
                if axis=="y": p=((cx+r*math.cos(a))/1000,(cy+sgn*h/2)/1000,(cz+r*math.sin(a))/1000)
                else: p=((cx+sgn*h/2)/1000,(cy+r*math.cos(a))/1000,(cz+r*math.sin(a))/1000)
                ring.append(len(g["pos"])); g["pos"].append(p)
                g["norm"].append((0,sgn,0) if axis=="y" else (sgn,0,0)); g["uv"].append((0,0))
            for i in range(seg):
                g["idx"]+= [base,ring[i+1],ring[i]] if sgn>0 else [base,ring[i],ring[i+1]]
    def write(self,path,extras):
        binbuf=bytearray(); views=[]; accessors=[]; meshes=[]; materials=[]; images=[]; textures=[]
        def add_view(data,target=None):
            off=len(binbuf); binbuf.extend(data)
            while len(binbuf)%4: binbuf.append(0)
            v={"buffer":0,"byteOffset":off,"byteLength":len(data)}
            if target: v["target"]=target
            views.append(v); return len(views)-1
        texidx={}
        for name,data in self.textures.items():
            vi=add_view(data); images.append({"bufferView":vi,"mimeType":"image/jpeg"})
            textures.append({"source":len(images)-1,"sampler":0}); texidx[name]=len(textures)-1
        for mat,g in self.groups.items():
            pos=b"".join(struct.pack("<3f",*p) for p in g["pos"])
            nor=b"".join(struct.pack("<3f",*n) for n in g["norm"])
            uv=b"".join(struct.pack("<2f",*u) for u in g["uv"])
            idx=b"".join(struct.pack("<I",i) for i in g["idx"])
            mins=[min(p[i] for p in g["pos"]) for i in range(3)]
            maxs=[max(p[i] for p in g["pos"]) for i in range(3)]
            accessors.append({"bufferView":add_view(pos,34962),"componentType":5126,"count":len(g["pos"]),"type":"VEC3","min":mins,"max":maxs}); pa=len(accessors)-1
            accessors.append({"bufferView":add_view(nor,34962),"componentType":5126,"count":len(g["norm"]),"type":"VEC3"}); na=len(accessors)-1
            accessors.append({"bufferView":add_view(uv,34962),"componentType":5126,"count":len(g["uv"]),"type":"VEC2"}); ua=len(accessors)-1
            accessors.append({"bufferView":add_view(idx,34963),"componentType":5125,"count":len(g["idx"]),"type":"SCALAR"}); ia=len(accessors)-1
            pbr={"metallicFactor":0.35 if mat in ("shield","metal","gold","copper") else 0.05,"roughnessFactor":0.55}
            if mat in texidx: pbr["baseColorTexture"]={"index":texidx[mat]}
            else: pbr["baseColorFactor"]=list(MATCOL.get(mat,(0.5,0.5,0.5,1)))
            materials.append({"name":mat,"pbrMetallicRoughness":pbr,"doubleSided":True})
            meshes.append({"name":mat,"primitives":[{"attributes":{"POSITION":pa,"NORMAL":na,"TEXCOORD_0":ua},"indices":ia,"material":len(materials)-1}]})
        gltf={"asset":{"version":"2.0","generator":"open-hardware-workshop build_models.py","extras":extras},
              "scene":0,"scenes":[{"nodes":list(range(len(meshes)))}],
              "nodes":[{"mesh":i,"name":m["name"]} for i,m in enumerate(meshes)],
              "meshes":meshes,"materials":materials,"accessors":accessors,"bufferViews":views,
              "buffers":[{"byteLength":len(binbuf)}]}
        if images: gltf["images"]=images; gltf["textures"]=textures; gltf["samplers"]=[{"magFilter":9729,"minFilter":9987,"wrapS":33071,"wrapT":33071}]
        js=json.dumps(gltf).encode()
        while len(js)%4: js+=b" "
        total=12+8+len(js)+8+len(binbuf)
        with open(path,"wb") as f:
            f.write(struct.pack("<4sII",b"glTF",2,total))
            f.write(struct.pack("<I4s",len(js),b"JSON")); f.write(js)
            f.write(struct.pack("<I4s",len(binbuf),b"BIN\0")); f.write(binbuf)
        return total

def pcb_texture(slug,name,W,L,color):
    rng=random.Random(hashlib.md5(slug.encode()).hexdigest())
    tw=512; th=max(256,min(1024,int(512*L/W)))
    im=Image.new("RGB",(tw,th),COLORS[color]); d=ImageDraw.Draw(im)
    base=COLORS[color]; lite=tuple(min(255,c+42) for c in base); dark=tuple(max(0,c-18) for c in base)
    for _ in range(90):
        x,y=rng.randrange(tw),rng.randrange(th); ln=rng.randrange(30,180)
        if rng.random()<0.5: d.line([x,y,x+ln,y],fill=lite,width=2); d.line([x+ln,y,x+ln,y+rng.choice([-40,40])],fill=lite,width=2)
        else: d.line([x,y,x,y+ln],fill=lite,width=2)
        d.ellipse([x-3,y-3,x+3,y+3],fill=(190,160,90))
    for _ in range(46):
        x,y=rng.randrange(14,tw-14),rng.randrange(14,th-14)
        d.rectangle([x-7,y-4,x+7,y+4],outline=dark)
    ink=(235,238,235) if color not in ("white","silver") else (60,64,68)
    d.rectangle([6,6,tw-7,th-7],outline=ink,width=2)
    label=name.encode("ascii","ignore").decode().strip() or slug.upper()
    d.text((tw/2,th*0.86),label[:34],fill=ink,font=font(21),anchor="mm")
    d.text((tw/2,th*0.92),f"{L:g} x {W:g} mm",fill=ink,font=font(17),anchor="mm")
    return im

def photo_texture(part,W,L):
    im=Image.open(ROOT/part["image"]).convert("RGB")
    # trim near-white borders
    g=im.convert("L"); mask=g.point(lambda v: 0 if v>242 else 255)
    bbox=mask.getbbox()
    if bbox: im=im.crop(bbox)
    cw,ch=int(im.width*0.86),int(im.height*0.86)
    im=im.crop(((im.width-cw)//2,(im.height-ch)//2,(im.width+cw)//2,(im.height+ch)//2))
    tw=512; th=max(256,min(1024,int(512*L/W)))
    im.thumbnail((tw*2,th*2))
    canvas=Image.new("RGB",(tw,th),(238,238,238))
    im2=im.copy(); im2.thumbnail((tw,th))
    canvas.paste(im2,((tw-im2.width)//2,(th-im2.height)//2))
    return canvas

def headers(g,W,L,n=None):
    n=n or max(4,int((L-10)/2.54))
    for side in (-1,1):
        x=side*(W/2-2.2)
        g.box("plastic",x,3.2,0,2.5,4.8,min(L-6,n*2.54))
        for i in range(n):
            z=-((n-1)*2.54)/2+i*2.54
            g.box("gold",x,-3.4,z,0.64,5.2,0.64)

def build_board(part):
    slug=part["slug"]; W,L,form,color,route,src=B[slug]
    g=GLB(); hot=[]
    def H(id_,name,desc,x,y,z,side="front"):
        hot.append({"id":id_,"no":len(hot)+1,"side":side,"name":name,"desc":desc,
                    "posMm":[round(x,1),round(y,1),round(z,1)]})
    spec=part["spec"][:120]
    if form=="round":
        r=W/2; g.cyl("board",0,0,0,r,2.2,40)
        g.tex("board", photo_texture(part,W,L) if route=="photo" else pcb_texture(slug,part["name"],W,L,color))
        g.cyl("screen",0,1.8,0,r*0.78,1.4,40)
        g.box("chip",0,-2.4,0,W*0.34,2.6,L*0.3)
        H("screen","显示/传感面",spec,0,4,0); H("soc","主控（背面）","主控与供电在背面，参数见规格。",0,-5,0,"back")
        H("usb","USB / 供电","烧录与供电接口位置示意。",0,2,L/2-3)
        return g,hot
    thick=10 if form=="box" else 1.6
    g.box("board",0,0,0,W,thick,L)
    g.tex("board", photo_texture(part,W,L) if route=="photo" else pcb_texture(slug,part["name"],W,L,color))
    top=thick/2
    if form=="box":
        g.box("screen",0,top+0.7,-L*0.08,W*0.72,1.4,L*0.55)
        g.box("plastic",0,top+0.8,L*0.36,W*0.3,1.6,5)
        H("screen","屏幕 / 主面板",spec,0,top+3,-L*0.08)
        H("usb","USB / 供电","充电、烧录与数据接口示意。",0,top+2,L/2-2)
        H("body","机身","整机外壳重建示意，尺寸见标注。",W/2-3,top+2,L*0.3)
        return g,hot
    if form=="stick":
        g.box("chip",0,top+1.2,-L*0.12,W*0.55,2.4,L*0.4)
        g.box("metal",0,top+1.6,L/2-4,W*0.62,3.2,8)
        H("soc","主芯片",spec,0,top+4,-L*0.12); H("usb","USB 接口","数据与供电接口。",0,top+4,L/2-4)
        H("body","本体","外形重建示意。",W/2-2,top+2,-L*0.35)
        return g,hot
    # board forms
    if form in ("devkit","xiao","module"):
        sw,sl=min(W*0.62,18),min(L*0.42,26)
        sw=min(sw,W-4)
        g.box("shield",0,top+1.6,-L/2+sl/2+3,sw,3.2,sl)
        g.box("chip",0,top+1.0,L*0.08,W*0.4,2.0,7)
        g.box("metal",0,top+1.7,L/2-3.6,min(W*0.42,9),3.4,7.2)
        g.box("plastic",-W*0.28,top+1.2,L*0.3,4.5,2.4,4.5)
        g.box("red",W*0.28,top+0.8,L*0.3,2.2,1.6,3.2)
        if form!="xiao": headers(g,W,L)
        else:
            for side in (-1,1):
                for i in range(7): g.box("gold",side*(W/2-1),top+0.3,-7.6+i*2.54,2,0.6,1.4)
        H("soc","主控模组 / SoC",spec,0,top+5,-L/2+sl/2+3)
        H("usb","USB 接口","烧录与供电；避开保留脚，见项目接线图。",0,top+5,L/2-3.6)
        H("gpio","排针 / GPIO","两侧排针引出 GPIO、电源与地，针脚定义以官方文档为准。",W/2-2.2,top+6,0)
        H("btn","按键 / LED","复位/启动按键与状态 LED 示意位置。",-W*0.28,top+4,L*0.3)
    elif form in ("sbc","hat"):
        g.box("chip",-W*0.08,top+1.4,-L*0.08,min(W*0.36,15),2.8,min(L*0.24,15))
        g.box("chip",W*0.24,top+1.0,L*0.16,W*0.24,2.0,9)
        g.box("shield",-W*0.22,top+1.5,-L*0.34,W*0.4,3.0,11)
        # GPIO header row + ports on one long edge
        g.box("plastic",W/2-4,top+3.2,-L*0.05,5,6.4,min(L*0.62,51))
        for i in range(20):
            z=-L*0.05-24+i*2.54
            if abs(z)<L/2-3: g.box("gold",W/2-4,top+7.2,z,0.64,2.4,0.64)
        g.box("metal",-W*0.24,top+3.4,L/2-7,15,6.8,13)   # ethernet-ish
        g.box("metal",W*0.16,top+3.0,L/2-6,13,6.0,11)    # usb stack
        g.box("metal",-W/2+5,top+1.8,L*0.18,9,3.6,7.5)   # hdmi/usb-c edge
        g.box("red",-W*0.36,top+0.8,-L*0.42,2.4,1.6,3.4)
        H("soc","SoC / 主芯片",spec,-W*0.08,top+6,-L*0.08)
        H("gpio","GPIO 排针","40 针 GPIO 排针（HAT/扩展接口），针脚定义以官方文档为准。",W/2-4,top+10,-L*0.05)
        H("ports","USB / 网口 / 显示接口","板边接口示意布局，具体型号见规格。",0,top+8,L/2-7)
        H("pwr","供电接口","USB-C / DC 供电示意；大电流板卡注意电源规格。",-W/2+5,top+5,L*0.18)
    elif form in ("pico","display"):
        if form=="display":
            g.box("screen",0,top+1.0,-L*0.06,W*0.78,2.0,L*0.62)
            H("screen","显示屏",spec,0,top+4,-L*0.06)
        else:
            g.box("chip",0,top+1.0,-L*0.05,W*0.5,2.0,7)
            H("soc","主芯片",spec,0,top+4,-L*0.05)
        g.box("shield",0,top+1.4,-L/2+6,W*0.55,2.8,8)
        g.box("metal",0,top+1.7,L/2-3.4,min(W*0.45,8),3.4,6.8)
        headers(g,W,L)
        H("usb","USB 接口","烧录与供电。",0,top+5,L/2-3.4)
        H("gpio","排针 / GPIO","两侧排针，针脚定义以官方文档为准。",W/2-2.2,top+6,0)
        H("btn","按键","启动/复位按键示意。",-W*0.3,top+3,L*0.28)
        g.box("plastic",-W*0.3,top+1.1,L*0.28,4,2.2,4)
    H("back","背面","背面焊点与丝印示意；接线以官方文档/接线图为准。",0,-4,0,"back")
    return g,hot

def build_xiaozhi():
    """Assembly: breadboard + ESP32-S3 + OLED + mic + amp + DHT22 + speaker + battery."""
    g=GLB()
    g.box("bread",0,-4,0,112,8,78)
    # ESP32-S3 board (25.4x62.7) left
    g.box("board",-38,1.6,0,25.4,1.6,62.7)
    g.tex("board",pcb_texture("esp32-s3","ESP32-S3-DevKitC-1",25.4,62.7,"black"))
    g.box("shield",-38,4.2,-18,16,3.2,24); g.box("metal",-38,4.1,27,9,3.4,7)
    for side in (-1,1):
        for i in range(22): g.box("gold",-38+side*10.5,-1.5,-26.7+i*2.54,0.64,5,0.64)
    # OLED module
    g.box("plastic",2,1.2,-26,27,1.6,27); g.box("screen",2,2.6,-26,24,1.4,13)
    # INMP441 mic module
    g.box("board2",34,1.2,-28,16,1.6,13); g.cyl("metal",34,3.4,-28,3.2,2.8,16)
    g.tex("board2",pcb_texture("inmp441","INMP441",16,13,"blue"))
    # MAX98357 amp
    g.box("board3",34,1.2,-4,19,1.6,18); g.box("chip",34,3.0,-4,7,2,7)
    g.tex("board3",pcb_texture("max98357","MAX98357A",19,18,"blue"))
    # DHT22
    g.box("white",2,7,6,15,20,8)
    # speaker
    g.cyl("plastic",36,4,22,12,8,28); g.cyl("chip",36,8.4,22,7.5,1.2,28)
    # battery + TP4056 (back-ish, shown at base edge)
    g.cyl("battery",-2,1,34,7,56,20,axis="x"); g.box("board4",48,1.2,6,17,1.6,26)
    g.tex("board4",pcb_texture("tp4056","TP4056",17,26,"blue"))
    # jumper wires (thin boxes)
    for (x0,z0,x1,z1,c) in [(-26,-10,20,-26,"red"),(-26,0,26,-6,"gold"),(-26,10,2,2,"copper")]:
        g.box(c,(x0+x1)/2,6,(z0+z1)/2,abs(x1-x0),0.8,1.2)
    hot=[
      {"id":"mcu","no":1,"side":"front","name":"ESP32-S3 开发板","posMm":[-38,8,-18]},
      {"id":"oled","no":2,"side":"front","name":"0.96寸 OLED","posMm":[2,6,-26]},
      {"id":"mic","no":3,"side":"front","name":"INMP441 麦克风","posMm":[34,7,-28]},
      {"id":"amp","no":4,"side":"front","name":"MAX98357A 功放","posMm":[34,6,-4]},
      {"id":"dht","no":5,"side":"front","name":"DHT22 温湿度","posMm":[2,19,6]},
      {"id":"spk","no":6,"side":"front","name":"小喇叭","posMm":[36,11,22]},
      {"id":"pwr","no":7,"side":"back","name":"18650 + TP4056","posMm":[-2,10,34]},
      {"id":"solder","no":8,"side":"back","name":"排针焊点","posMm":[-38,-4,10]},
      {"id":"usb","no":9,"side":"back","name":"USB-C 接口","posMm":[-38,8,27]},
    ]
    return g,hot

def main():
    parts=json.load(open(ROOT/"data/parts.json"))["parts"]
    sel=[p for p in parts if p["slug"] in B]
    assert len(sel)==55, len(sel)
    models={}
    for p in sel:
        slug=p["slug"]; W,L,form,color,route,src=B[slug]
        if slug=="esp32-s3":
            data=(ROOT.parent/"your_files/hardware-ai-bom/3d-refdesign/esp32-s3-devkitc1-ref.glb").read_bytes()
            (OUT/f"{slug}.glb").write_bytes(data); size=len(data)
            hot=json.load(open(ROOT.parent/"your_files/hardware-ai-bom/3d-refdesign/hotspots.json"))
            raw=hot if isinstance(hot,list) else hot.get("hotspots",[])
            hotspots=[{"id":h["id"],"no":i+1,"side":h.get("side","front"),"name":h["name"],
                       "desc":h.get("desc",""),
                       "posMm":[round(h["pos_mm"][0]-12.7,1),h["pos_mm"][1],round(h["pos_mm"][2]-31.37,1)]}
                      for i,h in enumerate(raw)]
        else:
            g,hotspots=build_board(p)
            size=g.write(OUT/f"{slug}.glb",{"slug":slug,"route":route,"source":src,
                "note":"3D reconstruction, not an official render","hotspots":hotspots})
        models[slug]={"file":f"assets/models/{slug}.glb","bytes":size,"route":route,
            "source":src or "照片贴图兜底：产品图见 CREDITS.md，尺寸为典型值估算",
            "dimsMm":[W,L],"form":form,"hotspots":hotspots}
        print(slug,route,size//1024,"KB")
    g,hot=build_xiaozhi()
    size=g.write(OUT/"xiaozhi-assembly.glb",{"slug":"xiaozhi-assembly","route":"ref",
        "source":"ESP32-S3 DevKitC-1 参考设计 + 模块模板按接线坐标拼装；喇叭/电池为形状示意",
        "hotspots":hot})
    models["xiaozhi-assembly"]={"file":"assets/models/xiaozhi-assembly.glb","bytes":size,
        "route":"ref","source":"核心件按接线坐标拼装，喇叭/18650 为形状示意件",
        "dimsMm":[120,84],"form":"assembly","hotspots":hot}
    print("xiaozhi-assembly",size//1024,"KB")
    json.dump({"meta":{"note":"3D 重建示意、非官方渲染；ref=官方尺寸/参考设计，photo=照片贴图兜底；参数以官方文档/BOM为准",
                       "count":len(models)},"models":models},
              open(ROOT/"data/models.json","w"),ensure_ascii=False,indent=1)
    print("total",len(models))

if __name__=="__main__": main()
