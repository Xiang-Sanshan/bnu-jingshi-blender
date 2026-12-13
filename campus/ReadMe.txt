风过木铎   /   A LESSON REMEMBERED     v2.0.0
https://github.com/Xiang-Sanshan/bnu-jingshi-blender/releases/tag/v2.0.0

选择所需附件。各 ZIP 可独立解压，公共文件相同。
• Campus 含已排布的 BNU_Campus.blend，贴图和声音已打包。用 Blender 5.3.1 打开，按小键盘 0 切换视角。第 66 帧为木铎，第 443 帧为图书馆，第 1272 帧为广场与主楼。向其他工程追加物体时选择 文件 → 追加 → Collection。
• Layout 只看总图与数据用。打开 review/Plan_Campus.jpg 或 review/Site.zh-Hans.svg，北朝上。无需安装 Blender。其内容也收录在 Campus 和 Production。
• Production 含源码、重建输入、分轨、字幕和试片。解压后用浏览器打开 Index.html 或 Review.html。可以直接看 1080p 预览和试片。需要完整离线浏览时，合并两个包中的 BNU_Campus 文件夹，将单独下载的 BNU_Campus_4K.mp4 和 BNU_Campus_Clean_4K.mp4 原名放在 Index.html 旁边。
• 这是按公开资料估算的外景，部分内部结构、配景与人群为创作处理。制作记录和评审含 AI 参与。署名见 SOURCE.txt，使用范围见 LICENSE.txt 和 Credits.txt。

Pick the downloads you need. ZIPs extract independently and shared files are identical.
• Campus contains BNU_Campus.blend with packed textures and audio. Open in Blender 5.3.1. Use Numpad 0 to leave the camera view. Try frames 66, 443 and 1272 for the Muduo, library and square. To reuse a collection, choose File → Append → Collection.
• Layout contains maps and data. Open review/Plan_Campus.jpg or review/Site.en.svg, with north at the top. Both Campus and Production include this material.
• Production contains source code, build inputs, audio stems, captions and test footage. Extract it and open Index.html or Review.html for the included 1080p preview and comparison player. For all offline links, merge the two BNU_Campus directories and put both standalone 4K files beside Index.html under their original names.
• This exterior study uses public references and estimated dimensions. Interiors, setting and people involve artistic interpretation. AI assisted production and review. See SOURCE.txt, LICENSE.txt and Credits.txt for attribution, scope and credits.


风过木铎   /   A LESSON REMEMBERED
北京师范大学 · 海淀校本部   /   BEIJING NORMAL UNIVERSITY · HAIDIAN

01   观看
直接播放 BNU_Campus_4K.mp4。第一条音轨为中文混音，第二条为音乐与环境声。BNU_Campus_Clean_4K.mp4 保留同一剪辑的无字画面，方便配合 captions 中的中英文字幕使用。BNU_Preview_1080p.mp4 用于轻量预览。可在 Index.html 展开“逐句听辨 · 五段旁白”，对照连续原读、旁白分轨和全片混音，检查一句话内词与词的衔接。

02   空间与镜头
把本目录完整保留，在浏览器打开 Index.html。点缩略图可跳到对应镜头。切换“俯视”和“平面”可比较真实三维模型的垂直正投影与地块示意图。局部图覆盖京师广场及周边。地图朝北，X 向东，Y 向北，Z 向上，单位米。原点在京师广场圆形铺地中央。摄影机的投影位置和朝向随播放更新，俯拍时朝向取光轴的水平分量。近摄镜头移动很小，在总图上接近静止。

review/Plan_Campus.jpg 和 Plan_Jingshi.jpg 是两个正交机位的渲染。Site.zh-Hans.svg 与 Site.en.svg 标示地块。cameras.csv 保存逐帧相机变换、焦距和焦平面距离。districts.json 收录道路、一般建筑分翼和地标的预留范围。Street 目录保存独立补拍的道路视角。
 
03   工程
单独分享模型可直接使用 BNU_Campus.blend。工程内已嵌入 Credits.txt，转交时请一并保留来源说明与 LICENSES 目录。打开时用实体显示检查构图，按小键盘 0 退出摄影机，Home 或小键盘小数点定位场景或选中物体。选择大纲中的分区检查建筑、街道和树木。时间线标记负责在十二台摄影机之间切换。F12 生成当前帧，不含交付视频后加的片名、字幕、调色和淡入淡出。声音序列在视频序列编辑器内。启用独立音轨前先静音第 1 轨，避免声音叠加。 
大型工程含高密度植被、动画和多组建筑实例。初次打开及首次渲染需要加载数据，建议保存副本后再编辑。渲染设置可切换到本机支持的 Cycles 设备。

04   范围
这是个人创作的校园三维短片，人物、光线、季节、空间细节和环境声经过艺术设计。旁白为合成语音。主景具有较高外立面细节，其他区域采用代表性构造，校外围主要提供城市纵深。室内主要限于镜头可见的门厅、窗后空间等。尺寸、楼位和道路依据公开资料估计，未做现场测绘。精度不适合导航或施工。独立盲审记录 AI 子代理对未标明来源的短片段的观感，观众仍可能从局部细节识别出三维渲染。

打开 Review.html 可以并排播放不同版本的连续试片，或用 −1 和 +1 按钮逐帧检查。制作与试片记录见 Iterations.txt，资料和授权边界见 Credits.txt。Rebuild.txt 说明工具及复现方法。工程源码保存在 src，资产保存在 assets。 

––––––––––––––––––––––––––––

01   Watch
Open Review.html to compare motion tests side by side. Use the −1 and +1 buttons to step through the frames.
BNU_Campus_4K.mp4 is the Chinese 24p master. Its first audio track is the Mandarin mix. The second contains only music and effects. For independent captions, pair BNU_Campus_Clean_4K.mp4 with the Chinese or English SRT in captions. The lightweight player uses BNU_Preview_1080p.mp4. In Index.html, expand “Listening room · five passages” to compare phrasing within each sentence across the continuous take, the edited voice and the final mix.

02   Explore
Keep this folder intact and open Index.html in a browser. Select shots in the strip. Switch between a true orthographic render and a schematic plan. A detail view covers the square and nearby buildings. The map points north. X is east, Y north and Z up, in metres from the circular paving at Jingshi Square. Camera positions and viewing directions update with the player. A very small macro move may appear stationary at site scale.

review/Plan_Campus.jpg and Plan_Jingshi.jpg are orthographic views. Site.en.svg and Site.zh-Hans.svg show the blocks. The camera transforms, lens data and focus distances are in cameras.csv. districts.json lists roads, building wings and approximate bounds reserved for landmarks. Street contains independent street-level and elevated views of the reconstruction.

03   Edit
BNU_Campus.blend is designed for independent use. Credits.txt is embedded. Keep the credits and LICENSES folder with shared copies. Start with Solid shading. Numpad 0 toggles the camera. Use Home for the full scene or Numpad Period to frame the selection. Browse the named Outliner collections for architecture, roads and plants. Camera markers cut between twelve physical viewpoints. F12 produces the current source frame before the film grade, fades and lettering. Audio strips live in the Video Sequencer. Mute the master before enabling isolated tracks. The model contains dense vegetation, baked animation and instanced geometry. Allow time to load, work in a copy and choose a Cycles device supported on the host.

04   Scope
This is an independent 3D study. Characters, daylight, weather, seasonal planting and sound are art-directed. The narration is synthesized. Hero exteriors receive the most detail, other campus buildings use representative construction, and the surrounding city is contextual. Interior work is largely confined to visible lobbies and window bays. Dimensions and positions are estimated from public sources. The project is unsuitable for surveying or navigation. Blind reviews record how independent AI agents assessed short excerpts without source labels. Viewers may still notice synthetic details.

See Iterations.txt for tests, Credits.txt for sources and rights, Rebuild.txt for the workflow, src for code and assets for inputs.

05   近看与听辨   /   Detail and sound checks

Index.html → 题字与金工。选图可看正面、侧面和背面。13 与 14 为临时加灯的检查图。review/Profiles51/Muduo.csv 为木铎字面约 7.265 米高处的横切线。profiles.json 含匾后接点、图书馆字壳及校徽的实测模型数据。尺寸由照片估算，隐藏安装形式为推断。评审标准见 review/Acceptance.txt。
Index.html → Inscriptions and metalwork. Open the front, side and reverse views. Views 13 and 14 have extra inspection lighting. review/Profiles51/Muduo.csv records a horizontal section at about 7.265 m. profiles.json reports model contacts, returns and the open badge. Dimensions are estimates, hidden mounts are inferred. See review/Acceptance.txt for the criteria.

assets/voice/read.wav 是本版普通话一次通读的合成原声，audio/Narration.wav 保留电影时间轴与段间空白，audio/Master.wav 是完整混音。review/Campus_30s.mp4 为本版前六镜。review 下的 FirstMotion、TwelveShots、Opening_02_cn、Garden_4K、FirstHalf_1080p 和 NativeCheck 为早期试片，可能包含旧配音和未校正的模型，保留作比较。
assets/voice/read.wav is the continuous synthetic reading. audio/Narration.wav follows film time, with gaps between passages. audio/Master.wav is the complete mix. review/Campus_30s.mp4 contains the first six finished shots. FirstMotion, TwelveShots, Opening_02_cn, Garden_4K, FirstHalf_1080p and NativeCheck in review are historical tests. They may contain earlier dialogue and geometry.
