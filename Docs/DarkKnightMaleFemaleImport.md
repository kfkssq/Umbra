# Dark Knight - Male and Female 导入

> 2026-12-02：本地导入暂存/下载副本的当前保留状态以 [清理记录](ProjectCleanup.md) 和清单为准；下文原路径与“保留”描述为导入时的历史状态。正式素材目录保留。

日期：2026-11-27（北京时间）。本轮仅导入资源，不替换敌人或接入受击系统。

## 来源

- 作者：AhmedSagov；[官方商品页](https://www.fab.com/listings/d237534b-9ba7-4c48-8cd9-8a1fd1965119)。此前商品规格检查声明支持 UE5 Quinn；本机包的实际骨架以编辑器检查为准。
- 用户指定目录：`C:/baidunetdiskdownload/Dark Knight - Male and Female/`。
- 导入归档：`Dark_Knight.rar`，418993186字节，SHA-256 `B69883F9CDDDD9D75B6FDA04D1AE992B7D344408226644CFA8E17B260E48C967`。
- 同目录 FBX、OBJ、Unity 包未导入。原始归档保留；本机包未附购买凭据或许可证文本，不据文件名推定授权范围，使用许可以用户实际取得的授权为准。
- 目标：`Content/Asset/DarkKnightMaleFemale/Dark_Knight/`，保留内部男女角色及 Maps 目录。

## 导入流程

在 `Saved/ImportDarkKnightMF/Stage` 的 UE5.8.2 临时项目按原 `/Game/Dark_Knight` 路径解包；[导入脚本](../Scripts/import_dark_knight_mf.py) 的 stage 阶段使用 UE EditorAssetLibrary 迁移目录。重启并执行 `ResavePackages -fixupredirects -projectonly` 后，再以 migrate 阶段通过 AssetTools 迁入 Umbra。阶段选择保存在 `Saved/ImportDarkKnightMF/phase.json`；迁入阶段拒绝覆盖已有目标。

[验证脚本](../Scripts/verify_dark_knight_mf.py) 在 Umbra 中重新读盘加载资产，检查项目依赖、旧路径和重定向器，并读取每个骨骼网格的实际骨架/骨骼列表。日志和 JSON 报告位于 `Saved/ImportDarkKnightMF/`。

## 验证

- UE5.8.2 正式项目重新读盘验证通过：232个资产全部加载，缺失项目依赖0、旧路径0、重定向器0；`verify-final.log` 标记 `DARK_KNIGHT_MF_VERIFY_COMPLETE`，进程退出码0。仅保留项目既有的两个 Python damage_bonus 同名暴露警告。
- 内容：104个动画（男女各52）、14个骨骼网格、2个Skeleton、2个PhysicsAsset、5张地图、5个地图构建数据、58个纹理、14个材质、14个材质函数、10个材质实例、4个静态网格。232个二进制文件均匹配Git LFS；没有提交或推送。
- 两个完整模型 `SKM_DKF_Full`、`SKM_DKM_Full` 均89骨骼，分别绑定包内 `SK_DKF_Full`、`SK_DKM_Full`；含 spine_01..05 与 neck_01..02。不能据此宣称已经兼容整套 IK 受击系统，虚拟骨骼/Control Rig/槽位及加法姿势仍待专项验证。
- 男款 Armor、Helmet、Pants 三个材质实例存在16处原包旧纹理软路径，已由 [修复脚本](../Scripts/repair_dark_knight_mf_paths.py) 通过 AssetTools 指向包内唯一同名纹理。记录：`path-repairs.json`；修复后重新启动验证通过。
- 预览入口：`/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Maps/Preview`；男女子目录各有 `Maps/Demonstration`、`Maps/Preview`。
- 未执行敌人配置、动画重定向、受击系统集成、PIE、视觉/布料验证或 Cook/打包。无C++修改，未运行C++构建或完整自动化套件。

## 2026-11-30 原始归档完整性与换装范围核实

本轮只读核对，不重新导入、不改资产，也不换资源包。

- 原始 `C:/baidunetdiskdownload/Dark Knight - Male and Female/Dark_Knight.rar` 当前 SHA-256 为 `B69883F9CDDDD9D75B6FDA04D1AE992B7D344408226644CFA8E17B260E48C967`，与导入记录相同。
- 通过系统 tar 列出原始归档内容，按迁移后的相对路径与项目文件清单比较：归档232个 `.uasset/.umap`，项目232个，缺失0、多余0。这证明相对该本地归档未漏导文件；不以二进制哈希相同为要求，因为目录迁移与纹理软路径修复会改变资产内容。
- 原始UE归档中男女各五个Parts模型（Armor/Boots/Gauntlets/Helmet/Pants），各两种整体模型（Full/Full_With_Sword）；没有第二款独立头盔或其他甲胄套装文件。分件属性及骨架沿用前轮UE实际回读证据。
- 同目录 `dark_knight_fbx.zip` 清单中男女各有UE4/UE5版本，非动画模型为上述五分件、两整体及剑；`dark_knight_obj.zip` 为同一套五分件、整体和剑；`dark_knight.unitypackage` 的pathname清单也对应这些分件、整体、剑及展台。没有发现隐藏在其他格式中的第二款头盔/额外套装文件。本次只检查容器清单，没有导入或解析每个FBX内部几何。
- 2026-11-30读取[官方单品页](https://www.fab.com/listings/d237534b-9ba7-4c48-8cd9-8a1fd1965119)：声明分离模块化部件，并将Gothic/Fallen/Shadow等列为兼容的其他套装；该单品页同时链接独立[10 Modular Armor Sets Pack 1合集](https://www.fab.com/listings/a5cf0a63-2a91-46f2-acd5-6f52dc8fb7ed)。合集明确包含Dark/Gothic/Fallen/Shadow/Wicked的男女版本。因此“支持跨套装混搭”不能解读为“Dark Knight单品已经包含这些套装”。这不是换包或购买建议。
- 官方当前通用部件说明还列有head，但本地UE/FBX/OBJ/Unity文件清单没有独立Head文件；不能把本地归档与商店当前最新交付版本宣称完全一致，也不能由此判定漏导。未访问账户重新下载最新商品文件。
- 报告 `Saved/DarkKnightPackageAudit/audit.json`、原始清单 `rar-files.txt`；检查脚本 `audit.py`。已核实本地归档完整导入和多格式文件清单；没有新C++构建/PIE/战斗验证，也没有修改Content。
