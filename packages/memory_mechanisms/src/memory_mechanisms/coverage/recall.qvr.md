---
title: "Free recall, cued recall, and serial order"
---

This page covers buffer and search models of recall and one model of serial order. No row has a QVR test, and the joint law of recall order and latency in CMR is open. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Atkinson and Shiffrin 1968](../../memory_mechanisms.qvr.md#atkinson-and-shiffrin-1968), single-probe serial display Experiment 8, §V.A, Models I–III | Tokens indexed by position, ranked eviction, and transfer divided by occupancy. Model I uses graded strength with a list-size multiplier. Models II–III use one copy per item, with finite search or with disruption induced by failure. | Single-probe accuracy. Model I also gives the most-confident marginal. A joint law of rating and correctness needs a coupling. The exact count law of Model II requires an integer $R$, while the reported fit uses $R=3.15$. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/recall.qvr.md). The tested restriction is exact as per-probe restrictions |
| [Atkinson and Shiffrin 1968](../../memory_mechanisms.qvr.md#atkinson-and-shiffrin-1968), LTS free recall, §V.B and Table I, Models I–IV | Residence in the buffer, constant or occupancy-divided transfer, a fixed number of searches of the current list, and independent recovery per hit or persistent recoverability per item. Direct output from the buffer is removed, or predictions are restricted to LTS. | Inclusion in recall and the law of latent attempts. Recency in immediate recall, physical latency, and intrusions between lists require more structure. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/recall.qvr.md). The tested restriction is exact for the stated LTS-only variants |
| [Henson 1998](../../memory_mechanisms.qvr.md#henson-1998), Start–End Model (SEM), Eqs. 1–3 and Appendix B | Episodic tokens with item-position and group-position codes, a maximum within each type, suppression per type, a threshold, and categorical Gaussian competition, for a fixed list and grouping. Demonstrations 1–5 bypass the phonological stage. | Positional support, and exact output and omission weights per position if integrated under Gaussian competition. With the specified suppression update and fixed outputs, this gives the law of the single-trial response sequence. Joint noise and recoding are needed for the additional phonological and cross-trial predictions. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/recall.qvr.md). The tested restriction is exact as an analytic single-trial, one-stage readout and sequence; Component for the full variant |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.
