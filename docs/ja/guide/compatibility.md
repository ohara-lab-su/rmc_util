# v0.2.21 から v0.3.0 への移行と出力の比較

配布例から DAT を作成し、`rmc.py` で計算を起動する手順は同じです。
入力処理や結果の読み取りを広く書き直しましたが、配布例の DAT は固定・自由の
どちらでも旧版と同じ内容になります。既存のスクリプトを使う場合は、次の点を確認してください。

## 既存スクリプトの移行

- **形式判定**　`if dat.is_free_format:` を `if dat.is_free_format():` に変えます。
  括弧を省くと、固定形式でもメソッド自体が真と判定されます。
  新規作成時に形式を指定する場合は、判定の前に `init()` で選びます。
  v0.3.1 以降の配布用 `rmc_init.py` もこの呼び方に統一しており、
  ライブラリには v0.3.0 以降を使用します。
- **計算名**　`Config` の `cfg_name` は初期値です。`set_cfg_name()` の後は
  `RmcPotDat` または `RmcPot` の `get_cfg_name()` でそのオブジェクトの
  現在の名前を取得します。共用の設定は変わりません。空の YAML を
  `Config.load_yaml()` に渡した場合も、既定値を保ちます。
- **実験系列**　旧版の `add_experiment()` は公開 API から外れました。
  系列を追加する必要がある場合は、必要な実験レコードを含む DAT を用意します。
  `set_exp_filename()` や `set_exp_range()` は既存の系列を編集します。
- **作図**　`Config.resolve_plot_cfg_name(".fit")` を呼び出している場合は、
  次のように[作図用の関数](../api/util_resolve_plot_cfg_name.md)を使います。

```python
from rmc_util.util.resolve_plot_cfg_name import resolve_plot_cfg_name

cfg_name = resolve_plot_cfg_name(".fit")
```

配布の `plot_fit.py`、`plot_hst.py`、`plot_ppcf.py`、`plot_ppcf2.py` は
この関数を使います。パッケージを更新しても作業フォルダーのファイルは更新されません。
編集済みの場合は空のフォルダーで `rmc_util install plot_fit.py` のように新版を
取り出し、変更点を手元のスクリプトに反映してください。`--force` は既存の同名
ファイルを上書きします。試料固有の `rmc_init.py` と `config.yml` を保ってください。

## 複数の系列と EXAFS

[実験系列の編集](../api/dat_methods.md)では、固定形式なら GR、ND、XRD、EXAFS の順、
自由形式なら `[ EXP ]` の出現順で全系列を0から数えます。例えば ND と EXAFS が
この順に1件ずつある DAT を開いた後、次の操作は2件目の使用点だけを変えます。

```python
dat.set_exp_range(3, 77, exp_index=1)
dat.write()
```

点番号は1始まりで両端を含みます。`exp_index` の省略時は先頭の系列を選びます。
固定形式は系列ごとに異なる欄を読み分け、EXAFS のビン範囲や k のべきを保持します。
自由形式は EXAFS の `K-RANGE` を点番号に切り替えても動径方向の指定を保持します。
複数の系列を残すときは既存の DAT を開き、`set_data_flags()` で種別を選び直さずに編集します。

## 旧版との比較

Python 3.12.11 で v0.2.21 と v0.3.0 の配布例を比較しました。
リポジトリのルートで次を実行すると、旧版の出力を基準に再確認できます。

```sh
python -m pytest -q tests/test_release_compatibility.py
```

| 対象 | 条件と結果 |
| --- | --- |
| DAT の新規作成 | `scripts/config.yml` と `run_rmc_init()` を使用。固定、自由、形式指定 `None`（この例では自由）の各々で即時保存と一括保存を試し、6通りすべてで旧版と一致しました。 |
| DAT の再編集 | 再読込後に使用点を3～77、ファイル名を `observed.dat` に変更。6通りとも保存後のファイル全体が一致しました。保存時点と、形式が矛盾したときに上書きされないことも確認します。 |
| FIT の変換 | 計算値、規格化済み実験値、元の実験値に異なる値を与え、それぞれの列で `S = F + 1` の値と順序を確認します。 |

DAT は旧版で作った各ファイルの SHA-256 と照合するため、数値の桁や改行の変化も検出します。
この7件とは別に、固定・自由形式で計88件の取得値、DAT 再作成時の退避、
FNC と TOP の保存・再編集を旧版と比較し、一致を確認しました。
これらは入力作成とデータ処理の確認です。RMC_POT 本体の探索過程や最終構造は比較していません。
