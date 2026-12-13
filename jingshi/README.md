# 木铎金声 · 京师广场

**多智能体协作的北京师范大学海淀校园三维重建** · Blender 5.3.1 · [English](README.en.md)

[**下载完整场景**](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Jingshi-v1.0.0.zip)　·　[木铎单体](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Muduo-v1.0.0.zip)　·　[场景排布](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Layout-v1.0.0.zip)　·　[原始提示词](prompts/Initial.zh-CN.txt)

---

![木铎、前主楼与后主楼同框的成片截帧](preview/cover.jpg)

## 下载模型

解压完整场景，用 Blender 打开 `BNU_Jingshi.blend`。跳到第 **556** 帧看木铎与主楼，第 **1440** 帧看广场全景。贴图与声音已内嵌。只用一件模型时，下载对应的独立包，通过「文件 → 追加 → Collection」导入。GitHub 自动生成的 Source code 包只含仓库文件。

[全部发行附件](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/tag/v1.0.0) · [SHA-256 校验清单](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/SHA256SUMS.txt) · [使用指南](docs/Use.zh-CN.md)

| 发行附件 | 内容 |
| --- | --- |
| [BNU-Jingshi-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Jingshi-v1.0.0.zip) | 完整工程。木铎、主楼、京师广场、绿地、邻楼、天空、灯光、两条声音、九台相机和总图 |
| [BNU-Muduo-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Muduo-v1.0.0.zip) | 木铎独立包。已居中，正面向东 |
| [BNU-MainHall-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-MainHall-v1.0.0.zip) | 前后主楼、网架、入口和两翼 |
| [BNU-Outdoor-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Outdoor-v1.0.0.zip) | 22 个可追加的植物、自行车和远景行人集合 |
| [BNU-Layout-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Layout-v1.0.0.zip) | 中英文总平面图、整个布景俯视图、对象坐标、矩阵和相机轨迹。查看不需要 Blender |
| [BNU-Rebuild-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Rebuild-v1.0.0.zip) | 从代码重建才需要的四份外部材质与天空输入、两份 WAV |

| 木铎 | 主楼 | 室外配景 |
| --- | --- | --- |
| ![木铎](preview/BNU_Muduo.jpg) | ![主楼](preview/BNU_MainHall.jpg) | ![室外配景](preview/BNU_Outdoor.jpg) |

## 场景排布

![从 Blender 直接渲染的正交总图、14 个定位点和 9 条镜头路径](layout/Plan.zh-CN.png)

[原尺寸总图](layout/Plan.zh-CN.png) · [布景全貌](layout/Set.jpg) · [14 个定位点](layout/anchors.csv) · [场景对象](layout/objects.csv) · [相机逐帧坐标](layout/cameras.csv)

原点在圆形地雕中心，X 向东，Y 向北，单位为米。模型依照校园图与公开影像推估。外景包括木铎正反面、前庭和檐下结构。碑面小字、植物位置与周边建筑存在近似，远处街区仅作配景。本项目为独立研究，与校方没有隶属或背书关系。

## 从一条提示词到九个镜头

项目从一条中文提示词开始。三个 AI 子代理分别搭建木铎与南门、主楼、植物与配景。OpenAI Codex 把这些模型放进同一个以米为单位的场景，安排摄影机、合成画面并组织复核。十轮试片记录了如何发现镜头穿树、背铭过暗和檐口切边等问题。

60 秒的 4K 漫游使用九台相机。你可以自由换机位，也可以从脚本重新生成场景。打开工程和执行重建脚本都无需 AI 账户。

- [中文首条提示词原文](prompts/Initial.zh-CN.txt) · [英文翻译](prompts/Initial.en.txt)
- [资产追加与复位](docs/Use.zh-CN.md) · [工具版本、参数与重建命令](docs/Build.zh-CN.md) · [配置 JSON](config/production.json)
- [十轮修改与试片对照](docs/Process.zh-CN.md) · [Blender 脚本](src/) · [资产导出工具](tools/)

## 许可与署名

本项目可授权的原创模型和文档使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，允许署名后改编和商用。代码单独采用 [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt)。署名请写《木铎金声 · 京师广场》项目，附来源仓库网址和许可链接，并说明修改。

原雕塑、题字、学校标识、国旗及音乐素材有各自的权利或使用边界。含钢琴的音轨请保留 Alexander Holm 的采样署名。使用前请阅读[许可范围](LICENSE.txt)和[第三方说明](NOTICE.txt)。

[项目来源 / Project source](https://github.com/Xiang-Sanshan/bnu-jingshi-blender)
