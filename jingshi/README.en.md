# Muduo · Jingshi Square

**Reconstructing Beijing Normal University’s Haidian campus with a team of AI agents** · Blender 5.3.1 · [简体中文](README.md)

[**Download the complete scene**](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Jingshi-v1.0.0.zip) · [Monument only](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Muduo-v1.0.0.zip) · [Site layout](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Layout-v1.0.0.zip) · [Prompt in English](prompts/Initial.en.txt)

---

![A frame from the film showing the monument and both main buildings](preview/cover.jpg)

## Download the assets

Extract the complete scene and open `BNU_Jingshi.blend` in Blender. Go to frame **556** for the monument and main buildings, or **1440** for a wide view of the square. Images and audio are packed. For a single model, download its archive and use File → Append → Collection. GitHub’s automatic Source code archives contain only the repository files.

[All release assets](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/tag/v1.0.0) · [SHA-256 checksums](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/SHA256SUMS.txt) · [Getting started](docs/Use.en.md)

| Release file | Contents |
| --- | --- |
| [BNU-Jingshi-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Jingshi-v1.0.0.zip) | Full scene with the monument, buildings, plaza, planting, daylight, two audio mixes, nine cameras and plans |
| [BNU-Muduo-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Muduo-v1.0.0.zip) | Centred standalone monument facing east |
| [BNU-MainHall-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-MainHall-v1.0.0.zip) | Front and rear buildings, entrance, glazed roof and wings |
| [BNU-Outdoor-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Outdoor-v1.0.0.zip) | 22 reusable plant, bicycle and pedestrian collections |
| [BNU-Layout-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Layout-v1.0.0.zip) | Bilingual site plans, full set overview, object transforms and camera tracks. View without Blender |
| [BNU-Rebuild-v1.0.0.zip](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v1.0.0/BNU-Rebuild-v1.0.0.zip) | Four sky and texture inputs plus two WAV mixes for rebuilding from source |

| Monument | Main buildings | Outdoor assets |
| --- | --- | --- |
| ![Muduo](preview/BNU_Muduo.jpg) | ![Main Hall](preview/BNU_MainHall.jpg) | ![Plants and props](preview/BNU_Outdoor.jpg) |

## Scene layout

![Blender orthographic plan with 14 landmarks and nine projected camera paths](layout/Plan.en.png)

[Full-size plan](layout/Plan.en.png) · [Full set](layout/Set.jpg) · [Landmarks](layout/anchors.csv) · [Scene objects](layout/objects.csv) · [Camera track per frame](layout/cameras.csv)

The origin is the centre of the pavement inlay. X points east, Y north, in metres. Maps and photographs informed the reconstruction. The set includes both sides of the monument, the forecourt and the roof structure. Fine lettering, planting and surrounding buildings are approximate. Remote city blocks serve as background. This independent study has no official affiliation or endorsement.

## From one prompt to nine shots

The project began with a single prompt in Chinese. Three AI agents built the monument and south gate, the main buildings, and the planting and props. OpenAI Codex assembled their work in a single scene measured in metres, planned the shots, composited the renders and coordinated reviews. Ten passes document how the team spotted trees in camera paths, dark lettering on the back of the monument and clipped rooflines.

Nine cameras cover the 60-second 4K film. You can move the cameras or rebuild the scene from scripts. Both workflows run without an AI account.

- [Original user prompt in Chinese](prompts/Initial.zh-CN.txt) · [English translation](prompts/Initial.en.txt)
- [Append and place assets](docs/Use.en.md) · [Tools and rebuild commands](docs/Build.en.md) · [Machine-readable configuration](config/production.json)
- [Ten production passes and comparisons](docs/Process.en.md) · [Blender scripts](src/) · [Export utilities](tools/)

## License and credit

Licensable original modeling contributions and documentation use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adaptation and commercial reuse are allowed with attribution. Code uses [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt). Credit the Muduo · Jingshi Square project, link the source repository and license, and describe your changes.

The original sculpture, calligraphy, university marks, national flag and audio sources have separate rights or rules. Keep the Alexander Holm credit when using the piano mix. Read the [license scope](LICENSE.txt) and [third-party notices](NOTICE.txt) before use.

[项目来源 / Project source](https://github.com/Xiang-Sanshan/bnu-jingshi-blender)
