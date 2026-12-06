# 観測された出来事と仮説の関係

**問い：出来事が記録されていても、その間の因果まで確認できるか。**

ノードの根拠と、関係線の根拠を独立して扱う。

## 生成済みの図

![規格に従って生成した図解](example.svg)

[SVGを開く](example.svg) · [関係表を読む](example.table.md) · [Mermaidのソース](example.mmd)

## 原本と期待結果

- [意味構造の原本](example.fig.json)
- 規格：0.1.0 / パターン：`causality` / プロファイル：`default`
- 期待結果：SVG・Mermaid・関係表を生成できる。
- 教材として作成した入力であり、実在の出来事や測定結果を報告するものではない。

## 読み取る内容

架空の記録では説明資料の配布と質問件数の減少が確認されている。配布によって理解が進んだという因果の説明は未検証の仮説として線に付ける。

## 誤読を防ぐ要点

- 質問の減少には作業量の減少など別の説明もあり得る。図はそれらを排除していない。
- 関係線の epistemic を上書きした場合、図全体の sources は自動では継承しない。
- 根拠があるノード同士を結んでも、関係の根拠が自動的に得られるわけではない。

## 再生成

リポジトリのルートで実行する。

```bash
python3 scripts/fig.py validate examples/04-hypothesis-link/example.fig.json
python3 scripts/fig.py render examples/04-hypothesis-link/example.fig.json --format table --output examples/04-hypothesis-link/example.table.md
python3 scripts/fig.py render examples/04-hypothesis-link/example.fig.json --format svg --output examples/04-hypothesis-link/example.svg
python3 scripts/fig.py render examples/04-hypothesis-link/example.fig.json --format mermaid --output examples/04-hypothesis-link/example.mmd
```

関係表は視覚表現が利用できない環境でも同じ主張を読むための出力である。自動検査への合格は、情報内容の真実性や読みやすさの保証ではない。
