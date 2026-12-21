---
title: "Consolidation and neural mechanisms"
---

This page covers attractor networks, a synaptic cascade, and two accounts of systems consolidation. The tested row is one asynchronous update of a binary Hopfield network that completes a corrupted pattern. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Hopfield 1982](../../memory_mechanisms.qvr.md#hopfield-1982), Eqs. 1–3 | A binary state, a zero diagonal, thresholds, and given one-hot site attempts. A tie retains the bit. | The state trajectory conditional on the same attempt order, and its mixture under a shared law on schedules. The published clock and capacity simulations remain open. | QVR, in a corrupted-pattern fixture |
| [Fusi et al. 2005](../../memory_mechanisms.qvr.md#fusi-et-al-2005), synaptic cascade, Fig. 2 and Eqs. 4–12 | A sign and a metaplastic depth per synapse, marked attempts at potentiation or depression, and transition probabilities per depth, for a fixed finite event schedule. Products over synapses assume conditional independence. | The occupancy trajectory and the expressed efficacy conditional on the attempts. For Poisson clocks, truncation omits a Poisson tail. The continuous-time law and the map to human behavior remain open. | Exact as a conditional jump chain |
| [McClelland et al. 1995](../../memory_mechanisms.qvr.md#mcclelland-et-al-1995), Complementary Learning Systems (CLS), Fig. 14 and Eqs. 3–9 | Discrete hippocampal and cortical strengths, decay and transfer rates, a fixed replay interval and lesion time, and retrieval and guessing probabilities. | The strength paths of the two compartments and the conditional response probabilities for intact and lesioned trajectories. The separate cortical network simulations and the hippocampal learning mechanism remain open. | Exact for the simplified model; Component for the readout of the neural simulation |
| [Spens and Burgess 2024](../../memory_mechanisms.qvr.md#spens-and-burgess-2024), modern Hopfield teacher, SI Eq. 3 and main Methods | Fixed stored columns, an inverse temperature, a given partial or noise cue, and common iteration and stopping rules. | The continuous-valued vector at each deterministic update and the conditional replay output. A replay mixture requires the same cue law. Teacher–student training, the effects of experimental lesions, the decoder, and changes in semantic recall across training remain open. | Component |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.

In the synaptic cascade of Fusi et al., a state $(\sigma,i)$ contains the expressed sign of a synapse and its metaplastic depth. On a positive attempt, a weak synapse at depth $i$ switches to the most plastic level of the strong sign with probability $q_i$, and a strong synapse at depth $i$ moves one level deeper with probability $p_i^+$ where a deeper level exists. Allocate the remaining probability to no change. Negative attempts implement the complementary transitions with the parameters that Fusi et al. give.

Two states with the same sign can have different switch probabilities, and so strength alone fails to preserve the joint kernel of the response and the next state. Explicit weighted branches on the full depth state give the same trajectory conditional on a finite schedule of attempts. For several conditionally independent synapses, the product kernel gives the joint occupancy, and the projection onto efficacy yields the corresponding cohort readout.

For independent Poisson attempt times of rate $r$, with the mixture of attempt signs represented by the transition matrix $P$, the row vector of state probabilities evolves with generator $r(P-I)$. A computation over a finite number of attempts approximates the marginal at a fixed time by the Poisson mixture up to a cutoff $K$, with omitted mass $\Pr[N_r(t)>K]$. Exact integration over attempt times and the map from neural state to behavior remain separate questions ([Fusi et al., 2005, Fig. 2 and Experimental Procedures](../../memory_mechanisms.qvr.md#fusi-et-al-2005)).

McClelland et al. specify Complementary Learning Systems (CLS) at three levels. Their functional account links the rapid encoding of conjunctions to slow neocortical learning from interleaved episodes. Their neural simulations train a three-layer cortical network and use a modeled hippocampal signal as a source of training examples. One simulation reinstates the target association once per day until the lesion, at constant hippocampal strength. The other draws background examples, interleaves discrimination training with replay, gives each exposure its own decaying trace, and samples reinstatements that depend on those traces.

In the second simulation, given trace strengths $H_i$ and a per-trace parameter $R$, the hippocampal retrieval gate succeeds with probability $1-\prod_i(1-RH_i)$ under independent attempts, and the cortical response is consulted after a failure. That gate is expressible as a finite composition of branches. This leaves open the history of cortical learning and its generalization under modified interleaving ([McClelland et al., 1995, pp. 440–444 and Figs. 12–13](../../memory_mechanisms.qvr.md#mcclelland-et-al-1995)).

A separate fit by McClelland et al. uses scalar hippocampal and cortical strengths $H$ and $S$ with initial values in $[0,1]$, hippocampal and cortical decay rates $D_h$ and $D_c$, and a consolidation gain $C$ equal to the learning rate times the reinstatement rate. The discrete update printed in their Eqs. 3–5 is

$$
H'=(1-D_h)H,\qquad
S'=(1-D_c-CH)S+CH .
$$

One step of this update has the affine form of `update` in [`memory_mechanisms.motor`](../motor.qvr.md), applied to the vector $(H,S)$ with retention $(1-D_h,1-D_c-CH)$, sensitivity $(0,C)$, and scalar input $H$. Since the cortical retention depends on the current $H$, the retention vector must be recomputed before each step, and so `adapt`, which holds retention fixed over a schedule, does not express the trajectory. Set $H=0$ after the lesion, preserving $S$.

For a single evaluation, given replay up to the selected lesion time and a fixed test delay, hippocampal retrieval succeeds with probability $R_h H$, cortical retrieval on the fallback branch succeeds with probability $R_c S$, and a guess after both fail is correct with probability $b_p$. The finite readout shared by these branches is $R_hH+(1-R_hH)[R_cS+(1-R_cS)b_p]$, which is Eqs. 6–9. Matching the state and administering the lesion at the same step preserves the state trajectory and the conditional response probability.

This translation concerns the recurrence for expected cortical strength that McClelland et al. print for the simplified model. A stochastic trajectory of individually replayed episodes, the backpropagation simulations, and an account of the detail that remains after hippocampal damage each make additional commitments ([McClelland et al., 1995, Fig. 14 and Eqs. 3–9](../../memory_mechanisms.qvr.md#mcclelland-et-al-1995)).

Spens and Burgess use a modern Hopfield network as the teacher. Keep the stored patterns $x_i$, the cue $\xi$, and the inverse temperature $\beta$ explicit. `pool` in [`memory_mechanisms.association`](../association.qvr.md), with match $w_i=\exp(\beta x_i^\top\xi)$, can accumulate the pair $(\sum_i w_ix_i,\sum_i w_i)$, and dividing its first component by its second gives Supplementary Eq. 3. This preserves the full update for each fixed cue, and thus for every finite sequence of such updates under the same stopping rule.

The basic simulated teacher uses $\beta=20$. Treating a large finite $\beta$ as a literal argmax generally changes the output. The distribution of noise cues also determines which attractor is replayed, even when the update is matched exactly ([Spens and Burgess, 2024, Methods and Supplementary A.2.2](../../memory_mechanisms.qvr.md#spens-and-burgess-2024)).

The student in those simulations learns a variational model from replayed teacher outputs using a reconstruction loss and a penalty on the latent distribution. In the extended model, a change in the student's reconstruction changes the sensory mask used for hippocampal encoding, and recall decodes conceptual features before overwriting predicted details with stored sensory details. If two students have different parameters while their teacher stores coincide, some identical cues or replay episodes will produce different subsequent images, and so a translation of state that keeps only the associative store cannot preserve this law. The reconstruction and lure effects that Spens and Burgess report compare different readouts across tasks. The simulation also leaves the long-term deletion of teacher traces and the dynamics of capacity unspecified ([Spens and Burgess, 2024, Figs. 1–7 and Supplementary A.1–A.2](../../memory_mechanisms.qvr.md#spens-and-burgess-2024)).
