# インストールと計算ディレクトリの準備

## パッケージと実行プログラム

Pythonパッケージの配布名は `rmc-util`、インポート名は `rmc_util` です。

```bash
pip install rmc-util
```

ソースツリーからインストールする場合は、リポジトリのルートで `pip install .` を実行します。RMC_UTILはRMC_POTの入力・実行・解析を扱うPythonライブラリです。**RMC_POTの計算実行ファイルそのものをインストールするコマンドではありません。** 計算には別途、RMC_POT実行ファイルと実験データ、初期原子配置などを準備します。

<a id="python36-setup"></a>

### Python 3.6 でテンプレートを配置する

対象の Python 3.6 環境を使い、ソースツリーのルートで実行します。

```bash
python setup.py install
```

作成された `rmc_util` はパッケージ本体を import せず、環境の
`share/rmc_util/scripts` からテンプレートを探します。配置は作業ディレクトリで
実行します。Python API と配置した計算・解析スクリプトには Python 3.10 以上を使います。

### ReaxFF を使う場合の追加ファイル

0.2.1 の wheel は `share/rmc_util/` に日英の文書、`example/test_reaxff_worker.py`、`reproduction/xreac/` の差分と SHA-256 を配置します。ソース配布物では展開先の直下にあります。これらは `rmc_util install` の雛形とは別に使います。[xreac の導入と復元手順](../xreac.md) に従って xreac 0.10.0 と係数を用意します。試行時に評価する場合は、次の表の原版と区別して、差分を適用したコピーで `make AGC=0` を実行し、`rmcp_xreac_agc.exe` を `rmc_bin` に指定します。

(rmc-pot-build-options)=

## RMC_POT のコンパイルオプション

Linux 用 RMC_POT v2023.1 の配布ソースを展開し、その `Source/` で対象のコマンドを実行します。下表の実行ファイル名は、各オプションを単独で指定した場合です。

| 用途 | Linux のビルドコマンド | 有効になるマクロ | 生成される実行ファイル |
| --- | --- | --- | --- |
| 非周期の球状試料 | `make NOPER=0` | `_NO_PERIODIC` | `rmcp_nop.exe` |
| Qn / SNC（第二近接配位数拘束） | `make AGC=0` | `_ADVANCED_GEOM_CONST` | `rmcp_agc.exe` |
| 学習済み AENET | `make AENET=0` | `_AENET` | `rmcp_ann.exe` |

配布 Makefile ではオプションを `=0` 付きで指定すると機能が有効になります。同じ `Source/` で構成を切り替える場合は、先に `make clean` で旧オブジェクトを除去します。配布ランチャーを使う場合は、生成した実行ファイルのパスを `config.yml` の `rmc_bin` に設定します。

- **非周期**では、起動時に `_NO_PERIODIC option is ON` を確認します。入力は固定・自由の両形式に対応します。 [球半径・数密度の設定](input.md#noper-calculation)
- **Qn / SNC** では、起動時に `_ADVANCED_GEOM_CONST option is ON` を確認します。自由形式 DAT の `[ SNC ]` を使い、Python では `set_qn_constraint()` が対応します。このビルドは共通近接原子拘束と結合原子価和拘束も有効にします。 [SNC の DAT と Python](../tutorial/constraints.md#snc-dat)
- **AENET** では、起動時に `AENET option is ON` を確認します。配布 Makefile の `LIB_AENET` で `libaenet.a`、`liblbfgsb.a`、Fortran ランタイムと BLAS を指定します。v2023.1 の AENET ビルドには `[ AENET ]` が必要です。 [AENET の DAT と Python](../tutorial/constraints.md#aenet-dat)

## `rmc_util install` の役割

指定なしの `rmc_util install`、`rmc_util install all`、`rmc_util install script` はいずれも、`rmc.py`、`rmc_init.py`、`config.yml`、4本の作図スクリプト、3本の構造変換スクリプトをカレントディレクトリに配置します。

```bash
rmc_util install
rmc_util install list
rmc_util install plot_fit.py
rmc_util install cif2poscar
rmc_util install config
```

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`rmc_util install list` はファイルごとの配置コマンドと用途を表示します。
従来の `rmc_util list` でも同じ一覧を表示します。
個別指定では `.py` と `.yml` を省略できます。たとえば `plot_fit` と `plot_fit.py`、`config` と `config.yml` はそれぞれ同じファイルを指定します。

<a id="structure-conversion"></a>

## 構造ファイルの変換

構造変換は、入力ファイルがあるディレクトリで実行します。以下は元素順が Si、O の試料の例です。

| コマンド | 入力と出力 |
| --- | --- |
| `python cfg2poscar.py sample Si,O` | `sample.cfg` → `sample.vasp` と `POSCAR` |
| `python cif2poscar.py crystal aaa Si,O` | `crystal.cif` → `aaa.vasp` |
| `python poscar2cfg.py input.vasp model` | `input.vasp` → `model.cfg` |

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`cfg2poscar.py` には CFG の基底名または `.cfg` 付きのファイル名を
指定できます。元素順を省略すると元素記号行のない POSCAR を出力します。
YAML 設定ファイルを渡した場合は、設定内の CFG 名と元素順を使います。

`cif2poscar.py` の引数は入力名、出力名、元素情報の順です。
入出力名の `.cif` と `.vasp` は省略でき、出力名を省略すると入力と同じ
基底名になります。元素情報にはカンマ区切りの元素名か、元素順を記した
ファイル名を指定できます。

`poscar2cfg.py` に `.vasp` ファイルを1つ渡すと、そのファイルを同じ基底名の
`.cfg` に変換します。基底名だけを渡すと `POSCAR` を読み、その基底名で
`.cfg` を出力します。引数なしなら `POSCAR.cfg` に出力します。

POSCAR → CFG には、元素記号行のある VASP5 の Direct または Cartesian を
指定します。原子数行の並びが CFG の型順になります。変換に必要な
`rmc-dft` は標準のインストールで導入されます。

元素順を省略すると、CIF の原子サイトで各元素が最初に現れる順を使います。従来の元素記号の英字順で出力するには、`python cif2poscar.py --sort crystal.cif aaa.vasp` とします。`--sort` と元素順の明示指定は併用できません。原子数と座標は、対称操作を適用して展開した単位胞から得ます。元素順を一意に決められない場合は、全元素の順または `--sort` を指定してください。CIF の原子サイトの占有率が 1 でない場合、または同じ位置に複数の原子サイトがある場合、`cif2poscar.py` は該当サイトを示して変換を中止します。変換できる場合は、占有率が 1 と明記されたサイト数、省略されたサイト数、出力順の元素別原子数をログに表示します。

POSCAR の元素順を変えるときは、変換時に元素記号・個数・座標ブロックを一緒に並べ替えます。元素記号行だけを書き換えると、座標への元素の割り当てが変わります。`poscar2cfg.py` は入力 POSCAR の元素ブロック順を CFG の型順に引き継ぎます。この CFG を使う新規 RMC 計算では、`rmc_init.py` で同じ型順の DAT を生成し、`config.yml` の `element_info` もその順に揃えます。

旧版の pymatgen では分率座標が既定の許容差で丸められることがあります。丸めを無効にする引数に対応する版では、丸めを無効にして読み込みます。

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`python plot_fit.py aaa` は `aaa.fit` を読み取り、計算 S(Q) と
規格化実験 S(Q) を重ねて `aaa_sq.png` に保存します。v0.2.5 で
第2列だけを描画していた問題を修正し、通常の比較図を復元しました。
`--column 3` または列見出しで個別列を描画でき、`--dataset` で対象の表を選べます。

`plot_*.py` で計算名を省略すると、必要な拡張子の `aaa.*` を優先します。
該当ファイルがなければ、`config.yml` の `cfg_name`、対応する出力がある
一つだけの DAT、一つだけの出力ファイルの順に計算名を特定します。
空の `config.yml` でも DAT と出力の照合に進みます。
複数候補が残ったら計算名を指定してください。`python plot_fit.py Ar_pot` は
`Ar_pot.fit` を使います。

この選択は [resolve_plot_cfg_name()](../api/util_resolve_plot_cfg_name.md) が行います。
旧版の `plot_fit.py`、`plot_hst.py`、`plot_ppcf.py`、`plot_ppcf2.py` が
`Config.resolve_plot_cfg_name()` を呼ぶ場合、新版のパッケージでは計算名を
省略すると失敗します。手元の変更を確認し、該当するスクリプトを新版に合わせてください。

パッケージを更新したあと、計算フォルダーにある旧版の `plot_fit.py` だけを
置き換えるには `rmc_util install plot_fit.py --force` を実行します。
このコマンドは既存の `plot_fit.py` を上書きします。

計算を起動するには、`config.yml` で RMC_POT の実行ファイル、実験データ、入力ファイルの基底名などを指定し、`rmc_init.py` で計算条件を編集します。

配置先に同名ファイルが存在すると、既定ではそのファイルをスキップします。既存ファイルを置き換える場合だけ、次を実行します。

```bash
rmc_util install --force
```

`--force` は一括・個別配置のどちらにも指定でき、配置対象の同名ファイルを上書きします。パッケージの更新だけでは、計算ディレクトリに配置済みのファイルは自動更新されません。

## 配置元とコピー処理

`rmc_util.install.find_installed_scripts()` は、Pythonのインストール先にある `share/rmc_util/scripts` と、インストール済み配布物のファイル記録から雛形を探します。同名ファイルは重複してコピーしません。雛形が見つからない場合はエラーになります。

`rmc_util.install.install_scripts(destination, force=False, script_name=None)` はコピー件数とスキップ件数を返します。POSIX 環境では、コピーしたすべての `.py` に実行権限を付けます。

## 計算の開始と設定の分離

```bash
python rmc.py
```

起動スクリプト `rmc.py` は `config.yml` を読み込み、ログ・入力条件を準備し、作業ディレクトリの `rmc_init.py` にある `run_rmc_init()` で計算条件を適用してから `rmc_util.runners.run_rmc.run_rmc()` を呼び出します。計算の反復処理はパッケージ側に置き、物質系ごとの条件を `rmc_init.py` で管理する構成です。

`.dat` の固定形式・自由形式は `RmcPotDat` の共通メソッドから操作できます。具体的な設定例は [入力条件の編集](../tutorial/configure.md)、構造制約は [制約の設定](../tutorial/constraints.md)、ファイル仕様は [RMC_POT入力形式](../reference/rmcpot_input_explained.md)を参照してください。

## Python APIからの利用

```python
from pathlib import Path
from rmc_util.install import install_scripts

copied, skipped = install_scripts(Path.cwd(), force=False)
```

この API はスクリプトと設定ファイルを配置します。計算条件の編集やRMC計算の開始は別の操作です。関数の詳細は [インストールAPI](../api/install.md)を参照してください。
