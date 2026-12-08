#!/usr/bin/env python3
"""
K.NAKADA, kengo.nakada@gmail.com
RMC_POT *.dat の固定形式 / 自由形式 自動切替ラッパークラス。
"""

import time
import shutil
from dataclasses import dataclass
from itertools import islice
from math import isfinite, pi
from pathlib import Path
from typing import Any, Dict, List, Optional, Union, Tuple, Callable, Sequence

# from rmc_dft.config import Config
# from rmc_dft.rmc_pot.rmc_pot_dat_free import RmcPotDatFree
# from rmc_dft.rmc_pot.rmc_pot_dat_fixed import RmcPotDatFixed
from rmc_util.config import Config
from rmc_util.rmc_pot_dat_free import RmcPotDatFree
from rmc_util.rmc_pot_dat_fixed import RmcPotDatFixed
from x_logger import XLogger


class RmcPotDat:
    """固定形式と自由形式の RmcPotDat を統一して扱う透明なラッパークラス。"""

    def __init__(
        self,
        config: Optional[Config] = None,
        logger: Optional[XLogger] = None,
        *,
        cfg_name: Optional[str] = None,
        auto_write: bool = True,
        use_free_format: Optional[bool] = None,
    ) -> None:
        """RmcPotDat ラッパーを生成する。

        Args:
            config: Config インスタンス。
            logger: XLogger インスタンス。
            cfg_name: *.dat の拡張子を除いたファイル名。
            auto_write: 自動保存フラグ。
            use_free_format: 新規 *.dat 作成時に使う既定形式。
                True は自由形式、False は固定形式、None は自由形式を既定とする。

        Notes:
            コンストラクタでは *.dat の読込み・生成を行わない。
            実際の初期化は init() で行う。
        """
        self._logger = logger or XLogger()
        self._config = config or Config()
        self._cfg_name = cfg_name or self._config.cfg_name
        self._auto_write = auto_write
        self._use_free_format = True if use_free_format is None else use_free_format
        self._impl: Optional[Union[RmcPotDatFree, RmcPotDatFixed]] = None

    def set_free_format(self, use_free_format: bool) -> None:
        """新規 ``*.dat`` 作成時に使用する形式を設定する。

        初期化前は保持中の形式指定を更新する。初期化後は現在の ``*.dat`` の
        形式を変更せず、実際に使用している形式をログへ出力する。
        """
        if self._impl is None:
            self._use_free_format = use_free_format
            return

        format_name = "自由形式" if self.is_free_format else "固定形式"
        self._logger.info(
            f"[rmc_pot_dat] 初期化済みの {self._cfg_name}.dat を使用します。"
            f"形式は {format_name} です。"
        )

    def set_cfg_name(self, cfg_name: str) -> None:
        """読み書き対象の構成名を変更する。

        初期化前はラッパーが保持する名前だけを変更する。初期化後は内部実装にも
        同じ名前を反映する。
        """
        self._cfg_name = cfg_name
        self._config.cfg_name = cfg_name
        if self._impl is not None:
            self._impl.set_cfg_name(cfg_name)

    def init(
        self,
        *,
        use_free_format: Optional[bool] = None,
        prefer_existing: bool = True,
    ) -> None:
        """*.dat を読み込むか、各形式クラスの初期値から新規作成する。

        Args:
            use_free_format: 明示する形式。既存 DAT と異なる場合は ValueError。
                None なら、既存の形式または新規作成時の既定形式を使う。
            prefer_existing: 既存 *.dat がある場合に既存ファイルを優先する。
                自由形式の表ポテンシャルを登録するときは、True で保存済みの
                表設定と参照ファイルが必要。False の場合は既存ファイルを
                バックアップし、指定形式の初期値で作り直す。

        Notes:
            Config は新規 DAT の初期値として使う。既存 DAT は読み込んだ値を保持し、
            開くだけでは保存しない。
        """
        # 初期化済みなら編集中の内容を維持する。形式が明示された場合は、
        # 読込み済みの形式と一致することを確認してから戻る。
        if self._impl is not None:
            if use_free_format is not None and use_free_format != self.is_free_format:
                raise ValueError(
                    f"指定形式が初期化済みの {self._cfg_name}.dat と異なります。"
                )
            format_name = "自由形式" if self.is_free_format else "固定形式"
            self._logger.info(
                f"[rmc_pot_dat] {self._cfg_name}.dat は初期化済みです。"
                f"形式は {format_name} です。"
            )
            return

        target_path = Path(f"{self._cfg_name}.dat")

        # 既存 DAT を使う経路では、ファイルから判定した形式で編集クラスを選ぶ。
        # 明示指定と食い違う場合は、編集クラスにファイルを渡す前に止める。
        if target_path.exists() and prefer_existing:
            is_free = self._detect_if_free_format(target_path)
            if use_free_format is not None and use_free_format != is_free:
                raise ValueError(f"指定形式が既存の {target_path.name} と異なります。")
            format_name = "自由形式" if is_free else "固定形式"
            self._logger.info(
                f"[rmc_pot_dat] 既存 {target_path.name} を使用します。形式は {format_name} です。"
            )
        else:
            # 新規作成の形式には、今回の明示指定を既定形式より優先する。
            if use_free_format is not None:
                self._use_free_format = use_free_format
            is_free = self._use_free_format
            if target_path.exists():
                backup_path = target_path.with_suffix(target_path.suffix + ".bak_init")
                shutil.copy2(target_path, backup_path)
                target_path.unlink()
                self._logger.info(
                    f"[rmc_pot_dat] 既存 {target_path.name} を {backup_path.name} に退避しました。"
                )
            format_name = "自由形式" if is_free else "固定形式"
            self._logger.info(
                f"[rmc_pot_dat] {target_path.name} を {format_name} の初期値から作成します。"
            )

        if is_free:
            self._impl = RmcPotDatFree(
                config=self._config,
                logger=self._logger,
                cfg_name=self._cfg_name,
                auto_write=self._auto_write,
                prefer_existing=prefer_existing,
            )
        else:
            self._impl = RmcPotDatFixed(
                config=self._config,
                logger=self._logger,
                cfg_name=self._cfg_name,
                auto_write=self._auto_write,
            )

    def set_xray_weights(
        self,
        path: Union[str, Path],
        *,
        number_of_types: int,
        xrd_index: int = 0,
        sum_tolerance: float = 1e-5,
        auto_write: Optional[bool] = None,
    ) -> None:
        """外部の部分散乱重み付き X 線 F(Q) ファイルを検証し、DAT に登録する。

        Args:
            path: 実験ファイル。相対パスは RMC の実行ディレクトリを基準とする。
            number_of_types: 係数を作ったときの原子型数。CFG は読み込まない。
            xrd_index: 自由形式で XRD だけを数えた 0 始まりの番号。
                固定形式では最初の実験ブロックが X 線の場合の 0 に対応する。
            sum_tolerance: 各 Q で係数の合計が 1 となる絶対許容差。
            auto_write: 即時保存の指定。省略時はインスタンスの既定に従う。

        Raises:
            OSError: 実験ファイルを開けない場合。
            ValueError: 点数、係数列、Q、規格化または対象の DAT 設定が不正な場合。

        Notes:
            原子型順の上三角ペアの係数をそのまま使う。利用者が型順と組成を確認する。
            自由形式には READ-COEFFS = 1 を書き、固定形式は本体の既定どおり読む。
            実験ファイル、使用点範囲、減算定数、SIGMA は変更しない。
        """
        filename = str(Path(path))
        # 固定形式は空白で区切り、自由形式は ! 以降をコメントとして扱う。
        if "!" in filename or any(char.isspace() for char in filename):
            raise ValueError(f"DAT に書く実験ファイル名に空白または ! を使えません: {path}")
        if type(number_of_types) is not int or number_of_types < 1:
            raise ValueError("number_of_types は正の整数を指定してください。")
        if type(xrd_index) is not int or xrd_index < 0:
            raise ValueError("xrd_index は 0 以上の整数を指定してください。")
        if not isfinite(sum_tolerance) or sum_tolerance < 0:
            raise ValueError("sum_tolerance は有限の非負値を指定してください。")

        # 不正な実験ファイルを検出してから DAT の初期化・編集へ進む。
        self._set_xray_weights_validate_file(
            Path(filename),
            number_of_types,
            sum_tolerance,
        )
        self._ensure_initialized()._set_xray_weights(
            filename,
            xrd_index=xrd_index,
            auto_write=auto_write,
        )
        self._logger.info(f"[rmc_pot_dat] Registered X-ray weights from {filename}.")

    @staticmethod
    def _set_xray_weights_validate_file(
        path: Path,
        number_of_types: int,
        sum_tolerance: float,
    ) -> None:
        """物理行ごとに点数と上三角の部分係数を検証する。"""
        lines = path.read_text(encoding="utf-8").splitlines()
        try:
            point_count = int(lines[0].split("!", 1)[0].split()[0])
        except (ValueError, IndexError) as error:
            raise ValueError(f"{path}: 1行目に正の実験点数が必要です。") from error
        if point_count < 1:
            raise ValueError(f"{path}: 1行目の実験点数は正の値が必要です。")
        if len(lines) < 2:
            raise ValueError(f"{path}: 2行目にタイトル行が必要です。")

        while len(lines) > 2 and not lines[-1].strip():
            lines.pop()
        if len(lines) - 2 != point_count:
            raise ValueError(
                f"{path}: 1行目の点数 {point_count} と実データ {len(lines) - 2} 行が一致しません。"
            )

        # 実験値の右には 11, 12, …, 22, … の順で上三角の係数が並ぶ。
        column_count = 2 + number_of_types * (number_of_types + 1) // 2
        previous_q = 0.0
        for line_number, line in enumerate(lines[2:], start=3):
            tokens = line.split("!", 1)[0].split()
            if len(tokens) != column_count:
                raise ValueError(
                    f"{path}:{line_number}: {column_count} 列が必要です（実際は {len(tokens)} 列）。"
                )
            try:
                values = [float(token) for token in tokens]
            except ValueError as error:
                raise ValueError(f"{path}:{line_number}: 数値を読み込めません。") from error
            if not all(isfinite(value) for value in values):
                raise ValueError(f"{path}:{line_number}: 非有限の値があります。")
            q = values[0]
            if q <= previous_q:
                raise ValueError(f"{path}:{line_number}: Q は正で昇順にしてください（Q={q}）。")
            weight_sum = sum(values[2:])
            if not isfinite(weight_sum) or abs(weight_sum - 1.0) > sum_tolerance:
                raise ValueError(
                    f"{path}:{line_number}: Q={q} の部分重みの和は {weight_sum:.8g} です。"
                )
            previous_q = q

    def set_density_from_sphere_radius(
        self,
        sphere_radius_angstrom: float,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """原子系 CFG v3 の総原子数と指定球半径から、DAT の数密度だけを設定する。

        Args:
            sphere_radius_angstrom: 密度を求める球半径 [Å]。
            auto_write: 即時保存の指定。省略時はインスタンスの既定に従う。
        """
        density = self._sphere_number_density(sphere_radius_angstrom)
        self._ensure_initialized().set_density(density, auto_write=auto_write)

    def set_sphere_radius(
        self,
        sphere_radius_angstrom: float,
        *,
        recentre: bool = False,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定・自由の DAT に球半径と対応する数密度を設定する。

        Args:
            sphere_radius_angstrom: 書き込む球半径 [Å]。
            recentre: 初期配置の中心合わせを指定する。
            auto_write: 即時保存の指定。省略時はインスタンスの既定に従う。

        Notes:
            密度は原子系 CFG v3 の総原子数と指定球半径から求める。
            固定形式の自動配置は、追加の拘束レコードがない実験0件または
            標準の X 線1件の入力に対応する。
            実行には NOPER ビルドを選び、動径ビン幅・シフト・xmax を別途設定する。
        """
        density = self._sphere_number_density(sphere_radius_angstrom)
        editor = self._ensure_initialized()
        if isinstance(editor, RmcPotDatFixed):
            editor._set_sphere_radius(sphere_radius_angstrom, recentre=recentre)
        else:
            editor.set_non_periodic(
                sphere_radius_angstrom,
                recentre=recentre,
                auto_write=False,
            )
        # 形式別の半径レコードと数密度が揃ってから保存する。
        editor.set_density(density, auto_write=auto_write)

    def _sphere_number_density(self, sphere_radius_angstrom: float) -> float:
        """原子系 CFG v3 の総原子数と指定球半径から数密度 [Å⁻³] を求める。"""
        radius = float(sphere_radius_angstrom)
        if not isfinite(radius) or radius <= 0:
            raise ValueError("球半径は有限の正の値 [Å] を指定してください。")

        # CFG の箱寸法は使わない。原子系ではヘッダー8行目の総数を N とする。
        cfg_path = Path(f"{self._cfg_name}.cfg")
        stream = cfg_path.open(encoding="utf-8")
        try:
            header = list(islice(stream, 10))
        finally:
            stream.close()
        try:
            if "Version 3 format configuration file" not in header[0]:
                raise ValueError("CFG v3 が必要です。")
            if int(header[9].split()[0]) != 1:
                raise ValueError("1サイトの原子系 CFG が必要です。")
            atom_count = int(header[7].split()[0])
            if atom_count <= 0:
                raise ValueError("原子数は正である必要があります。")
            volume = (4.0 / 3.0) * pi * radius**3
            if not isfinite(volume) or volume <= 0:
                raise ValueError("球体積が数値範囲外です。")
            density = atom_count / volume
            if not isfinite(density) or density <= 0:
                raise ValueError("数密度が数値範囲外です。")
            return density
        except (IndexError, ValueError, OverflowError) as error:
            raise ValueError(f"{cfg_path}: {error}") from error

    @staticmethod
    def _detect_if_free_format(path: Path) -> bool:
        """ファイル先頭行を見て自由形式(#002/#003)かどうか判定する。"""
        try:
            with open(path, "r", encoding="utf-8") as f:
                first_line = f.readline().strip()
                return first_line in {"#002", "#003"}
        except Exception:
            return False

    @property
    def is_free_format(self) -> bool:
        """現在使用中の実体が自由形式かどうかを返す。

        未初期化の場合は、既存 ``*.dat`` の読込みまたは初期ファイル生成を
        遅延実行してから判定する。
        """
        return isinstance(self._ensure_initialized(), RmcPotDatFree)

    def _ensure_initialized(self) -> Union[RmcPotDatFree, RmcPotDatFixed]:
        """必要な場合だけ初期化して、形式別の編集オブジェクトを返す。"""
        if self._impl is None:
            self.init()
        if self._impl is None:
            raise RuntimeError("RmcPotDat の初期化に失敗しました。")
        return self._impl

    def __getattr__(self, name: str) -> Any:
        """未定義の属性・メソッド呼び出しを内部実装へ転送する。

        ``init()`` が明示的に呼ばれていない場合は、最初の getter/setter 等の
        呼出時に遅延初期化する。
        """
        return getattr(self._ensure_initialized(), name)


def main() -> None:
    """自由形式 DAT を選択し、基本設定を書き込む利用例。

    Notes:
        ``sample_dat.dat`` が存在しない場合は、自由形式のデフォルト DAT を
        作成する。SNC 関係の操作は従来どおり ``RmcPotDatFree`` に委譲される。
    """
    dat = RmcPotDat(
        cfg_name="sample_dat",
        auto_write=False,
        use_free_format=True,
    )
    dat.set_comment("SiO2 sample", auto_write=False)
    dat.set_density(0.0665715652, auto_write=False)
    dat.set_cutoffs([1.9, 1.1, 1.9], auto_write=False)
    dat.write()
    print("generated: sample_dat.dat")


if __name__ == "__main__":
    main()
