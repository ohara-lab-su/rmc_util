#!/usr/bin/env python
"""ソースツリーから Python 3.6 に配布用テンプレートと CLI を導入する。

`python3.6 setup.py install` は、パッケージ本体の import を必要としない
テンプレート配置用の `rmc_util` コマンドを生成する。
"""

import os
from pathlib import Path
import sys
import tempfile

from setuptools import find_packages, setup
from setuptools.command.install import install as SetuptoolsInstall


def write_installer(target):
    """セットアップに使った Python を指定する雛形配置コマンドを書き出す。

    Args:
        target (Path): 実行ファイル `rmc_util` の出力先。
    """
    source_path = Path(__file__).resolve().parent / "src" / "rmc_util" / "install.py"
    installer_source = source_path.read_text(encoding="utf-8")
    temporary = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=str(target.parent),
        delete=False,
    )
    temporary_path = Path(temporary.name)
    try:
        try:
            temporary.write(f"#!{sys.executable}\n")
            temporary.write(installer_source)
        finally:
            temporary.close()
        temporary_path.chmod(0o755)
        os.replace(str(temporary_path), str(target))
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


class LocalInstall(SetuptoolsInstall):
    """配布ファイルのインストール後に独立した雛形配置コマンドを登録する。"""

    def initialize_options(self):
        super().initialize_options()
        self.old_and_unmanageable = True

    def run(self):
        super().run()
        self.mkpath(self.install_scripts)
        target = Path(self.install_scripts) / "rmc_util"
        self.execute(write_installer, (target,), "installing the rmc_util command")


# modified by Kengo NAKADA (kengo.nakada@gmail.com)
install_commands = {}
legacy_metadata = {}
if sys.argv[1:2] == ["install"]:
    install_commands["install"] = LocalInstall
    if sys.version_info[:2] < (3, 10):
        legacy_metadata["python_requires"] = ">=3.6"
# 通常の配布物に記録する Python の下限は pyproject.toml で指定する。

if install_commands:
    entry_points = {}
else:
    entry_points = {"console_scripts": ["rmc_util = rmc_util.install:main"]}
setup(
    name="rmc-util",
    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    version="0.2.22",
    description="Python toolkit for RMC_POT input preparation, calculation automation, and result analysis.",
    package_dir={"": "src"},
    packages=find_packages("src"),
    cmdclass=install_commands,
    install_requires=[
        "xlogger-py",
        "packmol-util",
        "pymatgen",
        "networkx",
        "matplotlib",
        "dataclasses",
        "coloredlogs",
        "colorlog",
        "pytest",
        "pytest-asyncio",
        "pyyaml",
        "nest_asyncio",
    ],
    entry_points=entry_points,
    data_files=[
        ("share/rmc_util/scripts", [
            "scripts/rmc.py",
            "scripts/rmc_init.py",
            "scripts/config.yml",
            "scripts/plot_fit.py",
            "scripts/plot_hst.py",
            "scripts/plot_ppcf.py",
            "scripts/plot_ppcf2.py",
            "scripts/cfg2poscar.py",
            "scripts/cif2poscar.py",
            "scripts/poscar2cfg.py",
        ]),
    ],
    **legacy_metadata,
)
