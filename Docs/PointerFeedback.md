# 鼠标与地面点击反馈

## 2026-11-15 实现与配置

`AUmbraPlayerController` 复用现有敌人悬停查询及 `CanBeAttacked`，在本地控制器上切换 `CurrentMouseCursor`。仅当前悬停敌人显示剑；保留的自动攻击目标不影响地面光标。角色菜单、属性调试面板、地面物品标签及技能瞄准阶段恢复默认光标。`UUmbraAttackCursor` 只绘制图片，不参与命中检测或战斗计算。

短按地面并成功建立完整导航路径后，在实际目的地播放一次 Niagara；攻击动作锁定期间的有效导航点击在命令排队时反馈。长按持续移动、追击敌人、拾取接近和技能瞄准不逐帧生成点击动画。连续短按销毁旧实例后播放最新一次；特效自然结束自动销毁，Controller EndPlay 清理实例和软件光标注册。

配置入口：`BP_UmbraPlayerController → Class Defaults → UI | Pointer Feedback`。

| 参数 | 当前值 | 单位/覆盖规则 |
| --- | --- | --- |
| Attack Cursor Texture | `classic-rpg-ui/Assets/ClassicRPGUI/Cursors/Cursor_Attack` | BP资源引用；C++默认空，空值关闭剑光标 |
| Attack Cursor Size | 40 | Slate逻辑单位；C++默认40 → BP覆盖 |
| Move Click Effect | `/Game/TopDown/Cursor/FX_Cursor_Success` | BP资源引用；C++默认空，空值关闭地面反馈 |
| Move Click Effect Scale | 1 | 无量纲；C++默认1 → BP覆盖 |

地面特效位于导航目的地上方2cm，避免与平坦地面重叠。形状、颜色、时间曲线在 Niagara/材质资源中调整，不改输入代码。`Scripts/configure_pointer_feedback.py` 只配置上述四项并通过编辑器保存控制器。

## 资产来源

剑图标复用项目已有 Classic RPG UI，没有新增第三方下载，也不改变原资源的授权范围。

当前项目未发现专用地面点击动画，因此使用本机 UE **5.8.2** 官方 `TP_TopDownBP` 模板的免费随附点击效果。[Epic Top Down 模板说明](https://dev.epicgames.com/documentation/unreal-engine/top-down-template-in-unreal-engine)明确介绍其点击位置光标特效。该模板内容沿用 Unreal Engine 的授权条款，不作为 CC0 资源声明。

`Scripts/migrate_pointer_feedback.py` 在该模板工程中调用 Unreal `AssetTools.migrate_packages`，迁入以下四项；未直接编辑或移动二进制文件：

- `/Game/TopDown/Cursor/FX_Cursor_Success`
- `/Game/TopDown/Cursor/SM_CursorMesh`
- `/Game/TopDown/Cursor/M_Cursor`
- `/Game/TopDown/Cursor/T_Arrow`

`.uasset` 使用仓库现有 Git LFS 规则。原始模板不修改。

## 验证入口

`Scripts/audit_pointer_assets.py` 通过 UE 加载现有光标并导出 PNG，不用文件名推断贴图内容。`Scripts/smoke_pointer_feedback.py` 在 `L_Prototype` 开启带渲染 PIE，通过真实 Enhanced Input 检查悬停剑光标状态、离开恢复、地面特效实例/生命周期、移动及菜单光标；结果写入 `Saved/PointerFeedback/`。本机离屏 Shot 截图实际捕获编辑器视口，不能作为游戏画面视觉验收。实际执行结果及未验收项见 [Progress](Progress.md)。

人工复验：打开 `L_Prototype` → PIE，鼠标移入/移出活敌人；短按多处地面观察箭头向内收拢、角色移动与旧效果消失；长按移动检查不产生特效堆积；打开菜单、进入技能瞄准、指向掉落标签检查无剑光标误显示。
