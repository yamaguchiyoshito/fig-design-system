# 戻す費用で進め方を分ける

**問い：復元費用の許容範囲に応じて、どの活動へ進むか。**

判断の基準を示してから、分岐条件を線に書く。

## 生成済みの図

![規格に従って生成した図解](example.svg)

[SVGを開く](example.svg) · [関係表を読む](example.table.md) · [Mermaidのソース](example.mmd)

## 原本と期待結果

- [意味構造の原本](example.fig.json)
- 規格：0.1.0 / パターン：`structure` / プロファイル：`presentation`
- 期待結果：SVG・Mermaid・関係表を生成できる。
- 教材として作成した入力であり、実在の出来事や測定結果を報告するものではない。

## 読み取る内容

許容する復元費用を入力し、復元費用がその範囲内かを判断する。はいなら小さく試行し、いいえなら事前検証を進める。

## 誤読を防ぐ要点

- 期間、金額、成功率について架空の数値を置かない。
- 決定後に戻せるかだけで全判断を行えるとは主張しない。安全・法令などの制約は、この小さな教材モデルの範囲外である。

## 再生成

リポジトリのルートで実行する。

```bash
python3 scripts/fig.py validate examples/07-decision-branch/example.fig.json
python3 scripts/fig.py render examples/07-decision-branch/example.fig.json --format table --output examples/07-decision-branch/example.table.md
python3 scripts/fig.py render examples/07-decision-branch/example.fig.json --format svg --output examples/07-decision-branch/example.svg
python3 scripts/fig.py render examples/07-decision-branch/example.fig.json --format mermaid --output examples/07-decision-branch/example.mmd
```

関係表は視覚表現が利用できない環境でも同じ主張を読むための出力である。自動検査への合格は、情報内容の真実性や読みやすさの保証ではない。
