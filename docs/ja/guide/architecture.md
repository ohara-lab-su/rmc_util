# ソフトウェア構成と責務

(rmc-dft-design)=

## RMC–DFT の目的と設計

RMC–DFT は、回折などの実験データに合う原子配置を RMC で探索し、DFT のエネルギー・力を使って構造を緩和することから出発しています。機械学習ポテンシャルと古典分子動力学（MD）も同じ計算フローで使い、実験データへの適合とエネルギーに基づく構造評価を往復できる統合ツールを目指しています。その中で RMC_POT の入出力と実行を切り出したのが `rmc_util` です。

| パッケージ | 現在の責務 |
|---|---|
| `rmc_dft` | RMC_POT と VASP の交互実行、構造の受け渡し、計算の再開 |
| `rmc_util` | RMC_POT の入力作成、制約とポテンシャルの設定、起動、結果解析、単独用の CFG 読み込み |
| `vasp_util` | VASP の入力作成、起動、出力処理。RMC–DFT から分離して単独でも利用できる Python パッケージとして公開。 [PyPI](https://pypi.org/project/vasp-util/) |

連成では、RMC_POT が更新した CFG を POSCAR に変換して VASP に渡し、緩和後の構造を CFG に戻して次の RMC 計算に使います。`rmc_util` はこの RMC 工程を、単独計算でも同じ API で使える形で提供します。

RMC 側では、古典ポテンシャルとして標準の結合・非結合項や外部二体表を設定でき、SHIK と Thomas の入力例があります。機械学習ポテンシャルには学習済み AENET を指定でき、対応する RMC_POT 本体が計算中に評価します。RMC 中に古典ポテンシャルを使うことと、古典 MD を独立した計算工程として連成に組み込むことは、役割が異なります。DFT 側は現状の VASP 緩和が中心で、DFT 側の拡張、ポテンシャルの学習、MD 工程との連成は今後の整備対象です。 [RMC 側のポテンシャル設定](../potentials.md)

RMC 単独で使う原子系 CFG の読み込みは `rmc_util` が担当します。CFG→VASP の変換は `rmc_util.util.cfg2poscar` にあり、分離前と同じ関数で CFG 読み取り、半格子と中心基準座標の換算、VASP 形式への出力を行います。逆方向の POSCAR→CFG には `rmc_dft` が必要です。POSCAR または CONTCAR の Direct・Cartesian の判定と分率座標への変換は `vasp_util.VaspPoscar` が担当します。RMC_POT の単独計算と RMC の結果退避は `rmc_util` で利用できます。RMC-DFT では統合側が退避先の番号と次段階の構造を管理します。

## `rmc_util` の構成

| レイヤー | モジュール | 責務 |
|---|---|---|
| 初期設定 | [Config](../api/config.md) | 設定の既定値と、指定された YAML の読込み |
| 計算条件 | `rmc_pot_dat.py` | 固定形式・自由形式の `.dat` を共通 API で操作 |
| 形式別入力 | `rmc_pot_dat_fixed.py`、`rmc_pot_dat_free.py` | 各形式の `.dat` の読み書き |
| 追加の入力 | `rmc_pot_dat_fnc.py`、`rmc_pot_dat_top.py`、`rmc_pot_snc.py` | FNC、topology、構造制約関連の操作 |
| 実行 | `rmc_pot.py`、`runners/run_rmc.py` | 実行前検査、RMC_POT 起動、結果処理、反復処理 |
| 出力解析 | `rmc_pot_log.py`、`rmc_pot_hst.py`、`rmc_pot_fit.py`、`rmc_pot_ppcf.py` | ログ、履歴、フィット、部分相関データの処理 |
| 作図対象の選択 | [resolve_plot_cfg_name](../api/util_resolve_plot_cfg_name.md) | 計算名を省略したときに DAT と出力の名前を照合 |
| ファイル変換 | `util/` | CFG・POSCAR・topology 等の変換と補助処理 |
| 配布ファイル | `install.py`、`scripts/rmc.py`、`scripts/rmc_init.py`、`scripts/config.yml` | 作業ディレクトリへの雛形の展開と起動 |

## 計算ディレクトリとパッケージの分離

`rmc_util install` が展開する `rmc.py` は起動用、`rmc_init.py` は計算条件の編集用、`config.yml` は起動時の設定ファイルです。結果作図用の `plot_*.py` と構造変換用の `cfg2poscar.py`、`cif2poscar.py`、`poscar2cfg.py` も同じコマンドで展開します。実行処理の本体はインストールされた `rmc_util.runners.run_rmc` 側にあります。パッケージの更新は展開済みのファイルを自動変更しません。

## `.dat` の形式と初期化

`RmcPotDat` はコンストラクタだけでは `.dat` を読み込みません。`init(prefer_existing=True)` で既存ファイルを優先し、新規生成時は `use_free_format` で形式を指定します。既存ファイルがある場合の形式と新規生成時の指定を混同しないでください。

## 関連ページ

[基本的な利用方法](software.md) / [チュートリアル](../tutorial/index.md) / [API リファレンス](../api/index.md)
