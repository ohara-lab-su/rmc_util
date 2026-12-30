#!/usr/bin/env python
"""
K.NAKADA, kengo.nakada@gmail.com

RMC_POT の計算条件を設定する配布用テンプレート。
単独実行の rmc.py や RMC-DFT の呼び出し側から run_rmc_init() を利用する。
"""

from typing import Any, Dict, List, Optional, Union, Tuple, Callable, Sequence
import os
import argparse
import sys
import shutil
import re

from rmc_util.config import Config
from rmc_util import (
    RmcPot,
    RmcPotLog,
    RmcPotDat,  # fixed-format *.dat
    RmcPotFit,
    RmcPotHst,
    RmcPotPpcf,
)

# from rmc_dft.util import poscar2cfg
from rmc_util.util import poscar2cfg

# from rmc_dft.util import next_log_dir_name as next_log_dir_name
from x_logger import XLogger

# ---------------------------------------------------------
# rmc_init_N.py として使用した場合:
# True  : 次の RMC run でもこの init_N.py を再読込して使用する
# False : 次の RMC run では通常の rmc_init.py に戻る
CONTINUE_NUMBERED_INIT = False
# ---------------------------------------------------------


def run_rmc_init(
    config: Config,  # DAT の名前と、新規 DAT に使う初期値。
    rmc_dat: Optional[
        RmcPotDat
    ] = None,  # 呼び出し側の編集用インスタンス。省略時はここで作る。
    *,
    use_free_format: bool = False,  # 新規 DAT の形式。False: 固定、True: 自由。
    logger: Optional[Any] = None,  # 呼び出し側とログを共有する場合に渡す。
) -> bool:
    """作業ディレクトリの RMC_POT 入力に計算条件を適用する。

    新規作成の既定は固定形式で、CFG の型順が Si、Al、O、Na の
    ゼオライトの X 線データ1件を前提とする。POSCAR から作った CFG では、元の POSCAR の元素ブロック順に
    元素記号、部分順の cutoff、移動幅、実験データの重み列を揃える。
    既存 DAT を使う場合は、先頭の既存 DAT 用ブロックを選ぶ。
    """
    if logger is None:
        logger = XLogger()

    if rmc_dat is None:
        rmc_dat = RmcPotDat(
            config=config,
            logger=logger,
            auto_write=config.auto_write,
        )

    # ---------------------------------------------------------
    # 既存 DAT を使う。ファイルが用意済みの場合に init() と return を有効にする。
    # 固定・自由の判定と未指定の設定値は既存ファイルに従う。
    # rmc_dat.init()
    # 既存値を変更するときだけ、対象の setter と write() を有効にする。
    # rmc_dat.set_time_and_save(15, 1)  # 計算時間 15 分、保存間隔 1 分。
    # 既存の自由 DAT で SHIK を切り替える場合は、下の SHIK の呼び出しの
    # 片方をここで使い、config.yml の rmc_bin も対応する行へ切り替える。
    # 表形式から LAMMPS に切り替える場合は、既存表を確認して replace_tabulated=True を渡す。
    # rmc_dat.write()
    # return True  # 下の新規作成と、試料例の値による上書きを避ける。
    # ---------------------------------------------------------

    # ************ 新規 DAT の作成 ************
    # 新規作成は Config の初期値から始める。下の setter で明示した値が優先される。
    # 通常は固定形式。SNC/Qn、AENET、PuReMD、散乱重みの内部計算などを使う場合は、
    # use_free_format=use_free_format の行をコメントアウトし、True の行を有効にする。
    # 続いて使う機能の設定欄を有効にし、機能に合う rmc_bin を config.yml で選ぶ。
    rmc_dat.init(
        use_free_format=use_free_format,  # 既定値 False で固定形式。
        # use_free_format=True,  # 自由形式が必要な機能を使うときだけ。
        prefer_existing=False,  # 既存 DAT があれば .bak_init に退避して作り直す。
    )

    ######################################
    # パラメーター調整

    ###################################
    # 1 行目のコメント（系名）を設定する
    # rmc_dat.set_comment("comment FeSiB")
    # rmc_dat.set_comment("comment Li3PO4")

    # --- SiO2 ---
    # rmc_dat.set_comment("comment SiO2 ANN")
    # rmc_dat.set_comment("comment SiO2 type-A")

    # --- Zeolite: Si488 Al12 O1000 Na12, Si/Al=40, Na/Al=1 ---
    rmc_dat.set_comment(
        "comment Si488 Al12 O1000 Na12 H-free zeolite; Si/Al=40; Na/Al=1",
    )

    # rmc_dat.set_comment("comment LiSPC")

    ###################################
    # 新規 DAT の数密度は config.yml の number_density_A3 が初期値。以下の set_density() を優先する。
    # 2 行目：number density（数密度）を設定する
    #
    # **** 非周期例を使う場合は次の行をコメントアウトし、非周期ブロックで球の数密度を設定する。****
    #

    # --- FeSiB
    # rmc_dat.set_density(0.0915)
    # rmc_dat.set_density(0.09119)
    # rmc_dat.set_density(0.0912)

    # --- Li3PO4
    # rmc_dat.set_density(0.0772877)

    # --- SiO2 製法A1 mass_density_g_cm3 = 2.214  # SiO2製法A: S1（CFGと整合確認）
    # rmc_dat.set_density(0.0665715652)

    # --- Zeolite: Si488 Al12 O1000 Na12, cubic a=29.8080539703 A ---
    rmc_dat.set_density(0.0570880440)

    # --- LiSPC
    # rmc_dat.set_density(0.0453277972)

    # --- 非周期の数密度 [Å⁻³] ---
    # 下の set_sphere_radius() で球半径を設定すると、密度も同時に書かれる。
    # DAT に半径が設定済みで、密度だけをその半径から計算し直す場合の例。
    # rmc_dat.set_density_from_sphere_radius(25.0)
    # 球の数密度を明示する場合は、同じ半径・原子数で求めた値を使う。
    # 半径も同時に設定する場合は、次の行を下の set_sphere_radius() の直後へ移して有効にする。
    # rmc_dat.set_density(0.082337855)  # 半径 25 Å、5389 原子の場合。

    ###################################
    # 3 行目：cut offs（各原子種ペアのカットオフ距離）を設定する
    # rmc_dat.set_cutoffs([2.3, 2.1, 2.0, 2.3, 2.1, 2.0])
    # ---- FeSiB
    # 11(Fe-Fe) 2.45-2.55
    # 12(Fe-Si) 2.35-2.45
    # 13(Fe-B)  2.05-2.15
    # 22(Si-Si) 2.35-2.50
    # 23(Si-B)  2.0-2.1
    # 33(B-B)   1.7-1.9
    # rmc_dat.set_cutoffs([2.2, 1.9, 1.75, 1.8, 1.75, 1.5])
    # rmc_dat.set_cutoffs([2.1, 1.9, 1.75, 1.8, 1.75, 1.5])
    # rmc_dat.set_cutoffs([2.2, 2.2, 1.95, 1.8, 1.8, 2.8]) # 2026.02.16
    # rmc_dat.set_cutoffs([2.4, 2.3, 2.1, 2.0, 2.4, 1.7])
    # rmc_dat.set_cutoffs([2.2, 2.1, 1.75, 2.3, 1.6, 1.6])

    # --- Li3PO4 (test)
    # rmc_dat.set_cutoffs([2.4, 2.3, 2.1, 2.0, 2.4, 1.7])
    # rmc_dat.set_cutoffs(
    #     [
    #         1.8,  # Li-Li
    #         2.0,  # Li-P
    #         1.7,  # Li-O
    #         2.5,  # P-P
    #         1.3,  # P-O
    #         2.0,  # O-O
    #     ]
    # )

    # --- SiO2 (test)
    # peak Si-Si:2.7-2.70, Si-O:1.5-1.55, O-O: 2.3-2.4
    # rmc_dat.set_cutoffs([2.40, 1.25, 2.10])  # Si-Si, Si-O, O-O
    # rmc_dat.set_cutoffs([1.0, 1.0, 1.0])  # Si-Si, Si-O, O-O
    # rmc_dat.set_cutoffs([1.9, 1.1, 1.9])  # Si-Si, Si-O, O-O
    # rmc_dat.set_cutoffs(
    #     [1.9, 1.4, 1.9]
    # )  # Si-Si, Si-O, O-O  # trial: Si-O cutoff 1.1 -> 1.4

    # --- Zeolite ---
    # partial order:
    # Si-Si, Si-Al, Si-O, Si-Na, Al-Al, Al-O, Al-Na, O-O, O-Na, Na-Na
    rmc_dat.set_cutoffs(
        [
            2.10,  # Si-Si
            2.20,  # Si-Al
            1.35,  # Si-O
            2.20,  # Si-Na
            2.20,  # Al-Al
            1.50,  # Al-O
            2.20,  # Al-Na
            2.00,  # O-O
            1.90,  # O-Na
            2.30,  # Na-Na
        ],
    )

    # ---- Li,S,P,C
    # rmc_dat.set_cutoffs(
    #     [
    #         1.80,  # Li-Li
    #         1.80,  # Li-S
    #         1.80,  # Li-P
    #         1.70,  # Li-C
    #         1.80,  # S-S
    #         1.75,  # S-P
    #         1.60,  # S-C
    #         1.80,  # P-P
    #         1.60,  # P-C
    #         1.30,  # C-C
    #     ],
    # )

    ###################################
    # 4 行目：maximum moves（1 回の移動での最大変位量）を設定する
    # --- FeSiB, Li3PO4
    # rmc_dat.set_maximum_moves([0.1, 0.1, 0.1])
    # rmc_dat.set_maximum_moves([0.1, 0.1, 0.1])
    # rmc_dat.set_maximum_moves([0.05, 0.01, 0.01])
    # rmc_dat.set_maximum_moves([0.05, 0.01, 0.01])  # 2026.02.16
    # rmc_dat.set_maximum_moves([0.01, 0.01, 0.01])  # 2026.02.16

    # --- SiO2
    # rmc_dat.set_maximum_moves([0.01, 0.01])

    # --- Zeolite: Si, Al, O, Na ---
    rmc_dat.set_maximum_moves(
        [
            0.01,  # Si
            0.01,  # Al
            0.01,  # O
            0.01,  # Na
        ],
    )

    # -- LiSPC
    # rmc_dat.set_maximum_moves(
    #     [
    #         0.01,  # Li
    #         0.01,  # S
    #         0.01,  # P
    #         0.01,  # C
    #     ],
    # )

    ###################################
    # 14 (温度因子)
    # σ（実験データの許容誤差の標準偏差）
    #    小さいほど「ズレ」を許さず、結果的により厳しくフィットさせようとする。
    # rmc_dat.set_sigma_factor(5e-4)
    # rmc_dat.set_sigma_factor(1e-5)
    # rmc_dat.set_sigma_factor(1e-2)  # 2026.02.16
    # rmc_dat.set_sigma_factor(1e-7)
    rmc_dat.set_sigma_factor(0.05)

    ###################################
    # 6行目: moveout を認めるかどうか？
    # カットオフ以下の位置での原子の存在を排除するか？認めるか？
    rmc_dat.set_moveout_option(True)
    # rmc_dat.set_moveout_option(
    #     False
    # )  # trial: cutoff を通常の hard-sphere 条件として評価

    ###################################
    # 9行目
    # 計算時間と構造をsaveするステップ間隔
    # rmc_dat.set_time_and_save(0.5, 0.5)
    # rmc_dat.set_time_and_save(5, 1)
    rmc_dat.set_time_and_save(15, 1)
    # rmc_dat.set_time_and_save(30, 1)
    # rmc_dat.set_time_and_save(60, 1)
    # rmc_dat.set_time_and_save(120, 1)
    # rmc_dat.set_time_and_save(360, 1)
    # rmc_dat.set_time_and_save(480, 1)
    # rmc_dat.set_time_and_save(720, 1)

    ###################################
    # 12 (データ範囲)
    # ---- FeSiB
    # rmc_dat.set_exp_range(1, 1091, auto_write=True)
    # rmc_dat.set_exp_range(50, 1091)  # 2026.02.16
    # rmc_dat.set_exp_range(85, 1091)  # 2026.02.16
    # ---- Li3PO4
    # rmc_dat.set_exp_range(85, 771)
    # ---- SQ_AO40.txt の比較に使う 1〜588 点（ファイル全体は 1388 点）
    # SiO2,type-A でも同じ点範囲の例。使う実験データに合わせて変更する。
    rmc_dat.set_exp_range(1, 588)
    # ---- Ni3Fe1_08W.xsq の全1065点
    # rmc_dat.set_exp_range(1, 1065)
    # ---- LiSPC
    # rmc_dat.set_exp_range(50, 1092)

    ###################################
    # 5 行目：r spacing を設定する(動径のビン幅)
    # rのステップ(Δr)
    # **** 非周期例を使う場合は次の行をコメントアウトし、非周期ブロックで球半径に合うビン幅を設定する ***
    rmc_dat.set_r_spacing(0.025)

    # --- 非周期のヒストグラム ---
    # 半径 25 Å、ビンシフト 0 の例。ビン幅 0.1 Å で 250 ビン。
    # rmc_dat.set_r_spacing(0.1)
    # rmc_dat.set_initial_bin_shift(0)
    # rmc_dat.set_xmax_used(0.5)  # RMC_POT v2023.1 の非周期計算で使う値。

    # ************ 新規の非周期 DAT ************
    # config.yml の rmc_bin には make NOPER=0 で作成した非周期版を指定する。
    # この設定例は X 線データ1件用。実験0件の公式固定例は本体を直接起動する。
    # 固定・自由とも球半径 [Å] を指定する。recentre=True で初期配置を中心に寄せる。
    # CFG の原子数とこの半径から求めた数密度も一緒に DAT へ書く。
    # 球外に原子があると、RMC_POT は半径を保ち、全原子の座標を一律に縮める。
    # rmc_dat.set_sphere_radius(25.0, recentre=False)

    ###################################
    # 10 行目：データセット件数（g(r), neutron, x-ray, EXAFS）を設定する
    # 固定形式では、件数を変える場合に対応する実験レコードも編集する。
    rmc_dat.set_data_flags([0, 0, 1, 0])

    ###################################
    # 実験データファイル名（11 行目）を設定する
    # 配布 config.yml は Si、Al、O、Na の SQ_AO40.txt を参照する。
    # 固定形式の X 線入力では Q、S(Q) に原子対ごとの重み列が続く。
    # ここでファイル名を明示すると config.yml の値より優先される。
    # rmc_dat.set_exp_filename(config.rmc_exp_filename)
    # rmc_dat.set_exp_filename("ascast.xsq")
    # rmc_dat.set_exp_filename("HB1M_250_251224.xsq")
    # rmc_dat.set_exp_filename("as_cast_0305.xsq")

    # --- Ni、Fe 順の X 線データ ---
    # rmc_dat.set_exp_filename("Ni3Fe1_08W.xsq")
    #
    # 別のファイルが Q、実験値、Fe–Fe、Ni–Fe、Ni–Ni の順なら、次の例で並べ替える。
    # rmc_dat.set_exp_filename("reversed.xsq", columns=(1, 2, 5, 4, 3))

    # **** 指定済みのファイルの右列をどう使うか ****
    # 固定形式では RMC_POT が右列を読む。次の呼び出しで重み列を検証・並べ替えできる。
    # set_exp_filename(columns=...) で並べ替えた場合は、並べ替え後の列を使う。
    # rmc_dat.set_xray_weights()  # その時点の右列を、さらに並べ替えずに使う。
    # rmc_dat.set_xray_weights(weight_columns=(3, 2, 1))  # その時点の右3列を逆順にする。
    #
    # set_calculated_xray_weights() は自由形式専用。引数 True は自動計算、False は右列の読み込み。
    # この呼び出しは計算方法を選ぶ設定。係数の計算は RMC_POT の実行時に行われる。
    # set_xray_weights() で右列の係数を指定済みでも、True で自動計算に切り替わる。
    # rmc_dat.set_calculated_xray_weights(True)

    # --- X 線実験値の基準 ---
    # rmc_dat.set_scale_factor(1.0)  # 第2列が S(Q) なら1を引く。S(Q)-1 なら0を指定する。

    ###################################
    # swap
    # rmc_dat.set_swap_settings(0.0, 0)
    # ---- SiO2
    # Si-Si, Si-O, O-O
    # 自由形式の setter では割合を小数で設定できる。
    # rmc_dat.set_swap_settings(0.1, 1)  # trial: 10% of moves are Si-O swaps
    rmc_dat.set_swap_settings(0, 0)  # COORD trial: swap disabled

    # ------------------------------------------------------------------
    # FNC / topology を使用する場合だけ、次のどちらかを有効にする。
    # 非周期計算では FNC / topology を有効にしない。
    # ------------------------------------------------------------------
    # 新規テンプレートでは固定形式の FNC スイッチは 0。
    # 自由形式の初期値は FNC-TYPE=NONE で、[ BPOT ] も作成されない。
    #
    # aaa.fnc を使用する場合:
    # 自由形式では FNC-TYPE = MOVE_IN を出力する。
    # rmc_dat.set_fnc_switch(3)
    #
    # aaa.top を使用する場合:
    # rmc_dat.set_fnc_switch(4)

    # ------------------------------------------------------------------
    # FNC ファイルの距離範囲を RMC 実行前に変更する。
    #   固定フォーマットで FNC/TOP を用いたときの FNC/TOP の値設定
    # ------------------------------------------------------------------
    # 作成時は、packmol_util つかっていたらそれで、初期設定はされている
    # その値を、rmc するときに rmc 毎に変えるなどするには、
    # ペア指定は変えず、constraint type ごとの rmin/rmax だけを書き換える。

    # rmc_dat.set_fnc_distance_ranges(
    #     {
    #         # 1: (1.24, 1.37),  # P-O
    #         # 2: (2.02, 2.25),  # O-O
    #         # 1: (1.20, 1.45),  # P-O
    #         1: (1.20, 1.8),  # P-O
    #     }
    # )

    # 初期化した DAT の形式を使う。v0.2.21 以前は同名のプロパティで返す。
    if isinstance(type(rmc_dat).is_free_format, property):
        free_format = rmc_dat.is_free_format
    else:
        free_format = rmc_dat.is_free_format()

    # 自由形式を選んだ場合は、元素記号を CFG の原子型順で指定する。
    if free_format:
        # element
        # element_info = config.element_info
        # rmc_dat.set_element_info(element_info)

        # --- SiO2 ---
        # rmc_dat.set_element_info(["Si", "O"])

        # --- Zeolite: RMC type order 1=Si, 2=Al, 3=O, 4=Na ---
        rmc_dat.set_element_info(["Si", "Al", "O", "Na"])

        # --- 周期系 SiO2: AENET ANN ポテンシャル ---
        # SiO2 の設定と自由形式を選び、AENET 対応の実行ファイルを指定して有効にする。
        # 非周期版は AENET と併用できないので、非周期例ではこの呼び出しを外す。
        # RMCの原子タイプ番号: 1=Si、2=O（CFGの順序と一致させる）。
        # Si.nn / O.nn はRMC実行ディレクトリに配置する。
        # aenetの学習で生成したモデルを使用し、RMC_POTは_AENET付きでビルドする。
        # CUTOFF-AENETは省略し、NNファイルに記録された学習時の値を使用する。
        # SIGMAはRMCのχ²に対するANNエネルギー項の重み。要調整。
        # rmc_dat.set_aenet_potential(
        #     potentials=[
        #         (1, "Si.nn", "Si"),
        #         (2, "O.nn", "O"),
        #     ],
        #     sigma=1.0,
        #     aenet_step=1,
        #     write_atomic_energy=True,
        # )

        # HST
        rmc_dat.set_history_buffer_size(200)
        # SAVE (固定フォーマットからの互換メソッドの方でセットされるのでなくてもいい)
        # HST-STEP-FACTOR は独立した時間ではなく、SAVE-TIME を基準にした倍率
        # rmc_dat.set_display_update_interval(1)

    # ------------------------------------------------------------------
    # 古典ポテンシャル
    # 非周期計算では以下のポテンシャルを有効にしない。
    #   SHIK: rmc_util の二体表、または LAMMPS の shik/wolf を選ぶ。
    #   Thomas: 論文係数を [ NBPOT ] / NB-TYPE = LJ と [ BPOT ] / TOP に渡す。
    #   PuReMD: [ GENERAL ] の USE-PUREMD で対応版の全系 ReaxFF を選ぶ。
    # ------------------------------------------------------------------
    # --- 周期原子系: PuReMD による ReaxFF ---
    # 上の init() で自由形式を選び、CFG 型順で元素記号を設定する。
    # FNC-TYPE = NONE、swap 無効の周期立方セルを使う。
    # この例を選ぶときは AENET、SHIK、Thomas のポテンシャル設定を外す。
    # config.yml の rmc_bin に USE-PUREMD 対応版の絶対パスを指定する。
    # ReaxFF は RMC_POT の C++ が PuReMD の C API で評価する。
    # [ GENERAL ] に PuReMD の選択、係数ファイル、正の重み、総電荷 0 e を書く。
    # 係数ファイルの相対パスは作業ディレクトリが起点になる。
    # rmc.py で PUREMD_TRIAL を保存する場合は WRITE-LOG = 0。
    # rmc_dat.set_puremd_potential(
    #     force_field="Zhang-2024-S3.ffield",
    #     sigma=0.10,
    #     total_charge=0.0,
    # )

    # --- Zeolite: SHIK（周期系、以下のどちらか一方を選ぶ）---
    # FNC、swap、AENET、他の力場を無効にする。
    # 自由形式では上の Zeolite の元素順を CFG に合わせる。
    # rmc_util の SHIK 二体表は固定・自由の両方で使える。TABULATED 対応版を選ぶ。
    # 固定形式では config.yml の element_info を CFG 型順にし、
    # 共通近接レコードを要求しない標準の固定 DAT を使う。
    # 旧 kJ/原子ペア表は本体の内部しきい値を下回るため、sigma だけでは補正できない。
    # rmc_dat.set_tabulated_shik_potential(  # 短距離 8 Å、Wolf 10 Å の二体表を登録。
    #     atom_counts={"Si": 488, "Al": 12, "O": 1000, "Na": 12},  # モデル1 / 03 の CFG
    #     energy_scale=1.0,  # 第2列に eV の値を出力
    #     sigma=0.237009665774,  # 04_shik の旧重みを eV に換算した試験値
    # )
    # LAMMPS の shik/wolf。自由形式にし、config.yml で rmcp_lammps_shik_agc.exe を選ぶ。
    # rmc_dat.set_lammps_shik_potential(  # 係数ファイルを参照して全系のエネルギーを評価。
    #     force_field="shik.field",  # 作業ディレクトリに置いた real 単位系の係数。
    #     sigma=1.0,  # 例。二乗の単位は kcal/mol。計算に合わせて調整する。
    # )
    # rmc_dat.set_lammps_shik_debug()  # 必要なときに試行ごとの詳細を出力。

    # --- Zeolite: Thomas（論文係数で RMC_POT 標準のポテンシャルを使う）---
    # NB-TYPE = LJ で標準の LJ＋Coulomb を評価する。
    # [ BPOT ] / TOP は調和結合・角度を指定する。Urey–Bradley 項は省く。
    # 新規計算用。自由形式を選び、上の Zeolite の元素設定を使う。
    # 上の SiO2 用 AENET は無効にする。下の独立した角度・Qn 拘束の重複にも注意。
    # 計算で使う CFG を読み、下の距離範囲 [Å] 内から周期 T–O 結合表を作る。
    # T の4本・O の2本を同時に満たせない場合は TOP の作成前に停止する。
    # 結合表が既知なら、同じ CFG 順の元素と結合を記した JSON も使用できる。
    # config.yml の thomas_potential_sigma に、この試験で使う重みを明示する。
    # if free_format:
    #     from rmc_util.potential_thomas import ThomasPotential
    #     from rmc_util.util.zeolite import ZeoliteCutoffs
    #
    #     thomas = ThomasPotential.from_cfg(
    #         f"{config.cfg_name}.cfg",
    #         config.element_info,  # set_element_info() と同じ CFG 型順
    #         cutoffs=ZeoliteCutoffs(si_o=(1.40, 1.90), al_o=(1.55, 2.10)),
    #     )
    #     # 確認済みの結合表を使う場合:
    #     # thomas = ThomasPotential.from_file("thomas_network.json")
    #     topology, lj_settings = thomas.make_potential(
    #         config.cfg_name,
    #         cutoff=12.0,
    #         exclusions=2,
    #         sigma=config.thomas_potential_sigma,
    #     )
    #     topology.write()  # この行を呼ぶまで TOP は保存されない
    #     rmc_dat.set_fnc_switch(4)  # [ BPOT ] で TOP の結合・角度を使う
    #     rmc_dat.set_lj_potential(**lj_settings)  # [ NBPOT ] / NB-TYPE = LJ

    # ------------------------------------------------------------------
    # 角度拘束(free-format)
    # ------------------------------------------------------------------
    # if free_format:
    # --- SiO2: O-Si-O ---
    # rmc_dat.set_angle_constraint(
    #     central_type=1,  # Si
    #     neighbor1=(2, 1.40, 1.90),  # O
    #     neighbor2=(2, 1.40, 1.90),  # O
    #     distribution_type="GAUSSIAN",
    #     angle_degrees=109.47,
    #     distribution_width=0.12,  # sigma in cos(theta)
    #     dcosth=0.05,
    #     sigma=0.01,
    #         index=0,
    # )

    # --- Zeolite: O-Si-O ---
    # rmc_dat.set_angle_constraint(
    #     central_type=1,  # Si
    #     neighbor1=(3, 1.40, 1.90),  # O
    #     neighbor2=(3, 1.40, 1.90),  # O
    #     distribution_type="GAUSSIAN",
    #     angle_degrees=109.47,
    #     distribution_width=0.12,
    #     dcosth=0.05,
    #     sigma=0.03,
    #         index=0,
    # )

    # --- Zeolite: O-Al-O ---
    # rmc_dat.set_angle_constraint(
    #     central_type=2,  # Al
    #     neighbor1=(3, 1.55, 2.10),  # O
    #     neighbor2=(3, 1.55, 2.10),  # O
    #     distribution_type="GAUSSIAN",
    #     angle_degrees=109.47,
    #     distribution_width=0.15,
    #     dcosth=0.05,
    #     sigma=0.03,
    #         index=1,
    # )

    ###################################
    # Coordination constraint (free-format の COORD セクション)
    # if free_format:
    # Si の first-neighbor
    # Si の first-neighbor O 配位を先に形成し、
    # その上で SNC/Qn によって Si-O-Si network を形成させる。
    # rmc_dat.set_coord_constraint(
    #     central_type=1,  # Si
    #     neighbors=[
    #         (2, 1.40, 1.90),  # O: Si-O neighbor range [Å]
    #     ],
    #     subconstraints=[
    #         (4, 0.998, 0.003),  # SiO4: 99.8 %
    #         (5, 0.002, 0.012),  # SiO5: 0.2 %
    #     ],
    #         index=0,
    # )

    # --- Zeolite: Si -> O, CN=4 ---
    # rmc_dat.set_coord_constraint(
    #     central_type=1,  # Si
    #     neighbors=[
    #         (3, 1.40, 1.90),  # O
    #     ],
    #     subconstraints=[
    #         (4, 1.0, 0.01),
    #     ],
    #     index=0,
    # )

    # --- Zeolite: Al -> O, CN=4 ---
    # rmc_dat.set_coord_constraint(
    #     central_type=2,  # Al
    #     neighbors=[
    #         (3, 1.55, 2.10),  # O
    #     ],
    #     subconstraints=[
    #         (4, 1.0, 0.01),
    #     ],
    #     index=1,
    # )

    # --- Zeolite: O -> (Si + Al), total CN=2 ---
    # rmc_dat.set_coord_constraint(
    #     central_type=3,  # O
    #     neighbors=[
    #         (1, 1.40, 1.90),  # Si
    #         (2, 1.55, 2.10),  # Al
    #     ],
    #     subconstraints=[
    #         (2, 1.0, 0.01),
    #     ],
    #     index=2,
    # )

    # ------------------------------------------------------------------
    # SiO2 Qn / SNC constraint
    #   自由フォーマットのみ
    # ------------------------------------------------------------------
    # SNC を使用しない場合は、該当する set_qn_constraint() 呼び出しを
    # まとめてコメントアウトする。
    #
    # Q5/Q4/Q3 は、それぞれ独立した [ SNC ] セクションとして出力される。
    # fraction は全中心 Si に対する目標割合で、百分率ではなく 0～1 で指定する。
    # if free_format:
    #     pass

    #     # Q5 = 0.2 %
    #     rmc_dat.set_qn_constraint(
    #         central_type=1,
    #         first_neighbor_type=2,
    #         # first_neighbor_minimum=1.40,
    #         # first_neighbor_maximum=1.90,
    #         # second_neighbors=[(1, 1.40, 1.90)],
    #         first_neighbor_minimum=1.45,
    #         first_neighbor_maximum=1.80,
    #         second_neighbors=[(1, 1.45, 1.80)],
    #         coordination_number=5,
    #         fraction=0.002,
    #         # sigma=1.0,
    #         # sigma=0.1,
    #         sigma=0.04,
    #         index=0,
    #     )

    #     # Q4 = 99.4 %
    #     rmc_dat.set_qn_constraint(
    #         central_type=1,
    #         first_neighbor_type=2,
    #         # first_neighbor_minimum=1.40,
    #         # first_neighbor_maximum=1.90,
    #         # second_neighbors=[(1, 1.40, 1.90)],
    #         first_neighbor_minimum=1.45,
    #         first_neighbor_maximum=1.80,
    #         second_neighbors=[(1, 1.45, 1.80)],
    #         coordination_number=4,
    #         fraction=0.994,
    #         # sigma=1.0,
    #         # sigma=0.1,
    #         sigma=0.04,
    #         index=1,
    #     )

    #     # Q3 = 0.4 %
    #     rmc_dat.set_qn_constraint(
    #         central_type=1,
    #         first_neighbor_type=2,
    #         # first_neighbor_minimum=1.40,
    #         # first_neighbor_maximum=1.90,
    #         # second_neighbors=[(1, 1.40, 1.90)],
    #         first_neighbor_minimum=1.45,
    #         first_neighbor_maximum=1.80,
    #         second_neighbors=[(1, 1.45, 1.80)],
    #         coordination_number=3,
    #         fraction=0.004,
    #         # sigma=1.0,
    #         # sigma=0.1,
    #         sigma=0.04,
    #         index=2,
    #     )

    # ------------------------------------------------------------------
    # Zeolite SNC / Qn constraint (free-format の SNC セクション)
    #   T-O-T の相手そのものは固定しない。second neighbor は Si/Al の両方。
    # ------------------------------------------------------------------
    # if free_format:

    # Si: Q4, Si-O-(Si/Al)
    #     rmc_dat.set_qn_constraint(
    #         central_type=1,
    #         first_neighbor_type=3,  # O
    #         first_neighbor_minimum=1.40,
    #         first_neighbor_maximum=1.90,
    #         second_neighbors=[
    #             (1, 1.40, 1.90),  # Si
    #             (2, 1.55, 2.10),  # Al
    #         ],
    #         coordination_number=4,
    #         fraction=1.0,
    #         sigma=0.03,
    #         index=0,
    #     )

    # Al: Q4, Al-O-(Si/Al)
    # Loewenstein rule を課す場合だけ、下の Al second neighbor を消して
    # second_neighbors=[(1, 1.40, 1.90)] とする。
    #     rmc_dat.set_qn_constraint(
    #         central_type=2,
    #         first_neighbor_type=3,  # O
    #         first_neighbor_minimum=1.55,
    #         first_neighbor_maximum=2.10,
    #         second_neighbors=[
    #             (1, 1.40, 1.90),  # Si
    #             (2, 1.55, 2.10),  # Al
    #         ],
    #         coordination_number=4,
    #         fraction=1.0,
    #         sigma=0.03,
    #         index=1,
    #     )

    # 26 行目：1 回の move で動かす原子数（通常 1）を設定する
    rmc_dat.set_num_atoms_per_move(1)

    rmc_dat.write()
    return True
