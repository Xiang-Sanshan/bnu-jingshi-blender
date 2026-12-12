# Rebuild, rendering and tools

_For people editing the generator / [简体中文](Build.zh-CN.md) / [Use the models](Use.en.md)_

---

## Production environment

| Stage | Setup used | Reproduction notes |
| --- | --- | --- |
| Research and code | OpenAI Codex coordinated integration, camera work, grading and checks. Three subagents handled monument and gate, buildings, and vegetation with street props | The supplied scripts run without an AI account or model call |
| Modeling | Windows x64, Steam Blender 5.3.1 build 6dba84d904e6, bundled Python 3.13.13 and NumPy 2.3.4, bpy, bmesh, mathutils and Cycles | Match the version where possible. Use Blender’s Python for scene scripts |
| GPU | RTX 4070 Laptop GPU, 8 GB class, OptiX | Reference hardware. Other devices can use CPU or an available backend. Test one frame first |
| Look | 36 mm sensor width, AgX, Medium High Contrast, exposure −0.28, sun elevation 47.82°, 8K sky and two fixed fills | The sky is packed. Depth-based aerial perspective and animated shape keys for cloth and foliage |
| Film | 3840 × 2160, 24 fps, 1,440 frames, shutter 0.43 frame, OpenImageDenoise, 16-bit RGB PNG | The project defaults to 64 adaptive samples. The film used 12 to 16 fixed samples per shot |
| Post | External Python, FFmpeg, NumPy and Pillow. SciPy for scoring | FFmpeg needs libx264, AAC, curves and zscale. Reuse the supplied WAV files |
| Checks | Background Blender reopens and append tests, MP4 track inspection, full FFmpeg decode, browser review of the production viewer | See the [configuration file](../config/production.json) for documented versions and parameters |

The original workflow used the local Blender command line with the `blender-local` skill. No MCP server, paid plug-in or agent runtime is needed. Persistence and agent roles describe the production process. The repository includes project settings and the initial user request. It excludes account data, private configuration directories, system instructions, chat logs and software binaries. Unrecorded versions are identified separately.

## Rebuild from source

Start with a clean copy of the repository. Extract `BNU-Rebuild-v1.0.0.zip` into its root so that `assets/sky48.hdr`, `audio/Jingshi.wav` and `src/build.py` are siblings under the same project root. Keep the repository’s Credits.txt. The generator looks for local Chinese fonts, primarily simkai.ttf and simhei.ttf. On other systems adjust the font lookup in src/base.py and src/muduo.py to point to fonts you can use. The delivered models already have mesh lettering.

Run these PowerShell commands in the root after checking the code. Adjust the executable path for your installation. Work in a copy because output names are reused.

```powershell
$blender = 'C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
$bg = @('-b','--factory-startup','--disable-autoexec','--python-exit-code','1')
& $blender @bg --python src/build.py -- --master
& $blender @bg Jingshi.blend --python src/pack_audio.py
& $blender @bg BNU_Jingshi.blend --python src/audit.py
& $blender @bg BNU_Jingshi.blend --python src/proof.py -- Extra 25 8 265 556 1440
```

The initial Jingshi.blend is a silent intermediate. The packing step adds sound and notes to BNU_Jingshi.blend. Read the audit in `review/scene.json` and view tests in `review/Extra/`. A fresh rebuild reproduced the audit’s scene counts, camera samples and packed media inventory. Fonts, drivers and software versions may affect the image.

## Export the plan and reusable assets

```powershell
& $blender @bg BNU_Jingshi.blend --python tools/export_layout.py
python -B tools/draw_plan.py --png
& $blender @bg BNU_Jingshi.blend --python tools/export_assets.py -- dist
& $blender @bg --python tools/check_assets.py -- dist
```

`export_layout.py` reads the actual scene. Add `-- --data-only` to skip both overhead renders. Omit `--png` for SVG only. PNG export uses `resvg-py==0.5.0` and fonts with Chinese glyphs. Use an empty dist directory for asset export. The master project remains unchanged. The checks target the released collection and mesh counts. Update them after intentional changes. Check saved browser paths, external dependencies and rights before redistributing a modified file.

## Render the film

Allow at least 60 GB of free space and put FFmpeg on PATH. If using the scene archive, place BNU_Jingshi.blend in the repository root and extract the audio directory from the rebuild inputs to encode the MP4. Rendering the images alone does not need the separate WAV files.

```powershell
python -m pip install -r config/requirements.txt
& $blender @bg BNU_Jingshi.blend --python src/render.py -- 1 24
& $blender @bg BNU_Jingshi.blend --python src/render.py -- 1 1440
python -B src/encode.py
python -B src/verify_video.py
```

The first render tests one second. The next resumes all remaining frames. Use a fresh directory after any visual change to avoid stale frames. Encoding will refuse to replace an existing MP4. The tone curves, shot adjustments, H.264 settings and both 48 kHz tracks are in src/encode.py. On non-NVIDIA hardware select a compatible device in the scripts. For CPU use set `S.cycles.device='CPU'`, `S.cycles.denoising_use_gpu=False` and `S.render.compositor_device='CPU'` as needed. The 1,440 intermediate PNG files are excluded.

## Optional audio reconstruction

Only a new score requires SciPy and the raw sources below. The piano uses four note names across four octaves, 16 files in total. Start from C2.mp3 and substitute each case-sensitive filename. Run `python -B src/score.py` in a copy to create both WAV files.

- [Thimras / park_ambience_birds.wav](https://opengameart.org/content/park-ambiences) → `work/birds.wav`
- [Anya_Media / empty city park.wav](https://freesound.org/people/Anya_Media/sounds/529714/) → [MP3](https://cdn.freesound.org/previews/529/529714_2010973-hq.mp3) → `work/traffic.mp3`
- [Alexander Holm / Salamander Grand Piano](https://sfzinstruments.github.io/pianos/salamander/) → [Tone.js](https://tonejs.github.io/audio/salamander/C2.mp3) → `work/piano/{C,Ds,Fs,A}{2,3,4,5}.mp3`

[Credits and scope](../NOTICE.txt) · [Configuration](../config/production.json) · [Production notes](Process.en.md)
