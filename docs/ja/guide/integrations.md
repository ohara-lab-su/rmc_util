# Packmol、VASP、RMC–DFT と連携する

| パッケージ | 担当 | この手順で渡す出力 |
| --- | --- | --- |
| `packmol-util` | 組成・密度・分子テンプレートから初期配置を作る | POSCAR、必要なら FNC |
| `rmc-util` | DAT・拘束を設定し RMC_POT を実行、結果を解析 | CFG、ログ、HST、フィットと部分 PCF |
| `vasp-util` | VASP の入力と実行・結果処理を扱う | INCAR、KPOINTS、POTCAR、VASP の CONTCAR |
| `rmc-dft` | POSCAR/CFG の受け渡しと交互実行、採番と再開を扱う | `logNN_rmc`、`logNN_dft`、次段階の構造 |

## Packmol から CFG・FNC へ

`packmol_util` のマニュアルにある PO₄ テンプレート例を、変換まで含む形で
示す。Packmol の実行ファイルを用意し、出力先に既存の POSCAR がある場合は
別の作業ディレクトリで準備する。`build()` は固定名の POSCAR と POSCAR.vasp
を作る。FNC があるときは、POSCAR の原子順と同じ順を使う。

```python
#!/usr/bin/env python
from x_logger import XLogger

from packmol_util.builder import AmorphousBuilder
from packmol_util.model import (
    write_single_atom_xyz,
    write_tetrahedral_unit_xyz,
    make_tetrahedral_unit_fnc_pairs,
)

from rmc_dft.util.poscar2cfg import poscar2cfg

logger = XLogger(log_level="info", logger_name="packmol_to_rmc")
write_single_atom_xyz("Li.xyz", "Li")
write_tetrahedral_unit_xyz(
    filename="PO4.xyz",
    center_element="P",
    vertex_element="O",
    center_vertex_distance=1.54,
    vertex_vertex_distance=2.515,
)

builder = AmorphousBuilder(
    symbols=["Li", "P", "O"],
    ratios=[3, 1, 4],
    total_atom_count=512,
    minimum_separation=1.5,
    number_density=0.09119,
)
builder.add_template("Li.xyz", 3 * builder.multiplier)
builder.add_template(
    "PO4.xyz",
    builder.multiplier,
    packing_radii={"P": 0.25, "O": 1.05},
    fnc_pairs_in_template=make_tetrahedral_unit_fnc_pairs(),
    fnc_distance_ranges={1: (1.45, 1.65), 2: (2.40, 2.65)},
    fnc_output_constraint_types=[1, 2],
)
builder.build("Li3PO4")
if not poscar2cfg("Li3PO4", poscar_name="POSCAR", logger=logger):
    raise RuntimeError("POSCAR to CFG conversion failed")
```

P–O の4対をタイプ1、O–O の6対をタイプ2として登録する。局所サイト番号と
出力 FNC の原子番号は 1 始まり。タイプは1から連続で選ぶ。
`packing_radii` は配置時の排除半径、`fnc_distance_ranges` は RMC 中の
拘束距離で、用途が異なる。`Li3PO4.cfg`、`Li3PO4.fnc`、散乱データを
同じ RMC 作業先に置く。`config.yml` の構造名と型順を合わせ、init で
`set_fnc_switch(1)` を選ぶ。RMC の密度・カットオフ・散乱係数は
試料と実験に合わせて別途指定する。

## RMC の CFG を VASP の入力にする

RMC の最終 `Li3PO4.cfg` から名前付きの Direct 形式 `Li3PO4.vasp` を生成する。
`element_info` を渡すと元素行が付く。VASP の計算ディレクトリにはそのファイルを
`POSCAR` として置く。以下では `vasp_util` のマニュアルと同じ公開クラスで
INCAR、KPOINTS、POTCAR を準備する。POTCAR の参照先は利用可能な配布物に変更する。

```python
#!/usr/bin/env python
from x_logger import XLogger

from rmc_util.util.cfg2poscar import cfg2poscar
from vasp_util import Config, VaspIncar, VaspKpoints, VaspPotcarBuilder

ELEMENTS = ["Li", "P", "O"]
POTENTIAL_DIRECTORY = "/path/to/potpaw_PBE.64"

logger = XLogger(log_level="info", logger_name="rmc_to_vasp")
if not cfg2poscar("Li3PO4", element_info=ELEMENTS, logger=logger):
    raise RuntimeError("CFG to VASP conversion failed")

config = Config()
incar = VaspIncar(config=config, logger=logger, auto_write=False)
incar.init()
incar.set_tag("IBRION", 2)
incar.set_tag("NSW", 100)
incar.set_tag("ISIF", 2)
incar.write()

kpoints = VaspKpoints(config=config, logger=logger, auto_write=False)
kpoints.set_mode("Monkhorst-Pack")
kpoints.set_grid(1, 1, 1)
kpoints.set_shift(0, 0, 0)
kpoints.write()

potcar = VaspPotcarBuilder(POTENTIAL_DIRECTORY, logger=logger)
if not potcar.build(ELEMENTS, poscar_name="POTCAR"):
    raise RuntimeError("POTCAR creation failed")
```

この例の `ISIF=2` はセルを固定して緩和する選択。カットオフ、スピン、
収束基準、k 点は試料に合わせて収束を確認する。VASP 実行後の CONTCAR を
単発で CFG に戻すときは、`rmc_dft.util.poscar2cfg.poscar2cfg("Li3PO4_relaxed",
poscar_name="CONTCAR")` を使える。元素記号・個数・座標を別々に並べ替えない。

## RMC と VASP を交互に実行する

`rmc_dft install run` で起動テンプレートを配置する。新規ランでは VASP5 形式の
`POSCAR0`、実験データ、INCAR・KPOINTS・POTCAR と必要な拘束を用意する。
以下は配布 `config.yml` で編集する主要項目の例。MPI やジョブ設定は配布設定の
該当箇所を実行環境に合わせる。

```yaml
cfg_name: Li3PO4
element_info: [Li, P, O]
rmc_exp_filename: Li3PO4.sq
rmc_bin: /path/to/rmcp.exe
dft_bin: /path/to/vasp_std
max_rmc_dft_loop: 3
auto_write: false
```

RMC 条件は作業先の `rmc_init.py` を使う。初回に DAT を作る場合は
[入力に合う初期化例](../tutorial/dat_cases.md)の設定順を使い、後続段階の
既存 DAT の部分変更には `init(prefer_existing=True)` と必要な setter を使う。
VASP 側もスクリプトで調整する場合は次の `rmc_vasp_init.py` を置く。
POTCAR は先の手順で元素順に用意する。

```python
#!/usr/bin/env python
from vasp_util import VaspIncar, VaspKpoints

CONTINUE_NUMBERED_INIT = False


def run_vasp_init(config, *, vasp_incar=None, vasp_kpoints=None, logger=None):
    """Configure the VASP relaxation stage for this calculation."""
    if vasp_incar is None:
        vasp_incar = VaspIncar(config=config, logger=logger, auto_write=False)
    vasp_incar.init()
    vasp_incar.set_tag("IBRION", 2)
    vasp_incar.set_tag("NSW", 100)
    vasp_incar.set_tag("ISIF", 2)
    vasp_incar.write()

    if vasp_kpoints is None:
        vasp_kpoints = VaspKpoints(config=config, logger=logger, auto_write=False)
    vasp_kpoints.set_mode("Monkhorst-Pack")
    vasp_kpoints.set_grid(1, 1, 1)
    vasp_kpoints.set_shift(0, 0, 0)
    vasp_kpoints.write()
```

```bash
python -m rmc_dft.runners.rmc_vasp_script
```

RMC–DFT が RMC の CFG を次の POSCAR に渡し、VASP の CONTCAR を次の CFG
に戻す。最新の `logNN_rmc` または `logNN_dft` と、次段階の構造の両方を確認して
再開する。既存 runner の `restart` は最新の採番から再開段階を選ぶ。
番号付き `rmc_init_N.py` と `rmc_vasp_init_N.py` は対応する段階の直前に読み込む。
`CONTINUE_NUMBERED_INIT=True` は後続の同種段階にも適用する。
初期化ファイルのソースはログに自動保存されないので、使った内容を別途管理する。

同じ Python プロセスで番号付き init を切り替えるときは、既にロードした
`RmcPotDat` を使う。形式を途中で切り替える場合は、新しい作業条件として入力と
対応するバイナリを揃える。手動順序では `rmc_vasp_script_sequence_dat.py` に
順序を書き、`python -m rmc_dft.runners.rmc_vasp_script_sequence` から起動する。

このページの例は、同梱の起動例と各モジュールの公開 API に基づく。
