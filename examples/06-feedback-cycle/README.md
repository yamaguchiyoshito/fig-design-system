# 記録を次の探索に戻す循環

**問い：得られた記録を、次の収集方針にどう戻すか。**

活動と成果物を区別すると、何が循環するかを追える。

## 生成済みの図

![規格に従って生成した図解](example.svg)

[SVGを開く](example.svg) · [関係表を読む](example.table.md) · [Mermaidのソース](example.mmd)

## 原本と期待結果

- [意味構造の原本](example.fig.json)
- 規格：0.1.0 / パターン：`cycle` / プロファイル：`default`
- 期待結果：SVG・Mermaid・関係表を生成できる。
- 教材として作成した入力であり、実在の出来事や測定結果を報告するものではない。

## 読み取る内容

記録を集める活動が観測メモを生み、振り返る活動がそれを入力として次の探索方針を生み、その方針が再び記録を集める活動へ入る。

## 誤読を防ぐ要点

- v0.1 の自動配置は時計回りを保証しない。読み順は矢印と動詞ラベルで示す。
- ノードの大小を「学習効果」や「成長量」として扱わない。

## 再生成

リポジトリのルートで実行する。

```bash
python3 scripts/fig.py validate examples/06-feedback-cycle/example.fig.json
python3 scripts/fig.py render examples/06-feedback-cycle/example.fig.json --format table --output examples/06-feedback-cycle/example.table.md
python3 scripts/fig.py render examples/06-feedback-cycle/example.fig.json --format svg --output examples/06-feedback-cycle/example.svg
python3 scripts/fig.py render examples/06-feedback-cycle/example.fig.json --format mermaid --output examples/06-feedback-cycle/example.mmd
```

関係表は視覚表現が利用できない環境でも同じ主張を読むための出力である。自動検査への合格は、情報内容の真実性や読みやすさの保証ではない。
