# 从微信备份到聊天年鉴

这份教程适用于 **iPhone + Mac**。成品是一份六页 PDF 和九张图。先在手机上确认有你要整理的聊天，再把这段会话导出成 CSV 或 JSON。已有导出的读者可以直接跳到第 2 步。

```text
手机微信 → Mac 本地备份 → 选择一个会话导出 → 项目读入 JSON → 生成 PDF 和图片
```

微信的「迁移与备份」可以把记录搬到另一台设备或留作恢复。如果手机微信显示「迁移到电脑」，可以选择目标会话，并按手机和 Mac 微信提示完成接收。接收后先在 Mac 微信打开这段会话核对日期。聊天年鉴读取的是能逐条核对的消息文件，例如每条都有时间和发送者的 CSV 或 JSON。

## 1. 从 iPhone 导出一段微信会话

### 先核对手机上的记录

1. 在 iPhone 微信打开目标会话，记下联系人备注名。
2. 用「查找聊天记录」按日期看看最早和最近的记录。保存两个大致日期，后面和导出文件交叉核对。
3. 用数据线连接 Mac，解锁 iPhone。如果提示「信任此电脑」，在手机上确认。 [Apple 的连接与备份说明](https://support.apple.com/zh-cn/108796)

### 方案 A：用 Decipher Chat 备份聊天 App

1. 从官网在 Mac 上下载并打开 Decipher Chat。先用试用版确认它能识别设备和会话。能预览多少、能否完整导出，以软件界面为准。 [官方下载安装说明](https://deciphertools.com/download-decipher-chat.html)
2. 点工具栏的 **Back Up**。确认弹窗标题是 **Supported Chat Apps-Only Backup**，底部显示手机已连接，再点 **Make Backup**。
3. 保持手机接线，Mac 保持唤醒，等窗口显示备份完成。这个模式只保留工具需要的聊天 App 和相关资料，范围仍可能包括多段聊天、其他受支持的聊天 App 和通讯录。设备在传输时可能仍会发送随后被工具丢弃的文件。 [聊天 App 专用备份功能](https://www.deciphertools.com/support/knowledge-base/decipher-chat-release-notes/)
4. 回到主窗口，选中最新的 iPhone 备份。需要时按界面提示重新打开 App。找到目标微信会话，先核对预览里的发送者和首尾日期。
5. 选中这一段会话，点 **Save**，在可用格式中选 **CSV**。保存到 Git 仓库外，例如桌面的「聊天年鉴资料」文件夹。只看到少量预览或导出需要授权时，先通过界面确认试用限制和是否值得购买。 [Decipher Chat 产品说明](https://www.deciphertools.com/decipher-chat.html) · [微信 CSV 导出支持](https://www.deciphertools.com/support/knowledge-base/decipher-chat-release-notes/)

### 方案 B：已有访达本地备份

如果已有完成的 iPhone 本地备份，可以先在导出工具里尝试打开它。重新做访达备份时，连接手机后在「访达 → iPhone → 通用」选「将 iPhone 上的所有数据备份到此 Mac」，按你自己的备份设置操作，再点「立即备份」。访达显示新的备份日期后，再去导出工具里选择该备份。加密备份的密码在本机软件里自行输入。访达备份覆盖整台手机，导出时再选择目标会话。 [Apple 的访达备份步骤](https://support.apple.com/zh-cn/108796)

> 导出的日期范围取决于设备和备份里实际保存的记录。确认导出成功的标志是：你能打开导出文件，看到一行行消息，并能认出几个熟悉的日期和发送者。

## 2. 让项目接收导出的记录

### 先准备工作目录

把这个仓库下载到本机并解压。按住 Option 右键点击仓库文件夹，在支持的 macOS 版本上可选择「拷贝为路径名」，或直接把文件夹拖进终端来填入路径。

在「终端」输入 `cd `，拖入仓库文件夹，回车。然后创建一个只放本地输入输出的目录：

```bash
mkdir -p private
python3 --version
```

Python 建议用 3.10 或更高版本。接下来把单会话文件复制到 `private`，示例里命名为 `chat.csv`。这个目录被 Git 忽略。也可以用你自己的绝对路径。

### 已有 CSV

先用文本编辑器或 Numbers 打开 CSV，确认首行的**时间、发送者、正文**列名。消息类型列有就填，省略时按文字接收。下方只是示例表头，不同导出工具的表头会不同。

| Date | Sender | Message | Type |
| --- | --- | --- | --- |
| 2025-01-03 08:10:00 | 阿青 | 早安 | Text |
| 2025-01-03 08:12:00 | 小满 | 早！ | Text |

执行下面的命令。把列名和两个名字换成文件里的实际值，大小写也照抄：

```bash
python3 tools/import_csv.py private/chat.csv private/chat.json \
  --time-col "Date" --sender-col "Sender" --text-col "Message" \
  --type-col "Type" --me "阿青" --partner "小满"
```

- 日期像 `2025/01/03 08:10:00` 时，加 `--time-format "%Y/%m/%d %H:%M:%S"`。日期像 `01/03/2025` 时，先核实导出设置是月日在前还是日月在前，再分别使用 `%m/%d/%Y` 或 `%d/%m/%Y`。
- 没有类型列，就省略 `--type-col "Type"`。图片、语音和视频要有独立类型才能分别统计。
- 时间没写时区时，默认按北京时间理解。原始记录使用其他时区时，可用 `--timezone` 指定；统计会统一到北京时间。
- 看到「找不到列」时，按终端打印的实际表头重填参数。看到「发送者无法归属」时，回到导出工具检查是否选成了群聊，或先在 CSV 里统一同一个人的显示名。

转换完成后，终端会列出写入条数和首尾日期。打开 `private/chat.json`，抽查「我」和对方各一条熟悉的消息，确认方向正确。再拿最早和最晚日期对照手机里的记录。

### 已有 JSON

需要的是一个 JSON 数组，每条至少有带时区的时间和发送者。可直接对照 [example.json](example.json)。

```json
[
  {
    "timestamp": "2025-01-03T08:10:00+08:00",
    "sender": "我",
    "type": "text",
    "text": "早安"
  },
  {
    "timestamp": "2025-01-03T08:12:00+08:00",
    "sender": "小满",
    "type": "text",
    "text": "早！"
  }
]
```

`timestamp` 填 ISO 8601 时间，`sender` 统一为「我」和对方。常用的 `type` 是 `text`、`image`、`voice`、`video`、`sticker`、`link`、`system`、`call`。正文缺失时可以把 `text` 设为空字符串，时间与条数仍可统计。

### 让年鉴接收文件

双击 `index.html`，点 **导入聊天 JSON**，选 `private/chat.json`。页面出现「已导入…条消息」后，核对顶部日期、双方名字和消息总数。文件由当前浏览器标签页读取。演示头像是虚构图案，导入文件后网页显示昵称首字圆圈。刷新页面后可以重新导入。

作为对照，也可以先导入公开的 `example.json`，确认你的导入操作能成功。如果通过本地编码助手制作，把目标文件的本机路径和要统计的时间范围告诉它即可。先让它回报条数、首尾日期和发送者，再生成图表。

## 3. 生成你的年鉴

网页上点 **打印 / 存为 PDF**，可以保存当前预览。要生成近似原帖顺序的 **六页 PDF + 九张 PNG**，在 Mac 终端继续：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/make_almanac.py private/chat.json private/almanac \
  --partner "小满" --alias "小满" \
  --nickname "小满" --nickname "朋友" --phrase "笑死"
```

`--partner` 要与 JSON 里对方的名称一致，`--alias` 是报告显示名。想看自己的称呼时，每个词各写一次 `--nickname`，最多六个；`--phrase` 可以指定一条想放进口头禅图的用语。PDF 和 01 到 09 号 PNG 会出现在 `private/almanac`。下一次生成可以换一个输出目录，方便对照版本。

手上还没有私聊导出时，可以用公开样例试跑。先执行上面的依赖安装步骤，再运行：

```bash
python tools/make_almanac.py example.json private/demo-almanac --partner "小满"
```

## 常见卡点

| 看到的情况 | 可以这样检查 |
| --- | --- |
| Mac 看不到手机 | 换一根支持数据传输的线，解锁 iPhone，确认是否弹出「信任此电脑」 |
| 备份显示还在进行 | 等进度完成后再回到主界面。中途的备份目录可能还没有可用索引 |
| 导出工具里找不到会话 | 检查当前选择的设备和备份日期，并确认这段聊天在该 iPhone 微信里还能打开 |
| JSON 有记录，图上缺少某类媒体 | 看导出是否提供消息类型。只有文字列的文件无法还原媒体类型 |
| 改了参数，提示输出文件已存在 | 用新文件名输出，例如 `private/chat-v2.json`，再导入核对 |

## 4. 怎么读这些图

| 图 | 数据项 |
| --- | --- |
| 01 聊天日历 | 一格一天，含总消息数、活跃日、双向聊天和双向分享 |
| 02 聊天节点 | 备份可核实的首次分享、消息数量里程碑、年度高峰和活跃日，最多 30 个 |
| 03 分享日常 | 两人各自发了多少图片、语音、视频，以及双方同天都分享过媒体的天数 |
| 04 称呼变化 | 选定称呼在每个年份的提及量，可能包含转述 |
| 05 口头禅 | 同一句话在两个人消息里的月度变化 |
| 06 聊天词典 | 同一组短句由谁说得更多 |
| 07 一天首末 | 谁发了当天首条和末条、每月谁更常开场 |
| 08 回复时长 | 同一轮内用发送者切换识别回应，比较中位数及累计占比 |
| 09 生活词云 | 候选生活关键词在可读文字中被提到的频次 |

相邻消息间隔至少两小时会开启新一轮。对一方连续发出的多条消息，从第一条开始计时，到另一方首次发消息为止。PDF 里的总量排除了已标记的通话和系统记录。媒体按消息条数统计，图片文件本身可留在备份里。

## 5. 放到 GitHub

1. 先检查 `git status --short`。公开仓库只放源代码、说明和虚构样例。真实聊天、备份、截图和生成后的私人图表留在仓库外或 `private` 目录。
2. 在 GitHub 创建仓库。上传项目代码，或按 GitHub 在空仓库页面提供的命令推送本地分支。已有本地 Git 仓库时，先检查 `git remote -v`，以免推到其他项目。
3. 如需在线演示，在仓库 **Settings → Pages** 选择从分支部署，选 `main` 和根目录 `/(root)`。部署完成后，把 Pages 地址放到仓库简介或 README 顶部。 [GitHub Pages 发布配置](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
4. 用无痕窗口打开演示，确认先展示虚构样例、再测试本地导入。代码中使用相对链接，GitHub Pages 项目子路径也能打开。
