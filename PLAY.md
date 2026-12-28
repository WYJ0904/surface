# Surface 1.0　｜　Littoral 4.0

面向本机 Minecraft Java 26.4.1。每档 217 个基础贴图名，各有一张色彩图、一张法线与高度图、一张反射属性图，共 651 张方块贴图。许多楼梯、台阶、墙、栅栏等共用这些表面。数量按贴图名计算，完整清单在 [textures.txt](textures.txt)。

## 安装

1. 打开要使用的 Minecraft 版本目录。本机 PCL 实例为 `%APPDATA%\.minecraft\versions\26.4.1-Fabric 0.20.1`。也可从游戏内的资源包和光影选择界面分别打开对应文件夹。
2. 将 [128× 主版](https://github.com/WYJ0904/surface/releases/download/v1.0-oss.1/Surface-1.0-128x.zip) 或 [64× 性能版](https://github.com/WYJ0904/surface/releases/download/v1.0-oss.1/Surface-1.0-64x.zip) 原样放入 `resourcepacks`。在资源包列表启用其中一个，移到其他覆盖方块的包上方。主打近看细节时选 128×，显存紧张时先试 64×。
3. 将 [Littoral 4.0 Surface 适配版](https://github.com/WYJ0904/surface/releases/download/v1.0-oss.1/Littoral-4.0-Surface.zip) 原样放入同一实例的 `shaderpacks`。进入视频设置的 Iris 光影列表，选中 `Littoral-4.0-Surface.zip` 并应用。可以同时保留原文件 `Littoral-4.0.zip`。
4. 在日光斜照的石墙和金属块前确认效果。用 Iris 切回原始光影，可以看到同一套高清色彩在原有光照模型下的样子。若看见低分辨率贴图，首先检查资源包顺序和实例目录。若只看到色彩变化，核对光影文件名，重新加载资源包后再应用光影。

**回退**　在 Iris 中重新选择原光影，再停用 Surface 资源包。测试使用独立实例，未给日常游戏自动安装，也没有改动个人存档和原光影 ZIP。

## 覆盖范围

- 自然地表包括草方块顶面、泥土侧面与染色覆盖层、砂砾、沙子、红沙、泥巴、石头、深板岩、花岗岩、安山岩、闪长岩、凝灰岩和苔藓等。
- 木材包含橡木、云杉、白桦、深色橡木、丛林木、金合欢、红树、樱花、苍白橡木、杨木等，区分树皮、去皮、端面与木板。另有下界菌柄、竹板和多种树叶。
- 建筑与矿物包含石砖与破损、苔石变种，红砖、深板岩瓦、石英、砂岩、16 色混凝土及粉末、铁金铜、氧化铜、宝石、原矿块和常用矿石。
- 特殊表面包含雪、细雪、冰、浮冰、蓝冰和普通玻璃。玻璃仍由 Littoral 计算相连边缘、透光与反射。水、天空和天气沿用光影实现。未覆盖方块继续使用下层资源。



## 技术说明

本机原始 Littoral 4.0 的 SHA-256 为 `82b326f0b97b8df4f51626f7eaf71a3c3465f1db8ef30daf1e299305d94f487e`。其地形片元从色彩的导数估算坡度，依赖方块编号指定反射。适配版在此基础上只修改 `shaders/lib/frag.glsl`，不需要另装材质加载模组。无有效贴图的方块继续使用原始逻辑。

| 文件 | RGBA 通道 |
| --- | --- |
| 基础图 | sRGB 颜色和覆盖率 |
| `_n.png` | 切线空间 X、向下为正的 Y、线性 AO、高度 |
| `_s.png` | 感知光滑度、F0 或金属编号、孔隙度或透射标记、255 关闭自发光 |

编码参考 [shaderLABS 的 labPBR 材质规范](https://shaderlabs.org/wiki/LabPBR_Material_Standard)，通过 `assets/minecraft/optifine/texture.properties` 声明 lab-pbr/1.3。粗糙度通过光滑度反算，铁、金、铜编号分别为 230、231、234。适配版把法线用于光照与倒影，把高度和孔隙度用于雨天积水，保留原光影的植物透光。没有实现视差遮蔽、几何位移或完整的可选 labPBR 功能。反射仍受 Littoral 的视野、体素与平面追踪限制。

[生成器源码](BUILD.md) 包含可重复运行的 Python 脚本、依赖版本、校验器和适配脚本。两档从同一套 256² 浮点表面独立生成，未读取其他材质包的图像。适配光影沿用本机 Littoral 4.0 代码和体积天气数据。资源格式锁定为实测的 104.0，其他游戏版本与光影未验收。
