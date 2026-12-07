# 技能框隔离预览

2026-12-02：用户授权先验证与现有技能框的兼容性，明确不修改现有资产。此目录中的内容是编辑器专用视觉样板，不是正式技能HUD迁移，也不代表真实GAS效果持续时间已接入。

## 资产与边界

仅在 `/Game/UI/Review/SkillFrame/` 新建：

- `WBP_SkillSlot_Review`：通过UE复制 `/Game/UI/Skills/WBP_SkillSlot`，保留原有层级、ContentBorder、W_Item_Slot引用与键位框，父类改成编辑器模块中的 `UUmbraSkillFrameReview`。正式源WBP与素材包W_Item_Slot不保存。
- `WBP_SkillFrameReview`：并列七种状态，上排120单位设计尺寸，下排64设计单位框体，实际像素随HUD DPI缩放；两排均使用同一副本。原框副本指关闭新增状态层的对照，不是正式HUD的运行时状态。
- `M_ReviewCooldownCCW`、`M_ReviewActiveEdgeCCW`：只供测试副本使用的透明UI材质。

正式HUD、技能定义、图标、魔法阵背景、冷却调试配置与正式运行时代码均不接线、不修改。新增C++仅位于UmbraEditorTools；不要把该编辑器类或测试WBP接入打包游戏。测试6秒效果、10秒CD是视觉夹具，绝不是正式技能数值。

## 外观与覆盖入口

原技能格设计框为120单位，现有冷却位置在CanvasPanel_2内侧8单位。新增 `ReviewCooldown` 与 `ReviewActiveEdge` 复制该布局，Z分别为2、3；`ReviewCooldownText` 与 `ReviewUnavailable` 为Z4。原键位继续使用 `keyboard_shortcut_label`，没有扩大整体布局。

- Designer拥有：副本控件布局、字体大小/描边、文字颜色、原框画刷；材质的MaskColor、EdgeColor为颜色入口。平均细线宽度当前为UV的0.018，仅用于本次贴合验证。
- 预览C++覆盖：纹理使用PreviewIcon、键位演示为4、费用隐藏；原Pb_Cooldown/Img_Cooldown/Txt_Cooldown隐藏；新状态层可见性、Remaining、Intensity及倒计时文字随模拟状态更新。不可把这些运行时写入字段描述为自由Designer调参。
- ReviewMode：0原框、1限时生效、2持续开启、3冷却、4生效与冷却、5受控与冷却、6资源不足。
- ReviewSeconds：0–11秒。bAnimateReview=true推进模拟时间；bAnimateToggle=true使开启框每1.2秒整圈闪动，亮度0.18–1，不消耗边框。bEffectEnded只结束效果，不清空CD。
- 限时边框从顶部向左、下、右逆时针消退；遮罩从同一方向逐渐揭开；数字大于等于1秒取上整，最后1秒显示一位小数，剩余正值最低显示0.1。冷却结束后短脉冲0.45秒，受控不显示就绪脉冲。
- `configure_skill_frame_review.py` 是显式重建工具，会重写测试材质和测试面板，也会刷新测试副本状态层；不要在手调测试副本后无备份重跑。路径保护拒绝把正式材质作为作者工具输入。

预览类绕过正式技能格的构造/设计期状态写入与GAS刷新计时器，也绕过悬停技能查询。仅保留原有外观引用；不启动真实技能、不创建冷却GE。

## 打开与验证

Content Browser 打开 `/Game/UI/Review/SkillFrame/WBP_SkillFrameReview` 可查看Designer；持续闪动需PIE。

PIE运行后，在编辑器Python控制台执行 `exec(open(unreal.Paths.project_dir() + 'Scripts/open_skill_frame_review.py', encoding='utf-8').read())`，只新增临时测试叠层，不更换HUD或地图。重复执行会移除旧测试叠层后重开；结束PIE即清理。

`smoke_skill_frame_review.py` 创建临时叠层并检查模拟状态和渲染，截图/报告位于 `Saved/SkillFrameReview`。它验证的是视觉样板，不是正式技能CD、护盾生命周期或多人复制。脚本结束恢复原PIE设置并关闭测试编辑器。

2026-12-02 验证：UE 5.8.2 UmbraEditor Win64 Development 构建成功；作者命令正常退出，四个新资产保存成功并匹配Git LFS规则。实际PIE渲染及15项模拟状态断言通过，包括NativeTick周期闪动、完整边框不消耗、效果提前结束但CD继续、最后一秒0.6/0.1、结束遮罩消失、受控不触发就绪提示。截图已检查，预览说明与键位无重叠。七个基线文件（正式技能格/技能栏/技能树/HUD、UmbraSkillBar.cpp/.h、DefaultEngine.ini）SHA256保持一致。

限制：自动PIE测试完成后，编辑器在PythonScriptPlugin/python311.dll关闭阶段出现访问异常；延迟至PIE结束后再退出仍复现，退出流程尚未通过，不应把pie.json的passed理解为编辑器全程无错误。渲染与状态报告在异常前已生成，详见Saved/SkillFrameReview/PIEFinal.log、pie.json与preview.png。独立作者命令退出正常，异常根因未确定。

未验证：正式GAS接入、生产HUD迁移、不同DPI/分辨率、多人、打包与人工输入验收。当前仅供编辑器内视觉审核。
