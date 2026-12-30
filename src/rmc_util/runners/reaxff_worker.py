"""標準入出力で周期構造の ReaxFF 全系エネルギーを評価する。"""

# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)

import json
import sys
from math import isfinite
from typing import Any, Dict, Set, TextIO, Tuple

import numpy as np


def _read_message(line: str, fields: Set[str]) -> Dict[str, Any]:
    """JSON オブジェクトに必要なフィールドを確認する。"""
    if line == "":
        raise ValueError("Missing initialization message")
    message = json.loads(line)
    if not isinstance(message, dict) or set(message) != fields:
        names = ", ".join(sorted(fields))
        raise ValueError(f"Expected a JSON object with fields: {names}")
    return message


def _read_array(values: Any, shape: Tuple[int, int], name: str) -> np.ndarray:
    """指定の形状を持つ有限な実数の座標または格子を取り出す。"""
    array = np.asarray(values)
    if array.shape != shape or array.dtype.kind not in "iuf":
        raise ValueError(f"{name} must be a real array with shape {shape}")
    if not np.isfinite(array).all():
        raise ValueError(f"{name} must contain only finite values")
    return array


def _write_reply(output: TextIO, reply: Dict[str, Any]) -> None:
    """親プロセスが即座に読めるよう、1行分の応答を書き出す。"""
    print(json.dumps(reply, allow_nan=False), file=output, flush=True)


def _serve(output: TextIO) -> None:
    """初期化で受け取った係数と周期セルを、標準入力の EOF まで共用する。"""
    from rmc_util.potential_reaxff import ReaxffPotential

    settings = _read_message(
        sys.stdin.readline(),
        {"force_field_path", "symbols", "cell", "total_charge"},
    )
    force_field_path = settings["force_field_path"]
    if not isinstance(force_field_path, str) or not force_field_path.strip():
        raise ValueError("force_field_path must be a nonempty string")

    symbols = settings["symbols"]
    if not isinstance(symbols, list) or not symbols:
        raise ValueError("symbols must be a nonempty list of atom labels")
    for symbol in symbols:
        if not isinstance(symbol, str) or not symbol.strip():
            raise ValueError("symbols must contain one nonempty label per atom")

    cell = _read_array(settings["cell"], (3, 3), "cell")
    handedness, log_volume = np.linalg.slogdet(cell)
    if handedness != 1 or not isfinite(log_volume):
        raise ValueError("cell must be nonsingular and right-handed")

    total_charge = settings["total_charge"]
    if type(total_charge) not in (int, float) or not isfinite(total_charge):
        raise ValueError("total_charge must be a finite number")

    evaluator = ReaxffPotential(force_field_path)
    _write_reply(output, {"status": "ready"})
    for line in sys.stdin:
        request = _read_message(line, {"positions"})
        positions = _read_array(request["positions"], (len(symbols), 3), "positions")
        energy, _ = evaluator.evaluate(
            symbols,
            positions,
            cell,
            total_charge=total_charge,
        )
        _write_reply(output, {"energy_kcal_mol": float(energy)})


def main() -> int:
    """初期化と配置を改行区切りの JSON で読み、応答を標準出力に返す。"""
    output = sys.stdout
    # 評価器からのメッセージを、親プロセス向けの JSON 応答から分ける。
    sys.stdout = sys.stderr
    try:
        _serve(output)
    except BrokenPipeError:
        return 1
    except Exception as error:
        _write_reply(output, {"error": f"{type(error).__name__}: {error}"})
        return 1
    finally:
        sys.stdout = output
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
