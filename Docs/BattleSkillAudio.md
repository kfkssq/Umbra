# 六技能 BattleSoundLibrary 音频

配置脚本 `Scripts/configure_battle_skill_audio.py` 仅通过 UE 编辑器导入/保存声音和六个 DA 的音频字段，保留语音、动画、伤害、费用、冷却。原库 `/Game/Asset/BattleSoundLibrary` 不修改；来源和许可沿用 [BattleSoundImport](BattleSoundImport.md)。

## 素材与映射

`Scripts/prepare_battle_skill_audio.py` 根据导入清单查找原 PCM，生成16段48kHz、16位单声道项目声音。自动去掉开头低幅静音，按明确时长裁剪、叠层，首尾淡化，峰值归一到0.78。此处理保证边界和增益可控，不代替人工试听。配方与逐层来源见 [BattleSkillAudioSources.json](BattleSkillAudioSources.json)，本机生成报告写入 `Saved/BattleSkillAudio/recipes.json`；源数据仍来自原导入清单，不凭资产文件名读取二进制内容。

| 技能 | 项目声音 |
|---|---|
| 1 斩切波 | WaveCharge：气流蓄力；WaveRelease：剑风+气流命中层；WaveFlight：短飞行气流 |
| 2 环绕剑 | OrbitSummon：增益+剑声；OrbitPass：每圈短剑风；SoftEnd：收回/到期消散 |
| 3 跃击震地 | LeapRise：腾空气流；LeapLand：土系命中+爆破 |
| 4 护盾 | ShieldRaise：增益+盾声；ShieldHit：盾撞击+圣光短冲击；ShieldBreak：更强冲击；SoftEnd：自然到期 |
| 5 高空复苏 | RecoveryCharge：暗能量蓄积；RecoveryVanish：化粒消散；RecoveryFall：下落气流；RecoveryLand：土系爆破+撞击+低音量增益层 |
| 6 战意 | FocusStart：增益爆发；SoftEnd：自然到期 |

资产位于 `/Game/Skills/Greystone/Audio/Battle/SW_*`。当前未添加持续嗡鸣；环绕剑采用独立于伤害的每圈一次短声。恢复落地声音含低音量恢复提示，不声称该库包含独立岩石实录或专用治疗录音。原角色语音保留。

## 触发、参数与所有权

- DA 保存值覆盖 C++ 空引用默认。SkillSoundVolume 为统一技能音效增益，当前通常0.65、复苏0.8；SkillVoiceVolume不改。
- CastSound使用可追踪附着组件。释放/结束/取消/死亡会淡出；复苏消失、下落阶段替换同一槽，真实接地或中断清理。StrikeSound在实际技能结算位置播放，已发生的落地/发射尾音自然完成。
- ProjectileSound由投射物拥有，音量为SkillSoundVolume×0.35，使用SkillAttenuation；撞击或销毁停止。不配置额外ImpactSound，避免与真实命中回退重复。
- SustainPulseSound当前仅供环绕剑使用，按OrbitPeriod每圈播放一次，音量为SkillSoundVolume×0.3。卡顿不补播错过的圈数；剑退休淡出，销毁停止。短召唤动作结束或施放其他技能不停止剑声。
- 护盾受击从GAS IncomingDamage真实吸收后通知ASC；普通受击声至少间隔0.12秒，破盾绕过该限流。破盾与自然到期是不同事件；刷新/死亡/切换角色清理不播自然到期声。
- 战意EndSound仅在效果自然到期时播放；刷新/死亡等提前移除不播到期声。增益实际应用仍走现有GAS链。
- 附加音效沿用技能空间衰减和并发配置。环绕剑固定AudioComponent每圈重用，不积累实例。当前通用SkillHit换成库内三个Sword_On_Flesh_Impact变体，音量0.35，每目标0.12秒/全局0.06秒限流；它仍是当前六技能的共享实体命中回退，未来新增角色应另做类型匹配。
- 配置脚本写入前备份已有资产至Saved/BattleSkillAudio/Backup。运行旧configure_greystone_audio.py会恢复旧声音，需重新运行本配置；人工调校期间不要重跑初始化脚本。
- 生成WAV位于Saved/BattleSkillAudio/Wav；清理Saved后先恢复原包导入清单及提取源，再运行prepare脚本重建。无需修改或重新导入供应商资产。

## 验证

`Scripts/smoke_battle_skill_audio.py`：带音频设备的渲染PIE，检查六技完整播放、起手取消、复苏下落取消、环绕剑收回/死亡/与护盾共存、护盾吸收/破裂。检查真实AudioComponent的播放状态，不以引用存在代替播放成功。编辑器测试伤害入口仅允许PIE，在GAS中提交已结算的IncomingDamage，验证护盾消费和音频通知；不是护甲公式测试。

本轮最终验证结果见 [Progress](Progress.md)。未完成逐条人工试听、多人网络去重、Cook/打包与密集战斗混音验收；不把自动裁剪或组件播放状态描述为主观听感通过。

## 2026-11-17 后续修正
通用命中方案已升级为技能身份分流，普攻变体与脚步接地检测已优化。技能4使用增益台词，技能6使用攻击发力语音；当前细节见 [AudioRefinement](AudioRefinement.md)。

## 2026-11-18 剑气飞行声音覆盖

剑气 ProjectileSound 改用 Qvantor 的 Whoosh Deep Heavy（CC0）派生版本。原音、裁剪规则、配置优先级和验证入口见 [剑气厚重飞行音效](DeepHeavyWhoosh.md)。仅飞行层更新，旧表中的 WaveFlight 不再是当前绑定；重跑全量音频脚本后需运行 configure_deep_heavy_whoosh.py 恢复该选择。

## 2026-11-18 剑气命中声音覆盖

剑气专属 SkillHit 行改用 ultraaxvii 的 Sword Contact (with swipe)，替换此前 Air_Hit 变体。真实伤害触发，不新增投射物碰撞音，保留独立飞行声。来源、编辑器配置入口与验证见 [SwordContact](SwordContact.md)。全量音频初始化后需最后运行 configure_sword_contact.py 恢复该选择。

## 2026-11-18 当前剑气命中选择

用户随后改选 Epic Spell Impact，替换 Sword Contact；当前来源、许可和恢复脚本以 [EpicSpellImpact](EpicSpellImpact.md) 为准。飞行仍为 Whoosh Deep Heavy。
