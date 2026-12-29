# Campfire / 夜间篝火

<p align="center">
  <a href="README.md">English</a> |
  <a href="README.zh-CN.md">中文</a> |
  <a href="README.ja.md">日本語</a>
</p>

一个基于 Three.js 的自包含夜间篝火互动场景。  
项目主体集中在单个 `index.html` 文件中，Three.js 通过 CDN 加载，无需构建工具，也无需安装依赖。

---

## 项目简介

**Campfire** 是一个可直接在浏览器中运行的夜间篝火演示项目。它结合了粒子火焰、火星、烟雾、月光、雾气、天气控制和 Web Audio 程序化音效，营造出一个安静的夜间露营氛围。

适合用于学习和实验：

- Three.js 场景搭建
- 粒子火焰、火星与烟雾效果
- Web Audio 程序化音效
- 3D 空间声音与距离衰减
- 简单物理模拟
- 实时参数调节
- 多语言 UI 交互

---

## 主要功能

### 夜间篝火场景

场景包含火焰、木柴、火星、烟雾、月光、雾气、云量、细雨和夜间环境光，形成一个可交互的夜间露营环境。

自然环境全部为程序化建模：

- **针叶树**：云杉（多层下垂轮生枝、带尖梢的枝簇）与松树（高干 + 团簇状树冠），树干贯穿树冠、带板根与树皮贴图；中景另有实例化的背景林
- **远山**：一整圈脊状多重分形山脉，内缘与地面无缝衔接，山脚林带、岩壁、雪顶按海拔与坡度着色；朝月亮/湖面方向压低，留出赏月视野
- **地形**：梯度噪声 fBm 起伏，营地与湖区平整，向山脚渐起林地缓坡
- **海边**：海岸丘陵（两翼没入海中成岬角）、礁岛、羽状复叶棕榈

### 参数调节面板

右上角参数面板提供实时滑块，可调节：

- 火焰强度
- 热浮升力
- 火星生成率
- 烟雾量
- 风速
- 总音量
- 噼啪声频率
- 距离衰减
- 空气高频吸收
- 细雨
- 云量
- 月相
- 月光强度
- 雾浓度
- 画面曝光

所有参数都会即时生效。

### 加柴交互

点击底部的 **加柴** 按钮后，木柴会从镜头一侧飞入火堆。该过程包含：

- 抛物线运动
- 翻滚动画
- 火星迸发
- 烟尘上升
- 3D 定位闷响
- 燃料增长
- 火势增强
- 噼啪声短时间增多

燃料会随时间逐渐燃烧衰减，火势也会自然回落。

### 营火互动

项目提供四种可并行进行的营火互动：

- **烤棉花糖**：棉花糖伸入火焰，并逐渐焦糖化。
- **煮水**：水壶悬挂在火焰上方，加热后产生蒸汽。
- **点燃火把**：火把伸入火焰后被点燃，再次点击可熄灭。
- **投掷松果**：松果落入火堆，迸出火星并补充少量燃料。

### 三语界面

界面支持三种语言即时切换：

- 中文
- English
- 日本語

按钮、状态提示和进度反馈都会随语言切换更新。

### 程序化声音

所有声音均由 Web Audio API 实时合成，无需外部音频文件。

声音包括：

- 火焰低频轰鸣
- 木柴噼啪声
- 偶发爆裂声
- 加柴闷响
- 基于距离的声音衰减
- 空气吸收造成的远距离声音变暗

---

## 运行方式

由于项目使用 ES Module，建议通过本地 HTTP 服务打开。

```bash
python -m http.server 8341
```

然后在浏览器访问：

```text
http://localhost:8341
```

进入页面后，点击任意位置以开启声音。  
这是浏览器对 Web Audio 的限制：音频通常需要用户手势后才能播放。

---

## 操作方式

| 操作 | 说明 |
|---|---|
| 鼠标拖动 | 旋转视角 |
| 鼠标滚轮 | 缩放视角 |
| 点击页面 | 启动声音 |
| 点击“加柴” | 向火堆添加木柴 |
| 点击互动按钮 | 触发烤棉花糖、煮水、点火把或投掷松果 |
| 调节参数面板 | 实时改变火焰、声音、天气和环境效果 |

---

## 物理与视觉模拟

| 现象 | 实现方式 |
|---|---|
| 声音随距离衰减 | `PositionalAudio` 与 inverse 距离模型 |
| 双耳定位 | HRTF 空间音频 |
| 空气吸收高频 | 距离越远，高频越少 |
| 火光衰减 | 点光源平方反比衰减 |
| 火焰上升 | 热浮升力、空气阻力、湍流扰动和向轴心收束 |
| 焰体分层 | 焰底幽蓝、内焰白黄、外焰橙红半透明 |
| 火星轨迹 | 重力、空气阻力、热羽流升力 |
| 烟雾飘散 | 上升、扩散、受风偏移、逐渐消散 |
| 噼啪声 | 随机过程触发的短促爆裂音 |
| 燃烧轰鸣 | 低频噪声与火势强度联动 |

---

## 3D 资产管线（2.0）

营地里的现实物品正逐步从"Three.js 程序几何拼装"升级为 **Blender 制作的 `.glb` 正式资产**：

- 审计：[`docs/model-audit.md`](docs/model-audit.md) —— 每个物品的生成函数、几何、材质、动画/互动依赖与必须保留的锚点
- 视觉方向：[`docs/art-direction.md`](docs/art-direction.md) —— 安静、温暖、有人住过、略有风霜的写实夜营地；冷月光 + 暖篝火
- 管线规范：[`docs/asset-pipeline.md`](docs/asset-pipeline.md) —— 坐标标准、模型契约、PBR、性能预算、分阶段计划
- 运行时：`src/assets/AssetManager.js`（GLTFLoader 加载/缓存/实例化）+ `src/assets/ModelRegistry.js`（节点契约）
- 资产源：`tools/blender/*.py`（可复现的 Blender 构建脚本）→ `assets/source/*/*.blend` → `assets/models/*.glb`

| 阶段 | 模型 | 状态 |
|---|---|---|
| Stage 1 | 帐篷 Tent | ✔ `assets/models/tent.glb`（帆布织纹、接缝、张力褶皱、门帘、拉绳、帐内陈设；约 2.6 万三角形、1.3 MB） |
| Stage 2 | 背包、折叠椅 | ✔ `backpack.glb`（装满的软体包身、贴合包面的压缩带、扣具、弹力绳、防潮垫、缝线；约 1.5 万三角形、1.4 MB）· `chair.glb`（X 型折叠露营椅、下垂的座/背布、管套、杯托；约 6 千三角形、0.7 MB） |
| Stage 3 | 提灯 | ✔ `lantern.glb`（防风煤油灯：冲压油壶、两侧进气管、烟罩、黄铜燃烧器与灯芯旋钮、护丝内的玻璃灯罩、提梁；搪瓷漆掉漆露钢、烟熏；约 1.1 万三角形、0.7 MB） |
| Stage 4 | 水壶 + 支架 | ✔ `kettle.glb`（12 L 铸铁壶：圈足、铸造凸缘、卷口、壶盖与盖钮、渐细壶嘴、吊耳、带木握把的锻铁提梁；壶底烟熏、边缘磨亮、锈斑 · 锻铁四脚支架，带加固环，腿位于木柴之间；约 8.5 千三角形、0.7 MB） |
| Stage 5 | 火把、松果、木柴、斧头、劈柴桩、柴垛、搪瓷杯 ✔ | `torch.glb`（去皮弯木柄、浸油麻布火把头 + 螺旋布条 + 麻绳绑扎，余烬发光贴图；约 3.1 千三角形）· `pinecone.glb`（张开的松果，60 片带脊鳞片按黄金角排列，鳞尖风化；约 1.8 千三角形）· `firewood.glb`（3 段木柴：开裂树皮、锯面年轮、枝桠残桩，独立的炭化端带发光龟裂纹）· `chopping.glb`（带年轮、斧痕、裂纹的劈柴桩 + 锻铁手斧与弯曲山核桃木柄，斧刃吃进桩面静置；另含劈柴动画用的待劈原木与半瓣）· `woodpile.glb`（三层 9 块劈柴：树皮 / 劈面木纹 / 端面年轮）· `mug.glb`（掉瓷的白色搪瓷杯，藏青杯沿，焊接把手，杯里有咖啡） |

重新生成资产（需要 Blender 4.x，或 `pip install bpy`）：

```bash
blender --background --python tools/blender/build_tent.py      # 输出 assets/models/tent.glb 与 assets/source/tent/tent.blend
blender --background --python tools/blender/build_backpack.py  # backpack.glb + assets/source/backpack/backpack.blend
blender --background --python tools/blender/build_chair.py     # chair.glb + assets/source/chair/chair.blend
blender --background --python tools/blender/build_lantern.py   # lantern.glb + assets/source/lantern/lantern.blend
blender --background --python tools/blender/build_kettle.py    # kettle.glb (kettle + stand) + assets/source/kettle/kettle.blend
blender --background --python tools/blender/build_torch.py     # torch.glb
blender --background --python tools/blender/build_pinecone.py  # pinecone.glb
blender --background --python tools/blender/build_firewood.py  # firewood.glb (3 log variants)
blender --background --python tools/blender/build_chopping.py  # chopping.glb (stump + hatchet + log / half to split)
blender --background --python tools/blender/build_woodpile.py  # woodpile.glb
blender --background --python tools/blender/build_mug.py       # mug.glb
```

也可以直接打开 `assets/source/<名称>/<名称>.blend` 修改，再按 `docs/asset-pipeline.md` §6 的设置导出覆盖 `assets/models/<名称>.glb`。
正式资产加载失败（如文件缺失）时，页面自动回退到原来的程序化模型。

---

## 画质与加载

右上角设置中的**画质**默认为**自动**，旁边显示当前档位。持续掉帧时会降低渲染分辨率和阴影刷新频率，画面稳定后逐级恢复。也可以手动选择**流畅**、**均衡**或**高清**。

进入营地时先显示篝火、帐篷和道具。随后分批生成背景林、远山和礁岛，优先处理当前场景。石材等高清贴图在后台加载。月亮可见时才下载月面贴图。某个营地模型下载超时会启用对应的程序化模型。

### 自定义树木和远景

`assets/models/procedural/` 包含远山、海岸、云杉、松树和棕榈的 GLB 文件。在该目录的 `models.json` 中，将 `use` 下对应项改为 `true` 或指定文件名（例如 `"pine": "pine_v2.glb"`），通过 HTTP 刷新页面即可。请保留模型根节点在原点，摆放由场景控制。

---

## 项目结构

```text
Campfire/
├── index.html
├── README.md
├── README.zh-CN.md
├── README.ja.md
├── docs/                # 模型审计、视觉方向、资产管线规范
├── src/assets/          # AssetManager.js、ModelRegistry.js
├── tools/blender/       # Blender 资产构建脚本（bpy）
├── assets/
│   ├── textures/
│   ├── models/          # 正式 .glb 资产（全部营地道具 …）
│   │   └── procedural/  # 树木和远景的替换模型及配置
│   └── source/          # 资产源文件 .blend
├── scripts/
└── .claude/
```

---

## 说明

- 本项目定位为轻量级浏览器演示。
- 无需构建步骤。
- 音频需要用户点击页面后才会启动，这是浏览器自动播放策略导致的。
- 建议使用现代桌面浏览器获得最佳体验。

---

## 许可证

当前尚未指定许可证。  
如果计划公开分享或复用该项目，建议添加 MIT 等开源许可证。
