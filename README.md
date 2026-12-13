# 风过木铎 · 北京师范大学海淀校园

[English](README.en.md)　·　**v2.0.0**　·　Blender 5.3.1　·　Cycles　·　60 秒，4K，24 fps

[**下载已排好场景的 Blender 工程**](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU-Campus-v2.0.0.zip)　·　[观看 1080p 预览](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU_Preview_1080p.mp4)　·　[全部附件](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/tag/v2.0.0)

![摄影机从京师广场升起，木铎和主楼同框](campus/preview/Film/11.jpg)

从木铎的铜面出发，穿过学堂、院门、图书馆和操场，最后回望北京。第二版把[第一版的京师广场](jingshi/README.md)扩展为连续的校园外景。十二个机位共用一套三维空间。移动摄影机后，仍能从侧面看见匾额的托架、校徽后面的石墙和树冠之间的街道。

## 只想拿模型

1. 下载 **BNU-Campus-v2.0.0.zip**，解压后打开 `BNU_Campus/BNU_Campus.blend`。贴图和五条声音已打包。打开工程无需插件、AI 服务或单独的素材包。
2. 跳到第 **66** 帧看木铎，第 **198** 帧看京师学堂，第 **443** 帧看图书馆，第 **1272** 帧看广场与主楼。按小键盘 **0** 退出相机，建议先用实体模式浏览。
3. 只取单件时，在自己的工程中选择 **文件 → 追加 → BNU_Campus.blend → Collection**，例如 `01 | Muduo`。保留副本再编辑。

| 木铎字缘 | 京师学堂匾额 | 图书馆镂空校徽 |
| --- | --- | --- |
| ![紫铜篆字的弧肩与回落](campus/preview/Profiles51/02.jpg) | ![匾额侧面与托件](campus/preview/Profiles51/06.jpg) | ![透过金属环的石材墙缝](campus/preview/Profiles51/08.jpg) |

## 下载与复现

| 选择 | 大小 | 内容 |
| --- | ---: | --- |
| [校园模型](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU-Campus-v2.0.0.zip) | 869 MB | 可独立打开的场景，含总图、相机、动画与内嵌资源 |
| [总平面与轨迹](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU-Layout-v2.0.0.zip) | 8.5 MB | 两张正交图、双语分区图、道路与逐帧机位数据 |
| [制作资料](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU-Production-v2.0.0.zip) | 1.01 GB | 源码、重建输入、五条 WAV、字幕、1080p 预览、93 段试片及离线对比页 |
| [4K 正片](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU_Campus_4K.mp4) · [4K 无字版](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU_Campus_Clean_4K.mp4) | 540 / 487 MB | 两版都可切换普通话混音和音乐音效。无字版可配[中文字幕](campus/captions/Wind.zh-Hans.srt)或[英文字幕](campus/captions/Wind.en.srt) |

GitHub 的 **Source code** 自动归档仅含仓库内容。模型与制作资料可以分别下载。解压制作资料，打开 `Index.html` 查看随影片移动的相机、分段听辨旁白，打开 `Review.html` 逐帧比较试片。需要全套离线链接时，合并两个 ZIP 的 `BNU_Campus` 目录，将两份 4K 文件原名放在 `Index.html` 旁。可用 [SHA-256](campus/SHA256SUMS.txt) 校验下载。

## 场景与制作

[![北朝上的海淀校园正交渲染](campus/preview/Plan_Campus.jpg)](campus/review/Site.zh-Hans.svg)

- [分区图](campus/review/Site.zh-Hans.svg) · [京师广场及周边](campus/preview/Plan_Jingshi.jpg) · [1,440 帧相机坐标](campus/review/cameras.csv) · [镜头表](campus/review/shots.json)
- [最初的提示词](campus/prompts/Initial.zh-CN.txt) · [校园版创作要求](campus/prompts/Campus.txt) · [工具、软件配置与复现步骤](campus/Rebuild.txt) · [源码](campus/src)
- [迭代记录](campus/Iterations.txt) · [评审办法](campus/review/Acceptance.txt) · [工程重开检查](campus/review/scene.json) · [视频检查](campus/review/editions.json)

模型以米为单位，原点位于京师广场圆形铺地中心。X 向东，Y 向北，Z 向上。主景侧重外立面，远景和室内有简化。位置、尺寸、隐蔽接点来自公开资料与影像估算，不能用作测绘、导航或施工依据。片中使用合成旁白，评审含 AI 参与。此为个人三维创作，未经校方委托或背书。

## 使用与署名

可授权的原创模型、动画、文档与提示词采用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)，代码采用 [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt)。使用时保留[项目名和仓库链接](SOURCE.txt)、许可链接及改动说明。影片、配乐、合成声音、校徽、原雕塑、题字和第三方素材等的权利边界见[许可](LICENSE.txt)与[制作来源](campus/Credits.txt)。

[旧版 v1.0.0 发行页](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/tag/v1.0.0)仍有第一版的独立木铎、主楼和配景包。旧版源码保存在 [jingshi/](jingshi/)，校园版位于 [campus/](campus/)。
