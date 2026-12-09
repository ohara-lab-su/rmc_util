# 計算ワークフロー

1. `rmc-util` をインストールし、`rmc_util install` で`rmc.py`、`rmc_init.py`、`config.yml`、結果作図用・構造変換用スクリプトを配置します。
2. 対象材料と計算に合わせて `config.yml` と `rmc_init.py` を編集します。
3. 原子配置（`.cfg`）、RMC_POT の計算条件（`.dat`）、実験データ、および必要な FNC・トポロジーファイルを準備します。
4. 計算ディレクトリで `python rmc.py` を実行します。
5. ログと出力ファイルを確認します。Python による処理へ組み込む場合は結果解析用クラスを使用します。

`RmcPot.preprocess()` は必要な入力を確認しますが、初期原子配置を自動生成するものではありません。`RmcPot.postprocess()` は後続計算に向けたファイルの収集・バックアップや CFG から POSCAR への変換を行います。

具体的な手順は [初回実行チュートリアル](../tutorial/first_run.md) を参照してください。
