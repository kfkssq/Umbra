# 寒冰与毒素附魔持续音效

2026-11-27 战意视觉后续修订：五种原包组合接入时复用本组件和既有学派映射，没有另加音频组件/循环入口。旧火焰循环与命中声补充显式 Fire 快照门控；毒素0.15–0.5秒等全部音量与音源配置保留。本轮实际回归与视觉边界见 [FocusOriginalEnchantment](FocusOriginalEnchantment.md)，不能将下文历史结果当作此次结果。

2026-11-27，用户审批：寒01 Cold Wind Loop + 仙01 Sparkly；涌01 Underwater [Loop] AMB + ZapSplat sizzle 14/12，弃用1及旧重叠循环。来源、下载SHA256、原始/派生资产路径及处理参数见 [来源清单](EnchantmentAudioSources.json)。Freesound两条使用公开HQ MP3（CC0）；液体底声使用Pixabay正式下载MP3；ZapSplat使用正式免费MP3并要求署名：**Sound effects obtained from https://www.zapsplat.com**。

## 资产与配置

原录音按 [下载归档规则](DownloadedAudioOrganization.md) 保存在 `/Game/Asset/DownloadedAudio/`，解码WAV保留原时长与声道。附魔派生WAV在 `/Game/Skills/Greystone/Audio/SW_Enchantment_*`。空间声音转为单声道、保留音高与速度，按RMS对齐并留至少3dB峰值余量。寒风0.15秒、仙尘0.8秒首尾交叉淡化；液体选择原录音30–60秒并用1.5秒交叉淡化。14/12仅做5毫秒端点淡化，不循环。原文件不修改。

`DA_SwordStorm` 与 `DA_BattleFocus` 的 **Audio → Enchantment → EnchantmentAudio** 按Cold/Poison配置。配置来源/覆盖顺序：结构默认值 → DataAsset显式值（导入脚本重跑会覆盖Cold/Poison行）→ 实例Start复制为本次施放快照。总音量为SkillSoundVolume乘各层Volume，并使用SkillAttenuation。Cold默认LoopVolume=.4、DetailVolume=.22；Poison默认LoopVolume=.4、AccentVolume=.5。没有配置的学派不播放这些新声音；火焰保留原有音频路径。

毒素 **IntervalMin=.15秒、IntervalMax=.5秒** 是前一条短音完成到下一条开始的静默时间，首次也等待随机时间。两条均匀随机选择、允许重复；运行时下限至少.05秒，上限至少等于下限，防止负值或倒置范围。短音自身不重叠，与持续底声可以同时播放。修改DataAsset影响下次施放。

## 生命周期

`UUmbraEnchantmentAudioComponent` 只负责本地表现，不执行伤害或状态规则。环绕剑使用已复制的VisualSchool；战意复制施放时AudioSchool，不能因施放后换装改变声音。持续声音挂接剑的场景组件/战意sword_bottom骨骼；非专服播放。Start幂等；环绕剑Retire停止所有新声音及定时器，Actor EndPlay也停止；战意沿真实GAS生命周期销毁时清理。刷新通过现有战意旧实例销毁机制清理，不能累计循环声。此轮没有重做战意火焰视觉。

## 复现与验证

- `Scripts/prepare_enchantment_audio.py`：依赖Saved/AudioTools内numpy/soundfile，准备源WAV和派生WAV，写来源清单。
- `Scripts/configure_enchantment_audio.py`：匹配版本Unreal Editor导入和保存资产，备份两个DA，写Saved/EnchantmentAudio/imported.json。
- `Scripts/smoke_enchantment_audio.py`：真实PIE按键施放，检查两技能Cold/Poison、换装快照、环绕剑收回、战意刷新、到期清理、随机短音及火焰/中立隔离。写Saved/EnchantmentAudio/PIE.json。

2026-11-27验证：音频解码/峰值检查通过；UE5.8.2 UmbraEditor Win64 Development完整构建成功（Build.log，最终FinalBuild.log为up to date）；编辑器导入并保存5个原录音、5个派生SoundWave及两个DA成功（imported.json）。真实音频混音器PIE六案例通过：两技能Cold/Poison循环层数、换装快照、寒冰环绕剑收回、战意刷新无重复循环、毒素短音不重叠及随机间隔、结束清理、火焰/中立隔离。证据均位于Saved/EnchantmentAudio，PIE_Final.log及PIE.json。最初测试脚本在收回后继续断言播放，修正检查时间窗后通过。

独立重启复测同样六案例通过，最新PIE.json对应PIE_Verified.log。`Umbra.Skills.SchoolBuffGrowth` 自动化回归Success（Automation.log，1项）。资产LFS属性、相关文本差异检查通过。尚未人工听审最终游戏混音、多人/中途加入、死亡场景、Cook/打包或完整Umbra自动化套件；PIE声音组件IsPlaying检查不等于听感验收。日志有既有启动Condition failed、Niagara/动画警告和音频缓冲欠载，未以本次测试宣称高负载播放稳定性。

2026-11-27间隔微调验证：UE5.8.2保存并读回两技能0.15–0.5秒配置通过（Saved/EnchantmentAudio/IntervalTuning.json）；重启真实混音器PIE两项毒素案例通过，检查底声、短音不重叠、换装快照、战意刷新和结束清理（IntervalPIE.json、IntervalPIE.log）。环绕剑测得静默间隔0.175–0.418秒，战意0.459秒及刷新边界0.600秒，运行采样允许帧/回调延迟；首次播放还含技能生成延迟。测试期间系统音频设备发生切换，未据此宣称听感验收或设备稳定性。本轮无C++改动，未重新编译、运行完整自动化或验证多人/Cook。

## 2026-11-27 战意起手音频修复

根因：`DA_BattleFocus` 已配置的 `StrikeSound=SW_FocusStart` 和 `ResolveVoice=Greystone_Effort_Attack` 没有丢失；`MulticastSkillPresentation` 的 `bSchoolGatedFire` 提前返回把共享起手声连同旧火焰视觉一起屏蔽，导致无学派及非火焰学派缺声。`MulticastSkillActiveEffect` 的同类门控也覆盖了通用施放音频；当前 DA 的 CastSound/CastVoice/ActiveSound 均为空，不能据此另叠加播放。

修复在现有 ASC 播放入口分离共享音频与旧火焰表现门控。继续由权威 `Strike()` 在原生效时刻（StrikeTime=.55秒、PlayRate=1）派发原 StrikeSound/ResolveVoice，并要求实际存在成功应用的 Focus GE；Commit失败、冷却拒绝、生效前中断不派发，bStruck保持单次结算。成功刷新沿用既定重新施放规则，每次成功生效播一次。没有把声音移到 FocusVisual 初始化、复制、Tick 或受击链；表现组件的重试创建不会重播起手声。旧火焰循环/结束音门控保持，寒冰与毒素持续声仍由 EnchantmentAudio 管理。

配置来源与优先级不变：DA的两个声音引用及 SkillSoundVolume=.65、SkillVoiceVolume=.6 → 原声音自身增益/并发 → SkillAttenuation与全局混音。人声保持项目已选定的 Greystone_Effort_Attack，不回退旧 Status_Buffed，不新增素材或改二进制资产。起手声音是所有学派共享；元素持续声音仍按施放快照选择，没有给其他元素擅自配置火焰声音。毒素 IntervalMin=.15、IntervalMax=.5 秒（短音完成后的等待）保持。

只读资产审计 `Scripts/audit_focus_start_audio.py`；真实音频设备 PIE 回归 `Scripts/smoke_focus_start_audio.py`。本轮证据位于 `Saved/FocusStartAudio`，最终验证状态见 Progress。测试统计 AudioComponent.IsPlaying 上升沿与并发数，不等同人工听感验收；多人复制/丢包未由单机 PIE 证明。

本次UE读回：AM_BattleFocus实际依赖A_BattleFocus_Mobile，两者Notify列表均为空；无需补动画Notify。中央DA_Audio_Default没有BattleFocus专属条目，当前起手音走DA直接引用，中央DamageImpact不参与。CON_GreystoneSkills保存MaxCount=8、平台扩展Default=16、StopOldest、RetriggerTime=0；人声调用不传这组并发，持续组件也不加入这组。已审计的人声/起手/火焰循环素材并发集合为空且关闭自定义并发，未发现由这组配置造成持续声被起手声抢占的路径。SkillAttenuation球形内圈250cm、线性衰减2200cm；SW_FocusStart自身Volume=1、时长.9秒；人声Cue自身VolumeMultiplier=.75。保留上述设置及全局混音，修复不通过提音量掩盖门控错误。

本轮最终验证：UE5.8.2完整构建成功；七种学派选择的真实混音器PIE通过，原声首次施放和刷新各一次，冷却失败/生效前取消不播；持续层数、毒素短音不重叠、到期清理通过。毒素静默采样.210–.451秒。相关自动化9/9成功；未人工听审、未测网络复制/死亡/Cook，详细证据和边界见 [Progress](Progress.md) 的“战意共享起手人声与特效声恢复”。
