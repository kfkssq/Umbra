# Rogue 第二角色接入计划

> 2026-11-29 更新：用户已导入 Sparrow 并确定远程游侠方向，要求参考暗黑4、先写方案。后续以 [Sparrow远程游侠方案](SparrowRoguePlan.md) 为准；以下候选与“未导入”描述保留为早期记录，不代表当前状态。

2026-11-29：用户要求对齐 Greystone 已实现功能，技能必须在实际动画审查后由用户决定。素材尚未导入，英雄尚未选定。本轮仅完成源码盘点、候选整理和只读审计工具，不代表可玩角色已接入。

## 素材候选

以下为选型建议，不是技能设计。官方页面确认各包包含模型、动画、动画蓝图、皮肤与特效；动画数量、可用性、骨架、通知及 UE5.8 兼容性仍待编辑器确认。

| 候选 | 适配判断 | 需权衡 |
| --- | --- | --- |
| [Countess](https://www.fab.com/listings/0bf014eb-f2ed-4029-adda-81a855eb5220) | 官方定位含 Gothic、Vampire、Assassin；优先作为 Umbra 暗黑近战 Rogue 候选 | 吸血鬼视觉是否符合用户的 Rogue 定位 |
| [Kallari](https://www.fab.com/listings/ec8f2cb8-f904-4473-902f-67ade18bd225) | 官方设定为合成刺客；优先作为刺客风格候选 | 科幻造型与项目美术风格的差异 |
| [Sparrow](https://www.fab.com/listings/7d76ddf0-d9ce-4d00-939e-d72793534d01) | 官方 Archer 标签，适合用户希望的弓手方向 | 远程普攻需要额外适配，不能直接视为近战普攻换动画 |
| [Shinbi](https://www.fab.com/listings/e3b7b93c-2633-4f60-8cf1-8ee5bf7de4a9) | 灵狼、魔法主题备用 | 流行歌手主题与暗黑 Rogue 差异较大 |

## 实施顺序与监督节点

1. 用户选英雄。获取包后登记作者、官方来源、许可、原始文件哈希和导入路径。第三方目标为 `Content/Asset/Paragon<Hero>/`；如原始引用依赖旧根路径，先临时项目导入，再用编辑器迁移/移动与修复重定向器。
2. 运行 `Scripts/audit_rogue_animations.py`，只读导出序列、蒙太奇、骨架、时长、根运动和通知信息。原包不改。逐个播放动画，核对身体位移、武器轨迹、起手/命中/收招、可移动施放条件。导出信息不能替代观看动画。
3. 创建独立 Rogue Pawn/PlayerState/普攻能力配置及验证入口，复用现有 C++。默认主地图保留，先在独立入口验证。现有项目已经有 Manny 实验场模式，可参考其隔离方式；暂不引入完整角色选择或存档系统。
4. 接入通用系统并核对下表。模型/死亡/闪避/普攻动画必须绑定正确骨架。不得把 Greystone 六技能、剑盾挂点、肖像和战士文案直接当成 Rogue 成品。
5. 给用户逐项展示动画与可行机制选项，记录批准的动画路径、命中时刻、位移、范围、费用、冷却、学派交互与表现。未批准技能保持未配置。技能槽数量、技能名称、潜行/背刺/毒伤等均不预设。
6. 每项批准后实施并验证，最后进行两角色回归，逐行标记已实现/已验证/未验证；不以继承了组件代替实测。

## 功能对齐清单（初版）

所有 Rogue 行当前均为未接入；Greystone 蓝图实际配置待编辑器读取确认。当前源码及最新配置优先于历史技能文档。

| 功能 | 复用入口与 Rogue 工作 | 验收 |
| --- | --- | --- |
| 移动、点击寻路、追敌、转向、镜头、光标 | `AUmbraPlayerCharacter` 与现有 Controller；复用输入并适配 AnimBP | 键盘/点击、障碍、追敌、移动取消 |
| 普攻、连击、攻速、命中窗口 | `UUmbraBasicAttackAbility` 独立 BP；配置本角色蒙太奇、通知、武器挂点 | 多攻速、命中一次、取消和连续攻击 |
| GAS、属性、装备派生数值 | `AUmbraPlayerState` 的 ASC/AttributeSet/DerivedStats/Equipment | UI 与真实结算一致；无重复初始化 |
| 背包、装备、掉落拾取、金币 | 现有 Inventory/Equipment 及世界交互 | 穿脱、交换、满包、属性恢复、掉落拾取 |
| 成长与技能升级展示 | Progression 与现有技能等级/描述链 | 升级、技能点、属性与描述同步 |
| 药剂、闪避及表现 | SurvivalComponent；其中 DashMontage 为角色专属覆盖 | 次数、补充、位移碰撞、动画骨架 |
| 死亡、中断、清理 | PlayerCharacter DeathAnimation 与现有 ASC 清理 | 死亡禁输入、停攻击、移除持续效果 |
| HUD、角色菜单、预览、身份和头像 | 共用控件规则，配置 Rogue 身份/预览/图片 | 各页面、装备预览、技能栏与 Tooltip |
| NPC 服务及现有场景交互 | 沿用现有 Controller 与服务组件 | 当前已实现入口可用；不补造历史未完成系统 |
| 技能、学派、状态与特效 | 使用已批准设计接入现有技能执行器和 GAS 快照 | 释放/取消/冷却/学派/死亡清理 |
| 音频 | 中央音频库，按伤害形式/目标表面路由 | 实际结算触发、零伤害门控、节流与角色声音 |

配置原则：C++ 默认 → 对应 Rogue Blueprint/技能 DA 显式覆盖；战斗值继续由现有 GAS/装备/成长链解析。不得为 Rogue UI 另写计算公式。需要新规则时独立小改动，不为选型预先创建继承层。

## 当前验证

- 已阅读 PlayerCharacter、PlayerState、BasicAttackAbility、SurvivalComponent 等配置入口；检查 Content 目录，未发现所列候选素材包。
- Git 常规 status 遭遇 git-lfs filter-process 错误；使用仅当前命令禁用 filter 的只读 status 盘点，发现大量既有改动，未修改 Git 配置或现有资产。
- 审计脚本仅完成 Python 语法检查，尚未在 UE 执行。未构建、未 PIE、未进行动画视觉审查、未验证素材兼容性。
- 后续构建遵循 [EditorSetup](EditorSetup.md)；测试与历史基线见 [Progress](Progress.md)，伤害音频遵循 [DamageAudioArchitecture](DamageAudioArchitecture.md)。
