# 技能6图标与玻璃反光移除（2026-12-02）

技能6 `DA_BattleFocus.Icon` 改为用户指定的 `/Game/Asset/Icons/flat_skills_icons_no_color/warrior/warrior_29`。同步 `WBP_SkillBar.SkillSlot_5.PreviewIcon`、`WBP_SkillTree.SkillNode_5_0Icon`、`SkillShortcut5Icon`；详情图标继续由 Definition.Icon 驱动。作者脚本为 `Scripts/configure_battle_focus_warrior29.py`。不使用生成的人物头像稿。

玻璃反光来自第三方 `W_Item_Slot.Button_0`，其 normal/hovered/pressed/disabled 画刷引用 `fg4_buttonGlass_Up/Over/Down`。项目 `UUmbraSkillSlotWidget::ResolvePresentationWidgets` 现在仅将这个装饰叠加控件设为 Hidden，保留其布局占位。既有 NativePreConstruct / NativeConstruct 路径分别覆盖 Designer 预览及运行时。因此直接在第三方控件里恢复 Visible 也会被项目 C++ 覆盖；如需恢复玻璃，修改上述覆盖点。

保留 `ContentBorder` 外框、`W_Item_Slot.item_icon` 的 M_icon 材质/学派染色、数量文字、键位框及冷却遮罩与边框状态绘制。所有使用该项目技能格的栏位均去除玻璃（包括药水、冲刺和预留空格）；背包等其他第三方模板使用者不受影响，未保存或修改原素材包。

验证：UE 5.8.2 `UmbraEditor Win64 Development` 构建成功（`Saved/SkillMatte/Build.log`）；UE 定向资产保存成功（`configure.json`）。PIE 脚本 `Scripts/smoke_skill_matte.py` 的5项检查通过：全部10格玻璃叠加层 Hidden，技能6在 HUD、技能树详情、主节点与快捷节点均读取 warrior_29。已目视核对 HUD 和技能树截图。报告与截图位于 `Saved/SkillMatte/`。未重复验证冷却动画、持续技能闪烁、多分辨率或打包。本次不修改技能数值和规则。
