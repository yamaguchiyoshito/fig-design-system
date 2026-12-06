# 描画方式と実装範囲

FIG-IR の正本から SVG、Mermaid、Markdown の関係表を生成する。意味・所属・関係の種類・主張の状態を、ラベルとして保持する。

## 実行環境

- Python 3.11 以上。依存は [`requirements.txt`](../requirements.txt)。
- SVG には Graphviz の `dot` コマンドが必要。
- 日本語 SVG の生成・閲覧には日本語フォントが必要。推奨は Noto Sans CJK JP。フォント自体は同梱しない。
- ソース URL の取得や外部 API は行わない。フォントも実行時にダウンロードしない。

```bash
python3 -m pip install -r requirements.txt
python3 scripts/fig.py validate
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format svg --output build/knowledge-transfer.svg
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format mermaid --output build/knowledge-transfer.mmd
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format table --output build/knowledge-transfer.md
```

Ubuntu / Debian では `sudo apt-get install graphviz fonts-noto-cjk`、macOS では `brew install graphviz` で Graphviz を用意できる。権限がない環境では実行者に導入を依頼するか、関係表を生成する。

## 対応表

| 機能 | SVG | Mermaid | 関係表 |
|---|---|---|---|
| structure / causality / dependency / network / hierarchy / cycle / transformation | 対応 | 対応 | 対応 |
| timeline / comparison / matrix | 未対応：明示的に停止 | 未対応：明示的に停止 | 対応 |
| `precedes` の関係 | 未対応：明示的に停止 | 未対応：明示的に停止 | 「時間的先行」と明記 |
| 図形の種類 | SVG プロファイルに対応 | ラベルで種類を保持 | 種類の列で保持 |
| 因果と成立条件の矢じり | 塗りつぶし / 開いた V 字 | 同じ矢じり。関係ラベルで区別 | 関係種類の列で区別 |
| 入れ子の領域 | 実線の領域 | subgraph | 親領域の列 |
| 主張と根拠状態 | 図全体の既定値、要素の上書きを表示 | 注記とラベルに表示 | 各行に解決後の状態を表示 |
| プロファイル | 5種に対応 | 色・寸法の再現はしない | 適用しない |
| 数量に比例する面積・時間間隔・測定軸 | IRで未定義 | IRで未定義 | IRで未定義 |

`timeline` を指定しても、日時の尺度や年月の値は IR に存在しない。時間軸の計量的な描画、数値グラフ、比較表の列設計、マトリクスの座標は [`patterns/`](../patterns/index.md) を読み、手動で制作する。対応していない機能を通常の依存グラフへ置き換えない。

## 変換の共通要件

1. 構文検査と参照検査を通してから出力する。
2. ノード ID、関係 ID、領域 ID、出典 ID は各集合内で一意にする。異なる集合の同名 ID は許容する。
3. 要素の `epistemic` は図全体の既定値を完全に置き換える。出典配列を自動結合しない。
4. SVG と Mermaid では、上書きのない要素は図全体の注記を参照する。上書きはその要素のラベルに表示する。
5. 自動検査が保証するのは形式と参照の整合まで。出典の存在・真正性、因果の妥当性、読者による理解は別途確認する。
6. 出力失敗時には元ファイルを変更しない。CLI は完成した結果だけを出力先へ置き換える。

## 各方式の詳細

- [SVG](svg.md)：フォント、単位変換、配置とアクセシビリティ。
- [Mermaid](mermaid.md)：意味をラベルで保持する簡略表現。
- [関係表](table.md)：図の代替となる Markdown 表。
- [IR仕様と診断](../schema/README.md)：入力形式、制約、エラーコード。

## 再現性の範囲

同じ入力・同じトークン・同じ Python 依存・同じ Graphviz とフォントで生成する。SVG の座標と字幅は Graphviz やフォントの版で変わり得る。バイト単位の一致を規格適合の条件にせず、意味の保持と読みやすさを確認する。

基準の検査は `python3 -m unittest discover -s tests -p 'test_*.py' -v`。Graphviz がない場合、一部の SVG テストはスキップする。リリース時は Graphviz を用意してスキップなしで実行する。
