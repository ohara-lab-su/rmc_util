#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""AO40 モデル1の 08_shik と同じ重み・拘束で PuReMD を使う。

このファイルを作業ディレクトリに rmc_init.py として置き、配布版 rmc.py
と config.yml を使う。初期 CFG は 08_shik/aaa0.cfg をコピーした aaa.cfg。
実験ファイルは外部散乱係数10列付きの SQ_AO40.txt。
"""

from typing import Any, Optional

from rmc_util.config import Config
from rmc_util.rmc_pot_dat import RmcPotDat


def run_rmc_init(
    config: Config,
    rmc_dat: Optional[RmcPotDat] = None,
    *,
    logger: Optional[Any] = None,
) -> bool:
    """外部散乱重みと PuReMD を使う自由形式 DAT を新規生成する。"""
    if rmc_dat is None:
        rmc_dat = RmcPotDat(config=config, logger=logger, auto_write=False)

    # PuReMD の選択キーと下の SNC を書くため、自由形式で新規作成する。
    rmc_dat.init(use_free_format=True, prefer_existing=False)

    # 周期セルの条件と試行設定はモデル1の 08_shik に揃える。
    elements = ["Si", "Al", "O", "Na"]
    rmc_dat.set_comment(
        "comment Si488 Al12 O1000 Na12 H-free zeolite; Si/Al=40; Na/Al=1",
    )
    rmc_dat.set_element_info(elements)
    rmc_dat.set_density(0.0570888006875)
    # Si–Si, Si–Al, Si–O, Si–Na, Al–Al, Al–O, Al–Na, O–O, O–Na, Na–Na。
    rmc_dat.set_cutoffs([2.1, 2.2, 1.5, 2.2, 2.2, 1.65, 2.2, 2.3, 1.9, 2.3])
    rmc_dat.set_maximum_moves([0.01, 0.01, 0.01, 0.01])
    rmc_dat.set_r_spacing(0.025)
    rmc_dat.set_xmax_used(1.0)
    rmc_dat.set_moveout_option(True)
    rmc_dat.set_swap_settings(0.0, 0)
    rmc_dat.set_num_atoms_per_move(1)
    rmc_dat.set_print_interval(5000)
    rmc_dat.set_time_and_save(15, 1)
    rmc_dat.set_thread_count(4)

    # X線1件。Q、S(Q) に続く10列は CFG の型順の部分散乱係数。
    rmc_dat.set_data_flags([0, 0, 1, 0])
    rmc_dat.set_exp_filename("SQ_AO40.txt")
    rmc_dat.set_exp_range(1, 588)
    rmc_dat.set_scale_factor(1.0)
    rmc_dat.set_sigma_factor(0.05)
    rmc_dat.set_xray_weights(number_of_types=len(elements))

    # 近接条件は (近接原子の型番号, 距離下限 Å, 距離上限 Å)。
    o_from_si = (3, 1.50, 1.85)
    o_from_al = (3, 1.55, 2.10)
    si_from_o = (1, 1.50, 1.85)
    al_from_o = (2, 1.55, 2.10)
    t_from_o = (si_from_o, al_from_o)

    # O–Si–O、O–Al–O、Si–O–Si、Si–O–Al の角度分布。
    angles = [
        (1, o_from_si, o_from_si, 109.47, 0.10, 0.10),
        (2, o_from_al, o_from_al, 109.47, 0.15, 0.15),
        (3, si_from_o, si_from_o, 143.0, 0.16, 0.10),
        (3, si_from_o, al_from_o, 138.0, 0.20, 0.20),
    ]
    for index, (center, first, second, degrees, width, sigma) in enumerate(angles):
        rmc_dat.set_angle_constraint(
            center,
            first,
            second,
            angle_degrees=degrees,
            distribution_width=width,
            dcosth=0.05,
            sigma=sigma,
            index=index,
        )

    # 第一近接の目標配位数と、Si・Al の第二近接制約。
    coordinations = [
        (1, (o_from_si,), 4),
        (2, (o_from_al,), 4),
        (3, t_from_o, 2),
    ]
    for index, (center, neighbors, count) in enumerate(coordinations):
        rmc_dat.set_coord_constraint(
            center,
            neighbors,
            [(count, 1.0, 0.01)],
            index=index,
        )

    for index, (center, first) in enumerate([(1, o_from_si), (2, o_from_al)]):
        atom_type, minimum, maximum = first
        rmc_dat.set_qn_constraint(
            center,
            atom_type,
            minimum,
            maximum,
            second_neighbors=t_from_o,
            coordination_number=4,
            fraction=1.0,
            sigma=0.03,
            index=index,
        )

    ############################################################
    # PuReMD ポテンシャル設定（開始）
    # 係数ファイルを作業ディレクトリに配置する。sigma と総電荷も DAT に書く。
    rmc_dat.set_puremd_potential(
        force_field="Zhang-2024-S3.ffield",
        sigma=0.10,
        total_charge=0.0,
    )
    # PuReMD ポテンシャル設定（終了）
    ############################################################

    rmc_dat.write()
    return True
