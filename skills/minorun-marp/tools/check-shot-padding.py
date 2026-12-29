#!/usr/bin/env python3
# /// script
# dependencies = ["pillow"]
# ///
"""画面のスクショ（`![... shot ...](画像)` で置いた画像）の周りの余白を測る。

画面の一部を切り出したスクショで、中身が画像の端に貼り付いていると、スライドの上で窮屈に見える。
次のどれかに当たれば NG にする。
- 上・左・右のどれかで、地の色と違う画素が端から 16px 以内にある（要素だけを切り抜いて余白が無い）
- 下の端の4行に濃い画素（文字の色）がある（文字の途中で切っている）
下は画面が続く形で切ってよいので、文字を切っていなければ余白が無くても通す。
地の色は左上の画素で決める。

画面のスクショは代替テキストに shot を入れて置く（`![shot](images/screen.png)`）。それ以外の画像は見ない。

使い方: uv run tools/check-shot-padding.py <deck>.md
直し方: 要素の切り抜きは地の色で周りを足し（2倍の解像度で56px前後）、下で文字を切ったら文字の上の空いた行で切り直す。
"""
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops
except ImportError:  # PIL が無いときは検査を飛ばす（uv run で呼ぶと入る）
    print("SKIP check-shot-padding: PIL が無い")
    sys.exit(0)

MIN_SIDE = 16
md = Path(sys.argv[1])
text = md.read_text(encoding="utf-8")
ng = []
pages = re.split(r"^---$", text, flags=re.M)
for pno, body in enumerate(pages[2:], 1):
    for alt, src in re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", body):
        if "shot" not in alt.split():
            continue
        f = (md.parent / src).resolve()
        if not f.exists():
            continue
        im = Image.open(f).convert("RGB")
        W, H = im.size
        bg = im.getpixel((1, 1))
        diff = ImageChops.difference(im, Image.new("RGB", im.size, bg)).convert("L").point(lambda v: 255 if v > 12 else 0)
        bb = diff.getbbox()
        if not bb:
            continue
        left, top, right = bb[0], bb[1], W - bb[2]
        tight = [n for n, v in (("上", top), ("左", left), ("右", right)) if v < MIN_SIDE]
        if tight:
            ng.append(f"p{pno} {f.name}: {'・'.join(tight)}の余白が{MIN_SIDE}px未満（上{top} 左{left} 右{right}）")
        gray = im.crop((0, H - 4, W, H)).convert("L")
        if gray.getextrema()[0] < 90:
            ng.append(f"p{pno} {f.name}: 下の端で文字を切っている")

if ng:
    print("── NG check_shot_padding")
    print("\n".join(ng))
    print("❌ スクショの周りの余白が足りないスライドがあります。地の色で余白を足すか、文字の上の空いた行で切り直してください")
    sys.exit(1)
print("OK check_shot_padding")
