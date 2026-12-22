---
title: "Retrieval and forgetting"
---

This page covers forgetting curves and retrieval by temporal distinctiveness. The tested row is the first probe of a second session in a time-variant ACT-R model, which the package example computes. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Murre and Dros 2015](../../memory_mechanisms.qvr.md#murre-and-dros-2015), savings replication and Memory Chain Model (MCM), pp. 3–7 and 15–20, Tables 1–5 | The same relearning criterion and cost measure, with a positive initial learning cost. For MCM, two exponential stores, linear transfer, zero initial strength in the second store, and an additive readout. | Savings as a functional of the stopping records. The summed retention curve of MCM is equivalent to a two-exponential curve after translating amplitudes. The aggregate law leaves relearning paths, first-probe accuracy, and the cause of the day-one deviation open. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/forgetting.qvr.md). The tested restriction is exact as a functional and an aggregate curve |
| [Brown et al. 2007](../../memory_mechanisms.qvr.md#brown-et-al-2007), SIMPLE, Eqs. 1–6 and Appendix Table A1 | One trace per episode, positive ages at each probe, a finite competitor set, fixed psychological coordinates and attention weights, a response schedule, and threshold parameters. | Conditional confusion probabilities and reported retention probabilities, including fixed-schedule summaries of serial and free recall. The appendix uses the serial diagonal and capped column sums for free recall. A joint law of free-recall order or latency remains unspecified. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/forgetting.qvr.md). The tested restriction is exact for conditional scores and published marginals. The audit works the summaries of Table A1. |
| [van der Velde et al. 2026](../../memory_mechanisms.qvr.md#van-der-velde-et-al-2026), Eqs. 1, 2 and 5 | A fixed encounter history, interval-specific parameters, positive effective ages, and the first probe of the second session. | The Bernoulli recall probability given history and parameters. Fitting, the learning policy, and full ACT-R competition remain open. | QVR, in the [example](../examples/fact_recall.qvr.md) |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.
