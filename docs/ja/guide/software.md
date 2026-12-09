# RMC_UTIL の機能と構成

`rmc_util` は RMC_POT の入力作成、計算実行、結果解析を扱う Python ライブラリです。単独でも RMC–DFT ワークフローの一部としても使えます。

- `rmc_util.runners.run_rmc` はパッケージ側の実行処理です。
- `scripts/rmc.py` は起動スクリプトです。`config.yml` を読み、`rmc_init.py` の計算条件を適用して runner を呼びます。
- `rmc_util.install` は起動・設定・作図用のファイルを作業ディレクトリに配置します。
- `rmc_util.util.find_next_log_index` は既存のログディレクトリを走査し、0 始まりで次の番号を決めます。

`RmcPot` は計算の前処理・実行・後処理、`RmcPotDat` と関連クラスは入力、`RmcPotLog`、`RmcPotHst`、`RmcPotFit`、`RmcPotPpcf` は結果の読み取りを担当します。 [API リファレンス](../api/index.md)

初期構造と FNC の作成には、別パッケージの [packmol_util](https://github.com/ohara-lab-su/packmol_util) も使えます。導入と計算の手順は [利用マニュアル](readme_manual.md) を参照してください。
