# 手绘血瓶图标（2026-12-02）

使用内置 imagegen 生成，源图：`SourceArt/UI/Potions/health-potion-painted-v1.png`。
SHA256：`A610E61A05822D3B00FD3E733E4EE9E4DE2019805E86D9905120120CC0DA9C20`。

导入脚本：`Scripts/configure_painted_potion_icon.py`。纹理为 `/Game/UI/Icons/Potions/T_HealthPotion_Painted`，使用 UI 压缩和 sRGB；原第三方金色剪影纹理保留。
运行时由 `/Game/Skills/Survival/DA_HealingPotion.Icon` 提供；Designer 的 `/Game/UI/Skills/WBP_SkillBar` 内 SlotIndex=6 的 `PreviewIcon` 同步更新。脚本仅设置上述引用和新纹理，不调整边框、数量、快捷键、布局、3D 药瓶或恢复数值。

注意：历史 `configure_survival_skills.py`、`configure_survival_polish.py` 和 `finalize_survival_polish.py` 会配置旧图标；如需重跑它们，最后运行本导入脚本恢复手绘图标。

生成提示词保存在同目录源图旁 `prompt.txt`，方向为古典手绘、清晰红色药液、克制的玻璃高光和黄铜瓶颈、透明背景，不绘制 UI 边框或文字。

验证记录：UE 5.8 导入保存成功（0 errors；2 条已有 Python 属性重名警告），见 `Saved/PotionIcon/import.json` 和 `Import.log`。独立启动编辑器后最小 PIE 检查通过，运行时第 7 格读取新纹理、数量为 4/4；已目视检查 `Saved/PotionIcon/hud.png`，边框、R 键和数量正常。满血时沿用现有不可使用状态的暗化。PIE 日志出现 Greystone 动画蓝图除零警告，本次未改动动画。本次为资产改动，未执行 C++ 构建；药水消耗过程、多分辨率和打包尚未检查。
