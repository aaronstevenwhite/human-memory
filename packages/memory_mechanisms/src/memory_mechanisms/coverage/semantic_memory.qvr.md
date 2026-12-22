---
title: "Semantic and associative memory"
---

This page covers spreading activation, MINERVA 2, and random walks on semantic networks. MINERVA 2 is the tested entry, and its tests concern the echo and one recognition fixture. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Hintzman 1984](../../memory_mechanisms.qvr.md#hintzman-1984), MINERVA 2, Eqs. 1–4 and pp. 97–100 | Ternary occurrence vectors, a realized store shared across probes, the original similarity denominator, and fixed criteria. The two-feature fixture retains each coordinate independently. | Echo intensity and content, content from a partial cue, and the joint response masses for old/old and mixed probes in the checked study. Learning to criterion, iterative probes, and intervention on the compressed state remain open. | QVR fixtures, and an algebraic factorization into support blocks |
| [Abbott et al. 2015](../../memory_mechanisms.qvr.md#abbott-et-al-2015), four graph walks, Eqs. 2–4, and cluster-only walk, Eq. 6 | A fixed finite directed weight graph, the current vertex, the eligible response set, the visited eligible vertices, and the walk index with the previous first-hit index. The reset option samples the outgoing column of the cue on that step. The walk horizon and the initial vertex are matched. | The joint law of first-visit response order, intervening step counts, and exhaustion of the walk horizon. Training or estimating the graph, a physical law of response time, and strategic patch-leaving are separate commitments. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/semantic.qvr.md). The tested restriction is exact for the stated finite walks |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.
