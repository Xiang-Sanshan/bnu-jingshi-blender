# 重建、渲染和制作工具

_面向想修改生成脚本的人　/　[English](Build.en.md)　/　[直接用模型](Use.zh-CN.md)_

---

## 原始制作环境

| 环节 | 实际使用 | 复现时需要什么 |
| --- | --- | --- |
| 研究与编程 | OpenAI Codex 负责组装、相机、合成和质量检查。三个子代理分别处理木铎与南门、主楼、植物与配景 | 已有完整脚本，运行时不调用模型或账户 |
| 建模与渲染 | Windows x64 上的 Steam 版 Blender 5.3.1，构建 6dba84d904e6，内置 Python 3.13.13、NumPy 2.3.4，使用 bpy、bmesh、mathutils 和 Cycles | 优先同版本。生成脚本依赖 Blender 内置模块，不能用普通 Python 直接跑 |
| 显卡 | RTX 4070 Laptop GPU，8 GB 级，OptiX | 仅为参考机器。其他设备可在工程里选择 CPU 或其他受支持后端。重新渲染前先试单帧 |
| 画面 | 36 毫米传感器宽，AgX，Medium High Contrast，曝光 −0.28。太阳仰角 47.82°、8K HDR 天空与两处固定补光 | 天空等已打包。远景空气透视按距离混合，旗布和植物有形态键 |
| 成片 | 3840 × 2160，24 fps，1,440 帧，快门 0.43 帧，OpenImageDenoise，16 位 RGB PNG | 工程重拍默认 64 次自适应采样，成片各镜使用 12 至 16 次固定采样 |
| 后期 | 外部 Python、FFmpeg、NumPy、Pillow。SciPy 用于原始配乐合成 | FFmpeg 需支持 libx264、AAC、curves、zscale。内置 WAV 可直接复用 |
| 分发检查 | Blender 后台重开和追加，Python 读取 MP4 轨道，FFmpeg 完整解码，浏览器检查原审片页 | [配置清单](../config/production.json)记录了可核实的版本与参数 |

原制作使用 `blender-local` 工作流从本机命令行调用 Blender。没有把 MCP 服务或任何付费插件设为工程依赖。持续执行与子代理是制作方式。归档中只收录项目相关配置和用户提供的首条请求。没有附账户令牌、对话导出、系统提示、个人配置目录或第三方程序。未记录的历史版本在配置清单中单列。

## 从脚本重新生成

使用仓库的全新副本，在根目录解压 `BNU-Rebuild-v1.0.0.zip`，确保 `assets/sky48.hdr`、`audio/Jingshi.wav` 和 `src/build.py` 都能从当前目录找到。不要套多一层文件夹。保留原有 `Credits.txt`。源码版从本机读取楷体与黑体，优先 `simkai.ttf` 和 `simhei.ttf`，缺字时检查 `src/base.py` 和 `src/muduo.py` 的字体路径。使用有权使用的本地字体。独立模型的题字已转网格。

以下示例在 Windows PowerShell 的仓库根目录中运行，按实际安装位置调整首行。命令会写入同名输出，保留一份干净副本。先确认脚本来源再执行。

```powershell
$blender = 'C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
$bg = @('-b','--factory-startup','--disable-autoexec','--python-exit-code','1')
& $blender @bg --python src/build.py -- --master
& $blender @bg Jingshi.blend --python src/pack_audio.py
& $blender @bg BNU_Jingshi.blend --python src/audit.py
& $blender @bg BNU_Jingshi.blend --python src/proof.py -- Extra 25 8 265 556 1440
```

`Jingshi.blend` 是无声中间文件。第二行 Blender 命令将两条音轨和说明嵌入 `BNU_Jingshi.blend`。审查统计输出到 `review/scene.json`，试片位于 `review/Extra/`。本次在单独目录重建后，场景统计、镜头位置和打包资源清单与原记录一致。不同显卡、字体或软件版本可能影响细节。

## 导出布局与独立资产

```powershell
& $blender @bg BNU_Jingshi.blend --python tools/export_layout.py
python -B tools/draw_plan.py --png
& $blender @bg BNU_Jingshi.blend --python tools/export_assets.py -- dist
& $blender @bg --python tools/check_assets.py -- dist
```

`export_layout.py` 从实际场景导出位置和正交底图。只导数据可在命令末尾加 `-- --data-only`。画总图不加 `--png` 可仅导出 SVG。PNG 需要 `resvg-py==0.5.0` 及中文字体。资产导出器会写入空的 `dist/`，保留原工程。其检查按本版的模型和集合数量编写。若在此基础上改模，请同步检查预期数量。发布前再次核对文件浏览器历史路径、外部资源与授权。

## 复现影片

建议预留 60 GB 以上空间，提前把 FFmpeg 放到 PATH。若使用整景下载包，可将其中的 `BNU_Jingshi.blend` 放到源码根目录并直接执行下面的命令，同时从重建包取出 `audio/`。单独渲染不需要外部 WAV。

```powershell
python -m pip install -r config/requirements.txt
& $blender @bg BNU_Jingshi.blend --python src/render.py -- 1 24
& $blender @bg BNU_Jingshi.blend --python src/render.py -- 1 1440
python -B src/encode.py
python -B src/verify_video.py
```

第一条渲染命令先试一秒。第二条自动跳过合格的已渲染帧。若改了模型或参数，应换工作目录，避免混入旧帧。编码器遇到同名 MP4 会拒绝覆盖。成片的曲线、分镜暗部调整、H.264 与 48 kHz 双音轨配置写在 `src/encode.py`。若无 NVIDIA 显卡，应在渲染脚本中显式指定可用的设备，并按需设置 `S.cycles.device='CPU'`、`S.cycles.denoising_use_gpu=False`、`S.render.compositor_device='CPU'`。官方成片的原始 1,440 个 PNG 不在仓库内。

## 可选的声音重做

仅重新作曲时才需要 SciPy 与以下原始素材。钢琴文件按 4 个音名与 4 个八度组合，共 16 个。以 `C2.mp3` 为例替换文件名并保留大小写。准备好后在副本中运行 `python -B src/score.py`，将生成两份同名 WAV。

- [Thimras / park_ambience_birds.wav](https://opengameart.org/content/park-ambiences) → `work/birds.wav`
- [Anya_Media / empty city park.wav](https://freesound.org/people/Anya_Media/sounds/529714/) → [MP3](https://cdn.freesound.org/previews/529/529714_2010973-hq.mp3) → `work/traffic.mp3`
- [Alexander Holm / Salamander Grand Piano](https://sfzinstruments.github.io/pianos/salamander/) → [Tone.js](https://tonejs.github.io/audio/salamander/C2.mp3) → `work/piano/{C,Ds,Fs,A}{2,3,4,5}.mp3`

[素材与署名](../NOTICE.txt) · [详细生成配置](../config/production.json) · [拍摄与修改记录](Process.zh-CN.md)
