# Greystone 技能框状态视觉

## 2026-12-02 状态亮圈移入框与图标之间

`NativePaint` 读取 `ContentBorder` 与实际 `Img_Icon` 缓存几何，将图标四边换算为框体局部坐标。状态亮圈位于原边沿（短边8/120）与图标之间，双侧留0.5局部单位间隔；`ActiveFrameWidthFraction` 仍为期望宽度，但绘制宽度受实际空隙限制，并在空隙内居中。无有效空隙时不绘制亮圈，避免盖住图标。持续开启闪动、限时逆时针消退、冷却结束提示均使用这个范围；冷却遮罩与居中文字不变。以下0～8单位等宽绘制记录为历史。

`ApplyViewState` 在资源消耗为0时隐藏 `Txt_Cost`，非零消耗继续显示；`Charges>=0` 的数量槽始终保留数量/容量（包括0瓶）。仍读取原 ViewState，不改变消耗计算与玩法规则。Designer 预览同样按 PreviewResourceCost 应用显示规则，手动设置费用文字可见性会被 C++ 覆盖。本次不保存图标、材质或WBP。

本轮 UmbraEditor Win64 Development 构建通过，正式HUD的21项PIE检查通过，覆盖持续开关、限时效果与独立冷却、六个技能零费用隐藏及药水数量保留；已目视检查亮圈位于原框内侧、倒计时居中。报告及截图记录在 `Saved/SkillFrameGap/pie.json`、`guard-half.png` 等。Python几何接口在本次检查中返回零值，未完成精确边界的自动测量；非零费用仅核对代码分支，未单独PIE验证。未验证多DPI、多人或打包。

## 2026-12-02 边框等宽调整

按用户最新要求，高亮宽度改为原120设计单位框体的8单位边沿（比例8/120），绘制范围由框外跨边改为原框内0～8单位。取消额外外扩光晕，亮边也限制在同一宽度内；原框轮廓和总占位不扩大。闪动周期、限时消退、CD遮罩和数字居中不变；原图标/WBP/材质资产不保存。

本轮完整构建通过；复用正式HUD的14项PIE检查全部通过，六格运行时宽度比例均为0.06666667，已查看实际截图确认等宽贴合。报告/截图：`Saved/SkillFrameWidth/pie.json`、`guard-half.png`。测试结束恢复原设置并结束PIE，离屏测试进程由外部清理；未验证多人、多DPI或打包。下方宽外圈初版验证属于历史。

2026-12-02：按用户确认的宽外圈动态样板接入。仅 `SlotIndex < 6` 且技能定义位于 `/Game/Skills/Greystone/` 的技能格启用。药水、闪避和其他角色技能保留原显示。

## 表现与真实状态

- 斩切波：读取 `UUmbraSkillTargetingComponent::IsWaveAttackMode`。开启时整圈完整，每1.2秒亮暗一次，最低亮度0.18；不会消耗边框。
- 环绕剑属于可提前关闭的限时效果，读取属于本角色且匹配本技能的 `AUmbraOrbitSword` 的服务器起始时间和实际持续时长（含施放时的分支延长），外圈随时间逆时针消退。时长通过与原退休判定共用的 `EffectiveDuration` 读取；UI不重算规则。退休/销毁/提前关闭后清除外圈。
- 护盾：在ASC实际建立/清除护盾计时器时更新一个仅拥有者复制的表现快照，时间长度读取TimerManager；客户端使用服务器世界时间。护盾归零、破裂、清除、死亡后结束显示，不使用蒙太奇时长。
- 战意：读取原有 `UUmbraSkillFocusEffect` 的剩余时间和实际持续时间。GE上下文补充SourceObject，只用于区分技能来源；伤害、属性、持续时长和冷却规则不变。驱散/自然结束后外圈消失。
- 限时效果按角度自12点向左、下、右逆时针变暗。冷却仍来自原有CooldownTag对应的GAS GE，以独立比例控制内遮罩；整数秒取上整，最后1秒一位小数，正值最低0.1。
- 冷却从正值进入零时触发0.45秒外圈提示；受控、资源不足、初次加载或关闭冷却调试开关不触发。持续效果优先显示。

## 原框兼容与编辑入口

本次没有保存或替换任何WBP、图标、材质或其他二进制资产。`UUmbraSkillSlotWidget::NativePaint` 在原控件绘制之后叠加状态层，以现有 `ContentBorder` 的实际几何为框体基准，不把下方键位计入中心。

Designer仍拥有原框画刷、图标和键位布局。C++在启用状态下隐藏旧 `Pb_Cooldown` 和 `Txt_Cooldown` 的绘制（`Img_Cooldown`沿用原本隐藏行为），使用Slate绘制遮罩、外圈与数字。现有费用、学派色和不可用图标透明度逻辑保持原样。

新增状态层在正式PIE/运行时显示；WBP Designer继续呈现原框与原有Preview字段，不模拟真实效果计时。调节上述原生表现属性后需进入PIE看动态结果。

`Skill | Presentation` 可配置：`bEnableRefinedFrame`（默认true，但仍受Greystone范围限制）、`ActiveFrameWidthFraction`（默认8/120≈0.06667，相对框体短边）、`ActiveFrameColor`。顺序为C++默认→WBP类默认→实例属性。禁用后恢复原冷却显示。新数字沿用 `Txt_Cooldown` 的字体资源，运行时尺寸为框体短边0.34、描边2、金白色；位置根据字体测量尺寸在框体中心计算。旧Txt_Cooldown的布局、颜色、字号不会覆盖这些运行时设定。遮罩内缩8设计单位、透明度0.72；闪动周期等当前为C++常量。

`Scripts/configure_skill_frame_review.py`只重建旧隔离预览，不能配置正式运行时；旧预览中的细线不代表当前正式宽外圈。

## 验证

自动化 `Umbra.UI.SkillFrame` 覆盖倒计时边界、角向消退几何、闪动极值、实际护盾计时/破裂、战意GE来源隔离与驱散。

`Scripts/smoke_skill_frame_runtime.py`通过Enhanced Input在PIE中操作正式六技能，检查开启/关闭、护盾和战意的独立持续状态，并截图。只改本次PIE世界和临时CVar，结束恢复原设置；不保存资产，编辑器保持打开。报告位于 `Saved/SkillFrameRuntime`。

本轮验证：UE 5.8.2 UmbraEditor Win64 Development完整构建成功；`Umbra.UI.SkillFrame`通过（0警告/0失败）。最终正式HUD的PIE共14项检查通过，包括Greystone范围限制、斩切波开关、环绕剑真实限时与提前关闭、护盾实际计时/自然结束、战意GE独立于施放动作、旧条隐藏及效果结束。检查了实际HUD截图，数字位于图标区域中央，宽外圈贴合原框，键位未移位。初版脚本在环绕剑已自然消失后再次按键，误判重新召唤为关闭失败；已改为在剑存在时测试关闭，并复测通过。真实PIE报告为 `Saved/SkillFrameRuntime/pie.json`（passed），截图 `toggles.png`、`guard-half.png`、`focus-after-cast.png`；原始失败报告保留用于追溯。

测试结束已恢复原冷却CVar和PIE设置、结束PIE；离屏测试进程由外部清理，没有把编辑器正常退出作为本轮通过项。原正式技能格、技能栏、技能树、HUD与DefaultEngine.ini的SHA256均未变化。未验证多人、打包、多DPI及人工动态视觉验收。
