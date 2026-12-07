# 技能树古籍法阵

采用之前素材审查的 **M2 / A2 14r.svg**，用户于 2026-11-25 要求确认并接入，随后明确要求保留外围版面。

- 原页面：[Wikimedia Commons — A2 14r.svg](https://commons.wikimedia.org/wiki/File:A2_14r.svg)
- 原 SVG：[下载](https://upload.wikimedia.org/wikipedia/commons/5/51/A2_14r.svg)
- 来源：手稿 Additional 10862，第14r页；[历史介绍](https://www.esotericarchives.com/solomon/ksol.htm)将该手稿定为约17世纪。
- 上传者 PHDrillSergeant；SVG 转换 Simo ubuntu，2008-06-01。
- Commons 当前标注 PD-old / Public Domain Mark 1.0，同时仍提示补充美国公有领域标签。记录页面实际状态，不将其表述为已完成全球发行法律审查。未使用另一候选 FromOldBooks 的带水印扫描或付费文件。

## 原文件与工程处理

`SourceAssets/AntiqueMagicCircle/` 保留原始 SVG、1280×1316 PNG，以及来源/许可状态/哈希记录 `source.json`。原文件不改写。派生 `T_AntiqueMagicCircle.png` 保持相同尺寸与完整版面：中央圆阵、外围方框、文字、四角符号均保留；只以反相灰度乘原Alpha去白底，不裁切、不重绘、不烘焙羊皮纸。RGB 为白色，供 UMG 调色，原有抗锯齿以灰度 Alpha 保留。

处理脚本 `Scripts/prepare_antique_magic_circle.py`；导入脚本 `Scripts/configure_antique_magic_circle.py`。原始/派生 SHA256 在 source.json。

## 编辑入口

- 纹理 `/Game/Asset/AntiqueMagicCircle/T_AntiqueMagicCircle`：UI RGBA、sRGB、无Mip、双线性、Clamp、Never Stream。
- WBP `/Game/UI/Skills/WBP_SkillTree` → `MiddleColumn` → `AntiqueRuneCircle`。
- 设计高度480，宽度按1280:1316换算；中心锚点及对齐均为(0.5,0.5)，偏移(0,-85)，对应中栏扣除底部170高度技能栏后的羊皮纸中心，不压扁/裁去外围。层级为羊皮纸→法阵→TreeViewport节点；Hit Test Invisible，不阻挡选择和拖动。
- 2026-11-25按用户要求加深，Image Color and Opacity 线性RGBA从(0.085,0.048,0.022,0.23)调整为(0.065,0.035,0.015,0.38)。Designer可调整颜色、透明度、位置和等比例尺寸；无需改C++。该纹理保持中性古籍墨色，学派色继续由左侧旗帜负责。
- 六技能共用这一固定背景层，按羊皮纸区域居中，不再跟随节点画布平移/缩放而偏离纸面中心。修订脚本 `Scripts/refine_antique_magic_circle.py`，效果与验证记录位于 `Saved/AntiqueMagicCircleCentered/`。

本次只增加纹理和 WBP 背景层，不改技能定义、学派判定、升级或伤害机制。素材备份、资源保存报告和实际 PIE 截图位于 `Saved/AntiqueMagicCircle/`，最终验证记录见 Progress。
