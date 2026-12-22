"""Check that a step program refuses a law that is not a probability law.

The interruption of `interaction` draws a gate with weights ``1 - q`` and
``q``. A probability ``q`` above one makes the first weight negative, and the
run must stop with the program's refusal of the law rather than return a
weight. The sequential composition and the interruption at valid
probabilities must run.
"""

from pathlib import Path

import pytest

from quivers.dsl import load
from quivers.qiec.execution import ExecutionFailure, ExecutionResult, run_named
from quivers.qiec.numbers import NumberDomain
from quivers.qiec.program_runtime import computation_runtime

SOURCE = Path(__file__).resolve().parents[1] / "src" / "interaction.qvr.md"


def interruption(q: float, outcome: int) -> ExecutionResult:
    """Run the module's interruption with the runtime that ``qvr test`` attaches.

    Parameters
    ----------
    q : float
        The probability of the interruption.
    outcome : int
        The observed outcome.

    Returns
    -------
    ExecutionResult
        The result of the run, whose value is the probability of the outcome.

    Raises
    ------
    ExecutionFailure
        If the program refuses the law of its gate.
    """
    module = load(SOURCE).qiec
    return run_named(
        module,
        "interruption",
        (q, outcome),
        runtime=computation_runtime(module, "interruption"),
        record_trace=False,
        numbers=NumberDomain(real="float64"),
    )


@pytest.mark.parametrize("q", [1.5, -0.5])
def test_gate_outside_the_unit_interval_is_refused(q: float) -> None:
    """Run the interruption at a probability outside ``[0, 1]`` and require an error.

    Parameters
    ----------
    q : float
        The probability of the interruption.

    Raises
    ------
    AssertionError
        If the run returns a value.
    """
    with pytest.raises(ExecutionFailure, match="finite nonnegative weights"):
        interruption(q, 0)


def test_valid_interruption_runs() -> None:
    """Run the interruption at ``q = 1/4`` and require its probability.

    Raises
    ------
    AssertionError
        If the probability of the interrupting outcome is not one quarter.
    """
    assert float(interruption(0.25, 0).value) == pytest.approx(0.25, abs=1e-15)
