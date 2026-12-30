# 変更履歴

[![en](https://img.shields.io/badge/lang-en-red.svg)](./CHANGELOG.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](./CHANGELOG.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.ja.html)

## v0.3.6 (2026-12-31)

v0.3.5 では、固定形式の DAT で2件目以降の実験系列を選べなくなり、
形式判定もプロパティに戻った。v0.3.6 ではライブラリ、配布スクリプト、
使用例、テスト、日英の文書を v0.3.0 と同じ内容に戻した。
v0.3.0 との差は版番号と変更履歴だけで、公開済みの版はすべて残した。

- **DAT の編集**　固定・自由形式とも、既存の実験系列を `exp_index` で選ぶ。
  先頭が EXAFS の固定形式では、ファイル名と使用点を変更してもビン範囲と
  k のべきを保持する。自由形式でも使用点の変更時に動径方向の範囲を保持する。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- **v0.3.5 からの移行**　形式判定は `dat.is_free_format()` と括弧を付けて呼ぶ。
  `add_experiment()` は公開 API に含まれない。作図用の計算名は
  `rmc_util.util.resolve_plot_cfg_name` の `resolve_plot_cfg_name()` で取得する。
  配置済みのスクリプトは自動更新されないため、[移行ガイド](docs/ja/guide/compatibility.md)を参照。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

### 公開前の作業記録（開発版、2026-12-31）

v0.3.5 の公開後、手元の実装、配布スクリプト、使用例、テスト、利用ガイドを
v0.3.0 に戻した。この開発版では DAT の形式を `dat.is_free_format()` で判定する。
公開した v0.3.5 では `dat.is_free_format` をプロパティとして読む。

`pyproject.toml` と `setup.py` の版番号も復元元の `0.3.0` に戻した。
公開済みの v0.3.5 までの配布物は変更していない。この時点では次の公開版の番号は未定だった。

## v0.3.5 (2026-12-31)

12月30日以降の一連の修正に重大な不具合が多数見つかったため、
[修正前の実装を復元した](https://github.com/ohara-lab-su/rmc_util/pull/111)。

- v0.2.22、v0.3.0、v0.3.1、v0.3.3、v0.3.4 で公開した変更を取り消し、
  ライブラリ、配布スクリプト、使用例、日英の文書を、2026年12月30日
  午前1時29分（日本時間）の公開ブランチにあった v0.2.21 系の内容に戻した。
  v0.2.21 公開後の文書とコード内の説明の訂正を含む。過去の配布版は引き続き利用できる。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- DAT の形式は再び `dat.is_free_format` と括弧を付けずに読む。
  v0.3.0 から v0.3.4 までの呼び出し方を使っている場合は、括弧を外す。
  FIT の作図対象の計算名は `Config.resolve_plot_cfg_name(".fit")` で取得する。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.4 (2026-12-31)

v0.3.1 と開発版 v0.3.2 の変更を取り消し、v0.3.0 と同じ動作に戻すための修正版。
v0.3.3 で復元したライブラリと配布スクリプトを引き継ぐ。

- **v0.3.1 の変更を取り消す**　配布用の `rmc_init.py` は、DAT の形式判定で
  `is_free_format()` を呼ぶほか、旧版の `is_free_format` プロパティにも対応する。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- **v0.3.2 の変更を取り消す**　`RmcPotHst` に `config` だけを渡した場合は、
  作業ディレクトリの `config.yaml` を読み直さず、渡された `config.cfg_name` を使う。
  `Config.load_yaml()` は空の YAML を設定項目なしとして扱う。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.3 (2026-12-31)

- ライブラリと配布スクリプトを v0.3.0 と同じ内容に戻した。
  配布用の `rmc_init.py` は、DAT の形式を判定するときに、v0.3.0 以降では
  `is_free_format()` を呼び、旧版では `is_free_format` プロパティを読む。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.2 (2026-12-31) — 未公開

[v0.3.3 の公開準備](https://github.com/ohara-lab-su/rmc_util/pull/109)で
以下の変更を取り消し、HST の計算名の取得と空の YAML の扱いを v0.3.0 に戻した。

- `RmcPotHst` に `config` だけを渡した場合は、v0.2.21 と同様に
  作業ディレクトリの `config.yaml` から計算名を取得する。
  `Config.load_yaml()` で空の YAML を読んだ場合も、v0.2.21 と同じく
  `AttributeError` が発生する。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.1 (2026-12-30)

- 配布の `rmc_init.py` で、DAT の形式を `rmc_dat.is_free_format()` で判定する。
  この初期化例を使うには v0.3.0 以降のライブラリが必要。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.4.0 (2026-12-30) — 未公開・撤回

[v0.4.0 の提案を公開前に取り下げ](https://github.com/ohara-lab-su/rmc_util/pull/107)、
開発版を v0.3.0 に戻した。その後、配布例の形式判定の変更を
[v0.3.1](https://github.com/ohara-lab-su/rmc_util/pull/108) として公開した。

- 配布版の `rmc_init.py` は `RmcPotDat.is_free_format()` を呼んで形式を判定する。
  このスクリプトを使うには `rmc-util` 0.3.0 以降が必要。
  固定、自由、自動判定の三通りと二つの保存方式を組み合わせた試験では、
  DAT の新規作成と再編集の出力が、全6通りで v0.2.21 とバイト単位で一致した。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.0 (2026-12-30)

- 固定・自由形式の DAT で、既存の実験系列を同じ `exp_index` で選べるようにした。
  ファイル名、使用点、重み、振幅や背景の設定を系列ごとに編集できる。
  固定形式では各系列の長さと追加の背景項を考慮し、先頭が EXAFS の場合も
  ビン範囲や k のべきを上書きしない。自由形式では EXAFS の使用点を変えても
  動径方向の範囲を保持する。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 形式判定を `dat.is_free_format()` に変更した。旧スクリプトでは括弧が必要になる。
  旧版の `add_experiment()` は内部処理に移した。複数系列を扱うときは、
  必要なレコードを含む DAT を開いて各系列を編集する。
  `Config` は初期値を保持し、計算名を変更した後の名前は `get_cfg_name()` で取得する。
  作図対象の探索は `Config.resolve_plot_cfg_name()` から
  `rmc_util.util.resolve_plot_cfg_name` モジュールの同名関数に移した。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 入出力、力場、実行処理、配布スクリプトの分岐と反復を整理した。
  v0.2.21 の配布例と比較し、形式の指定3通りと保存方法2通りの全組み合わせで、
  新規作成後と再編集後の DAT がそれぞれバイト単位で一致した。
  FIT の3種類の列から構造因子を求める処理も回帰テストに加えた。
  計算本体の最適化結果は比較していない。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 日英の利用ガイドと API の説明を、入力の作成、変更、実行、解析の順に照合した。
  [旧版からの移行と比較結果](https://github.com/ohara-lab-su/rmc_util/blob/v0.3.0/docs/ja/guide/compatibility.md)に、
  既存スクリプトの修正箇所、動作が変わる条件とテストの再現手順を記載した。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.22 (2026-12-30)

- DAT・FNC・TOP の編集、計算結果の読み込み、構造変換、力場の設定で、
  条件分岐と繰り返しの処理を実行順に追えるように整理した。
  公開 API と入出力形式は従来どおりで、既存の計算スクリプトをそのまま使える。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 日英の手引きに固定・自由形式の DAT 編集例を補い、自由形式で複数の実験を
  登録したときの選択方法と、SNC の配位数分布を読み取る方法を明記した。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- PyPI への公開後、v0.2.22 の変更を取り消し、公開直前の実装と文書に戻した。
  PyPI で配布した v0.2.22 の内容はそのまま残っている。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

[公開時の変更](https://github.com/ohara-lab-su/rmc_util/pull/104)を
[同日中に取り消し](https://github.com/ohara-lab-su/rmc_util/pull/105)、
開発版の番号を v0.2.21 に戻した。GitHub の v0.2.22 のリリースとタグは削除した。

## v0.2.21 (2026-12-26)

- 日英ドキュメントの入口を、単独計算、結果確認、RMC–DFT 連成の用途別に整理した。
  最初の計算では CFG と DAT の名前、実行ファイル、既存 DAT の読み込みを示した。
  力場設定のリファレンスには Sphinx で形式別のシグネチャと docstring を表示する。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.20 (2026-12-25)

- 日英の README と `ShikPotential` の説明に、SHIK の式と係数の出典、
  RMC_POT 用の外部二体表の生成、LAMMPS の `shik/wolf` による直接評価の
  違いを明記した。同じ力場を採用したときに共通する解析式と、カットオフの
  処理・表の補間によって評価値に差が出る理由を説明した。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.19 (2026-12-25)

- SHIK の二体表は `set_tabulated_shik_potential()` で生成し、固定・自由 DAT
  に登録できる。対応版 RMC_POT の LAMMPS SHIK は自由 DAT で
  `set_lammps_shik_potential()` を使う。`set_pair_potential()` は任意の
  外部二体表の登録に使える。 [設定例](docs/ja/potentials.md#shik-zeolite)
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 保存済みの自由 DAT では表形式と LAMMPS SHIK を切り替えられる。LAMMPS
  SHIK の係数ファイルが欠落している場合は本体の起動前に停止する。
  [切替手順](docs/ja/potentials.md#lammps-shik)
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 新規の自由 DAT を `init()` で作成した直後にも外部二体表を登録できる。
  新規登録で master・scalable の重みを指定すると、本体が読む数値の
  接頭辞 `m`・`s` を補う。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.18 (2026-12-25)

- 固定形式の拘束・最大移動距離・LJ 入力と、固定・自由形式の実験データ追加を用途別 API で扱えるようにした。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 自由形式 DAT をテンプレートなしで新規作成できる。実験データも自動収束判定もない計算で、実験の履歴の読込みを省く。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 日英マニュアルを再構成し、実際の CCl₄・Ar 入力に基づく9例、DAT の用途別 API、Packmol・VASP・RMC–DFT
  連携手順を追加した。Pages の Sphinx ビルドで配布パッケージを導入し、API をソースから生成する。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.17 (2026-12-24)

- 固定・自由 DAT の最大移動距離を `get_maximum_moves()` で取得できる。
  従来の `get_max_moves()` は廃止予定の互換名として使える。
  固定形式は先頭2値のタプル、自由形式は原子タイプ順の全値のリストを返す。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 固定形式の物理行操作 `get_line()`、`insert_line()`、`remove_line()` と、
  自由形式のキー・セクション操作 `get()`、`get_all()`、`add()`、`remove()`、
  `add_section()`、`remove_section()`、`initialize_sections()`、`section_count()`
  を内部化した。Python から計算条件を編集するには `RmcPotDat` の用途別メソッドを使う。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.16 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.15 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.14 (2026-12-24)

- POSCAR → CFG では元素記号行のある VASP5 を指定する。
  VASP4 を指定した場合は、必要な入力形式を表示する。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- 構造変換 CLI で、入出力先、元素数、座標形式、依存パッケージの不備を案内する。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- POSCAR → CFG に必要な `rmc-dft>=0.8.0` を標準のインストールで導入する。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.13 (2026-12-24)

- バグフィックス。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.12 (2026-12-24)

- `RmcPotDat.set_puremd_charge_model()` で PuReMD の `QEQ`、`EE`、
  `ACKS2` を自由形式 DAT に指定できるようにした。固定形式では警告を
  出し、DAT を変更しない。対応実行ファイルは RMC_POT の PuReMD 版
  v0.1.1 以降。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- 古典ポテンシャルのガイドに PuReMD 版と LAMMPS 版の DAT・Python
  設定例を追加し、電荷モデルと反復上限時の処理の違いを説明した。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.11 (2026-12-24)

- `set_lammps_potential()` と `set_lammps_debug()` で LAMMPS ReaxFF の
  DAT を設定できる。評価器の競合検査では現行と旧版のキーを認識する。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.10 (2026-12-22)

- `cfg2poscar.py` などの配布スクリプトを直接実行するときに、
  `python` で選ばれた Python を使うようにした。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- `cfg2poscar.py` は CFG の基底名またはファイル名を受け付け、
  元素順なしでも変換できる。単一の `.vasp` を `poscar2cfg.py` に渡すと、
  同じ基底名の `.cfg` を生成する。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.9 (2026-12-22)

- パッケージの `__version__` と `version.py` の `version()` で、
  インストールした配布物の版を取得できる。版番号は pyproject.toml で管理する。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.8

- `RmcPotDat.set_last_gen()` で固定・自由形式の候補生成回数を設定できる。
  `set_time_and_save()` は両形式で負値を候補生成回数として扱い、
  時間と生成回数は最後に指定した停止条件が有効になる。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.7

- 作図スクリプトを引数なしで起動するとき、`aaa` の出力がなく
  `config.yml` が空でも計算名の探索を続けるよう修正した。設定から
  決められないときは、同名の出力がある DAT で計算名を特定する。
  配置済みの旧スクリプトは、パッケージ更新後に対象ファイルを再配置する。
  [配置と更新](docs/ja/guide/installation.md)
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.6

- `plot_fit.py` の通常起動で、v0.2.5 から .fit の第2列しか描画されない
  回帰を修正した。計算 S(Q) と規格化実験 S(Q) の重ね描き、凡例、
  `<計算名>_sq.png` への保存を復元した。列と表の明示指定も引き続き利用できる。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- 作図スクリプトで計算名を省略したときは、従来どおり `aaa` の出力を
  優先する。対応する `aaa.*` がない場合は、設定と既存出力から候補を探す。
  計算名を明示した場合は指定した出力を使う。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.5

- `rmc_util install list` で同梱ファイルごとの配置コマンドと用途を表示する。
  従来の `rmc_util list` でも同じ一覧を表示する。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- `RmcPotFit` が .fit の各データセットを見出し付きで読み取り、
  `get_column()` で列を取得できる。`plot_fit.py` は最初の表の第2列を
  既定で描画する。`--column` と `--dataset` で列と表を選べる。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## PuReMD の復元資料

- GitHub の任意復元資料は、本体と同じ `VERSION 2023.1` と
  `PuReMD integration patch: 2` を別々に表示する対応ソースを用意する。
  [設定と復元手順](docs/ja/puremd.md)
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.4

- 自由形式 DAT に `RmcPotDat.set_puremd_qeq_failure()` を追加した。
  PuReMD 対応の RMC_POT では、PuReMD の QEq 反復上限警告を受けたときに
  続行・同一配置の一度だけの再評価・停止を選べる。固定形式 DAT は警告を出す。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- Linux 配布原版 v2023.1 を対象とする任意のソース復元用差分と SHA-256 一覧を
  対応版に合わせて更新した。[PuReMD の設定と復元](docs/ja/puremd.md)
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- 通常配布の wheel と sdist に Python 3.10 以上の要件を記録する。ソースツリー
  から Python 3.6 で雛形を配置するための入口は引き続き利用できる。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.3

- 自由形式 DAT の `RmcPotDat.set_puremd_debug()` で、PuReMD の試行ごとの
  詳細出力を切り替えられます。`[ GENERAL ]` に `PUREMD-DEBUG` を保存し、
  旧開発版の `PUREMD-TRACE` を取り除きます。固定形式で有効化を指定すると
  警告します。この設定には対応する RMC_POT 実行ファイルが必要です。
- PuReMD と Python/xreac の復元用パッチ、照合用 SHA-256、PuReMD の
  ビルド関連ファイルと日英の手順を公開ソースツリーに収録しました。
  [PuReMD の復元手順と詳細出力の設定](docs/ja/puremd.md)

## v0.2.2

### PuReMD 対応版 RMC_POT での ReaxFF

- RMC_POT++ v2023.1 の C++ から PuReMD の C API を同一プロセス内で呼び出します。距離検査を通った試行の全座標で ReaxFF と QEq を評価し、全系の ΔU [kcal/mol] をポテンシャル判定に使います。基準 U の更新は最終受理時だけです。v0.2.1 の Python/xreac は別の実行ファイルで既存の worker を呼ぶ経路です。
- `rmc_util` は `rmc_init.py` の `set_puremd_potential(force_field=..., sigma=..., total_charge=0.0)` で自由形式 DAT に係数パス、重み、総電荷を記録します。`config.yml` の `rmc_bin` で実行ファイルを指定し、従来の `rmc.py` で起動します。`USE-PUREMD` を省略するか `0` にすると従来のポテンシャル選択が有効です。
- van Duin らの式 (1)–(5) に基づく ReaxFF と Rappé・Goddard の電荷平衡を、Aktulga らの PuReMD 実装で評価します。RMC 側の新設箇所は全系エネルギーの受け渡しと −ΔU/(2σ²) によるポテンシャル判定です。σ² の単位は kcal/mol です。 [ReaxFF](https://doi.org/10.1021/jp004368u) · [QEq](https://doi.org/10.1021/j100161a070) · [PuReMD](https://doi.org/10.1137/100808599)
- C++ の変更とビルド設定のパッチ、照合用 SHA-256、PuReMD の環境・ビルドスクリプト、日英の復元手順と入力例を配布に追加しました。先行ビルドでは少数試行で棄却時の基準 U の保持を確認しました。現行 DAT 経路の確認は入力生成・再読込と HPC でのビルド・リンクまでです。 [実装・手順・検証](docs/ja/puremd.md)

### DAT API と既存ポテンシャル

- `set_pair_potential()` で SHIK などの二体表を自由形式と対応する標準固定形式の両方に設定できます。固定形式ではポテンシャル番号 `10` のブロックを使います。 [固定形式の条件](docs/ja/potentials.md#shik-zeolite)
- 自由形式の `set()` と固定形式の `set_line()` を内部化しました。設定項目別の `set_*()` を使います。
- `ShikPotential` は `rmc_util.potential_shik` から import します。旧 `rmc_util.potential` の再エクスポートを削除しました。

## v0.2.1

### ReaxFF 評価器と RMC_POT の rmc_util 対応版

v0.2.1 では、`rmc_util` に ReaxFF 評価器と常駐 worker を追加しました。RMC の試行中にこの評価器を呼び出せるよう、RMC_POT++ v2023.1 の C++ ソースも変更しました。以下、この変更を組み込んだ RMC_POT を **rmc_util 対応版** と呼びます。

- [van Duin らの結合次数と補正](https://doi.org/10.1021/jp004368u) を扱い、[Zhang らの式 (1) と補足 S3](https://doi.org/10.1063/5.0194486) を検討しました。係数の外部指定、周期像、直接解の部分電荷を照合できるため xreac 0.10.0 を採用しました。
- **C++ の変更**　`XreacWorker.h` と `XreacWorker.cpp` に常駐 worker との通信を実装し、`Makefile` にビルド設定を追加しました。`RMC_POT.cpp` は距離検査を通った試行の全座標をメモリから送り、直前の受理配置との全系エネルギー差 ΔU を使い、−ΔU/(2σ_U²) で先に判定します。基準エネルギーを更新するのは最終受理時だけです。
- **v0.2.0 からの移行**　通常の RMC の既定設定は変わりません。ReaxFF を使う場合は xreac 0.10.0 を別途導入します。RMC の試行に使う場合は対応版をビルドし、`config.yml` の `rmc_bin` にそのパスを指定します。作業用 `rmc_init.py` で自由形式の新規 DAT に CFG 型順の元素記号を設定し、`RMC_XREAC_*` で係数と重みなどを渡します。
- **確認範囲**　worker 単体の A→B→A と対応版の接続・正常終了を確認しました。試行ごとの棄却理由と対象材料での精度は未検証です。[選定根拠・数式・C++ の変更箇所とビルド手順](README_xreac.ja.md)

- **配布と復元**　wheel と sdist に日英の README・CHANGELOG・xreac 手順書、Pages 原稿、worker 単体試験例、C++ 4ファイル分の差分と照合用 SHA-256 を追加しました。[復元手順](README_xreac.ja.md) で原版と適用結果を確認できます。計算用の雛形は従来どおり10件です。
- `ReaxffPotential` の docstring で van Duin らの結合次数補正（式 3a〜3f）と結合エネルギー（式 5）の参照を修正しました。エネルギーの計算処理は変わりません。

- 公式 xreac v0.10.0 を使う ReaxFF 評価で、無効な結合次数項を指数計算前に除外してオーバーフローを防ぎ、力の計算を省きました。配置ごとに QEq を解きます。 [評価方法](docs/ja/potentials.md#reaxff-standalone)
- xreac の常駐プロセスを追加しました。起動時に係数と周期系を設定し、配置ごとの全系エネルギーを標準入出力の JSON で返します。 [通信形式](docs/ja/potentials.md#reaxff-worker)

## v0.2.0

### この版の位置づけ

RMC_POT を `rmc_dft` から切り出した後も、`RmcPot.postprocess()` には VASP 用の構造を出力する処理が残っていました。単独計算でも連成用の変換が走り、RMC の結果退避と次の VASP 計算への受け渡しが同じ後処理に結び付いていました。さらに、従来の POSCAR→CFG 経路で Cartesian 座標を分率座標として扱う問題が見つかり、生成した CFG を RMC_POT が読み込めない場合がありました。

**v0.2.0 は、RMC・VASP・RMC-DFT の3パッケージにわたる実行基盤の大規模改修のうち、RMC 側の責務を確立するマイナーリリースです。** RMC の入力・実行・退避と単独用の CFG 読み込みが `rmc_util` で完結するようにし、VASP との受け渡しは `rmc_dft` に移しました。

### 構造変換で引き継いだ実装

RMC 単独で使う原子系 CFG の読み込みは `rmc_util` が担当します。CFG→VASP の変換は `rmc_util.util.cfg2poscar` にあり、分離前と同じ関数で CFG 読み取り、半格子と中心基準座標の換算、VASP 形式への出力を行います。逆方向の POSCAR→CFG には `rmc_dft` が必要です。POSCAR または CONTCAR の Direct・Cartesian の判定と分率座標への変換は `vasp_util.VaspPoscar` が担当します。RMC_POT の単独計算と RMC の結果退避は `rmc_util` で利用できます。RMC-DFT では統合側が退避先の番号と次段階の構造を管理します。

### 変更点と互換性

- `RmcPot.cfg2poscar()` を廃止しました。変換には `rmc_util.util.cfg2poscar.cfg2poscar()` を使い、作業用 `POSCAR` が必要な場合は変換成功後に呼び出し元で配置します。
- 単独 RMC の自動退避先は `logN_rmc` の履歴で採番します。RMC と DFT 共通の通し番号は `rmc_dft` が管理します。
- POSCAR→CFG の入口を `poscar2cfg(cfg_name=..., poscar_name=...)` に統一し、旧公開名 `convert_to_cfg` を廃止しました。既存の `contcar2cfg()` と `vasp2cfg()` は入力名を指定して同じ変換を使います。
- Ctrl+C で中断したときは RMC 本体の停止を待ってから結果を退避します。10 秒で停止しない場合は、本体を停止してから退避します。
- `RmcPot.postprocess()` は既存の RMC ログと計算ファイルを収集・退避します。単独実行の後処理では `.vasp` を自動生成しなくなりました。相互変換を明示的に呼ぶ従来の入口は残してあり、利用時は `rmc_dft` が必要です。
- CFG の型順、座標変換式、出力レイアウトを維持しました。連成の POSCAR→CFG では `vasp_util` が入力を分率座標として渡し、`rmc_dft` の `poscar2cfg()` が従来の換算式と書式で CFG を出力します。
- 単独 runner の退避は明示した場合だけ実行します。連成では `rmc_dft` が通し番号と退避先を指定し、中断時もその回の途中結果を退避します。
- 単独起動例に、初期 CFG を用意する設定と退避先を明示する設定を掲載しました。 [計算ワークフロー](docs/ja/guide/workflow.md)

### v0.1.28 から移行するとき

- 単独起動の既定では結果を作業ディレクトリに残します。従来のように退避するには `postprocess=True` を指定し、必要なら `log_dir_rmc` も指定します。省略時は RMC のログだけを数えます。単独の後処理で名前付き VASP 構造が必要なら、CFG→VASP 変換を明示的に実行します。
- 旧版の同期実行には Ctrl+C のあとに本体の終了を待つ処理がなく、途中の CFG を書き終える前に退避できてしまいました。この版は本体の停止を待ってから退避します。連成の次回用 POSCAR 配置と再開段階の判定は `rmc_dft` の runner が担当します。
- 単独の退避、連成の連番と init 選択、SIGINT を受けてから CFG を書く模擬子プロセスでの VASP 再開をローカルで確認しました。実計算バイナリや PBS はこの検証に含みません。

## v0.1.28

- 配布 `rmc_init.py` の通常例は、配布設定の `SQ_AO40.txt` に対応する固定形式 X 線入力を生成します。Ni₃Fe₁ の外部重み例も固定形式とし、重みを内部計算する例は自由形式を使います。
- 固定・自由 DAT の setter は既定で変更を即時保存し、書き出した DAT を読み戻します。`auto_write=True` で通す場合は末尾の `write()` が不要です。`False` では新規 DAT も最後の `write()` で保存します。 [DAT の保存と設定順](docs/ja/api/rmc_pot_dat.md#dat-save-order)
- 自由形式の専用 getter は分割記述された単一タグを一つの設定として読みます。物理ブロックの番号、複数の実験・制約、繰り返しキーを保持し、制約の欠番や AENET の競合、表ポテンシャル登録後の元素順変更を検出します。 [自由形式 DAT API](docs/ja/api/rmc_pot_dat_free.md)
- 既存の実験と制約は番号ごとに編集できます。同じ X 線セットの係数モードは最後の指定が有効です。外部重みは対象ファイルを指定してから登録し、AENET から LJ に切り替えるときは先に AENET を解除します。 [DAT の保存と設定順](docs/ja/api/rmc_pot_dat.md#dat-save-order)

## v0.1.27

- **既定の元素順を変更しました。** CIF→POSCAR 変換で順を省略すると、CIF の原子サイトに各元素が最初に現れる順に、元素記号・個数・座標ブロックを揃えます。 [CIF 変換 API](docs/ja/api/util_cfg2poscar.md#cif2vasp)
- 既存の解析で従来の英字順を使う場合は、`cif2poscar.py --sort` または `cif2vasp(..., sort_elements=True)` を指定します。任意の順は従来どおり明示できます。CIF から順を一意に決められない場合は、出力前に停止して指定を求めます。 [構造変換コマンド](docs/ja/guide/installation.md#structure-conversion)
- 元の POSCAR の元素ブロック順が CFG の型順に引き継がれることと、初期化スクリプトがその順に合わせて新規 DAT を生成する手順を明記しました。 [構造変換コマンド](docs/ja/guide/installation.md#structure-conversion)

## v0.1.26

- 実験曲線全体の振幅倍率をフィットする設定に、固定・自由形式共通の `get_amplitude_scaling()` と `set_amplitude_scaling()` を追加しました。`get_renorm()` と `set_renorm()` も引き続き使えます。
- 標準の XRD 1 件の固定 DAT では、振幅倍率のスイッチとして `1` も読み取り、切替時には同じ行にある三次背景項の使用指定を保持します。
- 日英の設定手順と Ni₃Fe₁ の初期化例で、曲線全体に掛ける振幅倍率と、定数・一次・二次の加算背景項の違いを説明しました。 [振幅倍率と背景項](docs/ja/api/rmc_pot_dat.md#xray-fit-corrections)

## v0.1.25

- **自由形式 DAT の API 説明を整理。** 実験セクションの 0 始まりの番号と使用点の 1 始まりの番号、保存間隔の単位、結合角分布の幅、未設定時の戻り値と例外を明記しました。 [自由形式 DAT API](docs/ja/api/rmc_pot_dat_free.md)
- **固定・自由 DAT の FNC 設定を照合。** 両形式の共通メソッド、距離 FNC と TOP の切替、追加オプションの扱い、距離範囲を変更したときの保存先を記載しました。FNC ファイルの原子番号、制約タイプ、ペアの相互登録も説明を補いました。この更新による API シグネチャや入力ファイルの読み書き動作の変更はありません。 [FNC の設定](docs/ja/guide/constraints.md#fnc-dat-api) · [FNC ファイル API](docs/ja/api/rmc_pot_dat_fnc.md)
- README と Pages に、単独計算と RMC–DFT の連成での `rmc_util` の役割、および `rmc_dft` と `vasp_util` の担当範囲を記載しました。 [RMC–DFT の目的と設計](docs/ja/guide/architecture.md#rmc-dft-design)
- 配布設定に非周期実行ファイル `rmcp_nop.exe` の指定例を追記しました。 [コンパイルオプション](README.ja.md#rmc-pot-build-options)

## v0.1.24

- CIF→VASP、CFG→POSCAR、POSCAR→CFG の変換コマンド3本を同梱しました。POSIX の `rmc_util install` は、配置するすべての Python スクリプトに実行権限を付けます。 [変換コマンド](docs/ja/guide/installation.md#structure-conversion)
- CIF 変換は拡張子付きのファイル名に対応し、部分占有と同じ位置にある複数の原子サイトを検出すると出力前に停止します。検査を通過した場合は占有率の記載状況と出力順の元素別原子数を表示します。旧版の pymatgen ではライブラリ既定の分率座標の丸めを使います。
- Python 3.6 向け直接セットアップで、通常版と同じインストーラのソースから独立コマンドを生成するようにしました。RMC_POT の同期・非同期起動に Python 3.6 と互換性のあるテキストモード指定を使います。
- X 線の外部重みの列数推定から `math.isqrt` への依存を取り除き、SHIK、Thomas、固定 DAT の変更箇所の型注釈を Python 3.6 で評価可能な表記にしました。通常の pip 配布は Python 3.10 以上を対象とします。
- 非周期 Ni₃Fe₁ LDH の初期化例をソースツリーの `example/` に追加しました。RMC_POT に散乱重みを計算させる R20 の例と、外部重みのファイルを使用する例です。

## v0.1.23

- **API 変更。** X 線の振幅再規格化と定数・一次・二次背景補正に、固定・自由 DAT 共通の getter・setter を追加しました。標準の XRD 1件の固定 DAT で物理15〜18行目に対応する番号付き getter・setter は削除しました。 [旧名からの置き換え](docs/ja/api/rmc_pot_dat.md#xray-fit-corrections)
- 日英の README と Pages に、固定 DAT・自由 DAT と Python の設定の対応を記載しました。固定形式と自由形式 `#002`・`#003` で、設定・取得、DAT 出力、自由形式の三次背景項の保持を Python のメモリ上で確認しました。

## v0.1.22

- **Python 3.6 向けの直接セットアップを追加。** `python3.6 setup.py install` で、パッケージ本体を import しない `rmc_util` コマンドと7件のテンプレートを配置します。一覧表示、全件・個別の配置、既存ファイルのスキップと `--force` による上書きは従来どおりです。 [セットアップ手順](README.ja.md#python36-setup)
- CLI は `importlib.metadata` が使えない環境ではデータディレクトリからテンプレートを探します。CLI、CFG 読み込み、ゼオライト解析の型注釈を Python 3.6 で評価できる形式に変更しました。通常の pip 配布と計算 API の対象は Python 3.10 以上です。

## v0.1.21

- Linux 版 RMC_POT v2023.1 の非周期用 `NOPER=0`、Qn / SNC 用 `AGC=0`、ANN 用 `AENET=0` を独立した節にまとめ、生成バイナリ名、起動時の確認方法、`rmc_bin` の設定を記載しました。 [コンパイルオプション](README.ja.md#rmc-pot-build-options)
- 配布版 `rmc_init.py` のコメント例を含め、固定・自由 DAT と Python の対応を README に整理しました。固定形式の角度・配位数のレコードと、FNC・TOP、AENET・SHIK・Thomas の選び方と設定例を追記しました。
- Pages の旧 README 転載とコード例の再掲を、最新の README と目的別ガイドへの案内に置き換えました。
- **X 線の設定例を修正。** 手書き DAT と同じ条件になるよう、Python 例で振幅の再規格化と背景補正を明示的に無効にしました。配布版 `rmc_init.py` に対応するコメント例を追加し、固定形式の各行を操作するメソッドの説明を修正しました。 [固定・自由 DAT と Python の設定例](docs/ja/tutorial/input_editing.md#xray-dat)
- **非周期の半径と数密度の説明を更新。** 半径の必須条件、密度から有効半径を決める条件、起動時の座標の拡大・縮小を6つの計算例で示しました。固定 DAT・自由 DAT・Python の対応を別節にまとめ、数密度を明示的に上書きする場合の呼び出し順を配布版 `rmc_init.py` に追記しました。 [計算例](docs/ja/guide/input.md#noper-calculation) · [入力の対応](docs/ja/guide/input.md#noper-dat-python)
- **確認範囲。** 非周期と X 線重みをそれぞれ17条件で照合しました。DAT の書き出しは固定と自由 `#002`・`#003` を Python のメモリ上で確認し、座標補正は RMC_POT v2023.1 のソースと計算式で確認しました。RMC_POT の再実行は未実施です。

## v0.1.20

- **実験データの列選択と並べ替えに対応。** `set_exp_filename()` に `columns=` を追加し、元ファイル全体から使う列と出力順を指定できるようにしました。`set_xray_weights()` はファイル名を省略すると DAT の参照先を検証し、`weight_columns=` を指定するとそのファイルの係数列を選択・並べ替えできます。列を変更した結果は別ファイルに保存します。v0.1.19 のファイル名付き呼び出しも使えます。
- **自由形式の X 線部分散乱重みを切り替え。** `set_calculated_xray_weights(True)` は、ファイルの係数を選択済みでも RMC_POT の計算値に切り替えます。`set_calculated_xray_weights(False)` は右列の係数を使う設定で、引数省略時の既定値です。固定形式では右列の係数を使い、切替メソッドを呼ぶと警告を出して設定を維持します。
- 配布版 `rmc_init.py` と日英の文書に、固定・自由 DAT の直接編集と Python での列指定・係数切替の例を掲載しました。 [X 線の設定例](docs/ja/tutorial/input_editing.md#xray-dat)
- **確認範囲。** 実験ファイルの全 1,065 点を使い、固定・自由形式で列の並べ替えと元ファイルの保持を確認しました。自由形式 `#002`・`#003` の係数切替と複数 XRD の個別設定、固定形式での警告と設定保持を Python のメモリ上で確認しました。RMC_POT での再実行は未実施です。

## v0.1.19

- **X 線部分散乱重みを登録**。`RmcPotDat.set_xray_weights()` は、原子型数を明示して、Q ごとの係数を含む実験ファイルの点数・列数・規格化を検証します。固定形式では先頭の実験ブロックが X 線の場合にファイル名を設定し、自由形式では選択した XRD セットにファイル名と `READ-COEFFS = 1` を書きます。元の実験ファイルは保持します。 [X 線の入力例](docs/ja/tutorial/input_editing.md)
- **重み付きデータの設定例を追加**。配布版 `rmc_init.py` と日英の文書に、固定・自由 DAT の直接編集と Python の手順、減算定数・σ・部分重みの意味、`.expt`・`.pfq`・`.fit` の照合方法を記載しました。
- 配布 `rmc_init.py` のコメント例を含め、固定・自由 DAT と Python の対応を日英 README に掲載しました。周期・非周期の基本条件、実験データ、交換・履歴、FNC・TOP、幾何学的制約とポテンシャルの対応形式と入力例を確認できます。
- 自由形式の `set_fnc_switch(3)` は、v2023.1 が受け付ける `FNC-TYPE = MOVE_IN` を書きます。旧 Python が保存した `MOVE-IN` も読めます。
- **確認範囲**。実験ファイルの全1,065点を用い、固定と自由 `#002`・`#003` の登録、複数 XRD の個別更新、不正入力の拒否を Python で確認しました。今回の変更に対する RMC_POT 本体の再実行は未実施です。

## v0.1.18

- **非周期の球状試料用 DAT を設定。** 固定・自由形式に共通の `set_sphere_radius()` は、原子系 CFG v3 の総原子数と指定半径から球密度を求め、半径と密度を一緒に保存します。密度だけを更新する場合は `set_density_from_sphere_radius()` を使います。 [非周期入力ガイド](docs/ja/guide/input.md#noper)
- **既存 DAT を保全。** 開くときに Config の初期値を適用せず、`init()` に既存 DAT と異なる形式を明示すると `ValueError` が発生します。新規生成時は Config の初期値を適用します。
- **入力例を更新。** 配布版 `rmc_init.py` で固定・自由の新規作成と既存 DAT の利用方法を示し、日英の README と Pages に直接編集・Python の手順を記載しました。
- **確認範囲。** 固定・自由の入力生成と編集を Python 側で検証しました。RMC_POT 本体での計算は未確認です。実験データ0件の固定 DAT は、配布ランチャーの実験ファイル検査を通りません。

## v0.1.17

- **CFG から Thomas 用の周期結合表を作成**。`ThomasPotential.make_bonds_from_cfg()` が原子系 CFG v3 と元素順を読み、指定した Si–O・Al–O の距離範囲内で、T に4本、O に2本、各 O に Al は最大1個となるように結合を選ぶ。NetworkX の最小費用最大流を使い、成立する組合せの中から原論文の式 (1)・表 1 の調和結合項を基準に選ぶ。成立しない場合は距離範囲を保持し、選択できた本数と不足した原子番号を報告する。 [Thomas らの原論文](https://doi.org/10.1016/j.micromeso.2020.110119)
- **配布版 `rmc_init.py` の Thomas 例を更新**。`ThomasPotential.from_cfg()` で結合表を作り、式 (3)–(4)・表 2 に従って酸素型と電荷を割り当てる。確認済みの結合表を `from_file()` またはコンストラクターで渡す経路も利用できる。CFG の格子・座標の読み取りを `cfg2poscar()` と共有する。 [Thomas の設定](docs/ja/potentials.md#thomas-zeolite)
- **ポテンシャルの専用文書を整備**。日英 README と Pages に、RMC_POT 標準の結合・非結合項、外部二体表、SHIK、Thomas の使い分けと入力例をまとめた。結合表作成時の候補距離、RMC の配位数拘束、ポテンシャルの重みを区別した。 [古典ポテンシャル](docs/ja/potentials.md)
- **確認範囲**。周期境界をまたぐ結合、候補が競合するときの結合選択、結合不足の診断、TOP・LJ 設定のメモリ上での生成を確認した。Thomas を使った RMC 計算や物性の検証は未実施。

## v0.1.16

- **Thomas 力場の入力を追加**。既知の Na アルミノケイ酸塩骨格について、CFG 順の元素と確認済みの周期 T–O 結合から、`ThomasPotential` が架橋酸素の型、電荷、調和結合・角度を組み立てる。既存の TOP 出力と RMC_POT 標準の LJ＋Coulomb を使い、与えた骨格の結合を保ちながら形状を緩和する。Thomas, Nag, Yadav, Uniyal, Uma, Subramanian, *A new empirical potential for zeolite with variable Si/Al ratio: Simulations vs. experiments*, *Microporous and Mesoporous Materials* **300**, 110119 (2020) の式 (1) の結合・角度、式 (2) の非結合項、式 (3)–(4) の酸素型と表 1–2 を使用。RMC_POT の調和形式に合わせて係数の 1/2 と距離単位を換算した。配布例は Urey–Bradley 項を省き、Lorentz–Berthelot 則と明示した除外・カットオフを使う近似である。 [Thomas らの原論文](https://doi.org/10.1016/j.micromeso.2020.110119)
- **SHIK の定義元を明示**。`rmc_util.potential_shik.ShikPotential` で、Sundararaman, Huang, Ispas, Kob, *New interaction potentials for alkali and alkaline-earth aluminosilicate glasses*, *J. Chem. Phys.* **150**, 154505 (2019) の式 (1)–(3) と表 1–2 に基づく Na–Si–Al–O の距離表を生成する。Buckingham 型短距離項、短距離反発、Wolf 型静電項を使い、骨格結合の指定がない酸化物ガラス・融体などに適する。式、係数、外部表の出力方式および旧 import・`tabulate()` の互換性は維持した。 [SHIK 原論文](https://doi.org/10.1063/1.5079663)
- **既存の入力クラスを再利用**。自由形式の `set_lj_potential()` で LJ の距離パラメーターに算術平均を指定でき、結合・非結合に共通の `SIGMA-OVERALLPOT` も選べる。従来の幾何平均・個別重みを既定で維持し、配布版 `rmc_init.py` に Thomas と SHIK の選択例を併記した。標準の結合・非結合項、外部距離表、学習済み AENET の入力範囲を文書化した。 [RMC_POT 原論文](https://doi.org/10.1002/jcc.23058)・[選択と入力の手順](docs/ja/potentials.md)
- **確認範囲**。両力場の入力準備をメモリ上で確認した。Thomas の RMC 実行や物性の再現は未確認。

## v0.1.15

- SHIK のポテンシャル生成メソッドを `ShikPotential.make_potential()` に改名した。原論文の式から距離・エネルギーの eV 表を生成する。旧名 `tabulate()` は同じ実装を呼ぶ互換名として残した。
- 配布版 `rmc_init.py` は新規計算に `prefer_existing=False` を明示する。新規 DAT で `CHEMICAL-SYMBOLS` が未設定の場合は、`config.yml` の `element_info` の原子種順でキーと表参照を生成する。
- 表ポテンシャルを指定した継続計算（`prefer_existing=True`）は、保存済みの `[ NBPOT ]` 設定と参照表を使用する。設定の欠損・不一致や参照表の欠損・空ファイルはエラーになる。
- Linux 版 RMC_POT v2023.1 では、旧 kJ/原子ペア表の寄与が試行更新の `1e-10` しきい値を下回ると、受理判定が使う配列に反映されない。しきい値は `U / sigma²` の評価より前に適用されるため、`sigma` だけを変更しても旧表の問題は解消しない。 [SHIK の入力例と根拠](docs/ja/potentials.md#shik-zeolite)

## v0.1.14

- 自由形式 DAT の計算済み表に対するエネルギーの自動換算を修正。v0.1.13 が原子ペアあたりの kJ で出力した SHIK の表は、Linux 版 RMC_POT v2023.1 の試行時の内部しきい値を下回り、エネルギー差がポテンシャル判定に反映されなかった。`tables=` では `energy_scale` を明示し、そのスケールに合わせて `sigma` を指定する。配布版の `rmc_init.py` は `energy_scale=1.0` で eV 表を出力し、`sigma=0.237009665774` を使う。既存の表は `partials=` で参照できる。
- 完了ラン `05_chik_ev` で eV 表がポテンシャル判定に反映されたことを確認した。ソースの該当箇所、`E/kT` 表示の注意、採用した力場と RMC_POT の文献を古典ポテンシャルのページに記録した。 [SHIK 入力例と不具合報告](docs/ja/potentials.md#shik-zeolite)

## v0.1.13

- `ShikPotential` を追加し、Na–Si–Al–O 系の原子数から酸素の部分電荷を求め、SHIK の二体ポテンシャル表を生成できるようにした。
- 自由形式 DAT の `set_pair_potential()` に `tables` を追加した。`CHEMICAL-SYMBOLS` 順でペア番号を割り当て、既定で eV から原子ペア1組あたりの kJ に換算し、`.tabpot` と `[ NBPOT ]` の参照を出力する。既存の表を使用する `partials` も引き続き使える。
- 同梱の `rmc_init.py` に、Na ゼオライトで SHIK を使う自由形式の設定例を追加した。
- 同梱の `rmc_init.py` が未使用の `vasp_util` を読み込んでいた問題を修正した。RMC 側の `Config` を使い、RMC 単独で起動できるようにした。

## v0.1.12

- 結果を作図する `plot_fit.py`、`plot_hst.py`、`plot_ppcf.py`、`plot_ppcf2.py` を同梱した。
- `rmc_util list` で配置可能なファイルと用途を列表示し、`rmc_util install <ファイル名>` で個別に配置できるようにした。`.py` と `.yml` は省略できる。
- `rmc_util install all` と `rmc_util install script` を引数なしの `rmc_util install` と同じ一括配置の別名として追加した。

## v0.1.11

- 起動時の設定テンプレート `scripts/config.yml` を同梱し、`rmc_util install` で `rmc.py`、`rmc_init.py` と一緒に作業ディレクトリへコピーするようにした。既存の `config.yml` は通常スキップし、`--force` 指定時に上書きする。

## v0.1.10

### バグ修正

- `rmc_util install` 実行時に発生する循環インポートを修正。`rmc_pot_log.py` が誤って `rmc_dft.config` から `Config` を読み込んでいたため、参照先を `rmc_util.config` に変更し、`rmc_dft` から `rmc_util` への一方向の依存関係を維持した。
- Linux/macOS 環境で、インストールした起動スクリプト `rmc.py` に実行権限が付与されない問題を修正。POSIX 環境ではコピー時に実行権限を設定するようにした。
- `__init__.py` は静的な明示的インポートを維持し、`__getattr__` や遅延インポートによる回避策は採用しない。


- runner の分離を修正：`runners/run_rmc.py` から旧単独実行用の初期化処理を除去し、`scripts/rmc.py` が設定を初期化して引数を明示して runner を呼び出す構成に統一。

## v0.1.6
- `scripts/rmc.py` を薄い起動スクリプトとして追加。`python rmc.py` でパッケージ内の `rmc_util.runners.run_rmc` を起動する。`rmc_init.py` と併せて `rmc_util install` で展開する。実行処理本体はコピーしない。


### runner と編集用計算パラメーターの分離

- RMC の実行処理をパッケージ側の `rmc_util.runners.run_rmc` に配置し、利用者が編集する計算条件と分離した。
- 計算ごとの編集用ファイルは `rmc_init.py` とし、`rmc_util install` で作業ディレクトリに展開する。`rmc_init.py` からパッケージ側の runner を呼び出す構成とした。
- 同梱スクリプトの対象を **`scripts/rmc_init.py` のみ**に変更。実行処理の `rmc.py` は各作業ディレクトリへコピーしない。
- RMC 単独実行および統合実行のログ名決定・バックアップに用いる補助処理を追加。既存ディレクトリを毎回検索して次の名前を決め、番号は **0 始まり**とする。中央管理カウンターは使用しない。
- `install.py` の実装と `rmc_util install [--force]` の仕様は維持。通常は既存ファイルを保護し、`--force` 指定時のみ上書きする。
- `vasp_util` と同じ分離方針を採用し、`rmc_dft` は両者の runner を組み合わせる統合層とする。実行スクリプトの複製・散在とバージョン間の齟齬を減らす。

## v0.1.5

- `install_scripts.py` を `install.py` に変更し、CLI コマンドを `rmc_util-install` から `rmc_util` に変更した。
- `rmc_util install` で、編集用サンプルスクリプトをカレントディレクトリへコピーできるようにした。
- `rmc_util install --force` で既存ファイルを上書きできるようにした。`--force` を指定しない場合は既存ファイルをスキップする。
- 既存のスクリプト探索・コピー処理は維持した。

使用方法：

```bash
rmc_util install
rmc_util install --force
```

## v0.1.4

- rmc_util-install 対応
  サンプルスクリプトをカレントディレクトリにインストールする

## v0.1.0

### DAT free/fixed 対応拡張

RMC_POT マニュアルおよび規格サンプルに合わせ、`.dat` の free format / fixed format の取扱いを拡張した。
既存の実装方式を維持し、free format はセクション・キー構造、fixed format は物理行を基準として処理する。

### Free format

- `[ NBPOT ]` の Lennard-Jones 非結合ポテンシャル設定の読込・設定に対応した。
- `[ CUSTMOVE ]` の `NMOVED-ATOMS` および複数の `CUSTOM-LINE` の読込・設定に対応した。
- `[ LOCINV ]` の local invariance 設定に対応した。
    - `LOC-MODE`
    - `LOC-R-SPACING`
    - `LOC-INT-FROM_SIGMA`
    - `LOC-INT-FROM_SIGMA-MASTER`
    - `LOC-INT-FROM_SIGMA-SCALABLE`
    - `LOC-INT-TO`
- `[ NOPER ]` の非周期境界条件に対応した。
    - `SAMPLE-RADIUS`
    - `RECENTRE-SPHERE`
- `[ VIBRAMP ]` の `GAUSSIAN-SIGMA` の読込・設定に対応した。
- advanced geometric constraint の `[ CONC ]` の読込・設定に対応した。
- 既存の free-format セクション・キー処理を利用し、新しい汎用パーサや不要な抽象化は追加していない。

### Fixed format

- fixed format の既存の物理行ベースの処理方式を維持した。
- `_LOCAL_INV` 有効時の local invariance 行の読込・設定に対応した。
- `_NO_PERIODIC` 有効時の spherical sample 設定の読込・設定に対応した。
- `_VIBR_AMP` 有効時の vibrational amplitude の読込・設定に対応した。
- optional な fixed-format 行を既存方式のまま操作できるよう、指定した物理行への挿入・削除処理を追加した。
- fixed format の位置判定にはコメントを使用しない。コメント文字列の内容や表記には依存しない。
- UTF-8 で読めない既存 fixed-format ファイルに対して CP1252 読込のフォールバックを追加した。

### 対象

Ar potential、CCl4 atomic/molecular、local invariance、flexible molecule、non-periodic、vibrational amplitude、advanced
geometric constraint など、RMC_POT マニュアルおよび規格サンプルで使用される `.dat` 設定を扱うための拡張である。

## v0.0.5 - 2026-10-12

- README を更新し、インストール方法と現在の `rmc_util` の機能・利用方法の説明を改善。
- RMC_POT の fixed / free format を `RmcPotDat` の共通 API から扱えることを説明に追加。
- RMC-DFT などの上位ワークフローから RMC_POT をハンドリングする利用例を追加。

## v0.0.3

- LICENSE の追加

## v0.0.2 - 2026-10-07

- bugfix (モジュール周り)

## v0.0.1 - 2026-10-07

- RMC_DFT からの分離による import 調整

## v0.0.0 — 2026-10-07

### 初期リリース

- `rmc_dft` v0.6.13 から RMC 関連機能を分離し、`rmc_util` として独立した Python パッケージを作成。
- RMC_POT の入力データ・設定ファイルおよび出力データを扱うモジュールを収録。
- RMC_POT 関連のファイル変換・解析ユーティリティを収録。
- RMC 用 README とドキュメントを整備。

**由来:** 本バージョンの分離元は `rmc_dft` **v0.6.13**。
