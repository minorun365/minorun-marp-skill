#!/usr/bin/env python3
"""強調（**太字**、<mark>、<strong>）の量を数える。

使い方: python3 tools/check-emphasis.py deck.md

止める条件（どれか）:
  - 1枚の本文スライドに強調が2か所以上ある
  - 強調のある本文スライドが、本文スライドの 25% に届かない（2〜3枚に1か所が目安）
  - 強調のある本文スライドが 60% を超える（どこも強調すると、どこも目立たない）

上限だけを測ると、強調が1か所も無いデッキがそのまま通ってしまうので、下限も見る。

相手へ映してそのまま送る提案・報告のデッキ（本文に <!-- audience: client --> と書いたデッキ）は逆で、
太字・<strong>・<mark> を1か所も置かない。登壇と違い、色の付いた太字が並ぶとくだけすぎて見えるため。
NG が1件でもあれば終了コード1を返す。
"""
import re
import sys
from pathlib import Path

SKIP = re.compile(r"_class:\s*[^>]*\b(crosshead|top|profile|end|title|feature)\b")
LOW, HIGH = 0.25, 0.60


def slides(text: str) -> list[str]:
    body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    return re.split(r"\n---\n", body)


def count(block: str) -> int:
    b = re.sub(r"```.*?```", "", block, flags=re.S)
    b = re.sub(r"<style.*?</style>", "", b, flags=re.S)
    b = re.sub(r"<!--.*?-->", "", b, flags=re.S)
    b = "\n".join(line for line in b.splitlines() if not line.startswith("#"))
    return len(re.findall(r"\*\*[^*\n]+\*\*", b)) + len(re.findall(r"<mark>|<strong>", b))


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    md = Path(sys.argv[1])
    text = md.read_text(encoding="utf-8")
    rows = []
    for i, b in enumerate(slides(text), 1):
        if SKIP.search(b) or not re.search(r"^#{1,2} ", b, re.M):
            continue
        rows.append((i, re.search(r"^#{1,2} (.+)$", b, re.M).group(1).strip(), count(b)))
    if "<!-- audience: client -->" in text:
        bad = [r for r in rows if r[2]]
        for i, h, n in bad:
            print(f"NG p{i:>3} 相手へ送るデッキに強調が {n} か所（太字・<strong>・<mark> は使わない）  {h}")
        if not bad:
            print(f"OK 相手へ送るデッキで強調0か所（本文 {len(rows)} 枚）")
        return 1 if bad else 0
    ng = False
    for i, h, n in rows:
        if n >= 2:
            ng = True
            print(f"NG p{i:>3} 強調が {n} か所（1スライド1か所まで）  {h}")
    hit = sum(1 for r in rows if r[2])
    ratio = hit / max(len(rows), 1)
    if ratio < LOW:
        ng = True
        print(f"NG 強調のある本文スライドが {len(rows)} 枚中 {hit} 枚（{ratio:.0%}、下限 {LOW:.0%}）。"
              "各スライドの言いたいことの語句を **太字** にする")
    elif ratio > HIGH:
        ng = True
        print(f"NG 強調のある本文スライドが {len(rows)} 枚中 {hit} 枚（{ratio:.0%}、上限 {HIGH:.0%}）")
    if not ng:
        print(f"OK 強調 {hit}/{len(rows)} 枚（{ratio:.0%}）")
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main())
