#!/usr/bin/env python
"""
K.NAKADA, kengo.nakada@gmail.com
"""

# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)

import logging
import re
from typing import Any, Dict, List, Optional, Union

from rmc_util.config import Config


class RmcPotFit:
    """RMC_POT の .fit をデータセット名と列見出しで保持する。"""

    def __init__(
        self,
        *,
        fit_name: Optional[str] = None,
        cfg_name: Optional[str] = None,
        config: Optional[Config] = None,
        logger: Optional[Any] = None,
    ):
        """
        Args:
            fit_name: 拡張子 .fit を含むファイル名。
            cfg_name: 拡張子を除いた計算名。
            config: 計算名を省略した場合に参照する設定。
            logger: 出力に使うロガー。
        """
        if logger is None:
            logging.basicConfig(level="INFO")
            logger = logging.getLogger(__name__)
        self._logger = logger

        if fit_name:
            self.filename = fit_name
        else:
            if cfg_name is None:
                if config is None:
                    config = Config()
                cfg_name = config.cfg_name
            self.filename = f"{cfg_name}.fit"

        self.datasets: Dict[str, Dict[str, List[float]]] = {}
        self.Q: List[float] = []
        self.F_calc: List[float] = []
        self.F_exp_renorm: List[float] = []
        self.F_exp_orig: List[float] = []
        self.background: List[float] = []
        self._s_columns: Dict[str, List[float]] = {}

    def read_fit(self, filename: Optional[str] = None) -> bool:
        """すべてのデータセットをファイルの順に読み込む。

        Args:
            filename: 読み込むファイル名。省略時は初期化時のファイル名。

        Returns:
            データの読込みに成功した場合は True。
        """
        if filename is None:
            filename = self.filename

        self._logger.info(f"[rmc_pot_fit] == read_fit({filename})")
        datasets: Dict[str, Dict[str, List[float]]] = {}
        columns: Dict[str, List[float]] = {}
        dataset_header = re.compile(r"^Total .+? for data set #\d+/\d+")
        dataset_name = None

        try:
            stream = open(filename, "r")
        except OSError as exc:
            self._logger.error(f"[rmc_pot_fit] cannot open {filename}: {exc}")
            return False

        try:
            for line_number, line in enumerate(stream, start=1):
                line = line.strip()
                if not line:
                    continue

                match = dataset_header.match(line)
                if match:
                    dataset_name = match.group()
                    columns = {}
                    datasets[dataset_name] = columns
                    continue

                if dataset_name is None:
                    continue

                if not columns:
                    headings = []
                    for heading in line.split("\t"):
                        headings.append(heading.strip())
                    if len(headings) > 1 and headings[0] in ("r", "Q", "g", "k"):
                        for heading in headings:
                            columns[heading] = []
                    continue

                values = []
                for token in line.split():
                    values.append(float(token))
                if len(values) != len(columns):
                    raise ValueError(f"expected {len(columns)} columns, got {len(values)}")
                for data, value in zip(columns.values(), values):
                    data.append(value)
        except ValueError as exc:
            self._logger.error(f"[rmc_pot_fit] {filename}:{line_number}: {exc}")
            return False
        finally:
            stream.close()

        missing_data = not datasets
        if not missing_data:
            for columns_entry in datasets.values():
                if not columns_entry or not next(iter(columns_entry.values())):
                    missing_data = True
                    break
        if missing_data:
            self._logger.error(f"[rmc_pot_fit] missing data in {filename}")
            return False

        self.datasets = datasets

        # 従来の F(Q) API は最初の通常 F(Q) データセットを参照する。
        f_columns = {}
        for dataset_columns in datasets.values():
            if "F(Q) RMC++" in dataset_columns:
                f_columns = dataset_columns
                break
        s_columns = {}
        for dataset_columns in datasets.values():
            if "S(Q) RMC++" in dataset_columns:
                s_columns = dataset_columns
                break
        self._s_columns = s_columns
        scattering_columns = f_columns
        if not scattering_columns:
            scattering_columns = self._s_columns
        self.Q = scattering_columns.get("Q", [])
        self.F_calc = f_columns.get("F(Q) RMC++", [])
        self.F_exp_renorm = f_columns.get("renorm exp. F(Q)", [])
        self.F_exp_orig = f_columns.get("original exp. F(Q)", [])
        self.background = scattering_columns.get("background", [])
        return True

    def get_column(
        self,
        column: Union[str, int] = 2,
        *,
        dataset: Optional[str] = None,
    ) -> List[float]:
        """ファイル上の列名か、1から数えた列番号で値を返す。

        データセットを省略するとファイルの最初のデータセットを使う。
        データセット名と列名は datasets から取得できる。
        """
        if dataset is None:
            dataset = next(iter(self.datasets), None)
            if dataset is None:
                raise ValueError("No data sets loaded")

        columns = self.datasets[dataset]
        if isinstance(column, int):
            if not 1 <= column <= len(columns):
                raise ValueError(f"Column must be between 1 and {len(columns)}")
            column = list(columns)[column - 1]
        return columns[column]

    def get_S_calc(self) -> List[float]:
        """従来の F(Q) + 1、またはファイルにある計算 S(Q) を返す。"""
        if self.F_calc:
            s_values = []
            for f_value in self.F_calc:
                s_values.append(f_value + 1.0)
            return s_values
        return self._s_columns.get("S(Q) RMC++", [])

    def get_S_exp(self) -> List[float]:
        """従来の F(Q) + 1、またはファイルにある規格化実験 S(Q) を返す。"""
        if self.F_calc:
            s_values = []
            for f_value in self.F_exp_renorm:
                s_values.append(f_value + 1.0)
            return s_values
        return self._s_columns.get(
            "renorma exp. S(Q)",
            self._s_columns.get("renorm exp. S(Q)", []),
        )

    def get_S_exp_original(self) -> List[float]:
        """従来の F(Q) + 1、またはファイルにある元の実験 S(Q) を返す。"""
        if self.F_calc:
            s_values = []
            for f_value in self.F_exp_orig:
                s_values.append(f_value + 1.0)
            return s_values
        return self._s_columns.get("original exp. S(Q)", [])

    def as_dict(self) -> Dict[str, List[float]]:
        """従来の散乱データのキーで値を返す。全列は datasets で参照できる。"""
        return {
            "Q": self.Q,
            "F_calc": self.F_calc,
            "F_exp_renorm": self.F_exp_renorm,
            "F_exp_orig": self.F_exp_orig,
            "background": self.background,
            "S_calc": self.get_S_calc(),
            "S_exp": self.get_S_exp(),
            "S_exp_orig": self.get_S_exp_original(),
        }
