# 基础经验、升级与实体金币

## 2026-11-26 金币掉落动画与提示音

实体金币在生成后沿落点法线弹起90cm，旋转90度归位；0.4125秒首次落地，随后12%高度轻弹，0.55秒稳定。仅变换Mesh，Actor落点和入包事务不变；动画结束前不近距离拾取，默认仍为0.6秒保护，5秒自动收取。50cm金币堆尺寸不变。

DropHeight（cm）与DropDuration（秒）的覆盖顺序为原生默认值→DefaultGame.ini的UmbraGoldPickup段→可选Blueprint默认值。客户端执行表现，服务器处理拾取；复制出生时间避免已落地实体重新进入相关范围后重复播放。

首次落地由独立GoldLand事件播放空间提示音，中央DA_Audio_Default配置音量0.65、音调0.94～1.02、全局节流0.05秒。复用已有CC0短金币声LeMudCrab / Money Pickup（0.216秒），来源、哈希和许可见[LeMudCrabMoneyPickupSource.json](LeMudCrabMoneyPickupSource.json)，资产路径为`/Game/Asset/DownloadedAudio/Freesound/LeMudCrab/SW_MoneyPickup`。G2只保留在GoldPickup入包事件，普通材料仍用PickupSuccess。配置入口Scripts/configure_gold_drop_audio.py。

2026-11-23 更新：金币改为背包实体货币，取代本日早先的 Progression.Gold 独立钱包。底部经验条仅显示填充进度，等级由头像下的小框显示；旧原创单枚金币资产保留但不再被掉落配置引用。

## 经验与等级

PlayerState 的 UUmbraProgressionComponent 只保存 Level/Experience。权威 GAS IncomingDamage 在 Health 变化触发死亡前捕获本次伤害来源；敌人 Die 的单次 Authority/bIsDead 门禁结算经验。非玩家来源死亡不发玩家经验。支持跨级、余量、满级清零；升级同步 Equipment.CharacterLevel 并刷新已有计算，不另加属性成长或回血。

配置顺序为 C++ 默认 → PlayerState/Enemy BP → 支持 EditAnywhere 的场景实例。ExperienceReward 默认25；BaseExperience=100、ExperiencePerLevel=50、MaxLevel=100。下级需求 Base+(Level-1)×Increment，硬钳制1..int32上限；等级上限1..1000。

## 金币实体与背包

- `DA_Gold`（/Game/Items/Currency）为 Currency 分类、Common、不可装备、无词缀的货币物品。金币数量仅存在背包 ItemInstance.Quantity 中；移除旧 Gold/GrantGold 钱包字段/API，避免双份余额。
- `AUmbraGoldPickup` 出生时创建一次 GUID 和完整物品实例。每次死亡仍生成一堆，Amount 表示金额，不按金额生成单枚 Actor。金币与装备 bEnableLoot 开关独立。
- 服务器每0.1秒检查角色存活、距离与 Visibility 遮挡，出生延迟0.6秒。另在出生5秒后远程自动收取（忽略距离与遮挡），优先归结算奖励的玩家；无归属时仅单人模式回退，接收者须有存活角色。通过 PlayerState.AcceptLootInstance 进入现有背包事务，再自动合并同定义/品质金币。进入事务前设置重入门禁，成功才销毁地面 Actor。
- 背包有金币时，即使格子满也可合并；没有金币且背包满则保留原物品与金额。负数、零数量和 int32 溢出拒绝；相同已吸收 GUID 不能再次入包。
- Currency 追加在分类枚举尾部，不改变原序列值；材料堆叠与装备行为保留。货币悬停显示货币分类，隐藏装备等级、重量和穿戴提示。背包现有数量角标显示实际堆叠数。

| 参数 | 默认与配置来源 |
|---|---|
| GoldMin/GoldMax | 3/8，敌人 BP/实例覆盖，硬钳制0..1,000,000；全0禁止金币 |
| GoldPickupClass | 原生类，敌人 BP/实例可覆盖 |
| PickupRadius | 180cm，金币Actor BP Class Defaults；按角色中心三维距离，硬钳制25..500 |
| AutoCollectDelay | 5秒；C++ → DefaultGame.ini → 金币BP默认，非有限值回退5秒，最小0.6秒 |
| CurrencyDefinition | DefaultGame.ini → 金币BP默认；指向 /Game/Items/Currency/DA_Gold |
| 模型/大小/枢轴补偿 | DA_Gold.WorldDropMesh / WorldDropScale / WorldDropOffset；真实宽度50cm（2026-11-26由14cm放大约3.57倍），约为原模型1.03477倍；偏移按模型最低点计算 |
| 落点 | 尸体周围110cm随机方位，静态地面射线；Actor根沿地面法线抬高0.5cm，金币堆底面随地面法线摆放，模型最低点贴近地面。找不到地面则跳过 |

5秒前仍为先满足近距离拾取条件者获得；5秒后远程收取使用击杀奖励接收者，不随机选择多人玩家，无队伍分配。状态仅保留于当前PlayerState会话，未实现存档/商店消费/重连持久化。

## 模型、透明图标与音效

用户选定 [tevy Gold Coin Pile](https://tevy.dev/models/gold-coin-pile)，CC0 1.0。固定v1原始GLB留在 SourceAssets/TevyGoldCoinPile，作者、许可、原始hash见同目录README及 [GoldCurrencySources.json](GoldCurrencySources.json)。正式导入路径为 Content/Asset/TevyGoldCoinPile，保留每档LOD的内部导入结构。

源文件包含 meshopt/KTX2 压缩；`decode_tevy_gold.cjs` 使用官方解码器展开为标准GLB/PNG，再由 UE 5.8 导入。2026-11-25 起运行时地面与图标均使用完整LOD0（来源标注14,824三角面），旧LOD1保留。没有修改或替代源模型。

`render_gold_icon.py` 在临时空场景中正交渲染模型颜色，另取SceneColor逆不透明度生成真正PNG alpha；512×512，输出SourceAssets/TevyGoldCoinPile/T_GoldPile.png并导入 /Game/Items/Currency/T_GoldPile。无背景底板，图标不通过AI重绘；使用模型自身颜色使小尺寸背包图标稳定可读。

2026-11-25：用户最终选定 G2：金币拾取改用 ralph.whitehead 的 Coin Bag Pickup Drop.wav（CC0，钱袋拾放，约1.54秒，不裁剪）；公开 HQ OGG 预览保存在 SourceAssets/RalphWhiteheadCoinBag，导入 `/Game/Asset/DownloadedAudio/Freesound/RalphWhitehead/SW_CoinBagPickupDrop`。来源、哈希及当前路径见 [GoldPickupAudioSource.json](GoldPickupAudioSource.json)。中央 GoldPickup 保持 Loot组、音量0.7、pitch0.97..1.03、同发声者冷却0.07秒、全局冷却0.025秒。仅金币成功入包后经 ClientGoldPickup 播放，失败不响。普通材料/装备仍走 PickupSuccess，其资源从旧 Loot/Pickup 改为现有 UI/put_item，与金币录音分离。旧合成文件保留但不再绑定。

## 配置与验证入口

- `Scripts/import_tevy_gold.py`：幂等导入、物品/音频库配置、经验条空白文案。
- `Scripts/render_gold_icon.py`：重新配置后渲染/导入透明图标，不保存临时地图。
- `Scripts/smoke_progression.py`：真实普攻击杀、金币堆大小/模型、远处不拾取、自动入包、第二堆合并、背包实时数量、升级、无文字经验条与头像等级数字。报告 Saved/GoldCurrency/pie.json，音频派发见 Saved/GoldCurrencyPIE.log。
- `Umbra.Progression.RewardsAndCaps` 与 `Umbra.Progression.GoldInventory`：升级边界、金币合并、重复身份、数量与溢出。
- 当前结果见 [Progress](Progress.md)。多人复制/竞争、打包和持久化未验证。

## HUD 布局（2026-11-24）

- `WBP_PlayerExperienceBar` 恢复原来的 800×14 设计尺寸，保留紫色进度；ValueText 清空并 Collapsed，运行时不再格式化等级/经验文字。保留旧绑定仅用于导入模板兼容。
- 新 `WBP_PlayerLevelBadge` 使用技能栏 `WBP_SkillSlot.border` 的同一 Brush 与 BrushColor（`fg4_slotTooltip1`），50×32 设计尺寸、24 号数字。`LevelText` 由 `UUmbraProgressionBar` 读取 PlayerState Progression.Level，每 0.2 秒刷新；不重新计算升级规则。
- `WBP_PlayerHUDGroup` 恢复头像列与根高度 256，头像保持 256×256、底部对齐；中间列恢复 201.33，Vitals 为 84。等级框放在头像列 Canvas 的 (103,228)，50×32，与头像下沿重叠，不参与布局期望高度。外层使用底部中心锚点、零对齐、(-666,-260) 偏移及 AutoSize，恢复原 1332×256 HUD 占位。布局和字体均保存在 Widget Blueprint 中，可在 Designer 调整；运行时只更新数字与进度。
- 编辑器配置入口 `Scripts/configure_progression_hud.py` / `ConfigureProgressionHUD`；PIE 验收 `Scripts/smoke_progression_hud.py`。后者检查初始等级 1、145 XP 后等级 2/进度 0.3、经验条文字为空且隐藏，并截图复核位置。

`Scripts/configure_gold_pickup_audio.py` 配置两条独立音频库记录，断言其他事件没有引用新金币录音；`import_tevy_gold.py` 复用此配置，避免重导金币时回退旧音效。

2026-11-25 验证入口：`Scripts/configure_gold_drop.py` 仅配置金币模型与最低点补偿；`Scripts/smoke_gold_drop.py` 检查远处金币2秒可见、4.5秒未入包、5.5秒已入包且Actor消失。金币奖励仍复用原事务，满包/溢出失败保留原堆并重试，成功仅一次G2提示。
