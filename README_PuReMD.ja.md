# RMC_POT++ v2023.1 と PuReMD の直接連携

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/ohara-lab-su/rmc_util/blob/main/README_PuReMD.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://github.com/ohara-lab-su/rmc_util/blob/main/README_PuReMD.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/puremd.html)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.ja.html)

2026-12-13 ・ 連携版 `v2023.1_PuReMD` ・ `rmc_util 0.2.2` 対応

**現行手順**　ビルドは[第4節冒頭](#4-zaiene-hpcs2024-での-puremd-の取得から-rmc_pot-のリンク確認まで)、入力と起動は[第4.8節](#48-rmc_util-からの使い方)。`build_rmc_pot.sh` が `Makefile_puremd` を使って `rmcp_puremd_agc.exe` を作る。係数パス・sigma・総電荷は自由形式 DAT の `[GENERAL]` に書く。HPC の環境スクリプトはライブラリパスを設定する。`RMC_PUREMD_*` を使う旧入力、`make` を直接呼ぶ旧ビルド、`*_datselect.exe` の記述は当時の検証を再現するための記録。 [日英の実装・復元手順と全パッチ](https://ohara-lab-su.github.io/rmc_util/ja/puremd.html)

**到達点**　C++ の試行処理と PuReMD の公開 C API を接続した。zaiene-hpcs2024 で直列ライブラリと対応版をビルドし、動的リンクを確認した。同一座標のエネルギー比較と12生成の動作試験を完了した（第5節）。試行ログを追加し、距離・エネルギー・データ側で棄却されたときの基準の保持を少数試行で確認した（第5節）。長時間の動作と両エンジン間での試行履歴の一致は未検証。原版に同梱された `rmcp.exe` はこの連携を含まない。

記録17では、既存 DAT の既定を従来の評価器とし、各入力で `USE-PUREMD` によって PuReMD を選べるようにした。当時の3構成のビルドとリンクは第5節に記録している。12生成の試験は先行バイナリでの実測。現行の自由形式 DAT 経路は、入力の生成・再読込と HPC でのビルド・動的リンクまでを確認している。

日本語の共有文書は rmc_util の `README_PuReMD.ja.md`、zeolite と rmcpot の `README_PuReMD.md`。変更時は三つを一緒に更新し、SHA-256 を照合する。英語版は rmc_util の `README_PuReMD.md`。ソースの版、差分、係数、実行条件、実測と未確認事項を一組として残す。ローカルの論文 PDF、係数、実験ファイル、実行ファイルはこの文書に同梱しない。

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

`rmc_util` v0.2.4 と RMC_POT v2023.1 の PuReMD 連携パッチ 2 では、
QEq の反復上限警告への対応を
自由形式 DAT で設定できます。[入力と QEq の設定](docs/ja/puremd.md)

## 1. 目的と選定の経緯

非晶質アルミノシリケート前駆体では、構造探索中に結合相手や電荷が変わり得る。ReaxFF は距離から結合次数を求め、周囲の配位を考慮して補正し、電荷平衡を解く。同じ原子間距離でもエネルギーへの寄与が周囲に応じて変わる。そこで一つの試行配置に対応する全系の位置エネルギーを求め、RMC の受理判定に使う。力場の適合性と数値実装の一致は別々に検証する。

| 候補 | 判断の根拠 |
|---|---|
| xreac 0.10.0 | Python で係数・周期境界・部分電荷を直接調べられ、総電荷制約を含む密行列の直接解を比較の基準にできた。既存の rmc_util は無効な結合次数項を指数評価前に除外し、力の自動微分を省く。常駐 worker で全座標を受け取る。 |
| JAX-MD | 自動微分や加速器も選べる。直接解と反復解、精度、近傍数、周期像を揃える必要がある。今回の目標は C++ の試行ループから直接利用できる実装。 |
| LAMMPS の ReaxFF | Zhang らの論文との比較先。MD エンジンを経由せず、独立した C API で評価する構成を選んだ。 |
| PuReMD | 独立した ReaxFF 実装。メモリ上の座標を直接渡せる。既存の電荷ソルバー、近傍リスト、エネルギー計算をそのまま使う。初版は直列ライブラリで RMC 側のスレッドと分離する。 |

Python 版の計算時間には座標転送、電荷の直接解、全系の多体項などが含まれる。通信時間の割合は未測定。C API の採用でプロセス間通信をなくせるが、対象セルでの評価時間は第5節に示す。xreac の C++ 移植は独自に検証する数式を増やすため採用しなかった。

調査の経緯は zeolite の `zeolite_force_field_review/` 内の `reaxff_engine_comparison.md`、`reaxff_charge_equilibration.md`、`reaxff_direct_solve_test.md`、`reaxff_rmc_pot.md` にある。実装済み Python 版の記録は rmc_util の `README_xreac.ja.md` と `README_xreac.md`。比較対象は `v2023.1_xreac_server` と xreac `2d0f2bda35056a1ac941a68d4df16670923ccfd5`。

## 2. ソースと責務

rmcpot の `v2023.1/` を `v2023.1_PuReMD/` に複製して連携を実装した。連携実装者は **K.NAKADA (kengo.nakada@mat.shimane-u.ac.jp)**。既存の xreac 版と同じ判定位置を使用する。原版・既存版・current は切り替えない。

| 対象 | 役割 |
|---|---|
| `Source/PuReMDPotential.h`, `.cpp` | `Start` で原子型を対応付け、`Evaluate` で全座標を実長に変換し、PuReMD の位置エネルギーと検査用電荷を取得。 |
| `Source/RMC_POT.cpp` | 581 行付近でビルドとの整合を確認。PuReMDを選んだ場合、705 行付近で初期評価、2402 行付近で試行評価、2546 行付近でポテンシャル判定、3172 行付近で最終受理を反映、3758 行付近で異常終了または最終値表示。 |
| `Source/RunParams.cpp`・`global.cpp`・`classes1.h` | 自由形式 DAT の `[GENERAL]` で `USE-PUREMD`、`PUREMD-FILE`、`PUREMD-SIGMA`、`PUREMD-TOTAL-CHARGE` を扱う。選択時に設定を検証し、起動時の設定概要と再出力 DAT に記録する。 |
| `Source/Makefile_puremd`、`Source/build_rmc_pot.sh` | オーバーレイが原版と同一の `Makefile` を読み込み、`_PUREMD`、アダプター、版固定の共有ライブラリを追加する。スクリプトは `AGC=0` を指定し、リンク確認後に `rmcp_puremd_agc.exe` を配置する。 |
| rmcpot 直下の `CMakeLists.txt` | CLion の解析専用ターゲット `rmcpot_puremd_index` を追加。実行用 Linux ビルドには Makefile を使う。 |
| rmc_util | 入力生成と起動を担当。既存の `rmc.py`、`rmc_init.py`、`config.yml` の役割を維持する。試行ごとに Python や worker を呼ぶ処理はない。 |

### 変更範囲の表記

`Source/` の C++ と Makefile では、追加・置換の範囲を `BEGIN K.NAKADA` と `END K.NAKADA` で囲む。開始と終了に同じ変更名を添える。離れた試行処理や DAT の読込み・保存、ビルド設定は個別の範囲で、一行だけの置換も囲んだ。新規の `PuReMDPotential.cpp` と `.h` は全体が追加範囲。置換を取り消すときは原版の該当行を復元する。

7ファイルに40組のコメントを追加し、コメントを除いたファイルが変更前とバイト単位で一致することを確認した。開発元は Mac の `~/zaiene_dev/rmcpot/v2023.1_PuReMD/Source/`、同期先は zaiene-hpcs2024 の `/home/hpc/rmcpot/v2023.1_PuReMD/Source/`。同期前後に対象7ファイルの SHA-256 を照合した。ビルド・計算記録の行番号とハッシュは各検証時点のもので、現在は変更名でも対応箇所を検索できる。

### 座標・係数・電荷

1. RMC が選択した現配置を `config.PutToBox()` の後で読む。周期立方セルの半辺長を h = `SimpleCfg::boxedge` とし、規格化座標 u を各成分について x = (u + 1)h [Å] に変換する。`setup2` へ渡す配列は原子順の x,y,z とセル (2h, 2h, 2h, 90, 90, 90)。角度は度。試行時も同じ変換を使う。
2. 自由形式 DAT の `CHEMICAL-SYMBOLS` を CFG の型順で与える。各型を `pnatoms` の個数だけ展開する。外部 ffield の表題、一般係数個数とその行数、原子型数、見出し3行に続く標準4行/型の先頭記号だけを対応付ける。大文字・小文字を区別せず重複名・未知名を拒否する。複数の力場型を一つの元素に割り当てる入力は対象外。係数値の解釈は PuReMD が担当する。実行中は係数ファイルを変更しない。
3. Zhang らの補足 S3 の型順は H, O, Al, Si, Na, K, X。CFG が Si, Al, O, Na の順なら C API の 0 起点型番号は 3, 2, 1, 4。検証に用いたテキスト版 ffield の SHA-256 は `9415a95bbd11113ca7e80cec89ca95c1ef9a39ab3108dea215c10dfe6c9a739e`。S3 のテーパーは 0–10 Å。RMC の最近接禁止距離とは独立。
4. 初回の評価で `setup2(..., ffield, nullptr)` を使い、`set_control_parameter` で `nsteps=0` を明示。H があるときだけ `hbond_cutoff=7.5` Å とする。PuReMD の既定は 0。xreac 0.10.0 の [energy.py](https://github.com/hsulab/xreac/blob/v0.10.0/src/xreac/energy.py#L248-L275) は 7.5 Å とテーパー上限の小さい方を使う。ここで比較対象とした S3 の上限は 10 Å。別係数では再照合が必要。
5. `simulate` は初期配置の力・エネルギーを計算し、MD 時間積分を行わない。`get_system_info` の第1出力 E_Pot [kcal/mol] を使う。`get_atom_charges` で部分電荷を取得し、非有限値・総電荷のずれを検査する。後続の評価ではゼロ初期値を設定したハンドルに `reset2` を使い、終了時に `cleanup`。上流ライブラリにコード変更は加えない。

初版は棄却候補からの履歴の混入を避けるため、PuReMD ハンドルを評価ごとに生成・解放した。記録15では、既定の `reset2` がその履歴を読むことを確認し、固定版で `cm_init_guess_extrap1=5`、`cm_init_guess_extrap2=5` に設定してゼロからQEqを解く方式に変更した。力の評価と各配置でのQEqは残る。少数の同一座標比較とRMC動作確認、残る長時間安定性の検証については第5節を参照。

## 3. 数式と受理の順序

PuReMD の `system_props.c:214–221` に従う。各項の係数・電荷・周期像・結合次数の補正を RMC 側で再計算したり、特定原子の寄与だけに分割したりしない。

```text
U = E_BE + E_Ov + E_Un + E_Lp + E_Ang + E_Pen + E_Coa
  + E_HB + E_Tor + E_Con + E_vdW + E_Ele + E_Pol
```

順に結合、過配位、低配位、孤立電子対、角度、ペナルティー、三体共役、水素結合、ねじれ、四体共役、分散・反発、静電、分極の寄与。運動エネルギーは含めない。中性セルの電荷平衡は以下の制約付き問題で整理できる。χ は電気陰性度、H は硬さと遮蔽静電相互作用を含む行列、1 は全要素が 1 のベクトル。

```text
min_q  χᵀq + qᵀHq/2     subject to 1ᵀq = 0
Hq + χ + λ1 = 0
Hs = −χ,  Ht = −1,  q = s − t (1ᵀs)/(1ᵀt)
```

t の符号を反転しても q は同じ。PuReMD の既定 QEq は二つの線形系を反復法で解く。参照版の設定は `GMRES_S`、`cm_solver_q_err=1e-6`、最大反復設定 100、再始動設定 50。xreac 側は電荷制約を加えた (N+1) 次の直接解。両者の定数、行列、相互作用の打切りと電荷初期値が同じかは独立に検証する。連携部の |Σq| ≤ 10⁻⁸ e は中性条件の検査であり、ソルバーの収束を保証しない。非零の総電荷はこの連携版で拒否する。

| 試行の段階 | PuReMD 呼出し | 受理済み基準 U₀ |
|---|---|---|
| 初期配置 | 全系を1回評価 | 初期値を設定 |
| 座標移動なし、または距離判定で棄却 | なし | 保持 |
| `CheckCutoff` 通過 | 候補全座標を1回評価し U₁ を取得 | 保持 |
| ポテンシャルで棄却 | 追加評価なし、既存の巻き戻しへ | 保持 |
| データ・幾何拘束で棄却 | 同上 | 保持 |
| 原子移動が最終受理 | 追加評価なし | U₀ ← U₁ |

```text
ΔU = U₁ − U₀                       [kcal/mol, セル全体]
ℓ  = −ΔU / (2 σ_U²)
ℓ ≥ 0       通過
ℓ < −20     棄却
それ以外     Ran1(seed) ≤ exp(ℓ) で通過
```

σ_U² の数値単位は kcal/mol。原子数で割らず、実験の σ とは区別する。例えば σ_U=0.1、ΔU=0.02 kcal/mol なら通過確率は exp(−1)。これは連携比較用の例で、物理温度を較正した値ではない。通過後に通常のデータと拘束の判定を行う。二段判定なのでエネルギー低下と実験残差増大を足し合わせて相殺しない。xreac 対応版と同じく MOVEOUT で `move.ntcl_selected > 0` の場合もエネルギー判定を行い、通常の残差側の乱数判定には既存の例外が適用される。

API の失敗・非有限値・電荷異常は初期化または試行エラーとして扱う。試行エラーは座標とグリッドを戻し、スレッド終了処理を経て非ゼロ終了する。通常の棄却として続行しない。PuReMD 内部で `exit` や `assert` に至る異常は呼出し元で捕捉できない。組込み項の表示や HST に外部 U は加算されない。標準出力では `PuReMD initial potential energy` と `PuReMD final accepted potential energy` を確認する。

## 4. zaiene-hpcs2024 での PuReMD の取得から RMC_POT のリンク確認まで

### 現行のビルド手順

ビルド先と実行先は zaiene-hpcs2024。Mac 側は RMC_POT 対応版のソース、`Makefile_puremd`、`build_rmc_pot.sh` の開発元。HPC への同期後、以下を実行する。

```bash
source "$HOME/pubRemod/env_puremd.sh"
bash "$HOME/pubRemod/build_puremd.sh"
bash "$HOME/rmcpot/v2023.1_PuReMD/Source/build_rmc_pot.sh"
```

`build_puremd.sh` は保存済み ZIP と版別リンク `v7276c1545` を照合し、上流の Autotools で直列共有ライブラリを作る。`build_rmc_pot.sh` は原版と同一の `Makefile` に PuReMD 専用の `Makefile_puremd` を重ねてビルドし、固定版へのリンクを確認してから `rmcp_puremd_agc.exe` を配置する。実行前に読み込む環境は `env_puremd.sh` で用意する。係数、sigma、総電荷は DAT に記録する。以下の詳細な取得・ビルド記録にある別名の実行ファイルや手順は各検証当時のもの。

**実施記録と再現手順（2026-12-13）**　4.1–4.4 と 4.6–4.7 は zaiene-hpcs2024、4.5 は Mac。既に作成した実行ファイルの検査は 4.2 → 4.4 の検査部分 → 4.7 と進む。4.8 の計算例は今回の実行範囲外。PuReMD は公開 ZIP から取得し、上流のソースと ZIP を独立して保存する。係数、CFG、Python、xreac、LAMMPS は両ビルドに不要。

**公開状況と採用根拠（2026-12-13 確認）**

| 比較対象 | 公開情報と識別方法 |
|---|---|
| 公式配布元 | [MSU SParTA / PuReMD](https://github.com/msu-sparta/PuReMD) は [README 第14行](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/README.md#L14) で開発版と明記。[GitHub Releases](https://github.com/msu-sparta/PuReMD/releases) は0件。正式版 v1.0 の公開はこの配布元では確認できない。 |
| 最新の公開タグ | [タグ一覧](https://github.com/msu-sparta/PuReMD/tags) は `v1.0-rc1` の1件。2019-08-04 UTC のリリース候補で、コミットは `dace6d031540bfbf6ce2d6472e964dcffd3177df`。 |
| 採用した開発版 | 確認時の [main 先頭](https://github.com/msu-sparta/PuReMD/commits/main/) は [7276c1545a029ae438f0a6bbc2f4a2147822695c](https://github.com/msu-sparta/PuReMD/commit/7276c1545a029ae438f0a6bbc2f4a2147822695c)。コミット日時は 2025-10-05 09:03:24 JST。対応する公開タグなし。初回も再取得時も [このコミットの ZIP](https://github.com/msu-sparta/PuReMD/archive/7276c1545a029ae438f0a6bbc2f4a2147822695c.zip) を使用。 |
| 版番号の読み方 | [候補版](https://github.com/msu-sparta/PuReMD/blob/v1.0-rc1/configure.ac#L6) と [採用版](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/configure.ac#L6) の `AC_INIT` はともに `1.0`。パッケージ表示だけでは両者を区別できない。 |

初回は連携部の構文を確認した C ヘッダーと同じコミットを固定した。再導入に先立って旧タグとの互換性を確認した。旧タグの [Makefile.am 第9行](https://github.com/msu-sparta/PuReMD/blob/v1.0-rc1/Makefile.am#L9) は `sPuReMD/lib/libspuremd.la` を生成する。[spuremd.h 第36–47行](https://github.com/msu-sparta/PuReMD/blob/v1.0-rc1/sPuReMD/src/spuremd.h#L36-L47) には `simulate` と `cleanup` があるが、座標を直接渡す `setup2`、制御値を設定する `set_control_parameter`、系のエネルギーと各原子の電荷を取り出す `get_system_info`、`get_atom_charges` の宣言がない。ライブラリ名だけ変えても現在の連携コードの要求を満たせない。

採用版の [Makefile.am 第14行](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/Makefile.am#L14) は直列版 `lib/libpuremd.la` を生成し、[puremd.h 第39–73行](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/puremd.h#L39-L73) は必要な6関数を宣言する。この互換性を選定条件とした。以後も再現には上記の完全なコミット ID を使う。新しい版に切り替える際は公開状況と C API を再調査し、共有ライブラリと実行ファイルを再検証する。

**再導入記録（2026-12-13）**　zaiene-hpcs2024 の `/home/hpc/pubRemod/` で前回の8項目を確認して削除し、空の状態から同一コミットの ZIP を再取得した。ZIP、展開直後の338ファイルのハッシュ一覧、再ビルドした直列共有ライブラリの SHA-256 はそれぞれ初回と一致した。この段階では既存の `/home/hpc/rmcpot/v2023.1_PuReMD/Source/rmcp_puremd_agc.exe` は再ビルドせず、RPATH、リンク先の実体、6関数の提供と参照、`ldd -r` での依存関係を再確認した。エネルギー評価と RMC 計算は未実施。 ZIP の SHA-256 は `604fe7471ec9416a0170bcc1f2dee05666e1ab82477cc64fce04f65305738c9d`。導入環境の記録は同機の `/home/hpc/pubRemod/README.md` にある。

- [上流のビルド説明](https://github.com/msu-sparta/PuReMD#build-instructions)と `configure.ac:33–40` のヘルプには OpenMP が既定とある。このコミットの引数省略時の代入は serial=yes、openmp=no。両方を明示する。直列版は `lib/libpuremd.la`、OpenMP 版は `lib/libpuremd-openmp.la`。RMC_POT は前者が生成する `libpuremd.so` にリンクする。
- [固定版の .gitmodules](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/.gitmodules) のサブモジュールは `src/dist_mem/cub`。今回の直列ターゲットは `src/shared_mem` を使う。CUDA 用 CUB の取得、MPI、GPU、OpenMP、GoogleTest、文書ビルド用の LaTeX は不要。

### 4.1 依存関係と既存ディレクトリの確認

curl、unzip、rsync、GNU Make、C11 対応の GCC、Autoconf 2.69 以上、Automake 1.15 以上、Libtool 2.2 以上、zlib 開発ファイルを用意する。上流の configure は C++ コンパイラも探索する。後段の RMC_POT 用に C++14 対応の G++ を含める。確認用に Binutils の nm と readelf、ldd、sha256sum を使う。

```bash
cat /etc/os-release
for tool in curl unzip rsync gcc g++ make autoconf autoreconf automake libtoolize nm readelf ldd sha256sum
do
    command -v "$tool" || echo "missing: $tool"
done
for tool in gcc g++ make autoconf automake libtoolize
do
    "$tool" --version | head -n 1
done
printf '#include <zlib.h>\nint main(void){return zlibVersion()==0;}\n' |
    gcc -std=c11 -x c - -o /dev/null -lz
```

最後のコマンドは zlib のヘッダーとリンクを確認する。導入済みなら追加インストールは不要。足りない場合は利用できる環境モジュールか管理者が提供するパッケージを使う。管理権限がある場合の例を以下に示す。OS に合う一方だけを使う。

```bash
# Debian / Ubuntu
sudo apt-get update
sudo apt-get install curl unzip rsync build-essential autoconf automake libtool zlib1g-dev binutils
```

```bash
# Rocky Linux / AlmaLinux / RHEL 系
sudo dnf install curl unzip rsync gcc gcc-c++ make autoconf automake libtool zlib-devel binutils
```

zlib は上流 README に従って用意する。`configure.ac:214–239` ではヘッダーなしなら機能を縮小し、ヘッダーが見えてライブラリが合わなければ停止する。MKL / LAPACKE、TensorFlow、GSL は自動検出される追加機能。直列 QEq の既定値は `GMRES_S` と `JACOBI_PC`（`control.c:364,378`）。今回のために追加機能を導入する必要はない。特に MKL / LAPACKE はヘッダーだけが見えてリンクできないと configure が停止する。GSL 検出時の `configure.ac:315,324` には単独の `-m` がある。該当するエラーが出たら `config.log` と有効な環境モジュールを確認し、不要な開発環境を外して再構成する。

### 4.2 zaiene-hpcs2024 で作業先と実行環境を固定する

初回の確認時、`/home/hpc/pubRemod`、旧案の `~/PuReMD-コミットID`、`~/rmcpot/v2023.1_PuReMD` は未配置だった。`~/rmcpot` には原版と既存版があった。次の手順は新規配置用。ビルド済みの環境を調べるだけなら、ここで環境変数を設定して 4.4 と 4.7 の検査だけを行う。

以下は **zaiene-hpcs2024 の hpc ユーザー** で Bash を使う。Mac からは `ssh zaiene-hpcs2024` で接続する。失敗時に止まるよう、作業用の Bash を開いてから実行する。再接続したら環境変数を再設定する。4.5 のみ Mac の別端末で実行する。

```bash
set -euo pipefail
export PUREMD_REV=7276c1545a029ae438f0a6bbc2f4a2147822695c
export PUREMD_ROOT="$HOME/pubRemod/v7276c1545"
export PUREMD_LIBDIR="$PUREMD_ROOT/lib/.libs"
export RMC_SRC="$HOME/rmcpot/v2023.1_PuReMD/Source"
hostname
id -un
cd "$HOME"
pwd
ls -ld "$HOME/rmcpot"
for d in "$HOME/pubRemod" "$PUREMD_ROOT" "$HOME/rmcpot/v2023.1_PuReMD"
do
    if [ -e "$d" ] || [ -L "$d" ]; then ls -ld "$d"; fi
done
```

**このビルドの MKL 依存。** ログイン時に Intel oneAPI MKL 2023.2.0 の include と lib/intel64 が有効だった。PuReMD が MKL の LAPACKE を自動選択し、直列版に `libmkl_intel_ilp64.so.2`、`libmkl_sequential.so.2`、`libmkl_core.so.2` が入った。RMC_POT の RPATH は PuReMD の場所だけを含む。`LD_LIBRARY_PATH` を外した検査では MKL 3 本が未解決になり、次の MKL ディレクトリを指定すると全て解決した。ビルド環境で既に同じ設定がある場合は追加不要。環境を引き継がないバッチジョブでは少なくとも MKLROOT と LD_LIBRARY_PATH を設定する。

```bash
export MKLROOT=/opt/intel/oneapi/mkl/2023.2.0
export CPATH="$MKLROOT/include${CPATH:+:$CPATH}"
export LIBRARY_PATH="$MKLROOT/lib/intel64${LIBRARY_PATH:+:$LIBRARY_PATH}"
export LD_LIBRARY_PATH="$MKLROOT/lib/intel64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
```

### 4.3 zaiene-hpcs2024 の ~/pubRemod/ へダウンロードして展開する

[固定コミットの公開 ZIP](https://github.com/msu-sparta/PuReMD/archive/7276c1545a029ae438f0a6bbc2f4a2147822695c.zip) を取得する。ZIP 原本と展開ディレクトリは同じ階層に残す。ZIP の検査とコメントのコミット ID 照合後に展開し、ビルドツールがファイルを生成する前に全 338 ファイルのハッシュ一覧を作る。既存の ZIP、途中ファイル、展開先がある場合は停止する。

```bash
cd "$HOME"
test ! -L pubRemod
mkdir -p pubRemod
cd pubRemod
zip="PuReMD-$PUREMD_REV.zip"
test ! -e "$zip"
test ! -e "$zip.part"
test ! -e "$PUREMD_ROOT"
test ! -L "$PUREMD_ROOT"
test ! -e "PuReMD-$PUREMD_REV"
test ! -L "PuReMD-$PUREMD_REV"
curl --fail --silent --show-error --location --proto '=https' --retry 2 \
    "https://github.com/msu-sparta/PuReMD/archive/$PUREMD_REV.zip" -o "$zip.part"
unzip -tq "$zip.part"
unzip -z "$zip.part" | grep -Fx "$PUREMD_REV"
mv "$zip.part" "$zip"
sha256sum "$zip" | tee "$zip.sha256"
unzip -q "$zip"
ln -sT "PuReMD-$PUREMD_REV" v7276c1545
cd "$PUREMD_ROOT"
test -f src/shared_mem/puremd.h
test -f src/shared_mem/puremd.c
find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > "../PuReMD-$PUREMD_REV.sources.sha256"
sha256sum "../PuReMD-$PUREMD_REV.sources.sha256"
```

取得時の ZIP の SHA-256 は `604fe7471ec9416a0170bcc1f2dee05666e1ab82477cc64fce04f65305738c9d`。[GitHub の配布仕様](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives)では同じコミットでも圧縮表現が変わり得る。次の工程で展開内容の一覧自体を今回の SHA-256 と比較する。ローカルの保存済み ZIP の再確認には `(cd "$HOME/pubRemod" && sha256sum -c "PuReMD-$PUREMD_REV.zip.sha256")` を使う。

### 4.4 zaiene-hpcs2024 の展開先で直列共有ライブラリを作る

作業先は `/home/hpc/pubRemod/PuReMD-7276c1545a029ae438f0a6bbc2f4a2147822695c/`。初回は次を実行する。初回のログを保存するため、既存ログがある場合は新規手順を繰り返さない。

```bash
cd "$PUREMD_ROOT"
printf '%s  %s\n' f76a1e856cdecbb57c6e1daacd2cef2f58020e574f1a28ba54a7384614e018b3 "../PuReMD-$PUREMD_REV.sources.sha256" | sha256sum -c -
sha256sum --quiet -c "../PuReMD-$PUREMD_REV.sources.sha256"
autoreconf -ivf > ../autoreconf.log 2>&1 || { tail -50 ../autoreconf.log; exit 1; }
CC=gcc CXX=g++ ./configure --enable-serial=yes --enable-openmp=no \
    --enable-shared --disable-static > ../configure.log 2>&1 || { tail -60 ../configure.log; exit 1; }
make -j2 lib/libpuremd.la > ../build.log 2>&1 || { tail -55 ../build.log; exit 1; }
test -f "$PUREMD_LIBDIR/libpuremd.so"
./config.status --config
tail -8 ../build.log
```

`-j2` はコンパイルの並列数。上流の数値計算コードは変更しない。`autoreconf` と configure はビルド用のファイルを生成する。ログは `~/pubRemod/{autoreconf,configure,build}.log` に保存する。既に構成済みのツリーで同じ条件のビルドを再開する場合は `make -C "$PUREMD_ROOT" -j2 lib/libpuremd.la` を使う。システムへのインストールは不要。

**共有ライブラリの検査**　再確認時は 4.2 の設定後、次を実行する。実体は `lib/.libs/libpuremd.so.1.0.0` で、`libpuremd.so` と SONAME の `libpuremd.so.1` がこの実体を指す。

```bash
so="$PUREMD_LIBDIR/libpuremd.so"
ls -l "$so"*
readelf -d "$so" | grep -E 'SONAME|NEEDED'
report=$(LC_ALL=C ldd -r "$so" 2>&1)
printf '%s\n' "$report"
if printf '%s\n' "$report" | grep -Eq 'not found|undefined symbol'; then exit 1; fi
for f in setup2 set_control_parameter simulate get_system_info get_atom_charges cleanup
do
    nm -D --defined-only "$so" | awk -v f="$f" '$NF == f {print; ok=1} END {exit !ok}'
done
sha256sum "$so"
```

### 4.5 Mac から zaiene-hpcs2024 へ RMC_POT の対応版を配置する

**ここだけ Mac で実行**。作業元は `/Users/nakada/zaiene_dev/rmcpot/v2023.1_PuReMD/Source/`。`~/rmcpot` は同じプロジェクトへのリンク。転送先の `~/rmcpot` が存在し、新しい版のディレクトリがまだないときに限って新規作成する。今回使った 49 ファイル（Makefile、*.cpp、*.h）のみを送る。既存実行ファイル、オブジェクト、他版、計算データを送らない。

```bash
(
set -e
cd "$HOME/zaiene_dev/rmcpot/v2023.1_PuReMD/Source"
ssh -T zaiene-hpcs2024 'set -e; cd "$HOME/rmcpot"; test ! -e v2023.1_PuReMD; test ! -L v2023.1_PuReMD; mkdir v2023.1_PuReMD; mkdir v2023.1_PuReMD/Source'
rsync -rt --ignore-existing --stats Makefile *.cpp *.h zaiene-hpcs2024:rmcpot/v2023.1_PuReMD/Source/
)
```

Mac での入力一覧の SHA-256 は次の方法で求めた。次節の値はこの版専用。ソースを更新したときは差分を調べて新しい一覧と照合する。

```bash
cd "$HOME/zaiene_dev/rmcpot/v2023.1_PuReMD/Source"
shasum -a 256 *.cpp *.h Makefile | LC_ALL=C sort | shasum -a 256
```

**既存の配置を更新する場合。** C++ の編集元は Mac の `~/zaiene_dev/rmcpot/v2023.1_PuReMD/Source/`。コードを変更するたびに、ビルド・計算・検証の前に zaiene-hpcs2024 の `/home/hpc/rmcpot/v2023.1_PuReMD/Source/` へ同期する。以下は Mac で実行する。先に転送先の実体を確認し、差分を表示してからソースを送り、転送後に両側のハッシュを照合する。実行ファイル、オブジェクト、他版、計算データは転送対象外。ビルド・計算・検証は zaiene-hpcs2024 で行い、実行結果は試験の記録に残す。

```bash
(
    set -euo pipefail
    cd "$HOME/zaiene_dev/rmcpot/v2023.1_PuReMD/Source"
    remote=zaiene-hpcs2024
    target=/home/hpc/rmcpot/v2023.1_PuReMD/Source
    ssh -T "$remote" 'cd "$HOME/rmcpot/v2023.1_PuReMD/Source" && test "$(pwd -P)" = /home/hpc/rmcpot/v2023.1_PuReMD/Source && test -f Makefile'
    rsync -nci Makefile *.cpp *.h "$remote:$target/"
    rsync -ci Makefile *.cpp *.h "$remote:$target/"
    local_sum=$(shasum -a 256 Makefile *.cpp *.h | LC_ALL=C sort | shasum -a 256 | awk '{print $1}')
    remote_sum=$(ssh -T "$remote" 'cd "$HOME/rmcpot/v2023.1_PuReMD/Source" && sha256sum Makefile *.cpp *.h | LC_ALL=C sort | sha256sum' | awk '{print $1}')
    test "$local_sum" = "$remote_sum"
    printf '%s\n' "$remote_sum"
)
```

2026-12-13 の照合では Makefile、C++ ソース、ヘッダーの49ファイルに差分はなく、一覧の SHA-256 は両側で `ad409a2e71a3402e93f6e8bb0c14e3031739990f1133c8bdb19cc8aed7a6b613`。この照合での転送、ビルド、計算は0件。

### 4.6 zaiene-hpcs2024 の ~/rmcpot/v2023.1_PuReMD/Source/ でビルドする

現在のビルドには第4節冒頭の `build_rmc_pot.sh` を使う。この節のコマンドとハッシュは初回から記録5までのビルドを再現するために残している。

4.2 で設定した Linux の Bash に戻る。転送後のファイル一覧を Mac で求めた値と照合する。既存のビルド記録を残す場合はこの初回用ブロックを再実行せず、次節で検査する。

```bash
cd "$RMC_SRC"
pwd
sha256sum *.cpp *.h Makefile | LC_ALL=C sort > ../Source.sha256
printf '%s  %s\n' ad409a2e71a3402e93f6e8bb0c14e3031739990f1133c8bdb19cc8aed7a6b613 ../Source.sha256 | sha256sum -c -
make check-puremd
make -n AGC=0 > ../make-plan.log
tail -1 ../make-plan.log
make -j2 AGC=0 > ../build.log 2>&1 || { tail -50 ../build.log; exit 1; }
test -x ./rmcp_puremd_agc.exe
tail -1 ../build.log
```

`check-puremd` は `$PUREMD_ROOT/src/shared_mem/puremd.h` と `$PUREMD_LIBDIR/libpuremd.so` の存在を検査する。Makefile の `ifdef AGC` に従い、`AGC=0` で高度な幾何拘束を有効化する。オブジェクトは `Linuxobj_rmcp_puremd_agc/`。入力一覧、ビルド予定とビルドログは `~/rmcpot/v2023.1_PuReMD/` の `Source.sha256`、`make-plan.log`、`build.log` に保存する。

**版を指定した再ビルド（2026-12-13）**　zaiene-hpcs2024 の `/home/hpc/pubRemod/` では、比較用の `v1.0-rc1`、採用版の `v7276c1545`、既定版の入口 `current → v7276c1545` を使う。`v7276c1545` はコミット先頭9桁に v を付けたローカルの相対リンク。Git タグは付いていない。RMC_POT のビルドにはこの版別リンクの絶対パスを使い、`current` の変更から独立させる。版別リンクの参照先は固定する。

既存の共有ライブラリと `Source.sha256` を使ってやり直す場合は以下を実行する。初回に使った実体パスから変更するため、`-B` で再コンパイルと再リンクを強制する。ログは既存分を保護するため、同名ファイルがある場合は新しい名前を選ぶ。

```bash
(
    set -euo pipefail
    set -C
    export PUREMD_ROOT="$HOME/pubRemod/v7276c1545"
    export PUREMD_LIBDIR="$PUREMD_ROOT/lib/.libs"
    test "$(readlink "$PUREMD_ROOT")" = PuReMD-7276c1545a029ae438f0a6bbc2f4a2147822695c
    cd "$HOME/rmcpot/v2023.1_PuReMD/Source"
    sha256sum -c --quiet ../Source.sha256
    make check-puremd
    make -Bn -j2 AGC=0 > ../make-plan-v7276c1545.log
    make -B -j2 AGC=0 PUREMD_ROOT="$PUREMD_ROOT" PUREMD_LIBDIR="$PUREMD_LIBDIR" \
        > ../build-v7276c1545.log 2>&1
    exe=./rmcp_puremd_agc.exe
    readelf -d "$exe" | grep -F '(RPATH)' | grep -F "[$PUREMD_LIBDIR]"
    report=$(LC_ALL=C ldd -r "$exe" 2>&1)
    printf '%s\n' "$report"
    if printf '%s\n' "$report" | grep -Eq 'not found|undefined symbol'; then exit 1; fi
    actual=$(printf '%s\n' "$report" | awk '$1 == "libpuremd.so.1" {print $3}')
    test "$actual" = "$PUREMD_LIBDIR/libpuremd.so.1"
    test "$actual" -ef "$PUREMD_LIBDIR/libpuremd.so"
    sha256sum "$exe"
)
```

確認した RPATH は `/home/hpc/pubRemod/v7276c1545/lib/.libs`。ヘッダーの検索先とリンク時の `-L` も同じ版を指定した。実行ファイルの SHA-256 は `5b9d7f41507f29dbdd4234f9da6472e5db354f4aa665418a02e33ee8693f2ea0`。共有ライブラリのハッシュと RMC_POT のソース一覧は前回と一致した。6関数の動的参照を確認し、未解決シンボルはなかった。ビルド検査には RMC 計算を含めていない。

### 4.7 zaiene-hpcs2024 で実行ファイルの動的リンクを検査する

以下の出力例とハッシュは初期ビルドの記録。現在は `build_rmc_pot.sh` が `ldd -r` と `readelf -d` でリンク先を検査し、配置した `rmcp_puremd_agc.exe` とライブラリの SHA-256 を出力する。

4.2 の設定後に、計算を始めずに再検査できる。実行ファイルが要求するライブラリ、実際の解決先、未解決シンボルを調べる。`-ef` で今回ビルドした共有ライブラリと解決先が同じファイルであることを確認する。実行ファイルに表示される 6 個の U は動的参照を表す。4.4 のライブラリ側の定義と `ldd -r` を合わせて判断する。

```bash
cd "$RMC_SRC"
exe=./rmcp_puremd_agc.exe
test -x "$exe"
file "$exe"
readelf -d "$exe" | grep -E 'NEEDED|RPATH|RUNPATH'
report=$(LC_ALL=C ldd -r "$exe" 2>&1)
printf '%s\n' "$report"
if printf '%s\n' "$report" | grep -Eq 'not found|undefined symbol'; then exit 1; fi
actual=$(printf '%s\n' "$report" | awk '$1 == "libpuremd.so.1" {print $3}')
test -n "$actual"
test "$actual" -ef "$PUREMD_LIBDIR/libpuremd.so"
readlink -f "$actual"
nm -C "$exe" | grep -E ' T PuReMDPotential::(Start|Evaluate)\('
for f in setup2 set_control_parameter simulate get_system_info get_atom_charges cleanup
do
    nm -D --undefined-only "$exe" | awk -v f="$f" '$NF == f {print; ok=1} END {exit !ok}'
done
sha256sum "$exe" "$PUREMD_LIBDIR/libpuremd.so"
echo 'Verified PuReMD linkage'
```

今回の ELF は `DT_NEEDED=libpuremd.so.1`、`DT_RPATH=$PUREMD_ROOT/lib/.libs`（絶対パスに展開済み）。ライブラリとリンク先はその場所に残す。別配置に移す場合は `PUREMD_ROOT` と `PUREMD_LIBDIR` を更新し、対応版 Source で `make -B -j2 AGC=0` により再リンクして検査する。CLion の解析時には Mac 側のソースに合わせて `-DPUREMD_ROOT=/absolute/path/to/PuReMD` を指定する。

### 4.8 rmc_util からの使い方

周期立方セル、交換率0、総電荷0 e の原子系を用意する。RMC_POT は `build_rmc_pot.sh` が生成する PuReMD 対応版を使う。`config.yml` の `rmc_bin` には実行ファイルを指定する。

```yaml
rmc_bin: /home/hpc/rmcpot/v2023.1_PuReMD/Source/rmcp_puremd_agc.exe
```

新規計算では `rmc_init.py` で自由形式を選び、CFG の型順と PuReMD の入力値を設定する。

```python
rmc_dat.init(use_free_format=True, prefer_existing=False)
rmc_dat.set_element_info(config.element_info)
rmc_dat.set_puremd_potential(
    force_field="Zhang-2024-S3.ffield",
    sigma=0.10,
    total_charge=0.0,
)
```

対応する自由形式 DAT の設定を示す。その他の実験・拘束と合わせて `rmc_dat.write()` で保存する。

```ini
[GENERAL]
USE-PUREMD = 1
PUREMD-FILE = Zhang-2024-S3.ffield
PUREMD-SIGMA = 0.10
PUREMD-TOTAL-CHARGE = 0
```

`PUREMD-FILE` は外部の ReaxFF 係数ファイル。`PUREMD-SIGMA` の二乗は全系エネルギーと同じ単位 [kcal/mol]。`PUREMD-TOTAL-CHARGE` は省略時も 0 e。相対パスは RMC_POT を起動するディレクトリを基準とする。既存の実験・配位・角度などの拘束は独立して設定できる。新規計算の CFG と実験ファイルは事前に用意し、別の計算の BCF や途中結果と分離する。正の RUN-TIME は分、負の RUN-TIME は試行生成回数。

作業ディレクトリで `source ~/pubRemod/env_puremd.sh` の後、`python rmc.py` を起動する。`WRITE-LOG` が既定の0なら、試行記録は標準出力を経由して `rmc.py` のログへ入る。過去の検証記録にある `RMC_PUREMD_*` は、当時の実行ファイルで使った入力方式。

## 5. 検証記録と次の判定

この節には初期実装から記録17までの検証を時系列で残す。行番号、ビルドオプション、実行ファイル、入出力は各記録の時点に対応する。

**今回確認した範囲**　原版複製直後に全ファイルの一致を確認。編集後、原版との差は Source の4ファイル。PuReMD の参照版が公開している `puremd.h` と `reax_types.h` の内容で連携部の C++14 構文を確認した。CLion 用 CMake の構成、Makefile の `make -n AGC=0` のコンパイル・リンク手順、外部依存が未設定の場合の停止を確認した。

一時的な模擬 C API に実ファイル S3 の型順を渡し、型対応、半辺 15 Å の座標変換、セル角、0 ステップ指定、H の有無による水素結合設定、位置エネルギーだけの取得、解放を確認した。未知元素、総電荷非零、不正なセル、非有限座標、模擬計算エラー、非有限エネルギー、電荷和異常を検出した。模擬値は物理的な評価結果に含めない。その後、実ライブラリで以下の確認を行った。

**zaiene-hpcs2024 の実測**　AlmaLinux 8.7 x86_64、GCC / G++ 8.5.0、GNU Make 4.2.1、Autoconf 2.69、Automake 1.16.1、Libtool 2.4.6、Binutils 2.30、zlib-devel 1.2.11、Intel oneAPI MKL 2023.2.0。既存環境でビルドした。configure は TensorFlow、GSL、GoogleTest について警告した。GSL はヘッダーを検出したがライブラリの検出に失敗し、共有ライブラリの NEEDED に GSL はない。PuReMD のビルドでは `forces.c:1493` に複数行コメントの警告が出た。RMC_POT のビルドログにコンパイラ警告はなかった。

| 照合したもの | SHA-256 |
|---|---|
| 展開直後の PuReMD 338 ファイルの一覧 | `f76a1e856cdecbb57c6e1daacd2cef2f58020e574f1a28ba54a7384614e018b3` |
| Mac と転送先で一致した RMC_POT 49 ファイルの一覧 | `ad409a2e71a3402e93f6e8bb0c14e3031739990f1133c8bdb19cc8aed7a6b613` |
| libpuremd.so.1.0.0 | `10220320c66e0533bea63263460df099342aab890fd85d3233d08144265e062b` |
| rmcp_puremd_agc.exe（初回・実体パス） | `d326ead246efa83735953899c1e700046ec23626a886ba8eed04fad720c90fd5` |
| rmcp_puremd_agc.exe（版指定 v7276c1545） | `5b9d7f41507f29dbdd4234f9da6472e5db354f4aa665418a02e33ee8693f2ea0` |

実行ファイルは x86-64 ELF。PuReMDPotential::Start、Evaluate と 6 関数の動的参照を確認した。通常のログイン環境で libpuremd.so.1 は指定した実体と一致し、共有ライブラリと実行ファイルの双方で `ldd -r` に欠落・未解決シンボルはなかった。ビルド場所やツールの版でバイナリのハッシュは変わり得る。このビルド検査の後に実施した数値比較を以下に示す。

**既存の比較値**　以下はすべて xreac 版で記録した値。原論文の正解値や PuReMD での測定値として扱わない。

| 条件 | 記録 |
|---|---|
| 中性 Si(OH)₄ の A → B → A、S3 | −913.747101359 → −912.283269809 → −913.747101359 kcal/mol、ΔU = +1.4638315499 kcal/mol |
| 中性 1,512 原子、初期配置 | −217349.79664867942 kcal/mol |
| 既存の短い接続確認 | 12 生成、8 試行、6 受理、54 秒。初期と最終の丸め表示は −217350 と −217351 kcal/mol。単独評価時間・収束・棄却理由はこの値からは分からない。 |

### 同一座標でのエネルギー比較と12生成の動作確認（2026-12-13）

試験の詳細記録は zaiene-hpcs2024 の `~/pubRemod/10_puremd/10_puremd_README.md`。そこに Zhang らの S3 の出典とハッシュ、Si(OH)₄ の A・B の定義と原子順、モデル2の座標・BCF・変位、総電荷 0 e と両周期セル、12生成の入力、起動方法、全試験の結果とログの所在をまとめた。`comparison.sha256` で係数、入力、座標、ログなど23ファイルを照合できる。前回の xreac は初回の初期化失敗と修正後の完了を区別して記録した。

zaiene-hpcs2024 で Zhang らの S3（第2節の SHA-256）、総電荷 0、同じ原子順、同じ周期立方セルを使用。xreac 0.10.0 はインストール済み rmc_util（メタデータ 0.2.0）の worker、PuReMD は `v7276c1545` にリンクした RMC_POT と同じ `PuReMDPotential.o` の Start / Evaluate を用いた。単位は全系の kcal/mol。ΔU は各系の初期配置 A からの差。異なる計算で得た終点もそれぞれ同じ座標を両評価器に入力した。

| 配置 | xreac U | PuReMD U | xreac ΔU | PuReMD ΔU |
|---|---:|---:|---:|---:|
| Si(OH)₄ A | −913.74710136 | −913.74723810 | 0 | 0 |
| 最初の O–H を 0.05 Å 伸長 | −912.28326981 | −912.28340512 | +1.46383155 | +1.46383299 |
| 1,512原子 A | −217349.79664868 | −217349.83957214 | 0 | 0 |
| xreac の12生成後 | −217350.60119335 | −217350.64411742 | −0.80454467 | −0.80454528 |
| PuReMD の12生成後 | −217350.29870962 | −217350.34163277 | −0.50206094 | −0.50206063 |
| Si 1 | −217349.36716476 | −217349.41008795 | +0.42948392 | +0.42948420 |
| Al 489 | −217349.93958731 | −217349.98251062 | −0.14293863 | −0.14293848 |
| O 501 | −217349.82631921 | −217349.86924242 | −0.02967054 | −0.02967028 |
| Na 1501 | −217349.43902368 | −217349.48194715 | +0.35762500 | +0.35762499 |

末尾4行は初期配置から各1原子（1始まり）だけを x 方向に +0.01 Å 動かした独立な単点。対象セルの一辺は 29.808053970 Å。初期 U の差（PuReMD − xreac）は −0.04292346。6配置の ΔU の最大絶対差は 6.08×10⁻⁷、すべて符号一致。σ = 0.10 で第3節の対数判定量に換算すると差は最大 3.04×10⁻⁵。両サイズ・両評価器で初期配置に戻したときのエネルギー差は出力精度で0。vdW 方式混在について両実装が警告し、PuReMD は Si と K で先行設定を維持した。係数は変更していない。全エネルギー差の項別原因は未特定で、この一致だけから別構造や反応経路での精度は判断できない。

新規 DAT は xreac 試験の DAT とバイト一致。PuReMD 版は 12生成・10試行・5受理で正常終了し、初期と終点のログ値は単点再評価と一致した。前回の xreac は 12生成・8試行・6受理。乱数と候補列は揃えていない。各終点までの ΔU は複数の受理移動の合計で、個別の受理判定の一致は未検証。

対象セルの同一8配置（A、両終点、4変位、A）を一巡した実時間は xreac 54.672 秒、PuReMD 0.877 秒（約62倍の時間比）。各1プロセスの起動、データ受け渡し、終了を含む1回の測定。RMC 全体の速度比や計算カーネル単体の速度比は未測定。

### 検証手順と残る確認項目

下記のうち、係数の読込、単点の全エネルギー、対象セルの上記変位、短い接続試験まで確認した。項別比較、電荷の原子別照合、QEq 残差、個別の受理過程と長時間測定は残る。

1. **係数の解釈。** S3 の型ごとに vdW の遮蔽・内壁項の指定が混在する。xreac は先頭型の方式を使うと警告した。PuReMD の `ffield.c:272–341` にも既存方式を維持する分岐がある。読み込みの成否、採用方式、エネルギー項を照合する。係数の順序や値を変えて警告を隠さない。
2. **単一点。** `rmc_util/example/test_reaxff_worker.py` と同じ 24 Å 立方セルで中心 Si を (12,12,12) Å に置く。方向 (+++),(+−−),(−+−),(−−+) を √3 で割り、Si から 1.62 Å に O、その先 0.97 Å に H を置く。配列は Si, O×4, H×4。B は最初の H を外へ 0.05 Å 動かす。C++ 側には u=x/h−1 を渡す。A→B→A の戻り誤差、ΔU と項別差を記録する。Python 版で同一実装の繰返しに使った絶対許容差 10⁻⁸ kcal/mol を別エンジン間に機械的に適用しない。
3. **対象セル。** 同一の座標・セル・係数・型順で、総電荷、最大原子電荷差、‖Hq+χ+λ1‖∞、全系 U、1 原子変位の ΔU を比べる。行列と定数が違う場合は各実装自身の残差を先に調べる。電荷・項別内訳・ソルバー残差は標準の RMC ログに出ないため、比較時に別途取得する。分極、vdW、結合次数の無効項、周期像と境界横断も確認する。
4. **受理判定。** 初期・候補 U、ΔU、ℓ、乱数、二段の判定、直後の基準 U をデバッガ等で照合する。距離棄却、エネルギー棄却、データ棄却、受理の各経路を確認する。棄却後に次の候補が最後の受理配置と比較されることが必須。初期と最終の表示だけでは判定できない。
5. **費用と評価。** 同じ候補列で初期化・係数読込、電荷、全系評価、後処理とメモリ使用量を分ける。1 評価当たりの中央値と分位点、単位時間の受理数を比較する。低 Q、配位、角度、骨格、細孔の物理的妥当性はエンジン間の数値比較と分けて検討する。

### 次の実装作業の開始時点（2026-12-13）

Mac の `~/zaiene_dev/rmcpot/v2023.1_PuReMD/Source/` を読み取り確認した。`RMC_POT.cpp:731–735` で初期エネルギーを取得し、`2349–2363` で距離カットオフ通過後の全座標を評価する。`2490–2496` で ΔU をポテンシャル側の判定に入れ、`3089–3092` で最終受理した配置のエネルギーを保持する。前節の12生成はこの接続を組み込んだ実行ファイルで行った。受理・棄却ごとの値の照合は前節の残項目。作業開始時点の Git では `v2023.1_PuReMD/` は未追跡で、`v2023.1/Source/RMC_POT.cpp` は追跡済み。今回の確認はソース変更・ビルド・計算なし。利用者の指定により15分計算は実施しない。

照合した4ファイルの SHA-256。

```text
347842246ecfa0f2768502938af2a5da474f1fe9d0e8659702ee6f97ae8d4668  RMC_POT.cpp
6d330d791e0ccbca278bec81027e75b22b3be3534ed4c7e31dad4f3da627d8d4  PuReMDPotential.cpp
58e9ffc579bc6508f7dd3601778afaede3e41c2dd2551354a4f638a6c785554a  PuReMDPotential.h
676ebbdb653d099a2e328e2b36776a5ad27f64ae64e34cebf69a6893c49c97db  Makefile
```

### PuReMD の試行ログと棄却時の基準値の検証（2026-12-13）

Mac の `~/zaiene_dev/rmcpot/v2023.1_PuReMD/Source/RMC_POT.cpp` を編集し、zaiene-hpcs2024 の `/home/hpc/rmcpot/v2023.1_PuReMD/Source/` に同ファイルを同期した。49ファイル一覧の SHA-256 は `7252fb5c9e2973e1dc9e45a676153338e189f4fb7f4f2222f692fffe4d597777`。変更したソースの SHA-256 は `28fd630748edb5c65568fa050a63e40f63ebc96bb526acfd231e290957a323b1`。PuReMD は [公開履歴](https://github.com/msu-sparta/PuReMD/commits/main/) と [タグ一覧](https://github.com/msu-sparta/PuReMD/tags) を照合し、既存の `v7276c1545` と共有ライブラリを再利用した。

#### 出力とコードの対応

`_PUREMD` ビルドで、生成番号ごとに `PUREMD_TRIAL` を1行出力する。RMC のログが開いていればそこへ、開いていなければ標準出力へ書く。1行には `step`、原子試行またはデータのみの更新を表す `move`、`outcome`、`reason`、評価前の基準 `U_before`、候補 `U_trial`、`delta_U`、判定後の基準 `U_after`、基準更新フラグ `updated` を含む。エネルギーは全系の kcal/mol、17桁で出力する。PuReMD 用の設定項目は増やしていない。受理式、乱数呼出しと判定順は従来どおり。

| RMC_POT.cpp | 分岐・出力 |
|---|---|
| 2210–2235付近 | 試行前の基準を保持し、共通の出力を定義。 |
| 2341、2375、2393付近 | FNC、距離カットオフ、評価失敗。理由は `fnc`、`distance_cutoff`、`energy_evaluation_failed`。候補未評価または評価失敗では `U_trial=NA delta_U=NA`。 |
| 2531、2609付近 | エネルギーで棄却。理由は `energy_probability_cutoff` または `energy_metropolis`。 |
| 2989、3000、3071、3110付近 | データ・拘束側の棄却。`data_constraints_probability_cutoff`、`data_constraints_metropolis` または `regression_failed`。 |
| 3149、3154付近 | 最終受理。原子試行は候補値を基準に代入して `updated=1`。`moveout` は距離違反の解消を優先した既存経路。`data_only` では基準を保持する。 |

#### HPC ビルドと試験結果

```bash
cd "$HOME/rmcpot/v2023.1_PuReMD/Source"
export PUREMD_ROOT="$HOME/pubRemod/v7276c1545"
export PUREMD_LIBDIR="$PUREMD_ROOT/lib/.libs"
make check-puremd
make -n -j2 -W RMC_POT.cpp AGC=0
make -j2 -W RMC_POT.cpp AGC=0
readelf -d rmcp_puremd_agc.exe | grep RPATH
ldd -r ./rmcp_puremd_agc.exe
```

RPATH は `/home/hpc/pubRemod/v7276c1545/lib/.libs`、未解決依存なし。実行ファイルの SHA-256 は `93be09a69e7eb1cb5231f376ffb38aa400db536c3f7e7bc3fac58cb8e8e3b82c`。49ファイルの一覧、ドライラン、ビルド、リンク検査は `~/rmcpot/v2023.1_PuReMD/` の `Source-puremd-trial.sha256`、`make-plan-puremd-trial.log`、`build-puremd-trial.log`、`link-puremd-trial.log` に保存した。

zaiene-hpcs2024 の `~/pubRemod/11_puremd_trace/` に各入力、標準出力、全試行ログ、検証結果、再現手順を保存した。両方ともモデル2の同じ初期CFG・Zhang S3・総電荷 0・PuReMD sigma 0.10。DAT を新規生成し、`RUN-TIME=-12` を使用した。追加診断はコピーした試験用 `rmc_init.py` で XRD sigma を 0.05 から 0.001 に変更した。生成 DAT の差分もこの1行のみ。

| 試験 | 生成／試行／受理 | 棄却の内訳 | 最終基準 U（kcal/mol） |
|---|---:|---|---:|
| `standard` | 12／11／6 | 距離1、エネルギーの確率判定5 | −217351.66741625383 |
| `xrd_weight` | 12／9／2 | 距離3、エネルギーの確率判定6、データ・拘束の低確率打ち切り1 | −217350.26243365384 |

検証コード `verify_trials.py` は両ランの全24行で、候補が評価された場合の ΔU、棄却前後の基準値、受理時の候補値への更新、次の試行への引継ぎ、終了時の基準値を照合した。初期 U は両方とも −217349.83957214269 kcal/mol。16件の棄却すべてで基準値を保持し、8件の受理すべてで更新した。うち `xrd_weight` の試行6はエネルギー判定通過後に棄却され、ΔU = +0.0049001158040482551、基準は −217350.04229373048 kcal/mol のままで、試行7の比較にも同じ基準を使用した。FNC・回帰失敗・データのみの更新経路は今回の入力で発生しなかった。

### 試験記録の移管（2026-12-13）

試験結果の保存先は zaiene-hpcs2024 の `~/pubRemod/`。数値比較は `10_puremd/10_puremd_README.md`、試行ログは `11_puremd_trace/11_puremd_trace_README.md` から参照できる。モデル2の計算場所に置かれていた同名の2フォルダを移し、ログと数値を保存した。xreac 側の既存ファイルを参照するパスを移管先に合わせ、両方の照合一覧を検証した。

### 起動時に PuReMD の使用と入力を記録する（2026-12-13）

`zaiene-hpcs2024:~/pubRemod/11_puremd_trace/standard/console.log` の262行で、実際に PuReMD のエネルギーを評価した実行でも `POTENTIAL will not be used` と表示された。既存の `RunParams::potential=0` は組み込みポテンシャルを無効にし、C API 側の評価は `_PUREMD` ビルドで別に行う。この区別を出力に反映する。力場の係数や受理式は従来どおりとし、入力値は実際に初期化に渡した値を記録する。

| ファイル | 変更 |
|---|---|
| `RunParams.cpp:3342` | `PrintRunParams` の `potential == 0` で、`_PUREMD` ビルドでは `PuReMD ReaxFF POTENTIAL will be used` と表示する。従来ビルドの表示は維持する。 |
| `RMC_POT.cpp:735` | 最初の配置のエネルギー評価が成功した時点で、標準出力に `PuReMD settings: force_field=… sigma=… total_charge_e=…` を出す。係数パスは C++14 標準の `std::quoted`、浮動小数点値は17桁。出力後に従来の精度に戻す。 |

使用ライブラリは既存の直列 PuReMD C API。版別リンク `v7276c1545` は [7276c1545a029ae438f0a6bbc2f4a2147822695c](https://github.com/msu-sparta/PuReMD/commit/7276c1545a029ae438f0a6bbc2f4a2147822695c) を指し、HPC側の既存実行ファイルの `DT_NEEDED` は `libpuremd.so.1`、RPATH は `/home/hpc/pubRemod/v7276c1545/lib/.libs`。今回の出力変更に外部依存は増えていない。

Mac の `~/zaiene_dev/rmcpot/v2023.1_PuReMD/Source/` から HPC の `~/rmcpot/v2023.1_PuReMD/Source/` に上記2ファイルを同期し、第4.5節の方法で全49ファイルを照合した。今回の一覧の SHA-256 は `5e6c68cdc133f8155d6c9c3845cb4e9e2093074d3207bcc6cbbce3108c662eb6`。

```text
c937e695d585c0f14b81fc3c57204864050e1baae9555364a7cca6812e80db15  RMC_POT.cpp
324d756b31cc05fe455a6d3cc8b61db949f792ef4654f886bb11ee80be783eef  RunParams.cpp
```

記録12の時点ではソース同期まで行い、その後、下記の記録13でビルドした。ビルド・実行を行う場合は第4.6–4.7節の版指定と、承認された試験場所を使う。起動ログでは上記2つの表示と `PUREMD_TRIAL` の従来項目を照合する。

### 連携部の著者表記と設定ログ（2026-12-13）

連携実装者は **K.NAKADA (kengo.nakada@mat.shimane-u.ac.jp)**。RMC_POT 対応版の `RMC_POT.cpp`、`RunParams.cpp`、`PuReMDPotential.cpp`、`PuReMDPotential.h`、`Makefile` に、各ファイルの連携部の役割と著者表記を入れた。

`RMC_POT.cpp:734` で初期評価成功後の係数ファイル、sigma、総電荷、初期 U を専用の文字列ストリームで一度組み立てる。書式はクラシックロケールと17桁、パスは `std::quoted`。コンソールと有効な RMC ログに同じ記録を出すため、保存した `PUREMD_TRIAL` から参照する初期基準値と設定がログ内に揃う。ストリーム書式は他の出力へ波及しない。エネルギー評価のタイミング、ΔU の式、受理・棄却条件は従来どおり。

固定ライブラリは直列 PuReMD C API `v7276c1545`、完全なコミットは `7276c1545a029ae438f0a6bbc2f4a2147822695c`。公開タグ `v1.0-rc1` と固定版の関係は第4節。HPC の依存、ビルド条件、使用したコマンド、ソース・実行ファイルのハッシュは `v2023.1_PuReMD/Source/README_PuReMD.md` にも保存した。[固定コミット](https://github.com/msu-sparta/PuReMD/commit/7276c1545a029ae438f0a6bbc2f4a2147822695c)

#### 同期・ビルド結果

| 照合対象 | SHA-256 |
|---|---|
| Mac と HPC で一致したソース49ファイルの一覧 | `4cb8514e66db07c60ff7cb635715dbd351524abafbc58ffd77163feea79708cd` |
| 同期後にビルドした `rmcp_puremd_agc.exe` | `25aff4b464ff266ae14387f53d7cbe3f73a386068a9aa12e8649344997f884f5` |

HPC の `~/rmcpot/v2023.1_PuReMD/` に `Source-puremd-startup.sha256`、`make-plan-puremd-startup.log`、`build-puremd-startup.log`、`link-puremd-startup.log` を保存した。RPATH は `/home/hpc/pubRemod/v7276c1545/lib/.libs`。このパスの `libpuremd.so.1` が解決され、`setup2`、`simulate`、`cleanup`、`set_control_parameter`、`get_system_info`、`get_atom_charges` の参照を確認した。実行ファイルに `PuReMD settings:` と `PuReMD ReaxFF POTENTIAL will be used` の文字列が含まれる。記録13ではビルドとリンクまで確認し、実行は記録14に示す。他の動作試験記録は `zaiene-hpcs2024:~/pubRemod/README.md` の試験一覧を参照。

### 起動設定・初期 U と試行ログの照合（2026-12-13）

Mac で `v2023.1` との差分を見直し、ログを開く処理が初期評価より先に実行されること、初期設定と初期 U を同じ文字列として二つの出力先に送ること、試行1の `U_before` が初期 U を読むことを確認した。記録13に対して追加のC++修正は行わなかった。HPC 2024 の `~/pubRemod/12_puremd_startup/` に `RMC_POT-v2023.1-PuReMD.patch` を保管。原版の47ファイルを照合し、一時コピーへファズ0で適用した結果、今回のビルドに対応する49ファイルの SHA-256 が全て一致した。パッチの SHA-256 は `f8da3961f472c6a010ac00e4c512e2bedefd4ec6b797ae692a8c532830e670a9`。

記録13の実行ファイル（RMC_POT++ 2023.1、SHA-256 `25aff4b464ff266ae14387f53d7cbe3f73a386068a9aa12e8649344997f884f5`）と、固定版 `v7276c1545` の `libpuremd.so.1` を使用した。モデル2の初期配置からDATを新規生成し、従来の条件に `WRITE-LOG = 1` だけを追加した。Zhang S3、PuReMD sigma 0.10、総電荷 0 e、`RUN-TIME=-12` で正常終了した。生成12、試行10、受理8、距離棄却2、エネルギー棄却2。

`run/console.log` と `run/puremd_test.log` で係数パス・sigma・総電荷の行と、初期 U **−217349.83957214269 kcal/mol** の行がバイト一致。RMC ログでは直後の試行1の `U_before` も同値。全12行で ΔU、基準値の更新・保持と次の試行への引継ぎを照合した。詳細と再現手順は同フォルダの `12_puremd_startup_README.md`。

### reset2 による再利用と QEq 履歴の確認（2026-12-13）

固定した PuReMD `v7276c1545`（コミット `7276c1545a029ae438f0a6bbc2f4a2147822695c`）の `puremd.c:627–740` で、`reset2` は座標、セル、原子電荷 `q` を差し替えるが、固定原子数では `realloc=FALSE` として作業配列を維持する。`init_md.c:406–436` の `s`、`t` のゼロ初期化は再確保時のみ。既定値 `cm_init_guess_extrap1=3`、`cm_init_guess_extrap2=2` は直前までの解を参照する。両方を0にしても直前の解を使う。`charges.c:369–370,406–407` で両方を5にすると各初期推定が0になる。配列の履歴はメモリに残るが、ソルバーに渡す `s[0]` と `t[0]` にゼロを代入するため初期推定に混入しない。PuReMD の内部構造に直接アクセスしない。[固定版の reset2](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/puremd.c#L627-L740) · [QEq 初期推定](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/charges.c#L336-L415) · [制御値の解釈](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/control.c#L122-L127)

`simulate` は毎回初期化とステップ0の力・電荷評価を実行する。`init_md.c:188–191,809–821,1231–1235` でステップを0に戻し近接リストを再生成する。`forces.c:1767–1782,2158–2184` で電荷行列とQEqを計算し、既定のJacobi前処理は `cm_solver_pre_comp_refactor=1` で更新される。`nsteps=0` でMDステップは進めない。適用範囲は固定された原子数・型順・周期立方セルと、この固定版の既定QEq設定。

K.NAKADA (kengo.nakada@mat.shimane-u.ac.jp) の連携部 `PuReMDPotential.cpp` と `.h` を変更した。初回に `setup2` と制御値の設定を行い、ハンドルを `unique_ptr` に保持する。2回目以降は `reset2(..., nullptr, nullptr)` を使い係数と制御値を保持する。初期化をやり直す `Start` とデストラクターで `cleanup` が呼ばれる。RMC側の受理・棄却と基準 U の更新経路は同じ。

| 試験系 | 既定 reset2 の最大 ΔU 差 (kcal/mol) | 既定 reset2 の最大原子電荷差 (e) | ゼロ初期値 reset2 の最大 ΔU 差 / 原子電荷差 | 実装済みアダプターの最大 ΔU 差 |
|---|---:|---:|---:|---:|
| Si(OH)₄、9原子 | 1.08738×10⁻⁵ | 9.18981×10⁻⁶ | 0 / 0 | 0 |
| モデル2、1,512原子 | 0.00463181 | 0.000411593 | 0 / 0 | 0 |

同じ順序の8配置で、毎回 `setup2` する評価を基準に比較。モデル2のCのUは、既定 reset2 では直前をAからBに変えると0.00312235 kcal/mol動いた。ゼロ初期値付きの経路と実装済みアダプターではCの履歴差、Aへの戻り差とも、出力精度で0。HPC 2024で実際の RMC_POT を12生成し、11試行・6受理。距離棄却1、エネルギー棄却5すべてで基準値を保持し、受理6件で更新した。長時間の安定性と性能は未測定。2件のパッチ、ビルド、試験条件、入力、電荷とエネルギーの全測定値は `zaiene-hpcs2024:~/pubRemod/13_puremd_reset2/13_puremd_reset2_README.md` に対応づけた。

### ビルドオプションとポテンシャル選択の監査（2026-12-13）

以下は変更前の監査（記録16）。 `I32`、AGC＋AENET、実行時の評価器選択は直後の記録17を参照。

HPC 2024 の `~/rmcpot/v2023.1/Source/` と `~/rmcpot/v2023.1_PuReMD/Source/` を、記録15の49ファイルと照合して確認した。GNU Make の `make -Bn` で単独オプションと代表的な組合せ27条件を展開。G++ 8.5.0（`INT` は icpc 2021.10.0）で、入口とオプションに関係する代表ソースを `-fsyntax-only` で照合した。ATLAS と AENET は既存の依存名で最小リンクも行った。全翻訳単位のビルドや各機能のRMC実行を示す結果ではない。PuReMD対応版の既存の実行確認は記録15の `AGC=0`、モデル2の12生成。今回、RMCソースの変更・バイナリの差替え・RMC計算は行っていない。

#### Makefile オプション別

`Makefile:124–228` で追加定義を選ぶ。通常の `ifdef` は非空で有効になるため、指定例の `=0` は有効化。接尾辞を付けた実行ファイル名と、対応するオブジェクトディレクトリに分離する。`INT` と `ARCH` はコマンドラインで変数が指定されたかを判定する。

| オプション | 有効になる機能 | 今回確認した状態 |
|---|---|---|
| 無指定 | 通常の周期RMC、対応版では `_PUREMD` も常時定義 | 入口・DAT解釈・アダプターの構文通過。対応版の実行名は `rmcp_puremd.exe`。 |
| `AGC=0` | `_ADVANCED_GEOM_CONST`、共通近接 `[CONC]`、第二近接 `[SNC]`、原子価和 `[BVS]` | 構文通過。記録15の実行は `rmcp_puremd_agc.exe`。AGCなしでは自由形式の各タグは警告して無視する。 |
| `EDIFF=0` | `_READ_EDIFF`、固定形式DATで電子回折のデータセット数を読む。自由形式はビルド指定なしでも対応 | 構文通過。PuReMD の呼出しと独立。 |
| `LOC=0`・`LOC=ns` | `_LOCAL_INV` による局所不変性。ns は `_LOCAL_INV_NS` も定義し局所ヒストグラムを保存しない | 両方の構文通過。 `AGC+LOC=ns+NEI=e` も代表ソースの構文通過。 |
| `MULQ=0` | `_MUL_SCAT_VECTOR`、散乱のフィット対象にQまたはgを掛ける | 入口・計算値・実験データ処理の構文通過。 |
| `RGR=0` | `_R_SWITCH_GR_MIN_1`、`r^N[g(r)-1]` を使う。NはDATの `R-SWITCH-POWER` | 構文通過。 |
| `VIBRAMP=0` | `_VIBR_AMP`、振動振幅のヒストグラム処理 | 構文通過。 |
| `NEI=0`・`NEI=e` | `_NEI`、近接リストの出力。eでは `_NEIE` も使い距離二乗などを出す | 両方の構文通過。`NEI=0` は近接リストで未使用変数の警告。 |
| `AVM=0` | `_AV_MOVE`、原子の移動量の集計と出力 | 入口・移動処理の構文通過。 |
| `CHI=0` | `_WRITE_CHI2_DETAIL`、χ²の詳細出力 | 構文通過。連携側の `PUREMD_TRIAL` は別系統の出力。 |
| `TEST=0`・`TESTDUR=0` | `_TEST_MODE`、固定乱数シードと試験用の停止条件。TESTDURはスレッド時間出力も定義 | 両方の構文通過。併記すると `TEST` が優先され時間出力の追加定義は付かない。自由形式では `LAST-GEN`／`LAST-ACC` を使う。 |
| `ARCH=名前` | 実行ファイルとオブジェクトディレクトリの名前を区別 | ドライランで接尾辞を確認。機能マクロの追加なし。 |
| `INT=0` | コンパイラを `icpc` にする | 2024のicpc 2021.10.0で入口・PuReMDアダプターの構文通過。全体リンクは未確認。 |
| `MAC=0` | `_CODE_WARRIOR_MAC`、旧CodeWarrior用の終了処理など | Linux上の入口・終了関数の構文通過。`_GNU_LINUX` は同時に残る。macOS向け移植の確認にはならない。 |
| `I32=0` | 32ビット整数の指定を意図している | **原版からの不整合。** `-D_USE_INT64` を渡しており、`longint` は8バイト。対照で `-D_USE_INT32` を指定すると4バイトになることを `static_assert` で照合。BCF等の互換性は未確認。 |
| `OH=0` | `_OLD_HEADER`、旧形式C++ヘッダー | **2024で構文不可。** `iostream.h` がなく、原版でも同様。 |
| `AT=0` | `_ATLAS`、ATLASによる行列・ベクトル演算 | 構文通過。現行の `-L/usr/local/atlas/lib -lcblas -latlas` は2024で両ライブラリが解決せずリンク不可。 |
| `AENET=0` | `_AENET`、DATの `[AENET]` によるANN | 単独の構文通過。2024の対応版Sourceにはリンク用 `libaenet.a` と `liblbfgsb.a` がない。**AGCと同時指定すると原版・対応版とも構文エラー。** `histnew.bns` は存在せず、非AENET経路と型定義は `bvs`。 |
| `NOPER=0` | `_NO_PERIODIC`、球状の非周期試料 | 構文通過。現行PuReMD連携は初期化時に周期境界を要求して終了。`NOPER+LOC=ns` では `altern.h` が `_LOCAL_INV` を解除する。 |

#### 実行時に選ぶポテンシャル

原版では `[NBPOT]` の `NB-TYPE=LJ` が1、`TABULATED` が10。`[BPOT]` は柔軟な分子拘束 `fnc=4`、ANNは `_AENET` と `[AENET]` の組で使う。現対応版のMakefileでは、ビルドオプションにかかわらず `_PUREMD` が入り、RMC_POT.cpp の初期化で外部係数とsigmaを要求する。`RunParams::potential != 0`、`extended_fnc`、`is_ANN` は同じ初期化で拒否する。したがって、**対応版は現在PuReMD専用で、同じ実行ファイルでLJ、TABULATED、ANN、力場なしを選べない**。`_AENET` がコンパイルされていることとは別の条件。原版の既存経路は維持されている。現PuReMDアダプターの適用範囲は立方周期セル、固定された型順、swapなし、総電荷0 e。非周期を対応させるなら空間の扱いとエネルギー評価を別途検証する。

今後の設計では、機能マクロとエネルギー評価器の選択を分離する。PuReMDをリンクできる実行ファイルでも、DATで明示した場合だけPuReMDを初期化し、既存DATはLJ・表・ANN・力場なしの従来経路を通す。まず `AGC+AENET` のメンバー名と `I32` の設定を原版から引き継いだ問題として切り分ける。PuReMDを選んだときにだけ、非周期などの未対応条件を明示して停止させる。この監査では設計の候補まで記録し、実装は変更していない。

#### 確認の再現

HPC 2024で `~/rmcpot/v2023.1_PuReMD/Source/` を作業場所とし、`PUREMD_ROOT=$HOME/pubRemod/v7276c1545` と `PUREMD_LIBDIR=$PUREMD_ROOT/lib/.libs` を設定。表の引数を `make -Bn` に渡し、`RMC_POT.cpp` と対象ソースの行の `-D`、コンパイラ、出力名、リンク行を原版と比較する。構文照合では展開されたコンパイル行の `-c -o <obj>` を `-fsyntax-only` に置き換える。

```bash
export PUREMD_ROOT="$HOME/pubRemod/v7276c1545"
export PUREMD_LIBDIR="$PUREMD_ROOT/lib/.libs"
make -Bn AGC=0 AENET=0
g++ -std=c++14 -D_GNU_LINUX -D_PUREMD -D_ADVANCED_GEOM_CONST -D_AENET \
    -fsyntax-only RMC_POT.cpp
printf '%s\n' '#include "altern.h"' 'static_assert(sizeof(longint)==8,"not 8");' |
    g++ -std=c++14 -D_GNU_LINUX -D_USE_INT64 -I. -x c++ -fsyntax-only -
printf 'int main(){return 0;}\n' |
    g++ -x c++ - -o /dev/null -L/usr/local/atlas/lib -lcblas -latlas
```

別ツリーの `v2023.1_xreac_server` は `_XREAC_WORKER` 用、`v2023.1_fugaku` は別の移植。CLion の `rmcpot_puremd_index` は `_GNU_LINUX`、`_PUREMD`、`_ADVANCED_GEOM_CONST` 固定の解析用ターゲットで、Linuxの実行ファイルと各オプションは上記Makefileの担当。

### DATでのPuReMD選択とビルドの分離（記録17、2026-12-13）

以下は記録17当時の環境変数入力と Makefile の記録。現在のリリースを復元する場合は第4節冒頭と第4.8節を使う。

Macの `/Users/nakada/zaiene_dev/rmcpot/v2023.1_PuReMD/Source/` を開発元とし、変更5ファイルをHPC 2024の `/home/hpc/rmcpot/v2023.1_PuReMD/Source/` へ同期した。連携実装者は **K.NAKADA (kengo.nakada@mat.shimane-u.ac.jp)**。原版 `v2023.1/Source/` のソースは原版のハッシュ一覧と一致した。

| 区分 | 設定と役割 |
|---|---|
| 新設・ビルド | `PUREMD=1`（省略時の設定）は `_PUREMD` を定義し、PuReMDのアダプターと版固定の `libpuremd.so.1` をリンクする。 `PUREMD=0` はアダプター、PuReMDヘッダーとライブラリへの参照を外し、出力名を `rmcp_standard…` とする。 |
| 新設・DAT | 自由形式DATの既存 `[GENERAL]` に `USE-PUREMD = 1` を設定するとPuReMDを選ぶ。キー省略・値0・固定形式は従来どおり、DATに応じて力場なし、LJ、表、結合ポテンシャル、またはANN。PuReMDに必要な環境変数は選択したときに読む。 |
| 新設・入力検査 | 値は0と1を受理する。 `PUREMD=0` のバイナリに値1を入力するとエラー。値1と有効な `[NBPOT]`、`[BPOT]`、`[AENET]` の併用もエラー。 `NOPER` などPuReMDの適用範囲外は値1での初期化時に報告する。 |
| 既存・AGCとAENET | `AGC=0` はCONC・SNC・BVS、`AENET=0` はANN対応を組み込む。AGC＋AENET同時有効時のビルドを妨げていたBVSポインターのメンバー名を `histnew.bvs` に修正。原版では `_AENET` ビルドが `[AENET]` を要求する。ReaxFF計算には `AENET` を指定しない。下の併用構成の記録はビルドとリンクの確認。 |
| 既存・I32 | `I32=0` が正しく `_USE_INT32` を定義するよう修正。RMC_POTの `longint` が通常8バイト、I32で4バイトになることを確認した。PuReMDのC APIに渡す整数は従来の固定幅。旧 `_i32` 名で実際は8バイトだったビルドとのバイナリ出力の互換性は未確認。 |
| 既存・その他のオプション | `EDIFF`、`LOC`、`MULQ`、`RGR`、`VIBRAMP`、`NEI`、`AVM`、`CHI`、`TEST`、`TESTDUR`、`ARCH`、`INT`、`MAC`、`OH`、`AT`、`NOPER` の定義と役割は直前の監査表を参照。従来の `ifdef` で判定するオプションは `=0` でも有効になる。新設の `PUREMD` では整数の0と1で明示的に無効・有効を分ける。 |

`global.cpp:88` と `classes1.h:1083` で選択を定義し、`RunParams.cpp:36,4925,5439,7628` で既定、競合、読込み、自由形式への再出力を扱う。 `RMC_POT.cpp:581,705,2237,2402,2546,3172,3758` は、ビルド対応の確認と、選択時の設定読込み・初期評価・試行ログ・候補U・ΔU判定・基準Uの更新・終了を扱う。距離カットオフ後に試行を評価し、最終受理でのみ基準Uを更新する。ΔUの式と `reset2` におけるQEq初期値は第3節と記録15を参照。AGC＋AENETの修正は `RMC_POT.cpp:1062`、I32の修正は `Makefile:209`。従来のPuReMD試験で使ったDATを新しいバイナリ向けに作り直す場合、4.8節の `rmc_init.py` で明示選択する。

#### 採用するビルド構成

原版 v2023.1 の `RunParams.cpp:4795–4803` は、`_AENET` ビルドに `[AENET]` と `[NBPOT]` または `[BPOT]` を渡したとき、ANN を選び、古典ポテンシャルの設定を外す。LJ と TABULATED はいずれも `[NBPOT]` の選択肢（6540–6541 行）。`[AENET]` が空なら `ReadFreeAenet()` が停止する（7343–7351 行）。PuReMD 対応版もこの ANN 読込みを継承し、`USE-PUREMD=1` と `[AENET]` の併記を拒否する（対応版 `RunParams.cpp:4924–4933,7368–7375`）。

| 計算 | ビルドと DAT の選択 |
|---|---|
| ReaxFF / PuReMD | `PUREMD=1 AGC=0` で `AENET` を指定しない。自由形式 DAT の `[GENERAL]` に `USE-PUREMD = 1`。 |
| 標準 LJ・TABULATED・結合ポテンシャル | 専用の標準ビルドは `PUREMD=0` で `AENET` を指定しない。上記 PuReMD ビルドでも `USE-PUREMD` を省略するか 0 にすれば DAT に従い従来のポテンシャルを選べる。 |
| AENET | 別の ANN 用実行ファイルを使う。対応版ツリーでビルドする場合は `PUREMD=0 AENET=0`。自由形式 DAT の `[AENET]` にモデルを指定する。幾何拘束が必要なときは `AGC=0` を加える。 |

`AGC=0` は今回使う SNC/Qn などの高度な幾何拘束を有効にする。RMC_POT の Makefile は `ifdef` を使うため `AENET=0` も ANN を有効にする。ReaxFF は周期立方セルを使うので `NOPER` を指定せず、`I32` は指定せず既定の8バイト整数を使う。

HPC 2024 の `/home/hpc/rmcpot/v2023.1_PuReMD/Source/` で、4.6節のライブラリ環境を使う。記録17でビルド済みの `rmcp_puremd_agc_datselect.exe` に対応する構成は次のとおり。

```bash
cd "$HOME/rmcpot/v2023.1_PuReMD/Source"
export PUREMD_ROOT="$HOME/pubRemod/v7276c1545"
export PUREMD_LIBDIR="$PUREMD_ROOT/lib/.libs"
env -u AENET -u NOPER -u I32 -u LOC make -j2 PUREMD=1 AGC=0 ARCH=_datselect
```

#### HPC 2024でのビルド・リンクの記録（記録17）

以下の3構成は当時の検証を再現するための記録。AENET と PuReMD を組み込んだ構成は AGC・AENET・I32 のコンパイルとリンクの確認に使った。実計算には上の採用構成を使う。

作業場所は `/home/hpc/rmcpot/v2023.1_PuReMD/Source/`。AlmaLinux 8.7 x86_64、G++ 8.5.0、GNU Make 4.2.1、C++14。PuReMDは4.6節の版別リンク `v7276c1545`（タグなし）を使用した。公開タグ `v1.0-rc1` とReleases 0件を2026-12-13に再確認し、連携に必要なC APIをそろえた同一コミットの既存ライブラリを再利用した。[公開タグ](https://github.com/msu-sparta/PuReMD/tags) · [Releases](https://github.com/msu-sparta/PuReMD/releases) · [採用コミット](https://github.com/msu-sparta/PuReMD/commit/7276c1545a029ae438f0a6bbc2f4a2147822695c)

```bash
set -euo pipefail
cd "$HOME/rmcpot/v2023.1_PuReMD/Source"
sha256sum -c --quiet ../build-datselect/source.sha256

export PUREMD_ROOT="$HOME/pubRemod/v7276c1545"
export PUREMD_LIBDIR="$PUREMD_ROOT/lib/.libs"
export MKLROOT=/opt/intel/oneapi/mkl/2023.2.0
iflib=/opt/intel/oneapi/compiler/2023.2.1/linux/compiler/lib/intel64_lin
export LD_LIBRARY_PATH="$MKLROOT/lib/intel64:$iflib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
ann="$HOME/aenet/build_aenet/build/lib"
annlink="$ann/libaenet.a $ann/liblbfgsb.a -L$iflib -Wl,-rpath,$iflib -lifcore -lifport -limf -lsvml -lintlc"

make check-puremd PUREMD=1
make -j2 PUREMD=1 AGC=0 ARCH=_datselect
env -u PUREMD_ROOT -u PUREMD_LIBDIR make -j2 PUREMD=0 AGC=0 ARCH=_datselect
make -j2 PUREMD=1 AGC=0 AENET=0 I32=0 ARCH=_datselect "LIB_AENET=$annlink"

for exe in rmcp_puremd_agc_datselect.exe rmcp_standard_agc_datselect.exe \
    rmcp_puremd_ann_agc_i32_datselect.exe
do
    readelf -d "$exe" | grep -E 'NEEDED|RPATH'
    report=$(LC_ALL=C ldd -r "./$exe" 2>&1)
    printf '%s\n' "$report"
    if printf '%s\n' "$report" | grep -Eq 'not found|undefined symbol'; then
        exit 1
    fi
    sha256sum "$exe"
done
```

同名のオブジェクトや実行ファイルを別の `LIB_AENET` で作った場合は、上のビルド行に `-B` を付けるか、新しい `ARCH` 接尾辞を指定する。原版同梱のGNU版 `libaenet.a` は `_gfortran_os_error_at` を必要とし、HPC 2024の既定libgfortranではリンクできなかった。確認に使ったAENETはHPCに既にある ifx 2023.2.1 ビルド（ソース `8f35990f5e3dd6cb296b953448cb11694d0cff3d`）。最終バイナリではRMCから呼ぶAENETのC APIとIntel Fortranランタイムを照合した。PuReMDの `LAPACKE_dgels` は固定ライブラリのMKL ILP64に解決し、最終バイナリでLP64のMKLが読み込まれていないことを確認した。

#### 結果と差分の保存場所

| HPC上の生成物・照合対象 | SHA-256 |
|---|---|
| `rmcp_puremd_agc_datselect.exe` | `f6e5964f70bef5be1f7287b05d0783f74ab45dd7ca1eba5f762c4ef294d7b8bb` |
| `rmcp_standard_agc_datselect.exe` | `c7a7a947740a2810bb700ad15da97025672de0791ddc566bdc47202db47cb752` |
| `rmcp_puremd_ann_agc_i32_datselect.exe` | `081d229b326650322a1bb46f026f04c3e6fb454f1c2c850e1f1d18950c5e0742` |
| Mac・HPCで一致した49ソースの `source.sha256` | `4c446f8e21287753ee8228cc7dbd6f8c9d7de4b3aaaf07cd2254f20104ae583d` |
| 今回の追加パッチ `RMC_POT-PuReMD-datselect.patch` | `20d2115cd65dfe05d64a3657f5cf5f49fbbccc597395e226f9a1f35ce050d960` |
| PuReMD固定版 `libpuremd.so` | `10220320c66e0533bea63263460df099342aab890fd85d3233d08144265e062b` |
| AENETの `libaenet.a` | `04763ea5cfb50e41365274cb53269f28d309e35d5754db80124c9fb7e8a029c2` |
| AENETの `liblbfgsb.a` | `114df760eceb76b74006af6efb76d0acc058cda910fd473c40854ea8b3f86e28` |

HPCの `/home/hpc/rmcpot/v2023.1_PuReMD/build-datselect/` の `build-datselect_README.md` にビルド証跡の見方を記した。同じ場所にコンパイル行、RPATH、`ldd -r`、4/8バイトの `static_assert`、パッチの再適用結果を保存した。PuReMDありの2本は固定パスに解決し、標準構成はPuReMDへの依存を持たない。原版の複製に下記の順でパッチを `patch --batch --forward --fuzz=0 -p1 -i <絶対パス>` で適用すると、49ソースが今回の一覧と一致する。

1. `~/pubRemod/12_puremd_startup/RMC_POT-v2023.1-PuReMD.patch`（`f8da3961f472c6a010ac00e4c512e2bedefd4ec6b797ae692a8c532830e670a9`）
2. `~/pubRemod/13_puremd_reset2/RMC_POT-PuReMD-reset2.patch`（`34a00544eb2631662e6c75e38a9bb442b60aa322f1bd9c4f20939c1f41cdf217`）
3. `~/rmcpot/v2023.1_PuReMD/build-datselect/RMC_POT-PuReMD-datselect.patch`

記録17は新しい3構成のコンパイル・動的リンク、およびDAT経路のソース確認まで。実データのRMC計算、ANNでのポテンシャル評価、全オプション組合せの実行は未確認。先行計算の結果は記録15までを参照。

## 6. 根拠

- [PuReMD 公開資料とビルド手順](https://github.com/msu-sparta/PuReMD)。上流の [configure.ac](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/configure.ac#L34-L40) と [Makefile.am](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/Makefile.am#L13-L87)。
- [src/shared_mem](https://github.com/msu-sparta/PuReMD/tree/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem) 内の [puremd.h](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/puremd.h#L28-L73)、[puremd.c](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/puremd.c#L239-L323) 239–323、358–438、521–548、627–740、844–923、975–995 行。設定は `control.c` 57–115、301–385 行、型は `ffield.c`、QEq の履歴と電荷制約は `charges.c` 336–415、1162–1196、1270–1333 行。上流コードを再配布する場合は対象版と RMC_POT の各配布条件を確認する。
- H. M. Aktulga, S. A. Pandit, A. C. T. van Duin, A. Y. Grama, [Reactive Molecular Dynamics: Numerical Methods and Algorithmic Techniques](https://doi.org/10.1137/100808599), *SIAM J. Sci. Comput.* 34, C1–C23 (2012)。直列版の数値計算。[並列版の解説](https://doi.org/10.1016/j.parco.2011.08.005) および [共有メモリでの電荷ソルバー](https://doi.org/10.1137/18M1224684)。
- A. C. T. van Duin et al., [ReaxFF: A Reactive Force Field for Hydrocarbons](https://doi.org/10.1021/jp004368u), *J. Phys. Chem. A* 105, 9396–9409 (2001), 式 (1)–(5)、特に (2) と (3a–f)。電荷平衡は A. K. Rappé, W. A. Goddard III, [Charge Equilibration for Molecular Dynamics Simulations](https://doi.org/10.1021/j100161a070), *J. Phys. Chem.* 95, 3358–3363 (1991)。
- Y. Zhang, X. Liu, A. C. T. van Duin, X. Lu, E. J. Meijer, [Development and validation of a general-purpose ReaxFF reactive force field for earth material modeling](https://doi.org/10.1063/5.0194486), *J. Chem. Phys.* 160, 094103 (2024)。II.A 式 (1)、II.D、III.A.1、III.B.1、表 I、[補足 S3](https://www.dare.uva.nl/id/b8ce9ab0-3c2e-4060-a228-819521e99518)。論文の MD は LAMMPS reax/c。今回の PuReMD と RMC_POT の接続や対象組成への精度を同論文が検証したわけではない。
- O. Gereben, L. Pusztai, [RMC_POT](https://doi.org/10.1002/jcc.23058), *J. Comput. Chem.* 33, 2285–2291 (2012)、[公式マニュアル](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf) I.Q、II.C、II.I。N. Metropolis et al., [Equation of State Calculations by Fast Computing Machines](https://doi.org/10.1063/1.1699114), *J. Chem. Phys.* 21, 1087–1092 (1953)。外部 U の接続位置と σ の規約は今回の対応版の実装による。

**著者**

K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
