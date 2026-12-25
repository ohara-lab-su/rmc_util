# 古典ポテンシャル

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/potentials.html)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/potentials.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/potentials.html)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

RMC_POT で古典ポテンシャルを使うときは、力場の項を標準の結合・非結合項に対応させる方法と、距離だけに依存するエネルギーを外部表で渡す方法があります。自由形式 DAT の設定、配布版 `rmc_init.py` の入力例、各手法の検証範囲を説明します。

(classical-potential-options)=
## RMC_POT のポテンシャルを選ぶ

| 使う方法 | RMC_POT と `rmc_util` の対応 |
| --- | --- |
| **組み込みの古典ポテンシャル** | `[ BPOT ]` と TOP/ITP で調和結合・角度、周期・調和・Ryckaert–Bellemans 二面角を指定できます。`[ NBPOT ] / NB-TYPE = LJ` は Lennard–Jones と Coulomb、近接対の除外・1–4 相互作用を扱います。`rmc_util` では `RmcPotDatTop`、`set_fnc_switch(4)`、`set_lj_potential()` を使います。 [RMC_POT 原論文](https://doi.org/10.1002/jcc.23058)・[公式マニュアル I.Q.1.1–1.2](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf) |
| **外部文献の係数を標準項に割り当てる** | {ref}`Thomas の入力例 <thomas-zeolite>`は、文献の係数を `NB-TYPE = LJ` の標準 LJ＋Coulomb と `[ BPOT ]` の調和結合・角度に割り当てます。TOP に指定した結合を試行中の評価に使います。 |
| **任意の有限範囲の二体距離表** | `[ NBPOT ] / NB-TYPE = TABULATED` に等間隔の距離–エネルギー表を指定します。{ref}`SHIK の例 <shik-zeolite>`には表を評価するクラスがあります。既存の表は `set_pair_potential(partials=...)`、Python で評価済みの点列は `tables=` で登録できます。他の解析式も、各元素対で距離だけに依存する範囲なら同じ形式で渡せます。 |
| **学習済み AENET** | `[ AENET ]` の設定を `set_aenet_potential()` で準備できます。モデルの学習は外部で行い、AENET 対応ビルドで評価します。この入力経路は古典ポテンシャルと排他的です。 [Artrith と Urban (2016)](https://doi.org/10.1016/j.commatsci.2015.11.047) · {ref}`ANN の入力例 <ann-input>` |
| **ReaxFF / xreac** | 単一配置の評価は Python だけで実行できます。RMC の試行中に評価する場合は、`rmc_util` の常駐 worker を呼び出す RMC_POT の `rmc_util` 対応版を使います。 [xreac の選定・実装・再現手順](xreac.md) |
| **ReaxFF / PuReMD** | DAT で選んだ計算で、対応版の RMC_POT が PuReMD を直接呼びます。 {ref}`入力と起動例 <reaxff-puremd>` |
| **ReaxFF / LAMMPS** | 対応版の RMC_POT が LAMMPS を使います。 {ref}`入力と起動例 <reaxff-lammps>` |

## RMC_POT 標準の結合項・LJ と Coulomb

結合・角度・二面角と原子の電荷を TOP/ITP に用意し、`rmc_dat.set_fnc_switch(4)` で `[ BPOT ]` を設定します。`rmc_dat.set_lj_potential(...)` は `[ NBPOT ]` に `NB-TYPE = LJ`、原子型ごとの LJ パラメーター、カットオフ、重みを書きます。LJ の値は、TOP の `[ atoms ]` に各型が最初に現れる順に指定します。結合近傍の除外段数は TOP、1–4 のスケールは DAT の LJ 設定で指定します。 [TOP API](api/rmc_pot_dat_top.md) · [自由形式 DAT API](api/rmc_pot_dat_free.md)

`set_lj_potential()` が生成するのは、原子型別の LJ の距離パラメーターと井戸の深さから混合する入力です。RMC_POT は `LJ-C6-EACH` と `LJ-CPOW-EACH` によるペア別係数の直接入力も受け付けますが、このメソッドにはそれらを指定する引数がありません。 [v2023.1 のソース、`RunParams.cpp` 6628–6632 行](https://www.szfki.hu/~nphys/rmc%2B%2B/downloads.html)

## 外部の二体ポテンシャル表

表の1行目は点数、2行目はコメント、3行目以降は距離 [Å] とエネルギーの2列です。距離は昇順・等間隔です。

- Python で計算した点列は `tables=` に元素対ごとに渡します。入力エネルギーは eV で、`energy_scale` と対応する `sigma` を明示します。`rmc_util` が表を保存し、DAT に参照を書きます。
- 既存の表は `partials=` に `(番号, ファイル名, sigma, sigma_mode)` の列を渡します。ペア番号は `CHEMICAL-SYMBOLS` の元素順に従う1始まりです。この経路では表の数値は変換されません。計算が参照する表は DAT の `IND_SIGMA_FILE` 系の行で確認できます。

{ref}`引数とファイル書式の詳細 <tabulated-pair-potential>`

標準 LJ と外部表は `NB-TYPE` の別の選択肢です。v2023.1 の外部表には結合近傍の除外が適用されないため、`rmc_util` の表入力は `[ BPOT ]` との併用を受け付けません。三体角度、分極、反応性結合次数、周期静電和は単一の距離表では表現できません。標準の結合・角度などで置き換えられる項は、元の力場の項と単位を個別に照合します。 [公式マニュアル I.Q.1.3・II.I](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)

<a name="shik-zeolite"></a>

(shik-zeolite)=
(shik-zeolite)=
## 古典ポテンシャル SHIK（固定・自由形式）

**骨格の結合相手を固定せず、酸化物ガラスや融体を扱うときに選びます。** SHIK は距離だけで決まる Buckingham 型短距離項・短距離反発・Wolf 型静電項を組み合わせます。配布の生成クラスが対応するのは Na–Si–Al–O の4元素です。結晶性ゼオライトの骨格や細孔に使う場合は別途検証が必要です。 [SHIK 原論文](https://doi.org/10.1063/1.5079663)

配布版 `rmc_init.py` の「古典ポテンシャル」欄に、SHIK の外部表を使う設定例があります。既存の初期構造と計算条件を使い、自由形式 `.dat` の `CHEMICAL-SYMBOLS` を `.cfg` の原子種順（この例では Si、Al、O、Na）に合わせます。`FNC-TYPE = NONE` の原子系を使い、`[ BPOT ]` と `[ AENET ]` は外します。配布例を編集する場合は SiO₂ 用の AENET 設定の呼び出しもコメントアウトします。

**自由形式のDATを直接編集する場合**。計算ディレクトリに表を用意し、次のように登録します。`IND_SIGMA_FILE` の3値は部分ペア番号、表と同じ尺度で選んだ重み、ファイル名です。下は Si–Si（ペア1）の行を示す抜粋です。配布例の4型では `11, 12, 13, 14, 22, 23, 24, 33, 34, 44` の順で全10ペアの表を参照します。

```text
[ NBPOT ]
NB-TYPE = TABULATED
CUTOFF-TAB = 10
TEMPERATURE = 298
IND_SIGMA_FILE = 1 0.237009665774 Si-Si.tabpot
```

```python
from rmc_util.potential_shik import ShikPotential

# atom_counts に CFG の元素別原子数を指定する。
shik = ShikPotential(atom_counts)
rmc_dat.set_pair_potential(
    tables=shik.make_potential(),
    cutoff=shik.cutoff,
    energy_scale=1.0,
    sigma=0.237009665774,
)
```

原子数は使用する `.cfg` の組成を指定します。`ShikPotential` は酸素の部分電荷を電荷中性条件で求めます。`make_potential()` は原論文の式から距離 [Å] とエネルギー [eV] の表を10ペア分生成します。`set_pair_potential()` は表を `.tabpot` に書き出し、自由形式の `[ NBPOT ]` に `NB-TYPE = TABULATED`、カットオフと各表への参照を設定します。この試験では `energy_scale=1.0` を明示し、第2列に eV の値を出力します。

{ref}`自由形式 DAT API <tabulated-pair-potential>`

### 新規計算と継続計算

新規計算では `prefer_existing=False` を使い、`use_free_format=True` で自由形式、`False` で固定形式を選びます。`rmc_init.py` が DAT を新規生成し、`set_pair_potential(tables=...)` が表を出力します。`CHEMICAL-SYMBOLS` が未設定なら、`config.yml` の `element_info` に記載した CFG の原子種順でキーとペア参照を書きます。`tabulate()` は既存スクリプト向けの互換名です。

保存済みの DAT と表を使う継続計算では `prefer_existing=True` を指定します。指定した設定が保存済みの自由形式 `[ NBPOT ]` または固定形式の番号 `10` のレコードと一致し、参照表が揃っていればそれを使います。設定の欠損・不一致や、参照表の欠損・空ファイルはエラーになります。この場合、既存の表を自動生成で補いません。

### 固定形式のSHIK

`set_pair_potential(tables=...)` は両形式で同じSHIK表を出力します。固定形式ではポテンシャル番号 `10`、カットオフ [Å]、温度 [K]、表の数に続き、表ごとのファイル名・1始まりのペア番号・重みを位置指定レコードで書きます。 `config.yml` の `element_info` を CFG の型順に揃え、`cutoff=shik.cutoff` を明示します。標準固定形式のXRD 1件または実験データなし、前置拘束レコードなし、FNCなしが現在のPython編集対象です。共通近接レコードを必要としない標準ビルドを使用します。既存の自由形式例でSNCなどを使う計算は自由形式を選びます。

### SHIK の表とカットオフ

原論文の第 2.1 節では短距離項を 8 Å、Wolf 型静電項を 10 Å で打ち切ります。配布例の `cutoff=shik.cutoff` は DAT のカットオフに 10 Å を書き、SHIK 表の終点と揃えます。自由形式では `CUTOFF-TAB = 10` です。DAT 側だけを 8 Å に下げると、表に残っている 8–10 Å の Wolf 型静電項が評価から外れます。10 Å より大きく指定しても、既存の表で使える距離は 10 Å までです。Wolf 項の作用範囲を変える場合は、式 (2) の打ち切り距離を変えて表を再生成し、`CUTOFF-TAB` にも同じ距離を指定します。散乱側の距離範囲は `XMAX-FACTOR` で指定します。 [SHIK 原論文](https://doi.org/10.1063/1.5079663)

### RMC_POT の外部表と受理判定

- **古典力場を組み込んだ RMC の実例**。O. Gereben と L. Pusztai のコード論文は p. 2287 にポテンシャル判定式を示し、OPLS-AA の結合・非結合項を使った液体ジメチルトリスルフィドの精密化を報告しています。続報は液体 bis(methylthio)methane と diethyl sulfide を EncadS と OPLS-AA で調べています。 [RMC_POT 原論文 (2012)](https://doi.org/10.1002/jcc.23058) · [液体分子への適用 (2013)](https://doi.org/10.1088/0953-8984/25/45/454201)
- **RMC_POT の外部数値表**。マニュアル I.Q.1.3 に距離・エネルギー表の指定方法と、bis(methylthio)methane のエネルギーを表から評価する例があり、II.I にファイル形式があります。公式 Linux v2023.1 検証アーカイブには組み込みの LJ を使う Ar の例があります。TABULATED の入力一式や試行履歴は同アーカイブで確認できませんでした。 [マニュアル](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf#page=28) · [公式検証例](https://www.szfki.hu/~nphys/rmc%2B%2B/test_run_RMC_POT_lin_2023.1.tar.gz)

#### v0.1.13 の表換算で起きた不具合

v0.1.13 の `set_pair_potential(tables=...)` は eV から原子ペアあたりの kJ に自動換算していました（1 eV = `1.602176634e-22` kJ）。この換算で試行中に評価される距離の SHIK 値が、Linux 版 RMC_POT v2023.1 の内部しきい値を下回りました。表は読まれ、初期エネルギーも出力されましたが、ポテンシャル判定に使う値は試行中に変化しませんでした。`sigma` が効くのは、主配列に入った値を `U / sigma²` で評価する段階です。その前に別配列へ振り分けられた試行エネルギーは、`sigma` だけを変えても主配列に戻らず、受理判定に反映されません。

| Linux 版 v2023.1 ソース | 確認した処理 |
| --- | --- |
| `Source/FNC_POT.cpp:2757–2759, 2813–2821` | 表の第2列をエネルギー換算せず読み、距離に対して線形補間する。 |
| `Source/HistoSet.cpp:2053–2059, 3502–3525`、`Source/units.h:74–75` | 初期エネルギーは主配列に加算する。試行更新では、絶対値が `1e-10` 未満の寄与を別配列に入れる。 |
| `Source/RMC_POT.cpp:2322–2342, 2363–2383`、`Source/FNC_POT.cpp:3613–3627`、`Source/ChiSquared.cpp:3453–3460` | 試行時に別配列を主配列へ合算する呼び出しは LJ の分岐にある。今回の TABULATED の判定項は主配列のエネルギーを使う。判定項はペア種ごとの `U / sigma²` の和で、増加する試行は通常経路で `exp(-Δχ²pot / 2)` に従って判定される。大きな増加には早期棄却がある。 |
| `Source/RunParams.cpp:2445`、`Source/History.cpp:1308`、`Source/units.h:11` | `E/kT` の表示は第2列を原子ペアあたりの kJ として扱う。eV や kJ/mol の表で出るこの表示は物理的な `E/kT` として扱えない。 |

入力生成側の修正で、`tables=` には `energy_scale` と対応する `sigma` を明示します。表の値を `c` 倍するとき、`sigma` を `sqrt(c)` 倍すると、しきい値による振り分けを別にすれば `U / sigma²` は同じです。旧試行の `sigma=3.0e-12` から換算した値は、eV で `energy_scale=1.0` と `sigma=0.237009665774`、kJ/mol で `energy_scale=96.4853321233` と `sigma=2.32807359935` です。完了ランで確認したのは eV の組です。`energy_scale` は `rmc_util` が第2列を書き出すときの引数です。RMC_POT には表とポテンシャル用の `sigma` を渡し、`[ EXP ]` の実験用 `SIGMA` は別に設定します。

#### 受理判定の動作確認

旧 `04_shik_kj_per_pair` では `.hst` の各ペアのポテンシャル項が一定で、ポテンシャル判定による棄却は 0 / 7,678,050 件でした。eV 表を使った `05_shik_ev` ではポテンシャル項が変化し、463,984 / 8,045,241 件（5.77%）がポテンシャル判定で棄却されました。

### SHIK の係数と MD での利用例

- **採用した係数**。S. Sundararaman, L. Huang, S. Ispas, W. Kob, *New interaction potentials for alkali and alkaline-earth aluminosilicate glasses*, J. Chem. Phys. **150**, 154505 (2019)。式 (1) の短距離項、式 (2) の Wolf 型静電項、式 (3) の酸素電荷、表 1–2 の Na–Si–Al–O の係数を使っています。Na–Al、Si–Al は表 2 直後の説明に従って静電項だけを使います。検証対象は LAMMPS による融体・ガラスの MD です。 [原論文 DOI](https://doi.org/10.1063/1.5079663)
- **継承した係数と静電項**。Si 電荷と Si–Si、Si–O、O–O の短距離係数は同著者の 2018 年の酸化物ガラス力場に由来します。2019 年論文の式 (2) は Wolf らの打ち切り法と Carré らのシリカへの適用を参照しています。 [Sundararaman ら (2018)](https://doi.org/10.1063/1.5023707) · [Wolf ら (1999)](https://doi.org/10.1063/1.478738) · [Carré ら (2007)](https://doi.org/10.1063/1.2777136)
- **SHIK の MD 実例**。原著者が Na シリケートガラスの LAMMPS 入力を公開しています。F. Lodesani らは Na/K アルミノケイ酸塩ガラスで SHIK を独立に比較し、混合アルカリ組成での電気抵抗率の実験傾向の再現に限界を報告しました。 [著者の LAMMPS 例](https://github.com/compmatscirpi/SHIK-potential) · [Lodesani ら (2020)](https://doi.org/10.1038/s41598-020-59875-7)

今回調べた公開文献と付属例では、SHIK の表を RMC_POT の TABULATED に入力した査読済みの適用例は確認できませんでした。

<a name="thomas-zeolite"></a>

(thomas-zeolite)=
(thomas-zeolite)=
## 古典ポテンシャル Thomas（自由形式）

**Thomas は RMC_POT 標準の式に論文の係数を入れる設定です。** 非結合の計算方式は `[ NBPOT ] / NB-TYPE = LJ` です。DAT が LJ の係数を、TOP が原子ごとの電荷と型を渡し、RMC_POT が距離から LJ＋Coulomb を計算します。`[ BPOT ]` と TOP で指定した原子の組には、RMC_POT が調和結合・角度の式を適用します。Thomas を選んでも同じ標準ルーチンが使われます。 {ref}`SHIK <shik-zeolite>` では、距離ごとのエネルギーを入力準備時に計算し、`NB-TYPE = TABULATED` に `.tabpot` を渡します。

Thomas らは結合・角度・Urey–Bradley 項を持つ柔軟骨格と LJ＋Coulomb を使い、FAU の格子定数の Si/Al 依存性を MD と実験で比較しました。高シリカ FAU の格子定数の検証はありますが、任意の骨格型や細孔開口の再現を保証する結果ではありません。RMC_POT では TOP に定義した結合相手が試行中も使われます。 [Thomas, Nag, Yadav, Uniyal, Uma, Subramanian (2020), §2・Table 3](https://doi.org/10.1016/j.micromeso.2020.110119)

`potential_thomas.ThomasPotential` は式 (1) の調和結合・角度、式 (2) の LJ＋Coulomb、式 (3)–(4) と表 1–2 の係数・組成関係を使います。酸素は結合相手により Si–O–Si（−0.750 e）と Si–O–Al（−0.925 e）に分け、Na は +1.00 e です。T の四配位、O が二つの T を架橋、Al–O–Al を含まないこと、Na と Al の原子数が等しいことを入力で確認します。CFG の散乱元素型はそのまま使い、酸素2型は TOP の力場型として区別します。RMC_POT の調和項の `1/2` と TOP の距離単位（nm）に合わせて係数を変換します。 [Thomas らの式と表](https://doi.org/10.1016/j.micromeso.2020.110119)

### CFG から結合を定義する

v0.1.17 で追加した `ThomasPotential.make_bonds_from_cfg()` は原子系 CFG v3 を直接読み、最も近い周期像の距離が指定範囲に入る Si–O と Al–O を候補にします。全候補から、各 T に4本、各 O に2本を割り当て、同じ O への Al の割り当ては最大1本とします。組合せが複数あれば、Thomas の調和結合項で測った距離のずれの合計が最小になるものを選びます。これは結合表を選ぶ基準です。角度・非結合エネルギーや散乱との一致は、この選択には使いません。同じ費用の解が複数ある場合もあります。

メソッドは CFG 順の元素列と1始まりの `(T, O)` の組を返します。指定範囲内で結合表を完成できない場合は、選べた本数と不足のある原子番号を示すエラーになります。距離範囲の指定は、結合表にどの候補を入れるかを決めます。RMC の配位数拘束とは別の設定です。

元の結合情報がある場合は `ThomasPotential(elements, bonds)` に直接渡すか、`thomas_network.json` の `elements` と `bonds` に記載して `from_file()` で読みます。いずれも元素列と原子番号は使用する CFG の順に合わせます。

### 配布版 rmc_init.py で使う

下記の `from_cfg()` は CFG の読み込み、結合表の作成、酸素型・電荷の割り当てを一度に行います。配布版の Thomas 節を選び、自由形式 DAT の新規初期化を使います。重み `thomas_potential_sigma` は `config.yml` に指定します。例の距離窓は結合候補の選択用です。非結合の打ち切り距離は `cutoff=12.0` で別に指定します。

```python
from rmc_util.potential_thomas import ThomasPotential
from rmc_util.util.zeolite import ZeoliteCutoffs

potential = ThomasPotential.from_cfg(
    f"{config.cfg_name}.cfg",
    config.element_info,
    cutoffs=ZeoliteCutoffs(si_o=(1.40, 1.90), al_o=(1.55, 2.10)),
)
topology, lj_settings = potential.make_potential(
    config.cfg_name,
    cutoff=12.0,
    exclusions=2,
    sigma=config.thomas_potential_sigma,
)
topology.write()
rmc_dat.set_fnc_switch(4)
rmc_dat.set_lj_potential(**lj_settings)
```

`make_potential()` はメモリ上で TOP と LJ 設定を組み立てます。TOP の保存は `write()` で明示し、すでに同名 TOP がある場合は新規の生成を拒否します。配布例の 12 Å、1–2/1–3 除外、Lorentz–Berthelot は初回比較の条件です。原著の非結合の全設定は本文だけでは確定できず、v2023.1 の角度入力は Urey–Bradley 距離項を持たないため、省略しています。力場の完全な再現や Thomas の RMC 実行結果の検証は含まれません。 [自由形式 DAT API](api/rmc_pot_dat_free.md)・[公式マニュアル](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)

**DAT を直接編集する場合**。`sample.cfg` に対応する `sample.top` を用意し、`[ GENERAL ]` に `FNC-TYPE = NONE` を設定します。次は力場型が `Si, Al, O_Si, O_Al, Na` の順にすべて現れる TOP の例です。`LJ-SIG-AMEAN` は距離パラメーター [Å] の算術平均、`LJ-EPS-GMEAN` は井戸の深さ [kJ/mol] の幾何平均に対応します。`SIGMA-OVERALLPOT` は結合・非結合に共通する重みで、例の `1.0` は使う計算に合わせて選びます。

```text
[ BPOT ]

[ NBPOT ]
NB-TYPE = LJ
NGR-TYPES = 5
CUTOFF-VDW_COUL = 12 12
LJ-SIG-AMEAN = 3.92 3.92 3.15 3.15 2.43
LJ-EPS-GMEAN = 2.51 2.72 0.64 0.64 0.67
SIGMA-OVERALLPOT = 1.0
LJ-POW = 12
1-4-SCALE-VDW_COUL = 1 1
```

結合・角度、型ごとの電荷、除外段数は `.top` 側に記載します。TOP の力場型が一部しか現れない場合は、`NGR-TYPES` と両方の LJ 列を、実際に現れる型の数と順序に揃えます。

## ReaxFF の設定

PuReMD 版と LAMMPS 版は別の実行ファイルです。どちらも中性の周期立方セル、
固定された原子数・原子型、交換移動なしの計算で使います。
`CHEMICAL-SYMBOLS` は CFG の型順にします。力場の相対パスは計算フォルダー
が基準で、重み σ の二乗の単位は kcal/mol です。
Python で入力を生成する場合は両版とも先に
`rmc_dat.init(use_free_format=True, prefer_existing=False)` と
`rmc_dat.set_element_info(config.element_info)` を呼びます。試料の実験・拘束、
距離・終了条件を指定して DAT を保存し、`python rmc.py` で起動します。
1回の計算では評価器を一つ選びます。

(reaxff-puremd)=
### PuReMD による ReaxFF

`config.yml` の `rmc_bin` に `rmcp_puremd_agc.exe` の絶対パスを指定します。
以下は `#003` 自由形式 DAT の `[GENERAL]` の抜粋です。

```text
PUREMD-REAXFF = 1
PUREMD-REAXFF-FILE = ffield
PUREMD-REAXFF-SIGMA = 0.10
PUREMD-REAXFF-TOTAL-CHARGE = 0
PUREMD-REAXFF-CHARGE-MODEL = QEQ
PUREMD-REAXFF-QEQ-FAILURE = STOP
PUREMD-REAXFF-DEBUG = 1
```

Python で生成する場合は `rmc_init.py` の `run_rmc_init()` に次を入れます。

```python
rmc_dat.set_puremd_potential(force_field="ffield", sigma=0.10, total_charge=0.0)
rmc_dat.set_puremd_charge_model("QEQ")
rmc_dat.set_puremd_qeq_failure("STOP")
rmc_dat.set_puremd_debug(True)
```

電荷モデルは `QEQ`（既定）、`EE`、`ACKS2` から力場に合わせて選びます。
この指定は `rmc-util` 0.2.12 と [RMC_POT PuReMD 版 v0.1.1](https://github.com/ohara-lab-su/rmcpot_relaxFF/releases/tag/v0.1.1)
以降で使えます。反復上限警告時は `STOP`、`RETRY`（一度再評価）、
`CONTINUE` を選べます。上記の評価器専用診断キーで
`PUREMD_TRIAL` を出します。既存の API が書く `USE-PUREMD` や
`PUREMD-FILE` などは対応する RMC_POT の入力別名です。

{ref}`電荷モデルと力場の条件 <puremd-charge-model-ja>` · [PuReMD 対応版の実装と原版からの復元](puremd.md)

(reaxff-lammps)=
### LAMMPS による ReaxFF

`rmc_bin` には `rmcp_lammps_agc.exe` の絶対パスを指定します。
自由形式 DAT の `[GENERAL]` に次を設定します。

```text
LAMMPS-REAXFF = 1
LAMMPS-REAXFF-FILE = ffield
LAMMPS-REAXFF-SIGMA = 0.10
LAMMPS-REAXFF-DEBUG = 1
```

Python の対応する指定は以下です（`rmc-util` 0.2.11 以降）。

```python
rmc_dat.set_lammps_potential(force_field="ffield", sigma=0.10)
rmc_dat.set_lammps_debug(True)
```

RMC_POT の LAMMPS 版は総電荷 0 e と `qeq/reaxff` を使います。
反復上限到達を排除できなければ停止します。
診断行は `LAMMPS_TRIAL` です。

(reaxff-standalone)=
## xreac による ReaxFF の静的評価

単一配置の評価は Python だけで実行できます。RMC の試行中に評価する場合は、`rmc_util` の常駐 worker を呼び出す RMC_POT の `rmc_util` 対応版を使います。 [xreac の選定・実装・再現手順](xreac.md)

`ReaxffPotential` は外部の標準 ReaxFF 係数ファイルと周期構造から、全系エネルギーと部分電荷を求めます。xreac v0.10.0 を、使用する Python 環境に [公式手順](https://github.com/hsulab/xreac#install) でインストールします。

```python
from rmc_util.potential_reaxff import ReaxffPotential

potential = ReaxffPotential(force_field_path)
energy, charges = potential.evaluate_cfg(
    cfg_path,
    element_info,
    total_charge=0.0,
)
```

`element_info` は原子系 CFG v3 の型番号順です。座標を直接渡す場合は `evaluate(symbols, positions, cell, total_charge=...)` を使います。原子ごとの元素名は座標行順、直交座標と実セルは Å、格子ベクトルは行単位です。戻り値は全系エネルギー [kcal/mol] と原子ごとの部分電荷 [e] です。

公式 xreac v0.10.0 の内部 API に依存するため、他の版では評価器の初期化時に停止します。直接評価と worker は同じ経路を使います。各配置で周期近接リストを作り直し、`EnergyModel.components()` で QEq を解き、エネルギー成分を合計します。力を求める逆微分は実行しません。

`rmc_util` は結合次数の σ・π・ππ ごとに両端の原子半径が正のペアだけを選び、べき乗と指数関数を評価します。無効な項によるオーバーフローを防ぎ、同じペアの他の項と非結合相互作用を維持します。電荷と全系エネルギーの有限性、総電荷の誤差（許容値 1×10⁻⁸ e）も確認します。 [ReaxFF 原論文](https://doi.org/10.1021/jp004368u) · [電荷平衡の原論文](https://doi.org/10.1021/j100161a070)

RMC_POT v2023.1 の `TABULATED` は距離依存の二体表を読み、`[ AENET ]` は AENET 専用の原子エネルギーを呼びます。ReaxFF の結合次数と電荷は周囲の配置にも依存します。対応版は初期配置を一度評価し、以後は距離検査に通った試行の全座標を送ります。返るのは全系エネルギーで、差は C++ 側で直前の受理値から計算します。 [公式マニュアル I.Q.1.3・I.Q.2](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)

(reaxff-worker)=
### 常駐プロセスの通信形式

対応版の RMC_POT が `python -X utf8 -m rmc_util.runners.reaxff_worker` を起動します。手動で別プロセスを起動する必要はありません。親プロセスは標準入力に JSON を改行区切りで送り、標準出力から1行ずつ応答を読みます。次は入力形式の例です。

```text
{"force_field_path":"/path/to/ffield","symbols":["Si","O"],"cell":[[20,0,0],[0,20,0],[0,0,20]],"total_charge":0.0}
{"positions":[[1.0,1.0,1.0],[2.6,1.0,1.0]]}
```

1. 最初の行で係数ファイルのパス、**原子1個につき1件**の元素名、3×3の実セル [Å]、系の総電荷 [e] を渡します。実セルは右手系で、各行が格子ベクトルです。係数ファイルを読み込んだ後に `{"status": "ready"}` が返ります。
2. 以後は1行につき1配置の全直交座標 [Å] を送ります。座標行の元素順と個数は起動時の指定に従います。応答の `energy_kcal_mol` に1セルの全系エネルギーが入ります。
3. 正常終了は標準入力を閉じます。不正な入力や評価失敗では `{"error": "エラー内容"}` を返し、終了コード1で止まります。診断出力は標準エラーです。

受理・棄却と `ΔU` の計算は親側の責務です。標準 RMC_POT v2023.1 からこのプロセスを呼ぶ接続は未実装です。
