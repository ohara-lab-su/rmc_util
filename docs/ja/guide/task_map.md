# 利用目的から参照するマニュアル

実験と計算の S(Q) を比べたいときは、[最初の計算](../tutorial/first_run.md)から始めます。
その結果をもとに、[計算条件を変えるか、探索を続けるか](workflow.md)を選べます。
既に出力がある場合は[計算結果の解析](../tutorial/analysis.md)へ進んでください。

RMC_UTIL は、RMC_POT の入力作成、起動、結果の読込みと解析を Python で行うための
ライブラリです。計算には別途 RMC_POT を用意します。仕様を調べる場合は
[入力ファイル](input.md)、[出力ファイル](output.md)、[RMC 法と RMC_POT](overview.md)、
自分のプログラムに組み込む場合は次の表を参照してください。

## 作業とモジュールの対応

| 作業 | 主なモジュール | 説明・API |
| --- | --- | --- |
| 編集用スクリプトの配置 | `install` | [導入 API](../api/install.md)、[利用マニュアル](readme_manual.md) |
| RMC_POT の実行 | `RmcPot`、`runners.run_rmc` | [計算の進め方](workflow.md)、[RmcPot](../api/rmc_pot.md)、[実行例と API](../api/runners_run_rmc.md) |
| `.dat` ファイルの読み書き | `RmcPotDat`、`RmcPotDatFixed`、`RmcPotDatFree` | [共通 API](../api/rmc_pot_dat.md)、[固定形式](../api/rmc_pot_dat_fixed.md)、[自由形式](../api/rmc_pot_dat_free.md) |
| FNC 制約の操作 | `RmcPotDatFnc` | [FNC API](../api/rmc_pot_dat_fnc.md)、[構造制約](constraints.md) |
| トポロジーファイルの操作 | `RmcPotDatTop` | [トポロジー API](../api/rmc_pot_dat_top.md)、[入力ファイル](input.md) |
| SNC 制約の操作 | `RmcPotSnc` | [SNC API](../api/rmc_pot_snc.md)、[構造制約](constraints.md) |
| 実行ログの読込み | `RmcPotLog` | [ログ API](../api/rmc_pot_log.md)、[出力ファイル](output.md) |
| 履歴ファイルの読込み | `RmcPotHst` | [履歴 API](../api/rmc_pot_hst.md)、[出力ファイル](output.md) |
| フィット結果の読込み | `RmcPotFit` | [フィット API](../api/rmc_pot_fit.md)、[出力ファイル](output.md) |
| 部分二体分布関数の読込み | `RmcPotPpcf` | [PPCF API](../api/rmc_pot_ppcf.md)、[出力ファイル](output.md) |
| 原子配置形式の変換 | `util.cif2vasp`、`util.cfg2poscar`、`util.poscar2cfg` | [CIF→VASP](../api/util_cfg2poscar.md#cif2vasp)、[CFG→POSCAR](../api/util_cfg2poscar.md)、[POSCAR→CFG](../api/util_poscar2cfg.md) |

## 入力を準備する段階

実験に合わせる計算では、原子配置 `*.cfg` と実験データを用意します。
計算条件 `*.dat` は起動時に `rmc_init.py` から生成できます。
RMC_POT では `*.cfg` に記載した原子種の順序が部分相関の順序を決めるため、`*.dat` の部分ごとの cutoff や散乱係数と整合させる必要があります。固定形式と自由形式の `.dat` は記述規則が異なります。特に自由形式の `#002` と `#003` は X 線散乱係数の既定の取扱いが異なるため、単に先頭行を書き換えて同等とみなすことはできません。

分子の結合関係を保つ場合は FNC、トポロジーに基づく相互作用を扱う場合は `*.top` が関係します。これらは入力ファイルの役割が異なるため、制約とポテンシャルを同一のものとして扱わないでください。具体的な形式は [RMC_POT 入力ファイル詳説](../reference/rmcpot_input_explained.md) と [構造制約](constraints.md) に記載しています。

## 実行する段階

[初回の計算](../tutorial/first_run.md)では、ゼオライトの初期構造と X 線データを用意し、
`python rmc.py` で計算して実験と計算の S(Q) を比較します。
[条件比較と継続計算](../tutorial/workflow.md)では、同じ構造から最大移動幅を変えて
調べる場合と、終了構造からさらに探索する場合を扱います。
試行移動の評価には実験との差や指定した構造制約が関わります。
計算が終わったら、[結果解析](../tutorial/analysis.md)で適合度と構造を確認してください。

## 結果を確認する段階

実行後は、ログ、履歴、フィット結果、部分二体分布関数を目的に応じて使い分けます。ログは実行状態や評価値の確認、履歴は反復中の変化、フィット結果は計算値と実験値の比較、PPCF は原子種対ごとの局所構造の検討に用います。フィットの一致だけで構造の一意性が保証されるわけではないため、距離・配位数・結合角などの制約と併せて解釈してください。出力形式の詳細は [RMC_POT 出力ファイル詳説](../reference/rmcpot_output_explained.md) を参照してください。

## 配布名と実行環境の区別

`rmc-util` は配布パッケージ名、`rmc_util` は Python の import 名です。`rmc_util install` により作業ディレクトリへ配置される編集用スクリプトと、インストール済みパッケージ内の実装は区別します。既に配置したスクリプトはパッケージの更新だけでは自動更新されません。実際の運用手順は [利用マニュアル](readme_manual.md)、公開メソッドの一覧は [実装に基づく API 索引](../api/implementation_index.md) を参照してください。

*参照：RMC_POT user guide 2023.1, I.A、I.K–I.Q、II.C–II.I。RMC_UTIL の各機能の名称は既存の API ドキュメントに準拠します。*
