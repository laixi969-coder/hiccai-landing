#!/usr/bin/env python3
"""Offline OJO palette checks, layout arithmetic and editable SVG proofs."""

import argparse
import json
import math
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET


def estimate(text, size):
    """Conservative em estimates only, not font metrics."""
    return size * sum(0.7 if c in "0123456789" else 0.4 if c == " " else 1 for c in text)


def measure(args):
    if not all(math.isfinite(n) and n >= 0 for n in (args.width, args.left, args.right, args.gap)):
        raise ValueError("宽度、边距和间距必须为同一单位的非负有限数")
    inner = args.width - args.left - args.right
    if inner <= 0:
        raise ValueError("左右边距已占满可用宽度")
    if args.command == "row":
        if not (args.text.strip() and 0 < args.size <= 32768 and 0 <= args.reserved < math.inf):
            raise ValueError("检查品名、字号和预留宽度")
        available = inner - args.gap - args.reserved
        estimated = estimate(args.text, args.size)
        return dict(inner=inner, available=available, estimated=estimated,
                    min_width=args.left + args.right + args.reserved + args.gap + estimated,
                    fits_estimate=estimated <= available)
    if not 1 <= args.span <= args.columns <= 100:
        raise ValueError("要求 1 ≤ 跨列数 ≤ 总列数 ≤ 100")
    gutters = (args.columns - 1) * args.gap
    column = (inner - gutters) / args.columns
    if column <= 0:
        raise ValueError("边距和列沟已占满画布")
    return dict(column=column, span=args.span * column + (args.span - 1) * args.gap,
                total=args.left + args.right + args.columns * column + gutters)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"重复字段 {key}")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)


def channels(color):
    if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        raise ValueError("颜色须为 #RRGGBB")
    return bytes.fromhex(color[1:])


def luminance(color):
    rgb = (n / 255 for n in channels(color))
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def palette(args):
    base = channels(args.base)
    r, g, b = base
    # Review light, gently yellow-tinted surfaces. Do not flag whites or saturated gold.
    warm = r >= 225 and b >= 195 and r >= g and 6 <= r - b <= 55 and g - b >= 0.4 * (r - b)
    near = [ref for ref in args.previous
            if max(abs(x - y) for x, y in zip(base, channels(ref))) <= 12]
    ratio = contrast(luminance(args.base), luminance(args.ink))
    return dict(base=args.base, ink=args.ink, warm_light=warm, near_previous=near,
                contrast=round(ratio, 3), below_4_5=ratio < 4.5)


NUMBER = r"\d+(?:[,，]\d{3})*(?:[.．]\d+)?"
PRICE = re.compile(
    rf"(?:(?:[¥￥$＄€£]|CNY|RMB|USD|HKD|人民币)\s*{NUMBER}(?:\s*元)?|{NUMBER}\s*(?:元|美元|港元))"
    r"(?:\s*(?:[/／]|每|一)\s*(?:[A-Za-z]+|人次|小时|个月|[人位杯件份次月年天晚瓶箱套]))?",
    re.IGNORECASE,
)


def overlaps(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def check_copy(originals, lines, regions):
    """Match adjacent lines to one source field at a time, before writing the SVG."""
    remaining = iter(lines)
    prices = {}
    for index, source in enumerate(originals, 1):
        amounts = list(PRICE.finditer(source))
        offset = 0
        while offset < len(source):
            line = next(remaining, None)
            if line is None or not source.startswith(line[0], offset):
                raise ValueError(f"第 {index} 条原文不符，检查文字、顺序或跨条拼接")
            text, rect = line
            if regions:
                left, top, right, bottom = regions[index]
                if not (left <= rect[0] and top <= rect[1] and rect[2] <= right and rect[3] <= bottom):
                    raise ValueError(f"第 {index} 条原文的文字层超出指定分组区域")
            end = offset + len(text)
            for amount in amounts:
                if amount.start() < end < amount.end():
                    raise ValueError(f"第 {index} 条原文的金额与计价单位不能拆行")
                if offset <= amount.start() < end:
                    prices.setdefault(regions.get(index), []).append(rect)
            offset = end
    if next(remaining, None) is not None:
        raise ValueError("文字层超出原文条数")
    # Prices sharing an area (including an unspecified one) have no independent anchors.
    for boxes in prices.values():
        for previous, current in zip(boxes, boxes[1:]):
            if current[3] <= previous[1] or (current[1] < previous[3] and current[2] <= previous[0]):
                raise ValueError("价格位置与原文阅读顺序相反，请核对商品或用 --regions 细分区域")
    return any(len(boxes) > 1 for boxes in prices.values())


def proof(args):
    data, originals = load(args.input), load(args.copy)
    if not isinstance(data, dict) or "error" in data:
        raise ValueError("需要完整排样对象，无法导出错误结果")
    if not isinstance(originals, list) or not originals or not all(
        isinstance(item, str) and item.strip() for item in originals
    ):
        raise ValueError("原文须为非空字符串数组")
    width, height = data.get("width"), data.get("height")
    if not all(type(n) is int and 1 <= n <= 32768 for n in (width, height)):
        raise ValueError("画布宽高须为 1 到 32768 的整数")
    layers, avoid = data.get("layers"), data.get("avoid")
    if not isinstance(layers, list) or not 1 <= len(layers) <= 24:
        raise ValueError("需要 1 到 24 个文字层")
    if len(originals) > len(layers) or sum(map(len, originals)) > 500 * len(layers):
        raise ValueError("现有图层不足以容纳逐条原文")
    if not isinstance(avoid, list) or len(avoid) > 64:
        raise ValueError("avoid 应为数组，最多 64 个禁入框")

    def box(rect):
        if not isinstance(rect, list) or len(rect) != 4 or not all(
            type(n) in (int, float) and 0 <= n <= 32768 for n in rect
        ):
            raise ValueError("坐标须为四个有效的非负数")
        x, y, w, h = rect
        if w <= 0 or h <= 0 or x + w > width or y + h > height:
            raise ValueError(f"无效或越界的框 {rect}")
        return x, y, x + w, y + h

    groups, regions = [], {}
    if args.regions:
        groups = load(args.regions)
        if not isinstance(groups, list) or not 1 <= len(groups) <= len(originals):
            raise ValueError("分组区域须为非空数组，组数不能超过原文条数")
        for group in groups:
            if not isinstance(group, dict) or set(group) != {"items", "box"}:
                raise ValueError("每个分组需要 items 和 box")
            area = box(group["box"])
            if any(overlaps(area, other) for other in regions.values()):
                raise ValueError("分组区域不能相交")
            items = group["items"]
            if not isinstance(items, list) or not items:
                raise ValueError("items 须为非空原文序号数组")
            for index in items:
                if type(index) is not int or not 1 <= index <= len(originals) or index in regions:
                    raise ValueError("分组原文序号须从 1 开始，不能重复或越界")
                regions[index] = area
        if len(regions) != len(originals):
            raise ValueError("分组区域必须覆盖每条原文")

    used = [box(rect) for rect in avoid]
    paper = luminance(data.get("background"))
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                     height=str(height), viewBox=f"0 0 {width} {height}")
    ET.SubElement(svg, "rect", width="100%", height="100%", fill=data["background"])
    lines, faint = [], []
    for i, layer in enumerate(layers, 1):
        if not isinstance(layer, dict):
            raise ValueError(f"第 {i} 层须为对象")
        text, size, color = layer.get("text"), layer.get("size"), layer.get("color")
        if (not isinstance(text, str) or not text.strip() or len(text) > 500
                or re.search(r"[\x00-\x1f\x85\u2028\u2029\ud800-\udfff\ufffe\uffff]", text)):
            raise ValueError(f"第 {i} 层需要单行有效文字，最多 500 字符")
        if type(size) not in (int, float) or not 1 <= size <= 32768:
            raise ValueError(f"第 {i} 层字号无效")
        ink = luminance(color)
        if color.lower() == data["background"].lower():
            raise ValueError(f"第 {i} 层与底色相同")
        if contrast(ink, paper) < 4.5:
            faint.append(i)
        rect = box([layer.get("x"), layer.get("y"), layer.get("w"), size * 1.2])
        if any(overlaps(rect, other) for other in used):
            raise ValueError(f"第 {i} 层与文字或禁入框相交")
        if 1.05 * estimate(text, size) > layer["w"] + 1e-6:
            raise ValueError(f"第 {i} 层估算字宽超限，请扩框或按语义拆行")
        used.append(rect)
        lines.append((text, rect))
        ET.SubElement(svg, "text", {
            "id": f"line-{i}", "xml:space": "preserve", "x": str(rect[0]), "y": str(rect[1]),
            "dominant-baseline": "text-before-edge", "font-family": "sans-serif",
            "font-weight": "600", "font-size": str(size), "fill": color,
        }).text = text
    needs_group_review = check_copy(originals, lines, regions)
    if args.output.suffix.lower() != ".svg":
        raise ValueError("请指定新的 .svg 输出文件")
    payload = ET.tostring(svg, encoding="utf-8", xml_declaration=True)
    with args.output.open("xb") as target:
        target.write(payload)
    return dict(svg=str(args.output), layers=len(lines), contrast_below_4_5=faint,
                regions_checked=len(groups), needs_group_review=needs_group_review)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    colors = commands.add_parser("palette", help="检查底色、近似复用和文字对比度")
    colors.add_argument("--base", required=True, help="实际底色 #RRGGBB")
    colors.add_argument("--ink", required=True, help="前景文字 #RRGGBB")
    colors.add_argument("--previous", action="append", default=[], help="用于比较的底色，可重复")
    row = commands.add_parser("row", help="估算标题与预留栏并排所需宽度")
    grid = commands.add_parser("grid", help="计算列宽和跨列宽并反算总宽")
    for group in (row, grid):
        for field in ("width", "left", "right", "gap"):
            group.add_argument("--" + field, type=float, required=True)
    row.add_argument("--reserved", type=float, required=True)
    row.add_argument("--text", required=True)
    row.add_argument("--size", type=float, required=True)
    grid.add_argument("--columns", type=int, required=True)
    grid.add_argument("--span", type=int, required=True)
    export = commands.add_parser("proof", help="核对原文和几何边界，输出可编辑 SVG")
    export.add_argument("--regions", type=Path, help="独立的原文分组与允许区域 JSON")
    for name in ("input", "copy", "output"):
        export.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        run = {"row": measure, "grid": measure, "palette": palette, "proof": proof}
        result = run[args.command](args)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError, OverflowError) as error:
        sys.exit(f"{args.command} 失败 — {error}")


if __name__ == "__main__":
    main()
