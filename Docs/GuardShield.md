# 技能4：随身护盾

> 当前外观（2026-11-27）：无元素学派仅双盾；元素学派按 `DA_Guard.GuardSchoolEffects` 选择 FANVFXCollection2 原包护罩色版，详见 [当前素材与配置](NeutralVFXImport.md)。下文单一 ActiveEffect 护罩入口及旧护甲规则属于历史版本；当前规则见 [SchoolBuffRevision](SchoolBuffRevision.md)。

2026-11-16：本页覆盖旧 Guard 原地防御/护甲加成说明。

- 数字键4仍绑定 `DA_Guard`。施放即获得最大生命值30%的护盾，持续5秒；再次施放以当前最大生命值刷新容量和到期时间，不叠加。
- 所有经过现有 GAS `IncomingDamage` 链的伤害先完成护甲/抗性结算，再消耗 `Shield`，仅溢出扣生命。护盾不再提供额外护甲或物理抗性。直接修改 Health 的调试接口不视为伤害。
- 举盾和收手合计约0.708秒，全程可移动；短动作结束解除攻击状态，护盾继续存在，可继续普攻/施放其他技能。受击或眩晕中断动作不会撤回已经获得的护盾；死亡、Avatar切换及ASC清理会撤销护盾。
- 使用原包 `Content/Asset/FANVFXCollection2/5_ParticleSystem/Shield/Shield_01/P_Shield_01_01`。球形效果绑定角色根组件中心，缩放2.5、Z偏移−114cm（抵消原球体离地原点），包裹并跟随角色；容量耗尽或到期立即移除。原包粒子均使用 local space，无需修改第三方素材，来源沿用 [ExternalVFXImport.md](ExternalVFXImport.md)。
- `A_Guard_Mobile` 为 `Deflect_InPlace` 的项目副本，关闭根运动并锁根。`AM_Guard` 只播放单段原动作，移除原来的延长举盾停顿，UpperBody插槽、PlayRate=1.6。

配置唯一来源为 `DA_Guard`：`GuardShieldFraction=.3`、`GuardDuration=5`、`PlayRate=1.6`、`ActiveEffectOffset=(0,0,-114)`、`ActiveEffectScale=(2.5,2.5,2.5)`。C++默认值仅为未覆写字段提供回退；本阶段无装备/技能树覆盖。旧 `GuardArmor/GuardPhysicalResistance` 保留兼容字段但当前技能不读取。

实现：SweepAbility负责短施法动作和移动许可标签；ASC负责独立护盾计时及特效生命周期；AttributeSet复制剩余Shield并在GAS伤害结算时消费。UI描述来自Definition，不重算伤害。

编辑入口：[configure_guard_shield.py](../Scripts/configure_guard_shield.py)，只在匹配的UE编辑器中运行。写入前备份至Saved/GuardShield/Backup。重复执行会覆盖本页列出的技能4调参；旧扩展/原生套装批量配置脚本可能恢复旧视觉配置，执行后需重跑此专用入口。

验证入口：`Umbra.Skills.GreystoneExpansion` 覆盖吸收、溢出、破盾、重复刷新不叠加；[smoke_guard_shield.py](../Scripts/smoke_guard_shield.py) 用真实Enhanced Input注入检查移动、短动作结束、护盾保留、刷新后旧计时不误清理和到期特效清除。报告及截图写入Saved/GuardShield。当前执行结果见 [Progress.md](Progress.md)。

尺寸专用入口：[configure_guard_size.py](../Scripts/configure_guard_size.py)，仅保存DA_Guard的特效缩放和位置。2026-11-16后台临时PIE预览已确认全身覆盖和跟随移动；资产已通过UE后台脚本保存，并由新的UE进程重新加载验证：缩放(2.5,2.5,2.5)、偏移(0,0,-114)、P_Shield_01_01引用正确。本次仅保存尺寸，未重复编译或PIE；此前相同参数带渲染PIE已通过。
