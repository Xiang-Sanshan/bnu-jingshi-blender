# From reference study to release

_Muduo · Jingshi Square / [简体中文](Process.zh-CN.md) / [Home](../README.en.md)_

---

## Evidence and estimates

The [campus map](https://www.bnu.edu.cn/map/), [campus overview](https://lils.bnu.edu.cn/images/dt.png) and [south gate view](https://gjzw.bnu.edu.cn/images/2026-01/b3cfc69df8734f8eb9e1b9dfb7a55ef6.png) place Muduo on the west side of the square, facing east toward the circular inlay. Photos informed the geometry and layout. Buildings, actors, bicycles and trees are 3D objects. Environment lighting uses an HDR sky, with a distance pass for atmospheric perspective.

[The alumni landscape guide](https://xyh.bnu.edu.cn/docs/2022-03/950f113ea8204ff0bbe913ee2503b40b.pdf#page=14) and [the inscription catalogue](https://kqh.me/column1/21/) report 11 m and 12 m respectively. The model measures about 12 m from ground to finial. Some small characters are approximate. The 23 above-ground storeys and 97.8 m height of the rear tower follow the [municipal construction report](https://zjw.beijing.gov.cn/bjjs/gcjs/kjzc/gzxx/319879/index.shtml). The 102 m front canopy width is an image estimate. The set covers exteriors and spaces visible from outside. Most rooms and the basement are absent. Remote blocks are illustrative. Coordinates are local and unregistered.

## Iterations

| Round | Findings and revisions |
| --- | --- |
| R00 | Use Yingdong and Jingshi Hotel as orientation checks and establish the local metre grid |
| R01 | Combine bronze bands, arch, plinth, buildings and glazed roof. Flag an entrance gap and strong patina |
| R02 | Add reverse-angle buildings, window reveals and curtains. Find a camera inside a floor slab |
| R03 | Move the camera outside. Add the flag platform, lamps, bicycles, name screen and wind deformation |
| R04 | Three specialist reviews check the start, midpoint and end of each shot. Find branches crossing the lens, a dark inscription and cropped eaves |
| R05 | Change tree positions and paths, tune focal lengths, soften the flag highlights, offset folds in time and add walkers |
| R06 | Add fixed fill lights near the bronze and portico. Adjust the entrance glass and headroom |
| R07 | Isolate window noise with the compositor off. Tune the alpha threshold and mist weight, then add roof detail |
| R08 | Check the first 1,098 frames. Lift shadows selectively in shots 5 and 8. Repetition remains visible in some foliage and background pedestrians |
| R09 | Export native 4K at 24 fps. Decode all 1,440 frames. The eight largest differences coincide with the planned cuts. Each audio mix decodes to 60 seconds |

## Matching frame numbers

| Check | Earlier pass | Revised pass |
| --- | --- | --- |
| Frame 360, branches | ![Earlier](../preview/trees-r04.jpg) | ![Revised](../preview/trees-r05.jpg) |
| Frame 745, inscription | ![Earlier](../preview/inscription-r04.jpg) | ![Revised](../preview/inscription-r06.jpg) |
| Frame 877, flag | ![Earlier](../preview/flag-r04.jpg) | ![Revised](../preview/flag-r05.jpg) |

## Verification

- [Scene and cameras](../review/scene.json) · [Film decode](../review/video.json) · [Append tests](../review/assets.json)
- Original specialist notes in Chinese cover [the monument and gate](../src/muduo_notes.txt), [architecture](../src/hall_notes.txt) and [landscape and props](../src/trees_notes.txt).
- Principal rendering took about 3 hours 25 minutes. See the [build guide](Build.en.md) for settings. Standalone collections have separate studio previews. The full scene preserves the production lighting and nine shots.
