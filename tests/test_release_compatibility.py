#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""配布例で作成、再編集した DAT と散乱データの変換を v0.2.21 と照合する。"""

from hashlib import sha256
from pathlib import Path

import pytest

from rmc_util import Config, RmcPotDat, RmcPotFit
from scripts.rmc_init import run_rmc_init


# v0.2.21 の scripts/config.yml と同版の run_rmc_init() で作成した aaa.dat。
# 各組の2番目は、再読込後に使用点を3～77、ファイル名を observed.dat に変更した結果。
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
FIXED = (
    "a1bc5228535cc9ebc213146faa4d2a6a12836717f13a75a01c837abe9011b70d",
    "1932bb557e8811bddc11dc4bd1c1af78761dfe518c0c36051e64ab1f328cedfd",
)
FREE = (
    "680f085c51fc20014d76645f4c32220f00b34e389c38904b9ab040d7dc0a94af",
    "739fed63bd9ce02e7fec429eb953c25ae9a5641d45e0cea0f7e61baa49e0e010",
)


@pytest.mark.parametrize("auto_write", [False, True], ids=["batch", "immediate"])
@pytest.mark.parametrize(
    "requested, expected_free, checksums",
    [(False, False, FIXED), (True, True, FREE), (None, True, FREE)],
    ids=["fixed", "free", "inferred"],
)
def test_distributed_dat(
    tmp_path,
    monkeypatch,
    auto_write,
    requested,
    expected_free,
    checksums,
):
    """配布例を新規作成し、保存済みの形式判定と実験系列の再編集を確認する。"""
    monkeypatch.chdir(tmp_path)
    config = Config(str(SCRIPTS / "config.yml"))
    config.auto_write = auto_write
    dat = RmcPotDat(config=config, auto_write=auto_write)
    assert run_rmc_init(config, dat, use_free_format=requested)
    assert dat.is_free_format() is expected_free
    path = tmp_path / "aaa.dat"
    original = path.read_bytes()
    assert sha256(original).hexdigest() == checksums[0]

    # 別のインスタンスで既存の形式を検出し、矛盾した指定で上書きされないことも確認する。
    saved = RmcPotDat(config=config, auto_write=auto_write)
    assert saved.is_free_format() is expected_free
    assert saved.get_exp_filename() == "SQ_AO40.txt"
    assert saved.get_exp_range() == (1, 588)
    assert saved.get_time_and_save() == (15, 1)
    assert saved.get_density() == 0.057088044
    pytest.raises(ValueError, saved.init, use_free_format=not expected_free)
    assert path.read_bytes() == original

    saved.set_exp_range(3, 77)
    saved.set_exp_filename("observed.dat")
    if auto_write:
        assert sha256(path.read_bytes()).hexdigest() == checksums[1]
    else:
        assert path.read_bytes() == original
    saved.write()
    assert sha256(path.read_bytes()).hexdigest() == checksums[1]
    reopened = RmcPotDat(config=config, auto_write=False)
    assert reopened.get_exp_range() == (3, 77)
    assert reopened.get_exp_filename() == "observed.dat"


def test_structure_factors():
    """計算値、規格化済み実験値、元の実験値の列と順序を区別する。"""
    fit = RmcPotFit()
    fit.F_calc = [-1.0, 0.5, 2.0]
    fit.F_exp_renorm = [0.0, -0.25, 1.5]
    fit.F_exp_orig = [0.25, 2.5, -0.5]
    assert fit.get_S_calc() == [0.0, 1.5, 3.0]
    assert fit.get_S_exp() == [1.0, 0.75, 2.5]
    assert fit.get_S_exp_original() == [1.25, 3.5, 0.5]
