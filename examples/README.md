# 作例集

**同じ文法で、前提・因果・順序・仮説・所属・循環・判断・相互作用・変容を描き分ける。**

全作例は教材のために作成した入力である。現実の歴史、企業、実験の実証結果は含まない。`supported` が付く作例でも、参照先は明示した教材の入力条件であり、外部事実を検証したという意味ではない。

| 作例 | 見るポイント | 自動描画 |
|---|---|---|
| [01 解法の転用](01-knowledge-transfer/README.md) | 前提・転用・入力の区別、領域を越える関係 | SVG / Mermaid / 関係表 |
| [02 模型内の因果](02-supported-causality/README.md) | 作用の方向、固定条件、根拠との対応 | SVG / Mermaid / 関係表 |
| [03 前後関係](03-chronology/README.md) | 時間的先行を因果にしない | 関係表のみ |
| [04 仮説の関係](04-hypothesis-link/README.md) | ノードと線の認識状態を独立させる | SVG / Mermaid / 関係表 |
| [05 所属と包含](05-group-inclusion/README.md) | 親集合・子集合・所属と入力の違い | SVG / Mermaid / 関係表 |
| [06 探索の循環](06-feedback-cycle/README.md) | 活動・成果物・繰り返し | SVG / Mermaid / 関係表 |
| [07 復元費用の分岐](07-decision-branch/README.md) | 判断基準と、はい・いいえの条件 | SVG / Mermaid / 関係表 |
| [08 相互作用](08-bidirectional-interaction/README.md) | 双方向と対称性は別である | SVG / Mermaid / 関係表 |
| [09 ファイルの変換](09-artifact-transformation/README.md) | 入力・変換活動・出力と、保持する内容 | SVG / Mermaid / 関係表 |

## 使い方

1. 表から伝えたい関係に近い作例を選ぶ。
2. 原本の `question` と `takeaway` を先に読み、表示する主張を確認する。
3. 語を置き換える前に、関係の `type` と認識状態 `epistemic` が自分の内容にも合うか判断する。
4. 変更後の原本を検査・再描画する。生成された SVG だけを手で直さない。

```bash
python3 scripts/fig.py validate
```

`timeline` は有効なパターン指定だが、v0.1 のグラフレンダラーに時間軸はない。03 は「表現できない内容を黙って別の意味に変換しない」ことを確認する作例でもある。
