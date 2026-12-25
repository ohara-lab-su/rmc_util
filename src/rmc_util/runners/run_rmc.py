#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""RMC_POT の実行処理。計算条件の生成・初期化は呼び出し側が担当する。"""

from typing import Any, Optional

from rmc_util import Config, RmcPot, RmcPotLog, RmcPotDat, RmcPotHst
from rmc_util.util import next_log_dir_name as next_log_dir_name
from x_logger import XLogger


def run_rmc(
    config: Config,
    *,
    rmc_log: Optional[RmcPotLog] = None,
    rmc_dat: Optional[RmcPotDat] = None,
    rmc_pot: Optional[RmcPot] = None,
    auto_converge: Optional[bool] = False,
    postprocess: Optional[bool] = False,
    msg: Optional[str] = None,
    logger: Optional[Any] = None,
    log_dir_rmc: Optional[str] = None,
) -> bool:
    """RMC の入力を検査し、RMC_POT を実行して HST を集計する。

    postprocess=True の場合は実行直後に退避し、中断時も本体が停止してから
    途中結果を保存する。退避先を省略すると RMC のログ履歴から次の番号を選ぶ。

    Args:
        config: CFG 名と RMC 実行条件を持つ設定。
        rmc_log: RMC ログ管理。省略時は作成する。
        rmc_dat: 初期化済みの DAT。省略時は False を返す。
        rmc_pot: 使用する RmcPot。省略時は作成する。
        auto_converge: HST の収束判定を使って試行を繰り返す場合に True。
        postprocess: RmcPot.postprocess() で退避する場合に True。既定値は False。
        msg: RMC の開始ログに表示する番号などの文字列。
        logger: ログの出力先。省略時は XLogger を作成する。
        log_dir_rmc: 退避先。退避を有効にして省略すると既存ログから採番する。

    Returns:
        正常に処理を終えると True、入力や実行の失敗を検出した場合は False。

    Raises:
        ValueError: 退避と自動収束を有効にしたうえで固定の退避先を指定した場合。
        KeyboardInterrupt: RMC 実行中に Ctrl+C で中断された場合。
    """
    if postprocess and log_dir_rmc is not None and auto_converge:
        raise ValueError("log_dir_rmc cannot be fixed for an auto-convergence loop")
    if logger is None:
        logger = XLogger()

    if rmc_log is None:
        rmc_log = RmcPotLog(
            cfg_name=config.cfg_name,
            logger=logger,
        )

    # if rmc_dat is None:
    #     rmc_dat = RmcPotDat(config=config, logger=logger)
    if rmc_dat is None:
        logger.error("**Error**: rmc_dat is None")
        return False

    ######################################

    # rmc = RmcPot(rmc_log=rmc_log, cfg_name=cfg_name, config=config, logger=logger)
    # rmc = RmcPot(rmc_log=rmc_log, config=config, logger=logger)

    if rmc_pot is None:
        rmc = RmcPot(
            rmc_dat=rmc_dat,  # instance
            rmc_log=rmc_log,  # instance
            config=config,
            logger=logger,
        )
    else:
        rmc = rmc_pot

    # ---------------------------
    # 以下
    # aaa.cfg がすでにある前提
    # ---------------------------

    if msg:
        logger.info(f"[rmc] =============== RMC(RMC_POT) {msg} ============")
    else:
        logger.info(f"[rmc] =============== RMC(RMC_POT) ============")

    # auto converge-loop
    # (デフォルト auto_converge = False)
    while True:
        rmc_dir = log_dir_rmc
        if postprocess:
            ##################
            # rmc_dir = f"log01_rmc"
            if rmc_dir is None:
                rmc_dir = next_log_dir_name("rmc")
            ##################

            # logger.info("")
            logger.info(f"[rmc] rmc_dir = {rmc_dir}")

        if not rmc.preprocess():
            logger.error("**Error**: RMC_POT input validation failed.")
            return False

        # cutoff と FNC の矛盾チェック
        if not rmc.check_fnc_cutoff_consistency(
            cfg_name=config.cfg_name,
        ):
            logger.error("**Error**: FNC and cutoff are inconsistent.")
            return False

        # 後処理を指定した場合は RMC_POT の終了方法に関係なく実行する。
        # Ctrl+C の場合も rmc.run() から KeyboardInterrupt が抜ける前に
        # 途中まで出力された *.cfg などを rmc_dir に退避する。
        try:
            run_ok = rmc.run()
        finally:
            if postprocess:
                rmc.postprocess(
                    log_dir=rmc_dir,
                    cfg_name=config.cfg_name,
                )

        if not run_ok:
            logger.error("**Error**: RMC_POT execution failed.")
            return False

        # 実験のない計算の履歴には、実験系列の χ² 列がない。
        if not auto_converge and not any(rmc_dat.get_data_flags()):
            logger.info("[rmc] END of RMC")
            return True

        # インスタンス生成時にログ読み込みする
        hst = RmcPotHst(cfg_name=f"{config.cfg_name}")  # sample.cfg → sample.hst

        ###################################################
        # RMC 収束判定
        if auto_converge:
            loop: Optional[int] = hst.detect_convergence(
                rel_tol=1.0e-2,
                acc_tol=1.0e-3,
                min_consecutive=2,
            )
        else:
            # auto_converge しない
            loop = 0  # とりあえず None 以外の数字
        ###################################################

        logger.info("[rmc] end")

        # auto_converge True: なんか失敗した
        if loop == -1:
            logger.error("**Error**: Insufficient HST records for convergence check.")
            # break
            return False

        # auto_converge True: 収束してないので繰り返す
        elif loop is None:
            logger.info("")
            logger.info("[rmc] RMC is NOT converged.")
            logger.info("[rmc] Continue RMC loop.")
            logger.info("")
            logger.info("[rmc] =====================")
            logger.info("[rmc] =====================")
            logger.info("")
            continue

        # auto_converge しないとき
        else:
            break

    # 収束点の情報を取得 (auto_converge = False のときは loop = 0)
    generated = hst.get_generated(loop)
    chi2_tot = hst.get_chi2_tot(loop)
    chi2_set1 = hst.get_chi2_set1(loop)
    acc = hst.get_accepted_per_tried(loop)

    logger.info(f"[rmc] ====================")
    logger.info(f"[rmc] RMC is converged.")
    logger.info(f"[rmc]   loop index           = {loop}")
    logger.info(f"[rmc]   generated            = {generated}")
    logger.info(f"[rmc]   chi2_tot             = {chi2_tot:.6e}")
    logger.info(f"[rmc]   chi2/F(Q)_set#1      = {chi2_set1:.6e}")
    logger.info(f"[rmc]   accepted/tried       = {acc:.6e}")

    logger.info(f"[rmc] END of RMC")
    logger.info(f"")
    return True
