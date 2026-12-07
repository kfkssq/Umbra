# Sparrow 持弓移动正式接入（2026-12-03）

用户明确要求直接接入，接受继续保留此前快速重启异常作为已知问题。本轮正式接入当前持弓候选，不接收弓、披风或新技能表现。

## 正式配置

- `/Game/Characters/Rogue/BP_Sparrow` 的 Mesh.AnimClass 改为 `/Game/Characters/Rogue/ABP_SparrowGroundOfficial`。
- 新 ABP 由已实录的 Review/ABP_SparrowStopExit 通过 UE 复制，EventGraph 逐字比对一致。保留官方节点，仅四个示例事件入口断开；持弓 Jog 素材及上一阶段已测试的起停出口设置沿用。
- BP_Sparrow.CharacterMovement.UseSeparateBrakingFriction=true；原 BrakingFriction=0，减速度 2000、最高速度 500、加速度 4096、GroundFriction=100 等不变。
- 新角色属性 `AUmbraPlayerCharacter::bUsePredictiveAutoMoveBraking` 默认 false，仅 BP_Sparrow 设置 true。控制器读取当前 Pawn 的该标志或既有控制器测试开关，角色切换后按实际 Pawn 决定；未修改共享控制器 BP 默认值。Greystone 默认不启用，资产未改。

配置顺序：原生角色默认 false → 角色 BP 配置；控制器原有显式测试开关可额外启用。到点预测仍只覆盖地面点击最后一段、独立零制动摩擦且没有交互/拾取/攻击目标的情形，不改变强制战斗停止。

## 入口

打开 `/Game/Characters/Rogue/Maps/L_SparrowPrototype` 后正常 Play，即使用正式接入的 BP_Sparrow，无需运行候选脚本或手动替换 AnimClass。其他使用相同 BP_Sparrow 的入口也读取这三个已保存配置。

## 变更边界与证据

保留 Rogue Sparrow 兜帽网格，未改静态头像、Portrait/FullBody Studio、动画源资产、技能定义、伤害或音频路由。`Saved/SparrowGroundIntegration/application.json` 保存接入前后三个字段；`baseline.json` 用于检查 Greystone 和共享控制器资产；`formal_graph.txt` 为正式图导出。新增反射配置在 Umbra 编辑器关闭状态下完整构建，见 build.log。

启动前发现另一个 Stage.uproject 的独立资源整理进程，没有操作或关闭它；当时没有 Umbra 编辑器。资产接入命令会话在退出阶段报告 Invalid socket handle、退出码 1，但保存脚本完成；因此必须用全新会话验证保存结果，而不能仅凭该进程退出码宣称通过。

`smoke.py` 从磁盘重新载入正式 BP，断言真实动画类、角色制动开关和移动组件配置，不在实例上替换这三项。测试会临时调整观察摄像机及帧率上限，不保存地图或摄像机参数。正常点击、长按松开、反向和重启后，再沿现有 GAS 普攻入口尝试一次普攻；不取消冷却，不修改目标护盾/闪避/血量。nosound，未试听。

## 已知问题

新会话 PIE 已确认正式 AnimClass、角色预测=true、共享控制器覆盖=false，独立制动=true。移动路线实际运行并保存连续帧。普攻成功启动 AM_BasicBowOfficial 并生成箭矢，smoke.log 记录箭矢碰撞所选敌人；目标 Health 仍为 1000，未记录目标护盾/闪避明细，因此不确认伤害结算通过，也不能认定该现象由本次动画接入引起。未改伤害逻辑。Greystone 角色 BP、ABP 和共享控制器 BP 哈希均与接入前一致。

此前一次约 .08 秒墙钟间隔的快速重启异常未完全查清。角色初始出生、一般移动通过不等于所有极短输入间隔通过。高速移速增益、严重卡顿、墙边/坡面及完整技能连射/穿透验收仍未完成。当前正式是持弓移动阶段，不是用户最终要求的收弓完整动作流程。

## 回退

在没有未保存工作的专用匹配版本 UE 会话运行 `Saved/SparrowGroundIntegration/rollback.py`，只恢复 application.json 中原动画引用、独立制动开关和角色预测开关。脚本校验当前值以免覆盖后续人工修改，不删除新 ABP，不还原整个项目。新 C++ 角色标志默认 false，回退 BP 后不会为 Sparrow 自动启用预测；无需删除其他已有代码。回退脚本仅静态检查，未执行。
