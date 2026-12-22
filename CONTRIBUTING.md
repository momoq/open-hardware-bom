# 贡献指南 / Contributing

## 更新或新增零件价格

改 `data/parts.json`，然后运行 `python3 scripts/build.py` 校验并重新生成页面与 CSV，一起提交。

每个价格必须同时具备：

1. **来源链接**（`sourceUrl`）：商品页或标价页面，能打开核对。
2. **核价日期**（`checkedAt`）：你实际看到这个价格的日期，`YYYY-MM-DD`。
3. **明确规格**（`spec`）：型号、版本、是否含配件。规格不同就是不同零件，不要混价。
4. **价格类型**（`priceKind`）：`taobao_ref`（淘宝价）/ `vendor`（厂商经销商标价）/ `public_ref`（公开参考）/ `unverified`（待核实）。
5. `verified: true` 只用于亲自登录核实过的淘宝价格，并在 `sourceLabel` 写明核价方式与日期。

**禁止编价**：查不到可信价格就把 `priceLow`/`priceHigh` 设为 `null`、`priceKind` 设为 `unverified`。引流 SKU 起价、配件价不要当整机价；区间取典型商品低价–中位价，陷阱写进 `note`。

## 新增外部 DIY 项目

往 `data/projects.json` 的 `externalProjects` 加一条：真实链接、许可证（非商用必须标注）、难度 1–5、所用本仓零件 slug、预算口径。链接拿不准就不要加。

## 图片

不要提交来历不明的图片。新零件图优先厂商/官方或 CC 授权图，并在 `CREDITS.md` 逐张登记来源页面；第三方产品图必须声明不在 MIT 范围内。

---

Every price needs a source link, a check date and an exact spec. If you
cannot verify a price, mark it `unverified` with null prices — never invent
numbers. Run `python3 scripts/build.py` before submitting.
