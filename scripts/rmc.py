#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""RMC計算の起動スクリプト。計算条件は rmc_init.py で編集する。"""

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

    # 退避する場合は postprocess=True に切り替える。
    # 固定の退避先を使う場合は、未使用の場所を log_dir_rmc で指定する。
    try:
        run_ok = run_rmc(
            config=config,
            rmc_log=rmc_log,
            rmc_dat=rmc_dat,
            rmc_pot=None,
            auto_converge=False,
            # log_dir_rmc=config.rmc_log_dir,  # 自動採番の代わりに設定の退避先を使う。
            postprocess=False,
            msg=msg,
            logger=logger,
        )
        if not run_ok:
            sys.exit(1)
    except KeyboardInterrupt:
        logger.warning("[rmc] Exit by Ctrl+C.")
        sys.exit(130)
