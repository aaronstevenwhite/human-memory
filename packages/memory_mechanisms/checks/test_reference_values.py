"""Derive the expected values of the response-rule and context tests independently.

Each expected value written in a QVR test below is recomputed here from its
closed form in 50-digit decimal arithmetic, and the test line that states it
must appear verbatim in the literate module, so that a changed literal or a
changed derivation fails this check.
"""

from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

getcontext().prec = 50

SOURCE = Path(__file__).resolve().parents[1] / "src" / "memory_mechanisms"
E = Decimal(1).exp()
ROOT_TWO_E = (2 * E).sqrt()


def lines(module: str) -> set[str]:
    """Return the stripped lines of a literate module.

    Parameters
    ----------
    module : str
        The module's file stem under ``src/memory_mechanisms``.

    Returns
    -------
    set[str]
        Every line of the file with surrounding whitespace removed.
    """
    text = (SOURCE / f"{module}.qvr.md").read_text(encoding="utf-8")
    return {line.strip() for line in text.splitlines()}


def check(module: str, call: str, literal: str, exact: Decimal, tolerance: Decimal) -> None:
    """Check one stated expectation against its closed form.

    Parameters
    ----------
    module : str
        The module whose test states the expectation.
    call : str
        The expression on the left of ``==`` in the QVR test.
    literal : str
        The expected value as the QVR test writes it.
    exact : Decimal
        The value of the closed form.
    tolerance : Decimal
        The largest admissible difference between the literal and the closed form.

    Raises
    ------
    AssertionError
        If the test line is missing or the literal is farther than the tolerance
        from the closed form.
    """
    assert any(
        line.startswith(f"expect {call} == {literal} within") for line in lines(module)
    ), f"{module}: no test states {call} == {literal}"
    assert abs(Decimal(literal) - exact) <= tolerance, (call, literal, exact)


def softmax(strengths: list[Decimal], scale: Decimal) -> list[Decimal]:
    """Return the softmax of the strengths divided by the scale, without a shift.

    Parameters
    ----------
    strengths : list[Decimal]
        The activations.
    scale : Decimal
        The Gumbel scale.

    Returns
    -------
    list[Decimal]
        The choice probabilities.
    """
    weights = [(value / scale).exp() for value in strengths]
    total = sum(weights)
    return [weight / total for weight in weights]


def test_gumbel_closed_forms() -> None:
    """The Gumbel rule at scales one, two and three eighths, and at large strengths.

    ``ratio_scores`` applies the rule to the scores $(1 - \\log 2, -\\log 4)$.
    """
    scores = [1 - Decimal(2).ln(), -Decimal(4).ln()]
    cases = [
        ("ratio_scores(1.0", 2 * E / (2 * E + 1), softmax(scores, Decimal(1))),
        ("ratio_scores(2.0", ROOT_TWO_E / (ROOT_TWO_E + 1), softmax(scores, Decimal(2))),
        ("gumbel_entry([0.875, 0.5], 0.375", E / (1 + E), softmax([Decimal("0.875"), Decimal("0.5")], Decimal("0.375"))),
    ]
    literals = {
        "ratio_scores(1.0": ("0.8446375965030364", "0.15536240349696362"),
        "ratio_scores(2.0": ("0.6998478812491185", "0.3001521187508816"),
        "gumbel_entry([0.875, 0.5], 0.375": ("0.7310585786300049", "0.2689414213699951"),
    }
    for arguments, first, direct in cases:
        assert abs(first - direct[0]) < Decimal("1e-40")
        expected = (first, 1 - first)
        for index in (0, 1):
            check(
                "interference",
                f"{arguments}, {index})",
                literals[arguments][index],
                expected[index],
                Decimal("1e-16"),
            )
    large = (1 / (1 + E), E / (1 + E))
    for index, literal in enumerate(("0.2689414213699951", "0.7310585786300049")):
        check("interference", f"gumbel_entry([1000.0, 1001.0], 1.0, {index})", literal, large[index], Decimal("1e-16"))


def test_proportional_rule_of_signed_strengths() -> None:
    """Strengths 3 and -1 divided by their sum, 2."""
    total = Fraction(3) + Fraction(-1)
    assert (Fraction(3) / total, Fraction(-1) / total) == (Fraction(3, 2), Fraction(-1, 2))
    rows = lines("interference")
    assert "expect proportional_entry([3.0, -1.0], 0) == 3/2 exactly" in rows
    assert "expect proportional_entry([3.0, -1.0], 1) == -1/2 exactly" in rows


def test_unit_and_unchecked_drift() -> None:
    """The unit vector of (3, 4), and drift at rate 2 and with an input of length 2."""
    length = (Decimal(3) ** 2 + Decimal(4) ** 2).sqrt()
    check("context", "unit_entry([3.0, 4.0], 0)", "0.6", Decimal(3) / length, Decimal(0))
    check("context", "unit_entry([3.0, 4.0], 1)", "0.8", Decimal(4) / length, Decimal(0))

    def rho(beta: Decimal, overlap: Decimal) -> Decimal:
        return (1 - beta**2 + (beta * overlap) ** 2).max(Decimal(0)).sqrt() - beta * overlap

    fast = rho(Decimal(2), Decimal(0))
    check("context", "unchecked_drift([0.0, 1.0], 2.0, 0)", "0.0", fast * 1, Decimal(0))
    check("context", "unchecked_drift([0.0, 1.0], 2.0, 1)", "2.0", Decimal(2) * 1, Decimal(0))
    slow = rho(Decimal("0.6"), Decimal(0))
    check("context", "unchecked_drift([0.0, 2.0], 0.6, 0)", "0.8", slow, Decimal(0))
    check("context", "unchecked_drift([0.0, 2.0], 0.6, 1)", "1.2", Decimal("0.6") * 2, Decimal(0))


def test_synchronous_and_asynchronous_updates() -> None:
    """Hopfield's rule from (1, 0, 1) on the weights that store (1, 1, 0)."""
    pattern = [1, 1, 0]
    centered = [2 * bit - 1 for bit in pattern]
    weights = [[0 if i == j else centered[i] * centered[j] for j in range(3)] for i in range(3)]

    def field(state: list[int], unit: int) -> int:
        return sum(weights[unit][j] * state[j] for j in range(3))

    def updated(state: list[int], unit: int) -> int:
        value = field(state, unit)
        return 1 if value > 0 else 0 if value < 0 else state[unit]

    start = [1, 0, 1]
    together = [updated(start, unit) for unit in range(3)]
    one_at_a_time = list(start)
    for unit in range(3):
        one_at_a_time[unit] = updated(one_at_a_time, unit)
    assert together == [0, 0, 0]
    assert one_at_a_time == [0, 0, 1]
    rows = lines("association")
    for index, value in enumerate(together):
        assert f"expect synchronous({index}) == {value}.0 within 0" in rows
    for index, value in enumerate(one_at_a_time):
        assert f"expect asynchronous({index}) == {value}.0 within 0" in rows
