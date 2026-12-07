# 凤凰俯冲图标接入（2026-12-02）

采用用户明确选定并重新上传的灰白剪影版本：`SourceArt/GreystoneSkill56Stencil/05_PhoenixDive_Selected.png`。不是后续 v4/v5/v6 姿势草稿，也不是《神界：原罪2》原版贴图。

- 新纹理：`/Game/UI/Icons/Greystone/T_PhoenixDive_Selected`，UI 压缩、sRGB，PNG 与 uasset 均由现有 Git LFS 规则覆盖。
- 运行时来源：`/Game/Skills/Greystone/DA_StoneRecovery.Icon`；技能名仍为“凤凰俯冲”，槽位索引4。
- Designer 同步：`WBP_SkillBar.SkillSlot_4.PreviewIcon`；`WBP_SkillTree.SkillNode_4_0Icon` 与 `SkillShortcut4Icon` 的画刷纹理。
- 技能树详情的 `SelectedSkillIcon` 在运行时读取 Definition.Icon；学派染色仍由既有 C++ 应用。
- 仅更新图标及其引用，保留技能规则、现有边框、冷却表现、布局与魔法阵背景；其他技能图标不改。

显式作者脚本：`Scripts/import_phoenix_selected_icon.py`，通过 UE 导入保存，不直接修改二进制资产。初次保存遇到已打开编辑器持有文件（Windows 错误32）；编辑器关闭后重跑成功，报告 `Saved/PhoenixIcon/import.json`。

PIE 验证入口：`Scripts/smoke_phoenix_icon.py`。本轮4项图标引用检查通过：HUD、技能树主节点、快捷节点和详情图标均读取新纹理；同时核对“凤凰俯冲”名称。已目视检查 `Saved/PhoenixIcon/hud.png` 与 `tree.png`，当前火焰学派染色正常，冲刺键位显示 space。结果为 `Saved/PhoenixIcon/pie.json`。本次不涉及 C++，未执行构建；多分辨率、其他学派切换、动态冷却与打包未验证。
