#!/usr/bin/env python3
"""構成図の置き方を調べる。①台紙を付けていないか ②クラウドの解説なのに公式アイコンの図が無くないか。

    python3 tools/check-cloud-icons.py deck.md

① 構成図はスライドの地へ直接置く。影と角丸の台紙（class に shot）に載せた図、白い地を敷いた SVG、
   透明の層を持たない PNG・JPEG の構成図を NG にする。台紙を付けてよいのは、アプリの画面の
   スクリーンショットだけ。構成図かどうかはファイル名（arch / diagram / 構成 など）で見分ける。
② 本文にクラウドのサービス名が出てくるスライドが8枚以上あるのに、デッキが参照する画像のどこにも
   公式サービスアイコン（AWS のアイコン一式なら Arch_* / Res_*、または SVG に埋め込んだ画像）が
   無ければ NG にする。サービス名の一覧は SERVICES を自分のデッキに合わせて足す。

透明の層の有無は Pillow があれば Pillow で、無ければ macOS の sips で見る。どちらも無ければ飛ばす。
"""
import re
import subprocess
import sys
from pathlib import Path

SERVICES = re.compile(
    r"\b(Bedrock|AgentCore|Lambda|S3|DynamoDB|Cognito|CloudFront|API Gateway|ECS|EC2|Aurora|SageMaker|"
    r"Azure Functions|Cosmos DB|Blob Storage|Cloud Run|BigQuery|Cloud Storage)\b")
DIAGRAM_NAME = re.compile(r"(arch|architecture|diagram|構成|flow|overview)", re.I)
# 画像（PNG・JPEG）は画面のスクリーンショットと見分けるため、flow・overview を外した名前だけで構成図とみなす
RASTER_DIAGRAM = re.compile(r"(arch|diagram|構成)", re.I)
WHITE_GROUND = re.compile(r'<rect width="[^"]+" height="[^"]+" fill="#(?:fff|ffffff)"\s*/>', re.I)


def has_alpha(f: Path) -> bool | None:
    try:
        from PIL import Image
        with Image.open(f) as im:
            return im.mode in ("RGBA", "LA") or "transparency" in im.info
    except ImportError:
        pass
    try:
        out = subprocess.run(["sips", "-g", "hasAlpha", str(f)], capture_output=True, text=True).stdout
    except FileNotFoundError:
        return None
    return "hasAlpha: yes" in out


def check_backing(md: Path, text: str) -> int:
    bad = []
    for cls, src in re.findall(r'<img[^>]*class="([^"]*)"[^>]*src="\./images/([^"]+)"', text):
        if "shot" in cls.split() and (src.endswith(".svg") or DIAGRAM_NAME.search(src)):
            bad.append(f"{src}: 構成図に台紙（class の shot）が付いている")
    for src in sorted(set(re.findall(r"\./images/([^)\"'\s]+\.svg)", text))):
        f = md.parent / "images" / src
        if f.exists() and WHITE_GROUND.search(f.read_text(encoding="utf-8", errors="ignore")):
            bad.append(f"{src}: SVG に白い地が敷いてある")
    for src in sorted(set(re.findall(r"\./images/([^)\"'\s]+\.(?:png|jpe?g))", text, re.I))):
        f = md.parent / "images" / src
        if f.exists() and RASTER_DIAGRAM.search(src) and has_alpha(f) is False:
            bad.append(f"{src}: 構成図の画像に透明の地が無い（白い地ごと貼っている）")
    for b in bad:
        print(f"NG {b}")
    if bad:
        print("   構成図は透明の地で書き出してスライドへ直接置く。台紙はアプリの画面のスクリーンショットだけ")
    return len(bad)


def check_icons(md: Path, text: str) -> int:
    hits = sum(1 for s in re.split(r"\n---\n", text) if SERVICES.search(s))
    if hits < 8:
        return 0
    if re.search(r"(Arch|Res)_[A-Za-z0-9-]+", text):
        return 0
    for name in set(re.findall(r"\./images/([^)\"'\s]+\.svg)", text)):
        f = md.parent / "images" / name
        if not f.exists():
            continue
        body = f.read_text(encoding="utf-8", errors="ignore")
        # SVG に埋め込んだ公式アイコンは base64 になり、Arch_ の名前は残らない
        if re.search(r"(Arch|Res)_[A-Za-z0-9-]+", body) or "image/svg+xml;base64" in body:
            return 0
    print(f"NG クラウドのサービス名が出てくるスライドが {hits} 枚あるのに、公式サービスアイコンを使った図が1枚もありません")
    print("   構成図は名前の箱ではなく、提供元が配っている公式のアイコンで描く")
    return 1


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    md = Path(sys.argv[1])
    text = md.read_text(encoding="utf-8")
    ng = check_backing(md, text) + check_icons(md, text)
    if not ng:
        print("OK: 構成図の台紙・公式アイコンの問題はありません")
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main())
