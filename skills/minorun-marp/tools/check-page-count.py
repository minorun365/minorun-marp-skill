#!/usr/bin/env python3
"""原稿の区切り（---）の数と、書き出したPDFのページ数が合うかを確かめる。

画像や文の行の直後に空行なしで `---` を置くと、Marp はそれを区切りではなく見出し（setext の h2）として読み、
次のページが前のページへくっついて1ページ消える。ほかの検査はくっついた後のPDFを見るので気づけない。

    python3 tools/check-page-count.py deck.md deck.pdf

合わなければ終了コード1を返す。
"""
import re
import subprocess
import sys
from pathlib import Path

if len(sys.argv) != 3:
    print(__doc__)
    sys.exit(2)
md, pdf = Path(sys.argv[1]), Path(sys.argv[2])
text = md.read_text(encoding="utf-8")
body = text.split("---", 2)[-1] if text.startswith("---") else text
body = re.sub(r"^```.*?^```", "", body, flags=re.S | re.M)  # コードブロックの中の --- は区切りではない
want = len(re.findall(r"^---\s*$", body, re.M)) + 1
info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
got = int(re.search(r"Pages:\s+(\d+)", info).group(1))
lines = text.splitlines()
bad = [i + 1 for i, line in enumerate(lines)
       if re.fullmatch(r"---\s*", line) and i > 6 and lines[i - 1].strip()]
if want == got and not bad:
    print(f"OK: 原稿 {want} ページ・PDF {got} ページ")
    sys.exit(0)
print(f"NG: 原稿の区切りは {want} ページ分、PDF は {got} ページ")
for n in bad:
    print(f"  {n} 行目の --- の直前に空行が無い（見出しとして読まれ、次のページがくっつく）")
sys.exit(1)
