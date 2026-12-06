# 失敗を再現する入力

[manifest.json](manifest.json) の `input` はリポジトリルートからの相対パスである。`validation` は検査の合否、`rendering` は対応出力ごとの期待結果を示す。

- 正例は `examples/` の同じ原本を参照し、複製しない。
- 負例は意図的に壊してある。通常の例として取り込まない。
- `expected_codes` は検査診断の分類。複数の不備が派生する場合は、追加診断が出てもよい。
- 構文エラー、未登録参照、重複ID、根拠なしの supported、未確認の因果主張を区別する。
- `unknown-quantitative-property` は余計なプロパティを拒否する検査である。自然言語に埋め込んだ数字の正しさまで機械が保証するわけではない。

```bash
python3 scripts/fig.py validate tests/fixtures/unverified-causal-inference.json
```

このコマンドは成功してはいけない。失敗が期待結果である。
