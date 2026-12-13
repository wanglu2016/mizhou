# 制作日志 · 密州
独立仓库 wanglu2016/mizhou，main 根目录发布。只读参考 wanglu2016/xishan。Blender 4.3.2，种子 1075，米制，Z 向上，+Y 北。目标 3840×2160 / 24p / 1440 帧。
## 01 试马
已完成一骑正、侧、背及步态测试。修正摆动期跨幅系数。进入 src，运行 TEST=1 blender -b --python-exit-code 1 -P world.py，再执行 bash compile 与 OMP_NUM_THREADS=8 ./film 1088 1 -1 504 505 506 508 512 516。需要 Embree 4、GCC OpenMP。还未渲染正片。下一步补地貌、聚落、禽兽、镜头和拟音。

## 02 正片几何锁定
初次试马用的相机已换为正式分镜。清洁的 src 工作目录下执行 OPENBLAS_NUM_THREADS=1 blender -b -t 6 --python-exit-code 1 -P world.py，bash compile，OMP_NUM_THREADS=8 ./film 960 3 -1 72 204 324 444 576 720 852 984 1140 1332。分段执行 bash record.sh 0 3 4 5 6 8 9 1 2 7，输出 shots/编号.mp4，跳过已完成段。渲染器使用 Embree 4。重建时删除旧 lighting 缓存。服装摆幅曾覆盖起伏变量，已修复并复核。低清全程每半秒抽帧，4K 抽样完成，正片开渲。后续交付还需要可编辑工程、声音、浏览器与发布测试。
