# Using the assets

_Muduo · Jingshi Square / 1.0.0 / [简体中文](Use.zh-CN.md)_

---

## Open the set

Open `BNU_Jingshi.blend` in Blender 5.3.1. It preserves the monument, both main buildings, paving, landscaping, surrounding buildings, animated flag, props, daylight, audio and nine cameras in their original positions. Five images and two audio files are packed. Opening and editing require no network, scripts, plug-ins or AI services. The original request, translation and credit notices are available in the Blender Text Editor.

- Inspect frame 265 for the front of Muduo, 556 for the monument and hall, or 1440 for the closing wide shot.
- Press Numpad 0 to leave the camera, then Numpad 7 for a top view. The View menu also offers a top view. Use Solid mode on smaller GPUs.
- Nine timeline markers switch cameras. To shoot your own sequence, save a copy and remove its camera markers or bind another camera in a new range.
- The Video Sequencer holds two sound strips. The ambience-only strip is muted. The 3D scene renders the picture. Grading and audio muxing happen during encoding.

## Append a collection

Extract the archive first. Open your own project and choose **File → Append → the chosen .blend → Collection**. Select the desired collection. Its contents are local and editable after appending.

| Standalone file | Collection | Contents |
| --- | --- | --- |
| `BNU_Muduo.blend` | `01 \| Muduo` | 29 meshes including the bronze, plinth, inscriptions and railing |
| `BNU_MainHall.blend` | `02 \| Main Hall` | 284 meshes including both wings, entrance, glazed roof and rear tower |
| `BNU_Outdoor.blend` | Collections starting with `BNU •` | 17 plant collections, two bicycle groups and three background walkers |

You can also add the folder of extracted files as an Asset Library in Blender Preferences. Each of the 24 reusable collections has a preview. Skip the Studio and Display collections when appending. Walk cycles live on the prototypes. The actual routes across the square are part of the full scene.

## Restore the placement

One unit is one metre. X points east, Y north and Z up. The origin is the centre of the circular pavement inlay. The full scene is assembled. Use these offsets only for standalone editions, applied once to each collection instance or as a single translation of all selected objects. Preserve the offsets between individual meshes.

| Edition | X | Y | Z | Front |
| --- | ---: | ---: | ---: | --- |
| Muduo | −44.4 | 11.6 | 0.001 | +X |
| Main Hall | 0 | 128 | 0.004 | −Y |

Keep the supplied rotations and unit scale. The export includes the monument’s orientation. Applying the generator’s −90° turn again would rotate it twice.

## Read the plan and data

`Plan.en.png` covers 360 × 300 metres. Gold lines project camera paths onto the plan. `Campus.jpg` is the unmarked orthographic render. `Set.jpg` spans 1,140 metres square, including simplified skyline buildings. The surrounding blocks serve as set dressing. Do not use this study for surveying or navigation.

| File | Data |
| --- | --- |
| `anchors.csv` | 14 labelled points. Pivot rows are placement references. Plan markers and building centres are illustrative |
| `objects.csv` | 2,465 scene objects on frame 1. The origin and bounding-box centre may differ substantially on batched geometry. Instance bounds use the prototype meshes |
| `objects.json` | World matrices for the same objects, stored row by row with translation in the last column. Multiply by a column vector |
| `cameras.csv` | The active camera at each of 1,440 frames. Time starts at zero, frames at one. Quaternions are WXYZ. Heading increases clockwise from north. Positive pitch looks up |

The file contains 2,519 object data blocks, including 54 outside the direct scene tree. There are 2,012 collection instances. A single mesh may contain multiple lights, kerbs or architectural parts. The Blender project preserves the complete animation.

## Attribution

Original contributions use CC BY 4.0. Credit the project by name, link the source repository when supplied, link the license and indicate changes. Read LICENSE.txt and NOTICE.txt for the scope, including the underlying sculpture, inscriptions, university marks and piano samples.
