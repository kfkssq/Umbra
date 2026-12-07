# Rogue 展示与坚韧受击音修复（2026-11-29）

## 根因与范围

- UE 5.8.2 实际生成预览实例读回：旧 `BP_CharacterFullBodyPreview` 的 Mesh/Idle 均为 Greystone。`RefreshAppearance` 替换为玩家 Sparrow Mesh，却继续播放旧 Idle；旧灯光位置也不适合 Sparrow。证据：`Saved/RoguePreviewRepair/audit.json`，旧画面 `Saved/RogueReview/character-menu.png`。骨架混用已确认，灯光影响由本轮实际渲染进一步检查。
- `finalize_sparrow_ui.py` 将 HUD 改为 `UmbraPortrait`，其定时器用 `CharacterPortrait` 静态纹理覆盖原动态材质，导致动态头像退化。
- `UmbraAttributeSet` 只将生命溢出 Damage 传给伤害音效，完全被坚韧吸收的命中没有声音；固定 Metal 表面又无法表达破条后的血肉受击。

## 配置与运行时

`AUmbraPresentationActor` 提供无游戏行为的 Mesh/Capture/双灯展示基类；Rogue Blueprint 配置模型、同骨架 Idle、镜头、灯光、RT。所有资产由 `Scripts/configure_rogue_previews.py` 通过匹配 UE 创建保存，第三方原包不改。

- PlayerState `PortraitCaptureClass` + `DynamicPortraitMaterial`：HUD 动态头像，独立 512×512 RT。widget 析构/换 Pawn 释放旧实例，重建后由原预览组件 30 Hz 捕获。
- PlayerState `FullBodyPreviewClass`：优先于装备 widget 的 `PreviewActorClass`；未指定角色覆盖时沿用原 widget。使用独立 512×1024 RT，开关菜单沿用现有销毁/重建机制。
- PlayerState `CharacterPortrait`：仅属性页等静态身份图片使用 Fab 图；HUD 已配置动态展示时不再覆盖为静态图。
- 配置顺序：展示基类 C++ 默认 → 对应角色展示 Blueprint 组件覆盖；PlayerState 角色选择 → widget 旧配置回退。镜头位置单位 cm、FOV 为度、灯强度沿 UE PointLight 单位。实际生成参数以脚本为准。
- 预览播放 Idle 前检查 Skeleton 与 Mesh 兼容性，错误配置输出明确日志并停止错误动画。
- `build_sparrow_assets.py` 改为调用独立展示配置，避免重新运行主流程时重新拍摄旧的静态脸部图片。旧 `capture_sparrow_portrait.py` 留作历史工具，不再是正式入口。

## 静态头像来源

- 作者：Epic Games；[Fab Sparrow 页面](https://www.fab.com/listings/7d76ddf0-d9ce-4d00-939e-d72793534d01)，2026-11-29 浏览时显示 Saved in My Library、Standard License。
- 来源是该页第 6 张黑金服装角色展示图，页面截图 `SourceArt/Rogue/FabSparrowPage.jpg`；原展示图片 `SourceArt/Rogue/FabSparrowOriginal.jpg`。
- [原图地址](https://media.fab.com/image_previews/gallery_images/7792edbf-4f61-4bb4-8999-b34069cb2910/9bae1f7b-c89f-4d0f-99c3-094ced7a6996.jpg)。SHA256：`7D6FC934A205292B30E7139B937CBA9F813CB3D670B892AA01B1867CB6A49BFC`。
- 裁取原图 `(365,40)-(535,260)` 的头肩至胸部，保存 `FabSparrowPortrait.png`，无生成式改脸。UE 资产 `/Game/Characters/Rogue/UI/T_SparrowFabPortrait`。
- 保留 Epic 原作品归属与页面来源；不以 PARAGON 命名或宣传项目。页面许可标识不代表单独为宣传截图建立了额外许可授权记录。

## 坚韧音效规则

敌人存在 `UmbraEnemyDefenseComponent` 时，在吸收前捕获表面：Toughness > 0 → Metal；否则 Flesh。破条一击仍用 Metal，后续命中用 Flesh，重置坚韧后恢复 Metal。此结算快照优先于物理材质与 AudioComponent 固定表面；其他目标保持原表面规则。

音效有效量为生命伤害 + 坚韧吸收量；技能护盾完全吸收、零伤害、死亡目标仍不新增命中声。数值、伤害次数、奖励、生命伤害统计不改。交付形式（Slash/Blunt/Arrow/MagicBurst/Burn）、有效附魔层和音族节流继续沿中央库。物理交付按 Metal/Flesh 行选择已指定素材；魔法/燃烧保留其独立音色，不强制改成刀剑音。

## 验证

进行中：完整构建已成功，资产配置 commandlet 成功（0 errors；原包旧 Rig 加载警告）。真实 RHI PIE 与相关 Automation 结果完成后记录到本节。

### 2026-11-29 后续 Greystone 对照（尚未完成修复）

- 用户反馈仍不自然，要求先观察 Greystone。通过 `Scripts/inspect_character_preview_baseline.py` 分别在两个角色地图进行真实 RHI PIE，记录 HUD、装备页及稍后帧；证据 `Saved/PreviewBaseline/Greystone/`、`Sparrow/`。本轮未保存游戏资产，也未修改运行时 C++。
- Greystone 全身预览使用 `BP_CharacterFullBodyPreview`、Greystone Idle，原 RT 实际尺寸 **1300×1500**；Sparrow 为 **512×1024**。旧说明中的 512×1024 不能当成 Greystone 当前实测配置。同样 FOV 下输出比例不同，配合不同镜头距离造成明显人物占比差异。
- Greystone HUD 用原捕获蓝图、原材质和每帧捕获；装备页由预览组件控制。Sparrow HUD/全身均用新展示基类和预览组件，且仍有旧 Greystone HUD 捕获实例存在。不能把两者描述为完全相同的展示实现。
- Sparrow 当前准确引用 `/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/idle`，SingleNode、循环播放。此前独立 SkeletalMeshActor 的原动画逐帧证据 `Saved/RogueReview/Final/frames/idle/0000.png` 也呈举弓姿态。用户要求使用原始 Sparrow Idle、不接受擅自替换其他待机；需以原包演示实例确认所指动画。
- 临时实例材质对照：同一朝向下清空玩家动态材质覆盖，举弓姿态仍存在，不能归因为材质复制。旋转和镜头对照仅作用于 PIE 实例，未落盘。`SparrowTrials/inspection.json` 是最终受控试验的清单；目录中未列入清单的旧调试图不作为证据。
- 前一轮 `Saved/RoguePreviewRepair/pie.json` 仅证明两套 Sparrow 实例、播放与菜单生命周期，**不代表视觉验收通过**。`Saved/RoguePreviewTests.log` 的 ToughnessSettlement 测试曾数组越界崩溃，不能宣称全部音效测试通过；后续仍需修复夹具并重跑。
- `Scripts/open_sparrow_vendor_demo.py` 用于打开原包演示地图后选中原始 Sparrow 实例并读回动画配置，不保存地图或原包资产。用户观察期间不继续替换动画。

## 2026-11-30：沿用 Greystone 展示蓝图的修复

用户选择 Rogue Sparrow 兜帽皮肤，并授权按 Greystone 制作流程尝试展示修复。本批只处理身份展示，不改变游戏内战斗 idle、移动图或技能时序。

- 通过 UE Editor 复制 `BP_HerorPortraitCapture` 与 `BP_CharacterFullBodyPreview`，建立 `/Game/Characters/Rogue/UI/BP_RoguePortraitStudio` 和 `BP_RogueFullBodyStudio`。不再以新增展示 Actor 基类作为本角色正式展示入口；旧资产保留，未删除。
- 角色模型为原包 `Skins/Rogue/Meshes/Sparrow_Rogue`；展示候选为原包 `Travel_Mode_Idle_BowDown`，游戏内 ABP 不改。此前真实 PIE 对照显示 `Idle_FrontEnd` / `idle_relaxed` 仍举弓，不能凭动画名字推断放松姿态。
- 独立 `RT_RoguePortrait` 512×512；`RT_RogueFullBody` 1300×1500，对齐 Greystone 全身输出比例。镜头位置分别为 (100,-5,168) / (340,18,90) cm，目标点 (0,0,161) / (0,0,90)，FOV 30°。模型 Yaw -90°。这组参数是本次初始构图，最终以用户手调蓝图为准。
- 蓝图配置来源：Greystone 副本 → 首次 `configure_rogue_studios.py` 配置 → 编辑器手调。脚本发现已有蓝图时保留相机、灯光、动画和 RT 设置；只有显式 `-ResetRogueStudios` 才重置。`configure_rogue_previews.py` 已改为兼容入口，不再恢复旧基础 Sparrow/Fab 头像配置。
- PlayerState 的 PortraitCaptureClass / FullBodyPreviewClass 选择上述蓝图；UI 继续由既有预览组件管理捕获、显示与释放。保持 `PortraitTexture` 材质参数。动态头像与装备预览独立输出，不拍摄游戏 Pawn。
- 原先多余 Greystone 捕获器是 Rogue 地图内放置的 Actor。本次在完整编辑器内移除并保存，原地图备份在 `Saved/RogueParityRepair/`；不改 Greystone 地图。之前 commandlet 调用 LevelEditor 路径崩溃，不作为成功记录。此类脚本要求完整编辑器，不使用 `-run=pythonscript` commandlet。
- 静态头像通过 `capture_rogue_studio_portrait.py` 从实际模型场景渲染，不做生成式改脸。来源依旧是已导入的 Epic Paragon Sparrow 包；模型和动画路径随捕获报告记录，不替换或修改第三方资产。
- 上一批 `UmbraPortrait` 生命周期修复已完整构建：同 Pawn 更换展示类/材质时释放旧实例，动态配置移除时清理，创建失败保留静态头像回退。

本批验证报告：`Saved/RogueStudioRepair/configuration.json`、`static-portrait.json`、`validation.json`。最后一项必须实际产生 passed 后才视为机制验证通过；截图与用户观感独立验收。尚不代表整个 Rogue 功能对齐完成。

### 本次验证方法与边界补充

展示捕获明确关闭 Atmosphere/Fog/VolumetricFog。旧 Greystone 头像原来位于关卡附近；运行时 Rogue HUD 在远离关卡的位置创建，保留世界雾设置会遮蔽脸部。本次通过实际 HUD 截图发现并修正，未修改原 Greystone 蓝图。

静态图最终采用 `validate_rogue_studios.py` / `capture_rogue_studio_portrait.py` 从真实 PIE 中的 HDR 捕获读取颜色并编码 PNG，拒绝空白/极暗图；单独进程运行 `import_rogue_studio_portrait.py` 导入，避免在 Slate 回调中导入和编译引起重入。临时编辑器场景的 LDR 导出失败记录不作为交付结果。

20 次菜单往返、角色骨架/展示动画引用、独立 RT 和头骨运动检查由脚本执行。尝试直接修改运行实例的 EditDefaultsOnly 展示类被引擎拒绝，因此同 Pawn 动态修改配置分支没有完成运行时测试；不为测试放宽正式属性权限。未执行多人、打包、全部战斗回归和音频试听。

### 2026-11-30 本批最终结果

- `validation.json`：passed，50 项检查，包含 20 次装备菜单关闭/重开、两套独立 RT、兜帽模型/展示动画引用、头骨姿态随时间变化及旧捕获器不存在。最后一次完整验证进程退出码 0。
- HDR 静态捕获需 `read_render_target(..., False)`，避免归一化高光范围压暗面部。PNG 是实际捕获颜色编码，未合成人物、未修改原动画。`capture-validation.json` 为后续单次静态捕获检查，单独保留，不冒充另一次 20 次测试。
- `static-portrait.json`：导入成功，纹理 `/Game/Characters/Rogue/UI/T_RogueStudioPortrait`，源 `SourceArt/Rogue/RogueStudioPortrait.png`，SHA256 `3b1d7261943b379b24442920adcd534c2db06b0f71bb0dc48767b3c9fc5426b1`。
- 最终新进程真实 RHI PIE：Rogue 与 Greystone 对照均 passed、进程退出码均 0；截图和实际组件配置在 `Saved/RogueParityRepair/Baseline/Sparrow/` 与 `Greystone/`。已目视检查两者装备页（含动态/静态头像），不是仅依赖脚本结果。
- Python 语法检查、文档 diff whitespace 检查和新增二进制 Git LFS 属性检查通过。当前批次是脚本与资产配置，没有新增 C++ 修改/构建；前批头像生命周期 C++ 的构建成功记录单独保留。
- 日志仍有既有启动 `Condition failed`、旧 Rig 与第三方资源警告，不声称整个 Output Log 零错误。第一次静态导出/回调及不支持的实例属性测试已失败并更正，未计入最终通过次数。
- 未验证锻造页往返、多人、Cook/打包、战斗动作、全部技能/装备业务或音频；本批不宣称完整角色修复结束。人物构图、光照和静态头像裁剪仍待用户视觉反馈。未提交或推送。

### 静态头像来源更正（2026-11-30，用户指定）

静态身份头像恢复为已保存的 Fab 官方图片裁剪 `T_SparrowFabPortrait`，来源、原图哈希和裁剪记录见本页“静态头像来源”。不再使用模型捕获图作为正式静态头像。动态头像和装备预览仍保留 Rogue 兜帽模型与各自展示蓝图。

`configure_rogue_static_portrait.py` 负责此窄范围切换；`configure_rogue_studios.py` 重建时使用同一官方图片。`import_rogue_studio_portrait.py` 只导入对照素材，不再修改 PlayerState 静态头像，避免覆盖用户选择。验证报告 `Saved/RogueStudioRepair/fab-static-portrait.json` 读取保存后引用并检查动态展示的三个配置均未改变；本次未重新运行 PIE 或 C++ 构建。

### Fab 静态头像改为兜帽造型（2026-11-30 16:43）

用户明确要求 Fab 界面兜帽截图。已实际检查旧 FabSparrowPortrait.png 是未戴兜帽的黑金造型，不能因资产名称就认为与 Rogue 兜帽一致。现从同一 Epic Games Fab 商品页公开画廊第二张读取1280×720原图，来源 https://media.fab.com/image_previews/gallery_images/f5aa7d76-563f-4f91-8f6c-59d066cf6a27/cedbb411-376b-4edd-ab57-96f248dbbc75.jpg ，保留 SourceArt/Rogue/FabSparrowGallery2HD.jpg；仅裁取(520,58)-(710,304)头肩区为 FabSparrowHoodPortrait.png，没有生成式重绘。来源、原图/裁图 SHA256、裁剪矩形见 SourceArt/Rogue/FabSparrowHoodProvenance.json。沿用前述 Epic/Fab 来源记录，未声称宣传截图有独立许可。

通过 UE 5.8.2 重导入现有 /Game/Characters/Rogue/UI/T_SparrowFabPortrait，保留静态引用路径，BP_SparrowPlayerState 指向该纹理。作者脚本 Scripts/import_rogue_fab_hood_portrait.py。动态捕获类、全身预览类、动态材质三项前后相等；脚本未保存两套 Studio。

真实 PIE 打开角色页，CharacterPortrait 画刷实际引用该纹理，validation.json=passed，进程退出0，并目视检查角色页截图。证据 Saved/RogueHoodPortrait/character-menu.png、validation.json、Saved/RogueHoodPortrait.log。此次无 C++ 变更/构建；未跑多人、打包或全菜单回归。回退只通过 UE 将 SourceArt/Rogue/FabSparrowPortrait.png 重新导入同一纹理，不直接复制二进制。
