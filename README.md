# 我们 · 聊天年鉴

[在线体验](https://xiaopipi0916-blip.github.io/Pipi/) · [查看完整教程](GUIDE.md)

[![聊天年鉴虚构样例预览](assets/年鉴预览.jpg)](https://xiaopipi0916-blip.github.io/Pipi/)

把一段微信私聊做成一份可以打印的年鉴。图表包括聊天日历、30 个可核对的聊天节点、媒体分享、称呼变化、口头禅、聊天词典、每天的首末消息、回复速度和生活词云。报告使用本地文件生成。头像圆圈使用项目自带的虚构图案或昵称首字。

**第一次做？** 先双击 `index.html` 看虚构数据演示，再跟着 [从微信备份到聊天年鉴](GUIDE.md) 做一遍。

| 手上已有的东西 | 从哪里开始 |
| --- | --- |
| 只有 iPhone 上的微信聊天 | [连接手机、备份并导出](GUIDE.md#1-从-iphone-导出一段微信会话) |
| 已有单个会话的 CSV | [把 CSV 转成年鉴能读的 JSON](GUIDE.md#2-让项目接收导出的记录) |
| 已有符合格式的 JSON | [生成网页预览和六页报告](GUIDE.md#3-生成你的年鉴) |
| 想把项目放到 GitHub | [发布代码和虚构演示](GUIDE.md#5-放到-github) |

## 先试试看

打开本目录的 `index.html`。虚构聊天样例会自动显示。也可以点「导入聊天 JSON」，选择 [example.json](example.json) 、[一整年的虚构样例](assets/demo-chat.json)或自己转换出的文件。这个入口适合快速检查数据，并能用浏览器打印当前预览。

六页 PDF 和九张高清图由 `tools/make_almanac.py` 生成。它是独立的本地命令，详见教程。网页无需服务器，图片和 PDF 生成器在 Mac 上运行。

## 项目文件

- [GUIDE.md](GUIDE.md) · 从备份、导出、接收、核对到制作和发布的完整步骤。
- [example.json](example.json) · 三条虚构消息和最小字段示例。
- [tools/import_csv.py](tools/import_csv.py) · 按列名把单会话 CSV 转成标准 JSON。
- [tools/make_almanac.py](tools/make_almanac.py) · 生成聊天年鉴 PDF 和九张图。

制作思路参考小红书的 [《把和女朋友的 11 万条聊天记录可视化》](https://xhslink.com/o/XPUzc1EjLN)。本项目用虚构数据做公开演示。
