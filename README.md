# minorun-marp-skill

登壇スライドを Marp で作るときのストーリー・文言・図・余白の決まりをまとめたスキルです。Claude Code などのAIエージェントに読ませるために書いていますが、人が手順書として読んでも使えます。

AIにスライドを書かせると、見た目は整っても話の中身が薄くなることが多いです。作者の [@minorun365](https://x.com/minorun365) が自分の登壇資料を作りながらエージェントに何度も出してきた指示を、規則・検査スクリプト・テーマにまとめました。

<picture>
  <source media="(max-width: 767px)" srcset="examples/sample/preview-sp.png">
  <img src="examples/sample/preview.png" alt="見本デッキ">
</picture>

## ファイル構成

| 場所 | 内容 |
|---|---|
| `skills/minorun-marp` | スキル本体。`SKILL.md` に毎回守ることと作業の順序を書き、作業に応じて `references/` の9ファイルを読み分ける |
| `theme/minorun-glass.css` | 淡いターコイズの背景に、すりガラス風の半透明のカードを重ねたテーマ |
| `tools/` | 書き出したPDF・原稿・SVGを実測する検査スクリプトと、まとめて流す `check-all.py` |
| `examples/` | `sample` は見本デッキ。`broken` は検査が反応するかを確認するための、わざと崩したデッキ |

`references/` は、ストーリー、文言、過去のデッキからの組み方と直し方、図と挿絵、講義とハンズオン、尺の見積り、余白と検査、テーマの使い方に分かれています。

## インストール

Claude デスクトップアプリの「Code」タブか Claude Code で、このURLを渡して頼めばインストールできます。

> https://github.com/minorun365/minorun-marp-skill のスキルを入れて

入れ終わったら新しいセッションを始め、「勉強会の20分のスライドを作って」のように頼めば使えます。新しいバージョンが出たときは「minorun-marp-skill を最新にして」で更新できます。

## インストールを頼まれた Claude へ

この節は Claude が読むための手順です。自分で入れる場合も、この順に進められます。

1. リポジトリを `~/.claude/skill-repos/minorun-marp-skill` へ置く。無ければ `git clone` し、あれば `git pull` する
2. `skills/minorun-marp` を `~/.claude/skills/` へコピーする。同じ名前があれば上書きする
3. 以前のバージョンで入れた `~/.claude/skills/slide-story`・`slide-figures`・`slide-design-dark` が残っていたら、いまの `minorun-marp` に統合されたことをユーザーに伝え、了承を得てから消す。3つとも、このリポジトリから入れたものかを `SKILL.md` の中身で確認してから消す
4. 書き出しと検査に使うツールが入っているか確認し、無いものを入れる。必要なのは [Marp CLI](https://github.com/marp-team/marp-cli)、Google Chrome、poppler、mupdf-tools、Python 3、Pillow で、Marp CLI は `npm i -g @marp-team/marp-cli`、poppler と mupdf-tools は macOS なら `brew install poppler mupdf-tools` で入れられる。`.mjs` の検査は Marp CLI 同梱の puppeteer-core を使うので、場所が違う環境では `MARP_NODE_MODULES` と `CHROME_PATH` で指定する
5. 結果は、コマンドを見せずに、何が使えるようになったかと頼み方の例を平易な言葉で伝える

スライドを作るときは、`~/.claude/skill-repos/minorun-marp-skill` から `theme/` と `tools/` を作業フォルダへ並べてコピーして使う。

```bash
python3 tools/check-all.py deck.md --all
```

`check-all.py` は、原稿の `theme:` に合うテーマで PDF を書き出し、検査を並列に実行します。検査の一覧と1本ずつの使い方は [`skills/minorun-marp/references/inspection.md`](skills/minorun-marp/references/inspection.md) にあります。

## 発表

書き出した PDF をそのまま映せます。発表者用の画面や残り時間の表示がほしいときは、Marp の原稿から発表用HTMLを作る [presenter](https://github.com/minorun365/presenter) を使えます。

## フォント

テーマは見出しに macOS 付属の凸版文久見出しゴシック、本文に有償の筑紫A丸ゴシックを第一候補にしています。無い環境では、ヒラギノか、Web フォントの Zen Kaku Gothic New と Zen Maru Gothic で表示されます。作者が公開している登壇資料とは字形が少し違って見えることがあります。

## 挿絵

見本デッキは「いらすとや」の挿絵を使っています。画像はこのリポジトリに含めていないので、書き出す前に次のスクリプトで取得してください。利用条件は各自で確認してください。

```bash
sh examples/sample/fetch-illustrations.sh
```

## License

Apache License 2.0. Copyright 2026 Minoru Onda

見本デッキの一覧画像に写っている挿絵は「いらすとや」の著作物で、このライセンスの対象外です。
