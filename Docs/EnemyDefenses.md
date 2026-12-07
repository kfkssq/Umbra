# 敌人物理韧性与魔法耐受（第一阶段）

2026-11-27最新修订：用户已确认双条合并为按伤害吸收的统一坚韧层；战斗规则、动态覆盖显示与本轮验证见[EnemyToughness](EnemyToughness.md)。以下命中计数/自动恢复描述为历史记录，不再是当前机制。

2026-11-26：两条是按有效命中次数消耗的独立防线，不参与生命伤害计算。第一阶段只实现数值、破条恢复和 UI，**不拦截现有控制或燃烧附加**。冻结、击倒、中毒及效果准入属于第二阶段。

## 规则与参数

- `AUmbraEnemyCharacter.Defenses` 的 Blueprint 组件默认值覆盖 C++ 默认：物理/魔法容量各4次；物理破条保持2秒，魔法保持3秒；恢复到满各5秒。容量至少1，恢复时间至少0.1秒。
- 每次有效直接命中固定扣1，与伤害大小、暴击无关；伤害须为有限正值、穿透护盾，且结算前后目标存活。未命中、闪避、零伤害、完全护盾吸收、致死命中不扣；反伤及所有独立周期伤害不扣。
- `Guarded → Broken → Recovering → Guarded`。Broken保持0；Recovering平滑回满，Broken/Recovering均不再扣条。当前仅为计数保护，尚未产生免控或免异常效果。
- 未破条不被动恢复。AI超出追击范围、返回出生点100cm内且未重新锁定目标时重置。AI关闭的测试靶不会每帧重置。死亡停止恢复，销毁随组件清理；重生的新敌人从满值开始。
- 一个`UmbraDamage::Apply`请求是一击，多伤害通道不拆成多击。现有攻击调用者继续负责目标/攻击阶段碰撞去重；不能重复提交同一实际命中。不同独立阶段可以分别计数。
- **2026-11-26修订：以实际结算分量决定扣哪条。** TypedDamageExecution输出正物理/正魔法分量标记；PhysicalDamageExecution按实际legacy类型输出标记。一击带物理本体和元素附伤，两条各扣1；多个元素仍只扣魔法1次，零元素分量不扣。伤害金额只用于判断是否存在有效分量，不决定扣量。
- `FUmbraDefenseHitConfig.Type=None`仍显式禁用计数；Physical/Magical/Both为旧资产兼容的非None启用值，不再强制伤害侧。计数开关/间隔配置优先级：技能施放快照的DefenseHit > 技能DA的DefenseHit（兼容无快照入口）> 攻击DamageConfig.DefenseHit。技能捕获后不重读装备/DA。
- `MinimumInterval`单位秒，默认0；非零时按来源ASC＋技能DA＋目标限频，运行时上限60秒。普通攻击的source object为来源角色。无效命中不占用间隔；恢复中的有效命中会占用间隔。
- 初始资产SwordStorm最小计数间隔0.25秒，其余0秒。周期岩浆与附魔DOT跳伤仍排除；当前技能资产的元素附伤为Direct，按实际正魔法分量计数。`Scripts/configure_enemy_defenses.py`现在仅迁移/核对UI，不再重写技能调参。

## 所有权与UI

- `UUmbraAttributeSet`复制PhysicalResilience/MaxPhysicalResilience、MagicalTolerance/MaxMagicalTolerance四个GAS属性；组件仅在权威端写入初值、扣除和恢复，复制两条的阶段。
- 统一伤害入口写入计数许可/间隔；伤害Execution写入`Umbra.Defense.Result`实际伤害侧标记；AttributeSet在生命结算后通知Defenses。UI不计算伤害或恢复，不运行本地倒计时。
- `UUmbraEnemyHealthBar`监听四个属性和组件阶段，扩展ViewState；切目标、ASC生命周期、销毁时解绑。头顶和顶部目标面板共享数据。
- Editor工具`ConfigureEnemyDefenseUI`通过UE保存现有WBP，不改第三方模板。`DefenseSideBySide`为一行等宽布局：左`PhysicalResilienceBar`、右`MagicalToleranceBar`，两条中缝0；头顶行padding为(6,-4,6,0)，对齐原血条控件的左右6/上下4内缩，顶部面板行padding为0。
- 两条均使用项目自有`/Game/UI/Enemy/WBP_DefenseProgressBar`（通过编辑器复制Fantasy GUI 4的`W_ProgressBar_Parent`，原模板不改），分别配置`Mat_GUI_ProgressBar_Yellow`/`Mat_GUI_ProgressBar_Blue`，原生只调用包内`SetProgressValue`事件；恢复时降低透明度。头顶根尺寸130×30，原生命条20高、两条共占一行10高。顶部两条一行18高；消除原生命材质控件向下15单位的负padding，等量扩展生命容器以保持原材质分配高度，确保新行紧贴下缘。
- 删除两条的数字计数和旧标签控件；生命值数字保留。HUD槽位360×160保留状态行空间。无边框迁移以`WBP_DefenseProgressBar`控件类型为标记保留后续Designer手改；燃烧布局修复脚本识别新行，不会恢复旧版220高。
- 控制/异常准入、破条音效与特效仍不在第一阶段实现范围。

## 第一版历史验证（修订前）

- `Umbra.Combat.EnemyDefenses`覆盖固定计数、物理/魔法独立、闪避/护盾/零伤害/反伤/周期排除、双类型、限频、快照优先、破条保持、恢复保护和死亡停止。
- PIE：命中敌人观察头顶及顶部两条同步；物理/魔法各四次分别破条；2/3秒后开始恢复、5秒回满；恢复中命中不再扣条；切目标不串数据；已有燃烧图标不裁切。
- 当前验证：UE 5.8.2 UmbraEditor Win64 Development完整构建通过；新增`Umbra.Combat.EnemyDefenses`自动化通过（`Saved/EnemyDefenses/AutomationFinal/index.json`、`Saved/EnemyDefensesAutomationFinal.log`）。
- 带渲染的真实PIE通过24项检查：现有BP敌人、统一伤害入口、头顶与顶部两处UI的满值/扣1/打空/保持/回满一致；破条与恢复文本、双条不同恢复时序、恢复时不扣条通过。证据`Saved/EnemyDefenses/pie.json`、`Saved/EnemyDefensesPIEAcceptance.log`（明确记录`ENEMY_DEFENSES_PIE_PASSED`）。
- 已通过computer-use直接检查实际PIE窗口：两条在原血条下方、铜色/蓝紫色填充、顶部中文名称和3/4次数均可见，无新增条裁切。首轮Shot命令捕获到编辑器视口，不能据此声称完整截图验收；最终以实际窗口检查为准。
- 资产经编辑器保存并复核，`Saved/EnemyDefensesConfigureFinal.log`为0错误、2条既有Python字段同名警告；首次保存的新增控件GUID告警已由显式OnVariableAdded修复。Python脚本语法与受影响源码diff检查通过，修改的uasset仍由LFS管理。
- 未验证：多人复制/网络平滑、打包、所有技能逐一实战、真实追击返回出生点、切换目标及燃烧图标同屏回归。现有控制/燃烧行为未改为破条门控；没有把第一阶段标为第二阶段完成。

## 并排材质与元素附伤修订验证

- 更新`Umbra.Combat.EnemyDefenses`：覆盖物理标签的混合物理/火/冰命中各扣一次、六种元素纯魔法命中、真实技能快照元素附伤、零元素分量、None禁用，以及既有破条/恢复/护盾/周期排除。
- `smoke_enemy_defenses.py`改读包内Retainer动态材质的Value，核对左右布局、Yellow/Blue材质、没有计数标签，并通过带火焰附伤的物理命中验证两条同步扣除。
- 本轮编译、自动化与PIE结果待执行完成后补充；上面的历史结果不代表修订后已验证。

## 2026-11-26 无边框与零间隙修订

- 两条维持左物理、右魔法等宽并排，紧贴血条下缘；中缝为0；头顶行左右各缩进6、向上收4，贴合血条自身而非130宽外容器。
- 项目专用模板折叠`ProgressBar_border`装饰边框；`ProgressBar`内部padding从左右4/上下2清零，背景改为NoDrawType且Alpha=0，保留Yellow/Blue材质。此时曾替换为纯白遮罩，后经实际预览发现会使材质只剩细线；已由下方等比缩放修订恢复血条原始遮罩。原第三方模板及原血条样式保留。
- 配置来源：`Scripts/configure_enemy_defenses.py`首次复制/配置项目模板，`ConfigureEnemyDefenseUI`迁移旧实例并保存WBP；重新运行配置工具会修正行对齐，脚本会对现有模板重应用无边框、无背景、零内边距样式；运行时不覆盖布局。
- 验证进行中；本次构建UmbraEditor Win64 Development（UE 5.8.2）通过，资产迁移/保存0错误、2条既有Python字段同名警告。
## 2026-11-26 材质初始化与黑色背景修复

- 日志确认`WBP_DefenseProgressBar.DynamicMaterial`在Slate构建前被`SetProgressValue`访问，产生PIE运行时错误。原生观察者在子控件未构建或材质无效时不调用蓝图事件；`NativeConstruct → Bind → Refresh`在构建后重新提交当前GAS值。
- 上轮纯深色背景是项目模板`ProgressBar.background`画刷，现设为`NoDrawType`且透明度0。装饰边框继续折叠，内部和槽位padding均为0；第三方材质不修改。
- 本轮完整构建通过，UE资产保存0错误、2条既有Python字段同名警告。PIE验证进行中。
## 2026-11-26 按参考图等比缩小

- 以血条控件完整区域为原尺寸，每条以`SizeBox → ScaleBox(ScaleToFit) → SourceSize → WBP_DefenseProgressBar`等比缩至50%，两条并排后总宽等于血条、高为血条的一半。
- 头顶血条可见控件尺寸118×12（外框130×20，左右6/上下4内缩），每条59×6；整块根容器130×22，行padding=(6,-4,6,0)。顶部血条620×65，每条310×32.5；行padding=0。头顶与面板的旧10/18行高由本节取代。
- 继续使用同包Yellow/Blue材质；装饰边框折叠、背景NoDrawType，两个条中缝为0。配置工具重建下方两条，血条本体不变；要调整血条基础尺寸时同步更新`ConfigureEnemyDefenseUI`中的原尺寸。
- UE 5.8.2 UmbraEditor Win64 Development构建通过；编辑器资产保存0错误、2条既有Python字段同名警告。PIE回归进行中。- 恢复同包血条`Mask`原始画刷/贴图：材质依赖遮罩通道，纯白画刷不能替代。背景画刷关闭与遮罩是两件独立设置。
- 自动化不再把屏幕空间控件为零的几何缓存当成可靠像素测量：脚本检查ScaleToFit、原尺寸/半高、零间距和动态进度；可见边缘另做窗口检查。固定viewport展示仅用于未保存的PIE测量，不修改正式组件位置。
## 2026-11-26 可见高度最终校准

- 根因已确认：模板Blueprint的`ProgressBar_Padding`默认(4,4,4,4)会在PreConstruct覆盖Designer中的Border padding。头顶12高原尺寸因此只剩4高填充，缩半后仅2高；仅调整外层尺寸/Mask无法消除此问题。
- `ConfigureEnemyDefenseUI`为四个项目实例显式写入`ProgressBar_Padding=(0,0,0,0)`，保留原材质与遮罩，使59×6和310×32.5区域全部用于填充；配置脚本核对实例参数为零。装饰边框折叠、背景不绘制、中缝为零继续保持。
- 本次UE 5.8.2 UmbraEditor Win64 Development构建通过；资产配置0错误。PIE通过62项检查：两处UI初始/扣除/破条/恢复一致，四条实例内部padding为0、无边框和背景、ScaleToFit半高、恢复期间命中不扣条。日志DefensePaddingZeroPIE.log无PIE/Python错误。- 实际PIE窗口目视确认头顶条比例及紧贴布局；截图`Saved/DefenseFinalScreenshot.png`，等比放大局部`Saved/DefenseFinalCloseup.png`。自动化证据`Saved/EnemyDefensesBorderless/pie.json`。未验证：多人、打包和全部技能逐项回归；不据此宣称其他系统验证通过。
## 2026-11-27 静态纵向三条（当前）

此前并排、动态材质和半宽配置均由 [静态进度条](StaticProgressUI.md) 取代。头顶120宽，血条6高，下方黄/紫各2高，等宽紧贴、无边框/背景；运行时直接设置原生Percent。历史验证不代表本轮验证。

## 2026-11-27 已确认的暗铁细框（当前）

按确认预览改为暗红/哑金/灰紫、整组暗铁细框；头顶144×12含描边，内部142宽、6/2/2高，三条紧贴且空条透明。顶部卡片同样式。英雄血条恢复原UI包控件和黄色材质，并被敌人配置白名单排除。配置细节与本轮验证见[StaticProgressUI](StaticProgressUI.md)当前节；上述“无边框”和全UI静态化属于已撤销的历史要求。
