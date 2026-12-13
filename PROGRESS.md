# 制作日志 · 密州
独立仓库 wanglu2016/mizhou，main 根目录发布。只读参考 wanglu2016/xishan。Blender 4.3.2，种子 1075，米制，Z 向上，+Y 北。目标 3840×2160 / 24p / 1440 帧。
## 01 试马
已完成一骑正、侧、背及步态测试。修正摆动期跨幅系数。进入 src，运行 TEST=1 blender -b --python-exit-code 1 -P world.py，再执行 bash compile 与 OMP_NUM_THREADS=8 ./film 1088 1 -1 504 505 506 508 512 516。需要 Embree 4、GCC OpenMP。还未渲染正片。下一步补地貌、聚落、禽兽、镜头和拟音。
