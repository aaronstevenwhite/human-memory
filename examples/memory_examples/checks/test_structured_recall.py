"""Check that the authored recall scorer uses the complete, ordered support."""

from pathlib import Path

import torch

from quivers.dsl import load
from quivers.qiec.execution import run_named
from quivers.structural.runtime import FiniteDecoderSupport, structural_runtime_configuration
from quivers.structural.signature import Term


def test_structured_recall() -> None:
    path = Path(__file__).resolve().parents[1] / "src/memory_examples/structured_recall.qvr.md"
    default_dtype = torch.get_default_dtype()
    try:
        torch.set_default_dtype(torch.float64)
        check_recall(path)
    finally:
        torch.set_default_dtype(default_dtype)


def check_recall(path: Path) -> None:
    program = load(path)
    encoder = program.encoders["Encode"]
    decoder = program.decoders["Decode"]
    first = Term(op="Token", args=("a",))
    second = Term(op="Token", args=("b",))
    order = Term(op="Ordered", args=(first, second))
    reversal = Term(op="Ordered", args=(second, first))
    expected = (
        {Term(op="Omission", args=())}
        | {Term(op="Item", args=(name,)) for name in ("a", "b")}
        | {
            Term(op="Ordered", args=(left, right))
            for left in (first, second)
            for right in (first, second)
        }
    )

    support = FiniteDecoderSupport.complete(decoder, sort="Recall", max_candidates=7)
    assert set(support.candidates) == expected
    code = encoder(order)
    torch.testing.assert_close(code - encoder(reversal), encoder(second) - encoder(first))

    runtime = structural_runtime_configuration(program.qiec, program)
    law = run_named(program.qiec, "Decode.law", (code,), runtime=runtime).value
    points_and_masses = tuple(law.weighted_support())
    assert len(points_and_masses) == 7
    joint = torch.stack([mass for _, mass in points_and_masses])
    assert torch.isfinite(joint).all()
    torch.testing.assert_close(joint.exp().sum(), code.new_ones(()))

    cue = points_and_masses[0][0]
    cue_code = run_named(program.qiec, "Encode", (cue,), runtime=runtime).value
    cue_law = run_named(program.qiec, "Decode.law", (cue_code,), runtime=runtime).value
    for response, expected_mass in cue_law.weighted_support():
        mass = run_named(program.qiec, "score", (cue, response), runtime=runtime).value
        torch.testing.assert_close(mass, expected_mass)

    omitted = Term(op="Omission", args=())
    drawn = program.run("recall", omitted, seed=481).value
    assert drawn in expected
    observed = program.run("score", omitted, drawn).value
    omission_code = encoder(omitted)
    torch.testing.assert_close(observed, decoder.log_prob(drawn, omission_code, sort="Recall"))
