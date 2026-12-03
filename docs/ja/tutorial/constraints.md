# 3. 自由形式の構造制約

以下は README の coordination / Qn 設定例です。自由形式を指定して初期化します。

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="sample", use_free_format=True)
rmc_dat.init(use_free_format=True, prefer_existing=False)
rmc_dat.set_element_info(["Si", "O"])
rmc_dat.set_coord_constraint(
    central_type=1,
    neighbors=[(2, 1.40, 1.90)],
    subconstraints=[(4, 1.0, 0.01)],
    index=0,
)
rmc_dat.set_qn_constraint(
    central_type=1,
    first_neighbor_type=2,
    first_neighbor_minimum=1.45,
    first_neighbor_maximum=1.80,
    second_neighbors=[(1, 1.45, 1.80)],
    coordination_number=4,
    fraction=1.0,
    sigma=0.04,
    index=0,
)
```

制約の物理的意味と RMC_POT の書式は [RMC 法・ファイル形式の解説](../reference/index.md) に分離しています。FNC は `RmcPotDatFnc`、topology は `RmcPotDatTop` を使用します。

[API: 自由形式](../api/rmc_pot_dat_free.md) / [FNC](../api/rmc_pot_dat_fnc.md) / [topology](../api/rmc_pot_dat_top.md)

## SNC / Qn：ネットワーク形成

SNC は単なる第一近接配位数とは異なり、中心原子―第一近接原子―第二近接原子の連結を評価します。`coordination_number` は条件を満たす第一近接原子の数、`fraction` は条件を満たす中心原子の目標割合（0～1）です。各 `index` は独立した `[ SNC ]` セクションに対応します。

```python
# SiO2: 1=Si, 2=O。Q5 / Q4 / Q3 を別々の SNC として設定
for index, coordination_number, fraction in [
    (0, 5, 0.002),
    (1, 4, 0.994),
    (2, 3, 0.004),
]:
    rmc_dat.set_qn_constraint(
        central_type=1,
        first_neighbor_type=2,
        first_neighbor_minimum=1.45,
        first_neighbor_maximum=1.80,
        second_neighbors=[(1, 1.45, 1.80)],
        coordination_number=coordination_number,
        fraction=fraction,
        sigma=0.04,
        index=index,
    )
```

```python
# ゼオライト: Si-O-(Si/Al) と Al-O-(Si/Al)
rmc_dat.set_qn_constraint(
    central_type=1,
    first_neighbor_type=3,
    first_neighbor_minimum=1.40,
    first_neighbor_maximum=1.90,
    second_neighbors=[(1, 1.40, 1.90), (2, 1.55, 2.10)],
    coordination_number=4,
    fraction=1.0,
    sigma=0.03,
    index=0,
)
rmc_dat.set_qn_constraint(
    central_type=2,
    first_neighbor_type=3,
    first_neighbor_minimum=1.55,
    first_neighbor_maximum=2.10,
    second_neighbors=[(1, 1.40, 1.90), (2, 1.55, 2.10)],
    coordination_number=4,
    fraction=1.0,
    sigma=0.03,
    index=1,
)
```

Al–O–Al の連結を SNC の第二近接候補から除外する場合は、Al 中心の `second_neighbors` を `[(1, 1.40, 1.90)]` とします。これは第二近接候補の指定であり、結合相手の個別原子番号を固定する FNC とは異なります。RMC_POT マニュアル I.O.2、自由形式 `[ SNC ]` を参照してください。

## ANNポテンシャル（自由形式）

```python
rmc_dat.set_aenet_potential(
    potentials=[
        (1, "Si.nn", "Si"),
        (2, "O.nn", "O"),
    ],
    sigma=1.0,
    aenet_step=1,
    write_atomic_energy=True,
)
```

`Si.nn` と `O.nn` は実行ディレクトリに配置します。RMC_POT 側には AENET 対応ビルドが必要です。`sigma` はANNエネルギー項の重みであり、実験データの誤差を直接表すものではありません。マニュアル I.Q.2 の ANN ポテンシャルの項目と対応します。

(classical-potential-options)=
## RMC_POT のポテンシャルを選ぶ

| 使う方法 | RMC_POT と `rmc_util` の対応 |
| --- | --- |
| **組み込みの古典ポテンシャル** | `[ BPOT ]` と TOP/ITP で調和結合・角度、周期・調和・Ryckaert–Bellemans 二面角を指定できます。`[ NBPOT ] / NB-TYPE = LJ` は Lennard–Jones と Coulomb、近接対の除外・1–4 相互作用を扱います。`rmc_util` では `RmcPotDatTop`、`set_fnc_switch(4)`、`set_lj_potential()` を使います。 [RMC_POT 原論文](https://doi.org/10.1002/jcc.23058)・[公式マニュアル I.Q.1.1–1.2](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf) |
| **外部文献の係数を標準項に割り当てる** | [Thomas の入力例](#thomas-zeolite)は、文献の係数と確認済み結合を標準の TOP と LJ/Coulomb 入力に変換します。既知の結合を保つ骨格緩和に使います。 |
| **任意の有限範囲の二体距離表** | `[ NBPOT ] / NB-TYPE = TABULATED` に等間隔の距離–エネルギー表を指定します。[SHIK の例](#shik-zeolite)には表を評価するクラスがあります。既存の表は `set_pair_potential(partials=...)`、Python で評価済みの点列は `tables=` で登録できます。他の解析式も、各元素対で距離だけに依存する範囲なら同じ形式で渡せます。 |
| **学習済み AENET** | `[ AENET ]` の設定を `set_aenet_potential()` で準備できます。モデルの学習は外部で行い、AENET 対応ビルドで評価します。この入力経路は古典ポテンシャルと排他的です。 [Artrith と Urban (2016)](https://doi.org/10.1016/j.commatsci.2015.11.047) |

`set_lj_potential()` が生成するのは、原子型別の LJ の距離パラメーターと井戸の深さから混合する入力です。RMC_POT は `LJ-C6-EACH` と `LJ-CPOW-EACH` によるペア別係数の直接入力も受け付けますが、このメソッドにはそれらを指定する引数がありません。 [v2023.1 のソース、`RunParams.cpp` 6628–6632 行](https://www.szfki.hu/~nphys/rmc%2B%2B/downloads.html)

標準 LJ と外部表は `NB-TYPE` の別の選択肢です。v2023.1 の外部表には結合近傍の除外が適用されないため、`rmc_util` の表入力は `[ BPOT ]` との併用を受け付けません。三体角度、分極、反応性結合次数、周期静電和は単一の距離表では表現できません。標準の結合・角度などで置き換えられる項は、元の力場の項と単位を個別に照合します。 [公式マニュアル I.Q.1.3・II.I](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)

(shik-zeolite)=
## 古典ポテンシャル SHIK（自由形式）

**骨格の結合相手を固定せず、酸化物ガラスや融体を扱うときに選びます。** SHIK は距離だけで決まる Buckingham 型短距離項・短距離反発・Wolf 型静電項を組み合わせます。配布の生成クラスが対応するのは Na–Si–Al–O の4元素です。結晶性ゼオライトの骨格や細孔に使う場合は別途検証が必要です。 [SHIK 原論文](https://doi.org/10.1063/1.5079663)

配布版 `rmc_init.py` の「古典ポテンシャル」欄に、SHIK の外部表を使う設定例があります。既存の初期構造と計算条件を使い、自由形式 `.dat` の `CHEMICAL-SYMBOLS` を `.cfg` の原子種順（この例では Si、Al、O、Na）に合わせます。`FNC-TYPE = NONE` の原子系を使い、`[ BPOT ]` と `[ AENET ]` は外します。配布例を編集する場合は SiO₂ 用の AENET 設定の呼び出しもコメントアウトします。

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

新規計算では `rmc_dat.init(use_free_format=True, prefer_existing=False)` を指定します。`rmc_init.py` が DAT を新規生成し、`set_pair_potential(tables=...)` が表を出力します。`CHEMICAL-SYMBOLS` が未設定なら、`config.yml` の `element_info` に記載した CFG の原子種順でキーとペア参照を書きます。`tabulate()` は既存スクリプト向けの互換名です。

保存済みの DAT と表を使う継続計算では `prefer_existing=True` を指定します。要求した表ポテンシャルの設定が保存済みの `[ NBPOT ]` と一致し、参照表が揃っていればそれを使います。設定の欠損・不一致や、参照表の欠損・空ファイルはエラーになります。この場合、既存の表を自動生成で補いません。

### SHIK の表とカットオフ

原論文の第 2.1 節では短距離項を 8 Å、Wolf 型静電項を 10 Å で打ち切ります。配布例の `cutoff=shik.cutoff` は `CUTOFF-TAB = 10` を出力し、SHIK 表の終点と揃えます。DAT 側だけを 8 Å に下げると、表に残っている 8–10 Å の Wolf 型静電項が評価から外れます。10 Å より大きく指定しても、既存の表で使える距離は 10 Å までです。Wolf 項の作用範囲を変える場合は、式 (2) の打ち切り距離を変えて表を再生成し、`CUTOFF-TAB` にも同じ距離を指定します。散乱側の距離範囲は `XMAX-FACTOR` で指定します。 [SHIK 原論文](https://doi.org/10.1063/1.5079663)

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

(thomas-zeolite)=
## 古典ポテンシャル Thomas（自由形式）

**既知の周期結合を保ちながら、四面体と架橋角を緩和したいときに選びます。** Thomas らは結合・角度・Urey–Bradley 項を持つ柔軟骨格と LJ＋Coulomb を使い、FAU の格子定数の Si/Al 依存性を MD と実験で比較しました。高シリカ FAU の格子定数の検証はありますが、任意の骨格型や細孔開口の再現を保証する結果ではありません。力場に結合リストを渡すため、未知の連結を探索する用途には制約があります。 [Thomas, Nag, Yadav, Uniyal, Uma, Subramanian (2020), §2・Table 3](https://doi.org/10.1016/j.micromeso.2020.110119)

`potential_thomas.ThomasPotential` は式 (1) の調和結合・角度、式 (2) の LJ＋Coulomb、式 (3)–(4) と表 1–2 の係数・組成関係を使います。酸素は結合相手により Si–O–Si（−0.750 e）と Si–O–Al（−0.925 e）に分け、Na は +1.00 e です。T の四配位、O の二架橋、Al–O–Al を含まないこと、Na と Al の原子数が等しいことを入力で確認します。CFG の散乱元素型はそのまま使い、酸素2型は TOP の力場型として区別します。RMC_POT の調和項の `1/2` と TOP の距離単位（nm）に合わせて係数を変換します。 [Thomas らの式と表](https://doi.org/10.1016/j.micromeso.2020.110119)

配布版 `rmc_init.py` の Thomas 節を選びます。新規計算では自由形式 DAT を初期化し、AENET や表ポテンシャルの例を併用しません。CFG 全原子の元素列 `elements` と、確認済みの周期 T–O 原子番号対（1 始まり）の配列 `bonds` を `thomas_network.json` に用意します。計算で使う全ポテンシャルの重み `thomas_potential_sigma` を `config.yml` に明記します。

```python
from rmc_util.potential_thomas import ThomasPotential

potential = ThomasPotential.from_file("thomas_network.json")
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

`make_potential()` はメモリ上で TOP と LJ 設定を組み立てます。TOP の保存は `write()` で明示し、すでに同名 TOP がある場合は新規の生成を拒否します。配布例の 12 Å、1–2/1–3 除外、Lorentz–Berthelot は初回比較の条件です。原著の非結合の全設定は本文だけでは確定できず、v2023.1 の角度入力は Urey–Bradley 距離項を持たないため、省略しています。力場の完全な再現や Thomas の RMC 実行結果の検証は含まれません。 [自由形式 DAT API](../api/rmc_pot_dat_free.md)・[公式マニュアル](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)
