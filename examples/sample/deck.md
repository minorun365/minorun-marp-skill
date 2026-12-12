---
marp: true
lang: ja
paginate: true
theme: minorun-glass
---

<!-- _class: top -->
<!-- _paginate: false -->

## Sample Deck

# AIに作らせたスライドが<br>なぜか薄くなる問題

サンプルデッキ

---

<!-- _class: crosshead -->
<!-- _paginate: false -->

# AIに資料づくり、<br>頼んでますか？

---

# こうなりがち

<img src="./images/irasutoya-complex-slide.png" class="ill">

勉強会の資料をAIに頼むと、だいたいこう仕上がります。

- 全ページが同じ形のカード3枚
- 見出しが全部同じ長さの体言止め
- 図の文字が小さくて読めない

---

<!-- _class: crosshead -->
<!-- _paginate: false -->

# じゃあ、<br>どこを直せばいいの？

---

# 直すのは3か所だけ

話、書き出し、確認の3か所を、この順番で直します。

<div class="flow">
<div><img src="./images/irasutoya-whiteboard.png"><b>話の順番を決める</b><span>聞き手の疑問の順に<br>1枚ずつ開く</span></div>
<div><img src="./images/irasutoya-ruler.png"><b>余白を測る</b><span>目分量で置かず<br>数字で決める</span></div>
<div><img src="./images/irasutoya-magnifier.png"><b>全ページを見る</b><span>検査のあとに<br>自分の目で確かめる</span></div>
</div>

---

# 聞き手の疑問の順に話す

スライドの枚数より先に、話の順番を決めます。

- 概念の定義から始めない
- 中扉には聞き手の心の声を書く
- 答えは先に出さず1枚ずつ開く

<p class="point"><mark>アジェンダも、まとめも作りません</mark></p>

---

# 見た目は目分量で決めない

測った数字が、そのまま**直す量**になります。

| 測るもの | 使う検査 | 下限 |
|---|---|---|
| 図の中の文字 | check-figure-text | 16pt |
| 文字と箱の縁 | check-svg-box-fit | 14px |
| 物と前後の文字 | check-object-balance | 36px |

---

# エージェントにはこう頼む

検査の名前まで指定しなくても、スキルが手順を知っています。

<div class="prompt">勉強会の20分のスライドを作ってください。<br>聞き手は、AIを使い始めたばかりのエンジニアです。</div>

---

# 準備は3ステップ

スキルを入れたら、あとは聞き手と尺を伝えるだけです。

<div class="steps">
<div><b>01</b><span>スキルを<br>入れる</span></div>
<div><b>02</b><span>聞き手と尺を<br>伝える</span></div>
<div><b>03</b><span>検査して<br>目で見る</span></div>
</div>

---

# 検査はまとめて1回で

書き出しと検査は、**1つのコマンド**で並列に流れます。

```bash
python3 tools/check-all.py deck.md --all
```

---

<!-- _class: feature -->

# 後ろの席からも読める！

<img src="./images/irasutoya-applause.png" class="feat">

図の中の文字は<br><mark>16pt以上かを機械で確かめます</mark>。

---

<!-- _class: crosshead -->
<!-- _paginate: false -->

# まずは手元の1本を<br>測ってみませんか？

---

<!-- _class: end -->
<!-- _paginate: false -->

# Thank you!

サンプルデッキ
