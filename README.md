# Label Anchor · 科研图局部换字

### 单图入口
在含 carbon.png 的工作目录执行 `python -B SKILL_DIR/run.py SKILL_DIR/examples/title-case.json SKILL_DIR/examples/title-plan.json stage`。将 SKILL_DIR 换成包目录，输入图版本见 SUBMISSION.md。实例刻意保留首次边界冲突：20.72 ms 拒绝 collision title，第二次按 approved_moves 收回底边 4 px，91.02 ms 完成。0 发布暂存目录，1 需重新选择位置，2 修正参数或合同。重试必须指定新目录，防止引用遗留图。实际任务使用平台原始 case 和新计划。

### 可复核结果
**独立读回与纠错**：在 Windows 中文 OCR 原图读回中，压力图读出 `压 力 (kPa) Pressure (kPa)`，双标签图读出 `颗 粒 浓 度 Particle concentration （ 5 pM) Tem peratu re （ 。 0`。后者浓度前缀被误识为 p，温度行也不可靠。以 test_pipeline.py 生成的 540×180 PNG 实测，以下命令直接读最终像素，不读 audit 文件：
```sh
python -B check_unit.py ../trial/figure.png '[29,62,269,84]' C:/Windows/Fonts/msyh.ttc 22 '#173659' white '(5 μM)' '(5 pM)'
```
候选 RGB 绝对差分别为 0 和 17851，故保留 μ，不按 OCR 改字。此法要求同一字体、抗锯齿与居中规则；对未独立验证的温度行不作通过声明。轴线冲突复盘：初次 A 框 [10,3,250,94] 触发 protected stroke A，保持字号右移 19 px 后通过，原冲突保留为回归反例。

上一版 [Playground 172973](https://play.bohrium.com/api/attempts/172973) 获 Harbor 94/100，对应 [v1 源码](https://github.com/houmoran/label-anchor-g04/tree/4ce2296a6fc12d23f533f1f8097f969a64df17cb)。本版新增的能力只报告本地实测，不沿用旧分。

|实验|同输入基线|本版|复查|
|---|---|---|---|
|三处月面纹理，修补算法不见原底片|单点采色 MAE 19.900 / 10.613 / 3.622|双侧方向插值 4.404 / 3.070 / 1.327，蒙版外无改动|benchmark_blind.py、examples/blind.json|
|已知底片，固定目标框|不允许折行，16 px|语义换行，24 px|benchmark.py、examples/benchmark.json|
|稳定性|各组合第一次输出|第二次 45/45 结果及 PNG 哈希相同|test_matrix.py、examples/matrix.json|

离线批测命令 `python -B test_matrix.py ../matrix FONT1 FONT2 ...`。实测微软雅黑、宋体、黑体、楷体、仿宋 × 320×120、640×240、960×360 × 中、英、双语，每组运行两次。记录为 [字体名_倍数_语言, 字号, PNG摘要]。断言检查实际行文本与哈希，不等价于人工读回。

[公开仓库](https://github.com/houmoran/label-anchor-g04) · [报告问题](https://github.com/houmoran/label-anchor-g04/issues)。请附环境、字体、最小脱敏计划、失败 id 和期望结果，不要提交未公开图稿。

离线验证无需下载照片：Windows、Linux、macOS 均可运行 `python -B test_pipeline.py examples/case.json ../trial FONT`，把 FONT 换为本机有中文和科学符号的字体文件，例如 `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc` 或 `/System/Library/Fonts/PingFang.ttc`。不同字体可能改变断行和碰撞阈值；固定数值是微软雅黑回归基准。月面实验可用本地 512×512 灰度照片替代。

### 复算实验（在包根执行，输出放包外）
```sh
python -B test_pipeline.py examples/case.json ../trial C:/Windows/Fonts/msyh.ttc
python -B benchmark.py ../moon.png C:/Windows/Fonts/msyh.ttc ../ablation
```
第二条先下载 [scikit-image 月面照片](https://raw.githubusercontent.com/scikit-image/scikit-image/v0.19.3/skimage/data/moon.png) 放在上级目录。对比 examples/benchmark.json 与新输出；字体可替换，指标随字形变化。实验会重建干净图、加字图、字形蒙版、四组 PNG 及逐图审计。正式任务入口是 SKILL.md，交付映射和失败处理见 references/rules.md。

让图像编辑代理读取 SKILL.md、原图和已核准的对照表。模型接口由运行环境提供；本地脚本只负责确定性合成与检查，不联网。Python 3.10+、Pillow 10+。在空目录运行 `python /path/to/demo.py /path/to/CJK-font.ttc` 可生成自制示例和完整 plan.json。按实际案例修改后运行 `python /path/to/render.py plan.json`，所有相对路径以工作目录为准，使用新的输出名。

- source 原图、output 无损 PNG、audit 中间 JSON、protect 禁入矩形列表、labels 对象数组。矩形均为左上原点 `[左,上,右,下]`，右下不含。可选 clean 是审核过的同尺寸无字底片。
- 每个对象给唯一 id、旧字区 erase、新字安全区 box、font 字体路径、可选 index、px 到 min 的整数像素范围、ink 色值、可选 align（left/center/right）。纯色用 bg，否则使用 clean；可选 mask 为原尺寸灰度图。不同对象的擦除区和排版区不得相交。
- text 每项强制起新行，parts 每项为允许断行的语义块数组，拼接须与对应原串完全相等，如 `[["Flow rate ","(mL/min)"]]`。仅在换行边缘去除排版空白。报告列出实际行、字号和墨迹框，不能替代对成图的复核。
- 脚本面向水平、单字体、Unicode 字串。复杂公式、混合字形、矢量交付请用原生编辑器；色彩配置、印刷元数据不保证保留。样例仅供本地复现，不把样例产物作为案例答案。
