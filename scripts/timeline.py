#!/usr/bin/env python3
"""校验中文历史动画时间轴，可选导出 UTF-8 SRT。仅需 Python 3.10+。"""

import argparse
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


def seconds(item, key, where):
    value = item.get(key)
    if type(value) not in (int, Decimal) or not Decimal(value).is_finite():
        raise ValueError(f"{where}.{key} 必须是有限数字，单位为秒")
    return Decimal(value)


def rows(items, name):
    if not isinstance(items, list):
        raise ValueError(f"{name} 必须是数组")
    for index, item in enumerate(items):
        where = f"{name}[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{where} 必须是对象")
        yield where, item


def label(item, key, where):
    value = item.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.{key} 必须是非空文本")
    return value.strip()


def millis(t):
    return int((t * 1000).to_integral_value(rounding=ROUND_HALF_UP))


def stamp(ms):
    total, frac = divmod(ms, 1000)
    minutes, sec = divmod(total, 60)
    hours, minute = divmod(minutes, 60)
    return f"{hours:02}:{minute:02}:{sec:02},{frac:03}"


def validate(data):
    if not isinstance(data, dict):
        raise ValueError("时间轴根节点必须是对象")
    duration = seconds(data, "duration", "timeline")
    if duration <= 0:
        raise ValueError("duration 必须大于 0")
    if not data.get("shots"):
        raise ValueError("shots 至少需要一个镜头")

    cues = 0
    blocks = []
    for name in ("shots", "captions", "words"):
        if name == "words" and name not in data:
            continue
        prev = Decimal(0)
        for n, (where, item) in enumerate(rows(data.get(name), name), 1):
            s = seconds(item, "s", where)
            e = seconds(item, "e", where)
            if not 0 <= s < e <= duration:
                raise ValueError(f"{where} 需满足 0 ≤ s < e ≤ {duration}，收到 {s}–{e}")
            if s < prev:
                raise ValueError(f"{where}.s 早于上一项结束时间 {prev}")
            if name == "shots":
                if type(item.get("id")) is not int or item["id"] != n:
                    raise ValueError(f"{where}.id 应为整数 {n}")
                if s != prev:
                    raise ValueError(f"{where}.s 应为 {prev}，镜头之间不能留空")
                for at, cue in rows(item.get("cues", []), f"{where}.cues"):
                    t = seconds(cue, "t", at)
                    if not s <= t < e:
                        raise ValueError(f"{at}.t 应在本镜头的绝对时间 [{s}, {e}) 内")
                    label(cue, "what", at)
                    cues += 1
            elif name == "captions":
                start, end = millis(s), millis(e)
                if start >= end:
                    raise ValueError(f"{where} 舍入到毫秒后时长为零")
                lines = label(item, "text", where).splitlines()
                if any(not line.strip() for line in lines):
                    raise ValueError(f"{where}.text 内有空行，会截断 SRT 字幕")
                blocks.append(f"{n}\n{stamp(start)} --> {stamp(end)}\n" + "\n".join(lines))
            else:
                label(item, "w", where)
            prev = e
        if name == "shots" and prev != duration:
            raise ValueError(f"shots[-1].e 为 {prev}，应等于 duration {duration}")
    return cues, blocks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timeline", type=Path, help="时间轴 JSON 文件")
    parser.add_argument("--srt", type=Path, help="导出 SRT 的文件路径")
    parser.add_argument("--force", action="store_true", help="允许覆盖已有的输出文件")
    args = parser.parse_args()
    try:
        data = json.loads(
            args.timeline.read_text(encoding="utf-8-sig"),
            parse_float=Decimal, parse_constant=Decimal,
        )
        cues, blocks = validate(data)
        if args.srt:
            if args.srt.exists() and args.srt.samefile(args.timeline):
                raise ValueError("SRT 输出路径与输入时间轴指向同一文件")
            with args.srt.open("w" if args.force else "x", encoding="utf-8", newline="\r\n") as f:
                for block in blocks:
                    f.write(block + "\n\n")
    except FileExistsError:
        parser.error(f"{args.srt} 已存在，确认覆盖时请加 --force")
    except (ValueError, OSError, ArithmeticError) as exc:
        parser.error(str(exc))
    print(f"校验通过 · {data['duration']} 秒 · {len(data['shots'])} 镜 · "
          f"{len(blocks)} 条字幕 · {cues} 个动作点")
    if args.srt:
        print(f"已导出 {args.srt}")


if __name__ == "__main__":
    main()
