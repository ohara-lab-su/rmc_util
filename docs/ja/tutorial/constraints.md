# 3. 自由形式の構造制約

角度・第一近接配位数の設定は [固定・自由 DAT と Python の例](input_editing.md#geometry-dat)、FNC と TOP は [距離拘束とトポロジーの切替](input_editing.md#fnc-top-settings) を参照してください。

(snc-dat)=

## SNC / Qn：ネットワーク形成

[ビルドガイド](../guide/installation.md#rmc-pot-build-options)の Qn / SNC 用実行ファイルと自由形式 DAT を使います。次は SiO₂ の配布例にある Q4 の直接編集です。Q5、Q3 も指定する場合は `[ SNC ]` を別々に追加し、それぞれ `5 0.002 0.04`、`3 0.004 0.04` を `COORDNUM_FRACT_SIGMA` に書きます。

```text
[ SNC ]
CTYPE_FTYPE_FROM_TO = 1 2 1.45 1.80
STYPE_FROM_TO = 1 1.45 1.80
COORDNUM_FRACT_SIGMA = 4 0.994 0.04
```

最初のレコードは中心型、第一近接型、距離の下限・上限 [Å] です。 `STYPE_FROM_TO` は第二近接の型と距離の範囲を表し、Si、Al の両方を候補とする場合は型ごとに記述します。

SNC は単なる第一近接配位数とは異なり、中心原子―第一近接原子―第二近接原子の連結を評価します。`coordination_number` は条件を満たす第一近接原子の数、`fraction` は条件を満たす中心原子の目標割合（0～1）です。各 `index` は独立した `[ SNC ]` セクションに対応します。

以下の SiO₂ とゼオライトは独立した例です。各試料の CFG と自由形式 DAT を用意します。
既存の SNC は同じ番号だけが置換されます。全件を入れ替える場合に限り、
最初の `set_qn_constraint()` の前に `rmc_dat.initialize_qn_constraints()` で消去します。

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="sample", auto_write=False)
rmc_dat.init(use_free_format=True)
rmc_dat.set_element_info(["Si", "O"])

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
rmc_dat.write()
```

ゼオライトには、型順が Si、Al、O、Na の別の入力を使います。型3が O です。

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="zeolite", auto_write=False)
rmc_dat.init(use_free_format=True)
rmc_dat.set_element_info(["Si", "Al", "O", "Na"])

# ゼオライトの Si-O-(Si/Al) と Al-O-(Si/Al)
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
rmc_dat.write()
```

Al–O–Al の連結を SNC の第二近接候補から除外する場合は、Al 中心の `second_neighbors` を `[(1, 1.40, 1.90)]` とします。これは第二近接候補の指定であり、結合相手の個別原子番号を固定する FNC とは異なります。RMC_POT マニュアル I.O.2、自由形式 `[ SNC ]` を参照してください。

(aenet-dat)=

(ann-input)=
## ANNポテンシャル（自由形式）

以下は Si、O の2型を使う別の入力例です。対応する自由形式 DAT を開き、保存前に設定します。
次の自由 DAT は下の Python 呼び出しと同じ設定です。型番号は1始まりで `CHEMICAL-SYMBOLS` および CFG の順に合わせます。`CUTOFF-AENET` を省略すると学習済みモデルのカットオフを使います。固定形式にはこの入力セクションがありません。

```text
[ AENET ]
IND_ANN-FILE_TYPE-NAME = 1 Si.nn Si
IND_ANN-FILE_TYPE-NAME = 2 O.nn O
WRITE-ATOMIC-ENERGY = 1
AENET-STEP = 1
SIGMA = 1.0
```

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
rmc_dat.write()
```

`Si.nn` と `O.nn` は実行ディレクトリに配置します。RMC_POT 側には AENET 対応ビルドが必要です。`sigma` はANNエネルギー項の重みであり、実験データの誤差を直接表すものではありません。マニュアル I.Q.2 の ANN ポテンシャルの項目と対応します。

<a id="classical-potential-options"></a>
<a id="shik-zeolite"></a>
<a id="thomas-zeolite"></a>

## 古典ポテンシャル

[古典ポテンシャル](../potentials.md) に、RMC_POT 標準項と外部表の入力をまとめています。配布版 `rmc_init.py` の例は {ref}`SHIK <shik-zeolite>` と {ref}`Thomas <thomas-zeolite>` を参照してください。
