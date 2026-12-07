# 玩家护盾、回复文字与状态到期提示

2026-12-03：底部玩家生命条增加冷银灰护盾覆盖、淡斜纹与清晰细边；生命/资源条右侧显示每秒回复。玩家战意、护盾及敌人燃烧、冻结、中毒在最后2秒平滑闪动（每秒2次，最低不透明度0.35），实际状态移除时消失。敌人头顶条和详细目标栏共用规则；状态刷新后按新的剩余时间决定是否闪动。无限持续状态不闪动。

## 数据与边界

- 护盾读取GAS `Shield` 和ASC拥有者复制的 `GuardPresentationTime.InitialShield`，分母是本次实际生成盾量。覆盖比例为剩余/本次生成，非盾量/最大生命，也不代表增加的生命值。UI不重算护盾生成、护盾强度或伤害规则。护盾计时来自既有权威计时快照；破盾、到期、死亡隐藏。
- 自然回复读取 `HealthRegen` / `ResourceRegen`，与次要属性共用 `UmbraCombatStats::Read` 和最多两位小数、去末尾零的格式。单位点/秒；不计入瞬间治疗、血瓶，不把每0.25秒的结算量当作每秒速率。当前开局零回复不会显示 `+0`。
- 存活、条未满、回复大于0才显示；满条后短淡出，死亡立即隐藏。服务器原恢复逻辑不变。
- 敌人状态计时查询GAS实际效果剩余时间；同状态多个效果采用最晚到期者。有无限期效果时不闪动。玩家战意查询现有效果，护盾使用既有ASC计时。没有另外启动UI到期计时器。

## Designer与覆盖入口

冷银灰版本验证：UE5.8材质编译保存后完成移动/护盾消耗PIE，`Saved/VitalsSilverPreview/pie.json`为passed。UI哈希检查只有 `HUD/M_PlayerShieldOverlay.uasset`改变。录制产生44张截图，其中42张稳定尺寸的移动帧用于约7.1秒GIF，生命/资源数字区域亮像素均未归零；已目视检查护盾颜色、斜纹及消耗边缘。实机预览 `Saved/VitalsSilverPreview/vitals-motion.gif`。本轮无C++改动，未重新构建或重跑全套回归、多DPI、多人及打包；启动日志仍有既有Automation Condition failed，未出现本材质编译失败，不宣称整份日志无错误。

2026-12-03冷银灰护盾（用户批准图片样例后的当前版本）：只修改 `M_PlayerShieldOverlay`，原生命/资源条材质、外框、数字字体颜色与布局保持。主体线性RGB(0.250,0.337,0.402)，不透明度0.92，减少绿色透出；轮廓RGB(0.440,0.520,0.570)、不透明度0.96。保留约1像素上下细边和消耗端深浅分隔；新增14屏幕像素周期、亮度增量0.025的抗锯齿静态斜纹，无Time、流光或泛光。此段覆盖下方石墨灰历史参数。作者入口仍为 `configure_player_vitals.main(material_only=True)`；动态预览使用临时PIE护盾数值逐步消耗，不修改正式技能配置。

最终组合回归：移动数字修复后再次运行 `Scripts/smoke_player_vitals_grey.py`，15项PIE检查通过（`Saved/GreyShield/pie.json`、`Saved/PlayerVitals/GreyShieldCombinedPIE.log`）。检查包含受损高光、持续回复期间高光衰减及静止回零；已目视核对最新半盾画面中居中生命/资源数字、`+53`护盾与右端回复文字互不重叠。当前轮未重跑状态到期专项及完整Automation套件。

2026-12-03移动时数字间歇消失修复：`Saved/VitalsMovement/frame-18.png`复现生命/资源数字同时缺失，但同期文字内容、Visibility和Opacity均正常，属于动态材质与缓存绘制层冲突而非GAS丢值。两条玩家条现在设为volatile，在 `NativePaint` 的Super绘制之后独立画出原 `ValueText` 内容，保证数字在Retainer材质上方。原TextBlock继续保存字体、颜色、布局及接收Blueprint数值，运行时RenderOpacity固定0以防双重绘制；不能通过手动改这个透明度控制最终数字。护盾数字仍在更高层并保留回复区间距。

移动验证：完整构建通过（`Saved/PlayerVitals/MovementBuild.log`）。角色实际移动约46.8米、90次状态采样通过；截图请求实际产生45张，其中1张处于初始窗口尺寸，44张固定1714×918画面参与数字区域像素检查，无缺失，生命数字亮像素恒165、资源恒129。已目视检查实际移动画面。证据 `Saved/VitalsMovementFixed/{pie.json,pixels.json,frame-40.png}`；不是宣称取得90张独立截图。未验证其他DPI/分辨率、多人或打包。

2026-12-03灰盾与持续闪动修复（当前版本）：之前50ms表现刷新无条件调用 `BP_ApplyViewState`，模板 `SetProgressValue` 每次把 `EdgeGlowIntensity_current` 设为active（默认5），导致衰减不断重启。现在缓存已应用的生命/资源状态，只有值、上限、类型或就绪状态变化才更新原蓝图。初始化及数值增加保存原衰减状态，并同步材质 `FluidEdgeGlowIntensity`；同上限下数值下降仍触发原短高光。50ms护盾/回复表现刷新保留，但不再反复激活原血条。重新绑定ASC时清除缓存。

模板蓝图Real实际为双精度，使用FNumericProperty兼容float/double；初次按FFloatProperty处理未恢复成功，PIE发现后已修正。回归入口 `Scripts/smoke_player_vitals_grey.py` 检查数值下降触发一次高光、连续回复中高光单调衰减、静止后回零，以及灰盾/回复数字同屏。原供应商模板、原生命资源材质未保存。

护盾采用线性RGB(0.133,0.150,0.162)石墨灰主体、不透明度0.70；边缘RGB(0.287,0.319,0.342)、不透明度最高0.90，全部为非发光的常规UI颜色输出。材质无Time或流光输入，通过fwidth构造约1像素上下细轮廓及约2像素消耗末端的灰/深灰分界；原绿条材质不变。此版本覆盖下方此前浅灰白的参数记录。护盾数字及回复预留区沿用。

2026-12-03可辨识度与护盾数字修订：保持灰白色、无高光带，薄膜中心不透明度由0.26提高至0.42，边缘最高仍为0.54；消耗末端增加细灰分界。`UUmbraPlayerAttributeBar::NativePaint`在原 `ValueText` 右侧8局部单位绘制灰白 `+剩余护盾`，直接读取GAS Shield，正值按整数向上取整（与现有生命整数显示一致），不乘ShieldStrength、不计入最大生命。破盾、到期、死亡不绘制。

生命原中心位置保持；右端给 `RecoveryText` 预留实际字体测量宽度（最低50局部单位）及12单位间距。护盾数字在两者间独立排版，长数值按可用宽度缩放，保留细暗描边。数字字体继承 `ValueText`，颜色、描边和位置由C++绘制，非Designer可自由移动的独立TextBlock；Designer仍拥有原生命和回复文字。该修订覆盖下方较早的0.26薄膜记录。

本轮完整构建通过（`Saved/PlayerVitals/ShieldNumberBuild.log`），材质通过UE保存，UI资产哈希只改变护盾材质。短PIE检查通过（`Saved/ShieldNumber/pie.json`），已目视检查半盾 `+53` 与右端 `+2.5`、大盾 `+123456` 与右端 `+123.45` 同时显示互不重叠，以及零盾时护盾数字消失。截图 `shield-half.png`、`large-shield-and-regen.png`、`shield-zero.png`。测试数值只存在于PIE，退出时未保存。未验证多DPI、多人、打包，未重跑到期专项。

2026-12-03亮度修订：白盾改为中性灰白薄膜，取消高光带及颗粒亮度叠加；线性灰度由中心0.72/边缘1.0降至0.48/0.68，中心透明度0.26、边缘最高0.54（此前约0.40/0.97以上）。原生命条材质保持。`configure_player_vitals.main(material_only=True)`仅保存护盾材质；`Saved/PlayerVitals/matte-authoring.json`核对全部UI哈希，确认只改 `M_PlayerShieldOverlay`。

本次亮度修订通过UE材质编译/保存及10项短PIE检查，已目视核对半盾截图，见 `Saved/PlayerVitalsMatte/pie.json`、`shield-half.png`。无C++变更，未重新构建或重跑状态到期专项；未验证多DPI和打包。

`WBP_PlayerHealthBar`：新增 `ShieldFillStack.ShieldOverlay`，包裹原 `W_ProgressBar_Red` 填充，原外框与 `ValueText` 层级保持；白色材质 `/Game/UI/HUD/M_PlayerShieldOverlay` 由项目敌人薄膜表现派生，敌人原材质不改。

生命、资源WBP新增 `RecoveryText`，Designer拥有字体、颜色、位置；运行时C++覆盖文字、可见性、淡出透明度。`ShieldOverlay` 的Fill与可见性由C++覆盖。原生命/资源材质保持。

`WBP_PlayerStatusBar` 保留原 `StatusSize` 战意格，添加同尺寸 `GuardStatusSlot`，使用原包W_Buff外形，`GuardIcon`配置为技能4现有图标。状态容器沿用现有位置，改为按内容自动宽度；原技能/生命条布局不变。C++覆盖两格的可见性、到期透明度和状态名提示。敌人原槽位颜色与图标不变。

显式作者入口 `Scripts/configure_player_vitals.py` 在UE编辑器创建/保存材质及4个HUD WBP：生命、资源、状态栏、HUDGroup。只向缺失位置添加控件，不重建既有外观；重跑会更新白色材质、护盾图标与状态容器自动尺寸。第三方资产不保存。

## 验证

UE5.8.2完整 `UmbraEditor Win64 Development` 构建通过（`Saved/PlayerVitals/BuildFinal.log`）。最终资产作者日志 `AuthoringFinal.log` 无新增控件编译/Python错误；UI哈希范围检查仅本页列出的5个资产变化，新材质LFS过滤规则通过。初次作者遗漏新增控件GUID注册，已修正并重跑；已有HUD实例的空GuardIcon覆盖也已同步修正。

`Scripts/smoke_player_vitals.py` 正式HUD渲染PIE的26项检查通过（`Saved/PlayerVitals/pie.json`、`PIEAccepted.log`）：实际生命/资源每秒回复、满值/零回复/死亡隐藏、白盾与生成量的半量比例、护盾图标引用、玩家战意/护盾的到期闪动与移除、敌人头顶三状态闪动与移除、真实次要属性行和HUD小数文字一致。临时设置2.5生命/秒、1.75资源/秒，2.012秒内分别恢复4.988、3.492，差异位于既有0.25秒结算节拍内；玩家到期闪动实测最低透明度约0.35。已目视检查 `recovery.png`、`shield-half.png`，原框和居中生命数值保留。

测试未保存玩法配置，恢复PIE设置并正常退出测试编辑器。未验证多人复制、Cook/打包、多DPI、鼠标悬停交互、敌人详细目标栏的实机闪动或同状态多实例刷新；后两者已核对共用实现。未运行完整Automation套件。本轮前期失败包括同帧UI采样、测试预设战意持续时间过短、测试接口不支持MaxHealth写入，均修正后重跑，不以失败数据作为通过证据。
