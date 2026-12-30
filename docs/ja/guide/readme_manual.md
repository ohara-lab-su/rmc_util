# ソフトウェア利用マニュアル

主要な設定と実行例は [日本語 README](https://github.com/ohara-lab-su/rmc_util/blob/main/README.ja.md) にあります。Pages では、操作に応じて次の節を参照してください。

| 操作 | 参照先 |
| --- | --- |
| RMC_POT のビルド、パッケージと配布スクリプトの導入 | [インストール](installation.md) |
| 固定・自由 DAT の作成と編集、X 線データ | [DAT 編集例](../tutorial/input_editing.md) |
| 非周期の半径・数密度と初期配置 | [非周期入力](input.md#noper-calculation) |
| 配位数、角度、FNC、Qn / SNC、ポテンシャル | [構造制約](constraints.md) · [ポテンシャル](../potentials.md) |
| ゼオライトの X 線データを使って 1 回計算する | [計算の進め方](workflow.md) · [初回の計算](../tutorial/first_run.md) |
| 同じ初期配置で条件を比べる、終了配置から計算を続ける | [条件比較と継続計算](../tutorial/workflow.md) |
| 自分の Python プログラムから計算して結果を残す | [入力の初期化から実行までの例](../api/runners_run_rmc.md) |
| 計算結果を作図し、各回の χ² と受理率を比べる | [出力ファイル](output.md) · [履歴の比較](../tutorial/analysis.md) |
| クラスとメソッドの仕様 | [API リファレンス](../api/index.md) |
