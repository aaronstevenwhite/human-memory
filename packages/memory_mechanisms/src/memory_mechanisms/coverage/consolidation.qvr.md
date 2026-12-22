---
title: "Consolidation and neural mechanisms"
---

This page covers attractor networks, a synaptic cascade, and two accounts of systems consolidation. The tested row is one asynchronous update of a binary Hopfield network that completes a corrupted pattern. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Hopfield 1982](../../memory_mechanisms.qvr.md#hopfield-1982), Eqs. 1–3 | A binary state, a zero diagonal, thresholds, and given one-hot site attempts. A tie retains the bit. | The state trajectory conditional on the same attempt order, and its mixture under a shared law on schedules. The published clock and capacity simulations remain open. | QVR, in a corrupted-pattern fixture |
| [Fusi et al. 2005](../../memory_mechanisms.qvr.md#fusi-et-al-2005), synaptic cascade, Fig. 2 and Eqs. 4–12 | A sign and a metaplastic depth per synapse, marked attempts at potentiation or depression, and transition probabilities per depth, for a fixed finite event schedule. Products over synapses assume conditional independence. | The occupancy trajectory and the expressed efficacy conditional on the attempts. For Poisson clocks, truncation omits a Poisson tail. The continuous-time law and the map to human behavior remain open. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/consolidation.qvr.md). The tested restriction is exact as a conditional jump chain |
| [McClelland et al. 1995](../../memory_mechanisms.qvr.md#mcclelland-et-al-1995), Complementary Learning Systems (CLS), Fig. 14 and Eqs. 3–9 | Discrete hippocampal and cortical strengths, decay and transfer rates, a fixed replay interval and lesion time, and retrieval and guessing probabilities. | The strength paths of the two compartments and the conditional response probabilities for intact and lesioned trajectories. The separate cortical network simulations and the hippocampal learning mechanism remain open. | QVR, in the [example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/consolidation.qvr.md). The tested restriction is exact for the simplified model; Component for the readout of the neural simulation |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.

McClelland et al. specify Complementary Learning Systems (CLS) at three levels. Their functional account links the rapid encoding of conjunctions to slow neocortical learning from interleaved episodes. Their neural simulations train a three-layer cortical network and use a modeled hippocampal signal as a source of training examples. One simulation reinstates the target association once per day until the lesion, at constant hippocampal strength. The other draws background examples, interleaves discrimination training with replay, gives each exposure its own decaying trace, and samples reinstatements that depend on those traces.

In the second simulation, given trace strengths $H_i$ and a per-trace parameter $R$, the hippocampal retrieval gate succeeds with probability $1-\prod_i(1-RH_i)$ under independent attempts, and the cortical response is consulted after a failure. That gate is expressible as a finite composition of branches. This leaves open the history of cortical learning and its generalization under modified interleaving ([McClelland et al., 1995, pp. 440–444 and Figs. 12–13](../../memory_mechanisms.qvr.md#mcclelland-et-al-1995)).
