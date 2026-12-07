# 零散网络音效统一归档

2026-11-27：附魔持续音效新增 Freesound/magnuswaker、Freesound/opticaillusions、Pixabay/DCSFX 和 ZapSplat 原录音；来源、许可、SHA256及目标资产路径见 [EnchantmentAudioSources](EnchantmentAudioSources.json)，接入及验证见 [EnchantmentAudio](EnchantmentAudio.md)。

2026-11-22：将Codex协助在线查找并下载的18个零散音效目录统一迁至 `Content/Asset/DownloadedAudio/`。保留原来源目录和内部层级，原始录音不裁剪、不变调。完整音效包BattleSoundLibrary、既有Audio基础库及技能派生音频不属于此次迁移。

## 以后规则

- 单条或少量独立下载的原始音效：`/Game/Asset/DownloadedAudio/<AuthorOrSourceCollection>/`；不要再在Asset根目录新增单音效文件夹。同作者同组来源尽量复用目录；跨作者网站集合保留作者子目录，例如Freesound/SailorErick。
- 完整资源包：仍放 `/Game/Asset/<PackName>/`，保留包内结构；不要仅按文件数量拆分完整包。
- 游戏加工版：保留在技能/功能目录，例如 `/Game/Skills/Greystone/Audio/`；原件与派生版分开，处理参数可追溯。
- 每次导入必须在Docs记录作者、作品页URL、许可与署名要求、下载源哈希、当前资产路径和处理说明。已有许可与来源记录继续作为依据，归档不改变许可。
- 移动已有资产必须通过对应UE版本，先备份源资产和引用者，更新硬/软引用与脚本中的路径，再保存并在独立进程验证。重定向器确认无引用后通过UE清理，禁止文件系统直接搬动uasset。
- WAV导出验证与迁移分进程执行：本引擎SoundExporterWAV可能生成临时SoundWave对象，不应让目录迁移把导出临时对象一起保存。

## 已归档目录与来源记录

以下路径均相对 `Content/Asset/DownloadedAudio/`：

| 目录 | 来源/许可记录 |
| --- | --- |
| SFXMint | [CharacterSwitchAudioSource](CharacterSwitchAudioSource.json)（用户下载 transition-whoosh-87，当前绑定完整原版；0.3 秒候选保留但未使用，CC0、AI生成） |
| KenneyInterfaceSounds/Audio | [CharacterSwitchAudioSource_Kenney](CharacterSwitchAudioSource_Kenney.json)（仅导入 confirmation_001，CC0，保留的旧候选） |
| DragonStudioEpicSpellImpact | [EpicSpellImpact](EpicSpellImpact.md)、[来源JSON](EpicSpellImpactSources.json) |
| DragonStudioFireSpellImpact | [OrbitSwordAudio](OrbitSwordAudio.md) |
| DragonStudioHardHeavyImpact | [RockSmashAudio](RockSmashAudio.md) |
| FloraphonicReverseWhoosh | [RecoveryWindAudio](RecoveryWindAudio.md) |
| Freesound/SailorErick | [MagicalCriticalSource](MagicalCriticalSource.json) |
| GFXSoundsSuperhero | [RecoveryLaunchAudio](RecoveryLaunchAudio.md) |
| LordSonnyPunchRock | [RockSmashAudio](RockSmashAudio.md) |
| LordSonnyRockCinematic | [RockCinematicLanding](RockCinematicLanding.md) |
| MidimagicianFire | [OrbitSwordAudio](OrbitSwordAudio.md) |
| MixkitLava | [RecoveryLavaAudioSources](RecoveryLavaAudioSources.json) |
| MusicForVideoWhoosh | [RecoveryDescentAudio](RecoveryDescentAudio.md) |
| QvantorWhooshDeepHeavy | [DeepHeavyWhooshSources](DeepHeavyWhooshSources.json) |
| RyusaMagicShield | [GuardAudio](GuardAudio.md) |
| SFXMintMagicDebuff | [GuardAudio](GuardAudio.md) |
| SFXMintVolcano | [RecoveryLavaAudioSources](RecoveryLavaAudioSources.json) |
| Squirrel404LargeSword | [OrbitSwordAudio](OrbitSwordAudio.md) |
| TheMediaGuyEarthquake | [RockSmashAudio](RockSmashAudio.md) |
| UltraaxviiSwordContact | [SwordContactSources](SwordContactSources.json) |

迁移映射和迁移前导出WAV哈希见[清单](DownloadedAudioOrganization.json)。原始压缩下载文件哈希仍在各来源记录中，不能与解码WAV哈希混用。导入/配置/验证脚本中的固定路径及动态pack导入入口已更新。

## 验证入口

`Scripts/organize_downloaded_audio.py` 默认仅审计旧目录；在另一UE进程中传入 `-AudioMove` 执行一次性迁移，已迁移后不应重复运行。`Scripts/verify_downloaded_audio_organization.py` 在独立进程读回迁移清单，验证18个磁盘资产、旧引用/重定向器清空、引用者指向新路径、时长及导出WAV哈希一致。证据和备份在Saved/DownloadedAudioOrganization；本轮最终验证状态见[Progress](Progress.md)。

2026-11-23：新增 Freesound/Bastianhallo/SW_LevelUp（用户选定 L1），来源、HQ OGG 下载哈希及导入参数见 [LevelUpAudioSource](LevelUpAudioSource.json)。

- 2026-11-25：新增 `Freesound/LeMudCrab/SW_MoneyPickup`，CC0，公开 HQ OGG 预览；来源与哈希见 [GoldPickupAudioSource.json](GoldPickupAudioSource.json)。仅绑定 GoldPickup，不用于普通材料/装备 PickupSuccess。

- 2026-11-25 用户选定 G2：新增 `Freesound/RalphWhitehead/SW_CoinBagPickupDrop`（CC0，公开 HQ OGG），替代 GoldPickup 的 LeMudCrab 版本。当前来源见 [GoldPickupAudioSource.json](GoldPickupAudioSource.json)；旧录音与 [历史来源](LeMudCrabMoneyPickupSource.json) 保留，普通 PickupSuccess 仍为 put_item。

- 2026-12-02：毒火爆炸两条Pixabay原音归档到DownloadedAudio/Pixabay/freesound_community和Pixabay/biww；已审核派生混音在Combat/Elements/Audio/SW_PoisonFireBalanced。来源URL、许可、原MP3与导入WAV哈希见[PoisonFireAudioPreview.json](PoisonFireAudioPreview.json)。

