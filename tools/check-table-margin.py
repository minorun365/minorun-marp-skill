#!/usr/bin/env python3
"""表の前後の間隔を、スライドごとの <style scoped> で詰めていないかを調べる。

    python3 tools/check-table-margin.py deck.md

内容を1枚に収めようとして `table { margin: 0.5em 0 0.8em; }` のように上書きすると、
本文と表がくっついて見える。収まらないときは、間隔ではなく行の高さ（td の padding）か
文字数を減らすか、スライドを分ける。問題があれば該当スライドを並べて終了コード1を返す。
"""
import re
import sys
from pathlib import Path

MIN_EM = 1.5
MIN_PX = 40  # 本文20pt前後で 1.5em がおよそ 40px


def too_small(value: str) -> bool:
    m = re.match(r"\s*(-?[\d.]+)(em|px|pt)?", value)
    if not m:
        return False
    num, unit = float(m.group(1)), m.group(2) or "px"
    if unit == "em":
        return num < MIN_EM
    if unit == "pt":
        return num * 1.333 < MIN_PX
    return num < MIN_PX


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    md = Path(sys.argv[1]).read_text(encoding="utf-8")
    slides = re.split(r"^---\s*$", md, flags=re.M)
    offset = 2 if md.startswith("---") else 0  # フロントマターの分をページ番号から引く
    bad = []
    for i, body in enumerate(slides):
        for style in re.findall(r"<style scoped>(.*?)</style>", body, flags=re.S):
            for sel, decl in re.findall(r"([^{}]+)\{([^}]*)\}", style):
                if not re.search(r"(^|[\s,])table\s*$", sel.strip()):
                    continue
                for prop, val in re.findall(r"(margin(?:-top|-bottom)?)\s*:\s*([^;]+)", decl):
                    parts = val.replace("!important", "").split()
                    if prop == "margin":
                        vertical = [parts[0], parts[2] if len(parts) > 2 else parts[0]]
                    else:
                        vertical = parts[:1]
                    if any(v != "auto" and too_small(v) for v in vertical):
                        title = re.search(r"^# (.+)$", body, flags=re.M)
                        bad.append((i - offset + 1, title.group(1) if title else "", f"{prop}: {val.strip()}"))
    if not bad:
        print("OK: 表の前後の間隔を詰める上書きはありません")
        return 0
    print("NG: 表の前後の間隔を <style scoped> で詰めています。行の高さか文字数を減らすか、スライドを分けてください")
    for n, title, rule in bad:
        print(f"  p{n:>3}  {title}  ({rule})")
    return 1


if __name__ == "__main__":
    sys.exit(main())
