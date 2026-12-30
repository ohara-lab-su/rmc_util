#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""RMC_POT を起動する。計算条件は rmc_init.py、実行ファイルと入力名は config.yml で指定する。"""

import sys

from x_logger import XLogger

from rmc_util import Config, RmcPotDat, RmcPotLog
from rmc_util.runners.run_rmc import run_rmc
from rmc_init import run_rmc_init

if __name__ == "__main__":
    logger = XLogger(
        log_level="debug",
        logger_name="rmc.py",
    )
    config = Config("config.yml")

    # ---- 計算の繰り返しと結果の保存 ----
    # 1 回だけ計算する。True なら実験データのある計算を HST の判定に従って繰り返す。
    auto_converge = False
    # 各回の終了時に CFG、DAT、ログなどを別のフォルダーにも残す場合は True。
    postprocess = False
    # 保存先は log0_rmc、log1_rmc、… と自動採番する。
    # 1 回だけ計算して保存先を指定する場合は、下の 2 行を切り替える。
    log_dir_rmc = None
    # log_dir_rmc = config.rmc_log_dir  # config.yml に未使用のフォルダー名を指定する。

    msg = None

    # POSCAR0 から初期 CFG を作る場合の例。相互変換には rmc_dft が必要。
    # 既存 CFG から継続する場合は、このブロックをコメントのままにする。
    # import shutil
    # from rmc_util.util import poscar2cfg
    # shutil.copy("POSCAR0", "POSCAR")
    # poscar2cfg(cfg_name=config.cfg_name)

    rmc_log = RmcPotLog(
        cfg_name=config.cfg_name,
        logger=logger,
    )
    rmc_dat = RmcPotDat(
        config=config,
        logger=logger,
        auto_write=config.auto_write,
    )

    # 作業ディレクトリの編集可能な計算条件を適用する。
    run_rmc_init(
        config=config,
        rmc_dat=rmc_dat,
        logger=logger,
    )

    try:
        run_ok = run_rmc(
            config=config,
            rmc_log=rmc_log,
            rmc_dat=rmc_dat,
            rmc_pot=None,
            auto_converge=auto_converge,
            log_dir_rmc=log_dir_rmc,
            postprocess=postprocess,
            msg=msg,
            logger=logger,
        )
        if not run_ok:
            sys.exit(1)
    except KeyboardInterrupt:
        logger.warning("[rmc] Exit by Ctrl+C.")
        sys.exit(130)
