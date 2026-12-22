#!/usr/bin/env python3
"""見出しの直後を、箇条書き・表・図・吹き出し・コードで始めているスライドを出す。

    python3 tools/check-lead-text.py deck.md

見出しのすぐ下に物が来ると、聞き手は何の表・何の図かを知らないまま中身を見ることになる。
何の話かを言う地の文を1〜2行置く。問題があれば該当スライドを並べて終了コード1を返す。

数えないもの
  - 表紙・中扉・自己紹介・締め・挿絵が主役のスライド（class が top / crosshead / profile / end / title / feature）
  - 見出しの無いスライド（全面の画像など）
  - 右下の挿絵（class に ill を含む img）、<style>、コメント
意図して図から始めるスライドは、本文に `<!-- lead-ok: 理由 -->` を書くと対象から外れる。
"""
import re
import sys
from pathlib import Path

SKIP_CLASS = re.compile(r"_class:\s*[^>]*\b(crosshead|top|profile|end|title|feature)\b")
OBJECT = re.compile(r"^(?:[-*+] |\d+\. |\||!\[|<div\b|<img\b|<table\b|<figure\b|<svg\b|```)")


def slides(md: str) -> list[str]:
    body = re.sub(r"\A---\n.*?\n---\n", "", md, count=1, flags=re.S)  # フロントマター
    return re.split(r"\n---\n", body)


def first_element(block: str) -> str | None:
    m = re.search(r"^# .*$", block, re.M)
    if not m:
        return None
    rest = block[m.end():]
    rest = re.sub(r"<style\b.*?</style>", "", rest, flags=re.S)
    rest = re.sub(r"<!--.*?-->", "", rest, flags=re.S)
    for line in rest.split("\n"):
        s = line.strip()
        if not s or s == "<br>":
            continue
        if re.match(r"<img\b[^>]*class=\"[^\"]*\bill\b", s):
            continue
        return s
    return ""


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    path = Path(sys.argv[1])
    ng = []
    for no, b in enumerate(slides(path.read_text(encoding="utf-8")), 1):
        if SKIP_CLASS.search(b) or "lead-ok:" in b:
            continue
        f = first_element(b)
        if not f:
            continue
        if OBJECT.match(f):
            title = re.search(r"^# (.*)$", b, re.M).group(1).replace("<br>", " ")
            ng.append(f"  p{no:>3}  {title[:30]}  先頭: {f[:40]}")
    if ng:
        print("見出しの直後がリード文ではなく、箇条書き・表・図・吹き出しで始まっています。")
        print("何の表・図かを言う地の文を1〜2行置いてください。")
        print("\n".join(ng))
        print(f"NG {len(ng)} 件")
        return 1
    print("OK: 見出しの直後はすべてリード文から始まっています")
    return 0


if __name__ == "__main__":
    sys.exit(main())
