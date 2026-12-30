# ゼオライトの X 線散乱を使って最初の RMC 計算を行う

配布例では、ゼオライトの初期構造を 15 分間更新し、実験と計算の S(Q) を重ねて、
どの Q の範囲に差が残るかを調べます。最初は 1 回だけ計算します。
続けて計算する予定があれば、起動前に手順 4 で 1 回目の結果を残す設定を選びます。

## 1. 計算用のフォルダーを用意する

Python パッケージの配布名は `rmc-util`、インポート名は `rmc_util` です。
RMC_POT の実行ファイルは別途用意します。次の例では新しいフォルダーに
起動用、条件設定用、作図用、構造変換用のスクリプトと設定ファイルを配置します。

```bash
pip install rmc-util
mkdir ao40
cd ao40
rmc_util install
```

手元のソースを使う場合は、最初の行をリポジトリ直下での `pip install .` に置き換えます。
配置済みの同名ファイルは更新されません。`rmc_util install --force` は上書きするため、
編集済みの `rmc.py`、`rmc_init.py`、`config.yml` は先に保管してください。
[インストールガイド](../guide/installation.md)に個別に配置する方法もあります。

## 2. 初期構造と実験データを対応させる

次の 2 ファイルは利用者が用意し、コピーを `ao40` に置きます。
配布状態の `rmc.py` は初期構造を生成しません。計算で `aaa.cfg` が更新されるため、
同じ配置からやり直せるように初期構造の原本を残してください。

- `aaa.cfg` は Si 488、Al 12、O 1000、Na 12 原子をこの型順で含む周期系の配置です。
- `SQ_AO40.txt` は X 線散乱のデータです。Q、S(Q) に続く 10 列の重みを、
  Si–Si、Si–Al、Si–O、Si–Na、Al–Al、Al–O、Al–Na、O–O、O–Na、Na–Na の順に揃えます。

`config.yml` で次の項目を確認します。`rmcp.exe` にパスが通っていない場合は
`rmc_bin` に実行ファイルの絶対パスを指定します。スレッド数は実行環境に合わせます。

```yaml
element_info: ["Si", "Al", "O", "Na"]
cfg_name: "aaa"
rmc_exp_filename: "SQ_AO40.txt"
rmc_omp_num_threads: 8
rmc_bin: "rmcp.exe"
```

## 3. 比較するデータの範囲と計算時間を決める

配布版の `rmc_init.py` は固定形式の `aaa.dat` を新しく作ります。
初回は DAT を用意する必要はありません。以下は `run_rmc_init()` の有効な行の抜粋です。
既にある cutoff、最大移動幅、最後の `rmc_dat.write()` も使います。

```python
rmc_dat.set_density(0.0570880440)
rmc_dat.set_time_and_save(15, 1)
rmc_dat.set_exp_range(1, 588)
rmc_dat.set_r_spacing(0.025)
rmc_dat.set_data_flags([0, 0, 1, 0])
```

この例の数密度は 0.0570880440 原子/Å³、動径のビン幅は 0.025 Å です。
X 線データ 1 件の第 1～588 点を使い、計算時間を 15 分、保存間隔を 1 分にします。
別の試料では CFG の型順、数密度、原子対ごとの cutoff、重み列、点範囲を合わせてください。

自由形式が必要な機能を使う場合は `rmc_init.py` の新規 DAT 作成欄で形式を切り替えます。
[計算条件の設定](configure.md)・[入力ファイルの編集](input_editing.md)・
[構造制約の例](constraints.md)・[入力仕様](../reference/rmcpot_input_explained.md)を参照してください。

## 4. 1 回計算する

`rmc.py` 冒頭の「計算の繰り返しと結果の保存」で、字下げを保って次の値を設定します。
この設定では出力が `ao40` に残ります。各回の結果も残すなら、起動前に
`postprocess = True` に変更します。[継続計算と条件比較](workflow.md)で使う設定です。

```python
auto_converge = False
postprocess = False
log_dir_rmc = None
```

以前に配置した `rmc.py` にこの設定欄がない場合は、末尾の `run_rmc(...)` で
同名の引数を設定します。自動採番を使う場合は `log_dir_rmc` の指定を省けます。

`ao40` で次を実行します。

```bash
python rmc.py
```

## 5. 計算が終了したことと、どこまで合ったかを確認する

`aaa.log` の最後の計算に `END OF ATOMIC RMC++ PROGRAM` があるかを確認し、
`aaa.dat` の実験ファイル名、使用点、計算時間を指定と照合します。
`aaa.hst` と `aaa.fit` が今回出力されたことを確認し、同じフォルダーで順に実行します。

```bash
python plot_hst.py
python plot_fit.py
```

最初の図で χ² が下がり続けているかを見ます。図を閉じると、次の図で計算と
規格化した実験の S(Q) を比較できます。ピークの位置や高さの差が残る Q の範囲を調べます。
さらに `aaa.ppcf` で原子対ごとの距離を確認します。計算が正常に終わっても、
実験との一致や構造の妥当性は別に評価します。
[結果解析](analysis.md)と[出力ファイル](../guide/output.md)も参照してください。
