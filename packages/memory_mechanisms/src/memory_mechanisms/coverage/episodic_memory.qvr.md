---
title: "Episodic and contextual memory"
---

This page covers the temporal context model and three of its successors. The package tests the geometry of a context update; every retrieval law in this table is either derived on paper under stated conditions or open. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Howard and Kahana 2002](../../memory_mechanisms.qvr.md#howard-and-kahana-2002), original Temporal Context Model (TCM), Eqs. 1–14 and §4 | Orthonormal item codes, a unit initial context, unit nonzero inputs, a nonzero mixed retrieval context, a drift rate in $(0,1)$, item-specific scaling of the retrieved column and of post-drift binding, separate handling of zero inputs, and fixed schedules of current-list candidates and distractors. | The study state, the law of the first choice, and one recall transition conditional on matched eligibility. This includes immediate, delayed, and continual-distractor schedules with the same effective distractor inputs. Later output control, intrusions, stopping, and elapsed recall times are open. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/episodic.qvr.md). The tested restriction is exact for the study and early-output law |
| [Paron et al. 2025](../../memory_mechanisms.qvr.md#paron-et-al-2025), TCM-DR, Eqs. 1–11 and §4 | Positive row and column totals, a simplex context, normalized bidirectional reads, and power sharpening. The association matrix is held fixed during each search, and initialization, thresholds, and deadline are matched. | The encoded state and the discrete retrieval trajectory, including the item or omission and the iteration latency conditional on inputs. The .7/.8 threshold discrepancy, the implementation of cross-search suppression, and the continuous population mixture remain outside this equality. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/episodic.qvr.md). The tested restriction is exact as a conditional discrete law |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.
