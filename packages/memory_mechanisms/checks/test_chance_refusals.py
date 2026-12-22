"""Check that the chance effect refuses weights that are not a law.

`memory_mechanisms.chance` defines three computations whose draws are
invalid: weights that are all zero, a negative weight, and a flip with
probability above one. Each must stop with the error of `positive_parameter`
rather than return a value.
"""

from pathlib import Path

import pytest

from quivers.dsl import load
from quivers.qiec.execution import ExecutionFailure, run_named

SOURCE = Path(__file__).resolve().parents[1] / "src" / "memory_mechanisms" / "chance.qvr.md"


@pytest.mark.parametrize("name", ["all_zero", "negative", "above_one"])
def test_invalid_draw_is_refused(name: str) -> None:
    """Run one invalid draw and require an error.

    Parameters
    ----------
    name : str
        The computation of the chance module that draws from invalid weights.

    Raises
    ------
    AssertionError
        If the computation returns a value.
    """
    program = load(SOURCE)
    with pytest.raises(ExecutionFailure, match="positive_parameter requires finite strictly positive"):
        run_named(program.qiec, name, ())
