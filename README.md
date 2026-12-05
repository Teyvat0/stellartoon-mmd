# StellarToon MMD

> **一句话介绍**：在 Goo Engine 里，按《崩坏：星穹铁道》的游戏材质 JSON 和贴图，一键给导入好的 MMD 模型换上 StellarToon 卡通渲染、描边和头部/主光绑定。

![StellarToon MMD 效果封面](docs/images/banner.jpg)

| 阿格莱雅 | 飞霄 | 黄泉 |
|:---:|:---:|:---:|
| ![阿格莱雅](docs/images/aglaea_hd.jpg) | ![飞霄](docs/images/feixiao_hd.jpg) | ![黄泉](docs/images/acheron_hd.jpg) |

*以上是插件直接出图的效果，无需手工一个个去连上百个材质节点。*

> [!IMPORTANT]
> **版权与免责声明**：本插件已按 **GPL-3.0** 协议随包附带修复版 `StellarToon-MMD-fix.blend`（衍生自 [festivities/Blender-StellarToon](https://github.com/festivities/Blender-StellarToon)，详情见 `stellartoon_mmd/assets/NOTICE-StellarToon.txt`），安装即可直接套用。
> **本插件不包含任何角色 PMX 模型、游戏内材质 JSON、贴图或通用 FaceMap，也不提供游戏资源获取地址。使用前必须自行准备合法获得的对应角色游戏内 JSON 与贴图；《崩坏：星穹铁道》及相关美术资源版权归 miHoYo / HoYoverse 所有。**

---

## 一、使用前准备清单（缺一不可）

1. **Goo Engine（推荐 4.4 或 3.6）**
   StellarToon 依赖 Goo Engine 独有的渲染节点，普通官方 Blender 渲染脸部会发黑或出不来效果。下载：[dillongoostudios/goo-engine](https://github.com/dillongoostudios/goo-engine)。
2. **MMD Tools 插件**
   用于在 Blender 中导入 `.pmx` 模型，以及在应用前按材质拆分网格。下载与安装：[MMD-Blender/blender_mmd_tools](https://github.com/MMD-Blender/blender_mmd_tools)。
3. **StellarToon 模板工程（已随插件附带）**
   插件包内置了修复版 `StellarToon-MMD-fix.blend`（含 `StellarToon - Base / Hair / Face / Weapon` 材质、对应 `Outlines` 材质及 `Light Vectors` / `StellarToon - Outlines GN` 节点组），安装后开箱即用。该模板基于 GPL-3.0 协议二次分发，原版仓库：[festivities/Blender-StellarToon](https://github.com/festivities/Blender-StellarToon)（如需更换其它模板，可在插件偏好设置手动指定路径覆盖）。
4. **《崩坏：星穹铁道》游戏内材质 JSON 与贴图目录（必需，请自行获取）**
   插件不提供也不附带游戏数据（不提供提取工具或下载站点地址），使用前**必须自行获取并准备好**对应角色的游戏内资产，包含：
   - 角色资源目录：至少包含 `Materials/`（Unity 材质 JSON）与 `Textures/`（对应贴图文件）；
   - 通用面部阴影贴图目录（可选）：存放 `W_170_Lady_FaceMap_00.png`、`M_180_Male_FaceMap_00.png` 等通用面部 SDF 贴图。

---

## 二、3 分钟上手步骤

### 第 1 步：安装并检查设置
1. 从 [Releases](https://github.com/Teyvat0/stellartoon-mmd/releases) 下载 `stellartoon_mmd-0.1.2.zip`（**不要解压**）。
2. 在 Goo Engine 打开 **编辑 → 偏好设置 → 插件 → 从磁盘安装…**（4.2+ 在右上角下拉菜单里），选中 ZIP 安装并勾选启用 **StellarToon MMD**。
3. 展开插件偏好设置确认：
   - **自定义模板 .blend（可选）**：保持留空即可自动使用内置的 `StellarToon-MMD-fix.blend`（下方显示 **`模板可用（内置 StellarToon-MMD-fix.blend）`**）；也可手动选别的模板覆盖。
   - **面部阴影贴图目录**：填入存放你自备的通用 FaceMap 的文件夹（可选）。

### 第 2 步：导入模型并匹配材质
1. 用 **文件 → 导入 → MikuMikuDance Model (.pmx)** 导入角色模型（比例通常保持默认 `0.08`）。
2. 在 3D 视图按 **`N`** 键打开右侧栏，切到 **`StellarToon`** 标签页，选中模型的骨架或任意身体网格。
3. 在 **`角色资源目录`** 中选中该角色包含 `Materials` 与 `Textures` 的文件夹（插件会自动识别并更新 **`角色名`**）。
4. 点击 **`读取并自动匹配`**：
   - 插件会自动比对贴图并列出模型的所有材质；
   - 已配好的模型支持**二次重新读取**，会自动保留你上次选好的绑定和描边开关；
   - 没自动配对上的高亮槽，可以用中间下拉框手动改选或留空（留空会保留 MMD 原材质）。

### 第 3 步：一键应用与调整打光
1. 点击大按钮 **`应用 StellarToon`**（若开启了 **按材质拆分**，会先按材质拆分成独立部件，然后自动替换为 StellarToon 材质、挂上头部坐标与描边）。
2. 如果面板顶部出现 **“渲染设置不对，脸会发黑”** 的红色提示，点击 **`修正渲染设置`** 一键切换为 Goo Engine 并开启屏幕空间反射与折射。
3. 切换右上角视图到 **渲染预览**，通过以下方式调光：
   - 点 **`选中主光方向`** 直接旋转 `Main Light Direction` 空物体来打光；
   - 或在下方 **`主光方向 → 跟随灯光`** 选一盏场景里的日光灯/物体点链接图标，角色打光就会实时跟着灯走。

![跟随灯光示意图](docs/images/light_follow.png)

> 需要撤回时点击底部的 **`还原 MMD 材质`**，会恢复原来的 MMD 材质并彻底清除生成的节点与材质数据（拆分后的物体本身会保持拆分状态）。

---

## 三、常用微调与多角色用法

### 1. 同场景放多个角色
- 选中第二个角色的骨架，将 **`角色资源目录`** 切到第二个角色的文件夹，**`角色名`** 会自动刷新。
- 点 **`读取并自动匹配`** → **`应用 StellarToon`** 即可。各角色拥有独立材质与集合，共同使用同一盏 `Main Light Direction` 主光。
- 单独还原其中一个角色时，不会误删另一个角色的材质或公共主光。

### 2. 面板参数速查

| 选项 | 默认 | 大白话说明 |
|---|---|---|
| **角色名** | 自动推断 | 区分多角色前缀；手改过后不会再被切目录覆盖。 |
| **指定面部阴影图** | 空 | 觉得脸部阴影形状不对时，可指定别的 FaceMap 文件覆盖。 |
| **描边 / 屏幕空间描边** | 开 / 关 | 屏幕空间描边让线条在远近镜头下保持大致相等的视觉粗细（需场景有相机）。 |
| **描边倍率** | `1.0` | 全局线条粗细倍数；改完后点 **`刷新描边`** 即可，无需整套重跑。 |
| **脸部描边倍率** | `1.0` | 只对纯脸部网格生效；想让脸部轮廓更明显可调到 `1.5 ~ 2.0`。 |
| **自发光** | 关 | 按 JSON `_EmissionIntensity` 开启身体/头发自发光（带透明裁切的材质会自动忽略以防过曝）。 |
| **调整场景色彩** | 开 | 切到 Standard 色彩管理、Goo Engine 并开微弱辉光；**关掉后绝不篡改你现有的渲染引擎**。 |
| **背面用 UV1** | 开 | 裙摆/衣领内侧在有 `UV1` 的网格上自动使用第二套 UV；某个部件缺少 `UV1` 时仅该部件自动退回 `UV0`。 |
| **按材质拆分** | 开 | 拆成单材质部件便于精调并避免脸部描边倍率误乘全身；未装 MMD Tools 时请关闭。 |

---

## 四、常见问题排错（FAQ）

1. **为什么角色的脸一团黑？**
   - 99% 是没用 **Goo Engine**（旧版 EEVEE）或者没开 **屏幕空间反射 + 折射**。点面板顶部的 **`修正渲染设置`** 即可解决（注意在 Goo 4.x 里叫 `Goo Engine`，不要选成 `EEVEE Next`）。
   ![打开与关闭屏幕空间反射对比](docs/images/ssr_compare.jpg)
2. **为什么全身发黑、没有阴影？**
   - 检查偏好设置里的模板状态是否为 **`模板可用`**；
   - 检查角色目录 `Textures/` 里是否缺少 Ramp 图或 LightMap（缺失时应用顶部会有警告提示）。
3. **为什么点“应用”提示“当前选中模型与列表模型不一致”？**
   - 你在场景里切换选中了另一个角色，但材质匹配表还停留在上一个角色身上。先点一次 **`读取并自动匹配`** 刷新列表即可，插件会拦截误操作防止串模。
4. **为什么裙摆内侧或者头发背面变黑、穿模？**
   - MMD 模型常有法线反转的 `+` 内层材质。插件会按原 MMD 材质保持背面剔除设置，一般无需手动改；如果某部位关闭按材质拆分后显示异常，可在材质属性的 **设置 → 背面剔除** 里手动勾选。
5. **模型导出来之前有“表情控制材质透明度/变色”，现在还有效吗？**
   - StellarToon 将 MMD 材质整个替换成了模板的卡通节点组，因此 **MMD 原生材质变形（Material Morph）不会再驱动颜色或透明度**（顶点变形 / 表情形态键完全正常）。如果你的重点需求是保留材质变形，请在未应用前保留备份文件。
6. **为什么有些零件没配到游戏材质（例如 `颜+`、`目影`）？**
   - MMD 模型里特有的透明眼影、高光面片在游戏原始资源里没有对应 JSON，留空保留 MMD 原材质是正常的。

---

## 五、版本历史、许可与开发说明

### v0.1.2（当前版本）
- 依据 GPL-3.0 协议合法随包附带修复版 `StellarToon-MMD-fix.blend`（源自 `festivities/Blender-StellarToon`）及 `NOTICE-StellarToon.txt`，安装后开箱即用；偏好设置仍支持手动选择自定义 `.blend` 覆盖；
- 在面板提示与文档中进一步明确：必须自行获取角色对应的游戏内材质 JSON 与贴图。

### v0.1.1 主要改进
- 修复二次修改选项重跑时「(双面) / (无描边)」材质变体未同步更新节点树的问题；
- 修复已应用模型二次点击「读取并自动匹配」时原本成果被当成已挂材质跳过的问题（现可完整反查并保留原绑定）；
- 引入 `stmmd_key` 自定义属性索引，彻底消除 Blender 63 字节命名截断导致的撞名和 `.001` 泄漏；
- 增强多角色同场景支持：目标对齐当前选中骨架、禁止用 A 角色表覆盖 B 角色、切换资源目录自动刷新角色名、还原单角色不拆毁共享主光及多轮清空孤儿嵌套节点组；
- 应用失败提前至按材质拆分前拦截、支持打包贴图（Packed Image）直接对比、宽松匹配按 Alpha 权重忽视透明底色且不再硬卡同像素尺寸、支持非 T-Pose 与 Unity 2021+ `m_Ints`、优化偏好设置缓存与扫描进度条；
- 新增 `blender_manifest.toml`，发布 ZIP 自动包含 `LICENSE`。

### 打包与单元测试
```bash
# 运行纯 Python 单元测试
python -B -m unittest discover -s tests -p "test_*.py" -v

# 构建安装 ZIP（输出到 dist/stellartoon_mmd-0.1.2.zip）
python -B tools/build_zip.py
```

### 许可证与致谢
- 本仓库代码以 **GPL-3.0-or-later** 协议开源，见 [LICENSE](LICENSE)。
- 着色器模板参考与致谢：[festivities/Blender-StellarToon](https://github.com/festivities/Blender-StellarToon)、[Character Setup Wizard](https://github.com/michael-gh1/Addons-And-Tools-For-Blender-miHoYo-Shaders)、[Goo Engine](https://github.com/dillongoostudios/goo-engine)、[blender_mmd_tools](https://github.com/MMD-Blender/blender_mmd_tools)、[HoyoToon](https://github.com/Hoyotoon/HoyoToon)。

### 开发方式
本项目的代码、测试与文档由 AI 编程代理（含 Antigravity / Gemini）协助完成，作者负责需求、方向与验收。
