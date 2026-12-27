# Surface 1.0 · 生成器

此目录包含原创程序化材质生成器和 Littoral 4.0 单文件适配脚本。所有材质只由数学函数和手定颜色表生成。生成器无需读取游戏 JAR、第三方图片或原版贴图。

在此目录打开 PowerShell。实测环境为 Python 3.15 x64。安装依赖后按顺序执行以下命令。

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python generate.py build
.\.venv\Scripts\python audit.py build
.\.venv\Scripts\python bridge.py "路径\Littoral-4.0.zip" "build\Littoral-4.0-Surface.zip"
```

最后一条仅用于重建光影适配版，需要本机同一版本的原始 ZIP，脚本会核验 SHA-256，输出路径应与输入不同。只重建材质时跳过这一步。材质包写入 build，目录下同名产物会被替换。

## 表面构造

- `noise` 和 `cell` 在环形边界上采样。岩层和裂隙由多尺度噪声、扭曲的 Voronoi 距离场和矿物沉积叠加。矿脉有独立的晶面、反射与杂质掩膜。
- 木板的纤维会绕着树结转向，树皮另建纵向裂沟。叶片在循环边界上依次铺叠，草方块侧面保留群系染色用的独立覆盖层。
- 先计算 256² 浮点表面，再分别降采样至两种目标分辨率。法线从目标分辨率的环绕差分求得。金属像素按区域多数选择类别，避免直接混合金属编号和电介质反射值。
- 高度中的 1 个内部单位对应 1/128 格，编码按 1/4 格深度上限映射，保留至少 1 的 Alpha。粗糙度采用感知光滑度反向编码。
- `audit.py` 检查 ZIP、材质清单、RGBA 尺寸、法线范围、金属编号、矿脉比例和选定自然材质的边界差分。接缝统计只覆盖应连续的自然表面，砖缝、木板端部、玻璃包边等属于设计边界。

参考 [shaderLABS 材质规范](https://shaderlabs.org/wiki/LabPBR_Material_Standard)。适配器保留 Littoral 的光源、反射追踪、雨滴和玻璃路径。自定义处理仅写入输出光影中的 `shaders/lib/frag.glsl`。
