# 把同一阵蹄声再拍一次

已经有[工程](https://github.com/wanglu2016/mizhou/releases/download/v1.0/Mizhou.blend)时，可以直接用 Blender 打开，不需要执行内嵌脚本。打开后先读文本编辑器里的《00_读我.md》。如果仅想[走进场景](https://wanglu2016.github.io/mizhou/#world)，下面的步骤都可跳过。

## 工程里有什么

一单位一米，Z 轴向上，Y 轴正向为北。第 1 帧对应 0 秒。第 554 帧可见村口，第 841 帧从案边看经过的马。选择集合 12 中的任一台勘景相机，按 Ctrl 和数字小键盘 0 设为当前相机。跨过剪切点会恢复分镜相机。长期改机位请另存工程副本并调整时间标记。在 3D 视图用鼠标中键离开相机，自由检查遮挡。默认关闭叠加显示，可用视图右上角的叠加显示开关按需恢复。

每骑的马、骑手和鞍具在同一网格里，循环由绝对形态键驱动。不同个体可以共享同一组相位。单独改一个角色前先将网格设为单用户。形态键与关键帧已经写入工程，不能像独立骨架那样直接拖某一根骨头。声音在视频序列编辑器里。为直接渲染三维画面已关闭序列器对画面的接管。F12 使用 Cycles，若有打包路径提示可把发行版中同名 WAV 放在工程旁。

| 秒 | Blender 帧 | 机位 | 镜头 |
| --- | --- | --- | --- |
| 0–6 | 1–144 | 风先到，塘边抬升 | 47 mm |
| 6–11 | 145–264 | 牵黄，跟看前骑与犬 | 36 mm |
| 11–16 | 265–384 | 擎苍，迎着鹰飞行 | 43 mm |
| 16–21 | 385–504 | 平冈，从侧面拉开 | 55 mm |
| 21–27 | 505–648 | 倾城，从村口看队伍 | 32 mm |
| 27–33 | 649–792 | 入围，钻进队列 | 38 mm |
| 33–38 | 793–912 | 醉意，焦点落到案上 | 54 mm |
| 38–44 | 913–1056 | 旧游，贴近队侧 | 42 mm |
| 44–51 | 1057–1224 | 云中，逐渐俯瞰 | 47 mm |
| 51–60 | 1225–1440 | 西北，从行列转向天边 | 38 mm |

## 从源文件重建

以下命令供 Linux x86-64 使用。在**全新工作目录**复制本目录内容后进入该目录。工程生成器会初始化空场景并覆写同名输出。不要从正在编辑的 Blender 文件里执行。使用 Blender 4.3.2、自带 NumPy，以及外部 Python 3 的 NumPy、SciPy。几何种子 1075，声音种子 567755。两次建场先取得坐标和镜头，后将合成音频打包。

```bash
export OPENBLAS_NUM_THREADS=1
blender -t 6 -b --python-exit-code 1 -P world.py
python3 soundscape.py
FINAL=1 blender -t 6 -b --python-exit-code 1 -P world.py
blender -t 3 -b -Y Mizhou.blend --python-exit-code 1 -P verify.py
```

verify.py 读取机位、形态与打包声音，低采样渲染一帧到 cycles.png，不会保存对工程的临时调整。仅试马可在另外的空目录运行 TEST=1 的第一条建场命令。试马输出不可混用。正式生成的 plain.bin 是小端几何和动画数据流，lens 保存逐帧位置、目标点与焦距。角色的路径在工程内每四帧采样，摄影机逐帧采样。电影读取每帧的原始矩阵，网页用稀疏路径插值。

## 复拍原片

独立程序依赖 GCC、OpenMP、Embree 4 的 libembree4.so.4，以及具备 libx264、libass 和 AAC 的 FFmpeg，字幕使用 Noto Serif CJK SC。替换 Embree 大版本须一并检查 film.cpp 的接口布局。仅用可信的原始数据流。先看低分辨率样张，再分段拍摄。

```bash
bash compile
export OMP_NUM_THREADS=8
./film 960 3 -1 72 204 324 444 576 720 852 984 1140 1332
bash record.sh 0 3 4 5 6 8 9 1 2 7
bash deliver.sh
```

样张为 PPM。原片按 3840 × 2160 投射相机射线，计算可见性、阴影、地表和体积效果，再做时间滤波、调色与合成。剪切点重置前帧缓存。record.sh 只在编码成功后把临时文件改成数字名，重复执行跳过已完成段。换过场景或灯光后请使用新目录，避免沿用旧的 lighting 缓存与镜头。deliver.sh 按镜头编号合成，烧入原词，再生成在线播放版。若用 Blender 手工修改了工程，请用 Cycles 重新拍摄。独立渲染程序读取生成器的输出，不能解析改过的 .blend。

## 更新网页

```bash
python3 webpack.py
python3 parts.py split field.bin.gz rebuilt/field
python3 parts.py split field-lite.bin.gz rebuilt/lite
python3 parts.py check rebuilt/field/manifest.json rebuilt/field
python3 parts.py check rebuilt/lite/manifest.json rebuilt/lite
```

将两份场景目录、cues.json 与 Mizhou-web.mp4 放进网页根目录，和 index.html、main.js、world.js、cpu.js、style.css、mark.svg、cover.jpg、notes 下的三幅剧照、three.min.js、Three-LICENSE.txt 一起部署。无需外部 CDN。在支持 WebGL 2 的设备，两档都采用 GPU 实例和顶点形态纹理。软件兼容版读取轻量场景、实例矩阵和形态关键帧，以深度缓冲和光源视角的阴影图在 CPU 计算。减量包括地形降采样、草叶抽稀及轻量版的形变采样减少。若改动行列数、帧率、镜头、地形网格尺寸或采样间隔，也要同步检查 webpack.py、world.js、camera.py、record.sh 和 main.js 的假设。发布后可以复核每一段与整体。

```bash
python3 parts.py check ../field/manifest.json https://wanglu2016.github.io/mizhou/field
python3 parts.py check ../lite/manifest.json https://wanglu2016.github.io/mizhou/lite
```

影片按听者所在镜头作双声道混音。网页的动态蹄声按步态、距离、相对方向和到达延迟调度，环境层随位置变化。两者都没有使用真实猎场录音。
