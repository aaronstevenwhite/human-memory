---
title: "Episodic and contextual memory"
---

This page covers the temporal context model and three of its successors. The package tests the geometry of a context update; every retrieval law in this table is either derived on paper under stated conditions or open. The first section gives the coverage table for these models, and the second derives its rows.

## Model coverage

The last column uses the terms that [Model coverage](../coverage.qvr.md) defines.

| Source and specification | State, parameters, and experiment | Preserved observable and boundary | Status |
|---|---|---|---|
| [Howard and Kahana 2002](../../memory_mechanisms.qvr.md#howard-and-kahana-2002), original Temporal Context Model (TCM), Eqs. 1–14 and §4 | Orthonormal item codes, a unit initial context, unit nonzero inputs, a nonzero mixed retrieval context, a drift rate in $(0,1)$, item-specific scaling of the retrieved column and of post-drift binding, separate handling of zero inputs, and fixed schedules of current-list candidates and distractors. | The study state, the law of the first choice, and one recall transition conditional on matched eligibility. This includes immediate, delayed, and continual-distractor schedules with the same effective distractor inputs. Later output control, intrusions, stopping, and elapsed recall times are open. | Exact for the study and early-output law |
| [Polyn et al. 2009](../../memory_mechanisms.qvr.md#polyn-et-al-2009), original Context Maintenance and Retrieval (CMR), Eqs. 1–10 and Appendices A–C | Temporal and source subregions, item and source features, separate drift and binding gains, pre-experimental matrices, post-item study context, and an orthogonal task-boundary input where one is specified. | The trajectory of study context, the learned association blocks, the values of the retrieval cue, and reinstatement conditional on a given recall prefix and boundary schedule. Random race winners, the handling of repeats with persistent inhibition, deadlines, and the joint law of order and latency require the accumulator. | Component. The unit geometry has a QVR fixture, and the whole retrieval law is open. |
| [Lohnas et al. 2015](../../memory_mechanisms.qvr.md#lohnas-et-al-2015), continuous-memory CMR (CMR2), Eqs. 1–2, A1–A8, and erratum | Binding to the previous context and session-wide matrices, supplied semantics and boundary events, the top activated candidates, retrieval thresholds updated on every generated winner, and context-based editing. The list-before-last task uses an additional mode and a contextual reference. | Conditional paths of context and thresholds, and records of immediate and externalized free recall from a common timed sequence of generated winners. The erratum changes the list-before-last rule and the fitted parameters. The joint random race, the fitted intrusion rates, and controls over task-dependent drift remain open. | Component |
| [Paron et al. 2025](../../memory_mechanisms.qvr.md#paron-et-al-2025), TCM-DR, Eqs. 1–11 and §4 | Positive row and column totals, a simplex context, normalized bidirectional reads, and power sharpening. The association matrix is held fixed during each search, and initialization, thresholds, and deadline are matched. | The encoded state and the discrete retrieval trajectory, including the item or omission and the iteration latency conditional on inputs. The .7/.8 threshold discrepancy, the implementation of cross-search suppression, and the continuous population mixture remain outside this equality. | Exact as a conditional discrete law |

## Primary model audit

The audit takes the models of the table in turn and states what a translation into the operations of the package preserves.

In the original Temporal Context Model (TCM) of Howard and Kahana (2002), let the item codes $f_i$ be orthonormal and let $u_i=M^{FT}f_i$ be the input that item $i$ retrieves. `drift` updates the unit context $t_i$ with a unit input $u_i$ and a rate $0<\beta<1$. An unfilled interval has no input and leaves $t$ unchanged. It thus makes no call to `drift`, which would scale the context by $\sqrt{1-\beta^2}$ if given a zero input.

At encoding, assume that $c u_i+t_i\ne 0$, where $c$ controls the relative weight of the retrieved prior context and the context just encoded, and let $B_i=\|c u_i+t_i\|^{-1}$ and $A_i=cB_i$. Since `bind` adds the outer product of a value and a key, two calls give the updates of the two learned associations.

$$
M^{FT}_{i+1}=M^{FT}_i+\big[(A_i-1)u_i+B_i t_i\big]f_i^\top,\qquad
M^{TF}_{i+1}=M^{TF}_i+f_i t_i^\top .
$$

The first identity follows by expanding the projection onto the unit vector $f_i$ in Eq. 12. It changes only the column that $f_i$ probes in the basis of item codes, and so the inputs of orthogonal items are unchanged. The second uses the context after the item and starts each list with an empty matrix. Given matched initial matrices and the same distractor inputs, the two executions are thus equal at each study step. The effective distractor interval in the published fits is a parameter ([Howard and Kahana, 2002, Eqs. 1–12 and Table 1](../../memory_mechanisms.qvr.md#howard-and-kahana-2002)).

At test, each eligible item $j$ has the score $a_j=f_j^\top M^{TF}t$. The choice rule of Eq. 13 is stated in terms of squared distance, and the terms common to item codes of equal norm cancel, which leaves the exponential rule of `gumbel_probabilities` with scale $\psi/2$. Given the same first output, the context that it learned is fed back by reading $M^{FT}$ and applying `drift`, and the categorical readout is repeated on the same eligible set.

This pair of choices preserves the probabilities of the first output and the contribution of the first transition to the lag curve, under the same analysis and the same rules of eligibility. These early outputs are what Howard and Kahana evaluate. Later recall requires further rules for editing or inhibiting repetitions, and no common clock or stopping law follows from the two draws ([Howard and Kahana, 2002, Eqs. 13–14 and §§4–5](../../memory_mechanisms.qvr.md#howard-and-kahana-2002)).

The original Context Maintenance and Retrieval model (CMR) of Polyn et al. (2009) has a temporal context and a source context, together with a feature-to-context matrix and a context-to-feature matrix. A translation initializes these matrices from the pre-experimental blocks of the source and from the stated initial context. It applies the pre-experimental and experimental gains separately for each destination subregion or block of associations, including the restrictions on gains that are specific to source and the primacy schedule for the context-to-feature matrix.

If $f_i$ is a vector of item and source features and $c_i$ is the context after that study item has been processed, then the increment to the feature-to-context association is proportional to $c_i f_i^\top$ and the increment to the context-to-feature association is proportional to $f_i c_i^\top$. Separate calls to `bind` give the scaled increments to each block, and `read`, `unit`, and `drift` give the corresponding matrix input and the separately normalized updates. The context index must be the one that the equations of Polyn et al. specify, since moving the binding across the drift step generally changes the learned matrices ([Polyn et al., 2009, Eqs. 1–9 and Appendices A–C](../../memory_mechanisms.qvr.md#polyn-et-al-2009)).

At study, an appropriately orthogonal input disrupts the context at a task boundary without storing a word there. At test, the retrieved features include the item and omit the source feature that was presented externally, and so the update to the source context depends on reinstatement.

Induction over the study schedule and over a given sequence of prior test winners shows that the two executions agree on $c$, on the association blocks, and on the next cue input $M^{CF}c$. The agreement extends to the state of the disjoint blocks after specified changes to task boundaries or association gains, provided that those changes affect both executions at the same event.

This is an equality of components, conditional on the recalled items. The unconditional record of recall also depends on the accumulators, their noise and resets, and the stopping law. Two trials with equal $M^{CF}c$ can have different laws for the next output when their inhibition states differ. A conditional match on the recalled items thus leaves open the explanatory claims about clustering and inter-response times ([Polyn et al., 2009, Fig. 4 and Eqs. 8–10](../../memory_mechanisms.qvr.md#polyn-et-al-2009)).

The Temporal Context Model with Dynamic Retrieval (TCM-DR) of Paron et al. (2025) has a different context update. It uses a nonnegative association matrix $M$ and a context $c$ normalized in $L^1$. Let $C=M D_{\rm col}^{-1}$ and $B=M^\top D_{\rm row}^{-1}$, where the diagonal matrices contain the column sums and the row sums of $M$, all assumed positive.

At encoding, $C$ is applied to the indicator of the item, $c$ moves toward that input by a convex combination with rate $\zeta$, and the resulting context is bound with the primacy gain $\phi_t$. The two reads and the bind are the package's matrix operations. The convex combination preserves unit $L^1$ mass on this domain and generally differs from the rule of `context.drift`, which preserves unit $L^2$ length. The matrix must be kept unnormalized during encoding, since later increments interact with its scale ([Paron et al., 2025, Eqs. 1–7](../../memory_mechanisms.qvr.md#paron-et-al-2025)).

For a matrix that is fixed within a search, write $h=Bc$ for the unsharpened features and $F(h)=h^{\odot\eta}/\sum_j h_j^\eta$ for their sharpening. Applying $B$ to the convex context update gives the update of the state in feature space.

$$
h'=(1-\zeta)h+\zeta BC F(h).
$$

Proportional choice on the powered scores computes the same positive power normalization, and no draw is taken from the resulting vector. The recurrence eliminates the context within an uninterrupted search while preserving every iterate of $h$ and $F(h)$. With matched initialization, matched thresholds for stopping and decision, and the same deadline on iterations, it thus preserves the item or omission together with the number of iterations taken. This is stronger than matching the terminal fixed point, since the recurrence also preserves how early the thresholds are met.

An adaptive recall experiment must retain $c$ at the boundaries between searches if it suppresses a column and recomputes $B$, since two contexts with the same old $Bc$ need not agree under the recomputed read map ([Paron et al., 2025, Eqs. 8–11 and Table 1](../../memory_mechanisms.qvr.md#paron-et-al-2025)).

Paron et al. print .7 in the text for the threshold on a converged item and .8 in Table 1. Their free-recall simulation also uses an early threshold, and it suppresses an item that was already reported when that item is recovered again. The equality above is thus conditional on matching the chosen threshold, exact suppression of the column, and the schedule of restarts.

Continuous variability in the pre-experimental associations and context, which the fit uses, requires marginalizing over initial states. A finite fixture can preserve a finite mixture over fixed initial states. The fitted distribution with uniform continuous initial draws and the comparison with diffusion are further claims that the equality does not address ([Paron et al., 2025, §§4–5](../../memory_mechanisms.qvr.md#paron-et-al-2025)).

### Context Maintenance and Retrieval with Continuous Memory

The continuous-memory version of CMR (CMR2; Lohnas et al., 2015) keeps its episodic association matrices across lists. For each study event, a translation takes a one-hot item $f_i$, computes its normalized input from the item-to-context matrix, saves the context $c_{i-1}$, and then applies unit context drift at the encoding rate. Equation A3 binds $f_i$ and the saved $c_{i-1}$ in both directions, which differs from the binding after the update in the original CMR.

Equation A4 mixes the item-to-context store with a pre-experimental identity. In the other direction, it combines an identity, an off-diagonal semantic matrix scaled by $s$, and the episodic term weighted by the primacy gain for the item's position in the list. For the lists of distinct items that the paper uses, this gain can be folded into the episodic update for the row of the corresponding item.

Before the first study event, the initialization distractor sets a unit context. At each later list boundary, the specified distractor is inserted with the drift rate that follows recall or a pause. The boundary distractors enter neither the learned matrices nor the retrieval competition ([Lohnas et al., 2015, Fig. 1 and Appendix A, Eqs. A1–A6](../../memory_mechanisms.qvr.md#lohnas-et-al-2015)).

This translation gives a deterministic transition after every generated winner, including a winner that is subsequently censored. At that event, the normalized input driven by the item is evaluated against the context before the update, as in Eq. 2, and the context drifts toward that input. Each item's threshold is tracked as its excess over one. The winner's excess is set to $\omega$ and the others' are multiplied by $\alpha$, which implements Eq. A8 on generated retrieval steps.

Immediate free recall emits the accepted items. Externalized free recall emits the same generated items, with a mark of rejection when editing fails. Conditional on the same generated items, timings, and order of events, projecting the externalized record by dropping the rejections thus gives the readout of immediate recall. This result concerns the model's assumption of a shared generator in Simulation 2. It makes no claim that the two experimental groups had the same realized sequence ([Lohnas et al., 2015, Eq. 2, Simulation 2, Eq. A8, and Appendix C](../../memory_mechanisms.qvr.md#lohnas-et-al-2015)).

List-before-last recall adds a mode that holds before the first putative target item, in which a band of similarity values is accepted. The erratum sets the initial lower bound of that band to zero for the first target list. After the first putative target item, it describes a criterion that is reset from the current context and the final item of the list before the target, with a zero bound in the early lists. A model of the corrected experiment must preserve that reference to the earlier list and the change of mode.

The erratum also changes the fitted accumulator noise in all four simulations and some of the editing parameters. For instance, the corrected values for Simulation 2 include $\eta=.041$ and $c_{\rm thresh}=.194$.

The context transition and the editing rule do not generate the winner of the leaky accumulator of Eq. A7. Its rectified state, lateral inhibition, simultaneous crossings, and common recall deadline all matter for the unconditional law. Thus the reduction is conditional on the generated winners, and it leaves open the published predictions about intrusions and interference across lists ([Lohnas et al., 2015, Simulation 3, Appendix A and author erratum](../../memory_mechanisms.qvr.md#lohnas-et-al-2015)).
