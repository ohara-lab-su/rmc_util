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


INSTALLER_SOURCE = r'''"""\u30a4\u30f3\u30b9\u30c8\u30fc\u30eb\u6e08\u307f\u306e\u96db\u5f62\u3092\u30ab\u30ec\u30f3\u30c8\u30c7\u30a3\u30ec\u30af\u30c8\u30ea\u306b\u914d\u7f6e\u3059\u308b\u3002"""

import argparse
import os
import shutil
import stat
import sysconfig
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    from importlib import metadata
except ImportError:
    metadata = None


DESTINATION_DIRECTORY: Path = Path.cwd()
DISTRIBUTION_NAME: str = "rmc-util"
SCRIPTS_RELATIVE_DIRECTORY: Path = Path("share/rmc_util/scripts")

_SCRIPT_DESCRIPTIONS = {
    "config.yml": "RMC_POT \u306e\u5b9f\u884c\u8a2d\u5b9a\u30c6\u30f3\u30d7\u30ec\u30fc\u30c8",
    "plot_fit.py": ".fit \u306e\u8a08\u7b97\u5024\u3068\u5b9f\u9a13\u5024\u306e S(Q) \u3092\u6bd4\u8f03",
    "plot_hst.py": ".hst \u306e \u03c7\xb2 \u306e\u63a8\u79fb\u3092\u8868\u793a",
    "plot_ppcf.py": ".ppcf \u306e\u539f\u5b50\u7a2e\u30da\u30a2\u5225\u306e g(r) \u3092\u91cd\u306d\u3066\u8868\u793a",
    "plot_ppcf2.py": ".ppcf \u306e\u539f\u5b50\u7a2e\u30da\u30a2\u5225\u306e g(r) \u3092\u500b\u5225\u306e\u30d1\u30cd\u30eb\u306b\u8868\u793a",
    "rmc.py": "RMC \u8a08\u7b97\u3092\u8d77\u52d5",
    "rmc_init.py": "RMC \u306e\u8a08\u7b97\u6761\u4ef6\u3092\u8a2d\u5b9a",
}


def find_installed_scripts() -> List[Path]:
    """\u30a4\u30f3\u30b9\u30c8\u30fc\u30eb\u5148\u3068\u914d\u5e03\u8a18\u9332\u3092\u8abf\u3079\u3001\u540c\u540d\u306e\u96db\u5f62\u3092\u4e00\u5ea6\u3060\u3051\u53d6\u5f97\u3059\u308b\u3002"""
    sources_by_name: Dict[str, Path] = {}
    data_directory = Path(sysconfig.get_path("data"))
    installed_directory = data_directory / SCRIPTS_RELATIVE_DIRECTORY
    if installed_directory.is_dir():
        for source in sorted(installed_directory.iterdir()):
            if source.is_file():
                sources_by_name[source.name] = source
    if metadata is not None:
        distribution = metadata.distribution(DISTRIBUTION_NAME)
        script_directory_parts = SCRIPTS_RELATIVE_DIRECTORY.parts
        for file in distribution.files or ():
            relative_path = Path(str(file))
            parent_parts = relative_path.parent.parts[-len(script_directory_parts) :]
            if parent_parts != script_directory_parts:
                continue
            source = Path(distribution.locate_file(file))
            if source.is_file() and source.name not in sources_by_name:
                sources_by_name[source.name] = source
    return [sources_by_name[name] for name in sorted(sources_by_name)]


def install_scripts(
    destination: Path,
    *,
    force: bool = False,
    script_name: Optional[str] = None,
) -> Tuple[int, int]:
    """\u5168\u96db\u5f62\u3001\u307e\u305f\u306f\u6307\u5b9a\u3057\u305f\u540d\u524d\u306e\u96db\u5f62\u3092\u914d\u7f6e\u3059\u308b\u3002

    Args:
        destination: \u96db\u5f62\u3092\u914d\u7f6e\u3059\u308b\u30c7\u30a3\u30ec\u30af\u30c8\u30ea\u3002
        force: \u771f\u306e\u5834\u5408\u306b\u65e2\u5b58\u30d5\u30a1\u30a4\u30eb\u3092\u4e0a\u66f8\u304d\u3059\u308b\u3002
        script_name: \u4e00\u3064\u3060\u3051\u914d\u7f6e\u3059\u308b\u30d5\u30a1\u30a4\u30eb\u540d\u3002.py \u3068 .yml \u306f\u7701\u7565\u53ef\u80fd\u3002
            None \u306a\u3089\u5168\u30d5\u30a1\u30a4\u30eb\u3002

    Returns:
        \u30b3\u30d4\u30fc\u4ef6\u6570\u3068\u30b9\u30ad\u30c3\u30d7\u4ef6\u6570\u3002

    Raises:
        ValueError: \u6307\u5b9a\u3057\u305f\u30d5\u30a1\u30a4\u30eb\u304c\u914d\u5e03\u7269\u306b\u542b\u307e\u308c\u3066\u3044\u306a\u3044\u3002
        RuntimeError: \u914d\u5e03\u6e08\u307f\u306e\u96db\u5f62\u304c\u898b\u3064\u304b\u3089\u306a\u3044\u3002
    """
    sources = find_installed_scripts()
    if not sources:
        raise RuntimeError(
            "\u30a4\u30f3\u30b9\u30c8\u30fc\u30eb\u6e08\u307f\u306e\u96db\u5f62\u304c\u898b\u3064\u304b\u308a\u307e\u305b\u3093\u3002"
            "pip\u3067\u30a4\u30f3\u30b9\u30c8\u30fc\u30eb\u3057\u305f\u74b0\u5883\u306eshare/rmc_util/scripts\u3092\u78ba\u8a8d\u3057\u3066\u304f\u3060\u3055\u3044\u3002"
        )
    if script_name is not None:
        sources_by_name = {source.name: source for source in sources}
        selected = sources_by_name.get(script_name)
        if selected is None:
            selected = sources_by_name.get(f"{script_name}.py")
        if selected is None:
            selected = sources_by_name.get(f"{script_name}.yml")
        if selected is None:
            raise ValueError(f"\u6307\u5b9a\u3055\u308c\u305f\u30d5\u30a1\u30a4\u30eb\u304c\u898b\u3064\u304b\u308a\u307e\u305b\u3093: {script_name}")
        sources = [selected]

    destination.mkdir(parents=True, exist_ok=True)
    copied = 0
    skipped = 0
    for source in sources:
        target = destination / source.name
        if target.exists() and not force:
            print(f"\u65e2\u5b58\u306e\u305f\u3081\u30b9\u30ad\u30c3\u30d7: {target.name}")
            skipped += 1
            continue
        if target.is_dir():
            raise IsADirectoryError(f"\u30b3\u30d4\u30fc\u5148\u304c\u30c7\u30a3\u30ec\u30af\u30c8\u30ea\u3067\u3059: {target}")
        existed = target.exists()
        shutil.copy2(source, target)
        if os.name == "posix" and target.name == "rmc.py":
            target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        if existed:
            print(f"\u4e0a\u66f8\u304d: {target.name}")
        else:
            print(f"\u30b3\u30d4\u30fc: {target.name}")
        copied += 1
    return copied, skipped


def main() -> None:
    """\u5229\u7528\u53ef\u80fd\u306a\u30d5\u30a1\u30a4\u30eb\u3092\u4e00\u89a7\u8868\u793a\u3059\u308b\u304b\u3001\u4f5c\u696d\u30c7\u30a3\u30ec\u30af\u30c8\u30ea\u306b\u914d\u7f6e\u3059\u308b\u3002"""
    parser = argparse.ArgumentParser(prog="rmc_util")
    commands = parser.add_subparsers(dest="command")
    commands.required = True
    installer = commands.add_parser("install", help="\u4f5c\u696d\u30c7\u30a3\u30ec\u30af\u30c8\u30ea\u306b\u30d5\u30a1\u30a4\u30eb\u3092\u914d\u7f6e")
    installer.add_argument("target", nargs="?", default="all", metavar="all|script|NAME")
    installer.add_argument("--force", action="store_true", help="\u65e2\u5b58\u30d5\u30a1\u30a4\u30eb\u3092\u4e0a\u66f8\u304d")
    commands.add_parser("list", help="\u914d\u7f6e\u3067\u304d\u308b\u30d5\u30a1\u30a4\u30eb\u3068\u7528\u9014\u3092\u8868\u793a")
    args = parser.parse_args()

    if args.command == "list":
        names = [source.name for source in find_installed_scripts()]
        header = "NAME"
        width = max(map(len, [header, *names]))
        print(f"{header:<{width}}  DESCRIPTION")
        for name in names:
            description = _SCRIPT_DESCRIPTIONS.get(name, "\u4f5c\u696d\u30c7\u30a3\u30ec\u30af\u30c8\u30ea\u7528\u306e\u914d\u5e03\u30d5\u30a1\u30a4\u30eb")
            print(f"{name:<{width}}  {description}")
        return

    script_name = args.target
    if script_name in ("all", "script"):
        script_name = None
    try:
        copied, skipped = install_scripts(
            DESTINATION_DIRECTORY,
            force=args.force,
            script_name=script_name,
        )
    except ValueError as error:
        installer.error(f"{error}\u3002rmc_util list \u3067\u4e00\u89a7\u3092\u78ba\u8a8d\u3057\u3066\u304f\u3060\u3055\u3044\u3002")
    print(f"\u5b8c\u4e86: \u30b3\u30d4\u30fc {copied} \u4ef6\u3001\u30b9\u30ad\u30c3\u30d7 {skipped} \u4ef6")


if __name__ == "__main__":
    main()
'''


def write_installer(target):
    """セットアップに使った Python を指定する雛形配置コマンドを書き出す。

    Args:
        target (Path): 実行ファイル `rmc_util` の出力先。
    """
    temporary = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=str(target.parent), delete=False,
    )
    temporary_path = Path(temporary.name)
    try:
        try:
            temporary.write("#!{}\n".format(sys.executable))
            temporary.write(INSTALLER_SOURCE)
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


install_commands = {}
if sys.argv[1:2] == ["install"]:
    install_commands["install"] = LocalInstall

setup(
    name="rmc-util",
    version="0.1.22",
    description="Python toolkit for RMC_POT input preparation, calculation automation, and result analysis.",
    python_requires=">=3.6",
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
    entry_points={} if install_commands else {
        "console_scripts": ["rmc_util = rmc_util.install:main"],
    },
    data_files=[
        ("share/rmc_util/scripts", [
            "scripts/rmc.py",
            "scripts/rmc_init.py",
            "scripts/config.yml",
            "scripts/plot_fit.py",
            "scripts/plot_hst.py",
            "scripts/plot_ppcf.py",
            "scripts/plot_ppcf2.py",
        ]),
    ],
)
