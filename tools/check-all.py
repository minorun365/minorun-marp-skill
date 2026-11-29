#!/usr/bin/env python3
"""デッキを PDF に書き出し、テーマに合う検査をまとめて並列に流す。

    python3 tools/check-all.py deck.md            # 書き換えたスライドの文と、全ページの見た目
    python3 tools/check-all.py deck.md --all      # 新しいデッキ。文の検査も全スライドにかける

テーマは原稿の `theme:` から、このスクリプトの隣の ../theme/<名前>.css を引く。
結果は検査ごとに OK / NG を並べ、NG の出力だけを続けて出す。1本でも NG なら終了コード1を返す。
書き出した PDF（deck.pdf）は検査用で、原稿の隣に残る。

機械の検査が測るのは、描かれた要素だけである。全部 OK でも、全ページを画像にして目で見る。
"""
from __future__ import annotations

import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def theme_css(md: Path) -> Path:
    m = re.search(r"^theme:\s*([\w-]+)", md.read_text(encoding="utf-8"), re.M)
    if not m:
        sys.exit("原稿のフロントマターに theme: がありません")
    css = TOOLS.parent / "theme" / f"{m.group(1)}.css"
    if not css.is_file():
        sys.exit(f"テーマが見つかりません: {css}")
    return css


def jobs(md: Path, pdf: Path, theme: str, all_slides: bool) -> list[tuple[str, list[str]]]:
    py = [sys.executable]
    smell = py + [str(TOOLS / "check-ai-smell.py"), str(md)] + (["--all"] if all_slides else [])
    out = [
        ("文の型", smell),
        ("リード文", py + [str(TOOLS / "check-lead-text.py"), str(md)]),
        ("表の前後の間隔", py + [str(TOOLS / "check-table-margin.py"), str(md)]),
        ("吹き出しのしっぽ", py + [str(TOOLS / "check-bubble-tails.py"), str(md)]),
        ("構成図の台紙とアイコン", py + [str(TOOLS / "check-cloud-icons.py"), str(md)]),
        ("物の前後の余白", ["node", str(TOOLS / "check-object-balance.mjs"), str(md)]),
        ("改行", py + [str(TOOLS / "check-line-breaks.py"), str(pdf)]),
    ]
    svgs = [str(p) for p in sorted((md.parent / "images").glob("*.svg"))]
    if svgs:
        out += [
            ("SVGの文字と箱", ["node", str(TOOLS / "check-svg-box-fit.mjs"), *svgs]),
            ("SVGの間隔", ["node", str(TOOLS / "check-svg-spacing.mjs"), *svgs]),
        ]
    if theme == "minorun-dark":
        out += [
            ("図の中の文字", py + [str(TOOLS / "check-figure-text.py"), str(pdf)]),
            ("黒地の下端と右端", py + [str(TOOLS / "check-dark-margins.py"), str(pdf)]),
            ("黒地の縦の間隔", py + [str(TOOLS / "check-dark-gaps.py"), str(pdf)]),
        ]
        if svgs:
            out.append(("SVGの明度比", ["node", str(TOOLS / "check-svg-contrast.mjs"), *svgs]))
    return out


def run(job: tuple[str, list[str]]) -> tuple[str, int, str, float]:
    name, cmd = job
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    return name, r.returncode, (r.stdout + r.stderr).strip(), time.time() - t


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    md = Path(args[0]).resolve()
    css = theme_css(md)
    pdf = md.with_suffix(".pdf")
    t0 = time.time()
    r = subprocess.run(["marp", "--no-stdin", "--pdf", "--html", "--theme", str(css), "--allow-local-files",
                        str(md), "-o", str(pdf)], capture_output=True, text=True)
    if r.returncode != 0 or not pdf.is_file():
        print(r.stdout + r.stderr)
        print("marp の書き出しに失敗しました")
        return 1
    print(f"PDF を書き出しました（{time.time() - t0:.0f}秒）: {pdf.name}")
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(run, jobs(md, pdf, css.stem, "--all" in sys.argv)))
    for name, rc, _, sec in results:
        print(f"  {'NG' if rc else 'OK'}  {name}（{sec:.1f}秒）")
    bad = [(n, o) for n, rc, o, _ in results if rc]
    for name, out in bad:
        print(f"\n── NG {name}\n{out[-4000:]}")
    print(f"\n検査 {len(results)}本、NG {len(bad)}本" if bad else f"\n検査 {len(results)}本、すべて OK。続けて全ページを画像で見る")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
