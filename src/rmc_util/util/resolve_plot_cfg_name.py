#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""作図スクリプトで計算名を省略したときの出力ファイルの照合。"""

from pathlib import Path

from rmc_util.config import Config


def resolve_plot_cfg_name(result_suffix: str) -> str:
    """現在の計算フォルダーで作図対象の計算名を選ぶ。

    必要な拡張子の aaa の出力があれば最優先する。なければ、
    config.yml の cfg_name、同名の出力がある一つだけの DAT、
    作図できる出力が一つだけの場合のファイル名の順に計算名を選ぶ。
    """
    directory = Path.cwd()
    # 名前を省略したときの従来の対象を、出力がある限り使う。
    if (directory / f"aaa{result_suffix}").is_file():
        return "aaa"

    config_path = directory / "config.yml"
    if config_path.is_file():
        config = Config(str(config_path))
        cfg_name = vars(config).get("cfg_name")
        if isinstance(cfg_name, str) and cfg_name:
            if (directory / f"{cfg_name}{result_suffix}").is_file():
                return cfg_name

    # DAT の計算名と出力の計算名を照合し、バックアップは対象外とする。
    dat_matches = []
    for dat_path in directory.glob("*.dat"):
        if (
            dat_path.is_file()
            and (directory / f"{dat_path.stem}{result_suffix}").is_file()
        ):
            dat_matches.append(dat_path.stem)
    if len(dat_matches) == 1:
        return dat_matches[0]

    results = []
    for result_path in directory.glob(f"*{result_suffix}"):
        if result_path.is_file():
            results.append(result_path.stem)
    results.sort()
    if not results:
        raise FileNotFoundError(f"{directory} に *{result_suffix} がありません")
    if len(results) == 1:
        return results[0]

    candidates = ", ".join(results)
    raise ValueError(
        f"作図する計算名を指定してください。*{result_suffix} の候補: {candidates}"
    )
