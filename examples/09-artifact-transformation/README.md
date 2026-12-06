# 内容を保って記録の表記を整える

**問い：同じ記録について、何を残し、何を変えるか。**

入力と出力を別の成果物として示し、変換する活動と保持する内容を明記する。

## 生成済みの図

![規格に従って生成した図解](example.svg)

[SVGを開く](example.svg) · [関係表を読む](example.table.md) · [Mermaidのソース](example.mmd)

## 原本と期待結果

- [意味構造の原本](example.fig.json)
- 規格：0.1.0 / パターン：`transformation` / プロファイル：`default`
- 期待結果：SVG・Mermaid・関係表を生成できる。
- 教材として作成した入力であり、実在のデータや処理結果を報告するものではない。

## 読み取る内容

元の入力ファイルから記録を読み、表記を正規化する活動を通して、出力ファイルを生成する。記録の対象と値は保ち、表記だけを統一する。入力ファイルは残る。

## 誤読を防ぐ要点

- 入力と出力は、同じ記録内容を持つ別のファイルである。ノードIDを再利用しない。
- 変換する活動を間に置き、入力から出力への変化を単なる時間的な前後に置き換えない。
- 正規化の結果から、元の内容や測定値が正しいとは判断しない。
- 元ファイルの上書き、複数記録の統合、値の変更はこの図の範囲に含めない。

## 再生成

リポジトリのルートで実行する。

```bash
python3 scripts/fig.py validate examples/09-artifact-transformation/example.fig.json
python3 scripts/fig.py render examples/09-artifact-transformation/example.fig.json --format table --output examples/09-artifact-transformation/example.table.md
python3 scripts/fig.py render examples/09-artifact-transformation/example.fig.json --format svg --output examples/09-artifact-transformation/example.svg
python3 scripts/fig.py render examples/09-artifact-transformation/example.fig.json --format mermaid --output examples/09-artifact-transformation/example.mmd
```

関係表でも、何が入力され、何をする活動が、何を生成したかを読める。自動検査への合格は、実際のファイル内容や処理結果を検証したことを意味しない。
