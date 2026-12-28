#!/usr/bin/env python3
"""Compare local chapter revisions. The generated inventory contains no prose."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def read_text(path):
    # Normalize BOM and line endings only. Spaces and punctuation can matter.
    return path.read_text(encoding="utf-8-sig")


def fingerprint(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def label(value):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError("请提供非空且无控制字符的作品和章节标识")
    return value.strip()


def entry(key, title, body):
    if not isinstance(title, str):
        raise ValueError("标题字段必须是文本")
    return dict(id=label(key), heading=fingerprint(title), body=fingerprint(body),
                blank=not bool(body.strip()))


def from_catalog(path):
    rows = json.loads(read_text(path))
    if not isinstance(rows, list):
        raise ValueError("清单应为按阅读顺序排列的数组")
    root = path.resolve().parent
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("file"), str):
            raise ValueError("每行均需提供 id 和 file")
        name = Path(row["file"])
        target = (root / name).resolve()
        if name.anchor or root not in target.parents or target == path.resolve():
            raise ValueError("章节须为清单目录内的相对文件")
        yield entry(row.get("id"), row.get("title", ""), read_text(target))


def from_export(path, pattern):
    if not pattern:
        raise ValueError("单文件需要 --heading，并用 (?P<id>...) 捕获稳定标识")
    header = re.compile(pattern)
    if "id" not in header.groupindex:
        raise ValueError("标题规则缺少命名组 id")
    key = None
    title = ""
    lines = []
    for line in read_text(path).splitlines(keepends=True):
        match = header.fullmatch(line.rstrip("\n"))
        if match is None:
            lines.append(line)
            continue
        if key is not None:
            yield entry(key, title, "".join(lines))
        elif "".join(lines).strip():
            raise ValueError("首个标题前存在未归类文本，请检查标题或将前言独立编目")
        key = label(match.group("id"))
        title = match.group(0)
        lines = []
    if key is not None:
        yield entry(key, title, "".join(lines))


def validate(data):
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("不支持的清单格式")
    label(data.get("book"))
    rows = data.get("chapters")
    if not isinstance(rows, list) or not rows:
        raise ValueError("没有找到章节，请核对输入与标题规则")
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("blank"), bool):
            raise ValueError("章节记录不完整")
        key = label(row.get("id"))
        if key in seen or row["id"] != key:
            raise ValueError("标识重复或含多余空白，请核对跨卷重号和标题误匹配")
        seen.add(key)
        for field in ("heading", "body"):
            if not re.fullmatch("[a-f0-9]{64}", str(row.get(field, ""))):
                raise ValueError("指纹不完整，请重建清单")
    return data


def snapshot(args):
    if args.catalog and args.heading is not None:
        raise ValueError("--heading 只用于单文件")
    chapters = from_catalog(args.catalog) if args.catalog else from_export(args.text, args.heading)
    data = validate(dict(version=1, book=label(args.book), chapters=list(chapters)))
    # Exclusive creation protects manuscripts and earlier inventories.
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(data, output, ensure_ascii=False, indent=2)
        output.write("\n")
    return {"count": len(data["chapters"]),
            "blank": [r["id"] for r in data["chapters"] if r["blank"]]}


def compare(old, new):
    validate(old)
    validate(new)
    if old["book"] != new["book"]:
        raise ValueError("作品或分支标识不一致，停止比较")
    before = {r["id"]: r for r in old["chapters"]}
    after = {r["id"]: r for r in new["chapters"]}
    old_common = [k for k in before if k in after]
    new_common = [k for k in after if k in before]
    added = [k for k in after if k not in before]
    missing = [k for k in before if k not in after]
    by_body = {}
    for key in missing:
        if not before[key]["blank"]:
            by_body.setdefault(before[key]["body"], []).append(key)
    return {
        "added": added,
        "missing": missing,
        "body_changed": [k for k in new_common if before[k]["body"] != after[k]["body"]],
        "heading_changed": [k for k in new_common if before[k]["heading"] != after[k]["heading"]],
        "order_changed": old_common != new_common,
        "order_review": [b for a, b in zip(old_common, new_common) if a != b],
        "blank": [k for k in after if after[k]["blank"]],
        "possible_id_changes": [
            {"new": k, "old_candidates": by_body[after[k]["body"]]}
            for k in added if not after[k]["blank"] and after[k]["body"] in by_body
        ],
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("snapshot", help="只读章稿，为本次导出新建独立清单")
    scan.add_argument("--book", required=True, help="书与分支共用的稳定标识")
    source = scan.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", type=Path)
    source.add_argument("--catalog", type=Path)
    scan.add_argument("--heading", help="单行完整标题的正则表达式，须包含命名组 id")
    scan.add_argument("--out", type=Path, required=True)
    diff = sub.add_parser("diff", help="对比两个版本，未核读正文含义")
    diff.add_argument("before", type=Path)
    diff.add_argument("after", type=Path)
    args = cli.parse_args()
    try:
        if args.command == "snapshot":
            result = snapshot(args)
        else:
            result = compare(json.loads(read_text(args.before)), json.loads(read_text(args.after)))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except FileExistsError:
        cli.error("目标已存在，请为本次清单选择新文件名")
    except (OSError, ValueError, re.error) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
