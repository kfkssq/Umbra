# 灰烬守夜：独立地牢演示

> 2026-12-02：本文自建地牢样本已按用户要求退役并清理，以下入口与验证结果仅为历史记录；请勿按旧脚本重建。来源素材包保留，清理清单见 [ProjectCleanup](ProjectCleanup.md)。

地图：`/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Demo`（Greystone）；`/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Rogue`（Sparrow）。打开其中一张，从默认 PlayerStart 启动 PIE。项目默认地图、默认角色和原灰盒不改变。

本轮执行证据与未验证项见 [夜间验收](NightAcceptance_2026-11-30.md)。目标15–25分钟尚未达成：脚本操作、包含支路的完整通关：Greystone实测318.152秒（5分18秒），Rogue实测248.826秒（4分9秒），这是较短的原型演示，不是15分钟已验收关卡。

## 路线与操作

左键移动/攻击，角色已有技能键保持；R 药水，Space 冲刺。靠近交互物250cm内按F。神龛、补给、宝箱与出口提示显示在屏幕左上方；死亡或完成后Backspace重新加载当前演示地图，开始全新一局（避开PIE的F8弹出快捷键）。没有跨局保存或检查点物品保留。

出生后按C打开现有角色菜单，在背包双击装备初始物品，再按C关闭菜单。当前实际资产给出36件StarterPreview物品而非旧文档的两件TestSword/TestMace；物品在背包中，不自动穿戴。通关验证中Greystone穿戴MainHandFire、OffHandFire、HeadFire、ChestFire、HandsFire、LegsFire；Rogue穿戴已有Rogue.StarterBow和四件初始防具。测试使用PlayerState的正常库存转移，没有额外发战斗装备或改属性。空装备直接冲进遭遇可能很快死亡。

入口神龛 → 墓道哨兵 → 中庭突袭 → 可选蓝色支路圣物室及奖励 → 礼拜堂两波增援 → 前厅补给 → 最终精英 → 石箱 → 东端出口。金色地面嵌条表示主路，蓝色表示可选支路。最终遭遇由现有Elite、Raider、Soldier组成，是临时终点，不是新Boss。

主路遭遇按顺序解锁，支路独立；没有物理封门，避免门碰撞造成软锁。跳过未清理区域不会解锁最终完成。敌人均由原 Blueprint/Definition/AI/GAS 产生；脚本不改生命、伤害、冷却、无敌或装备初始值。地图运行期间开启真实技能冷却，结束时恢复进入前的调试偏好。

## 交互与参数来源

`AUmbraDungeonDemo` 的原生默认值 → 地图 RunDirector 实例配置；`Scripts/configure_night_dungeon.py` 是一次性作者配方，重跑不会覆盖已制作地图。所有尺寸 cm，时间为游戏秒。

- Encounters：中心、触发半径1100、每波敌人类、波数、可选标记。每一未成功生成的槽位重试，不能把失败生成视为击败。全部存活敌人死亡/失效后才进入下一波。
- Interactions：位置、类型、所需遭遇序号、物品定义。有效距离默认250；服务端检查本地玩家、生命和距离，成功前预留使用状态防重入，失败撤回预留。
- 神龛：每局一次，默认60秒、+20 Armor，原生 Duration GE + SetByCaller，真实护甲仍经既有GAS链结算。死亡和 EndPlay 移除效果；重复按 F 不刷新。
- 补给：每处一次补充一瓶现有药水，满瓶时保留，不能无限使用。
- 奖励：每处生成一件现有TestSword定义的正式WorldItem，是原型奖励，不承诺随机优质装备。一次生成并保存GUID；生成失败重试同一实例，满背包时地面拾取链保留原实例，宝箱不重复生成。石箱盖仅在奖励生成成功后切换为打开姿态，非连续开盖动画；地图实例RewardLid与OpenedLidTransform是配置源，追加作者脚本为`Scripts/configure_night_chests.py`。地面奖励仍通过原有拾取操作进入背包。
- 出口：所有非可选遭遇清理后近距F才完成，记录实际游戏时间；Backspace重开清空本局进度、奖励与背包变化。

## 美术、导航与边界

通过UE的模板复制保留原灰盒，复用其有效导航brush和精确地面/110cm低墙碰撞；隐藏原地面，在独立地图中铺设HallowedDepths石地、低墙、雕柱、烛台、遗骸及书籍。原墙代理保留石材基座渲染，填补模块间隙；额外美术实例不增加碰撞，不修改供应商网格/材质。地面和墙的真实导航/鼠标射线仍由代理负责。高墙、屋顶动态淡出不在本轮范围。

来源为已经导入的 [HallowedDepths](HallowedDepthsImport.md)，未新增第三方下载。短墙和非均匀缩放属于演示折衷；不冒充最终建筑品质。角色镜头和 Rogue 人像工作室不修改。

目前仅针对单人 PIE：运行进度与 F 交互没有远程客户端协议。开发用屏幕提示不代表正式 UMG 任务界面；不能据此声称打包 Shipping 可用。

## 回退

退出 PIE并关闭编辑器后，按验收文档中的本轮文件清单逐项审阅。原灰盒和默认角色入口可直接继续使用。移除独立地图须通过 UE 内容浏览器；禁止直接改二进制。B/C 的 baseline 与 REVIEW 记录在 Saved/NightRun_2026-11-30；恢复共享文件前检查后续修改，不可整树 reset/clean。

