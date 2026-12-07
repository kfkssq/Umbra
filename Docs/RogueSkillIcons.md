# 游侠技能框与战士资产风格图标

2026-12-05。用户要求游侠使用同套UI的绿色框，并以暗黑4真实快速射击、穿透射击、箭雨图标为构图参考；后续明确画风必须匹配战士实际使用的那套资产，拒绝纯色底几何箭头版本。

## 当前接入

- 边框直接复用 `/Game/Asset/fantasy_gui_4/textures/quality/fg4_slotGreen`，和原 `fg4_slotRed` 同套。未改供应商纹理。
- `UUmbraSkillSlotWidget.RogueFrameTexture` 由 `WBP_SkillSlot` 类默认和 `WBP_SkillBar` 实例配置。运行时读取当前PlayerState的技能定义，发现 `/Game/Skills/Rogue/` 时，整条快捷栏使用绿色框，包含技能、空预留格，以及用户追加要求的6/7号血瓶和冲刺格。血瓶和冲刺图标内容保留。切回战士恢复原 `FrameTexture`，不写回Designer原参数。
- Designer仍由原 `FrameTexture` 控制基础外观；`RogueFrameTexture` 是运行时游侠专用覆盖。框尺寸、图标布局、数字、冷却逻辑及学派染色保持。运行时 `ContentBorder.Background` 的资源引用会由C++选择，不能仅手动改Background来覆盖此规则。
- 三个定义只替换 `Icon`：`DA_RapidFire` → `T_RapidFire_WarriorStyle`，`DA_PenetratingShot` → `T_PenetratingShot_WarriorStyle`，`DA_ArrowRain` → `T_ArrowRain_WarriorStyle`。新图位于 `/Game/UI/Icons/Rogue/`，PNG源位于 `SourceArt/Rogue/SkillIconsWarriorStyle/`。没有重跑旧游侠初始化脚本，没有修改技能名称、数值、动作或冷却。
- 原图标保留在 `/Game/Characters/Rogue/UI/`。被否定的几何版 `SourceArt/Rogue/SkillIconsV1/` 未导入或引用。

## 风格及参考来源

UE定向读取的战士实际引用：斩切波 `warrior_12`、环绕剑 `warrior_11`、跃击震地 `warrior_08`、护盾 `warrior_13`、战意 `warrior_29`，均来自 `/Game/Asset/Icons/flat_skills_icons_no_color/warrior/`；技能5是另行批准的凤凰图。这次使用前述实际纹理作为图像输入，保留中灰背景、灰白大块剪影、柔和暗部及背景动势带。

构图来源是以下资料页显示的暗黑4技能原图，非数值/技能规则来源：

- [快速射击](https://www.gamerguides.com/diablo-iv/database/abilities/rogue-skills/rapid-fire)：[原图](https://www.gamerguides.com/assets/media/15/16000/rapid_fire_5-3ba7d0aa.png)，五支箭向右上方错落射出。
- [穿透射击](https://www.gamerguides.com/diablo-iv/database/abilities/rogue-skills/penetrating-shot)：[原图](https://www.gamerguides.com/assets/media/15/15985/penetrating_shot3-a153e635.png)，一支箭穿过两枚骷髅。
- [箭雨](https://d4guides.gg/en/database/skills/rain-of-arrows)：[原图](https://d4guides.gg/assets/img/skills/loh/914686433.webp)，五支向下的箭及底部落地冲击。

原图归各权利方所有，未确认再分发许可；只作为本地重绘参考保存在Saved，未将原图导入Content。正式纹理由内置imagegen生成，不宣称是暴雪官方资产或免权利限制素材。引擎通过 `AssetImportTask` 导入；生成记录与提示词见同目录源文件旁的 `generation.json`。

## 作者与验证入口

`Scripts/configure_rogue_skill_icons.py` 只导入三图、改三个DA的Icon和两个WBP的RogueFrameTexture。资产哈希白名单覆盖UI、游侠技能、战士技能及旧游侠UI，作者报告 `Saved/RogueIconReview/authoring.json`。

`Scripts/smoke_rogue_skill_icons.py` 在真实游侠地图PIE检查10格实际画刷、三个实际材质纹理参数、切换战士恢复及切回游侠，不保存测试状态。报告 `Saved/RogueIconReview/pie.json`。

早期批量遍历 `/Game/Skills/Rogue` 时加载了退役 `A_BasicBowDown`，触发既有帧率压缩断言；之后改为只读取9个明确技能DA，未修改该旧动画。编译初次发现本次C++变量遮蔽与UBorder接口使用错误，已修正后完整重建。

最终验证：UE5.8.2 `UmbraEditor Win64 Development` 完整构建通过（`build-final.log`，25.97秒）。作者哈希范围检查只改变三图、三个游侠DA及两个技能WBP，战士技能与旧图标未变化；新uasset的LFS规则通过。最新PIE报告passed、47项检查：游侠10格绿色、三张实际图标材质参数、切到战士10格恢复原框、切回游侠重新绑定全部通过。已目视检查 `rogue-returned.png` 与 `warrior-preserved.png`；编辑器测试结束正常退出。早期测试将已卸载旧HUD计入总数，并在过滤时误用UE类型化数组成员比较，已修正测试为仅统计当前顶层HUD所属控件并使用Python列表后复测。未重跑完整Automation、技能战斗、悬停tooltip/技能树实机、多DPI、多人或打包；启动仍有既有Automation Condition failed，不能称全日志零错误。
