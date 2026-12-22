#!/bin/sh
# 見本デッキの挿絵を「いらすとや」から取得する。画像はこのリポジトリに同梱していない。
# 利用条件は https://www.irasutoya.com/p/terms.html を確かめてください。
set -e
mkdir -p "$(dirname "$0")/images"
cd "$(dirname "$0")/images"
B=https://blogger.googleusercontent.com/img/b/R29vZ2xl
# 複雑なプレゼンのスライドのイラスト
curl -sL -o irasutoya-complex-slide.png "$B/AVvXsEgUwzKFVlD9tqKIbFZnu0yIr62hGUEy_OdRUBNVAhAymJbvxmdguqefWb02FWVUUnuQbyfUp_T6ZX7i0uLXoghLSXuL_INF6yYVIZlM6eofPb-MzKh_uQvNyCzGmYV3_CcrFbdCeybRkPpw/s800/presentation_slide_fukuzatsu.png"
# 虫眼鏡を持つ女性会社員のイラスト
curl -sL -o irasutoya-magnifier.png "$B/AVvXsEjWjiCYQzco9g91IMDbyUM4LYAOmYcdVTeQASBDrAPoT7ZYTfvIaOjIWNF8qv36sCm0EbcKyIk4WmpxA45asqEkeqXP1HCz0xCqv3WUy5vxsNZS_WfdpU65GohhvdqZWbgRqfle8ym-nJ7O/s800/magnifier4_woman.png"
# プレゼンテーションのイラスト（ホワイトボード・女性）
curl -sL -o irasutoya-whiteboard.png "$B/AVvXsEgpLoEvSSFjNGZtVgMfJpKh8qfBzi_cYzXTHlsHTRM3-DPJFB0LMszKUjoTuxD2N2S9m-5Bjtequ0tdHiAVebhlf4a_AHnDBuAmqOGsyHv4K5_NwwF-zlUQt46_7lYnzaX9QiWm0E9x9-I2/s800/whiteboard_blank_woman2.png"
# 定規のイラスト（文房具）
curl -sL -o irasutoya-ruler.png "$B/AVvXsEgbmAquiuU_eyzNiqoklJyMrxZnbLEgLkXfFkS1bPRZ8HGDMjuZFKq1gNlCWky6zXIOD4D95IUaq7b6JvZvtnPdVsV9lqy7yZ7d-1QX-F1Utaa210s_3QEtessHBiLCbGOY9e6NR35Gzgtv/s800/bunbougu_jougi.png"
# 拍手をしている人のイラスト
curl -sL -o irasutoya-applause.png "$B/AVvXsEj8IynSb9WyjN3s0ZOv-IWKWE2WfZ2YH-yvFY_DGWuq48gobG8LGlq76TqdNrQ4LR5JWZDaOFA3yeqPbBcRrDoHdkLB2QhcBD_QFJJr8aqLOgc1_FFjvUenszDTwS2y-McAgkzo9ADyUpzj/s800/hakusyu.png"
ls -l irasutoya-*.png
