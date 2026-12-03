# RMC_Util 開発引継書

更新日 2026-12-03。開発時の継続ルールは [AGENTS.md](AGENTS.md) に記載する。

## 分離の経緯と現在地

RMC_Util は、RMC_POT の入力準備・実行・結果解析を担う Python パッケージ。計算そのものは外部の RMC_POT 実行ファイルが行う。単独の RMC 計算と、`rmc_dft` が RMC と VASP を交互に実行するときの両方で使われる。

| 対象 | 照合した版 | 分離後の責務 |
| --- | --- | --- |
| `rmc_util` | 作業ツリーの `pyproject.toml` は 0.1.17。今回の比較元はローカルタグ `v0.1.16` | RMC_POT の入力・実行・解析と CFG 側の変換 |
| 添付 `rmc_dft.zip` | アーカイブ内の `pyproject.toml` は 0.7.15 | 両ライブラリを使った連成実行、構造の受け渡し、再開、手動順序、番号付き init |
| 添付 `vasp_util.zip` | アーカイブ内の `pyproject.toml` は 0.0.9。README と変更履歴の runner の説明は主に v0.0.8 | VASP 入力・起動・出力処理。VASP 側の計算条件は `vasp_init.py` で編集 |

- RMC 機能の分離元は `rmc_dft` v0.6.13。現リポジトリの [CHANGELOG.ja.md](CHANGELOG.ja.md) v0.0.0 と添付 `rmc_dft/CHANGELOG.ja.md` v0.7.0 が対応する。VASP の分離元は添付 `vasp_util/README.ja.md` の記載では RMC-DFT 0.7.10。
- 添付 `rmc_dft` は `rmc-util` と `vasp-util` に依存し、添付 `vasp_util` は `rmc-util` に依存する。現行 RMC_Util の配布依存にこの二つは含まれない。v0.1.10 の循環 import 修正では `RmcPotLog` の `Config` を `rmc_util.config` に戻した。現行パッケージの公開名は [__init__.py](src/rmc_util/__init__.py) で明示的に import している。
- 添付 `rmc_dft/src/rmc_dft/__init__.py` と `rmc_pot/__init__.py` は一部の旧 import を再公開する。後者のサブモジュール別名を `sys.modules` に登録するループはコメントアウトされている。移行時は旧 import の経路ごとに可否を確認する。
- v0.1.0 で固定・自由形式の入力対応を拡張し、v0.1.5 で CLI を `rmc_util install` に整理。v0.1.6 以降に起動ファイルと runner の分離を進め、v0.1.11 で `config.yml` を同梱。v0.1.12 では plot 4 本と CLI の一覧・個別配置を追加した。v0.1.13 では SHIK の表生成と、自由形式 DAT への計算済みポテンシャル表の登録を追加した。v0.1.14 では旧表の自動換算を廃止し、`tables=` で `energy_scale` の明示を必須にした。v0.1.6 の履歴には「起動ファイルを配布」と「init のみを配布」の記載が併存する。各版の配布内容を説明する際は該当版の設定を確認する。

## 入口から結果まで

1. **配布と作業ディレクトリ** — [pyproject.toml](pyproject.toml) の console entry point は `rmc_util.install:main`。配布ファイルの配置元は `share/rmc_util/scripts`。[install.py](src/rmc_util/install.py) はインストール先と配布物の記録から探索し、同名を重複させず名前順で扱う。現作業ツリーの `install`、`install all`、`install script` は一括配置、`install <名前>` は1件、`list` は名前と用途を列表示する。`.py`、`.yml` は個別指定時に省略できる。通常は同名ファイルをスキップし、`--force` で上書きする。POSIX では `rmc.py` に実行権限を付ける。
2. **単独 RMC の起動** — [rmc.py](scripts/rmc.py) がカレントディレクトリの `config.yml` を [Config](src/rmc_util/config.py) で読み、`RmcPotLog` と `RmcPotDat` を生成する。[rmc_init.py](scripts/rmc_init.py) の `run_rmc_init()` で計算条件を適用し、[run_rmc()](src/rmc_util/runners/run_rmc.py) に渡す。`Config` はインスタンスの YAML 読込とクラス側の `load_yaml()` を持つ。設定の更新範囲を変える場合は両経路を見る。
3. **入力と制約** — [RmcPotDat](src/rmc_util/rmc_pot_dat.py) は固定・自由形式の共通窓口。`init(prefer_existing=True)` は既存の `.dat` を優先し、先頭の `#002`・`#003` を自由形式として識別する。新規なら `use_free_format` を使い、`prefer_existing=False` で既存を再作成する際は `.bak_init` に退避する。固定形式は物理行、自由形式はセクションとキーが基準。FNC、topology、SNC はそれぞれ `rmc_pot_dat_fnc.py`、`rmc_pot_dat_top.py`、`rmc_pot_snc.py` を参照する。
4. **RMC の実行・後処理** — `run_rmc()` は呼び出し側から `config` と `rmc_dat` を受け取る。`RmcPot` の入力検査、FNC と cutoff の整合確認、外部実行を順に呼ぶ。後処理有効時は `finally` で結果整理・バックアップ・`<cfg_name>.vasp` への変換を行う。収束の判定と反復は `auto_converge` を指定した場合に行う。[RmcPot](src/rmc_util/rmc_pot.py) の前処理には既存 CFG が必要。初期構造を変換する場合は明示的に [変換ユーティリティ](src/rmc_util/util/) を呼ぶ。
5. **統合 RMC–DFT** — 添付 `rmc_dft` の通常 runner と sequence runner は `rmc_util.runners.run_rmc` と `vasp_util.runners.run_vasp` を呼び出す。通常は RMC 後の `<cfg_name>.vasp` を `POSCAR` に渡し、VASP 後の CFG を次の RMC に使う。通常 init は `rmc_init.py` と `rmc_vasp_init.py`。番号付き init と `CONTINUE_NUMBERED_INIT`、`restart`、手動シーケンスの処理は統合側を確認する。`RmcDft` クラスにも交互実行の API があるため、runner との呼び分けに注意する。
6. **結果の読取と作図** — `RmcPotLog` は実行ログと結果の収集、`RmcPotHst` は反復履歴と収束、`RmcPotFit` はフィット、`RmcPotPpcf` は部分二体分布を担当する。`plot_fit.py` は計算と実験の S(Q)、`plot_hst.py` は χ² の推移、`plot_ppcf.py` は原子種ペアの重ね描き、`plot_ppcf2.py` はペアごとのパネル表示。現作業ツリーの plot は読取クラスを `rmc_util` から import し、Matplotlib で描画する。

仕様調査は [日英 README の日本語版](README.ja.md)、[Pages の作業別案内](docs/ja/guide/task_map.md)、[入力・出力の詳説](docs/ja/reference/index.md)、[API](docs/ja/api/index.md) から始め、対象ファイルと実装に戻って確認する。統合側の移行経緯は添付 `rmc_dft/README.ja.md` と `CHANGELOG.ja.md`、VASP 単独実行は添付 `vasp_util/README.ja.md` と `CHANGELOG.ja.md` が入口。

## Na–Si–Al–O の SHIK 入力

`ShikPotential.make_potential()` が原論文の式 1–3、表 1–2（DOI 10.1063/1.5079663）から距離 [Å] と
エネルギー [eV] の表を10ペア分作る。自由形式 DAT の `set_pair_potential(tables=...)`
で `energy_scale` と、それに対応した `sigma` を明示する。既存表の参照は `partials` を使う。
標準の SHIK 表は短距離項 8 Å、Wolf 項 10 Å で、`cutoff=shik.cutoff` を指定すると
`CUTOFF-TAB = 10` を出力する。RMC_POT v2023.1 は指定値と表の最終距離の小さい方を
実効上限とするため、DAT だけを 8 Å にすると 8 Å 以上の Wolf 項が除外される。

v0.1.13 の自動換算を使った旧 `04_shik_kj_per_pair` 試行では、原子ペアあたりの kJ の表と
`sigma=3e-12` を使用した。表は読み込まれ、7,678,050 試行すべてがポテンシャル判定を
通過した。10 ペアの値は履歴中で初期値から変化しなかった。Linux 版 v2023.1 の試行更新で
`POT_SPLIT_LOW` 未満の尺度にある値が別配列に入り、今回の TABULATED の判定に使う
主配列に合算されなかった。公式 v2023.1 Linux 検証例には TABULATED の入力一式と
保存済み試行履歴が含まれていなかった。

配布版 [rmc_init.py](scripts/rmc_init.py) の「古典ポテンシャル」に eV 表
（`energy_scale=1.0`、`sigma=0.237009665774`）を記載した。完了済みの `05_shik_ev` は
8,045,241 試行中 463,984 件をポテンシャル判定で棄却した。
kJ/mol で同じ重みになる入力の組は `96.4853321233` と `2.32807359935`。その尺度での
RMC 試行結果は未確認。ソースの挙動、`E/kT` の注意、文献と公開例の根拠は
[Pages の古典ポテンシャル](docs/ja/potentials.md#shik-zeolite) に記録した。
単位の修正は日英の変更履歴の `v0.1.14` に記録した。旧単位の値が試行更新時に
別配列へ振り分けられる処理は `U / sigma²` より先であり、`sigma` だけの変更では
受理判定への反映は回復しない。

v0.1.15 の配布版 init は `RmcPotDat.init(prefer_existing=False)` で新規 DAT を生成する。
計算済み表を登録するときに `CHEMICAL-SYMBOLS` が未設定なら `Config.element_info` に指定された
CFG の元素順で、キーとペア参照を作る。`prefer_existing=True` では保存済みの TABULATED
設定と表を検証して使用し、欠損・空の表・設定不一致は起動前にエラーにする。
検証は既存 DAT がない状態からの入力生成と、継続時の欠損・不一致を含めてメモリ上で
実施した。RMC バイナリと HPC 側のインストールへの反映は未確認。

## 外部古典ポテンシャルの入力を作るクラス

Pages の日英目次から [古典ポテンシャル](docs/ja/potentials.md)・[Classical potentials](docs/en/potentials.md) を直接開ける。標準項と外部表の入力、SHIK と Thomas の使い方、検証範囲をこのページで案内する。

- SHIK の定義元は `rmc_util.potential_shik.ShikPotential`。`rmc_util.potential.ShikPotential` は既存 import の互換経路。`make_potential()` の式・係数・出力スケールは従来どおり。第2列を無換算で読む v2023.1 と、極小の値を試行受理が拾わない経路は従来の SHIK 節を参照する。
- SHIK の外部表は既存の `RmcPotDatFree.set_pair_potential()` と `write_pair_potential_file()` で部分番号の対応・整形・保存を行う。Thomas は論文係数を既存の `RmcPotDatTop` と `set_lj_potential()` に渡し、RMC_POT 標準の `NB-TYPE = LJ` で LJ＋Coulomb、`[ BPOT ]` で調和結合・角度を評価する。SHIK は計算済みの距離–エネルギー表を `NB-TYPE = TABULATED` に渡して補間する。Thomas 用に追加した DAT の指定は LJ の距離パラメーターの混合則とポテンシャル全体の重みだけ。
- `ThomasPotential.make_bonds_from_cfg()` は CFG v3 の周期 T–O 候補から、T に4本・O に2本、各 O の Al は最大1本という条件で結合表を選ぶ。候補の距離範囲を保持し、調和結合項の費用が最小の組合せを選ぶ。成立しない場合は選べた本数と不足した原子番号を報告する。CFG 読込みは `cfg2poscar` と共有し、選択には NetworkX の最小費用最大流を使う。
- `from_cfg()` または既知の結合表の `from_file()` で酸素型と電荷を割り当てる。 `make_potential()` は Table 1・2 の係数から保存前の TOP と標準 LJ の設定を返す。配布版 init の Thomas 節では `from_cfg()` を使い、重みを `config.yml` の `thomas_potential_sigma` に明記する。非結合設定と Urey–Bradley 項の扱いは Pages を参照。
- **結合選択の入力検証**。周期境界をまたぐ合成 CFG、候補が競合する場合の Al–O–Al 除外、必要本数に届かない CFG のエラーを確認した。既存の CFG→VASP 変換結果は同一入力で旧実装と照合した。本番の RMC 計算は未実施。英語版 `docs/en/potentials.md` はローカルにあり、Git の追跡対象にはまだ含まれていない。
- **残る確認**。著者の MD 入力で非結合の混合則・除外・静電打ち切りを確認し、周期境界をまたぐ参照構造でエネルギー差を比較する。RMC の実行や試験入力の実ファイル出力はこの修正で行っていない。

## 検証状況と次に確認すること

| 項目 | 確認済みと残り |
| --- | --- |
| v0.1.11 の配布 | 過去のローカル検証で wheel と sdist の3ファイル収録、wheel を入れた仮想環境で YAML の配置・読込・上書き制御を確認済み。日英 Pages の HTML 生成も確認済み。当時の検証結果であり、他の版の配布検証とは区別する。 |
| v0.1.12 の配布 | 前回の模擬検証で7ファイルの一覧・列揃え、全指定、拡張子あり・なしの個別指定、スキップと上書きを確認。次は実際の wheel/sdist 内容、隔離した環境での CLI、実データでの plot 4本、日英 HTML を確認する。 |
| v0.1.13 の準備 | メタデータ、7 ファイルの配布設定、日英の SHIK 例と参照先、`vasp_util` を読み込まない配布版 init を確認。書き込みをメモリ上で捕捉し、10 ペアの表、kJ 換算、`[ NBPOT ]` の順序、既存の `partials` と COORD・SNC の扱いを確認した。wheel/sdist と Pages HTML のビルドは未実施。 |
| 単独起動時の依存 | v0.1.13 で `scripts/rmc_init.py` の未使用の `vasp_util` インポートを除去した。`scripts/rmc.py` と配布版 init は RMC 側の `Config` を使う。ローカルの `vasp_util` は VASP 側の `Config` を持ち、配布メタデータで `rmc-util` に依存する。 |
| ログと再開 | [next_log_dir_name()](src/rmc_util/util/find_next_log_index.py) は既存の `log<番号>_rmc`・`log<番号>_dft` の両方を走査し、最大の次を採番する。空のディレクトリでは実装上は 0 始まりで、同関数 docstring の「1」と不一致。統合側の再開判定を照合してから説明や仕様を変更する。 |
| 統合と障害時 | 添付三者の組合せで、通常・手動シーケンス、既存ログからの再開、番号付き init、Ctrl+C や実行失敗時の結果退避は未実行。添付 VASP runner は処理失敗時に `sys.exit(-1)` を呼び、RMC runner の `False` 返却とは扱いが異なる。呼び出し側を含めて確認する。 |
| 公開 | [Pages workflow](.github/workflows/pages.yml) は main への push または手動起動で [docs/build.sh](docs/build.sh) を実行し、Sphinx の英語出力を公開ルートにも配置する。[PyPI workflow](.github/workflows/publish-pypi.yml) は GitHub Release の公開または手動起動で配布物をビルド・公開する。今回はローカル設定の確認まで。リモートの公開状況は未確認。 |

v0.1.15 のバージョンと日英の変更履歴を作業ツリーで更新した。README、Pages、関連 docstring を `v0.1.14` からの差分と照合した。今回の確認は入力例・実装・文書の静的確認。パッケージと Pages のビルドおよび RMC 計算は未実施。ステージング、コミット、タグ作成、公開は利用者が行う。

v0.1.16 は論文係数からの Thomas 入力、既存 SHIK 入力の選択、組み込み項・外部二体表・AENET の対応範囲を日英の README、変更履歴、Pages に反映した。実データでの Thomas RMC 実行と物性の検証は未実施。

v0.1.17 は CFG からの Thomas 周期結合表の選択、配布版 init の CFG 入力例、日英のポテンシャル専用節を追加した。バージョンと日英の変更履歴を揃えた。英語 Pages 原稿 `docs/en/potentials.md` は未追跡のため、リリース時に追跡対象へ含める必要がある。本番 RMC の実行や物性の検証は未実施。

0.1.17 の wheel・sdist を隔離した一時ディレクトリで作成した。配布メタデータの版と NetworkX 依存、wheel の同梱7ファイルと Thomas の CFG 入力例を確認した。日英 Pages は英語の未追跡原稿を含めてローカルで生成し、目次とコード例を確認した。公開反映は未実施。
