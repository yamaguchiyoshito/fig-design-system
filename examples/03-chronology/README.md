# 前後関係だけが分かる記録

**問い：出来事の順序だけが分かるときに、何を主張できるか。**

前に起きたことから、後の出来事の原因を確定しない。

## 生成済みの関係表

[時間的先行を記録した関係表](example.table.md)を参照。自動SVGへの未対応を、描画成功として扱わない作例です。

## 原本と期待結果

- [意味構造の原本](example.fig.json)
- 規格：0.1.0 / パターン：`timeline` / プロファイル：`default`
- 期待結果：構造検査に合格する。SVG・Mermaid は V-REN-001 で停止し、関係表だけを生成できる。
- 教材として作成した入力であり、実在の出来事や測定結果を報告するものではない。

## 読み取る内容

架空年1の試作開始、架空年2の基盤整備、架空年3の運用開始という前後関係だけを記録する。

## 誤読を防ぐ要点

- v0.1 のグラフ描画は時間軸を実装していないため、SVG と Mermaid の生成は明示的に拒否する。
- 関係表で同じ内容を提示するか、時間軸のパターン規則に従って別途作図する。
- 要素を等間隔に並べても、期間が等しいことを意味しない。

## 再生成

リポジトリのルートで実行する。

```bash
python3 scripts/fig.py validate examples/03-chronology/example.fig.json
python3 scripts/fig.py render examples/03-chronology/example.fig.json --format table --output examples/03-chronology/example.table.md
```

関係表は視覚表現が利用できない環境でも同じ主張を読むための出力である。自動検査への合格は、情報内容の真実性や読みやすさの保証ではない。
