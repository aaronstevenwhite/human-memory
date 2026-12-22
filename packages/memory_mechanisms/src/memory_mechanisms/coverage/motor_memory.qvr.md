---
title: "Procedural and motor memory"
---

This page covers motor adaptation, instance theory, and production compilation. The multirate recurrence of Smith et al. (2006) is tested; the contextual inference model is covered only for its analytic cases and for a filter with fixed parameters. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Heald et al. 2021](../../memory_mechanisms.qvr.md#heald-et-al-2021), COIN analytic channel and single-trial cases, SI §§5.2–5.3, Eqs. S53–S55 and S59–S60 | Fixed learned transitions and affine state dynamics, with absent or uninformative cues and no feedback in the channel phase, and with initial beliefs and state means independent. The single-feedback contrast uses zero baseline, zero drift and unit retention, a common gain and error, and given context weights. | The path of the motor command without feedback, and the conditional change between force-channel probes. The analytic cases use simplifying assumptions relative to the full inference model. | Exact for the stated analytic cases. The audit works the channel commands. |
| [Heald et al. 2021](../../memory_mechanisms.qvr.md#heald-et-al-2021), COIN filter and prior, Methods Eqs. 1–20 and SI Eqs. S5–S18, S37, Algs. 1–4 | A filter with fixed parameters and conditionally independent Gaussian states, finite contexts, a realized cue and numeric feedback, and a separate mixture component per context history. The finite-horizon prior keeps the tables and counts of both franchises. | The conditional motor expression and the Gaussian-mixture filtering law under fixed parameters. The discrete prior preserves the partitions of contexts and cues. Feedback-driven creation of contexts, parameter learning, and the nested likelihood calculation remain open for fitted COIN. | Exact for the conditional filter and the discrete prior as components; Open for the full fitted model |
| [Smith et al. 2006](../../memory_mechanisms.qvr.md#smith-et-al-2006), Eqs. 1 and 3, Methods and Figs. 2–3 | One or two retained states, fixed scalar gains and retention, a scalar environmental error, a force field or clamp, and a noiseless readout. | The motor output per trial, and stopping under a response-dependent clamp. One-sided or gain-specific learning needs separate assumptions. | QVR fixtures for the recurrence and an adaptive protocol, and an analytic translation of the cascade |
| [Logan 1988](../../memory_mechanisms.qvr.md#logan-1988), instance theory, Appendix A, Eqs. A1–A7 and Experiment 5 | Each eligible exposure to the attended item and goal is stored. Finishing times are independent, with fixed parent distributions. The closed-form joint readout assumes common-shape Weibull clocks with a common origin, which include exponential clocks. | The minimum-time law, and the joint binned winner and latency for the common-shape race. This preserves item-specific practice and distinct counts by task cue. A shared exact power exponent needs the stated clock assumptions. Unspecified strategy switching, cross-item transfer, and the response law for frequency estimates remain open. | Exact for the restricted race; Component for general timer survival |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.
