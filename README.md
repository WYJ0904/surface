# Surface 1.0

以数学函数生成可平铺的 Minecraft 材质和法线贴图。

A procedural texture generator for Minecraft, with a Littoral shader adapter.

[发行包](https://github.com/WYJ0904/surface/releases/tag/v1.0-oss.1) · [源码](https://github.com/WYJ0904/surface) · [官网](https://www.thewyj.uk)

## 安装

从 64×、128× 两个 ZIP 中选一个，原样放入 `resourcepacks` 并启用。配套的 `Littoral-4.0-Surface.zip` 放入 `shaderpacks`，通过 Iris 启用。详见[覆盖范围与安装](PLAY.md)。

## 构建与验证

见 [环境与构建](BUILD.md)。在虚拟环境安装 requirements.txt 后执行 `python generate.py build` 和 `python audit.py build`，把生成的 ZIP 放到测试实例 resourcepacks。适配脚本只接受匹配的 Littoral 4.0 输入。

使用 [Littoral 4.0 正式 ZIP](https://github.com/WYJ0904/littoral/releases/download/v4.0-oss.1/Littoral-4.0.zip) 重建适配光影。

## 许可与维护

Original software by WYJ0904 — [https://www.thewyj.uk](https://www.thewyj.uk)

原创软件采用 [AGPL-3.0-only](LICENSE)，保留 [NOTICE](NOTICE) 中的署名与来源声明。历史 MIT 授权仍然有效。详见[署名示例](ATTRIBUTION.md)、[素材许可](ASSETS.md)及[第三方致谢](THIRD_PARTY_NOTICES.md)。

[贡献指南](CONTRIBUTING.md) · [私下报告安全问题](SECURITY.md)
