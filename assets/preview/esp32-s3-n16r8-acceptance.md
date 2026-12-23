# ESP32-S3 N16R8 样板验收记录（2026-12-23）

- 板型：价格册卡片 spec「N16R8 裸板」+ 卡片实拍 = 黑色双 USB-C、2×22
  黄色排针散件未焊、屏蔽罩印 S3-N16R8、IPEX 座、RST/BOOT、白色 RGB
  扩散罩。非乐鑫 DevKitC-1（双 Micro-USB）。
- 分级：photo-datasheet-rebuild（照片与同版式公开规格重建，尺寸未经
  实测验证；非 official STEP、非 measured）。卡片未标注厂商/批次，
  ≤0.5mm 精度未证实，待实物卡尺或厂商图纸后升级分级。
- 尺寸依据：PCB 57.15×27.94mm、排针 2×22/2.54mm/行距 25.40mm
  （同版式克隆板公开规格）；模组 WROOM-1 官方 18.0×25.5mm。
- 截图：esp32-s3-n16r8-compare.png（实拍/正面/45°/背面并排，软件
  渲染核对）、-front.png、-angle.png、-back.png。
- GLB：828,404 B，7,600 tris，13 热点。
  sha256 a3847f6404f8d43eecb82a846fc57124ded408359fd2c8825161f0bfece05dfb
  三处同一文件：开源库 assets/models/esp32-s3.glb、网站
  tangoai.club/tools/assets/hardware/models/esp32-s3.glb、工作台经
  modelGlb 转发网站文件（bytes 校验一致）。
