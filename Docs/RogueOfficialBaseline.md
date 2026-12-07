# Sparrow：从官方基线逐项适配（2026-12-01）

> 2026-12-03复核：用户仍指出起停脚步与披风不自然。发现停止状态重入沿用旧播放位置等问题；本文旧行为通过不代表视觉完成。最新审计与待验证候选见 [RogueMotionRepair_2026-12-03](RogueMotionRepair_2026-12-03.md)。用户要求保留当前未保存UE窗口，只准备候选，因此本轮尚未切换正式资产。

此前 `ABP_SparrowOfficial` 的视觉效果已被用户否决，旧文档中的行为测试通过不能代表视觉验收。本轮不继续沿该图叠加修改，而从原包 Sparrow_AnimBlueprint 重新复制，建立官方对照后逐项修改。当前接入资产为 `/Game/Characters/Rogue/ABP_SparrowLocomotion`；GAS、游戏移速、加速度/制动、头像、Studio、Greystone资产均未修改。

## 为什么 Greystone 的做法不同

本轮重新通过 UE 读取当前 Greystone 图并实际录制相同移动路线。它使用完整 Jog_Fwd_Start/Jog_Fwd_Stop、各自的进入时间（.60/.72秒）、原状态机与分层，并将 LocomotionAnimationPlayRate 接至起停与循环；游戏侧依据 MaxWalkSpeed/参考速度提供稳定播放率。它没有采用上一版 Sparrow 的 `.45秒片段→.30秒`、`.75秒片段→.45秒` 两次裁剪重定时。

Sparrow官方图则用自己的 Jog 起停、.25/1.10秒进入位置和原过渡。上一版替换为Sprint的早期急停段，清空进入时间、统一缩短过渡，并重新定义倾斜输入，打破了这组配套关系。官方输入采用 `Delta(上帧朝向,本帧朝向)/dt/12`、FInterpTo速度6；上一版符号及比例不同。本轮适配器增加明确的官方输入模式，未改变其他使用旧适配器的资产默认值。

本仓库只找到当前项目的Greystone ABP，没有另一个可证明未修改的原包Greystone ABP，因此不宣称完成“Greystone相对出厂资产的全部差异”审计；依据是当前图、源动画引用与实际PIE对照。

## 独立增量及取舍

证据目录 `Saved/RogueOfficialBaseline/`，所有资产修改通过UE5.8.2保存。

| 对照资产后缀 | 唯一目的／改动 | 结论 |
|---|---|---|
| OfficialControl | 移除第三人称演示EventGraph绑定，以native提供原等价输入；完整姿态图不改 | 重新读取的姿态图文本与官方逐字相同，ControlPoseGraph.diff为空 |
| LowIdle | 只把Idle序列换为Travel_Mode_Idle_BowDown | 图差异仅一处引用；起停时序保持一致，但移动仍是原版举弓姿态，不能作为收弓成品 |
| FullTravel | 用完整原包Sprint起停及Sprint倾斜循环替换Jog引用 | 实录发现起步后半段与位移不协调，且1倍Sprint循环明显滑步；未直接接入正式角色 |
| TimedTravel | 起步从0进入，在源时间.60秒开始向Run混合，混合.25秒 | 只改节点进入／退出时机，不裁剪或加速动画；起步约.60秒后进入Run |
| CalibratedTravel | 单独将Run.PlayRate接入已有实测775cm/s参考的RunPlayRate | 恢复实际速度匹配；起停保持自然1倍播放，避免停车后停止播放收势 |

最终资产是CalibratedTravel的编辑器副本，BP_Sparrow仅改AnimClass。仍保留官方状态机中断关系、缓存、真实骨骼分层、全身选择与LegIK。站定时的蒙太奇分层选择也恢复官方图条件；本轮没有再调整射击片段、伤害、攻击间隔或转向接管逻辑。

当前收弓停步直接使用完整Sprint_Fwd_Stop，从1.10秒进入；没有使用先前`.35–1.10秒`那段大幅制动再加速播放。停止状态可能继续保持收势后的姿态数秒，但新输入可中断，不锁定移动；未新增一段人为等待。游戏胶囊仍按原规则停止，不声称已加入物理制动距离。短距离点击的路线包含原导航接受半径，不能把75cm目标距离等同于实际走满75cm。

## 实际验证

完整构建通过，最新日志BuildRate.log。中途编辑工具指针遍历编译失败已修正，BuildTimingFix.log记录修复后成功。官方对照224帧、LowIdle226帧、完整Sprint235帧、起步修正232帧、步频修正233帧、Greystone225帧，各约12秒，全部视口抓帧成功；原始状态保持recorded_pending_visual_review，未冒充用户验收。

逐段查看起步、跑动、到点停步、短点按、反向的取样序列；提供 `OfficialComparison.gif` 三栏连续实录，左Greystone当前图、中Sparrow官方对照、右当前收弓增量。按游戏时间15FPS采样、累计时间边界编码，共12秒，不插帧、不加速。Greystone比较是在同一个临时PIE角色上装载其实际网格、材质及ABP，以相同输入/移动规则比较动画；不是另一个完整Greystone技能或角色回归测试。

脚部世界速度采样仅作为辅助：完整Sprint1倍循环的低位脚样本仍有明显滑移，恢复775参考后较小；measurements.json记录样本数和结果。每只脚只有少量满足近地面/低垂直速度筛选的样本，不能视作正式支撑脚锁或精确滑移率验收，不能据此宣称优于Greystone。

无声音运行，未试听。部分离屏编辑器进程在完成写盘和正常退出日志后返回-1073741819（LowIdle、FullTravel），尚未定位；其余基线/Greystone/时机/校准录制退出0。Greystone设置动画实例的初始化帧报告原图Divide_DoubleDouble警告，记录在Greystone.log；不因本轮对照擅自改动Greystone。

正式接入后真实装备/输入回归237帧、11.95秒：移动、实体箭、释放前取消无新箭、释放后恢复移动通过，进程退出0；每帧确认没有错误方向范围技能Actor。原320cm短路线的旧断言要求进入Run，但新起步结束前可能已到点，因此首次覆盖断言失败，保留ShortRouteCoverageMismatch.json。测试修正为长路线负责Run、短路线负责起停/取消；显式设置UMBRA_ROGUE_SPLIT_LOCOMOTION_CHECKS=1时必须读取并断言独立长路线证据，未跳过Run覆盖。修正后重新运行通过，见Gameplay/evidence.json、CombatFinal.log。此项是行为回归，不代表射击视觉已重新精修完成。

仍待验证／精修：起步与位移完全匹配、支撑脚相位、短点连续打断、坡地台阶、移动/攻速范围、低帧率、死亡/控制/闪避、多人/Cook，以及连射与穿透。原披风模拟参数保留，急转仍可见明显横摆；本轮不宣称披风已解决。新的射击视觉精修也未完成。

## 操作、配置与回退

在 `L_SparrowPrototype` PIE，点击远处地面观察连续起跑／循环／到点停步，再短点按、反向；正常装备起始弓后点击敌人，并分别在离弦前后点击地面取消。正式角色引用以promotion.json为准。

顺序与覆盖：configure_rogue_official_baseline.py创建官方/待机对照；configure_rogue_full_travel.py替换完整移动引用；configure_rogue_travel_timing.py仅设起步进入/退出；configure_rogue_calibrated_travel.py仅接循环步频；promote_rogue_official_baseline.py核对正式BP基线SHA256后复制候选并接入。创建脚本发现同名资产会拒绝覆盖；它们不是可随意重跑的全项目重置脚本。旧configure_rogue_official_animation.py属于用户否决版本，不应作为当前配置入口。

回退：通过UE把BP_Sparrow.Mesh.AnimClass改回promotion.json的before（ABP_SparrowOfficial），只恢复这项引用；这会返回用户否决的旧效果，仅用于比较。原官方参考与所有中间增量保留，不删除、不替换二进制。若要撤回代码，仅撤本轮新增基线模式及编辑辅助函数，先确认引用关系，再关闭编辑器完整构建；不回退他人工作，不reset/clean。
