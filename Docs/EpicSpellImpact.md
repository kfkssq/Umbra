# 剑气命中：Epic Spell Impact

## 2026-11-18 恢复未处理原音（当前覆盖）

按用户最终选择，SkillHit/BreachSlash恢复引用 `/Game/Asset/DownloadedAudio/DragonStudioEpicSpellImpact/SW_EpicSpellImpact`，保留完整2.112秒原音及尾部，不裁剪、不淡出、不重新处理素材。原音量0.42及其他播放参数沿用。恢复入口为 `Scripts/restore_skill1_original_impact.py`；备份、源资产SHA256与保存报告位于Saved/Skill1OriginalImpact。重建时最后执行此恢复脚本，不再执行下方历史短尾脚本。短尾副本保留但该行不再引用；挥剑fast_01和暴击提示不改。

## 2026-11-18 命中尾音移除（历史，已被原音恢复覆盖）

用户试听实际导出的SW_EpicSpellImpact后确认，命中后的异常挥动尾音来自爆炸原素材自身，
不是swordswing_fast_01。此前依据挥剑素材时长作出的归因不成立。普通/暴击PIE追踪确认：
普通命中只新增EpicSpellImpact的SkillHit派发，暴击另有MagicalCritical；飞行AudioComponent在碰撞时停止，
技能蒙太奇及源Attack_C_Slow均无音频Notify。施法语音从起手开始，未在命中后重触发。

当时使用项目副本 `/Game/Skills/Greystone/Audio/Damage/SW_SwordWave_ImpactShort`：
原2.112秒录音保留前0.55秒，最后0.18秒线性淡出至零；前0.37秒、声道、采样率、音高及增益保持原值。
该处理移除用户指出的后段，保留爆炸冲击。供应商原资产及来源/许可不变。
仅替换DA_Audio_Default的SkillHit/BreachSlash行Sounds；原音量0.42、Pitch范围、衰减及冷却不变。
技能DA的fast_01挥剑、DeepHeavy飞行、语音及全局暴击音均不改。

执行 `Scripts/configure_skill1_impact_short.py` 即可从已导入原音重建，无需再下载；
此为历史处理流程，当前不要重跑短尾脚本。备份和源哈希记录于Saved/Skill1Tail/short-impact.json。
验证脚本 `Scripts/smoke_skill1_impact_short.py` 分别运行普通命中与保证暴击，读取真实声音组件及派发日志。
最终验证结果见Progress；保留原素材便于回退，不用改写第三方二进制或更改战斗逻辑。

2026-11-18 用户将剑气命中从 Sword Contact 改为 DRAGON-STUDIO 的 [Epic Spell Impact](https://pixabay.com/sound-effects/film-special-effects-epic-spell-impact-478364/)。许可为 [Pixabay Content License](https://pixabay.com/service/license-summary/)，不是CC0；允许免费使用、修改，无强制署名，禁止将素材单独原样分发或销售。用于本游戏音效，保留作者与来源，见 [来源记录](EpicSpellImpactSources.json)。

下载原文件 `dragon-studio-epic-spell-impact-478364.mp3`，UE5.8.2原生导入为 `/Game/Asset/DownloadedAudio/DragonStudioEpicSpellImpact/SW_EpicSpellImpact`，时长2.112秒；未裁剪、变调或改变素材增益，关闭循环，RetainOnLoad。

仅修改默认音频库 `DA_Audio_Default` 的 `SkillHit/BreachSlash` 行 Sounds，替换SW_SwordWave_Contact；音量0.42、单目标冷却0.08秒、全局冷却0.025秒和现有衰减/并发/音高范围保持。组件覆盖库仍优先于默认库。沿用真实GAS伤害结算入口，碰墙/射程到期不新增声音，不配置DA的ImpactSound。飞行声仍为Whoosh Deep Heavy。旧Sword Contact资产保留但不再由该行引用。

配置入口 `Scripts/configure_epic_spell_impact.py`，原MP3需置于 `Saved/EpicSpellImpact/Source`，配置报告与修改前备份在 `Saved/EpicSpellImpact`。清理Saved后重新下载源文件可重建。全量初始化及旧Sword Contact配置会覆盖该选择，重建时最后运行本脚本。

验证入口 `Scripts/smoke_epic_spell_impact.py`：独立带音频PIE读取磁盘配置，命中与释放前取消；日志中命中场景应恰有一次新音效SkillHit调度，取消场景零次。实测见 [Progress](Progress.md)。调度日志不代替人工听感或扬声器录音。
