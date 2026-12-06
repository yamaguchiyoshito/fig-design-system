# 利用開始ガイド

このガイドでは、説明用の作例を検査し、SVGと代替表を生成する。図の意味を先に決めてから、描画方式を選ぶ。

## 図を読む・AIへ依頼する

実行環境の準備は不要です。[視覚言語の辞書](visual-dictionary.md)で線・形・根拠の読み方を確認し、[作例集](../examples/README.md)を開いてください。AIに制作を依頼する場合は、このページの「5. AIへ依頼する」か[製品別の導入方法](../adapters/README.md)を使います。

以下は、手元で検査や自動描画を実行する場合の手順です。

## 1. 実行環境を用意する

Python 3.11以上を使用する。SVG生成にはGraphviz、サイトの生成にはPandocが必要である。インストール方法は[README](../README.md)を参照する。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 --version
dot -V
```

日本語の文字欠けを避けるため、Noto Sans CJK JPなどの日本語フォントを用意する。フォントが見つからない場合は、SVGを書き出せても描画確認を通過したことにはならない。

## 2. 意味構造を読む

最初に[知識の転用の作例](../examples/01-knowledge-transfer/README.md)と、その[FIG-IR](../examples/01-knowledge-transfer/example.fig.json)を読む。

| フィールド | 最初に確かめる内容 |
|---|---|
| `question` / `takeaway` | 問いと結論が対応するか |
| `nodes` | 対象と種類が区別されているか |
| `relations` | 関係の種類・方向・動詞が合うか |
| `epistemic` | 定義・推論・仮説と、その根拠の状態が分かるか |
| `caption` / `notes` | 模式図、仮定、省略の範囲が分かるか |

この作例は知識の転用を説明するための概念モデルである。歴史的な発明順序を実証する資料ではない。

## 3. 検査して描画する

リポジトリのルートで実行する。

```bash
mkdir -p build/quickstart
python3 scripts/fig.py validate examples/01-knowledge-transfer/example.fig.json
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format svg --output build/quickstart/knowledge-transfer.svg
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format table --output build/quickstart/knowledge-transfer.md
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format mermaid --output build/quickstart/knowledge-transfer.mmd
```

SVGをブラウザーや画像ビューアーで開き、ラベル、矢じり、種類、認識状態、境界、キャプションを確認する。関係表と同じ内容が読めることを確認する。生成成功だけでは描画確認にならない。

Mermaidは利用先の実装・版により見た目が異なる。形状の完全一致を前提にせず、[変換の制約](../renderers/mermaid.md)を読む。

## 4. 自分の図へ変更する

作例JSONを別のファイルへコピーし、次の順で編集する。

1. `id` と `title` を付ける。`question` と `takeaway` を各一文で決める。
2. 必要な対象を `nodes` に書く。ラベルは短く、IDは安定した英数字にする。
3. `relations` に「何が、何に、どう関係するか」を書く。
4. 図の既定の `epistemic` を決める。例外となるノードと関係に個別の値を指定する。
5. 根拠が必要な主張に `sources` を対応させる。出典を確認していなければ未確認のまま明示する。
6. [パターン](../patterns/index.md)、[プロファイル](../profiles/default.md)、読み方向を選ぶ。
7. 検査、描画、内容確認、実際の表示確認を行う。

JSON/YAMLに書けない概念を、無関係なフィールドへ詰め込まない。例えばv0.1は、時間の長さや数量に比例した円の大きさを表すフィールドを持たない。

## 5. AIへ依頼する

リポジトリを読み取れるAIには、次のように指定する。

```text
このリポジトリの AGENTS.md と skills/fig-create/SKILL.md を読み、
FIG Design System 0.1.0 に従って図解を作成してください。

対象：指定したテーマ
図が答える問い：読者に理解してほしい問い
出力：SVG、FIG-IR、関係表
プロファイル：default

主張の種類と根拠の状態を区別し、適用版と検査結果を示してください。
```

リポジトリを読めない環境では、配布用の参照MarkdownまたはSkillバンドルを渡す。URLを指示文に書いただけで、AIが資料を取得したとみなさない。製品別の準備は[導入ガイド](../adapters/README.md)を参照する。

## よくある停止と対応

| 状況 | 対応 |
|---|---|
| 不明なノード・出典ID | 参照先を追加するか、誤記を直す |
| `supported` なのに出典がない | 実際に支持する資料を追加する。確認していなければ状態を修正する |
| 年表・比較・マトリクスの描画が拒否される | [パターン](../patterns/index.md)の指針で作図するか、関係表を出力する |
| 文字が小さい | ノードを減らす、縦配置、分図、presentationプロファイルを検討する |
| 日本語が欠ける | フォントを追加し、再生成して表示確認する |
| 自動検査は成功するが意味がおかしい | [意味文法](../spec/semantic-grammar.md)へ戻り、元の主張と照合する |

全体の再生成は `python3 scripts/build.py --all`。検査範囲の定義は[適合性](../spec/conformance.md)を参照する。
