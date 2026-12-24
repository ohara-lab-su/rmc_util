# rmc_util と xreac による RMC_POT の ReaxFF 試行評価

[![en](https://img.shields.io/badge/lang-en-red.svg)](./README_xreac.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](./README_xreac.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/xreac.html)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.ja.html)

[README](README.ja.md) · [CHANGELOG](CHANGELOG.ja.md#v021)

<!-- xreac-body -->

## 開発の目的と採用判断

`rmc_util` 0.2.1 では、RMC の試行ごとに、結合相手と部分電荷が変わり得る原子配置を ReaxFF で評価できるようにしました。`rmc_util` に全系エネルギーの評価器と常駐 worker を作り、その評価結果を試行の受理判定に使うために RMC_POT++ v2023.1 の C++ ソースを変更しました。この変更を組み込んだ実行ファイルを **RMC_POT の rmc_util 対応版** と呼びます。単一配置の評価と試行中の評価に同じ Python クラスを使います。worker は一度だけ起動し、係数とセルを配置間で再利用します。

### 力場、係数、実装を決めた根拠

1. **力場。** 非晶質アルミノシリケート前駆体で結合相手が既知とは限りません。ReaxFF [3, 11] は距離から連続的な結合次数を作り、配位環境を補正し、電荷を再分配します。同じ原子間距離でも周囲で寄与が変わるため、固定の二体距離表には還元できません。Lolli ら [12] の図11は出発骨格による X 線 PDF の差、Dupuis ら [13] は含水前駆体の縮合、Dongol ら [14] はガラスと水界面、Chen ら [15] は低 Si/Al の含水ゲルを扱いました。これらは力場を検討する根拠です。異なる組成の配位や Qⁿ 分率を拘束値に移す根拠にはなりません。
2. **係数。** Zhang ら [4] の S3 は必要な元素と Na・K を同じ係数セットで扱えます。図4は縮合エネルギーと学習用 DFT の比較、表 I は結晶格子、図8・10は含水系の構造と第一原理 MD の比較です。高 Si/Al・無水モデルへの適用は仮説です。原著は LAMMPS reax/c を使用しました。[SCM の収載名](https://www.scm.com/doc/ReaxFF/Included_Forcefields.html) `HOAlSiNaK.ff` と S3 の全係数一致は未確認です。
3. **実装。** 同じ係数で電荷と全系差分を検査しやすいことを優先しました。次表の比較で xreac を採用しました。対象組成での実績数や速度を根拠にした順位付けはできません。

| Engine | 判断材料と採否 |
| --- | --- |
| **xreac 0.10.0 [8]** | Python から係数を読み、周期像を区別し、上限を係数から取り、総電荷拘束付きの直接解と部分電荷を取得できる。下限は 0 Å。密行列の記憶量は O(N²)、直接解は一般に O(N³)。試行ごとの全系再計算が課題。 |
| **JAX-MD [9]** | [0.2.29](https://pypi.org/project/jax-md/0.2.29/) の `reaxff_energy.py` では `max_solver_iter=-1` の直接解も可能。既定の CG に渡す拡大行列は不定で、[CG の正定値条件](https://docs.jax.dev/en/latest/_autosummary/jax.scipy.sparse.linalg.cg.html) を満たさず、呼出し側で残差の確認が必要。調査経路の 0–10 Å と最小像を照合する必要がある。JIT・加速器と独立照合の候補。 |
| **PuReMD [10]** | 独立ネイティブ・並列実装。Python と直結するにはビルドと呼出し境界の整備が必要。将来の比較候補。 |
| **AMS ReaxFF** | [PLAMS の常駐 API](https://www.scm.com/doc.2026/plams/interfaces/amsworker.html) から呼べる。利用許諾と収載係数の照合が必要。 |

初期調査で参照した xreac 0.8.0 は [GDPy の使用例](https://gdpx.readthedocs.io/en/latest/potentials/reax.html) の版です。実装は [8] に固定しました。JAX-MD の直接解との比較は計画段階です。Kang ら [16] 第2.6.3節は fullrmc と LAMMPS を用いた別系の HRMC の先例です。本実装の二段階判定は第5節で説明する独自の接続です。

### CFG ファイルの評価と試行中の座標評価

| 関連する実装 | 役割 |
| --- | --- |
| `rmc_util` の既存の CFG 読み込み | `ReaxffPotential.evaluate_cfg()` でファイルを評価するときに使う。`util/cfg2poscar.py::read_atomic_cfg_structure` は原子系 CFG v3 の半格子を2倍し、縮約座標 ξ を分率 (ξ+1)/2 に変換。型別個数でラベルを展開する。 |
| `vasp_util` 0.0.10 → 0.1.0 (`700e2c3`) | 周期幾何と `VaspPoscar` の Direct／Cartesian・倍率処理を確認。単独 VASP 後処理から CFG 自動生成と RMC 依存を外した。 |
| `rmc_dft` 0.8.0 (`26a3ea3`) | `util/poscar2cfg.py` が分率座標から CFG を作り、逆方向は `rmc_util` の変換を呼ぶ。連成時の順序、共通番号と再開は連成側で扱う。 |
| `rmc_util` 0.2.0 → 0.2.1 | 試行中は C++ が `config.positions` から全原子の直交座標を作り、常駐 worker が `ReaxffPotential.evaluate()` に渡す。試行ごとに CFG を読み直す処理はない。 |

`vasp_util` と `rmc_dft` の見直しは、VASP と構造を受け渡す場合の座標変換に関するものです。どちらも worker の実行には不要です。X 線の原子対重みは散乱計算に使い、QEq の部分電荷や受理の重みとは独立に扱います。

**Python での単一配置評価と RMC の試行評価**　`ReaxffPotential` は単独で全系エネルギーと部分電荷を返します。RMC の試行評価では、Linux 版 RMC_POT++ v2023.1 を基にした対応版が配置を送り、worker が全系エネルギーを返します。標準版にはこの呼出し口がありません。第2節に導入とビルド、第3節に計算式、第4節に通信、第5節に C++ の全変更箇所と判定式、第6節に確認結果をまとめます。

0.2.1 の wheel とソース配布物（sdist）に、Python 評価器、常駐 worker、単体試験例、日英の解説と変更履歴、RMC_POT の rmc_util 対応版を作る差分と照合用 SHA-256 を収録しています。RMC_POT の配布原版、実行ファイル、論文 PDF、係数ファイルは別途用意します。第2節にファイルの探し方と復元手順を示します。

## 1. 再現する対象と版

`scripts/rmc.py` は `run_rmc_init()` で入力を準備し、`run_rmc()` を通じて RMC_POT を起動します。距離検査に通った試行で C++ が worker を呼びます。C++ の行番号は対応版の `v2023.1_xreac_server/Source` に対応します。配置を決める責任は C++、エネルギーを求める責任は Python にあります。

| File | 実装内容 |
| --- | --- |
| `src/rmc_util/potential_reaxff.py` | 新設。`ReaxffPotential` と `_ReaxffEnergyModel` で係数読込、周期系の電荷・エネルギー評価、無効な結合次数項の除外を行う。 |
| `src/rmc_util/runners/reaxff_worker.py` | 新設。初期化を一度だけ行い、全座標ごとに全系エネルギーを返す。 |
| `example/test_reaxff_worker.py` | 新設。インストール済みモジュールを直接呼ぶ経路と子プロセスの経路を比較する。 |
| 作業用 `config.yml` と `rmc_init.py` | 実行ファイルを選び、自由形式の新規 DAT を作る。配布元の既定や DAT の文法に変更なし。 |
| `Makefile`、`XreacWorker.h/.cpp`、`RMC_POT.cpp` | 別ビルド、双方向通信、ポテンシャル判定と最終受理時の基準更新。標準ソースを別に保持する。 |

**入力の出典。** Zhang ら [4] の II.A 式 (1) は全エネルギーの分解、補足 S3 は係数原本です。II.D は原著の MD 実装、III.A.1 は電荷の比較、III.B.1・表 I は結晶の検証です。原著の EEM とこの QEq の一致、非晶質の散乱や細孔の再現性は個別に検証が必要です。係数は補足 ZIP の `Supplemental_material.docx` の S3 からヘッダ、コメントと数値を順に保存し、折返しや表組みをレコードに戻します。S3 の照合情報を以下に示します。再抽出時は改行や空白によるハッシュの差と数値差を区別します。

```text
S3: 39 general / 7 types (H O Al Si Na K X) / 20 bond / 14 off-diagonal
    43 angle / 9 torsion / 1 hydrogen bond
SHA-256 ZIP     bfb6416b677dcae3c5c46c93e8920f4124f30673d9570416c838c392d24f4cb7
SHA-256 ffield  9415a95bbd11113ca7e80cec89ca95c1ef9a39ab3108dea215c10dfe6c9a739e
```

## 2. 構築と入力の準備

使用環境は Python 3.11.13、NumPy 2.4.6、autograd 1.9.1、公式 xreac 0.10.0 [8]。`rmc_util` の通常配布は Python 3.10 以上です。xreac は任意依存で、内部 API を使うため版を厳密に照合します。`RMC_UTIL_SRC` に `rmc_util` 0.2.1 のソース、`XREAC_SRC` に [8] のソース、`FFIELD` に係数ファイルの絶対パスを設定します。以下の単体試験は RMC_POT を起動しません。

```sh
python -m pip install numpy==2.4.6 autograd==1.9.1 "$XREAC_SRC" "$RMC_UTIL_SRC"
python -c 'from importlib.metadata import version; print(version("rmc-util"), version("xreac"))'
python "$RMC_UTIL_SRC/example/test_reaxff_worker.py" "$FFIELD"
```

### 配布物から試験例と復元用ファイルを探す

通常の wheel をインストールした環境では、次のコマンドで配布記録から `share/rmc_util` の絶対パスを取得できます。ソースツリーや展開済みの sdist から読む場合は、代わりに `RMC_FILES="$RMC_UTIL_SRC"` を設定します。

```sh
RMC_FILES=$(python - <<'PY'
from importlib.metadata import distribution
dist = distribution("rmc-util")
entry = next(f for f in dist.files if f.as_posix().endswith("share/rmc_util/README_xreac.md"))
print(dist.locate_file(entry).resolve().parent)
PY
)
```

`$RMC_FILES/README_xreac.ja.md` がこの手順書です。インストール済みの評価器と常駐 worker の比較には、前節のソースツリーの試験例と同じ内容の `python "$RMC_FILES/example/test_reaxff_worker.py" "$FFIELD"` を使えます。係数は外部から指定します。`rmc_util install` が計算ディレクトリに配置するのは従来の雛形10件です。

### Python と配布設定を照合する

0.2.1 のソース配布物には評価器、worker、試験例と `pyproject.toml` の実ファイルがあります。展開済みのルートで次を実行し、4件すべての一致を確認します。

```sh
sha256sum -c reproduction/xreac/rmc_util.sha256
```

旧版から復元する場合の基点は `rmc_util` v0.2.0（`a55fc26298e4d10f17bd2c118066d63b30f25f80`）です。空の作業場所に旧版を複製し、上記一覧の同じ相対パスに新規3ファイルと更新版 TOML を置きます。文書と配布資材には同じ 0.2.1 の README・CHANGELOG 各言語版、README_xreac 各言語版、`docs/`、`reproduction/xreac/` を使います。wheel から復元する場合、評価器と worker はインストール先の `rmc_util/` と `rmc_util/runners/` にあり、復元先では `src/` の下に置きます。残りは `$RMC_FILES` にあります。別版のファイルが混ざった場合はハッシュを更新せず作業を中断します。

### RMC_POT の rmc_util 対応版を復元する

原版 [1] の Linux 用 `Source_RMC_POT_lin_2023.1.tar.gz` の絶対パスを `ARCHIVE` に、既存の Git 作業ツリー外で新しく作るディレクトリの絶対パスを `CPP_COPY` に指定します。以下は Linux での手順です。元の開発時の基点は `8d5197517e21b69a97dc80acb456986ee19e2dac` です。復元には配布原版と同梱の差分だけを使います。

```sh
(
    set -eu
    REC="$RMC_FILES/reproduction/xreac"
    mkdir "$CPP_COPY"
    cd "$CPP_COPY"
    printf '%s  %s\n' ca52a58c8c7de11dc8a95c4000b19363990706ee999d5220b95398deb055fa30 "$ARCHIVE" | sha256sum -c -
    mkdir v2023.1_xreac_server
    tar -xzf "$ARCHIVE" -C v2023.1_xreac_server
    sha256sum -c "$REC/original.sha256"
    git apply --check --unidiff-zero "$REC/rmc_pot-2023.1.patch"
    git apply --unidiff-zero "$REC/rmc_pot-2023.1.patch"
    sha256sum -c "$REC/compatible.sha256"
)
```

差分は原版の周辺行を省いた形式です。`--unidiff-zero` で適用する前にアーカイブ全体と変更対象2件を照合し、適用後に新規2件を含む4件を照合します。展開先が既にある場合や照合が失敗した場合は先に進みません。第5節に各変更の位置と理由を記載しています。

**ビルド**　照合成功後、`RMC_POT_SRC="$CPP_COPY/v2023.1_xreac_server/Source"` と設定します。手元に対応版のソースがある場合は `compatible.sha256` をその親ツリーで確認し、対応する `Source` の絶対パスを使えます。次のコマンドは空の計算ディレクトリで実行します。

```sh
make -C "$RMC_POT_SRC" AGC=0
rmc_util install
```

`make AGC=0` は `Linuxobj_xreac/` を使い、`rmcp_xreac_agc.exe` を生成します。`rmc_util install` は作業用スクリプトを配置します。既存の編集済みスクリプトは自動移行しません。作業先に `<cfg_name>.cfg` と対応する実験ファイルを用意し、同じ基底名の BCF、grid、履歴等を残さないでください。新規 DAT を作っても RMC_POT は CFG より先にバイナリを探します。

`config.yml` の既存の項目を次のように設定します。ここでの二元素は列順の例です。実試料では CFG の型ブロック、組成、密度、実験の散乱重み列を揃えます。型ラベルは係数ファイルの行番号に従って並べ替えません。

```yaml
rmc_bin: /absolute/path/to/Source/rmcp_xreac_agc.exe
cfg_name: sample
element_info: [Si, O]
rmc_exp_filename: sample.xsq
auto_write: true
```

作業用 `rmc_init.py` の `run_rmc_init` で新規入力の該当箇所を次の順に設定します。以下は X 線データ1件での抜粋です。`rho` は原子数/セル体積 [Å⁻³]、`cutoffs` は型の上三角順 (11,12,22)、`moves` は型ごとの最大変位 [Å]、`dr` はヒストグラムの刻み [Å]、`n_used` は最終使用点、`sigma_data` はデータの重みです。各変数は試料に合わせて定義します。

```python
rmc_dat.init(use_free_format=True, prefer_existing=False)
rmc_dat.set_element_info(config.element_info)
rmc_dat.set_density(rho)
rmc_dat.set_cutoffs(cutoffs)
rmc_dat.set_maximum_moves(moves)
rmc_dat.set_num_atoms_per_move(1)
rmc_dat.set_r_spacing(dr)
rmc_dat.set_data_flags([0, 0, 1, 0])
rmc_dat.set_exp_filename(config.rmc_exp_filename)
rmc_dat.set_exp_range(1, n_used)
rmc_dat.set_sigma_factor(sigma_data)
rmc_dat.set_time_and_save(15, 1)
rmc_dat.set_num_config_to_collect(0)
rmc_dat.set_print_interval(1)
rmc_dat.write()
```

ここで自由形式を選ぶ理由は `CHEMICAL-SYMBOLS` を渡すためです。`prefer_existing=False` は既存 DAT を退避して初期化します。配布例で後続の設定が上書きしないようにし、周期境界、原子移動、交換なしで使います。拡張 FNC、内蔵ポテンシャルと ANN を無効にします。ReaxFF 用 DAT キー、TOP、距離表は不要です。配位・角度・SNC はReaxFF とは独立した拘束条件なので、選択と重みを記録します。

`RMC_XREAC_FFIELD` が未設定なら接続は無効、空文字ならエラーです。指定時には正で二乗も有限かつ正の `RMC_XREAC_SIGMA` が必須です。下の 0.1 は重みの説明例です。`RMC_XREAC_TOTAL_CHARGE` はセル総電荷 [e] で既定は 0、`RMC_XREAC_PYTHON` は実行ファイル単体で既定は `python3` です。シェルから同じ環境を引き継げば、専用ランチャーや別端末でのサーバー起動は不要です。

```sh
export RMC_XREAC_FFIELD="${FFIELD:?set an absolute parameter path}"
export RMC_XREAC_PYTHON="$(python -c 'import sys; print(sys.executable)')"
export RMC_XREAC_TOTAL_CHARGE=0
export RMC_XREAC_SIGMA=0.1
python rmc.py
```

`scripts/rmc.py` は `Config`、`RmcPotLog`、`RmcPotDat` を作り、同じ DAT オブジェクトを初期化と `run_rmc` に渡します。`RmcPot.run` は `[rmc_bin, cfg_name, "y"]` で起動します。終了を時間で指定する場合は `set_time_and_save(15, 1)` が15分、保存間隔1分です。`RunParams.cpp:5265–5278` では負の RUN-TIME を絶対値回の生成指定に読み替えます。回数指定の本来のキーは正の LAST-GEN です。`RMC_POT.cpp:3466` 付近の受理時の時間更新や同期評価により、壁時計で厳密な打切りにはなりません。`auto_converge=False` は Python の外側の反復を止めます。`run_rmc.py:117–175` はこの場合も履歴先頭の `loop=0` で収束表示を出します。完了状態と最終回数は実行ファイルの末尾と HST 末尾で確認します。

## 3. rmc_util のエネルギー評価

`ReaxffPotential(path)` は `ForceField.from_file` と `validate_model` を一度実行します。以下は同一構造を二経路で照合するための呼出しです。`types` は型ごとの記号、`symbols` は座標行ごとの記号です。

```python
from rmc_util.potential_reaxff import ReaxffPotential

potential = ReaxffPotential(ffield)
u_cfg, q_cfg = potential.evaluate_cfg(cfg_path, types, total_charge=charge)
u, q = potential.evaluate(symbols, positions, cell, total_charge=charge)
```

`evaluate_cfg` は1サイト・オイラー角なしの原子系 CFG v3 を読み、`evaluate` に実セルと直交座標を渡します。`evaluate` は `validate_input` と型の検証後、`replicated_neighbors` で周期像を含む有向リストを毎回構築し、`_ReaxffEnergyModel.components(x)` を固定電荷なしで呼びます。公式 `Calculator.evaluate` の力を求める逆微分を通しません。実装を固定するのは [8] の `forcefield.py`、`neighbors.py`、`energy.py`、`calculator.py` です。力、応力、MD の時間積分は提供しません。

### 電荷平衡

[5–7] の電気陰性度均等化・電荷平衡の枠組みで、電気陰性度 χ と硬さを用いる二次形式 ½qᵀHq + χᵀq を総電荷 1ᵀq = Q の下で停留させます。以下は [8] の数値規約です。セルの行列を A、整数周期像を S とし、距離 r = ‖xⱼ − xᵢ + SA‖ [Å]。同一原子のゼロ像は除きます。γ は遮蔽係数、η はファイルの硬さの2倍、λ は未定乗数です。`g` は一般係数の0始まり配列で、S3 のテーパーは `g[11]=0` から `R=g[12]=10` Å です。

```text
T(r) = 1 − 35u⁴ + 84u⁵ − 70u⁶ + 20u⁷   (u=r/R < 1),    T(r≥R) = 0
w_ijS = T(r_ijS) / [r_ijS³ + (γ_i γ_j)^(−3/2)]^(1/3)
H_ij  = δ_ij η_i + 14.4 Σ_S w_ijS
[ H  1 ] [ q ]   [ −χ ]
[ 1ᵀ 0 ] [ λ ] = [  Q ]
U_Coul = (332.06371 / 2) Σ_ijS q_i q_j w_ijS
U_QEq  = 23.02 Σ_i (χ_i q_i + η_i q_i² / 2)
```

電荷行列の係数 14.4 と、エネルギー集計の 332.06371、23.02 はそれぞれ実装値を維持します。有向和は往復を含むため Coulomb 項を半分にします。各配置で `numpy.linalg.solve` を使い、前の電荷を固定・流用しません。特異行列、非有限の電荷・全エネルギー、|Σq−Q| > 10⁻⁸ e は失敗です。総電荷だけでは各方程式の残差を保証できません。別実装との検証時は ‖Hq+χ+λ1‖∞ と最大電荷差も記録します。現 worker はこれらを返しません。

### 結合次数とエネルギー

van Duin ら [3] の式 (1) は項分解、(2) は未補正の結合次数、(3a–f) は補正、(4) は配位の過不足、(5) は結合エネルギーです。以下は `potential_reaxff.py:23–105` と [8] `energy.py:105–165` の対応です。r ≤ min(5 Å, R) の辺で σ、π、ππ ごとに原子半径 `r_s, r_pi, r_pi_pi` が両端で正の場合だけ添字を抽出し、ペア半径 `r_s, r_p, r_pp` を rₖ として式を評価します。他は bₖ=0。指数を先に全要素で計算すると、後で捨てる項にも overflow が起こり、力の逆微分で非有限値を生じ得ます。

```text
c = 0.01 g[29]
b_k = exp[p_bo(2k−1) (r / r_k)^p_bo(2k)]     k = 1, 2, 3  (σ, π, ππ)
s = (1 + c) b_1 + b_2 + b_3
B = s − c                                    s ≥ c
D_i = Σ_jS B_ijS − valency_i
V_i = Σ_jS B_ijS − valency_val_i
f₂ = exp(−g[0] D_i) + exp(−g[0] D_j)
f₃ = −ln[(exp(−g[1] D_i) + exp(−g[1] D_j))/2] / g[1]
f₁ = ½ Σ_{a=i,j} (valency_a + f₂)/(valency_a + f₂ + f₃)
L_a = 1 / {1 + exp[(V_a − p_boc4 B²) p_boc3 + p_boc5]}
C = f₁ L_i L_j
BO = B C,    BO_π = b_2 C f₁,    BO_ππ = b_3 C f₁
BO_σ = BO − BO_π − BO_ππ
```

S3 の c は 0.001。s < c の辺は結合次数をゼロとし、残った有向辺で原子ごとの和を取ります。`ovc < 0.001` なら f₁=1、`v13cor < 0.001` なら両 L=1。補正対象で `p_boc3–5` の有限性を調べます。V は `valency_val` を使い、`valency_boc` とは区別します。4行を元の近接順に戻し、10⁻¹⁰ 未満をゼロにします。非結合、電荷計算用の辺は残します。

全エネルギー U は [8] `energy.py:180–229` の次の成分の総和です。適用されない項はゼロです。`rmc_util` で置き換えるのは結合次数の評価経路で、各項の関数と係数混合は固定した xreac に従います。

```text
U = bond + atom + lone_pair + molecule + angle + penalty
  + angle_conjugation + hydrogen_bond + torsion + conjugation
  + vdw + coulomb + electric_field + qeq
```

`Mixed van der Waals methods` は [8] `forcefield.py:103–118` が係数中の先頭原子型の方式を採用する警告です。先頭は CFG 順に依存しません。係数の型順を保存し、原著計算との照合事項として記録します。

## 4. rmc_util が定めるプロセス間の契約

C++ のメインスレッドが1個の子を同期呼出しします。`python -X utf8 -m rmc_util.runners.reaxff_worker` は初期化後に同じ係数とセルを再利用します。1要求1応答、UTF-8 の JSON オブジェクト1行と LF です。以下は型と流れを示す通信用の例で、数値は参照エネルギーではありません。

```text
→ {"force_field_path":"/path/to/ffield","symbols":["Si","O"],"cell":[[24,0,0],[0,24,0],[0,0,24]],"total_charge":0}
← {"status": "ready"}
→ {"positions":[[12,12,12],[13.62,12,12]]}
← {"energy_kcal_mol": -1.0}
```

`_serve` は空でないパスと N 個の記号、有限な右手系の正則な 3×3 行セル [Å]、有限な実数 Q を要求します。各要求は有限な N×3 座標 [Å] のみです。キーの不足・余分もエラーです。応答は `allow_nan=False`、即時 flush。診断は stderr へ分離します。通常 EOF は終了値0、例外は `{"error": "型: 理由"}` と終了値1、破断時は終了値1。C++ は ready の空白も含めて完全一致を要求し、エネルギーは上記の単一キー接頭辞、有限実数、閉じ括弧と後続空白だけを許可します。受理通知はありません。基準は C++ の変数だけが保持します。

## 5. rmc_util のために追加した C++ 実装

参照元 [1] のマニュアル I.Q.1.3、I.Q.2、II.I と `FNC_POT.cpp::ReadTabPot`、`Aenet.cpp::CalcANN` を照合しました。前者は二体表、後者は専用 ANN の呼出しです。任意の外部全系評価器に試行座標を渡すため、以下の4ファイルを変更・追加しました。基点は `Source_RMC_POT_lin_2023.1.tar.gz` の `Source` です。作業コピーでの挿入位置と原版の行を対応させています。

### ビルドと通信クラス

- `Makefile` の原版 61、82、96、101、119 行で `EXENAME:=$(PROGRAM)_xreac`、`OBJDIR:= Linuxobj_xreac`、オブジェクト列末尾に `XreacWorker.o`、ヘッダ列に `XreacWorker.h`、`SWITCH` に `-D_XREAC_WORKER` を追加します。250 行直後に `$(OBJDIR)/RMC_POT.o $(OBJDIR)/XreacWorker.o: XreacWorker.h` を置きます。GNU make、g++ C++14、pthread を使用。`ifdef AGC` は値 0 でも有効で `_ADVANCED_GEOM_CONST` と `_agc` が付きます。オブジェクトと実行ファイルを原版から分離します。
- `XreacWorker.h` でコピー禁止のクラスを宣言します。メンバーは `int socket_=-1`、`pid_t child_=-1`、`size_t atom_count_=0`、`double half_box_=0`。公開 `Start(python, force_field, symbols, half_box, total_charge)` と `double Evaluate(const double *positions) const`、非公開 `std::string Exchange(const std::string &request) const` を定義します。
- `XreacWorker.cpp:17–133`。`socketpair(AF_UNIX, SOCK_STREAM, 0, ...)` の片端を親が保持し、`posix_spawnp` の file actions で子から親端を閉じ、子端を fd 0 と 1 に複製して余分な記述子を閉じます。環境を継承し、親でも子端を閉じます。第4節のモジュールを実行し、初期化の応答を待ちます。文字列内の引用符、バックスラッシュ、制御文字をエスケープし、実数は classic locale と `max_digits10` を使います。
- `135–166`。立方セルの半辺 h = `SimpleCfg::boxedge` から A=2hI、各座標は x=(ξ+1)h、ξ∈[−1,1)。N 原子全体を同じ順で送ります。Python が一般の3×3セルを受け取れても、この C++ 経路は立方セル専用です。
- `169–211`。全バイト送信まで短い書込みを繰り返し、512 バイトずつ LF まで受信。EINTR は再試行し、Linux では MSG_NOSIGNAL、対応環境では SO_NOSIGPIPE を使います。途中 EOF、同一受信内の余分な出力、非有限値、エラー応答は失敗です。本体に応答タイムアウトはありません。破棄時は親端を閉じ、EINTR を再試行して `waitpid` で子を回収します。

### RMC_POT.cpp の挿入点

すべて `_XREAC_WORKER` 内に閉じ、通常の判定経路を維持します。左列の行の直後に挿入します。中央は変更後の行番号です。

| 原版の挿入直前 | 対応版の行 | 実装内容 |
| --- | --- | --- |
| 14 | 15–39 | ヘッダと `XreacNumber` を追加。環境値を classic locale で読み、非有限・余分な文字を拒否。 |
| 666 | 692–743 | 実際に読んだ配置でスレッド開始前に初期化。`_NO_PERIODIC`、`extended_fnc`、`is_ANN`、`RunParams::potential != 0`、記号なしを拒否。`chem_symbols_standard[type]` を `pnatoms[type]` 回展開して総数を確認。`Start` 後に初回 `Evaluate(config.positions)` を基準にする。初期化失敗は異常終了。 |
| 2272 | 2350–2369 | `UpdateGrid` と `CheckCutoff` の直後。カットオフ違反なら既存の座標・格子復帰を使い送信しない。通過時は全座標を評価。例外時は `ResetCoord`、`ResetGrid(move.indices)`、失敗フラグ、ループ脱出の順。 |
| 2394 | 2492–2504 | 次式で `acceptable` を落とす。既存の棄却処理（2520 行以降）に入れ、散乱計算に進ませない。 |
| 2982 | 3093–3097 | 最終受理ブロックの実移動でのみ `xreac_energy_accepted = xreac_energy_trial`。データ側棄却（3264 行以降）と非移動では保持。 |
| 3551 | 3667–3677 | スレッド停止通知後、失敗時は `EXIT_FAILURE` で前回保存を残す。正常時に最終受理エネルギーを出力。 |

### 判定式と検証すべき不変条件

[2] の Metropolis 法と `ChiSquared.cpp:3440–3460` の U/σ² 表現に合わせ、以下の**第1判定を追加**しました。第2判定は `RMC_POT.cpp:2934–2966` の既存処理です。通常の原子移動で、距離検査を通過しデータ計算が正常な場合の条件付き確率は次の通りです。

```text
ΔU = U(trial) − U(last accepted)
ℓ_U = −ΔU / (2 σ_U²)
ℓ_D = −[χ²_D(trial) − χ²_D(last accepted)] / 2
P(ℓ) = 0  (ℓ < −20),   exp(ℓ)  (−20 ≤ ℓ < 0),   1  (ℓ ≥ 0)
P_accept = P(ℓ_U) × P(ℓ_D)
```

σ_U は `RMC_XREAC_SIGMA` で、その二乗の数値を kcal/mol で扱います。U は1セルの総量で原子数で割りません。σ_U を温度として校正していません。例として σ_U=0.1 なら ΔU=0.02 kcal/mol の通過確率は exp(−1)、0.4 では exp(−20)、0.4 超ではゼロです。閾値を下回る場合と非負の対数確率では乱数を消費せず、他は `exp(ℓ) < Ran1(seed)` で棄却します。

χ²_D は点数で割る前の `chisquare.total` を使います。通常の固定重みなら、実験項は補正後の各残差の二乗和/σ_data²、配位・SNC は各 (実現分率−目標分率)²/σ²、角度は cos θ 分布に対する残差項です。分布幅と重みは別です（`ChiSquared.cpp:2723,2742–2755,2848` 付近、`CosDistrConst.cpp:422–449`）。外部 U はこの合計や内蔵ポテンシャル履歴に加えません。二段階なので一方の改善で他方の悪化は相殺されません。`move.ntcl_selected > 0` の MOVEOUT は第1判定を受け、第2の乱数判定を省きます。打切りと例外のある探索から熱平衡分布を仮定できません。

## 6. 確認できた結果と未検証事項

- **単体試験。** `example/test_reaxff_worker.py` は中性 Si(OH)₄ を24 Å 立方セル、Si=(12,12,12) Å に置き、方向 (+++),(+−−),(−+−),(−−+) を √3 で割ります。各方向の Si–O 1.62 Å、同方向 O–H 0.97 Å を A とし、最初の H を外へ0.05 Å 伸ばしたものを B とします。行順は Si、O×4、H×4。直接評価と同じ worker の A→B→A を絶対許容差 10⁻⁸ kcal/mol、相対許容差0で比較。ΔU が誤差以下なら失敗とし、試験では60秒の通信・終了待ち、EOF と余分な応答も検査します。
- **保存した結果。** S3 で A=−913.747101359、B=−912.283269809、再評価 A は同値、ΔU=+1.4638315499 kcal/mol。別の1,512原子の中性周期構造で、無効項を先に除外した worker は −217349.79664867942 kcal/mol、既存照合値との差は出力精度で0でした。vdW 警告は残っています。これらは同じ方式の回帰試験です。
- **接続。** 対応版の実行ログでは、初期値は −217350、最終受理値は −217351 kcal/mol と表示されました。生成12、試行8、受理6、実行ファイルの報告時間54秒で正常終了しました。これらは接続の確認値で、収束や評価器単体の処理速度を示す値ではありません。`POTENTIAL will not be used` は内蔵項の表示（`RunParams.cpp:3341` 付近）です。別々の `ReaxFF initial total energy` と `ReaxFF final accepted total energy` は丸められています。この2値から個々の ΔU や棄却理由は復元できません。
- **未検証。** 試行ごとの候補 U、基準 U、両判定、乱数を記録して下表を確認する必要があります。現在の標準出力にその記録はありません。電荷・ΔU の独立実装との一致、絶対速度の内訳、散乱・骨格・細孔の改善も未確定です。

| 事象 | 評価要求数 | 次の基準 |
| --- | --- | --- |
| 起動・再読込 | 1 | U(loaded) |
| 距離検査で棄却 | 0 | U(accepted) |
| エネルギー側で棄却 | 1 | U(accepted) |
| データ側で棄却 | 1 | U(accepted) |
| 最終受理 | 1 | U(trial) |
| 評価エラー | 1回試行 | 異常終了 |

発表時には各版とソース識別子、係数のハッシュ、セル・組成・総電荷、CFG と実験ファイルのハッシュ、散乱の補正・重み・点範囲、最短距離、変位幅、MOVEOUT、拘束と σ、乱数種、ビルドオプション、実行環境と終了条件を併記します。生成・評価・受理の回数を分け、数値実装の検証と試料への適用性を別に報告します。

### 独立照合の設計

係数、採用するエネルギー項、精度、セル、周期像、テーパー、総電荷を揃え、A と B それぞれで直接解を比較します。λ = −mean(Hq+χ) を復元し、max |q₁−q₂|、|Σq−Q|、‖Hq+χ+λ1‖∞、|(U₁B−U₁A)−(U₂B−U₂A)| を記録します。小系の比較用に検討した目安は順に 10⁻⁶ e、10⁻⁸ e、10⁻⁷ eV/e、10⁻⁴ kcal/mol です。現評価器の検査に入るのはこのうち総電荷誤差だけです。これらは数値照合の提案値で、RMC の重みから独立です。xreac と JAX-MD で異なる Coulomb 係数 332.06371 と 332.0638 など、成分別の定義差も確認します。

棄却後の更新を判別するには A から B を提案し、エネルギー側を通してデータ側で棄却し、次に C を提案します。次の差は U(C)−U(A) です。B をエネルギー側で棄却する条件と最終受理する条件も調べます。U(C)−U(B) になるのは最後の条件だけです。通信単体の A→B→A では、この状態遷移は検証できません。

## 7. 原著・実装・一次資料

1. O. Gereben, L. Pusztai. [RMC_POT: A computer code for reverse Monte Carlo modeling the structure of disordered systems containing molecules of arbitrary complexity](https://doi.org/10.1002/jcc.23058). *J. Comput. Chem.* **33**, 2285–2291 (2012). DOI 10.1002/jcc.23058. [RMC_POT++ User Guide](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf), I.Q, I.Q.1.3, I.Q.2, II.C, II.I. [v2023.1](https://www.szfki.hu/~nphys/rmc%2B%2B/downloads.html).
2. N. Metropolis, A. W. Rosenbluth, M. N. Rosenbluth, A. H. Teller, E. Teller. [Equation of State Calculations by Fast Computing Machines](https://doi.org/10.1063/1.1699114). *J. Chem. Phys.* **21**, 1087–1092 (1953). DOI 10.1063/1.1699114.
3. A. C. T. van Duin, S. Dasgupta, F. Lorant, W. A. Goddard III. [ReaxFF: A Reactive Force Field for Hydrocarbons](https://doi.org/10.1021/jp004368u). *J. Phys. Chem. A* **105**, 9396–9409 (2001). DOI 10.1021/jp004368u. Eqs. (1), (2), (3a–f), (4), (5).
4. Y. Zhang, X. Liu, A. C. T. van Duin, X. Lu, E. J. Meijer. [Development and validation of a general-purpose ReaxFF reactive force field for earth material modeling](https://doi.org/10.1063/5.0194486). *J. Chem. Phys.* **160**, 094103 (2024). DOI 10.1063/5.0194486. II.A, Eq. (1), II.D, III.A.1, III.B.1, Table I. [University of Amsterdam, supplementary material S3](https://www.dare.uva.nl/id/b8ce9ab0-3c2e-4060-a228-819521e99518).
5. W. J. Mortier, S. K. Ghosh, S. Shankar. [Electronegativity-equalization method for the calculation of atomic charges in molecules](https://doi.org/10.1021/ja00275a013). *J. Am. Chem. Soc.* **108**, 4315–4320 (1986). DOI 10.1021/ja00275a013.
6. G. O. Janssens, B. G. Baekelandt, H. Toufar, W. J. Mortier, R. A. Schoonheydt. [Comparison of Cluster and Infinite Crystal Calculations on Zeolites with the Electronegativity Equalization Method (EEM)](https://doi.org/10.1021/j100010a041). *J. Phys. Chem.* **99**, 3251 (1995). DOI 10.1021/j100010a041.
7. A. K. Rappé, W. A. Goddard III. [Charge Equilibration for Molecular Dynamics Simulations](https://doi.org/10.1021/j100161a070). *J. Phys. Chem.* **95**, 3358–3363 (1991). DOI 10.1021/j100161a070.
8. hsulab, [xreac v0.10.0](https://github.com/hsulab/xreac/tree/2d0f2bda35056a1ac941a68d4df16670923ccfd5), `2d0f2bda35056a1ac941a68d4df16670923ccfd5`.
   [forcefield.py](https://github.com/hsulab/xreac/blob/2d0f2bda35056a1ac941a68d4df16670923ccfd5/src/xreac/forcefield.py) · [neighbors.py](https://github.com/hsulab/xreac/blob/2d0f2bda35056a1ac941a68d4df16670923ccfd5/src/xreac/neighbors.py) · [energy.py](https://github.com/hsulab/xreac/blob/2d0f2bda35056a1ac941a68d4df16670923ccfd5/src/xreac/energy.py) · [calculator.py](https://github.com/hsulab/xreac/blob/2d0f2bda35056a1ac941a68d4df16670923ccfd5/src/xreac/calculator.py).
9. Mehmet Cagri Kaymak, Samuel S. Schoenholz, Ekin D. Cubuk, Kurt A. O’Hearn, Kenneth M. Merz Jr., Hasan Metin Aktulga. *End-to-End Differentiable Reactive Molecular Dynamics Simulations Using JAX*. ICCS 2023, LNCS (2023). [DOI 10.1007/978-3-031-32041-5_11](https://doi.org/10.1007/978-3-031-32041-5_11)
10. Hasan Metin Aktulga, Joseph C. Fogarty, Sagar A. Pandit, Ananth Y. Grama. *Parallel reactive molecular dynamics: Numerical methods and algorithmic techniques*. Parallel Computing 38, 245–259 (2012). [DOI 10.1016/j.parco.2011.08.005](https://doi.org/10.1016/j.parco.2011.08.005)
11. T. P. Senftle, S. Hong, M. M. Islam, S. B. Kylasa, Y. Zheng, Y. K. Shin, C. Junkermeier, R. Engel-Herbert, M. J. Janik, H. M. Aktulga, T. Verstraelen, A. Grama, A. C. T. van Duin. *The ReaxFF reactive force-field: development, applications and future directions*. npj Comput. Mater. 2, 15011 (2016). [DOI 10.1038/npjcompumats201511](https://doi.org/10.1038/npjcompumats201511)
12. Francesca Lolli, Hegoi Manzano, John L. Provis, Maria Chiara Bignozzi, Enrico Masoero. *Atomistic Simulations of Geopolymer Models: The Impact of Disorder on Structure and Mechanics*. ACS Appl. Mater. Interfaces 10, 22809–22820 (2018). [DOI 10.1021/acsami.8b03873](https://doi.org/10.1021/acsami.8b03873)
13. Romain Dupuis, Seung Ho Hahn, Adri C. T. van Duin, Roland J.-M. Pellenq, Arnaud Poulesquen. *Condensation and growth of amorphous aluminosilicate nanoparticles via an aggregation process*. Phys. Chem. Chem. Phys. 24, 9229–9235 (2022). [DOI 10.1039/D1CP05412K](https://doi.org/10.1039/D1CP05412K)
14. R. Dongol, L. Wang, A. N. Cormack, S. K. Sundaram. *Molecular dynamics simulation of sodium aluminosilicate glass structures and glass surface-water reactions using the reactive force field (ReaxFF).* Applied Surface Science 439, 1103–1110 (2018). [DOI 10.1016/j.apsusc.2017.12.180](https://doi.org/10.1016/j.apsusc.2017.12.180)
15. Yun Chen, Jorge S. Dolado, Zhenming Li, Suhong Yin, Qijun Yu, Albina Kostiuchenko, Guang Ye. *A molecular dynamics study of N–A–S–H gel with various Si/Al ratios.* Journal of the American Ceramic Society 105, 6462–6474 (2022). [DOI 10.1111/jace.18597](https://doi.org/10.1111/jace.18597)
16. Long Kang, Xiaonan Yu, Jiayi Dong, Kefeng Yan, Zhiqiang Zhang. *Construction of Bituminous Coal Structure via a Molecular Dynamics-Coupled Hybrid Reverse Monte Carlo Approach*. ACS Omega 11, 31156–31168 (2026). [DOI 10.1021/acsomega.6c00765](https://doi.org/10.1021/acsomega.6c00765)

**著者**

K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
