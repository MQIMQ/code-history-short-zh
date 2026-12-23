# 从配音到成片

下面的接口用于搭建新一期动画工程。技能包自带时间轴校验与字幕导出，渲染器、角色和声音由制作方在每期工程中实现或接入。

## 1. 用一张分镜表统一时间

先用临时读稿估时，正式配音后再锁定镜头。把每条声音的实际起点作为锚点。例如对白在第 2.72 秒停止，就在这一刻让守卫指向门内。观众先看到手势，再听到答案。

[六秒示例](../examples/timeline.json) 是虚构的节奏练习。它展示三镜、一段停顿和首尾呼应，时间仅用于演示。

| 字段 | 约定 |
| --- | --- |
| `duration` | 全片秒数，正数 |
| `shots[]` | 按时间排序的镜头，`id` 从 1 连续递增，`s`、`e` 为起止秒。相邻镜头首尾相接，覆盖全片 |
| `shots[].text` 与 `action` | 实际旁白和画面动作。无旁白时可把 text 留空 |
| `shots[].cues[]` | 镜内动作或拟音，`t` 是从全片起点计算的绝对秒，`what` 说明具体事件 |
| `captions[]` | 每项含 `s`、`e`、`text`，允许留白，时间不得重叠。显示文本可把口播的中文数字改成阿拉伯数字 |
| `words[]` | 可选的词级时间，每项含 `s`、`e`、`w`。只有拿到词界时再填 |

镜头采用左闭右开区间 `s <= t < e`。画面按帧号取样，字幕在导出时才转成毫秒。不要对每个镜头的时长分别取整再相加。字幕控制在两到九字是排版建议，校验通过后还要检查实际文字宽度。

只需改字幕、无需新配音时，更新显示文本并核对词界即可。换稿、音色或速度时，隔离不同期次的语音缓存，重新取得词界、拟音点和镜头起止时间。配音服务可能在标点处产生比预期更长的停顿。

## 2. 把镜头拆成独立绘制函数

建议让每个镜头都能按时间单独重画。下面是供接入的接口片段，`drawShot` 和 `drawCaptions` 由本期工程提供。

```js
function drawFrame(ctx, frame, fps, timeline, drawShot, drawCaptions) {
  const t = frame / fps
  const shot = timeline.shots.find(s => s.s <= t && t < s.e)
  if (!shot) throw new RangeError(`没有镜头覆盖 ${t} 秒`)
  ctx.save()
  try {
    drawShot(ctx, { t, localTime: t - shot.s, shot, timeline })
  } finally {
    ctx.restore()
  }
  const caption = timeline.captions.find(c => c.s <= t && t < c.e)
  if (caption) drawCaptions(ctx, caption, t)
}
```

- 人物函数返回眼睛、手、脚和道具握点。镜头推进瞳孔时跟随眼睛锚点。移动中的人物先确定脚底落点，再求身体位置。
- 用越过镜头的背影挡住切点，或让圆形道具的内部填满画面再转场。避免给每句旁白套同一种推镜。
- 头发与衣物排线使用固定种子。密集人群先画少量不同动作相位，按远近和步幅复用。离屏缓存和主画布使用项目内同一份画布库。
- 换题时检查镜号分段、绝对时间、配乐段落、音效事件键、静音窗口、末镜回调、预览切点和输出文件名。只替换旁白会让原有动作错位。

## 3. 建立低负载渲染管线

参考工程使用 Node.js、`@napi-rs/canvas` 和 FFmpeg。将每帧的 RGBA 原始像素送给 FFmpeg 的标准输入，写入端等待管道接收后再复用缓冲区。一次运行一路编码，避免批量生成 PNG 或启动浏览器逐帧截图。

有 NVIDIA 硬件编码器时，先用极短的合成色块测试本地 FFmpeg 与驱动。以下参数假定渲染进程已持续向管道提供 1080×1920、24 fps 的 RGBA，且当前工作目录下有本期 `mix.wav`。请在新输出路径上调用。

```text
ffmpeg -f rawvideo -pix_fmt rgba -s 1080x1920 -r 24 -i pipe:0 -i mix.wav
  -map 0:v:0 -map 1:a:0 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p
  -c:v h264_nvenc -preset p5 -rc vbr -cq 19 -b:v 0 -pix_fmt yuv420p
  -colorspace bt709 -color_primaries bt709 -color_trc bt709
  -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart episode.mp4
```

这是分行展示的参数清单。没有 NVENC 的设备可按当地环境选兼容编码器。字体也应从实际环境加载，确认有中文粗体和生僻字字形。

## 4. 交付前验收

- 每镜看首、中、尾，重点加看接触、遮挡和转场前后各一帧。把画面缩到手机宽度，检查衣帽、人物眼睛、数字与字幕是否完整。
- 静音看一次，能否理解主角要做什么、怎么失败、最后的物证为何好笑。揭示细节后拉回全貌，让观众有时间确认。
- 听人声、音乐和效果的关系，尤其注意短暂停顿、爆音和音效遮字。参考混音约 −15 LUFS，真峰值约 −1 dBTP。按交付平台调整。
- 从最终视频取样，检查时长、声画起点、预期帧数和完整解码。首尾回环可以有短暂遮挡，但不能长时间黑屏。

```sh
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,sample_rate,channels -of json episode.mp4
ffmpeg -v error -xerror -i episode.mp4 -map 0:v:0 -map 0:a:0 -f null -
```
