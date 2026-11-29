# minorun-marp-skill

登壇スライドを Marp で作るときの、ストーリー・文言・図・余白の型をまとめたスキルです。Claude Code などのAIエージェントに読ませる形にしてあり、人が読んでもそのまま使えます。

AIにスライドを書かせると、体裁は整うのに話が薄くなりがちです。作者の [@minorun365](https://x.com/minorun365) が自分の登壇資料を作るなかでエージェントへ繰り返し伝えてきた直し方を、規則と検査スクリプト、2つのテーマにしました。

<picture>
  <source media="(max-width: 767px)" srcset="examples/sample/preview-sp.png">
  <img src="examples/sample/preview.png" alt="淡色テーマの見本デッキ">
</picture>

## 中身

| 場所 | 内容 |
|---|---|
| `skills/minorun-marp` | スキル本体。入口の `SKILL.md` に毎回守ることと着手の順序があり、作業に応じて `references/` の9ファイルを開く |
| `theme/minorun-glass.css` | 淡いターコイズの地にガラスのカードを重ねたテーマ。新しいデッキの既定 |
| `theme/minorun-dark.css` | 黒地にシアンのテーマ |
| `tools/` | 書き出したPDF・原稿・SVGを実測する検査スクリプトと、まとめて流す `check-all.py` |
| `examples/` | `sample` は淡色、`sample-dark` は黒地の見本デッキ。`broken` は検査が反応することを確かめるために、わざと崩した版 |

`references/` は、ストーリー、文言、過去のデッキからの組み方と直し方、図と挿絵、講義とハンズオン、尺の見積り、余白と検査、2つのテーマの使い方に分かれています。

<picture>
  <source media="(max-width: 767px)" srcset="examples/sample-dark/preview-sp.png">
  <img src="examples/sample-dark/preview.png" alt="黒地テーマの見本デッキ">
</picture>

## 入れ方

Claude デスクトップアプリの「Code」タブか Claude Code で、このURLを渡して頼むだけです。

> https://github.com/minorun365/minorun-marp-skill のスキルを入れて

入れ終わったら新しいセッションを始め、「勉強会の20分のスライドを作って」のように頼めば使えます。新しい版が出たときは「minorun-marp-skill を最新にして」で更新できます。

## インストールを頼まれた Claude へ

この節は Claude が読むための手順です。自分で入れる場合も、この順に進められます。

1. リポジトリを `~/.claude/skill-repos/minorun-marp-skill` へ置く。無ければ `git clone` し、あれば `git pull` する
2. `skills/minorun-marp` を `~/.claude/skills/` へコピーする。同じ名前があれば上書きする
3. 以前の版で入れた `~/.claude/skills/slide-story`・`slide-figures`・`slide-design-dark` が残っていたら、いまの `minorun-marp` に統合されたことをユーザーに伝え、了承を得てから消す。3つとも、このリポジトリから入れたものかを `SKILL.md` の中身で確かめてから消す
4. 書き出しと検査に使うツールが入っているか確かめ、無いものを入れる。必要なのは [Marp CLI](https://github.com/marp-team/marp-cli)、Google Chrome、poppler、mupdf-tools、Python 3、Pillow で、Marp CLI は `npm i -g @marp-team/marp-cli`、poppler と mupdf-tools は macOS なら `brew install poppler mupdf-tools` で入れられる。`.mjs` の検査は Marp CLI 同梱の puppeteer-core を使うので、場所が違う環境では `MARP_NODE_MODULES` と `CHROME_PATH` で指定する
5. 結果は、コマンドを見せずに、何が使えるようになったかと頼み方の例を平易な言葉で伝える

スライドを作るときは、`~/.claude/skill-repos/minorun-marp-skill` から `theme/` と `tools/` を作業フォルダへ並べてコピーして使う。

```bash
python3 tools/check-all.py deck.md --all
```

`check-all.py` は、原稿の `theme:` に合うテーマで PDF を書き出し、検査を並列に流します。検査の一覧と1本ずつの使い方は [`skills/minorun-marp/references/inspection.md`](skills/minorun-marp/references/inspection.md) にあります。

## 発表するとき

書き出した PDF をそのまま映せます。発表者用の画面や残り時間の表示がほしいときは、Marp の原稿から発表用HTMLを作る [presenter](https://github.com/minorun365/presenter) を使えます。

## フォント

淡色のテーマは、見出しに macOS 付属の凸版文久見出しゴシック、本文に有償の筑紫A丸ゴシックを第一候補にしています。無い環境では、ヒラギノか、Web フォントの Zen Kaku Gothic New と Zen Maru Gothic で表示されます。黒地のテーマは丸ゴシック系を想定していて、Zen Maru Gothic を入れておくと揃います。どちらも、作者が公開している登壇資料とは字形が少し違って見えることがあります。

## 挿絵について

作者のスライドには「いらすとや」の挿絵がよく登場します。画像はこのリポジトリに同梱していないため、見本デッキを書き出す前に取得する必要があります。利用条件は各自で確かめてください。

```bash
sh examples/sample/fetch-illustrations.sh
sh examples/sample-dark/fetch-illustrations.sh
```

## License

Apache License 2.0. Copyright 2026 Minoru Onda

見本デッキの一覧画像に写っている挿絵は「いらすとや」の著作物で、このライセンスの対象外です。
