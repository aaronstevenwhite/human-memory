---
title: "Recognition"
---

This page covers three accounts of recognition judgments. The MINERVA 2 row is tested for fixed probes over a shared store, and the other two rows are derivations for fixed designs. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Hintzman 1984](../../memory_mechanisms.qvr.md#hintzman-1984), intensity and recognition criterion | Realized ternary traces and a criterion map common to the fixed probes. | Recognition probabilities in the shared-store fixture. Conditional similarity evidence can also be read out at ordered criteria. | QVR for joint binary outcomes over fixed probes |
| [Yonelinas 1994](../../memory_mechanisms.qvr.md#yonelinas-1994), dual-process receiver-operating characteristic (ROC), pp. 1343–1345 | A given recollection probability, a Gaussian equal-variance familiarity separation, and fixed confidence boundaries. Recollection is independent and is routed by the true list and the instruction to the appropriate extreme. New items have no recollection branch. | The whole finite confidence distribution and the cumulative ROC for inclusion, exclusion, and old/new judgments under the stated routing. The caller supplies the normal bin integrals. Partial recollection, endogenous criteria, and latency remain open. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/recognition.qvr.md). The tested restriction is exact as a finite readout |
| [Shiffrin and Steyvers 1997](../../memory_mechanisms.qvr.md#shiffrin-and-steyvers-1997), REM.1–5 and Appendix B | Sparse integer features, known comparison values, geometric base rates of features, storage and accuracy parameters, and activation filters and image identity specific to each variant. | The fixed-design law from study to recognition for REM.1, and the single-word odds for REM.2. The readouts of REM.3–5 and Appendix B preserve odds conditional on matching realized representations and thresholds. Random word generation and the full policies for repetition and extralist items remain open. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/recognition.qvr.md). The tested restriction is exact as a fixed-design reduction for REM.1 and a restriction of REM.2; Component elsewhere. The audit works the REM.1 odds of Fig. 1. |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.
