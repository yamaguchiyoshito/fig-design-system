# 条件を固定した模型内の因果

**問い：根拠のある因果の主張を、何と一緒に表示するか。**

因果を主張する線には、作用の内容と参照した根拠を対応させる。

## 生成済みの図

![規格に従って生成した図解](example.svg)

[SVGを開く](example.svg) · [関係表を読む](example.table.md) · [Mermaidのソース](example.mmd)

## 原本と期待結果

- [意味構造の原本](example.fig.json)
- 規格：0.1.0 / パターン：`causality` / プロファイル：`default`
- 期待結果：SVG・Mermaid・関係表を生成できる。
- 教材として作成した入力であり、実在の出来事や測定結果を報告するものではない。

## 読み取る内容

正常な電源と回路という固定条件の下でスイッチを閉じると、模型のランプが点灯する。

## 誤読を防ぐ要点

- この入力の事実性は教材の設定内に限る。実務で同じ supported を付けるには、実際の根拠資料を登録する。
- この図だけから、すべての電気回路で同じ結果が生じるとは一般化しない。

## 再生成

リポジトリのルートで実行する。

```bash
python3 scripts/fig.py validate examples/02-supported-causality/example.fig.json
python3 scripts/fig.py render examples/02-supported-causality/example.fig.json --format table --output examples/02-supported-causality/example.table.md
python3 scripts/fig.py render examples/02-supported-causality/example.fig.json --format svg --output examples/02-supported-causality/example.svg
python3 scripts/fig.py render examples/02-supported-causality/example.fig.json --format mermaid --output examples/02-supported-causality/example.mmd
```

関係表は視覚表現が利用できない環境でも同じ主張を読むための出力である。自動検査への合格は、情報内容の真実性や読みやすさの保証ではない。
