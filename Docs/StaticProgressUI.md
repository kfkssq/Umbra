# 敌人暗铁细框与英雄血条恢复（当前）

2026-11-27后续授权：仅场景敌人条改为动态材质坚韧覆盖层，见[EnemyToughness](EnemyToughness.md)。本文件的场景三条样式被该方案取代；英雄HUD与详细目标UI不随该配置保存。不要对新布局重跑历史三条配置脚本。

用户确认暗铁细框预览后实施；未来视觉修改须先展示预览并取得确认。英雄血条禁止随敌人配置重设。

- `ConfigureStaticProgressUI`现在只允许修改 `/Game/UI/Enemy/WBP_EnemyHealthBar_01` 与 `/Game/UI/HUD/WBP_EnemyTargetPanel`，不再全项目迁移。
- 头顶整体144×12（12:1），暗铁外描边1单位、内边距1；内部142宽，暗红生命6高、哑金韧性2高、灰紫魔法耐受2高。三条紧贴，均为静态纹理填充，空条透明，只有外轮廓保留。细框使用Slate RoundedBox透明填充与独立Outline，不创建材质。轻微圆角1单位。
- 顶部目标卡沿用卡片宽度，整体条高28、描边/内边距2，内部三行14.4/4.8/4.8高。颜色由配置工具写入WBP：线性RGB分别(.30,.012,.023)、(.34,.25,.07)、(.19,.11,.26)。纹理沿用原包progressbar_fill_01，UV中部(.375,.375)-(.625,.625)，减少原贴图的强反光。
- `RestoreHeroHealthBarStyle`是独立的显式恢复入口：WBP_PlayerHealthBar中的W_ProgressBar_Red恢复原包W_ProgressBar_Red_C、Mat_GUI_ProgressBar_Yellow、ProgressBar_Padding=0，并恢复蓝图SetProgressValue函数目标类。原槽位、文字和血量观察逻辑保留；恢复依据是迁移前Saved/static_progress_audit.json及progress_graphs.txt，不是猜测历史样式。英雄血条继续使用原材质表现，不受敌人“静态条”约束。
- `Scripts/configure_enemy_iron.py`执行这次授权的恢复与配置；哈希对比确认本次仅修改上述2个敌人WBP及1个英雄血条WBP。其他UI文件未改。
- 当前验证待PIE完成后补充。打包/多人不在本轮验证范围。

## CombatHUD资源条单独恢复（2026-11-27）

用户明确要求撤销误改，仅恢复资源条，禁止顺带修改任务范围之外的界面。`RestoreHeroResourceBarStyle`只操作WBP_PlayerResourceBar：原包W_ProgressBar_Red_C、Mat_GUI_ProgressBar_Red动态材质、ProgressBar_Padding=0；保留原槽位和属性更新蓝图连线。`Scripts/restore_hero_resource_bar.py`对比所有Content/UI资产哈希，允许变化的路径只有HUD/WBP_PlayerResourceBar.uasset。英雄血条、经验、敌人详细UI和场景条均不由该入口修改；上轮提出的详细UI恢复/场景辅助条提亮仍未执行。

本轮验证：UE 5.8.2 UmbraEditor Win64 Development完整构建成功；匹配编辑器保存成功（0错误、2警告），UI资产哈希仅WBP_PlayerResourceBar变化。带渲染PIE验证原包控件类、红色材质、零Padding与动态材质实例，并通过真实GAS资源25%、60%、0%、100%更新验证，材质Value均与属性一致。证据：Saved/ResourceBarRestore/configure.json、pie.json、Saved/RestoreHeroResourceFinal.log及Saved/ResourceBarRestorePIE.log。三个相关Python脚本语法检查通过，资源资产LFS属性确认。启动日志仍有既有Condition failed；未进行人工目视、打包、多人或其他UI回归。

---

## 上轮静态化记录（历史，英雄血条与无边框要求已被本节取代）

# 静态进度条（2026-11-27）

当前方案取代敌人原来的并排动态材质条。UI 只观察 GAS/成长组件，填充使用 UProgressBar.Percent，不创建进度条 MID 或 Retainer 渲染目标。

## 资产选择与配置

已通过 UE 5.8.2 读取 fantasy_gui_4 的 W_Progressbar_1、W_Progressbar_Small_1 和旧 W_ProgressBar_Parent。前两者为原生 UProgressBar，后者为动态材质/Retainer 实现。

选用 W_Progressbar_Small_1 的 Texture2D `/Game/Asset/fantasy_gui_4/textures/borders/progressbar_fill_01`。填充画刷改为 Image，UV=(0.25,0.25)-(0.75,0.75)，只采样无暗边的中部；Background/Marquee 为 NoResource，BorderPadding=0。来源是项目现有 fantasy_gui_4 包，沿用原包授权，没有新增外部资源或修改原包文件。

- 头顶 WBP_EnemyHealthBar_01：宽120，红血条高6，黄韧性高2，紫魔法耐受高2；纵向排列、槽位padding=0，删除旧血条装饰框和并排ScaleBox布局。
- 顶部 WBP_EnemyTargetPanel：沿用目标卡片现有宽度/缩放，血条设计高度14，下面各14/3，三条等宽；移除覆盖细血条的数字。
- 玩家生命/资源/经验：原槽位和语义颜色保留，替换原包材质子控件为 UUmbraProgressBar。经验条紫色，直接读取成长组件。
- 角色与锻造经验、负重、旧敌人原生条：统一静态填充画刷，保留原百分比和颜色来源。
- 技能冷却：启用已有 Pb_Cooldown 自下而上的静态遮罩；Img_Cooldown清空材质画刷并折叠，保留倒计时文本。
- 头像/状态图标动态材质属于图标呈现，不在进度条迁移范围。第三方示例和已脱离实际界面引用的旧 WBP_DefenseProgressBar/MI_ExperienceBar_Preview 保留为历史资产，实际进度条不使用它们。

## 配置入口与覆盖顺序

`Scripts/configure_enemy_defenses.py` → `ConfigureStaticProgressUI()`；旧 `ConfigureEnemyDefenseUI()`委托相同入口。工具扫描 /Game/UI，保存实际使用的静态条，修正 Blueprint SetProgressValue 调用类型。`UUmbraProgressBar`仅兼容原蓝图接口、限制百分比范围，不决定样式。

样式及高度配置在 UmbraStaticProgressUI.cpp，运行一次写入 WBP；之后可在 Designer 调整，运行时仅更新Percent与恢复期Opacity。再次执行配置工具会重应用本方案。敌人进度仍由 GAS 和 EnemyDefenseComponent 提供；没有修改伤害、破条或恢复计算。

## 验证

- UE 5.8.2 UmbraEditor Win64 Development完整构建成功；迁移保存10个WBP，最终日志 ConfigureStaticProgressFinal.log 为0错误、2条既有Python字段命名警告。
- 带渲染PIE通过76项检查（Saved/StaticProgressUI/pie.json；Saved/StaticProgressPIEAcceptance.log）：两处敌人生命随GAS更新、满值/物理/混合命中/打空/恢复一致；零槽位间距、6/2/2高度、静态Texture2D填充和无背景；玩家生命/资源变动、经验升级后的实际比例，以及真实技能冷却的百分比与可见性均通过。经验预期从当前成长表读取，实际0.148809522与预期0.148809524一致。
- 已目视实际PIE窗口和冷却截图；实机原图 Saved/StaticProgressScreenshot.png，4倍最近邻放大局部 Saved/StaticProgressCloseup.png；冷却/玩家数值截图 Saved/StaticProgressUI/cooldown.png。
- 本次无进度条Blueprint运行时错误；仍存在原角色 Greystone_AnimBlueprint 的 Divide_DoubleDouble 除零警告，以及原包输入映射警告，本次未修改动画。
- 九个受影响Python脚本语法检查通过，修改资产LFS属性确认。未执行打包、多人、所有技能组合及全菜单交互回归；角色/锻造经验与负重样式已编辑器保存，但未逐一打开菜单做交互验收。

## 英雄 HUD 经验条恢复紫色动态材质（2026-12-01）

按用户要求，仅恢复 `/Game/UI/HUD/WBP_PlayerExperienceBar` 的 `W_ProgressBar_Red` 为原包动态控件，材质引用原有 `MI_ExperienceBar_Preview`（父材质 `Mat_GUI_ProgressBar_Violet`）。保留现有槽位、尺寸、位置和隐藏文字；未修改其他 UI 外观。

`RestoreHeroExperienceBarStyle` / `Scripts/restore_hero_experience_bar.py` 是显式资产修复入口，只保存这个 WBP；脚本核对 Content/UI 资产哈希。Designer 管理原有布局和 ProgressBarMaterial；运行时 `UUmbraProgressionBar::Refresh` 每 0.2 秒读取 ProgressionComponent，经原包 SetProgressValue 更新材质 Value，不覆盖布局/颜色，不修改经验规则。材质实例的预览 Value 在运行时被真实经验比例覆盖，未变化的比例不重复触发原包脉冲。

验证记录见 `Saved/ExperienceBarRestore/configure.json`、`pie.json` 与 `Saved/ExperienceBarRestorePIE.log`。本次完整构建还修复了现有 `UmbraOfficialBowAuthoring.cpp` 两处 TObjectPtr 数组遍历的编译类型错误，仅显式指定 UEdGraphNode 指针类型。

本次验证：UE 5.8.2 UmbraEditor Win64 Development 完整构建成功；编辑器保存 0 错误、2 条既有 Python 命名警告；UI 哈希仅经验条 WBP 变化，Git LFS 属性确认。带渲染 PIE 通过初始 0、获得经验后 0.25、升级至 2 级后 0.05952381 的 MID Value 检查，并确认材质继承 Violet、文字为空；已目视 ScreenShot00132.png 中底部紫色条。启动日志仍有既有 Condition failed 和素材包输入警告；未验证打包、多人或全 UI 回归。
