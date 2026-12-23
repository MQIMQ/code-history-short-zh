# code-history-short-zh

把一个真实历史事件讲成 60–90 秒的中文竖屏喜剧。这个 Agent Skill 帮你查史料、找反转、写口播，把人物动作、声音和字幕落在同一张时间表上。

> **六秒看懂讲法** · 虚构练习《通行证》
>
> 守卫伸手拦人。“进门，要通行证。”  
> 来客摊开双手。“去哪儿领？”  
> 守卫指了指锁着的大门。音乐停了。  
> “门里。”

[查看这三镜的时间表](examples/timeline.json) · [阅读技能](SKILL.md) · [制作与验收指南](references/production.md)

## 怎么用

将仓库放到支持 `SKILL.md` 的智能体技能目录中，文件夹命名为 `code-history-short-zh`。例如，在 Codex 使用默认个人技能目录时，选择适合当前终端的一条命令。

**PowerShell**

```powershell
git clone https://github.com/MQIMQ/code-history-short-zh.git "$HOME/.codex/skills/code-history-short-zh"
```

**macOS / Linux**

```sh
git clone https://github.com/MQIMQ/code-history-short-zh.git "${CODEX_HOME:-$HOME/.codex}/skills/code-history-short-zh"
```

如果设置了自定义 `CODEX_HOME`，也可以直接把仓库放入该目录下的 `skills`。保留已有的同名个人版本，先比较两者。新会话中可按需要提出请求。

**只选题**

> 用 $code-history-short-zh 找 5 个有可靠出处、能靠一个画面讲出反转的历史事件。每个给我史料链接、第一帧和最后一幕。先不制作视频。

**已有题目**

> 用 $code-history-short-zh 把我给的事件写成约 70 秒的中文历史喜剧。单独标出史实、争议说法和喜剧演绎，交付旁白、分镜和 timeline.json。

**做有声试片**

> 按已经核过的脚本，用 Canvas 2D 画前 18 秒。让人物真的拿起道具，镜头停稳再抛笑点。输出有声预览、字幕和每镜首中尾检查图。

## 不装技能也能试

在本仓库根目录使用 Python 3.10 或更高版本，无需安装第三方包。部分系统的命令为 `python3`。

```sh
python scripts/timeline.py examples/timeline.json
python scripts/timeline.py examples/timeline.json --srt demo.srt
```

第一条命令应输出 **6 秒 · 3 镜 · 4 条字幕 · 6 个动作点**。第二条另存 UTF-8 字幕。输出目录需要已存在，重写同名字幕需要显式添加 `--force`。

校验覆盖镜头断档、字幕重叠、动作越界、词级时间错误和毫秒舍入后消失的字幕。所有时间都从全片第 0 秒起算，字段格式见[时间轴约定](references/production.md#1-用一张分镜表统一时间)。

## 制作时保留什么

- **讲法** · 开场几秒先展示反常结果，中段让每次尝试带来新麻烦，结尾给观众一拍看清证据。
- **画风** · 近黑轮廓、平涂色块、红鼻子和冷脸。用反打、遮挡和急拉改变观众看到的信息。
- **节奏** · 让旁白、动作和音效轮流讲笑话。下一期换故事、人物和道具，重新对齐声音与镜头。

中文样片《鸸鹋战争》使用了 74.5 秒、36 镜和 70 条字幕。新故事按内容决定节奏。本仓库提供工作流、分镜示例和校验工具。制作 MP4 需要自行提供或让智能体实现绘制程序、配音与编码环境。这里没有附带样片工程、成片、字体或语音素材。

## 致谢与许可

中文工作流参考 [newbeeyu/code-history-short](https://github.com/newbeeyu/code-history-short) 和[作者的制作记录](https://x.com/newbeeyu/status/2134110297195716687)，加入了中文短语字幕、时间表工具、换题检查和 Canvas 渲染实践。

本仓库采用 [MIT License](LICENSE)。使用外部参考片、字体、配乐或合成语音时，请另行核对各自的使用条件。
