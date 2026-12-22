---
title: "Short-term and working memory"
---

This page covers buffer models of short-term storage, the working-memory framework, an interference model, and two models of continuous report. Only the direct route of the interference model has a test; the buffer experiments and the report models have derivations. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Atkinson and Shiffrin 1968](../../memory_mechanisms.qvr.md#atkinson-and-shiffrin-1968), Experiments 1–4, §§IV.A–D | A buffer of fixed size, the current cue-pair tokens, LTS trace strength, a policy for admission and eviction, and marked recovery and guessing. Study follows test. A trace is retained across reinforcements only for the same current pairing. Overt rank-sensitive eviction requires a recency convention for replacement within the buffer. | Joint correctness under supplied trial schedules and matched update conventions. This covers conditional lag curves, spacing for repeated pairings, and changes between covert and overt policies. Intrusions of earlier pairs and replication of the fits remain open. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/short_term.qvr.md). The tested restriction is exact as a finite conditional law. The audit works the lag-one accuracy of Experiment 1. |
| [Oberauer and Lin 2024](../../memory_mechanisms.qvr.md#oberauer-and-lin-2024), direct-route IM and IMcat, Eqs. 1–6, 9–13 and Appendix A | An item-by-cue binding matrix, finite cue and response grids, given profiles and similarities, primacy and retention, and no attentional focus or indirect path. | The full categorical vector at each probe and output position. This covers the direct-path signal for the three recency formulations in the inspected comparison. Focus, scanning, mediated retrieval, and the published fits remain open. | QVR |
| [Zhang and Luck 2008](../../memory_mechanisms.qvr.md#zhang-and-luck-2008), Fig. 1b and online methods and supplement | A given target angle, memory probability, and conditional report width, with fixed response bins and the von Mises and uniform integrals over those bins. | Probabilities of the report categories. Allocation across repeats and interventions on the probe or cue require a separate encoding law. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/short_term.qvr.md). The tested restriction is exact as an observation law |
| [van den Berg et al. 2012](../../memory_mechanisms.qvr.md#van-den-berg-et-al-2012), variable precision and fixed-precision comparators, SI Eqs. S1–S15 and S18–S23 | A circular noisy measurement plus independent motor error, with item precision drawn independently from the Gamma law whose mean depends on set size. In change localization, one item changes and the prior over its location is uniform. | Exact report masses over finite bins if the component integrals are given. A finite mixture over representative precisions approximates the variable-precision report law. The decision about the location of the change preserves the posterior ranking conditional on measurements and precisions. Exact random precision and continuous report generation are open. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/short_term.qvr.md). The tested restriction is exact for specified bin masses and for the conditional decision; Approximate for quadrature over precision |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.
