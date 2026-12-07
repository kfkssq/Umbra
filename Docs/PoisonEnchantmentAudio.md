# 毒素附魔持续音效试听

最终用户已审批底声Underwater [Loop] AMB；正式接入与最新验证见 [附魔持续音效](EnchantmentAudio.md)。本页以下内容为选型和试听历史。

## 当前方案（2026-11-27 用户修订）

仅保留14、12，弃用1；旧重叠循环作废但不删除历史文件。14与12作为单次音效随机选择，在上次播放结束后等待随机间隔。试听暂定下限0.8秒、上限2.4秒；通过 `Scripts/prepare_poison_random_audition.py --interval-min 0.8 --interval-max 2.4` 调整，要求0≤下限≤上限。允许连续抽到同一条。首次播放也有随机等待。

新试听为 `Saved/PoisonEnchantmentAudio/Poison_Random_14_12_Preview.wav`，包含10次播放；独立24 bit WAV为 `Poison_Sizzle_14_OneShot.wav` 和 `Poison_Sizzle_12_OneShot.wav`。事件时间表见同目录 `random_audition.json`。这只是可重现试听，不是固定循环。已验证仅含14/12、间隔在界内、音频无削波；未实际听觉验收。游戏运行时随机调度与可编辑上下界尚未接入，低沉液体涌动底声仍待用户审批。

冰霜上一批 Glitter、Elemental Mutation、Qvantor 候选全部被用户否决；继续寻找新的魔法冰霜持续颗粒音色，保留寒01主风声。

## 历史重叠试听（已废弃）

2026-11-27：用户选定 ZapSplat Acid Burn and Sizzle 的 14、12、1，并要求重叠循环。已通过网页正常下载三条免费 MP3，保留原文件在 `Saved/PoisonEnchantmentAudio/Source/`。下载页标注需要署名；署名文本：Sound effects obtained from https://www.zapsplat.com。来源、原文件 SHA256 和处理参数见 [来源清单](PoisonEnchantmentAudioSources.json)。

使用 [制作脚本](../Scripts/prepare_poison_enchantment_loop.py) 剪除近静音头尾，按 14 → 12 → 1 顺序以约 0.52–0.65 秒等功率淡入淡出重叠，末尾与第一条也重叠。保留原音高与速度。产物为 48 kHz 双声道、24 bit、约 5.05 秒的循环 WAV；另提供重复六次的约 30 秒试听 WAV。仅试听首尾有整体淡入淡出，循环原件没有整体淡入淡出。

验证：三条 MP3 均成功解码；输出有限值、峰值 -3 dBFS、无数字削波；已记录循环边界相邻样本差。尚未实际听觉验收、导入 Unreal、接入附魔或运行 PIE。没有修改游戏代码或二进制资产。正式导入时原件归档至 `/Game/Asset/DownloadedAudio/ZapSplat/`，派生循环归技能音频目录；具体资产路径待实际导入后记录。

寒冰主声仍为用户选定的 Cold Wind Loop（magnuswaker）。叠加层的最新要求为魔幻电影式的冰霜闪烁、魔法颗粒沙沙质感；《冰雪奇缘》仅作音色参考。普通沙锤、雨棒及真实碎冰候选已撤下，新的叠加层待用户审批。
