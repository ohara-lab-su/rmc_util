# PuReMD 対応版 RMC_POT の実装と復元

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/puremd.html)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/puremd.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/puremd.html)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.ja.html)

## 何を実装したか

`rmc_util` 0.2.2 は PuReMD 対応版 RMC_POT++ v2023.1 の入力生成と起動に対応する。改修の中心は **RMC_POT 内部での全系 ReaxFF 評価と試行判定**。RMC_POT の C++ が直列 PuReMD の C API を同一プロセス内で呼ぶ。`rmc_init.py` は自由形式 DAT を生成し、従来の `rmc.py` が `config.yml` の `rmc_bin` に指定した実行ファイルを起動する。Python/xreac は v0.2.1 から利用できる別の評価経路で、RMC_POT が常駐 Python worker と JSON をやり取りする。 {download}`PuReMD と xreac の選定・実測記録 <../../README_PuReMD.ja.md>` · [Python/xreac の構成](xreac.md)

## RMC_POT の C++ 側

差分は **K.NAKADA (kengo.nakada@mat.shimane-u.ac.jp)** の開始・終了コメント付き。`reproduction/puremd/rmc_pot-2023.1.patch` に実コードとビルド設定を収録している。行番号はパッチ適用後の `Source/` に対応する。

{download}`C++ の全差分をダウンロード <../../reproduction/puremd/rmc_pot-2023.1.patch>`。

| ファイル | 変更内容 |
|---|---|
| `global.cpp:89`、`classes1.h`、`RunParams.cpp:4940,5480,7679` | `[GENERAL]` の `USE-PUREMD`、`PUREMD-FILE`、`PUREMD-SIGMA`、`PUREMD-TOTAL-CHARGE` を定義し、読み込み・検証・保存する。既定は PuReMD 無効。非中性、不正な sigma、AENET や組込みエネルギー項との競合を拒否する。 |
| `RMC_POT.cpp:566,691` | 未対応バイナリでの選択をエラーにする。初期配置の読込後、CFG の原子型別個数で `CHEMICAL-SYMBOLS` を展開し、最初の全系エネルギーを基準 U₀ にする。 |
| `PuReMDPotential.h`、`PuReMDPotential.cpp:75,102` | `Start` が元素記号を ffield の原子型番号に対応付ける。`Evaluate` が全座標を変換し、C API の初期化・再利用・位置エネルギー取得・電荷検査を行う。 |
| `RMC_POT.cpp:2217,2386,2394,2540,2630,3138,3178,3763` | 距離検査後に候補 U を評価し、ポテンシャル段で ΔU を判定する。試行の棄却理由と U の更新を記録し、最終受理時にだけ候補 U を基準へ反映する。評価エラー時は試行座標と近接グリッドを戻し、非ゼロで終了する。 |
| `RMC_POT.cpp:1047` | AGC+AENET で有効になる結合原子価和の参照メンバーを修正する。AENET と PuReMD の計算には別の DAT と実行ファイルを使う。 |
| `Makefile_puremd`、`build_rmc_pot.sh` | 原版 `Makefile` を読み込み、`_PUREMD`、アダプター、ライブラリの固定パスを追加する。`AGC=0` を渡し、`AENET`、`I32`、`NOPER` は未指定。リンク検査に成功した実行ファイルを `rmcp_puremd_agc.exe` として配置する。 |

### 全座標と基準エネルギー

原子数と型順を固定した中性の周期立方セルを対象とする。RMC_POT の中心基準の規格化座標を x、半辺長を h [Å] とすると、PuReMD に渡す位置は (x+1)h、セル辺長は 2h、セル角は90°。初回は `setup2`、次回以降は同じハンドルの `reset2` を使う。`nsteps=0` で `simulate` にステップ0の評価を行わせ、`get_system_info` で全系ポテンシャルエネルギー [kcal/mol] を取得する。H がある場合は `hbond_cutoff=7.5` Å を設定する。`get_atom_charges` で電荷を読み、合計の絶対値が 10⁻⁸ e 以下であることを確認する。

PuReMD の QEq は、総電荷を固定した二次形式 E(q)=χᵀq+qᵀHq/2 の停留条件を解く。固定版の既定では二つの線形系を反復法で解く。`reset2` は原子数が同じ場合に作業配列を再利用する。アダプターは `cm_init_guess_extrap1=5` と `cm_init_guess_extrap2=5` を設定し、保持された履歴を初期推定に使わず、各配置の線形系をゼロ初期値から解く。合計電荷の検査は QEq の収束許容値とは別条件。 [固定版の reset2](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/puremd.c#L627-L740) · [QEq の初期推定](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/charges.c#L336-L415)

試行評価の主要部分は次のとおり。実コードではこれらの処理は個別の判定箇所にある。

```cpp
// RMC_POT.cpp:2394  距離検査を通った配置
puremd_energy_trial = puremd.Evaluate(config.positions);

// RMC_POT.cpp:2540  ポテンシャルの判定
const double delta_u = puremd_energy_trial - puremd_energy_accepted;
const double log_acceptance = -0.5 * (delta_u / puremd_sigma_squared);
if (log_acceptance < -20 ||
    (log_acceptance < 0 && exp(log_acceptance) < Ran1(seed)))
{
    acceptable = 0;
    puremd_rejection_reason = log_acceptance < -20
        ? "energy_probability_cutoff" : "energy_metropolis";
}

// RMC_POT.cpp:3178  原子移動が最終受理されたとき
puremd_energy_accepted = puremd_energy_trial;
```

通常の試行ではポテンシャル判定を通過した後に既存のデータ・拘束判定に進む。原子座標のないデータパラメーター更新は U を更新しない。σ² の単位は kcal/mol。N で割らない。`PUREMD_TRIAL` の `U_before`、`U_trial`、`delta_U`、`U_after`、`reason`、`updated` で判定経路を追える。評価前の距離棄却では候補 U と ΔU は `NA`。エネルギーまたはデータで棄却したときは `U_after=U_before` かつ `updated=0`。

## 原版から復元して Linux でビルドする

`RMC_FILES` にインストール先の `share/rmc_util` またはソースツリーの絶対パスを指定する。`ARCHIVE` は [公式の RMC_POT 配布ページ](https://www.szfki.hu/~nphys/rmc%2B%2B/)から入手した Linux 用 `Source_RMC_POT_lin_2023.1.tar.gz` の絶対パス。新規の `$HOME/rmcpot/v2023.1_PuReMD` で実行する。

```bash
(
    set -eu
    rec="$RMC_FILES/reproduction/puremd"
    dest="$HOME/rmcpot/v2023.1_PuReMD"
    printf '%s  %s\n' ca52a58c8c7de11dc8a95c4000b19363990706ee999d5220b95398deb055fa30 "$ARCHIVE" | sha256sum -c -
    mkdir -p "$HOME/rmcpot"
    mkdir "$dest"
    tar -xzf "$ARCHIVE" -C "$dest"
    cd "$dest"
    export GIT_CEILING_DIRECTORIES="$(cd .. && pwd -P)"
    sha256sum -c "$rec/original.sha256"
    git apply --check --unidiff-zero "$rec/rmc_pot-2023.1.patch"
    git apply --unidiff-zero "$rec/rmc_pot-2023.1.patch"
    sha256sum -c "$rec/compatible.sha256"
)
```

対象 Linux の検証環境は zaiene-hpcs2024（AlmaLinux 8.7 x86_64、GCC/G++ 8.5.0、GNU Make 4.2.1、Intel oneAPI MKL 2023.2.0）。追加で Autoconf、Automake、Libtool、zlib 開発ファイルと `curl`、`unzip`、`readelf`、`ldd`、`sha256sum` を使う。PuReMD は `v1.0-rc1` より後の公開コミット **7276c1545a029ae438f0a6bbc2f4a2147822695c**。`setup2`、`reset2` と位置エネルギー・電荷の取得を使える直列 C API を選定した。ローカル名 `v7276c1545` はコミットを固定するシンボリックリンク。既存の導入がある場合は {download}`取得・版判定・ハッシュの詳細 <../../README_PuReMD.ja.md>` と照合する。

次の例は新規のライブラリ導入先用。保存済み ZIP と展開時のマニフェストを `~/pubRemod/` に保持する。

```bash
(
    set -euo pipefail
    rec="$RMC_FILES/reproduction/puremd"
    rev=7276c1545a029ae438f0a6bbc2f4a2147822695c
    mkdir "$HOME/pubRemod"
    cd "$HOME/pubRemod"
    cp "$rec/env_puremd.sh" "$rec/build_puremd.sh" .
    zip="PuReMD-$rev.zip"
    curl --fail --location "https://github.com/msu-sparta/PuReMD/archive/$rev.zip" -o "$zip.part"
    printf '%s  %s\n' 604fe7471ec9416a0170bcc1f2dee05666e1ab82477cc64fce04f65305738c9d "$zip.part" | sha256sum -c -
    mv "$zip.part" "$zip"
    unzip -q "$zip"
    ln -s "PuReMD-$rev" v7276c1545
    source ./env_puremd.sh
    (cd "$PUREMD_ROOT" && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum) \
        > "PuReMD-$rev.sources.sha256"
    bash ./build_puremd.sh
    bash "$HOME/rmcpot/v2023.1_PuReMD/Source/build_rmc_pot.sh"
)
```

`build_puremd.sh` は上流の `--enable-serial=yes --enable-openmp=no --enable-shared --disable-static` で `lib/libpuremd.la` をビルドする。`build_rmc_pot.sh` が `ldd -r` と `readelf -d` で `libpuremd.so.1` の解決先と RPATH を確認する。環境スクリプトの MKL パスは利用するマシンの導入先に合わせる。配布物には対応版を作るパッチとスクリプトを含む。

## rmc_util での入力と検証

`rmc_init.py` で `use_free_format=True`、`prefer_existing=False`、`CHEMICAL-SYMBOLS` を選ぶ。`FNC-TYPE=NONE`、swap なし、総電荷0 e。PuReMD だけを選択する。以下の `sigma=0.10` は入出力を照合したときの値。

```python
rmc_dat.set_puremd_potential(force_field="ffield", sigma=0.10, total_charge=0.0)
```

生成した DAT の `USE-PUREMD`、`PUREMD-FILE`、`PUREMD-SIGMA`、`PUREMD-TOTAL-CHARGE` を確認する。`PUREMD-FILE` の相対パスは実行ディレクトリ基準。`config.yml` の `rmc_bin` に `rmcp_puremd_agc.exe` の絶対パスを設定し、実行前に `source ~/pubRemod/env_puremd.sh` で共有ライブラリ環境を揃えて `python rmc.py` を使う。 {ref}`DAT と設定例 <reaxff-puremd>`

先行ビルドで固定版の PuReMD と xreac の同一座標による比較、12生成の試行、棄却時の基準 U の保持を確認した。今回の自由形式 DAT 経路では生成・再読込と HPC でのビルド・動的リンクを確認済み。現行バイナリでの試行実行と構造推定の精度は未検証。各試験の入力・版・値は {download}`検証記録 <../../README_PuReMD.ja.md>`の第5節 を参照する。

### PuReMD の試行詳細を出力する

`rmc_util` 0.2.3 では、自由形式 DAT を生成する `rmc_init.py` で
`dat.set_puremd_debug(True)` を呼ぶと、`[ GENERAL ]` に `PUREMD-DEBUG = 1`
を保存する。`False` で `0` を書く。設定時に旧開発版の `PUREMD-TRACE` 行を
取り除く。RMC_POT 全体の `DEBUG` とは独立した設定で、固定形式で有効化を指定すると
警告する。

詳細行の出力には `PUREMD-DEBUG` を読み取る PuReMD 対応の実行ファイルが必要。
上記の復元パッチで作る実行ファイルは PuReMD のエネルギー評価に対応する。

## 一次資料

- van Duin, Dasgupta, Lorant, Goddard III, *ReaxFF: A Reactive Force Field for Hydrocarbons*, J. Phys. Chem. A 105, 9396–9409 (2001)。式 (1)–(5) がエネルギー内訳、結合次数と補正、結合エネルギーの根拠。 [原論文](https://doi.org/10.1021/jp004368u)
- Rappé, Goddard III, *Charge Equilibration for Molecular Dynamics Simulations*, J. Phys. Chem. 95, 3358–3363 (1991)。総電荷制約付きの電荷平衡。 [原論文](https://doi.org/10.1021/j100161a070)
- Aktulga, Pandit, van Duin, Grama, *Reactive Molecular Dynamics: Numerical Methods and Algorithmic Techniques*, SIAM J. Sci. Comput. 34, C1–C23 (2012)。ReaxFF と QEq の数値手法。 [原論文](https://doi.org/10.1137/100808599)
- Zhang, Liu, van Duin, Lu, Meijer, *Development and validation of a general-purpose ReaxFF reactive force field for earth material modeling*, J. Chem. Phys. 160, 094103 (2024)。式 (1) と補足 S3 は比較試験で使った係数の出典。 [原論文と補足](https://doi.org/10.1063/5.0194486)
- Gereben, Pusztai, *RMC_POT*, J. Comput. Chem. 33, 2285–2291 (2012)。RMC_POT のポテンシャル判定と入力仕様。PuReMD を接続する C++ 差分は本リリースの実装。 [原論文](https://doi.org/10.1002/jcc.23058) · [公式マニュアル](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)
