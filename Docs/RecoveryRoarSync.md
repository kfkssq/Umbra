# 技能5吼声与接地同步

来源是已导入的Epic Paragon Greystone录音`/Game/ParagonGreystone/Audio/Wavs/Greystone_Effort_Ability_Ultimate_Rebirth_010`。原厂SoundCue随机选择010～014；10ms RMS包络测得第二段起点约1.63、1.77、1.93、1.67、1.78秒。固定使用010以维持统一节奏，原厂录音和Cue不修改，不添加外部音源。

`Scripts/audit_recovery_roar.py`通过UE导出WAV，`analyze_recovery_roar.py`计算10ms包络；`prepare_recovery_roar_sync.py`去掉开头0.14秒低电平引子，在1.63秒分段，两端3ms淡化避免切点杂音。不变速、不变调。首段1.49秒，第二段保留原尾音。文件先生成于Saved/RecoveryRoarSync，随后`configure_recovery_roar_sync.py`通过UE导入为项目资产：

- `/Game/Skills/Greystone/Audio/Recovery/SW_Recovery_Roar_Fall`：DA.ResolveVoice，确认落点并开始下降时播放。
- `/Game/Skills/Greystone/Audio/Recovery/SW_Recovery_Roar_Land`：DA.RecoveryLandingVoice，仅实际Landed后的震地表现播放，空中或取消不能触发。

两段使用原Cue的0.75音量及SoundClass，DA.SkillVoiceVolume保留；ForceInline加载避免第二段临时串流引起延迟。本地拥有者以2D播放两段语音，避免地面相机距离42米高空角色超出原2450cm衰减范围；其他监听者保留空间衰减，技能其它音效仍走原配置。

DA_StoneRecovery的RecoverySkyHeight=4200cm，RecoveryFallDuration=1.43游戏秒；保持约2937cm/s的下落速度（原2500/.85约2941cm/s），另留约0.06秒供CharacterMovement实际接地，目标从开始吼叫到接地约1.49秒。Fall段播放速度仍由现有规则匹配时长。第二段不依赖估算计时器：帧率、地面或下落中断造成时序变化时，以真实落地为准；不提前播放或仅凭音频时间制造地面伤害。

配置优先级：C++字段默认值→DA保存值；上面脚本是显式重建入口，会覆盖本功能列出的声音与高度/时长。手调在DA的Recovery|Sky内修改高度、时长及RecoveryLandingVoice，ResolveVoice位于声音配置。修改首段长度时同步调整RecoveryFallDuration，第二段仍由接地触发。旧的初始化脚本在分段资源存在时使用此配置。

验证脚本`Scripts/smoke_recovery_targeting.py`检查确认前两段都不播放、确认后只有首段、实际接地时第二段为一个活动声音组件、取消不播放第二段，并记录contact_seconds。运行结果以Docs/Progress.md为准。尚未主观试听音频设备的输出延迟或测试多人网络时差。
