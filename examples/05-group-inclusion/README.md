# 所属と包含を面で示す

**問い：要素がどの集合に属し、集合が何を含むか。**

所属は囲い込みで示し、データ利用の矢印とは分ける。

## 生成済みの図

![規格に従って生成した図解](example.svg)

[SVGを開く](example.svg) · [関係表を読む](example.table.md) · [Mermaidのソース](example.mmd)

## 原本と期待結果

- [意味構造の原本](example.fig.json)
- 規格：0.1.0 / パターン：`hierarchy` / プロファイル：`default`
- 期待結果：SVG・Mermaid・関係表を生成できる。
- 教材として作成した入力であり、実在の出来事や測定結果を報告するものではない。

## 読み取る内容

情報基盤の内側に記録群と分析領域がある。記録群には観測メモと集計表が属し、それらを分析領域の解釈作業が入力として使う。

## 誤読を防ぐ要点

- 親集合の包含は groups.parent で定義し、包含を原因の矢印に置換しない。
- 情報基盤の境界は分類の境界であり、物理的なネットワーク境界を意味しない。

## 再生成

リポジトリのルートで実行する。

```bash
python3 scripts/fig.py validate examples/05-group-inclusion/example.fig.json
python3 scripts/fig.py render examples/05-group-inclusion/example.fig.json --format table --output examples/05-group-inclusion/example.table.md
python3 scripts/fig.py render examples/05-group-inclusion/example.fig.json --format svg --output examples/05-group-inclusion/example.svg
python3 scripts/fig.py render examples/05-group-inclusion/example.fig.json --format mermaid --output examples/05-group-inclusion/example.mmd
```

関係表は視覚表現が利用できない環境でも同じ主張を読むための出力である。自動検査への合格は、情報内容の真実性や読みやすさの保証ではない。
