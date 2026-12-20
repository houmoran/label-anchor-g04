# Label Anchor · 科研图局部换字

让图像编辑代理读取 SKILL.md、原图和已核准的对照表。模型接口由运行环境提供；本地脚本只负责确定性合成与检查，不联网。Python 3.10+、Pillow 10+。在空目录运行 `python /path/to/demo.py /path/to/CJK-font.ttc` 可生成自制示例和完整 plan.json。按实际案例修改后运行 `python /path/to/render.py plan.json`，所有相对路径以工作目录为准，使用新的输出名。

- source 原图、output 无损 PNG、audit 中间 JSON、protect 禁入矩形列表、labels 对象数组。矩形均为左上原点 `[左,上,右,下]`，右下不含。可选 clean 是审核过的同尺寸无字底片。
- 每个对象给唯一 id、旧字区 erase、新字安全区 box、font 字体路径、可选 index、px 到 min 的整数像素范围、ink 色值、可选 align（left/center/right）。纯色用 bg，否则使用 clean；可选 mask 为原尺寸灰度图。不同对象的擦除区和排版区不得相交。
- text 每项强制起新行，parts 每项为允许断行的语义块数组，拼接须与对应原串完全相等，如 `[["Flow rate ","(mL/min)"]]`。仅在换行边缘去除排版空白。报告列出实际行、字号和墨迹框，不能替代对成图的复核。
- 脚本面向水平、单字体、Unicode 字串。复杂公式、混合字形、矢量交付请用原生编辑器；色彩配置、印刷元数据不保证保留。样例仅供本地复现，不把样例产物作为案例答案。
