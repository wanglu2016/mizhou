# 制作日志 · 密州
独立仓库 wanglu2016/mizhou，main 根目录发布。只读参考 wanglu2016/xishan。Blender 4.3.2，种子 1075，米制，Z 向上，+Y 北。目标 3840×2160 / 24p / 1440 帧。
## 01 试马
已完成一骑正、侧、背及步态测试。修正摆动期跨幅系数。进入 src，运行 TEST=1 blender -b --python-exit-code 1 -P world.py，再执行 bash compile 与 OMP_NUM_THREADS=8 ./film 1088 1 -1 504 505 506 508 512 516。需要 Embree 4、GCC OpenMP。还未渲染正片。下一步补地貌、聚落、禽兽、镜头和拟音。

## 02 正片几何锁定
初次试马用的相机已换为正式分镜。清洁的 src 工作目录下执行 OPENBLAS_NUM_THREADS=1 blender -b -t 6 --python-exit-code 1 -P world.py，bash compile，OMP_NUM_THREADS=8 ./film 960 3 -1 72 204 324 444 576 720 852 984 1140 1332。分段执行 bash record.sh 0 3 4 5 6 8 9 1 2 7，输出 shots/编号.mp4，跳过已完成段。渲染器使用 Embree 4。重建时删除旧 lighting 缓存。服装摆幅曾覆盖起伏变量，已修复并复核。低清全程每半秒抽帧，4K 抽样完成，正片开渲。后续交付还需要可编辑工程、声音、浏览器与发布测试。

## 03 动画、工程与互动
两次独立建场的 plain.bin 与 lens 分别一致。Blender 4.3.2 工程已有 18,256 个对象、10 段镜头及 6 台勘景相机，拍摄用脚本已嵌入。抽检了第 554 帧，独立混音可用。新增按角色名记录的 cues.json，修正重排对象后鹰的跟踪。第 0、3、4、5 段已经完成，其他段继续分段渲染。网页入口与影片需在验收后发布。复建时如需完整工程，在 src 目录依次执行 blender -b --python-exit-code 1 -P world.py、python3 soundscape.py、FINAL=1 blender -b --python-exit-code 1 -P world.py、python3 webpack.py。在第二次生成时使用同一个种子。交付前重新核验音轨、实际下载和页面。

## 04 双窗和史料

已有 0、1、3、4、5、6、8、9 八段成片素材，剩 2、7 段。GitHub 发布草稿已收到 Mizhou.blend、Mizhou.wav。两档网页场景通过公开网址的 parts.py check。检查了桌面和竖屏浏览器的换位、暂停移动、双窗与变速，新增 #meet 双向摄影机和 #pass 计时。考据见 notes/history.md。下一步复查两个版本的电影、发布主页、发布 v1.0 和下载复验。工程 SHA-256 为 61699df1f3bd50e5dd8ca3e733cddd0dabee44a169c306ee496c452faba458b6，音频为 de5696a6e9ef01af76ac48b0effd24b9d22c57291e637478e56f56d37f9fd201。

## 05 交付候选

十段素材 0–9 均已渲染，合成为 1,440 帧 3840 × 2160，24 fps，双声道 48 kHz。已解码检查、抽看镜头切换。720p 文件可从 Pages 按字节范围读取，完整下载校验通过。本地普通 HTTP 服务无法准确拖动，已补充 src/serve.py 并用 22.46 秒往返测试。发行页草稿已含两部影片、工程、声音与校验表。复建详见 src/README.md。下一步发布 v1.0，检查访客视角和下载回读。

## 06 公开验证与兼容漫游

v1.0 对应 33b9e3ceecbbeaf8fe1a3976ea12c3c71e3ad84b，已发布。公开下载五个附件，逐个核对 SHA-256 与本地原件。两个视频完整解码，工程禁用自动脚本后核验了 18,256 个对象、16 台相机、49 组形态键、19 块文本与音频，并渲染第 554 帧。ZIP 和 tar.gz 逐文件核对通过。公开网页实测了标准、轻量、手机尺寸的触摸操作与影片在 22.46 秒的双向交接。测试浏览器中有一台不能启用 WebGL 2。主分支补入 cpu.js、#compat 和最新源码包入口。关闭 WebGL 进行本地验证，确认两窗、自由移动、暂停换位与三档人数。三张静帧取自发布原片。后续请从 main 取得兼容版。
