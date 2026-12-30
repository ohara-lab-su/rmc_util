# 計算ワークフロー

1. `rmc-util` をインストールし、`rmc_util install` で`rmc.py`、`rmc_init.py`、`config.yml`、結果作図用・構造変換用スクリプトを配置します。
2. 対象材料と計算に合わせて `config.yml` と `rmc_init.py` を編集します。
3. 原子配置（`.cfg`）、RMC_POT の計算条件（`.dat`）、実験データ、および必要な FNC・トポロジーファイルを準備します。
4. 計算ディレクトリで `python rmc.py` を実行します。
5. ログと出力ファイルを確認します。Python による処理へ組み込む場合は結果解析用クラスを使用します。

`RmcPot.preprocess()` は必要な入力を確認しますが、初期原子配置を自動生成するものではありません。`RmcPot.postprocess()` は RMC の結果を収集・退避します。単独 runner は後処理を明示した場合に退避します。VASP と連成するときは `rmc_dft` が通し番号を割り当て、CFG から POSCAR への受け渡しを行います。

具体的な手順は [初回実行チュートリアル](../tutorial/first_run.md) を参照してください。

## 単独計算と継続

`rmc.py` は起動ごとに `rmc_init.py` を呼び出します。継続時は既存の CFG を使い、DAT を再利用する場合は init で明示してください。単独計算の出力は作業ディレクトリに残ります。退避する場合は `RmcPot.postprocess(log_dir=...)` を呼ぶか、起動例の `postprocess=True` を有効にします。

退避対象には DAT、CFG、RMC のログ、存在する解析出力が含まれます。runner の退避先を省略すると `logN_rmc` の履歴から採番します。Ctrl+C 後は本体の終了を最大10秒待ち、終了しない場合は停止させてから、得られている途中結果を指定の場所に保存します。次の単独実行の条件は再起動前に init に設定します。RMC と VASP の共通番号に応じた実行中の init 切替や、段階を選ぶ `restart` は `rmc_dft` の機能です。
