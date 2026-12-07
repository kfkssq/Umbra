# 音频分流、普攻变体与接地脚步（2026-11-17）

## 2026-11-22 普通剑命中按受击材质分流（最新覆盖）

DA_Audio_Default 的 Hit / OneHandedSword、TwoHandedSword、Rapier 分别配置Default回退和Flesh、Metal、Wood三种表面，共12行。Metal引用 `/Game/Asset/BattleSoundLibrary/Battle/Sword/Sword_On_Metal/Metal/Sword_On_Metal_Metal_1` 至 `_5`；Flesh与Wood使用相邻的 `Sword_On_Flesh/Flesh/Sword_On_Flesh_Flesh_1..5` 和 `Sword_On_Wood/Wood/Sword_On_Wood_Wood_1..5`。Default回退使用Flesh，不再将所有角色视为金属。全部直接使用原始导入素材，不裁剪、淡出或另做增益处理；沿用行音量1.1、随机Pitch 0.98～1.02、衰减和冷却。仍由真实普攻伤害结算触发，随机且不连续重复。SkillHit及Critical保持原配置。

Config/DefaultEngine.ini将SurfaceType1/2/3命名为Flesh/Metal/Wood。配置敌人时，在角色Blueprint的UmbraAudioComponent设置 `Hit Surface`；现有机器人BP_Enemy_Melee_01设为Metal。C++已有优先序：伤害上下文有有效物理材质HitResult时使用其Surface，否则使用受击者AudioComponent.HitSurface；当前普通攻击结算没有附带物理材质HitResult，因此按角色配置生效。不会从视觉材质名称自动猜测材质。音频组件LibraryOverride优先，找不到匹配行才回退DA_Audio_Default；同库内武器+表面行优先于仅武器行。

同日按用户要求，Player.Greystone / AttackSwing移除swordswing_slow，只保留swordswing_fast_02；音量0.85、Pitch 0.96～1.04不变，技能1StrikeSound仍为fast_01。configure_attack_swing.py与configure_audio_refinement.py已同步此选择。

恢复入口 `Scripts/configure_sword_metal_hit.py`，重建时在旧 `configure_damage_audio.py` 之后运行，避免旧肉体派生版覆盖。源包与许可沿用[BattleSoundImport](BattleSoundImport.md)，不修改供应商资产。保存备份与五条素材时长见Saved/SwordMetalHit/configuration.json；本轮验证见Progress。下文SW_SwordImpact相关内容为历史实现。

## 2026-11-18 移除偏高挥动变体（最新覆盖）

按听感反馈，将玩家 AttackSwing 中的 swordswing_fast_01 移除，当前只保留
swordswing_fast_02、swordswing_slow。原素材保留，音量、随机Pitch与衰减保持原值；
两个配置脚本已同步，避免重跑恢复该变体。通过UE导出三条原始WAV后测量，能量加权频谱重心
fast_01约741Hz、fast_02约338Hz、slow约120Hz，因此选择移除明显偏高的fast_01；
频谱重心是音色判断依据，不是人工试听或基频测量。证据 Saved/AttackSwing/frequency-audit.json。
UE保存及移除前后列表见 Saved/AttackSwing/removed-high-variant.json，最终PIE记录见Progress。

## 2026-11-18 普攻挥动声恢复与装备类型修正

当前覆盖：`DA_Audio_Default` 的 Player.Greystone / AttackSwing 使用项目已有
`/Game/Asset/Audio/Asset/Attack/swordswing_fast_01`、`swordswing_fast_02`、`swordswing_slow`，
实际读取时长分别0.986、0.310、0.697秒。替换先前玩家行中的 BattleSoundLibrary 五个 Sword 层；
原来通用行的 fast 剑风被这条角色行覆盖，并非素材引用丢失。保留供应商素材原样。
音量0.85、Pitch随机0.96–1.04、概率1、来源冷却0.03秒、全局冷却0；
沿用既有随机且不连续重复选择。衰减引用 ATT_DamageImpact（内圈1200cm、衰减1800cm），
替代默认内圈200cm以适配俯视相机；听感改善仍需人工试听确认。

UE实际读取发现四个旧武器的 WeaponType 为 Unknown：Weapons/DA_Item_TestSword（直剑）、
Weapons/DA_Item_TestMace（晨星锤）、Tests/RandomM4/DA_Item_DamageSword、Tests/RandomMVP/DA_Item_RandomSword。
主手为空时 AudioComponent.DefaultWeapon 为 OneHandedSword；装备后 GetContext 用装备类型覆盖默认值，
Unknown 没有 Hit 声音匹配，因此只剩共同挥动声。修复前 PIE 已复现：空手10次真实命中播放剑击声，
装备旧直剑10次真实伤害无 Hit 派发，运行时上下文为 Unknown。该差异不是挥动事件改成了另一套声音。
现已通过UE把这三把剑标为 OneHandedSword、晨星锤标为 OneHandedMace。
完整武器类型审计发现359个带Weapon配置的定义中只有上述4个Unknown；修复后独立进程回读Unknown为0，见 Saved/AttackSwing/weapon-types.json。

挥动声仍由角色行统一选择，不按每件装备切换；非剑武器没有专用 Hit 行，这是现有配置范围，
不将其回退为剑击。空主手仍沿用Greystone默认剑外观的单手剑音频语义，本次不改为空拳系统。
修复脚本 `Scripts/configure_attack_swing.py` 先备份再通过匹配版本UE保存；
`configure_audio_refinement.py` 已同步新挥动配置，重建时需先存在 ATT_DamageImpact。
只重做本次修复应运行 configure_attack_swing，不重跑其他全量音频脚本。

验证入口：`Scripts/smoke_attack_swing.py` 在独立、有音频设备的PIE执行空主手、直剑、晨星锤攻击；
`Scripts/verify_attack_swing.py` 核对实际派发、变体、不连续重复和命中分流。
晨星锤为随机装备，测试仅在内存移除roll配置以使用旧固定装备测试接口，不保存该临时更改。
本轮没有修改C++，未重新构建；现有 Umbra.Audio 自动化6/6通过（日志含引擎启动自测Condition failed，
不声称日志零错误）。人工听感、真实背包操作、多人及打包未验证。最终PIE结果见Progress。

本页覆盖 [BattleSkillAudio](BattleSkillAudio.md) 中统一SkillHit回退作为六技能主要命中声及旧战意语音的说明。配置脚本：`Scripts/configure_audio_refinement.py`。所有音频取自现有项目，没有下载新包、修改供应商声音或自动截短这批原始变体。音色最终仍需人工试听确认。

## 已确认的原因

通过UE AssetRegistry及动画资产实际读取，`DA_Audio_Default`只有一条通用SkillHit行，且伤害请求未携带技能身份，因此剑气、环绕剑、跃击和复苏命中均选择同组声音。现有普攻为2个挥剑、1个命中音；脚步已有5个素材，但随机选择允许连续重复。

Greystone的Jog_Fwd有4个Footstep Notify；侧移、后退、转向、起停及坡道动画均没有该事件。混合到这些动画时没有可靠脚步触发。基线PIE采样确认脚部姿势本身有正常抬起/落地，数据在Saved/AudioRefinement/feet-before.json；这不是音效概率随机漏播（原概率为1）。战意实际引用Greystone_Status_Buffed，用户确认其台词听感是治疗。

## 命中声音分流

FUmbraDamageRequest携带可选SkillDefinition；统一伤害入口把该定义放入GAS EffectContext.SourceObject，未指定技能时保持原Avatar来源。结算处FUmbraDamageAudio读取SkillId写入音频上下文，伤害公式、暴击结果与护盾规则不变。扫掠、投射物、环绕剑、方向技能表现的实际伤害请求均传入定义。没有伤害/被护盾完全吸收时不凭特效制造敌人受伤音。

音频库Match.SkillId为空是通配；明确技能匹配比通用武器/表面/角色匹配优先。保持组件覆盖库→默认库的原有层级；匹配到空Sounds仍表示静音。增加字段以默认None兼容现有资产。

| 技能 | SkillHit素材族 | 变体数 |
|---|---|---:|
| 1 斩切波 | BattleSoundLibrary/Magic__Mono/Air/Hit | 3 |
| 2 环绕剑 | Combined_Clips__Battle/Sword/OnFlesh：6、37、68 | 3 |
| 3 跃击震地 | Magic__Mono/Earth/Hit | 3 |
| 5 高空复苏 | Combined_Clips__Battle/Club/OnFlesh：0、31、62、93、124，作为重钝击层 | 5 |

4为护盾、6为愤怒增益，不额外制造伤害命中事件。6激活后的普通攻击仍按武器命中；实际伤害性质未变。区域落地/发动声继续由技能DA负责，每个敌人的受击声使用上述配置，不在每个敌人处重复播放整套落地爆炸。

显式技能行音量通常0.42，复苏0.5；Pitch 0.97～1.03，单目标0.08秒/全局0.025秒节流，空间衰减/并发沿用该DA。它们是库行参数，不读取技能SkillSoundVolume。原通用SkillHit保留供未配置技能回退。

## 普攻与语音

玩家Player.Greystone新增专用AttackSwing行：Battle/Sword/Sword_On_Flesh/Sword的5个变体，音量0.65、Pitch 0.96～1.04；保持原攻击动画Notify时机。通用Hit行改用SwordOnFlesh 0、31、62、93、124，音量0.6、Pitch 0.97～1.03；该通用行也会影响使用它的敌人近战，未新增敌人专属武器规则。

音频子系统按发声对象+事件记忆上一素材，多变体时排除上一条，单素材行仍正常播放；不改变游戏随机序列。弱引用随对象失效清理。脚步、挥剑、命中等数组变体均受益，内部SoundCue的随机节点不由该规则控制。

- 技能4：按用户补充要求，CastVoice使用Greystone_Status_Buffed，ResolveVoice清空，音量0.55；成功获得护盾时只播一次。
- 技能6：ResolveVoice改为Greystone_Effort_Attack（战斗发力组，实际依赖5个Effort_Attack Dialogue变体），CastVoice清空，音量0.6；实际增益生效时播放。移除原Status_Buffed台词，保留非语音增益爆发。

## 脚步与调校入口

BP_UmbraPlayerCharacter → AudioEvents → Audio|Feet：FootContactSteps=true、FootBones=foot_l/foot_r、FootContactHeight=5厘米、FootLiftHeight=12厘米。这是该角色蓝图唯一配置源，覆盖C++默认关闭。地面检测使用Visibility并读取物理材质供表面匹配；未配置表面行则使用现有通配脚步。

AudioEvents在TG_PostPhysics且依赖Mesh更新后读取最终混合姿势，每脚抬离地面超过12厘米才重新准备触发，落到5厘米内发声一次。0.09秒跨脚防重复；传送跳变、腾空、模型隐藏、实际速度低于15cm/s时重置，不用按距离定时补声。开启时忽略该角色旧Footstep Notify以防双播，其他角色原Notify路径保留；不修改供应商动画。该阈值以当前Greystone骨骼采样制定，其他角色需单独调校。

保留已有5个footstep_01～05；音量降至0.5，Pitch收窄为0.98～1.02，概率1，单角色0.065秒防重，全局冷却0（其他角色不能吞掉玩家脚步）。连续相同变体被排除。

## 验证与限制

`Scripts/audit_audio_refinement.py`只读记录真实库行、动画Notify、语音依赖；`Scripts/smoke_audio_refinement.py`使用带音频设备PIE；`Scripts/verify_audio_refinement.py`核对接地、播放分流、变体连续重复。结果和日志在Saved/AudioRefinement，最终数量见 [Progress](Progress.md)。

人工听感、多人网络延迟、复杂坡面/台阶、极低帧率、其他角色和Cook/打包未覆盖。脚步实测包含撞墙速度降为0时不再发声，不能将该段描述为持续高速运动。最初普攻测试错误注入了移动Action，随后改为PIE专用入口调用真实普攻能力，不改游戏输入绑定。

## 2026-11-17 补正：剑击声必须匹配攻击来源

此前通用 Hit 行未限制 Weapon，未知 SkillHit 的兜底也引用了剑击素材，导致非剑伤害带出剑声。现将五个剑击变体限定到单手剑、双手剑、刺剑；未知技能的兜底静音，四个已配置技能仍按 SkillId 选独立音色。Hurt 痛呼独立保留。

伤害快照不再继承受伤者的武器；只有明确标记 BasicAttack 的伤害读取攻击者武器，技能和未分类伤害清空 Weapon。Greystone 自带剑的 AudioEvents.DefaultWeapon 配为 OneHandedSword；实际主手装备定义优先覆盖，其他角色不推断为剑。配置来源为 DA_Audio_Default 与 BP_UmbraPlayerCharacter，配置脚本同步更新。此条替代上文“通用近战命中五变体”的范围描述。

## 2026-11-17 暴击提示与命中即时性

暴击提示替换为 BattleSoundLibrary HolyLight_Hit_2_M 派生的0.32秒短音（SW_CriticalAccent），音量0.65、Pitch1.15，不再使用旧 critical_hit 剑击近似素材。仍仅由 Damage_ResultCritical==1 的实际结算触发，不是每次受伤触发；与 Hurt 痛呼、攻击者 CriticalVoice 分离。

剑击五变体改用 Battle/Sword/Sword_On_Flesh/Impact 的独立命中层，而不是 Combined_Clips 的完整动作。旧素材5%峰值起音34.4–90.5ms、峰值88.3–183.7ms；新短音裁剪后同阈值起音约1ms，峰值42.4–78.0ms。阈值检测是波形测量，不代表人耳或声卡实测延迟。统一峰值0.8、0.48秒、0.5ms起始防爆音和60ms末尾淡出，原包不修改。

DA_Audio_Default 的剑类 Hit 音量0.6→1.1，Pitch0.98–1.02；冷却及全局冷却均0，收到真实命中立即分发，不排队。ATT_DamageImpact 球形内圈1200cm、衰减距离1800cm，兼顾俯视相机和远处战斗；暴击提示共用此衰减。SoundWave RetainOnLoad避免首次命中才请求音频块。音频分发位于 AttributeSet SetHealth 后、统计/UI通知前，时间来自真实伤害结算，未增加动画Notify触发。

来源记录：[DamageAudioSources](DamageAudioSources.json)。生成脚本 prepare_damage_audio.py，匹配版本UE导入/配置脚本 configure_damage_audio.py；完整重建时先执行旧 configure_audio_refinement.py，再执行 configure_damage_audio.py，后者是本轮音色/音量/衰减的最终覆盖。派生资源位于 /Game/Skills/Greystone/Audio/Damage；无需下载新库。

## 2026-11-18 统一音效增益

新增项目基础混音 /Game/Asset/Audio/Mixes/SM_UmbraMaster，由 Config/DefaultEngine.ini 的 Engine.AudioSettings.DefaultBaseSoundMix 自动加载。当前全部项目声音使用 Engine Master 根类；混音给 Master 及其子类统一乘2（约+6.02dB），Pitch=1，永久生效，保留原分类、单音效、技能AudioComponent和空间衰减的相对关系。无需逐个提高素材峰值，也不更改系统音量。

最终有效音量包含素材/组件/分类/运行时倍率，再乘该基础混音增益。配置脚本 configure_master_audio.py 按SoundClass根类去重，以免父子重复放大；当前仅Master一行。未来新增独立根SoundClass时需重新运行配置脚本或补充混音行。此前 configure_damage_audio.py 和 configure_audio_refinement.py 不会覆盖此基础混音。整体音量以后在SM_UmbraMaster的VolumeAdjuster调整。

## 2026-11-18 Magical Hit 与连续暴击升调

用户选定 Freesound 的 Magical Hit（SailorErick，ID 430769，CC0 1.0），替换之前HolyLight派生暴击提示。源页 https://freesound.org/people/SailorErick/sounds/430769/ 。使用页面公开HQ MP3，未下载需登录的原始M4A；原始下载哈希、媒体地址、导入时长及来源见 [MagicalCriticalSource](MagicalCriticalSource.json)。新资产位于 /Game/Asset/DownloadedAudio/Freesound/SailorErick/SW_MagicalHit，不改其他音效或已配置的总增益。

暴击仍在真实有效伤害SetHealth结算后立即派发；仅Damage_ResultCritical==1播放。由攻击者AudioComponent权威记录升调状态，PitchMultiplier随原有MulticastAudio上下文传至客户端，客户端不另计连击。1.5秒窗口内每次不同时间的连续暴击+0.03，默认1.00→1.03→1.06→1.09→1.12封顶；普通有效伤害打断，超过窗口复位；10ms内同批AOE目标不重复升调，不同攻击者独立。纯外观状态不参与GAS数值计算。

参数来源：AudioComponent CriticalChainWindow/CriticalPitchStep/CriticalPitchCap原生默认，角色BP可覆盖；运行时分别限制0.1–5秒、0–0.05、1–1.2。DA_Audio_Default Critical行固定基础Pitch=1，音量0.65、无事件冷却/全局冷却，独立CON_Critical最多8条并发、超限停最旧，保留正常连续暴击时尾音。总增益仍由SM_UmbraMaster控制。素材RetainOnLoad，无延后播放计时器。

重建顺序：prepare_damage_audio.py → configure_damage_audio.py → configure_magical_critical.py，最后一步覆盖旧暴击素材；无需重新运行总混音脚本。选中音色保持完整，不再裁成0.32秒。升调会适度加快播放，1.12上限下仍保留约2秒以上尾音。

最终播放资源为项目派生版 /Game/Skills/Greystone/Audio/Damage/SW_MagicalCritical，原始导入SW_MagicalHit保留不裁剪。波形测量原版5%峰值起音36.17ms，仅裁掉34.17ms前置低电平段，保留起音前2ms和之后全部尾音，最终2.450秒，最高Pitch1.12时约2.188秒。起音对齐不改变GAS触发时刻。

## 2026-11-18 同批范围暴击提示去重

同一攻击者10ms内的多个真实暴击只派发第一个Critical与CriticalVoice，判定在权威AudioComponent进行，后续目标不再发送重复音频RPC。此前仅做音调步数去重，本轮补上播放去重。普通受击音、技能命中音、每个目标的伤害及暴击标记仍正常处理。不同攻击者独立；去重窗口不会被被抑制的目标滑动延长，也不会被同批非暴击目标重开。下一次独立暴击不必等待2.45秒尾音结束。

## 2026-11-18 暴击短促版（最新覆盖）

按用户最新听感要求，Magical Hit播放版从2.450秒缩短为0.8秒，最后0.25秒线性淡出至零；清脆起音位置保持约2ms。Critical行音量从0.65降至0.45，约降低3.2dB，原始Freesound音频保留。最高Pitch1.12下播放时长约0.714秒。此项覆盖上文完整长尾参数；同步、连续升调、同批去重及总混音倍率均保持既有配置。仍由configure_magical_critical.py维护。
