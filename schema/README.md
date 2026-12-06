# FIG-IR 0.1.0

[`fig.schema.json`](fig.schema.json) が入力構造の正本。JSON Schema Draft 2020-12 を用いる。日本語の意味規則は [`spec/semantic-grammar.md`](../spec/semantic-grammar.md) と [`spec/epistemic-grammar.md`](../spec/epistemic-grammar.md) に置く。

## 読み込める形式

UTF-8 の JSON、YAML、YML。ファイル上限は 2 MiB、入れ子は最大64段。重複キー、非有限数、YAML のエイリアス・マージキー、XML で表現できない文字は拒否する。YAML の任意コードの実行、参照 URL の取得、入力値を使ったローカルファイル読み込みは行わない。

```bash
python3 scripts/fig.py validate examples/01-knowledge-transfer/example.fig.json --json
python3 scripts/fig.py validate examples
```

ファイルを省略すると `examples/` 配下の `*.fig.json`、`*.fig.yaml`、`*.fig.yml` を検査する。正常は終了コード0、入力・検査・描画の失敗は1、コマンドの使い方の誤りは2。

## 最小構造

必須項目は `spec_version`、`id`、`title`、`question`、`takeaway`、`alt`、`caption`、`pattern`、`representation`、`profile`、`layout`、`epistemic`、`nodes`、`relations`、`sources`。

`figure_number`、`groups`、`notes` は任意。図番号を省略した描画は `FIG.01` になる。連番の適否は文書側で管理する。未知のフィールドはトップレベル・各要素とも受理しない。

ノードは1個以上、関係と出典は空配列を許容する。すべての ID は小文字英字から始まる英小文字・数字・ハイフン、100文字以下。種類や関係の列挙値は JSON Schema を参照する。

ノードの直接所属は1領域まで、領域の親も1領域まで。入れ子による間接所属は表せるが、重なる複数集合や重複面積はこの IR では表さない。必要な場合はパターン規則に従って手動 SVG を制作する。

### 主張と根拠状態

`epistemic` は `claim`、`status`、`sources` の3項目を必須とする。

- `claim` は observation / inference / hypothesis / definition。
- `status` は supported / contested / unverified / not_applicable。
- supported / contested には出典 ID が1個以上必要。
- not_applicable は definition にだけ使用する。
- 要素に `epistemic` がなければ図全体の値を使用する。あれば全体を置き換え、出典を継承・補完しない。

因果関係には、出典のある supported / contested、明示された hypothesis + unverified、conceptual 図の definition + not_applicable のいずれかが必要。最後の組み合わせは「定義 / 検証対象外」と表示し、観測事実の根拠として扱わない。

## 診断コード

| コード | 検出内容 | 直し方 |
|---|---|---|
| V-PARSE-001 | 読み込み、重複キー、文字、非有限数、上限違反 | 入力を合法な UTF-8 JSON/YAML へ直す |
| V-SCH-001 | 必須項目、型、列挙値、未知の項目など | JSON Schema に合わせる |
| V-ID-001 | 同じ集合内の重複 ID | ID を区別し、参照も直す |
| V-REF-001 | 関係の起点・終点が未登録 | ノードを登録するか関係を修正する |
| V-REF-002 | 所属・親領域が未登録 | 領域を登録するか所属を修正する |
| V-SEM-004 | 領域の包含が循環 | 親子関係を再設計する |
| V-EPI-001 | supported / contested の出典が空 | 根拠を登録するか状態を修正する |
| V-EPI-002 | 出典 ID が未登録 | 出典を登録するか参照を修正する |
| V-EPI-003 | definition 以外で検証対象外を指定 | 主張の位置づけを修正する |
| V-EPI-004 | 因果関係の根拠・仮説・モデル設定が不適切 | 因果の扱いを明示する |
| V-REN-001 | その種類・関係のグラフ描画が未対応 | 関係表か手動制作へ進む |
| V-REN-002 | プロファイルが未登録 | 既存の名前を使用する |
| V-REN-003 | Graphviz の不在、失敗、タイムアウト、変換失敗 | 環境を確認し、必要なら図を分割する |

診断コードは実装上の分類であり、規格本文の Rule ID と必ずしも1対1ではない。メッセージのパスと原因を確認する。

## Python API

```python
from figlib import load_figure, validate_figure, render_svg, render_mermaid, render_table

figure = load_figure("examples/01-knowledge-transfer/example.fig.json")
issues = validate_figure(figure)
if not issues:
    svg_text = render_svg(figure)
```

API も描画前に検査する。構造や参照が正しくても、記述内容の真偽、出典が主張を支持するか、図が誤読されないかは判定しない。
