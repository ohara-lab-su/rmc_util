# RMC_Util 開発引継書

更新日 2026-12-13。ローカル確認時の基準は `main` の `a55fc26`（タグ `v0.2.0`）。通常配布の TOML は `0.2.2`。このリリースの差分の基準はローカル `v0.2.1`（`a8d0ca05a88b65deb768b58686850f04d9a83f46`）。以下の旧版の記録は当時の検証結果。開発時の継続ルールは [AGENTS.md](AGENTS.md) を正本とする。

`v0.2.12` は `set_puremd_charge_model()` を追加した版。通常配布と
雛形配置の版は `pyproject.toml` と `setup.py` に対応する。
日英の古典ポテンシャルガイドに両評価器の DAT と Python の指定を記載する。

## PuReMD の通常起動と配布原版からの任意の復元

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

現行の対応ソースは `rmcpot_relaxFF/v2023.1_ReaxFF/Source/` にある。
同系列の `build_rmc_pot.sh` で構築し、`config.yml` の `rmc_bin` に
`v2023.1_ReaxFF/bin/rmcp_puremd_agc.exe` の絶対パスを指定する。
`rmc_init.py` は `set_puremd_potential()` で自由形式 DAT に
`USE-PUREMD = 1` を書き、`rmc.py` は実行ファイルを起動する。
過去の検証記録にある `v2023.1_PuReMD` は当時のフォルダー名。

`reproduction/puremd/` は Linux 配布原版 v2023.1 から対応ソースを作る場合の
資料。パッチの適用対象は公式アーカイブを新規展開した原版である。復元する
受理判定と `PUREMD-DEBUG` の処理は rmcpot `5aeba4096d22d703dee1d3198c802a628c41cf73` に対応する。
`RmcPotDat.set_puremd_qeq_failure()` は自由形式 DAT に `PUREMD-QEQ-FAILURE`
を書く。警告への対応は RMC_POT の C++ が行う。任意の復元差分も同じ設定に対応する。
手順は [PuReMD の設定と任意の復元](docs/ja/puremd.md) を参照。

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`set_puremd_charge_model()` は `PUREMD-REAXFF-CHARGE-MODEL` を自由形式 DAT の
`[GENERAL]` に単一値で書く。固定形式では警告を出す。現行の
rmcpot_relaxFF の PuReMD ソースに対応し、同梱の任意復元パッチには
このキーは含まれない。[電荷モデルの指定](docs/ja/puremd.md#puremd-の電荷モデルを選ぶ)

## v0.2.4 の構成（2026-12-21）

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

`set_puremd_qeq_failure()` は通常の DAT 生成経路で QEq 警告時の選択を記録する。
対象の機能は RMC_POT v2023.1 向けの PuReMD 連携にある。GitHub の
Linux 原版復元用差分は、起動時に `VERSION 2023.1` と
`PuReMD integration patch: 2` を表示するソースに対応する。
PyPI の v0.2.4 に含まれる復元資料と GitHub 上の訂正版は区別する。
通常配布の Python 下限は `pyproject.toml`、旧 Python の雛形配置は `setup.py` の
直接実行がそれぞれ担当する。[両形式の API と設定](docs/ja/puremd.md)

## v0.2.3 の公開と確認（2026-12-20）

比較基準は GitHub の正式版タグ `v0.2.2`（`f733c9f`）。通常配布と
Python 3.6 のテンプレート配置用セットアップの版を 0.2.3 に揃えた。
TOML が参照する復元ファイルと日英 Pages 原稿を Git の公開対象に含める。
タグ `v0.2.3` の配布時点では、同梱差分はエネルギー評価に対応していた。

PR #70 のマージ `e1310b5c3a7ed067bfdfe13788b8530e7725f4cc` を
`v0.2.3` として公開した。Pages は英語・日本語の公開ページで版と設定手順を
確認した。PyPI では wheel と sdist の配信を確認した。

PyPI の JSON と wheel のメタデータは Python 下限を `>=3.6` と表示する。
タグの通常版設定 `pyproject.toml` は `>=3.10`。この差は解消しておらず、
GitHub Release に通常配布の利用条件を追記した。次回の配布前に、
通常ビルドのメタデータと旧 Python 用テンプレート配置の入口を照合する。

## v0.2.2 の配布と C++ の復元

v0.2.2 では、Linux 原版 v2023.1 と対応版の差分を `reproduction/puremd/` に収録した。
当時の原版と復元後のソースは、それぞれの SHA-256 で照合した。
共有の [README_PuReMD.ja.md](README_PuReMD.ja.md) は開発・実測の経緯と出典を保持する。英語のビルド・検証文書は [README_PuReMD.md](README_PuReMD.md)。両方を通常配布に含める。
xreac の v0.2.1 用ハッシュは当時の TOML と評価器に対応する。

Mac の作業ツリーから隔離先に複製し、公式 Linux 用アーカイブへのパッチの適用、
原版5件・復元後9件の SHA-256、PuReMD 関連のシェル構文を確認した。新規 DAT の
PuReMD 設定を生成・再読込して無効化まで確認した。wheel/sdist の版と同梱ファイル、
雛形10件、日英 HTML とパッチのダウンロードを確認した。既存の Pages 原稿には
別箇所の参照等の警告が残る。RMC 計算や PuReMD の再ビルドは行っていない。

## PuReMD のデバッグ設定名（2026-12-20）

自由形式 DAT の `[ GENERAL ]` で使う試行詳細の設定名は `PUREMD-DEBUG`。
`RmcPotDat.set_puremd_debug(True)` が 1、False が 0 を書く。
設定時は旧 `PUREMD-TRACE` 行を削除する。RMC_POT 全体の
`DEBUG` とは独立し、固定形式で有効にする要求には警告を出す。
このキーに対応した PuReMD 版で使う。

## PuReMD の通常表示と詳細出力（先行実装、2026-12-20）

自由形式の `RmcPotDat.set_puremd_trace(True)` は `[ GENERAL ]` に
`PUREMD-TRACE = 1` を保存できる。False またはキー省略時は通常表示。
固定形式で有効化を求めた場合は警告する。使用にはこのキーに対応した
rmcpot の `v2023.1_PuReMD` ビルドが必要。
macOS の新しい実行ファイルで、既定時0件と有効時20件の詳細行を
確認した。Linux と配布パッケージへの反映は未確認。

## PuReMD 直接連携の追加記録（2026-12-13）

rmc_util の [README_PuReMD.ja.md](README_PuReMD.ja.md) と、zeolite、rmcpot の各直下の README_PuReMD.md を同一内容で保ち、以後も三者の SHA-256 を照合する。既存の xreac 連携を比較用に残し、rmcpot の別ツリー `v2023.1_PuReMD/Source` で直列 libpuremd の C API を呼ぶ。rmc_util の Python 実装と配布設定に変更はない。新規 DAT の生成と `config.yml` の `rmc_bin` を既存の仕組みで扱う。

初期確認は C++14 構文、CMake 構成、Makefile ドライラン、S3 の型対応を含む模擬 API 試験。2026-12-13、zaiene-hpcs2024 で PuReMD `7276c1545a029ae438f0a6bbc2f4a2147822695c` の公開 ZIP を `~/pubRemod/` に保存。旧案のホーム直下の取得先は使用せず、同フォルダ内の `PuReMD-<コミットID>/` で直列 libpuremd.so をビルドした。Mac の対応版から 49 ファイルを rsync し、照合後に `~/rmcpot/v2023.1_PuReMD/Source/` で `make -j2 AGC=0` を実行。`rmcp_puremd_agc.exe` のリンク先実体、6 関数、未解決シンボルなしを確認。実環境は Intel MKL 2023.2.0 を自動検出し、LD_LIBRARY_PATH がない場合は MKL 3 本が欠落する。再確認は README_PuReMD.md の 4.2、4.4 の共有ライブラリ検査、4.7 を使う。S3 の実読込、電荷、A→B→A の ΔU、棄却時の基準保持、所要時間は未確認。RMC 計算は未実施。

同日、公開版を再調査した。GitHub Releases は0件、タグ v1.0-rc1 は2019年の候補版で、連携に必要な C API のうち4関数を公開ヘッダーに宣言していない。確認時の main 先頭 7276c154（タグなし）を再採用した。両方ともパッケージ表示は 1.0。zaiene-hpcs2024 の ~/pubRemod/ を空にして再取得・再ビルドし、ZIP、展開ファイル一覧、共有ライブラリの SHA-256 と既存実行ファイルのリンクを再確認した。選定根拠と確認先は README_PuReMD.ja.md 記録4の第4節、ビルド記録は同機の ~/pubRemod/README.md。

続いて記録5で版別リンクを採用。zaiene-hpcs2024 の ~/rmcpot/v2023.1_PuReMD/Source で make -B -j2 AGC=0 を実行した。ヘッダー、-L、DT_RPATH は ~/pubRemod/v7276c1545 以下。current を切り替えても実行ファイルはこの版を使う。ログは ../build-v7276c1545.log。実行ファイルの SHA-256 と再検査方法は README_PuReMD.ja.md 第4.6–4.7節と第5節を参照。RMC 計算は未実施。

記録6で実エネルギーを確認。zaiene-hpcs2024 の ~/pubRemod/10_puremd/ に初回の12生成（10試行・5受理）、比較プログラム、compare.log、再現手順 10_puremd_README.md を保存。S3、モデル2の同一座標で両終点と4元素の変位を比較し、ΔU の最大差は 6.08×10⁻⁷ kcal/mol。両実装で vdW 方式混在の警告あり。検査対象と残る項目は README_PuReMD.ja.md 第5節を参照。

記録7で試験記録を整理。~/pubRemod/10_puremd/10_puremd_README.md に、係数と照合値、両系の座標・総電荷・セル、9原子と1,512原子の全11評価、xreac の初回失敗と完了、PuReMD の12生成、再実行手順を集約。comparison.sha256 は係数と両ランの入力・ログなど23ファイルを対象とする。

記録10で RMC_POT の PuReMD 対応版に `PUREMD_TRIAL` を追加。Mac の `v2023.1_PuReMD/Source/RMC_POT.cpp` を変更し、zaiene-hpcs2024 へ同期して `v7276c1545` 固定で再ビルドした。~/pubRemod/11_puremd_trace の2ラン各12生成で、棄却16件では基準エネルギーの保持、受理8件では候補値への更新を照合。XRD 側を強めた試験ではエネルギー判定通過後の棄却と次試行への基準値引継ぎも確認した。実行条件、全ログ、照合手順は試験ディレクトリの 11_puremd_trace_README.md と README_PuReMD.ja.md 第5節に記録。

記録12で PuReMD の起動表示を修正し、係数パス、sigma、総電荷を実際の設定値から表示するよう変更した。Mac から zaiene-hpcs2024 に2ファイルを同期し、全49ファイルを照合した。差分のビルド・実行はまだ行っていない。詳細は README_PuReMD.ja.md 第5節。

記録13で連携実装者 K.NAKADA (kengo.nakada@mat.shimane-u.ac.jp) を RMC_POT 側の該当コードと README に明記。起動設定と初期 U をコンソールと有効な RMC ログへ同じ書式で出す。Mac から同期した後、HPC 2024 で `v7276c1545` 固定版をリンクした。再現条件、ビルドログ、ハッシュは README_PuReMD.ja.md 第5節と rmcpot 対応版 Source の専用 README を参照。RMC 起動は未実施。

記録14で記録13の実行ファイルを zaiene-hpcs2024 の `~/pubRemod/12_puremd_startup/` で12生成した。係数パス、sigma、総電荷、初期 U の標準出力・RMCログの一致と、初期 U が試行1の基準になることを確認。原版 v2023.1 からのパッチ、適用後49ソースの照合、環境、入力とログを専用READMEとともに同フォルダに保存した。

記録15で PuReMD のC++アダプターを `reset2` 再利用に変更。固定版で外挿次数を両方5にし、各QEqをゼロ初期値から開始する。既定の再利用ではモデル2の最大ΔU差が0.00463181 kcal/mol、ゼロ初期値では出力精度で0。HPCへ同期してビルドし12生成を検証。ソースの根拠、パッチ、実測、限界は `zaiene-hpcs2024:~/pubRemod/13_puremd_reset2/13_puremd_reset2_README.md`。

記録16で原版とPuReMD対応版のMakefile、オプションごとの機能、DATと評価器の関係を照合。2024で代表構文と依存を確認した。`I32=0` は現状8バイト、AGC+AENETでは原版と対応版とも `histnew.bns` エラー。PuReMD対応版は常時 `_PUREMD` でDATからLJ・TABULATED・ANNに切替不可。NOPERではPuReMD初期化が停止する。機能別の根拠・制限・再現手順は README_PuReMD.ja.md 第5節。計算やソース変更は未実施。

記録17でPuReMDの組込みをMakefileの `PUREMD=1/0`、計算ごとの選択を自由形式DATの `[GENERAL]` に置く `USE-PUREMD = 1` に分離した。設定を省略した既存DATでは従来評価器が選ばれる。Macの対応版5ファイルをHPC 2024へ同期し、通常、PuReMDなし、AGC＋AENET＋I32併用を別名でビルド・リンクした。I32は実際の `longint` が4バイト、無指定は8バイト。ANNの数値評価および新しい実行ファイルでのRMCは未実施。手順・差分・依存は [README_PuReMD.ja.md](README_PuReMD.ja.md) の記録17、HPCの証跡は `~/rmcpot/v2023.1_PuReMD/build-datselect/`。

原版と対応版の再確認で、`_AENET` ビルドが空の `[AENET]` で停止し、原版の古典ポテンシャルと ANN の混在入力では ANN が優先されることを確認した。AENET と古典ポテンシャルは別々の計算とする。採用構成は `PUREMD=1 AGC=0`、`AENET` 未指定、DAT は自由形式で `USE-PUREMD=1`。記録17の AENET 併用構成はリンクまでの検証。標準経路と AENET の対応は [README_PuReMD.ja.md](README_PuReMD.ja.md) 第5節を参照。

続くHPC 2024の `~/pubRemod/14_puremd_datselect/` では同じCFGで各12生成。キー省略と明示0は標準ビルドと出力5種がバイト一致し、明示1はΔUで棄却した3件すべてで次試行の基準Uを保持した。詳細は同所の `14_puremd_datselect_README.md`。

内部化前の模擬試験では、Macで自由形式DATにPuReMDの設定を追記して、`rmc.py` から係数・sigma・総電荷の引継ぎ、試行ログ保存、HST読込みを確認した。現在は自由形式の `_set()` と固定形式の `_set_line()` を形式別クラス内部に置き、上位 `RmcPotDat` は両方を転送しない。この内部化の時点では配布例の汎用書換え呼出しを外し、PuReMD対応版のDAT仕様を日英ガイドに残した。

Macの一時ディレクトリで、上位の汎用書換えへのアクセスが未初期化でもDATを生成しないこと、固定・自由の `set_density()` が保存後に正しく反映されること、自由形式のXRDの2番目だけを `set_calculated_xray_weights()` が変更することを確認した。実際のRMC計算は行っていない。

SHIKの `set_pair_potential()` を固定・自由で共通化。表の正規化、番号付け、ファイル出力は既存ファイル `rmc_pot_dat_free.py` 内の形式に依存しない `RmcPotTabulatedTable` を共有する。固定の位置指定レコードと自由形式のタグを扱う処理は各形式クラスに置き、上位 `RmcPotDat` は形式判定と委譲を担う。固定側は番号10の可変長ブロックと後続レコードの位置を扱う。標準固定形式（XRD 1件または実験0件、前置拘束レコードなし、FNCなし）に対応。PuReMDの `set_puremd_potential()` は自由形式の選択キーを設定し、固定形式では警告を出す。Macの一時ディレクトリでSHIKの10表・ペア番号・重みの一致、固定の後続行、継続読込、PuReMD設定の競合を検証した。実際のRMC計算は未実施。

SHIKの旧自由形式出力との互換性は、Macの一時ディレクトリでGitの変更前 `503aa1c` と現行コードを比較した。同じ組成・CFG型順・eVスケール・重みで、自由形式DAT、10個の表、公開表ライターが直接出す表の計12ファイルはバイト単位で一致。保存済みDATと表の継続経路も照合した。生成メソッドの `tabulate()` は引き続き `make_potential()` の別名。旧モジュールのimportのみ削除済み。

モデル1（`AO40/01`）の試行 `08_shik` を基準に [PuReMD・外部散乱重みの入力例](example/rmc_init_AO40_puremd_weighted.py) を追加。HPC 2024 の `~/zeolite/AO40/01/10_pubremod/` に同じ例を `rmc_init.py` として配置した。HPC のインストール済み `rmc_util 0.2.1` で一時ディレクトリに DAT を生成し、ポテンシャル選択以外の入力と拘束が試行08に一致することを確認した。実計算は未実施。起動と係数の条件は計算フォルダの `10_pubremod_README.md` に記載。

PuReMD が要求していた `RMC_PUREMD_*` を自由形式 DAT の `PUREMD-FILE`、`PUREMD-SIGMA`、`PUREMD-TOTAL-CHARGE` に移した。Mac の対応版 Source にある読み取りと DAT 再出力を揃え、`set_puremd_potential()`、配布例、モデル1の入力例も更新した。新規 DAT に係数パスと正の sigma が必要。固定形式の警告と無効時の従来経路を保持。再開時は保存済み DAT の設定値を引き継げる。現行のビルドと使用条件は [連携 README](README_PuReMD.ja.md) を参照。

PuReMD の依存環境は HPC 2024 の `~/pubRemod/env_puremd.sh` で設定する。ビルドは PuReMD の `~/pubRemod/build_puremd.sh` と RMC_POT の `~/rmcpot/v2023.1_PuReMD/Source/build_rmc_pot.sh`。正規の実行ファイルは `rmcp_puremd_agc.exe`。RMC_POT のビルド用オーバーレイと起動方法は [連携 README](README_PuReMD.ja.md) 第4節。

## v0.2.1 の ReaxFF 評価器と RMC_POT の rmc_util 対応版

[rmc_util の開発記録](README_xreac.ja.md) に候補選定、関連3パッケージの座標処理、実装式、入力と起動、C++ 4ファイルの変更、判定と検証範囲を集約。日英 Pages は対応する原稿を include する。[復元用差分](reproduction/xreac/rmc_pot-2023.1.patch) と原版・対応版・Python の SHA-256 一覧を `reproduction/xreac/` に置く。Python は 0.2.1 の評価器・worker・試験例と TOML の実ファイルを用いる。Git 除外の `work/README_xreac_reproduction.md` は配布設定と式番号を修正する前の記録。復元には日英手順書の第2節と同一版の配布物を使う。調査と検証の原資料は zeolite の `zeolite_force_field_review/README_xreac.md` に保存。実装更新時は双方の版と差分を再照合する。C++ 側の変更は `rmc_util` の実装記録に含む。対応版のソースは `v2023.1_xreac_server/Source` にあり、現時点では原版と別管理。C 版の作成後に予定する公開・マージと Python パッケージの版管理を区別する。論文と補足・係数は zeolite 側で保管し、日英の解説には書誌情報と原典へのリンクを記載する。

### 0.2.1 の配布・復元の照合

- 通常の配布は `pyproject.toml` で管理する。wheel では `share/rmc_util/` に日英の README、専用手順書、CHANGELOG、Pages 原稿、TOML、`example/test_reaxff_worker.py` と `reproduction/xreac/` を配置する。Python 3.6 用の直接セットアップは従来の雛形配置専用。新しい配布ファイルは `scripts/` の外にあり、CLI の選択対象には入らない。
- macOS 上の作業コピーで Python 3.12.11、setuptools 80.10.2 により sdist を作り、その展開先から wheel を作成。隔離 prefix に依存追加なしで導入し、両配布物の文書・試験例・復元資材等121件を原稿と照合した。PDF と係数は両配布物ともゼロ。CLI の一覧、個別配置、残り9件の一括配置、全10件のスキップと強制上書きを確認した。
- 各配布物の差分を別々の v2023.1 Linux 配布原版のコピーに適用し、対応版の C++・Makefile 4件が作業ツリーとバイト単位で一致。Python は v0.2.0 のコピーに両配布物からそれぞれ3件と TOML を反映し、`src/`・`scripts/`・`example/` と TOML を照合した。日英 Pages を隔離先で生成し、警告は変更前と同じ英語40件、日本語41件。今回の確認では C++ の再ビルド、worker のエネルギー評価、RMC 計算を行っていない。
- 次版で評価器、worker、試験例または TOML を変更した場合は、対応する版の実ファイルと `rmc_util.sha256` を再照合する。対応版の更新時は第2節の配布原版・差分・適用後4件を一組として検証する。

## v0.2.0 のディレクトリと実行経路

| 場所 | 役割 |
| --- | --- |
| [src/rmc_util/](src/rmc_util/) | `Config`、実行と入力検査の `RmcPot`、収集・退避の `RmcPotLog`。`RmcPotDat` が共通 API を提供し、`RmcPotDatFixed`／`RmcPotDatFree` を保持して形式別処理に委譲する。FNC・TOP・SNC は対応する専用クラス、出力読み取りは `RmcPotFit`・`RmcPotHst`・`RmcPotPpcf`。SHIK・Thomas は各ポテンシャルクラスを使う。 |
| [util/](src/rmc_util/util/) | CFG→VASP、CIF→VASP、原子系 CFG の読み取り、単独採番など。旧 POSCAR→CFG の入口は明示利用時に `rmc_dft` へ委譲。 |
| [runners/](src/rmc_util/runners/) と [scripts/](scripts/) | `rmc.py` → `rmc_init.run_rmc_init()` → `run_rmc()`。配布元は `scripts/` の10ファイルで、起動・設定、変換3本、作図4本を含む。`rmc_util install` の実装は `install.py`。 |
| [example_inside/](example_inside/) | Ni₃Fe₁ の通常・外部重み設定例。配布用 `rmc_init.py` と独立した試料例で、TOML の配置対象には含まれない。 |
| [docs/ja/](docs/ja/)・[docs/en/](docs/en/) | `guide/`、`tutorial/`、`reference/`、`api/` を日英で対応させる。運用仕様は [実行ガイド](docs/ja/guide/workflow.md) と [v0.2.0 の変更履歴](CHANGELOG.ja.md) に記載。 |

単独 runner では入力検査と FNC 整合確認 → 本体 → 明示時のみ収集・退避 → HST 集計。単独の自動退避先は `logN_rmc`。連成 runner が渡す共通番号の退避先は再採番しない。同期実行中の Ctrl+C では子プロセスの終了を最大10秒待ち、必要時は停止させ、呼び出し元で退避する。連成で次回の `POSCAR` を用意するのはこの退避の後で、`rmc_dft` が担当する。

構造変換の式、型順、出力書式を分離前の実装から引き継ぐ。CFG→VASP のライブラリ関数は名前付き `.vasp` を出力し、作業用 POSCAR へのコピーは必要な CLI または連成 runner が行う。VASP 形式の読み取りを RMC の後処理に持ち込まない。入力生成と実験データの整形は分け、通常は固定形式、自由形式が必要な場合は設定例で明示する。当初の AO20 では Si/Al≈2.5、K あり、H なしの自由形式が個別指定で、`rmc_init.py` は設定のみ、実測 `KAO2p5.dat` の整形は別処理とする合意だった。これは汎用テンプレートや Mac の実装とは別の作業条件。

直近の照合では、VASP 分離直前の通常・手動例との採番と番号付き init の一致、実際の SIGINT を使った模擬 RMC→VASP 再開、日英 Pages のローカル生成を確認した。実 RMC_POT・HPC・PBS での再計算は未確認。通常配布の `pyproject.toml` は v0.2.0 だが、旧 Python 3.6 向け経路の `setup.py` の版表記は v0.1.28 のまま。旧経路を用いる場合は通常配布と分けて確認する。

## 開発の目的と現在地

RMC–DFT 全体は、実験データに合う構造を RMC で探索し、DFT のエネルギー・力を使った構造緩和、機械学習ポテンシャル、古典分子動力学（MD）を組み合わせて構造を評価・改善するための統合計算ツール。現在の連成は、RMC_POT で得た構造を VASP に渡し、緩和後の構造を次の RMC 計算に戻す交互実行が中心。RMC 側と VASP 側は、連成と単独計算の両方で使えるよう、それぞれの Python パッケージに分離した。

| パッケージ・工程 | 進んだこと | 残ること |
| --- | --- | --- |
| `rmc_util`（RMC 側） | 固定・自由 DAT の共通 API、実験データと X 線重み、構造制約と FNC・TOP、非周期球状試料の入力を整備した。古典ポテンシャルの標準項・外部表に加え、SHIK・Thomas の入力生成と学習済み AENET の設定に対応する。起動、結果退避、CFG–POSCAR 変換、ログ・履歴・フィット等の解析を単独計算と連成で共用する。 | Linux での非周期本計算、Thomas の実計算、HPC での再実行、複数実験の出力確認が残る。各機能の確認範囲は下記の検証記録を参照する。 |
| `vasp_util`（DFT 側） | VASP の入出力、起動、結果処理を分離し、単独利用できる [Python パッケージとして公開](https://pypi.org/project/vasp-util/)。現行の連成では VASP による構造緩和を担う。 | DFT 側の追加改修は今後の整備対象。連成側と組み合わせた動作の確認には対象版を揃える。 |
| `rmc_dft`（統合側） | RMC_POT と VASP の交互実行、構造の受け渡し、ログに基づく再開、手動シーケンスを担当する。 [公開パッケージ](https://pypi.org/project/rmc-dft/) | 通常・手動シーケンス、既存結果からの再開、中断時の退避を対象版の組み合わせで実行確認する。ポテンシャルの学習や古典 MD を連成工程として組み込むのは今後の開発範囲。 |

RMC 中の古典ポテンシャルや学習済み AENET は、RMC_POT が候補構造のエネルギーを評価するために使う。古典 MD を独立工程として連成することや、ポテンシャルを学習することは別の工程。RMC 側の設定と適用条件は [ポテンシャルガイド](docs/ja/potentials.md) に記載した。

### 今回の文書更新と公開状況

- `rmc_util` の日英 README、Pages の入口と設計ページを `64a5eb7` で更新した。単独ツールの機能一覧に加えて、分離元の RMC–DFT で今も RMC 工程を担っていること、現行の連成と今後の統合構想、`vasp_util` の公開先を冒頭から確認できる。ローカルの文書リンクと差分を確認した。 [日本語 README](README.ja.md) · [英語 README](README.md) · [設計ページ](docs/ja/guide/architecture.md#rmc-dft-design)
- 別チェックアウト `/Users/nakada/zaiene_dev/ohara-lab-su` の `index.md` と `index.en.md` では、既存の「計算・データ解析: RMC source (公開)」の導入文に関連ツール全体の流れを記載する。webPDF で実験散乱データから求めた PDF は RMC 側の入力につながり、後続の MD・MLP・DFT はエネルギー・力を扱う計算側に位置づける。古典力場による MD と機械学習ポテンシャルによる MD は、VASP と連成する現行の RMC–DFT を広げる方向。`index.md` を日本語の正本とし、`index.en.md` はその翻訳に揃える。日英の掲載位置と既存リンクの保全をローカル差分で確認した。
- PyPI の `rmc_dft` と `vasp_util` の公開ページは前回確認済み。今回の文書変更に対する Pages のビルド、公開サイトへの反映、HPC・計算環境への反映は未確認。

### v0.1.28 の準備

- `pyproject.toml` と Python 3.6 向けの `setup.py` を `0.1.28` に揃えた。通常配布は Python 3.10 以上、3.6 向けの直接セットアップは従来の経路を使う。
- 固定・自由 DAT の保存・再読込、番号を指定した実験・制約の編集、ポテンシャル切替を日英の README・変更履歴・Pages と公開 docstring に反映した。既定の `auto_write=True` で即時保存に対応する setter だけを使う例には、末尾の `write()` が不要。 [日本語変更履歴](CHANGELOG.ja.md#v0128) · [英語変更履歴](CHANGELOG.md#v0128) · [DAT の保存と設定順](docs/ja/api/rmc_pot_dat.md#dat-save-order)

- Python 3.6 対応はコード上で照合した。配布入口・パッケージ・例の Python 39ファイルを3.6の構文で解析し、型注釈1,807件を点検した。DAT の読書きと再読込で使う `pathlib`・`shutil` の API は3.6で利用できる。直接セットアップは `dataclasses` のバックポートを依存関係に含む。
- 両配布設定の配布ファイル10件と版番号を照合した。日英 README の一括保存例と、固定・自由それぞれの Pages の即時保存例を合成入力で実行して再読込した。日英の Sphinx ビルドで新しい節へのリンクを確認し、警告はローカルタグ `v0.1.27` と同じ英語54件・日本語55件だった。wheel・sdist の作成と RMC_POT 本体の実行は未実施。

### v0.1.27 の準備

- v0.1.26 からの実装差分は、CIF→POSCAR 変換の既定の元素順と、従来の英字順を選ぶオプション。構造から CFG の型順を引き継ぎ、その順で新規 DAT を生成する手順を日英文書に明記した。メモリ上の変換検証と未確認事項は [構造変換から新規 DAT まで](#structure-to-new-dat) に記載した。 [日本語変更履歴](CHANGELOG.ja.md#v0127) · [英語変更履歴](CHANGELOG.md#v0127)
- `pyproject.toml` と Python 3.6 向けの `setup.py` を `0.1.27` に揃えた。配布物と Pages のビルドは未実施。

### v0.1.26 の準備

- v0.1.25 からの実装差分は振幅倍率 API と固定 DAT のフラグ処理。振幅倍率の切替、旧名との互換、自由形式の背景フラグの保持、固定形式の三次背景使用フラグの保持を Python のメモリ上で確認した。RMC_POT 本体は未実行。 [日本語変更履歴](CHANGELOG.ja.md#v0126) · [英語変更履歴](CHANGELOG.md#v0126)
- リリース準備では、両配布設定がバージョンだけの変更であること、配布ファイル10件の一致、日英の API シグネチャ、README・Pages のリンク先を確認した。配布物と Pages のビルドは未実施。

### v0.1.25 の準備

- 自由形式 DAT と FNC の docstring を、実装と RMC_POT v2023.1 マニュアル I.N、II.C.2、II.G などに照合した。固定・自由形式の FNC 共通呼び出しと、モード 4 からの切替および空のオプションを渡した場合の差を日英 README・Pages・API に反映した。 `set_fnc_distance_ranges()` は両形式とも既存 `.fnc` を即時更新する。 [日本語変更履歴](CHANGELOG.ja.md#v0125) · [英語変更履歴](CHANGELOG.md#v0125)
- Python の構文、docstring を除いたソースの一致、両形式の FNC 切替・空オプション・距離範囲の更新をメモリ上で確認した。RMC_POT 本体の計算は未実施。配布メタデータは通常の `pyproject.toml` と Python 3.6 向け直接セットアップの `setup.py` で揃えた。
- リリース準備では、両配布設定のバージョンと配布ファイル10件、日英 API ページに掲載したシグネチャ478件、追跡対象 Markdown の相対ファイルリンクと今回追加したアンカーを照合した。wheel・sdist の作成と Sphinx の HTML ビルドは未実施。

## 作業を再開する順序

POSCAR から作る CFG の型順は、変換に実際に使った POSCAR の元素ブロック順で決まる。元素順を調べるときは、元の POSCAR、必要に応じてその CIF と変換時の指定を先に確認する。新規 RMC 計算では、作業ディレクトリの `rmc_init.py` または指定の試料別スクリプトが、その型順に合わせた DAT を `RmcPotDat` の公開 API で生成する。既存 DAT の利用が明示された場合は専用の読込例を選ぶ。 [構造変換から新規 DAT まで](#structure-to-new-dat)

1. `AGENTS.md` とこの引継書を読み、対象チェックアウトの `git status --short`、`git log -5 --oneline`、必要なタグ・差分を確認する。前回の観測は該当版に結び付ける。設定ファイルや作業ツリーに利用者の編集がある場合はその内容を起点にする。
2. `git ls-files` でルートから構成を確認する。対象機能を `scripts/` の呼び出し、共通 API、形式別実装、保存結果、RMC_POT 本体の順に追う。仕様を変える前に関連ファイル全体と既存例を読み、周期・非周期、固定・自由、新規・既存のどの経路に変更が必要かを確認する。
3. RMC_POT の仕様は対象版の公式マニュアルとソースで照合する。非周期の従来の調査資料は `~/Desktop/RMC/01_section_A.pdf` から `06_section_F.pdf`、`~/Desktop/RMC/RMC_POT/Source_RMC_POT_lin_2023.1.tar.gz` と `~/Desktop/RMC_POT_2023.1_NOPER_HANDOFF.md`。これらはリポジトリ外の資料。非周期はマニュアル I.R、固定形式は II.C、実験データは II.E を起点にし、v2023.1 の `RunParams.cpp` の読込みと照合する。要点は [入力ガイド](docs/ja/guide/input.md) にも残している。
4. 実装が必要なら、最初に使い方と出力する DAT の具体例を決める。次にその操作を成立させる責務のある箇所を直し、通常の入口から検証する。作業後はこの引継書の現状と検証結果を更新し、永続する新しい規約があれば `AGENTS.md` に記載する。

ローカルの追跡ファイルを扱う範囲と、計算・外部資料・環境操作・公開に必要な許可は `AGENTS.md` と依頼時の指示で確認する。手順や過去の実行記録は、その操作の許可を意味しない。

## 現行の機能と責務

| できること | 実装・編集先 | 境界と確認点 |
| --- | --- | --- |
| 固定・自由 DAT の生成と編集 | [RmcPotDat](src/rmc_util/rmc_pot_dat.py)、[固定](src/rmc_util/rmc_pot_dat_fixed.py)、[自由](src/rmc_util/rmc_pot_dat_free.py) | 共通の setter で基本条件を適用する。固定は物理行と付随レコード、自由はセクションとキーを扱う。 |
| 回折・分布・EXAFS データの指定 | DAT の実験条件とデータファイル | GR、ND、XRD、EXAFS など。データの列・単位・散乱係数は測定種別に従う。パッケージの基本例は X 線1件。 |
| 幾何学的制約と FNC・TOP | [制約ガイド](docs/ja/guide/constraints.md)、[FNC](src/rmc_util/rmc_pot_dat_fnc.py)、[TOP](src/rmc_util/rmc_pot_dat_top.py) | cutoff、配位数、角度分布、Qn/SNC、結合原子価などを設定する。自由形式は専用 setter があり、固定形式では制約の件数に対応する物理レコードが必要。`.fnc` の距離制約と `.top` の結合情報は別入力。 |
| 球状試料の非周期入力 | [入力ガイドの NOPER](docs/ja/guide/input.md#noper)、[RmcPotDat](src/rmc_util/rmc_pot_dat.py) | 固定・自由で共通の球半径・数密度 API を使う。実行は NOPER ビルドの RMC_POT が行う。 |
| ポテンシャルの登録 | [古典ポテンシャル](docs/ja/potentials.md)、[配布版 init](scripts/rmc_init.py) | 自由形式の標準 LJ＋Coulomb、結合・角度、外部二体表、学習済み AENET の参照を設定できる。SHIK は外部表、Thomas は TOP と標準 LJ を使う。 |
| CIF から VASP、CFG と VASP の相互変換、TOP 変換 | [cif2vasp](src/rmc_util/util/cif2vasp.py)、[cfg2poscar](src/rmc_util/util/cfg2poscar.py)、[poscar2cfg](src/rmc_util/util/poscar2cfg.py)、[GROMACS TOP 変換](src/rmc_util/util/gromacs_top_to_rmc_top.py) | `cif2vasp()` は元素順を揃えて分率座標の VASP 5 形式を出力する。配布スクリプト `scripts/cif2poscar.py` の引数は入力名、出力名、元素順。入出力の拡張子は省略でき、出力名の省略時は入力と同じ基底名。元素順の引数は、`rmc_dft` の独立変換例と同様に文字列で渡し、共通の `parse_elements()` がカンマ区切りとファイル名を解釈する。R20 の試料別初期化例に対応する Ni、Fe、O 順の出力例は `python cif2poscar.py alpha_sheet_Ni75Fe25_R20 aaa Ni,Fe,O`。従来の Fe、Ni、O 順を再現する出力例は `python cif2poscar.py --sort alpha_sheet_Ni75Fe25_R20 aaa`。HPC の Python 3.6.10 で `.cif` の重複と pymatgen の `frac_tolerance` 非対応が報告された。拡張子は変換関数で付与を判断し、追加キーワード非対応時は pymatgen の既定の丸めで読む。旧版の呼び出しは模擬し、pymatgen 2025.10.7 で添付 R20 CIF から VASP テキストをメモリ上に生成して Ni、Fe、O の順と112、36、302原子を確認した。HPC での再実行は未確認。CIF に 1 ではないサイト占有率や同じ位置に複数の原子サイトがある場合は、該当サイトを報告して POSCAR 出力前に中止する。組成を正規化して表示した比ではなく、個々の座標とサイト占有率を判定する。変換時は占有率 1 の明記数と省略数、出力順の元素別原子数をログに表示する。添付の alphaLDH、R20、R28、R40 で占有率 1 の明記数がそれぞれ 168、450、878、1794、全件とも省略なしであることを確認した。 |
| 起動、ログ整理、収束評価、解析と作図 | [runner](src/rmc_util/runners/run_rmc.py)、[RmcPot](src/rmc_util/rmc_pot.py)、[出力ガイド](docs/ja/guide/output.md) | 本体は外部実行。Python は実行前検査、結果退避と変換、オプションの収束ループ、ログ・履歴・フィット・部分相関・SNC 出力の読取を担う。 |

<a id="structure-to-new-dat"></a>

### 構造変換から新規 DAT まで

1. **CIF → POSCAR。** [cif2vasp()](src/rmc_util/util/cif2vasp.py) は `primitive=False` で読み、pymatgen が対称操作を適用して得たサイトから座標と原子数を出力する。P1 の R20 では提示されたサイトの初出順が `Ni O Fe`、原子数は `112 302 36`。既存解析の英字順を再現する `--sort`（Python は `sort_elements=True`）では `Fe Ni O`、`36 112 302` になる。`element_info` で任意の元素順を指定できる。変換は元素記号、元素別個数、対応する座標ブロックを同時に並べ替える。POSCAR の元素記号行だけの置換は、既存の座標ブロックに別の元素を割り当ててしまう。
2. **POSCAR → CFG。** [poscar2cfg()](src/rmc_util/util/poscar2cfg.py) は POSCAR の個数行の順に型番号を割り振り、座標をその順で書く。CFG 自体には元素記号を書かない。`Fe Ni O` の出力からこの経路で CFG を作れば、型1は Fe 36原子、型2は Ni 112原子、型3は O 302原子。R20 の非周期例で指定された中心合わせと一辺80 Åの箱の準備は別工程。
3. **構造から引き継いだ型順で新規 DAT を生成。** [rmc.py](scripts/rmc.py) は `config.yml` を読み、作業ディレクトリの `rmc_init.py` の `run_rmc_init()` を呼んでから runner を起動する。配布版および [R20 の試料別例](example_inside/rmc_init_Ni3Fe1.py)・[外部重みを読む R40 の例](example_inside/rmc_init_Ni3Fe1_weighted.py) は `init(prefer_existing=False, ...)` で新規生成し、試料条件を setter で設定して `write()` する。R20 と R40 の例の `Ni Fe O` は、その順の構造を入力に用いる例で、`set_element_info()` が自由 DAT の `CHEMICAL-SYMBOLS` にその順を記録する。元の POSCAR が `Fe Ni O` なら、初期化スクリプトは `set_element_info(["Fe", "Ni", "O"])` で CFG に引き継がれた順を記録し、型別・原子対別設定もその順に対応させる。外部散乱重みは列を対応する原子対順に揃える。内蔵重みは RMC_POT が型別濃度と元素の散乱因子から計算する。
4. **計算後の CFG → POSCAR。** [RmcPot.postprocess()](src/rmc_util/rmc_pot.py) は RMC の結果を収集・退避する。連成時は `rmc_dft` が `config.element_info` を CFG 型順で対応づけ、`vasp_util` の POSCAR 出力を呼ぶ。

P1 の提示座標の抜粋は出力と一致した。pymatgen の読み書きを模擬した検証では、`--sort` で従来の元素ブロックとブロック内座標順を再現し、P-1 の展開済みサイトを保持した。自動順、明示順、曖昧な入力・不正な指定・部分占有・重複サイトの出力前停止も確認した。計算に使用された作業ディレクトリの初期化スクリプトと CFG、実際の R20 全体および P-1 の再変換は未確認。

P1 の合成サイトを使った再検証では、CIF の読込と POSCAR の出力を模擬し、既定順・英字順・明示順のすべてで元素と座標の組が一致することを確認した。続けて当時の `convert_to_cfg()`（現行では `poscar2cfg()`）をメモリ上で実行し、型別個数と座標順が各 POSCAR に対応することを確認した。


AO20 の元の `POSCAR0` は Cartesian 指定で、従来の読込では座標を Direct として扱ったため、先頭原子の CFG の x 座標が 9.934536268 になった。当時の `convert_to_cfg()` の POSCAR 読み込みに `vasp_util.VaspPoscar` と同じ座標形式の判定・倍率適用・Cartesian から Direct への変換を移植した。既存の CFG 変換式と出力処理は維持した。Mac の一時ディレクトリで、AO20 の実データと同じ構造の Direct 版を既存 CLI に通して全4,002原子の CFG 座標が一致することを確認した。合成データでは一様倍率・負の体積指定・3成分倍率、斜交格子、Selective dynamics 付きの入力を確認した。hpcs2024 の既存 CFG・インストール済みパッケージへの反映および RMC_POT 本体による再実行は未実施。

現行 v0.2.0 の POSCAR→CFG は分離前の半格子・座標・型順・出力書式を保つ。逆方向は `rmc_util.util.cfg2poscar.cfg2poscar()` が分離前の一体実装で処理する。Thomas ポテンシャル用の CFG 読み取りには `rmc_util` の既存実装を使う。相互変換の各 CLI は対応する定義元を使う。POSCAR の読取は `VaspPoscar` が一度行う。CFG 側では座標の行数が型別原子数の合計に達しない場合、出力作成前に停止する。分離前の Direct 変換、VASP4/VASP5 の生成、倍率4ケースの Cartesian/Direct 入力、配布 CLI を Mac の一時ディレクトリで比較した。

Mac の現行作業ツリーでは、POSCAR の読み込み、倍率処理、分率座標への変換を `vasp_util.vasp_poscar.VaspPoscar` に委譲する。CFG の型番号、座標の換算式、出力処理は RMC-DFT 側の `poscar2cfg()` にあり、分離前の実装を使う。Mac の一時ディレクトリに作った斜交セルの合成 POSCAR で、Direct と Cartesian の出力が4種類の倍率指定でバイト単位で一致することを、CLI、`vasp2cfg()`、`contcar2cfg()` で確認した。その後、`VaspPoscar` と CFG の読み書きの接続を `rmc_dft` に移した。明示的な相互変換の旧入口からは `rmc_dft` を呼ぶ。単独 runner は退避を明示した場合だけ後処理を呼ぶ。連成 runner は `rmc_dft` が渡す退避先を使う。Ctrl+C では本体の終了を待ってから CFG を退避する。模擬本体を別プロセスで起動し、SIGINT を受けた本体が終了時に書いた CFG が退避されることを確認した。今回の検証には Mac のローカルソースを使用し、サーバー側の変更や実行は行っていない。

### DAT の初期化、明示設定、保存

| 利用者の操作 | 共通クラスの現行動作 |
| --- | --- |
| 既存をそのまま使う | `init()` は既存 DAT を採用する。先頭 `#002`・`#003` は自由形式。読込時は Config の密度・実験ファイル名等を適用せず、保存もしない。配布 init の既存用ブロックは事前にファイルを用意する。 |
| 既存の条件を変える | `init()` の後に対象の setter と必要な保存を行う。明示値は書き込む値として扱う。用途に応じ `auto_write=False` の後に `write()` でまとめて保存する。 |
| 読み込み時に形式も要求する | `init(use_free_format=True)` は自由、`False` は固定を要求する。既存形式との矛盾は `ValueError`。コンストラクタの `use_free_format` と `set_free_format()` は新規作成時の既定形式に使う。 |
| 新規に作成する | `init(use_free_format=..., prefer_existing=False)` で形式を指定する。初回の `init()` で既存ファイルがあれば `.dat.bak_init` に退避して作り直す。既存がない場合は `prefer_existing=True` でも作成する。新規 DAT は形式別テンプレートと Config の初期値を使い、その後の明示的な setter を優先する。 |

`RmcPotDat()` 自体はファイルを開かない。`init()`、`is_free_format`、転送される getter/setter から初期化されるので、形式や退避の選択は最初に `init()` で行う。同一オブジェクトを初期化した後の `init()` は編集中の内容を保持し、明示した形式が食い違う場合にエラーとなる。`auto_write` の既定は `True`。setter の引数を省略すると固定・自由ともオブジェクトの設定に従う。`False` では新規テンプレートもメモリに構築し、`write()` まで DAT を作成・更新しない。再作成時は `.bak_init` を作り、元の DAT は保存時まで残す。実験データの列変換や表ポテンシャルの別ファイルは DAT の保存とは独立して書き出す。`write()` 後は形式別の整形がかかるので、開いてそのまま利用する経路と書き戻す経路では検証項目が異なる。

実験種別の順序は GR、ND、XRD、EXAFS。固定の `set_data_flags()` は標準の物理10行目を更新するだけなので、件数を変えるときは対応する実験レコードも揃える。自由の同名 setter は種別ごとに既存の先頭1件を残すか `TYPE` だけのセクションを作る。自由の実験ファイル名・範囲・`SIGMA` の基本 setter は最初の `[ EXP ]` が対象。複数データセットの例を作るときは固定の件数とレコード、自由の各 `[ EXP ]` を個別に検証する。自由形式の FNC モード3は `MOVE_IN` を出力する。旧 `MOVE-IN` を受け取る読込経路は維持している。

自由形式の読込みはマニュアル II.C.2 の多重度に従う。明示的に分割されたタグは物理ブロックと番号を保持する。GENERAL・AENET など多重度 1 のタグの専用 getter は各ブロックを一つの設定として読み、単一値キーは最後の値を使う。EXP や制約タグは各件を独立して扱い、繰り返し可能なキーは出現順を保つ。DAT の保存処理は、固定・自由とも出力ファイルを既存の解析処理で同じオブジェクトに読み戻す。別名に出力した場合も保存内容を読み戻し、以後の既定の出力先は構成名に従う。制約を追加するときは次の連続した番号を使い、欠番の空タグは作らない。AENET と他のポテンシャル・非周期・局所不変性との競合、および表ポテンシャル登録後の元素順変更は、編集を適用する前に拒否する。

固定形式、自由形式 `#002`・`#003` の順序比較80通りで、即時保存直後に同じオブジェクトが再読込みしてから次の setter を呼ぶ経路を274回確認し、遅延保存後の DAT とバイト単位で照合した。分割された単一タグの論理的な読取り、複数の EXP と COORD、同一 COORD 内のサブ制約の保持、END の前への出力、別名への出力も確認した。Ni₃Fe₁ の両例は `False` で初期化後に DAT がなく、末尾の `write()` で実験ファイル名・使用範囲・重み等が保存される。分割済み GENERAL、制約番号の逆順更新、AENET の競合、表の元素順変更の拒否、再作成時の元ファイル保持も合成入力で確認した。RMC_POT 本体は未実行。

互換性の再点検では、変更前の形式別公開メソッドの引数名と順を照合した。固定と自由 `#002`・`#003` で共通 setter の順序72通り、同種 XRD 2件と COORD 2件を含む自由 DAT で720通りを実行し、即時保存直後の再読込4,608回と各順の最終 DAT のバイト一致を確認した。分割 GENERAL の低水準 API の番号、分割 AENET の参照の追加・削除、BPOT・NBPOT の繰り返し項目、別名保存後の既定出力先も確認した。Python 3.12.11 と、外部依存を代替した Python 3.7.9 で実行し、変更した Python 7ファイルの 3.6 構文解析を確認した。

### X 線の外部部分散乱重み

- 実験ファイルと列順は `set_exp_filename()`、使用点範囲は `set_exp_range()` で案内する。前者の `point_range` は既存の呼び出し用に保持し、配布例や利用手順では使わない。既定は元ファイルを使い、DAT の範囲を保持する。列を指定すると変換ファイルを別に作る。`set_xray_weights(weight_columns=...)` は現在の参照先の第3列以降だけを選択・再配置する。自由形式は全 `[ EXP ]` 内の `exp_index`、固定形式は先頭の実験ブロックに対応する。
- `set_xray_weights()` は指定済みファイルの右列を検証し、自由形式では XRD だけを数える `xrd_index` のセクションに `READ-COEFFS = 1` を書く。 `set_calculated_xray_weights(True)` は内蔵計算、`False`（既定）は外部係数を選ぶ。固定形式は常に外部重みを使い、自動計算のメソッドは警告を出して設定を保持する。原子型数は検証時に任意で明示できる。`set_xray_weights()` で右列を選んだ後でも、`True` で RMC_POT の計算に切り替える。係数の選択は対象 XRD の `READ-COEFFS` で管理し、実験ファイルのパスと内容は保持する。
- v0.1.19 の `set_xray_weights(path, number_of_types=...)` は、同じ読込み、検証、ファイル名 setter を使う互換経路。新規例のファイル指定・全列の読込み・係数利用は別々に記載する。
- 本体の根拠は公式 v2023.1 の `ExptsData.cpp` の `GetExptParam()`・`GetExptParamFree()`・実験データ読込み・`CalcXrayCoeffs()`、`CalcData.cpp` の `CalcTotal()`、`ChiSquared.cpp`。マニュアル I.A と II.E.3 に対応する。II.E.3 の係数列数の記述は `/2` が欠けた箇所があり、3型の実例と本体が読む6列を採用した。外部係数を使った合成 CFG の実行結果と `.expt`・`.pfq`・`.fit` の照合は、利用者提供の `~/Desktop/RMC_POT_2023.1_XRAY_WEIGHTS_HANDOFF.md` に記録されている。
- Python の入出力をメモリ上で検証し、添付ファイルの全1065点を固定、自由 `#002`、自由 `#003` に登録した。両形式で日英の Python 例と配布 init の該当呼び出し、自由形式の2件目の XRD だけの変更、不正入力や対象モードの拒否、元ファイルの保全を確認した。この Python 変更に対する本体の再実行は未実施。 [設定と照合手順](docs/ja/tutorial/input_editing.md)

- v0.1.19 にはファイル名の設定、使用点範囲の設定、X 線重みの登録がそれぞれ存在した。v0.1.20 で列選択・並べ替えと、登録済みファイルを対象にする呼び出しを追加した。係数切替、複数セットの編集、互換呼び出しは、添付の全1,065点・全5列と2列の実験データを用いて Python のメモリ上で確認した。

- 列指定を追加した後、メモリ上で添付データの全1,065点を用い、固定・自由 `#002`・`#003` で、点範囲の設定、2段階の列入替、複数 XRD の個別設定、元ファイルの保持、旧呼び出しとの互換を確認した。列を変更した場合の変換ファイルは即時に作成し、`auto_write` は DAT の保存を制御する。RMC_POT 本体の再実行は未実施。
- 同じデータで、ファイル係数を明示した後の `True` とファイル係数に戻す `False` を、第1引数として自由 `#002`・`#003` で確認した。引数の省略と従来のキーワード指定も確認した。対象の XRD だけが切り替わり、実験ファイルは保持された。固定形式では警告が1件出て、保存済み DAT は変わらなかった。
- 生成 DAT と手書き例の照合で、定数背景が配布テンプレートではオン、手書き例ではオフであることを確認した。日英の Python 例で振幅再規格化と背景補正を明示的にオフにし、両言語のコードを固定・自由 `#002`・`#003` で実行して XRD ブロックの例と照合した。非周期と XRD の各17条件をメモリ上で確認。非周期の座標変化は配布ソースの処理式と照合した。

- 通常の X 線 F(Q) フィットでは `set_amplitude_scaling()` が実験曲線全体の倍率、`set_constant_background()`、`set_linear_background()`、`set_quadratic_background()` が加算項のフィットを切り替える（マニュアル I.G、式 E13）。`RmcPotDat` は固定・自由の各実装に委譲する。`get_renorm()` と `set_renorm()` は互換名。対応する DAT の欄は標準 XRD 1件の固定の物理15〜18行目と、自由の最初の `[ EXP ]` の `RENORM`・`POLY-BACK-FLAGS`。新旧名、即時保存、固定の15行目にある三次項使用フラグと自由の三次背景フラグの保持をメモリ上で確認した。Ni3Fe1 の両 init はコメント例として掲載している。RMC_POT 本体の再実行は未実施。

### 非周期の入力・計算・制限

- v2023.1 の Linux 配布ソースでは `make NOPER=0` で `rmcp_nop.exe` を生成する。異なるビルドオプションで同じツリーを使う場合は先に `make clean` を行う。ランチャーを使う場合は `config.yml` の `rmc_bin` で選ぶ。起動ログの `_NO_PERIODIC option is ON` はモードの確認に使い、有効半径・箱長・ビン幅、フィットと正常終了は別に確認する。
- Qn / SNC は Linux 配布ソースの `make AGC=0` で `_ADVANCED_GEOM_CONST` を有効にした `rmcp_agc.exe` と自由形式 DAT を使う。日英の README と Pages に [コンパイルオプション](docs/ja/guide/installation.md#rmc-pot-build-options) の独立節を設けた。両オプションのマクロと生成名は配布 Makefile の該当部分を GNU Make で評価し、起動メッセージと SNC の読込条件を C++ ソースと照合した。実ビルドと起動は未実施。
- 周期系の数密度はセル体積基準。非周期は CFG の総原子数 `N` を球体積 `4πR³/3` で割る。固定形式では密度の物理2行目と半径行が必須。自由形式では `[ NOPER ]` の `SAMPLE-RADIUS` が必須で、`NDENS` と `HALFBOX` の両方を省くと、CFG の全箱長の1/4を半径として密度を求める。この計算には座標を使わない。固定・自由とも不一致が `5e-7 Å⁻³` を超えると数密度から有効半径を決め直す。根拠は PDF の I.R／II.C と、v2023.1 の `RunParams.cpp:612, 1117–1170, 5036–5047, 6370–6447`。
- `set_sphere_radius(R, recentre=False)` は原子系 CFG v3 のヘッダーの総原子数と引数 `R` から密度を計算し、半径と密度を一緒に設定する。密度だけなら `set_density_from_sphere_radius(R)`。両方の計算は `RmcPotDat` が所有する。自由形式の半径は `[ NOPER ]`、密度は `[ GENERAL ]` の `NDENS` に書く。`set_density()` は自由形式の競合する `HALFBOX` や重複する密度指定も整理する。球密度を明示する場合は半径と原子数に整合する値を使い、`set_sphere_radius()` と併用する場合はその後に適用する。
- 固定形式の半径はスレッド数の直後。追加拘束レコードのない実験0件と標準X線1件で、自動挿入と自身が識別した半径行の更新に対応する。公式0件例は物理26行目、配布X線1件例は34行目。マニュアルの項目83は項目番号。未知の末尾や標準外配置は推定で上書きしない。手編集の場合は実際のレコード位置を確認する。固定の `set_initial_bin_shift()` と `set_xmax_used()` は既存の24・25行目を使う API で、実験0件例の16・17行目には適用できない。
- 初期 CFG は換算座標の原点を中心にし、全箱長 `4R` を用意する。起動時は `RMC_POT.cpp:543–606, 695–699` の順に CFG ヘッダーと DAT、換算座標を読み、最後に `SimpleCfg::CheckSample()` を呼ぶ。箱長が変わると換算座標から求めた実距離も変わる。`SimpleCfg.cpp:1461–1584` では `recentre` が有効なときに各軸の平均を検査する。球外に原子があれば全座標を縮め、十分内側なら拡大し、最遠原子を `R − Δr/20` に合わせる。有効半径と原子数は維持する。球外の試行座標を球の反対側の内側へ写す処理は計算中の別の処理。動径ヒストグラムは球面による殻体積の補正を使う。ビンシフト0なら `R / Δr` を整数にし、`xmax=0.5` を使う。今回の確認はソース精読で、実行試験は未実施。
- 非周期例では FNC・topology・結合/非結合ポテンシャル・AENET を外す。配布 init の通常例は `SQ_AO40.txt` を用いるゼオライトの固定形式。AENET は対応する周期計算を明示したときに有効にする。現行の Python API は既存周期 DAT に非周期設定を追加することや、実行ファイルのビルド条件の矛盾を拒否する検査を持たない。周期からの切替には非周期用の新規 DAT を用意する。実験データ0件の入力は現行ランチャーの実験ファイル検査を通らないため、公式例の実行は本体を直接起動する。
- 日英の README と Pages は、半径・密度の計算例と固定 DAT・自由 DAT・Python の対応を別節に置く。半径省略、自由形式での密度省略、半径と密度の一致・不一致、球外へのはみ出し、球内での拡大を同じ数値例で示す。自由形式の密度省略は手編集済み DAT を `init()` で採用する手順。X 線はファイル係数と RMC_POT の計算を切り替える例を両言語の DAT 編集チュートリアルに掲載した。

### 配布スクリプトの編集とサンプルの書き方

1. [rmc_init.py](scripts/rmc_init.py) では、先頭のコメント例で既存 DAT の採用を選ぶ。既存をそのまま使うなら `init()` と下の新規作成へ進まないための `return True` を有効にする。編集するならその間に必要な setter と保存を置く。新規固定形式が既定。自由形式が必要な機能を使うときは先頭の形式指定を `True` に切り替え、対応する設定欄を有効にする。`prefer_existing=False` の行のそばに退避の意味を書く。
2. `#####` 系で密度、cutoff、最大変位、ビン、実験条件などを分ける。`----` 系で用途・試料候補をまとめ、`****` 系で非周期など切替の要点を示す。たとえば密度の説明は密度欄、`Δr`・シフト・xmax はビン欄、球半径と中心合わせは非周期欄に置く。併用できない周期用の呼び出しは、その行の近くにもコメントで示す。試料例の `25.0` や `588` は半径 [Å] や測定点数として出所の条件と結び付ける。
3. 試料名や形式を理由に共通処理を複製しない。利用者が選ぶ設定はコメントの切替で表し、本当に自由形式だけが必要な操作は該当ブロックにまとめる。元素が既知の例は `set_element_info(["Si", "O"])` のように CFG の型順をその場で示す。新しい高水準の例では `RmcPotDat` の `set_*()` を使い、既存の低水準 API は形式別実装や標準外の明示的な編集に使う。
4. `CONTINUE_NUMBERED_INIT` は番号付き init を利用する統合側向け。`True` は次回も当該 init を使う指定、`False` は通常の init に戻す指定。単独 `rmc.py` のテンプレート選択と結び付けない。作業ディレクトリに展開済みのファイルはパッケージ更新で自動更新されない。

たとえば既存の X 線1件の DAT の時間設定だけを変更する場合、呼び出しは両形式で共通になる。以下は `rmc_dat` が渡される init 内の例。新規作成へ進む前に置く。

```python
    # ---------------------------------------------------------
    # 既存 DAT を使い、実行時間と保存間隔だけを更新する。
    # ---------------------------------------------------------
    rmc_dat.init()
    rmc_dat.set_time_and_save(15, 1, auto_write=False)  # 実行 15 分、保存間隔 1 分。
    rmc_dat.write()
    return True
```

### 公開文書とリリース準備

| ファイル | 記載内容と揃える対象 |
| --- | --- |
| [README.ja.md](README.ja.md) / [README.md](README.md) | 機能の入口、インストール・配置・起動、固定・自由 DAT の直接編集と Python の基本例。詳細な物理レコード、応用例、制限は対応する Pages にリンクする。 |
| [日](docs/ja/index.md)・[英](docs/en/index.md) Pages | `guide/` は設計、前提、対応範囲、`tutorial/` は作業手順と実行可能な例、`reference/` は仕様や形式の詳説、`api/` はクラス・関数の使い方。古典ポテンシャルは各言語の `potentials.md`。 |
| [公開 API の実装](src/rmc_util/rmc_pot_dat.py) | docstring は公開名・引数・単位・省略時の挙動・戻り値・例外・副作用を、必要な箇所に Google Style で記載。実装の行番号が動く場合は API 索引の参照も確認する。 |
| [CHANGELOG.ja.md](CHANGELOG.ja.md) / [CHANGELOG.md](CHANGELOG.md)、[pyproject.toml](pyproject.toml) | 利用者に関係する変更と確認範囲を日英で揃える。バージョン更新時は配布メタデータ、文書、ローカルタグ、公開状況を区別する。 |

固定・自由の全体例は [入力編集チュートリアル](docs/ja/tutorial/input_editing.md) に置く。一般の DAT 機能を追加するときも、「固定の物理レコード、自由のセクションとキー、Python の高水準 API」の順で同じ条件を表す。対応しない項目は使える形式・必要な本体のビルド条件・代替経路を明示する。`SIGMA` の重み、時間と保存間隔 [分]、1始まりの実験データ点範囲、CFG の型順と cutoff のペア順など、取り違えやすい値は実例の近くで説明する。日本語版を基準に英語版を揃え、設定例を直したら README、Pages、配布 init と docstring の意味を照合する。

`pyproject.toml` は Python `>=3.10`、配布名 `rmc-util`、CLI と import 名 `rmc_util`、計算用の雛形10件と、0.2.1 以降の日英文書・試験例・復元資材を定義する。構造変換用の `cfg2poscar.py`、`cif2poscar.py`、`poscar2cfg.py` は `setup.py` の配布設定にも追加し、CLI の実装と一覧説明は `src/rmc_util/install.py` に置く。v0.1.22 の `0d42eab` で `setup.py` に追加された CLI ソースの複製をやめ、直接セットアップでは同じソースを UTF-8 で読み、インストールに使った Python の shebang を付けて独立コマンドを生成する。`docs/build.sh` は Sphinx/MyST で日英の API と HTML を生成し、英語を公開ルートにも置く。生成物を伴う検証は許可された隔離先で実施する。公開ワークフローは下の検証状況にリンクしている。

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

配布スクリプトの直接起動には、PATH 上で `python` として選ばれる
Python と、その環境に導入済みの実行時依存を使う。

`cfg2poscar.py aaa` と `cfg2poscar.py aaa.cfg` は、`aaa.cfg` から
元素記号行のない `aaa.vasp` を作る。元素順は第2引数で指定できる。
`.yml` または `.yaml` を渡すと、設定の CFG 名と元素順で変換する。
いずれも成功後に作業ディレクトリの `POSCAR` にコピーする。
元素順を指定する場合は CFG の型数に合わせる。`POSCAR` がディレクトリの場合は
変換前に停止する。

`poscar2cfg.py xxx.vasp` は `xxx.vasp` から `xxx.cfg` を作り、
`poscar2cfg.py xxx` は `POSCAR` から `xxx.cfg` を作る。引数が2つなら
第1引数が入力ファイル名、第2引数が出力名。変換は
`rmc_util.util.poscar2cfg.poscar2cfg()` を経由して `rmc_dft` が行う。
出力先の親ディレクトリが存在しない場合や入力と出力が同じファイルを指す場合は、
対象のパスを示して停止する。

### RMC-DFT の配布依存と構造変換

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`rmc_dft` は `rmc-util` と `vasp-util` に依存し、VASP の構造読み込みと
RMC の CFG 書き出しの接続を担う。POSCAR の解析と Cartesian から分率座標への
変換は `vasp_util.VaspPoscar`、連成時の受け渡しと CFG の出力は
`rmc_dft.util.poscar2cfg` が担う。CFG → POSCAR は `rmc_util` だけで処理する。
単独計算や通常の import に統合側への依存を持ち込まないよう、
通常の `rmc-util` の必須依存は維持し、
[`pyproject.toml`](pyproject.toml) の追加依存 `poscar` に
`rmc-dft>=0.8.0` を指定した。0.8.0 のローカルタグに
`VaspPoscar` を使う変換実装がある。

Python 3.12.11 の既存環境では `rmc-dft` 0.7.12 と `vasp-util` 0.1.1 の
組み合わせで旧 `convert_to_cfg` の import が失敗した。CLI はこの場合に
依存パッケージと追加依存 `rmc-util[poscar]` を案内する。
旧環境の入れ替え、配布物のビルド、新規環境での依存解決とインストールは未実施。

ローカルソースの `rmc_dft` 0.8.3（`66d9b7b`）と `vasp_util` 0.1.3
（`21ca886`）を使い、一時ディレクトリで CLI を検証した。Hg の50原子の CFG の
往復では、VASP5 経由で格子、型別原子数、全座標が一致した。FeSi の50原子の
POSCAR で逆変換の引数なし、入力名のみ、出力名のみ、入力と出力の明示を確認した。
FeSi の同一構造を Direct と `Car` / `Cartesian` で表した入力では、倍率1、
一様倍率2、負の体積指定、3成分倍率でそれぞれ CFG の全行が一致した。

VASP 6.4.2 の実例 `ivdw_CF_tsscs_direct` と `andersen_nve_fixed_RPR` は
Cartesian 入力のまま変換し、前者の斜交格子、後者の Selective dynamics を含め、
格子・型別原子数・全座標を独立した計算と照合した。`NiOLDAU=2_RPR` と
`Pd111+O` の原本は元素記号行のない VASP4 形式。RMC_Util の
`poscar2cfg()` は原子数行の並びを CFG の型順とし、VASP4 の場合は
読み込み用の一時コピーに型識別子を補って同じ変換処理を使う。
CFG には元素記号や型識別子を書かず、元の POSCAR の内容も保持する。
両実例の VASP4 原本と元素記号行のある VASP5 を CLI で変換し、CFG が
バイト単位で一致した。Hg の50原子の CFG は、元素記号を省略して出力した
Direct の VASP4 を CFG に戻し、格子・型数・全座標を照合した。
`poscar2cfg()`、`vasp2cfg()`、`contcar2cfg()` の公開 API でも確認した。

ライブラリを直接呼ぶ場合、未知の座標形式を Cartesian とみなし、
元素記号の個数と原子数欄の型数の不一致や `nan` 座標を受理することも確認した。
未知の座標形式は RMC_Util の変換入口で停止する。
型数の不一致と非有限座標の検査は `VaspPoscar` 側に残る。

構造変換スクリプトの追加では、両配布設定の10ファイルが一致することを確認した。通常 CLI と埋め込み CLI で、ファイル操作を模擬して一覧、一括配置、変換3本の拡張子あり・なしでの個別配置を検証した。配布物のビルド、実環境へのインストール、構造変換の実行は未確認。

v0.1.22 の `python3.6 setup.py install` では、パッケージ本体の import を経由せずに雛形を配置する `rmc_util` コマンドを生成する。通常の pip 配布は `pyproject.toml` の Python `>=3.10` を維持する。Python 3.6.10 での起動時に報告された `math.isqrt` の import エラーは、X 線重みの列数推定の該当箇所だけを修正した。Python 3.7 で依存を模擬して起動スクリプトの import と列数検証を確認した。Python 3.6.10 での起動と本体計算は未確認。Python 3.7 上で埋め込み CLI の一覧・個別・一括・スキップ・上書きをファイル操作の模擬で確認した。Python 3.6 実機での直接インストールは未確認。

HPC の Python 3.6.10 で `RmcPot.run()` の `Popen` に到達した位置で終了した。トレースバックの最終行が未提示だが、該当位置の `text=True` は Python 3.7 以降の指定なので、同期・非同期の両方を `universal_newlines=True` に変更した。Python 3.6 相当の `Popen` 署名を用いた模擬実行で両経路を確認した。HPC 上での RMC_POT 再実行は未確認。

型注釈は Python 3.6 互換を必須とする。SHIK・Thomas と固定 DAT の型注釈を `typing` の表記に揃えた。追跡中の Python 34ファイルと埋め込み CLI の構文・型注釈を静的に確認し、依存を模擬した Python 3.7 で変更した3モジュールの import を確認した。

HPC の Ni₃Fe₁ LDH R20 試行（`Ni3Fe/01`）では、RMC_POT が起動後に `CUT-OFF` の値を6個要求し、SiO₂ 用の3個で停止した。HPC の初期化リンク先は配布版と同じ26,739バイトで、ログの cutoff と箱長から逆算した密度も配布版の SiO₂ 設定と一致した。ローカルの添付 `example/rmc_init_Ni3Fe1.py` は別の設定例で、R20 用に半径20 Å、CFG の準備条件を箱の全辺80 Åに揃えた。450原子の球数密度は約0.0134287 Å⁻³。6ペアの cutoff、実験ファイル、X 線重みの計算指定を引数の模擬で確認した。HPC 上の初期化と設定の入れ替え、CFG の座標・箱の調整、NOPER 版での本計算は未実施。

v0.1.24 の準備では、v0.1.23 からの作業ツリー差分を照合し、配布メタデータ、日英 README・変更履歴・Pages および関連 docstring を更新した。追跡対象167件を棚卸しし、Python 40件を Python 3.6 の構文で解析、YAML 3件と TOML 1件を解析、シェル5件を構文確認した。Markdown 105件の相対 Markdown リンクに欠落はなかった。両配布設定と一覧説明の10件が一致し、模擬配置で Python スクリプト9件への実行権限付与を確認した。CFG 変換は CIF を受け取った場合に YAML 解析前に停止し、CIF 変換コマンドを案内する。通常の CFG と YAML の呼び方も模擬確認した。今回のリリース準備では wheel・sdist、Sphinx HTML、および HPC での再実行は行っていない。

### 変更を検証するときの観点

- DAT の変更は既存固定・既存自由の開くだけの経路と、既存値の明示編集、形式指定の一致・矛盾、新規固定・新規自由を確認する。既存入力の保持はメモリ上の値とファイルへの保存有無を別々に見る。新規生成では空の計算ディレクトリと、明示的な再作成での退避をそれぞれ確認する。
- 非周期の変更は CFG ヘッダー、半径・密度、固定の末尾レコードまたは自由のキーを確認する。異常入力で既存内容を壊さないこと、形式に固有の互換 API が引き続き使えることを確認する。本体の挙動を確認する場合は対象バイナリを特定し、起動バナー、本体が採用した設定、正常終了、計算結果を別々に記録する。
- 配布や CLI の変更は wheel・sdist、インストール後の `list`・個別配置・一括配置・既存スキップ・`--force` を対象とする。実行経路を変更する場合は単独と統合、成功・失敗・中断、ログ採番・再開と CFG/POSCAR の受け渡しを確認する。文書は日英の例とリンク、必要に応じて Sphinx ビルドを確認する。
- 検証記録には版・入力条件・使った入口・得られた結果を記載する。静的確認、メモリ上の模擬検証、隔離したパッケージや HTML ビルド、本体の計算、HPC や公開環境への反映は区別する。未確認項目は残る理由と次に確認する経路を記載する。

## NOPER 試作のロールバックと再着手の履歴

2026-12-08、試作の未ステージ差分28ファイルを逆適用し、実装と公開文書をローカルの `cf88725` に戻した。ブランチ、ステージング、コミットには変更を加えていない。ロールバック直後はこの節だけが作業ツリーに残った。表は取り消した試作の記録。

| 戻した箇所 | 戻した変更と理由 |
| --- | --- |
| `rmc_pot_dat.py`、`rmc_pot_dat_fixed.py`、`rmc_pot_dat_free.py` | 既存 DAT を開くときの Config 適用の変更と一緒に、CFG ヘッダー読取り、球半径と密度の計算、境界の保持フラグ、固定形式の末尾行の推定と多数の setter の行補正、複数箇所での排他検査を入れていた。既存 DAT の上書き事故の修正に対して変更範囲が広く、固定形式の物理行 API と標準外のレコード配置への影響を確認し切れていなかった。以前の案にあった `fixed_radius_line`、変換モジュールの非公開関数の import、`configure_spherical_sample` も引き継がない。 |
| `scripts/rmc_init.py`、`scripts/rmc.py`、`scripts/config.yml` | DAT を読むか作るかの判定をスクリプト側でも行い、その結果で密度や半径の処理、保存、早期 return を分けていた。途中案では、明示した半径を既存値との照合に使っていた。明示引数は設定値という指示に反する。配布スクリプトの既定を既存 DAT 優先へ切り替え、SiO₂ の例、実験ファイル名、AENET、実行ファイルも併せて変えたため、既存の周期計算まで影響範囲に入った。 |
| `rmc_pot.py`、`runners/run_rmc.py`、`rmc_pot_log.py` | 実験データなしの起動、FNC 検査の分岐、バナーでの子プロセス停止、終了行、履歴なしの終了、ヒストグラムの退避をまとめて変更していた。入力保全の修正に対し、起動・終了・再開手順全体まで変更が広がり、Linux 本体と RMC–DFT 統合側で未検証だった。 |
| 日英 README・変更履歴、Pages、`AGENTS.md`、前回の引継ぎ記述 | 試作の API と起動手順を複数ページに反映した変更を取り消した。実装と独立に確認できる公式仕様、再現した不具合、ユーザー指定の設計条件をこの節に残す。 |

### 復元した基準で再現した不具合

- 固定形式の実験データ0件の合成入力を既定 Config と `auto_write=False` で開くと、メモリ上の物理11行目の COS 件数が `ascast.xsq` に変わる。自由形式で `NDENS=0.082337855`、`SAMPLE-RADIUS=25`、実験ファイルを `observed.xsq` とした入力を開くと、密度が `0.09119`、ファイル名が `ascast.xsq` に変わる。両形式とも既存入力を読んだ後で、形式別コンストラクタが Config を適用している。この再現では実ファイルへの保存も RMC_POT の起動もしていない。
- 既存固定 DAT に `init(use_free_format=True)` を指定しても、基準版は固定形式として開いて矛盾を報告しない。配布 init の操作とは分けて、共通クラスの入口から再現した。
- 外部の `RMC_POT_2023.1_NOPER_HANDOFF.md` には、既定密度の上書きで本体の半径が 25 Å から 24.163367 Å に変わった結果がある。公式固定例では実験データ0件で半径が物理26行目。配布固定テンプレートの X 線1件構成ではスレッド数が33行目で、その直後に半径を置く。マニュアルの項目83は物理行番号ではない。根拠は公式 Linux ソースの `RunParams.cpp`、マニュアル I.R と II.C。外部引継書にある本体の試行は Apple Clang でビルドした配布ソースによるもので、Linux 本体と実験データ付きフィットは未確認。

### 再ロールバック後の設計順

既存入力の読込と形式検査を先に変更した直近の差分も取り消し、DAT クラス3ファイルを `cf88725` に戻した。先に `rmc_init.py` で選べる作業と、その作業で DAT に書く項目を決める。

| `rmc_init.py` で選ぶ作業 | 固定形式 | 自由形式 |
| --- | --- | --- |
| 新規作成 | 固定テンプレートを選び、必要な値を物理行に設定する。非周期ならスレッド数の直後に球半径と必要に応じて中心合わせを追加する。 | 自由テンプレートを選び、必要なキーを設定する。非周期なら `[ NOPER ]` を書く。 |
| 既存 DAT をそのまま使用 | 内容と行配置を維持する。 | 内容とセクションを維持する。 |
| 既存 DAT に変更対象の設定がある | 対応する物理行を編集する。球半径は既存の半径行と密度行を更新する。 | 対象キーを編集する。球半径は既存の `[ NOPER ]` と `NDENS` を更新する。 |
| 既存 DAT に変更対象の設定がない | 行を必須とする項目は入力不足。追加できる項目も、件数と付随行を合わせた形式が必要。 | 形式が許す任意の設定は明示して追加する。必須キーが欠けていれば入力不足。 |

再設計時には、既存 DAT の形式に反する明示形式と、既存の周期 DAT への非周期指定をエラーにする方針を立てた。現行実装でエラーになるのは前者。周期から非周期への切替は新規作成の設定例を選ぶ。境界の矛盾検査を実装する場合は、自由形式の `[ NOPER ]` がない入力と、`SAMPLE-RADIUS` が欠けた入力を区別する。固定形式で半径を更新する例はスレッド行を確認済みの入力を前提にし、末尾の数値だけで半径行を推定しない。

**DAT に書く項目**。共通の設定は密度、原子型とペア順に合った cutoff・最大移動、動径ビン幅、実行と保存の時間。実験データを使うなら固定では件数と付随レコード、自由では `[ EXP ]` に種類、ファイル、使用点範囲、重み等を揃える。自由の `CHEMICAL-SYMBOLS` は CFG の型順で明示する。制約・ポテンシャルの例は使う計算にだけ置く。この検討時点では AENET が有効な周期用の配布例を参照していた。現在は周期 SiO₂ の通常例を固定形式とし、AENET は機能別の選択肢に置いている。

**非周期で書く項目**。半径と中心合わせ、球体積基準の密度 `N/(4πR³/3)`、整合する共通ビン幅・bin shift、`xmax = 0.5`。固定形式では密度行を省略できない。固定の FNC・potential はオフ、自由の FNC は `NONE` とし、AENET・結合/非結合ポテンシャルを追加しない。CFG は球中心と全箱長 `4R` を合わせて別途準備し、実行ファイルは既存の `config.yml` の `rmc_bin` で選ぶ。

**スクリプトの書き方**。新規固定、新規自由、既存入力の利用を独立した短い呼び出し例とし、使う例だけを有効にする。新規は既存の `init(use_free_format=False, prefer_existing=False)` または自由の `use_free_format=True`。既存は `init()` で形式に従い、編集する項目の setter だけを書く。既存をそのまま使う例には setter と `write()` を置かない。複数の物質例や制約・ポテンシャル例は実際に走る設定ブロックから外せる。スクリプトに DAT の有無や境界条件を表す分岐や引数を追加しない。

新規の非周期 DAT は基準版の既存 setter と最後の `write()` で書けることをメモリ上で確認した。共通項目を設定した後、自由は `set_non_periodic(25.0)`、X 線1件の既定固定テンプレートは `insert_line(34, [25.0, 0])` を使った。公式の実験データ0件の固定例は半径が26行目であり、この挿入例とは別。RMC_POT 本体は起動していない。

この使い方のうち、既存 DAT を保持する経路は基準版では Config の上書きで成立せず、明示形式の矛盾も通る。この二点がシンプルな呼び出しを成立させるためのクラス側の修正候補。実験データ0件の起動前検査は別の問題で、DAT の書き方と分けて確認する。

### 配布スクリプトでの実装

- `scripts/rmc_init.py` の先頭に既存 DAT 用の呼び出し例を置き、新規作成の設定に入る前にコメントで選べる形にした。新規 DAT は既存の `use_free_format` 引数で形式を指定できる。実行時の従来の既定に合わせて、引数の既定値も自由形式に揃えた。球半径と中心合わせは両形式共通の `set_sphere_radius()` で指定する。
- 共通の球半径設定は、固定では制約等の追加レコードがない実験0件・標準X線1件の配置に対応し、自由では `[ NOPER ]` に書く。固定の末尾に別のレコードがあれば、推定で上書きせずエラーにする。既存の形式別 API は維持した。両形式で新規設定と同じ呼び出しによる更新、固定の未知の末尾行を拒否することをメモリ上で確認した。
- マニュアル I.R・II.C と v2023.1 の `RunParams.cpp` を照合した。固定形式は非周期でも2行目の密度を読み、両形式とも密度と半径が不一致なら密度から半径を再計算する。自由形式で `NDENS` と `HALFBOX` を省く場合に本体が使う半径は、CFG の半箱長の半分。指定した球半径から密度を計算する API は両形式の `set_density_from_sphere_radius()` に統一した。`set_sphere_radius()` は同じ計算を使い、半径と密度を一緒に保存する。試作の `set_density_from_cfg()` は取り消した。
- 固定の実験0件・X 線1件と自由形式で、密度だけの更新、半径と密度の同時更新時の保存1回、不正な CFG の場合に DAT を保持することをメモリ上で確認した。自由形式では競合する `HALFBOX` と重複する密度指定が保存結果に残らないことも確認した。
- 球半径・球密度の公開メソッドと計算は共通の `RmcPotDat` が所有する。固定形式はスレッド数に続く半径レコード、自由形式は `[ NOPER ]` の書き込みを担当する。`cfg2poscar.py` は構造変換の実装のまま。
- これらの呼び出しに合わせ、形式別クラスは既存 DAT の読込み時に Config の適用を行わず、共通 `init()` は明示形式の矛盾を拒否する。固定・自由とも新規周期、新規非周期、既存入力の保全、明示形式の矛盾を配布スクリプトからメモリ上で検証した。RMC_POT 本体の実行と、既存周期 DAT に対する非周期指定の検査は未実施。

## 分離の経緯と現在地

| 対象 | 照合した版 | 分離後の責務 |
| --- | --- | --- |
| `rmc_util` | 作業ツリーの配布メタデータは `0.1.28`。比較基準はローカルタグ `v0.1.27` | RMC_POT の入力・実行・解析と CFG 側の変換 |
| 添付 `rmc_dft.zip` | アーカイブ内の `pyproject.toml` は 0.7.15 | 両ライブラリを使った連成実行、構造の受け渡し、再開、手動順序、番号付き init |
| 添付 `vasp_util.zip` | アーカイブ内の `pyproject.toml` は 0.0.9。README と変更履歴の runner の説明は主に v0.0.8 | VASP 入力・起動・出力処理。VASP 側の計算条件は `vasp_init.py` で編集 |

- RMC 機能の分離元は `rmc_dft` v0.6.13。現リポジトリの [CHANGELOG.ja.md](CHANGELOG.ja.md) v0.0.0 と添付 `rmc_dft/CHANGELOG.ja.md` v0.7.0 が対応する。VASP の分離元は添付 `vasp_util/README.ja.md` の記載では RMC-DFT 0.7.10。
- 添付 `rmc_dft` は `rmc-util` と `vasp-util` に依存し、添付 `vasp_util` は `rmc-util` に依存する。現行 RMC_Util の配布依存にこの二つは含まれない。v0.1.10 の循環 import 修正では `RmcPotLog` の `Config` を `rmc_util.config` に戻した。現行パッケージの公開名は [__init__.py](src/rmc_util/__init__.py) で明示的に import している。
- 添付 `rmc_dft/src/rmc_dft/__init__.py` と `rmc_pot/__init__.py` は一部の旧 import を再公開する。後者のサブモジュール別名を `sys.modules` に登録するループはコメントアウトされている。移行時は旧 import の経路ごとに可否を確認する。
- v0.1.0 で固定・自由形式の入力対応を拡張し、v0.1.5 で CLI を `rmc_util install` に整理。v0.1.6 以降に起動ファイルと runner の分離を進め、v0.1.11 で `config.yml` を同梱。v0.1.12 では plot 4 本と CLI の一覧・個別配置を追加した。v0.1.13 では SHIK の表生成と、自由形式 DAT への計算済みポテンシャル表の登録を追加した。v0.1.14 では旧表の自動換算を廃止し、`tables=` で `energy_scale` の明示を必須にした。v0.1.6 の履歴には「起動ファイルを配布」と「init のみを配布」の記載が併存する。各版の配布内容を説明する際は該当版の設定を確認する。

## 入口から結果まで

1. **配布と作業ディレクトリ** — [pyproject.toml](pyproject.toml) の console entry point は `rmc_util.install:main`。配布ファイルの配置元は `share/rmc_util/scripts`。[install.py](src/rmc_util/install.py) はインストール先と配布物の記録から探索し、同名を重複させず名前順で扱う。現作業ツリーの `install`、`install all`、`install script` は一括配置、
   `install <名前>` は1件を配置する。`install list` と従来の `list` は
   ファイルごとの配置コマンドと用途を表示する。
   `.py`、`.yml` は個別指定時に省略できる。通常は同名ファイルをスキップし、`--force` で上書きする。POSIX では通常版と `setup.py` の埋め込み版の両方で、コピーした全 `.py` に実行権限を付ける。既存ファイルはスキップ時に権限も保持し、`--force` でコピーした際に権限を付ける。
2. **単独 RMC の起動** — [rmc.py](scripts/rmc.py) がカレントディレクトリの `config.yml` を [Config](src/rmc_util/config.py) で読み、`RmcPotLog` と `RmcPotDat` を生成する。[rmc_init.py](scripts/rmc_init.py) の `run_rmc_init()` で計算条件を適用し、[run_rmc()](src/rmc_util/runners/run_rmc.py) に渡す。`Config` はインスタンスの YAML 読込とクラス側の `load_yaml()` を持つ。設定の更新範囲を変える場合は両経路を見る。
3. **入力と制約** — [RmcPotDat](src/rmc_util/rmc_pot_dat.py) は固定・自由形式の共通窓口。`init(prefer_existing=True)` は既存の `.dat` を優先し、先頭の `#002`・`#003` を自由形式として識別する。新規なら `use_free_format` を使い、`prefer_existing=False` で既存を再作成する際は `.bak_init` に退避する。固定形式は物理行、自由形式はセクションとキーが基準。FNC、topology、SNC はそれぞれ `rmc_pot_dat_fnc.py`、`rmc_pot_dat_top.py`、`rmc_pot_snc.py` を参照する。
4. **RMC の実行・後処理** — `run_rmc()` は呼び出し側から `config` と `rmc_dat` を受け取る。`RmcPot` の入力検査、FNC と cutoff の整合確認、外部実行を順に呼ぶ。後処理有効時は `finally` で結果整理・バックアップを行う。連成時の `<cfg_name>.vasp` への変換は `rmc_dft` が受け持つ。収束の判定と反復は `auto_converge` を指定した場合に行う。[RmcPot](src/rmc_util/rmc_pot.py) の前処理には既存 CFG が必要。初期構造を変換する場合は明示的に [変換ユーティリティ](src/rmc_util/util/) を呼ぶ。
5. **統合 RMC–DFT** — 添付 `rmc_dft` の通常 runner と sequence runner は `rmc_util.runners.run_rmc` と `vasp_util.runners.run_vasp` を呼び出す。通常は RMC 後の `<cfg_name>.vasp` を `POSCAR` に渡し、VASP 後の CFG を次の RMC に使う。通常 init は `rmc_init.py` と `rmc_vasp_init.py`。番号付き init と `CONTINUE_NUMBERED_INIT`、`restart`、手動シーケンスの処理は統合側を確認する。`RmcDft` クラスにも交互実行の API があるため、runner との呼び分けに注意する。
6. **結果の読取と作図** — `RmcPotLog` は実行ログと結果の収集、`RmcPotHst` は反復履歴と収束、`RmcPotFit` はフィット、`RmcPotPpcf` は部分二体分布を担当する。`plot_fit.py` は計算と規格化実験の S(Q) の重ね描き、または指定列の表示に使う。`plot_hst.py` は χ² の推移、`plot_ppcf.py` は原子種ペアの重ね描き、`plot_ppcf2.py` はペアごとのパネル表示。現作業ツリーの plot は読取クラスを `rmc_util` から import し、Matplotlib で描画する。

仕様調査は [日英 README の日本語版](README.ja.md)、[Pages の作業別案内](docs/ja/guide/task_map.md)、[入力・出力の詳説](docs/ja/reference/index.md)、[API](docs/ja/api/index.md) から始め、対象ファイルと実装に戻って確認する。統合側の移行経緯は添付 `rmc_dft/README.ja.md` と `CHANGELOG.ja.md`、VASP 単独実行は添付 `vasp_util/README.ja.md` と `CHANGELOG.ja.md` が入口。

### RMC 計算の停止条件

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

RmcPotDat.set_last_gen() は候補生成回数を設定する。自由形式では LAST-GEN、
固定形式では第9行の負値で表す。set_time_and_save() は両形式とも正値を時間
（分）、負値の絶対値を生成回数として扱い、最後に指定した停止条件を適用する。
公式ユーザーガイド p.47、p.61 と配布原版の AsSeI.dat を参照。
Python 3.12 で、両形式の時間指定と生成回数指定の切替をメモリ上で確認した。
配布例 AsSeI.dat は読取りのみ。更新した API を用いた本計算は未実行。

### 配布ファイルの配置 CLI（2026-12-22）

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

導入済みの v0.2.3 では `install plot_fit.py` は1件を配置し、
`list` はファイル名と用途を表示する。`install list` は未知のファイル名
として終了コード 2 を返す。作業ツリーの CLI では
`install list` と `list` が同じ一覧を表示する。

Python 3.12.11 で作業ツリーの `install.py` を直接実行し、
導入済みの配布ファイルを使って全10件の一覧と配布設定の一致、
一覧表示時の書き込みなし、個別配置、既存ファイルのスキップ、
`--force` での上書き、一括配置、未知のファイル名の終了コードを確認した。
Python 3.6 の文法でも解析できた。改修後の配布物の導入と Python 3.6
での実行は未確認。

### .fit の読取りと作図

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

配布の `plot_fit.py`、`plot_hst.py`、`plot_ppcf.py`、`plot_ppcf2.py` は、
起動時に計算名を省略すると現在のフォルダーで必要な出力を探す。
必要な拡張子の `aaa.*` があれば最優先で選ぶ。なければ、
`config.yml` の `cfg_name` と同名の出力、対象の出力を持つ一つだけの DAT、
一つだけある出力の順に計算名を選ぶ。空の `config.yml` でも DAT と出力の
照合に進む。決められなければ候補を表示する。
計算名を明示した場合は自動選択せず、たとえば `plot_ppcf.py Ar_pot` では
`Ar_pot.ppcf` を、`plot_ppcf.py aaa` では `aaa.ppcf` を使う。

RMC_POT ユーザーガイド p.41 は、.fit に計算値と規格化実験値が出力される
ことを示す。v2023.1 の `CalcData.cpp` ではデータ種別と計算設定に応じて列見出しと
列数が変わる。`RmcPotFit.read_fit()` は各表を `datasets[データセット名][列見出し]`
に保持する。`get_column()` の既定は、ファイルの最初のデータセットの第2列。
v0.2.5 の `plot_fit.py` で第2列だけを描いていた回帰を v0.2.6 で修正した。
`--column` と `--dataset` の省略時は、計算値と規格化実験値の S(Q) を
従来どおり凡例付きで重ね、
`<計算名>_sq.png` に保存する。F(Q) の表では既存 API が F(Q) + 1 を返す。
`--column` で列番号または列見出し、`--dataset` で対象表を指定すると、
横軸を第1列として1列を描く。表だけを指定した場合は第2列を描く。

PuReMD 対応版の既存 S(Q) 出力7件の読み取りを確認した。test5 の Ar_pot.fit
では、第2列、列番号で指定した第3列、見出しで指定した第4列で、各60点の描画値
が元の列と一致した。F(Q) を含む表と複数データセットの実出力は未検証。
後に test5 で起動した配置済みスクリプトは、旧版と同じく `aaa.fit` を
開こうとして終了した。提示された一覧では `Ar_pot.dat` と
`Ar_pot.fit` が同じ計算名に対応する。更新版を配置した test5 での
引数なし起動は未確認。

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
- **結合選択の入力検証**。周期境界をまたぐ合成 CFG、候補が競合する場合の Al–O–Al 除外、必要本数に届かない CFG のエラーを確認した。既存の CFG→VASP 変換結果は同一入力で旧実装と照合した。本番の RMC 計算は未実施。
- **残る確認**。著者の MD 入力で非結合の混合則・除外・静電打ち切りを確認し、周期境界をまたぐ参照構造でエネルギー差を比較する。RMC の実行や試験入力の実ファイル出力はこの修正で行っていない。

### xreac による ReaxFF の評価

- [`ReaxffPotential`](src/rmc_util/potential_reaxff.py) は公式 xreac v0.10.0（`2d0f2bda35056a1ac941a68d4df16670923ccfd5`）の内部 API を使用。xreac は任意依存で、別版や未導入なら評価器の初期化時に停止する。係数を `ForceField.from_file()` で一度読み、各配置で入力確認、周期近接探索、`EnergyModel.components()` による QEq と全エネルギー成分の評価を行う。`evaluate_cfg()` は原子系 CFG v3 の既存リーダーを使う。エネルギーと電荷の有限性、総電荷誤差 1e-8 e 以内を確認する。
- 公式 `Calculator.evaluate()` は力も求めるため使用しない。公式の `energy.py:105–165` では無効な結合次数項も `np.where` の選択前に指数計算され、オーバーフローと逆微分時の無効演算が起き得る。`rmc_util` 内の `_ReaxffEnergyModel.bond_orders()` で σ・π・ππ 別に両端の半径が正の項だけを評価。元の全近接リストは残す。xreac 更新時は補正係数、カットオフ、内部 API と下記回帰値を再確認する。
- v2023.1 のマニュアル I.Q.1.3・I.Q.2、`Source/FNC_POT.cpp` の `ReadTabPot`、`Source/Aenet.cpp` の `CalcANN` を照合した。外部表は固定の距離依存項、AENET は専用ライブラリを呼ぶ。ReaxFF を受理判定に使うには、試行前後の配置で評価した全系エネルギー差を RMC 側に渡す必要がある。評価クラスは数値単位を xreac の kcal/mol のまま返す。

- [常駐プロセス](src/rmc_util/runners/reaxff_worker.py) は、初期化の1行で係数パス、原子順の元素名、実セル、総電荷を受け取る。以後は全座標1配置につき、全系エネルギー [kcal/mol] を1行で返す。評価器は1プロセスで共用する。異常時はエラー応答と終了コード1、通常終了は標準入力の EOF。 [通信形式](docs/ja/potentials.md#reaxff-worker)
- 接続用の別ビルド `v2023.1_xreac_server/Source/RMC_POT.cpp` は初期評価 733–735 行、カットオフ通過後の評価 2355 行、ΔU 判定 2495–2501 行、最終受理時の更新 3096 行。初期評価の停止を経て、修正後の利用者ログで初期評価・試行ループ・最終受理エネルギー表示・正常終了を確認。試行別の棄却理由と基準更新の数値追跡は未検証。
- 2026-12-13、zaiene-hpcs2024 の一時仮想環境で Mac の作業ツリーから作った wheel と通常環境の公式 xreac v0.10.0（Python 3.11.13）を使用。照合に使った原子系 CFG（Si, Al, O, Na 順、1,512原子、総電荷 0 e）を `read_atomic_cfg_structure()` で読み、Zhang et al. (2024), DOI 10.1063/5.0194486, 補足 S3 の `Zhang-2024-S3.ffield` と実セル、全座標を worker に送信。全系エネルギー −217349.79664867942 kcal/mol、以前の比較値との差 0.0 kcal/mol、終了コード 0。overflow・invalid・divide by zero は例外扱い。vdW 方式混在の警告は残る。公式ソースと通常環境は無変更。これは実装間の照合であり、力場の物理的妥当性は未検証。

- Mac の Python 3.12 で xreac を模擬して子プロセスを起動し、初期化の応答、同一プロセス内の連続評価、入力値の受け渡し、標準出力と診断の分離、EOF 正常終了、不正入力・評価エラー時の終了を確認した。

- [worker単体の試験例](example/test_reaxff_worker.py) は、開発版を `pip install .` した Python で `python example/test_reaxff_worker.py /path/to/Zhang-2024-S3.ffield` と実行する。修正版RMC_POTと同じ `python -X utf8 -m rmc_util.runners.reaxff_worker` をローカルソケットにつなぐ。24 Å の立方セル中に置いた中性の Si(OH)₄ を使い、最初の O–H を 0.05 Å 伸ばす前後の全系エネルギーと差を直接評価と比較する。同一 worker に初期配置・変位配置・初期配置の順で送り、再評価の一致と EOF 後の正常終了も確認する。照合は通信経路の回帰試験で、原論文のエネルギー再現性や .exe との接続は別試験。 xreac を模擬し、実際の worker とソケットで正常応答・再評価・EOF を確認した。worker の応答だけにずれを入れた場合は試験が失敗した。今回の一時環境で実係数を使った A → B → A も合格。A = −913.747101359、B = −912.283269809、再評価 A は同値、ΔU = 1.4638315499 kcal/mol。
- 接続試験では配布版 [rmc.py](scripts/rmc.py) を使い、`config.yml` の `rmc_bin` を修正版 `rmcp_xreac_agc.exe` の絶対パスに設定する。runner は親プロセスの `RMC_XREAC_*` 環境変数を子プロセスに引き継ぐ。新規 DAT は `rmc_init.py` で自由形式かつ CFG と同じ型順の `CHEMICAL-SYMBOLS` を設定し、内蔵エネルギー項を無効にする。

## 検証状況と次に確認すること

| 項目 | 確認済みと残り |
| --- | --- |
| v0.1.11 の配布 | 過去のローカル検証で wheel と sdist の3ファイル収録、wheel を入れた仮想環境で YAML の配置・読込・上書き制御を確認済み。日英 Pages の HTML 生成も確認済み。当時の検証結果であり、他の版の配布検証とは区別する。 |
| v0.1.12 の配布 | 前回の模擬検証で7ファイルの一覧・列揃え、全指定、拡張子あり・なしの個別指定、スキップと上書きを確認。次は実際の wheel/sdist 内容、隔離した環境での CLI、実データでの plot 4本、日英 HTML を確認する。 |
| v0.1.13 の準備 | メタデータ、7 ファイルの配布設定、日英の SHIK 例と参照先、`vasp_util` を読み込まない配布版 init を確認。書き込みをメモリ上で捕捉し、10 ペアの表、kJ 換算、`[ NBPOT ]` の順序、既存の `partials` と COORD・SNC の扱いを確認した。wheel/sdist と Pages HTML のビルドは未実施。 |
| 単独起動時の依存 | v0.1.13 で `scripts/rmc_init.py` の未使用の `vasp_util` インポートを除去した。`scripts/rmc.py` と配布版 init は RMC 側の `Config` を使う。ローカルの `vasp_util` は VASP 側の `Config` を持ち、配布メタデータで `rmc-util` に依存する。 |
| ログと再開 | [next_log_dir_name()](src/rmc_util/util/find_next_log_index.py) は単独実行で RMC のログディレクトリを走査し、最大の次を採番する。空のディレクトリでは 0 始まり。連成の共通採番と再開判定は `rmc_dft` が担当する。 |
| 統合と障害時 | 添付三者の組合せで、通常・手動シーケンス、既存ログからの再開、番号付き init、Ctrl+C や実行失敗時の結果退避は未実行。添付 VASP runner は処理失敗時に `sys.exit(-1)` を呼び、RMC runner の `False` 返却とは扱いが異なる。呼び出し側を含めて確認する。 |
| 公開 | [Pages workflow](.github/workflows/pages.yml) は main への push または手動起動で [docs/build.sh](docs/build.sh) を実行し、Sphinx の英語出力を公開ルートにも配置する。[PyPI workflow](.github/workflows/publish-pypi.yml) は GitHub Release の公開または手動起動で配布物をビルド・公開する。今回はローカル設定の確認まで。リモートの公開状況は未確認。 |

v0.1.15 のバージョンと日英の変更履歴を作業ツリーで更新した。README、Pages、関連 docstring を `v0.1.14` からの差分と照合した。今回の確認は入力例・実装・文書の静的確認。パッケージと Pages のビルドおよび RMC 計算は未実施。ステージング、コミット、タグ作成、公開は利用者が行う。

v0.1.16 は論文係数からの Thomas 入力、既存 SHIK 入力の選択、組み込み項・外部二体表・AENET の対応範囲を日英の README、変更履歴、Pages に反映した。実データでの Thomas RMC 実行と物性の検証は未実施。

v0.1.17 は CFG からの Thomas 周期結合表の選択、配布版 init の CFG 入力例、日英のポテンシャル専用節を追加した。バージョンと日英の変更履歴を揃えた。準備時点で未追跡だった英語版 `docs/en/potentials.md` は現行の追跡ファイルに含まれる。本番 RMC の実行や物性の検証は未実施。

0.1.17 の wheel・sdist を隔離した一時ディレクトリで作成した。配布メタデータの版と NetworkX 依存、wheel の同梱7ファイルと Thomas の CFG 入力例を確認した。日英 Pages は英語の未追跡原稿を含めてローカルで生成し、目次とコード例を確認した。公開反映は未実施。

0.1.18 の配布準備として `pyproject.toml`、日英の CHANGELOG・README・Pages と docstring を揃えた。隔離した作業コピーで wheel・sdist の版番号、wheel の配布スクリプト7ファイル、共通 DAT クラスの球密度 API を検証した。日英の Sphinx HTML を生成し、非周期ガイドと API へのリンクを検証した。警告数は比較元と同数の177件。RMC_POT 本体の計算、ステージング、コミット、タグ付け、公開は未実施。

0.1.18 の作業後、マニュアル I.R・II.C・II.E と v2023.1 のソースに照らし、日英の X 線1件の固定・自由 DAT 全体、Python による生成・編集、角度分布と配位数の設定例を追記した。球状試料の初期配置、密度からの半径補正、球面を考慮した動径ヒストグラムと起動ログの見方を説明し、`rmc_init.py` と `config.yml` に配布例の前提と非周期版の選択を追記した。自由形式の FNC モード3の出力は本体が受理する `MOVE_IN` に揃え、旧 `MOVE-IN` は読込時の互換表記として扱う。

固定・自由の手書き DAT と Python 例の主要入力値、自由形式の角度・配位キー、FNC モード3の新旧表記、非周期用コメントを有効にした `rmc_init.py` の両形式をメモリ上で検証した。日英のガイドは MyST でレンダリングを確認した。この追加作業では RMC_POT 本体と Pages の Sphinx ビルドは未実施。

0.1.19 の配布準備では、`pyproject.toml` と日英の CHANGELOG・README・Pages の版番号と参照先を照合した。CLI の入口、同梱7ファイル、Python 3.10 構文、Git 差分を確認した。wheel・sdist と Sphinx HTML の新規ビルド、RMC_POT の再実行、公開環境への反映は未確認。

0.1.20 の配布準備では、`pyproject.toml`、日英の CHANGELOG・README、Pages の各入口を揃えた。X 線の列選択と自由形式の係数切替の検証範囲は上の「X 線の外部部分散乱重み」に記載した。wheel・sdist と Sphinx HTML のビルド、公開反映は未実施。

0.1.21 の配布準備では、`pyproject.toml`、日英の CHANGELOG・README と Pages の入口を更新した。従来の変更履歴、章へのリンク、配布ファイル7件と Python 3.10 の構文を確認した。wheel・sdist と Sphinx HTML のビルド、RMC_POT での再実行、公開反映は未実施。

ビルドコマンドと起動設定は日英 README だけでも確認できる。Pages ではインストールガイドのビルド節に置き、入力・拘束・API の各ページから参照する。`readme_manual.md` と `readme_examples.md` は転載をやめ、用途別の案内として既存のページを維持した。日本語 `software.md` は英語版と同じ粒度の構成説明に整理した。

v0.1.21 の最終照合では、配布 `rmc_init.py` のコメント例を含む `rmc_dat` の参照38種を日英 README と照合した。固定・自由の基本 XRD、自由の COS・COORD・SNC、両形式の距離 FNC の切替と範囲、AENET の登録、SHIK の10ペア表、Thomas の LJ DAT をメモリ上で確認した。SHIK の新規表には `prefer_existing=False` が必要。AENET のビルド名と起動メッセージ、AENET ビルドで `[ AENET ]` が必要な条件を v2023.1 のソースで確認した。Thomas の結合探索を含む RMC 計算の実行は未実施。

配布 `rmc_init.py` の有効行とコメント例から `rmc_dat` の参照33種を抽出し、日英 README の固定・自由 DAT と Python の対応、および Pages の節へのリンクを照合した。基本 XRD の両形式、角度・配位数・SNC、AENET、FNC の範囲、自由形式の交換・履歴の例は、Python で出力をメモリ上に作って確認した。SHIK の手書き断片は DAT の読み込み、Thomas の LJ 断片は setter の出力と照合した。固定の交換 setter は割合を整数化するため、小数の割合を必要とする例は固定 DAT の直接編集として記載した。この文書更新での Pages ビルドと RMC_POT の実行は未実施。

### 残る確認と着手点

| 確認対象 | 起点と完了条件 |
| --- | --- |
| Linux での非周期計算 | v2023.1 の NOPER ビルドと、既知の半径・CFG・X 線データ各1件を揃える。固定・自由で本体の採用した半径・密度・ビン、正常終了、出力を照合する。過去の Apple Clang での試行、Python の入力生成とは別の検証。 |
| 境界条件と入力矛盾の検査 | 現行の `init()` が行う形式のチェックと、未実装の周期／非周期やバイナリのチェックを分ける。要求されたら最初に既存周期・既存非周期・入力不足で期待する操作を決め、固定の末尾を誤認しない入力で検証する。 |
| 実験データなしのランチャー経路 | [preprocess()](src/rmc_util/rmc_pot.py) の実験ファイル検査から確認する。対応を追加する場合は後処理と HST を含めた成功・中断の動作も確認する。 |
| 配布テンプレートでの初回計算 | [配布設定](scripts/config.yml) と [配布 init](scripts/rmc_init.py) は Si・Al・O・Na の固定形式 X 線1件に揃えた。メモリ上で固定・自由の選択と Ni₃Fe₁ の外部・内部係数の DAT 生成を確認した。実験データと `rmcp.exe` を揃えた本体の起動は未確認。 |
| ランチャーの成功・失敗・収束 | [起動スクリプト](scripts/rmc.py) は `run_rmc()` の `False` を終了コードに反映しない。[runner](src/rmc_util/runners/run_rmc.py) は `auto_converge=False` の成功時にも収束の文言を記録する。変更時は入力不備、本体失敗、正常終了、収束判定あり、中断時の結果退避を確認する。 |
| 複数実験の結果解析 | 複数データセットを含む本体出力で、各表の列と描画の選択を照合する。部分散乱の確認には `.pfq` を用い、原子対順を本体出力と照合する。 |
| 統合、力場、公開環境 | 統合側の実行・再開は対象版を揃えて検証する。Thomas の実計算と文献値の比較、HPC インストール、PyPI と Pages の実際の公開状況はローカルの検証から独立して確認する。 |

2026-12-09 の引継書更新は `AGENTS.md` と `HANDOFF.md` を対象とし、`7a063f0` の実装、配布設定、履歴、日英文書と照合した。ローカル参照54件と、記載した Python 例の 3.10 構文・固定／自由の API 名と引数を静的に確認した。計算・ビルド結果は上記の実施時点に対応する。

## v0.2.0 の実行と退避

ローカルの v0.2.0 作業ツリーから sdist と wheel を生成した。wheel の配布メタデータと一時環境への導入を確認し、`rmc_dft`・`vasp_util` を読み込まずに RMC の公開入口を import できた。SiO₂ の CFG を `cfg2poscar()` で名前付き `.vasp` に出力し、作業用 `POSCAR` が作られないことを確認した。Qn 0.0.2 はこの変換に `rmc-util>=0.2.0` を直接要求する。今回の確認はローカル配布物を対象とし、PyPI・HPC への反映は未確認。

単独実行での退避は明示した場合だけ行い、連成実行では `rmc_dft` が指定した退避先を使います。RMC の DAT・CFG・解析出力の退避は `RmcPot.postprocess()` が担当します。旧変換入口は `rmc_dft` に委譲します。入力の準備と中断時の退避は [実行ガイド](docs/ja/guide/workflow.md) を参照してください。

分離前の `example/rmc.py` にあった初期 CFG の準備例と退避先の考え方を、現行の `scripts/rmc.py` と runner のコメントに反映した。変更前後で実行部分のトークンと構文木は一致した。

形式の責務を整理した際に、CFG 書き出しの計算式・出力本体は分離前のコードを再利用し、座標の準備にも元のダミー行を持つ配列を使う。POSCAR の解析と Cartesian→分率座標の正規化は `VaspPoscar` に任せる。RMC の後処理は元の収集・退避の順序、ログ出力とコメントを維持する。テスト用2元素構造で分離前の Direct CFG と現行の Direct・Cartesian CFG がバイト単位で一致した。

`RmcPot.cfg2poscar()` を削除した。相互変換は `rmc_util.util.cfg2poscar.cfg2poscar()` と `rmc_dft.util.poscar2cfg.poscar2cfg()` を使う。CFG→VASP の CLI は変換成功後に名前付き `.vasp` を作業用 `POSCAR` に配置する。

明示的な相互変換の旧関数は、引数と名前を維持して `rmc_dft` 側の同名関数を呼ぶ。実行 runner の採番とログ退避は、変換の互換入口に依存しない。

## インストール済みの配布版を確認する

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`rmc_util.__version__` と `rmc_util.version` の `version()` は、
導入済みの `rmc-util` の配布メタデータから版を返す。版番号は
`pyproject.toml` の `[project].version` で管理する。配布メタデータが
見つからないソースツリーでは `None` を返す。

変更したソースと導入済みメタデータで、両入口が `0.2.8` を返すことを確認した。


## LAMMPS ReaxFF の設定 API

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

自由形式 DAT では `set_lammps_potential()` と `set_lammps_debug()` を使う。
PuReMD の対応メソッドと名前の付け方を揃えた。総電荷は中性固定で、
QEq 異常時は LAMMPS 独自の判定で停止するため、対応する設定引数はない。
固定形式で有効化を指定した場合は警告を出す。対応実行ファイルは
`config.yml` の `rmc_bin` で選ぶ。実行確認は未実施。
