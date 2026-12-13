# A Lesson Remembered · Beijing Normal University, Haidian

[简体中文](README.md)　·　**v2.0.0**　·　Blender 5.3.1　·　Cycles　·　60 seconds at 4K, 24 fps

[**Download the assembled Blender scene**](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU-Campus-v2.0.0.zip)　·　[1080p preview](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU_Preview_1080p.mp4)　·　[All downloads](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/tag/v2.0.0)

![The camera rises over Jingshi Square, framing the Muduo and the Main Building](campus/preview/Film/11.jpg)

The film moves from the copper surface of the Muduo through the academy, a courtyard, the library and the running tracks before looking back across Beijing. This second edition extends [the original Jingshi Square scene](jingshi/README.en.md) into a continuous campus exterior. Twelve cameras share that space. Move off the original path to see the brackets behind the plaque, the stonework through the open emblem and the streets between the trees.

## Open the model

1. Extract **BNU-Campus-v2.0.0.zip** and open `BNU_Campus/BNU_Campus.blend`. Textures and five sound tracks are packed. You can work offline without add-ons, AI services or a separate asset download.
2. Try frame **66** for the Muduo, **198** for Jingshi Academy, **443** for the library and **1272** for the square and Main Building. Press **Numpad 0** to leave camera view. Start in Solid shading.
3. To use one collection in another file, choose **File → Append → BNU_Campus.blend → Collection** and select a collection such as `01 | Muduo`. Edit a copy.

| Copper relief | Academy plaque | Open library emblem |
| --- | --- | --- |
| ![The raised lettering rolls down into the copper sheet](campus/preview/Profiles51/02.jpg) | ![The angled plaque and its supports](campus/preview/Profiles51/06.jpg) | ![Wall joints seen through the metal rings](campus/preview/Profiles51/08.jpg) |

## Downloads and rebuild

| Download | Size | Contents |
| --- | ---: | --- |
| [Campus](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU-Campus-v2.0.0.zip) | 869 MB | Self-contained Blender scene, plans, cameras, animation and packed assets |
| [Layout](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU-Layout-v2.0.0.zip) | 8.5 MB | Two orthographic views, bilingual diagrams, road data and camera trajectories |
| [Production](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU-Production-v2.0.0.zip) | 1.01 GB | Code, rebuild inputs, five WAV files, captions, 1080p preview, 93 motion tests and offline viewers |
| [4K film](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU_Campus_4K.mp4) · [4K clean picture](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/download/v2.0.0/BNU_Campus_Clean_4K.mp4) | 540 / 487 MB | Both carry Mandarin and music/effects tracks. Pair the clean picture with [Chinese](campus/captions/Wind.zh-Hans.srt) or [English](campus/captions/Wind.en.srt) subtitles. |

GitHub's automatic **Source code** archives contain only the repository. Choose Campus for Blender or Production for the build files. Extract Production and open `Index.html` to follow camera positions and compare the narration takes. Open `Review.html` to step through tests side by side. For all offline links, merge the two `BNU_Campus` folders and place both 4K files next to `Index.html` with their original names. Check files against [SHA-256](campus/SHA256SUMS.txt).

## Scene and production

[![North-up orthographic view of the Haidian campus](campus/preview/Plan_Campus.jpg)](campus/review/Site.en.svg)

- [Campus diagram](campus/review/Site.en.svg) · [Jingshi Square detail](campus/preview/Plan_Jingshi.jpg) · [1,440 camera samples](campus/review/cameras.csv) · [Shot list](campus/review/shots.json)
- [Initial prompt in English](campus/prompts/Initial.en.txt) · [Chinese original](campus/prompts/Initial.zh-CN.txt) · [Campus brief](campus/prompts/Campus.txt) · [Software and rebuild guide](campus/Rebuild.txt) · [Source](campus/src)
- [Iteration log](campus/Iterations.txt) · [Review criteria](campus/review/Acceptance.txt) · [Blender audit](campus/review/scene.json) · [Video checks](campus/review/editions.json)

The scene uses metres. The origin is at the centre of the circular paving in Jingshi Square, with X east, Y north and Z up. Detail is concentrated on the main exteriors. Interiors and the distant city are simplified. Dimensions, locations and concealed fittings are estimates based on public references. Do not use this study for surveying, navigation or construction. The film uses synthetic narration and the reviews include AI assessments. This is an independent project with no university endorsement.

## Reuse and credits

Original contributions that the publisher can license in the models, animation, documentation and prompts use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Code uses [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt). Credit the [project and repository](SOURCE.txt), link the licence and describe your changes. See [licensing](LICENSE.txt) and [credits](campus/Credits.txt) for the scope of the grant and separate rights in film, music, narration, insignia, sculpture, inscriptions and third-party material.

The [v1.0.0 release](https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/tag/v1.0.0) retains the original standalone monument, building and outdoor asset packs. The original project lives in [jingshi/](jingshi/), the campus project in [campus/](campus/).
