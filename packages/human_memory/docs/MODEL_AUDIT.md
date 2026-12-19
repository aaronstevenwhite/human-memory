# Primary model audit

This document takes the models selected in the [survey](SURVEY.md) one at a time and asks which of their predictions can be computed exactly with the operations of the package. A translation preserves a prediction if it gives the same distribution over a stated record for the same interventions and corresponding parameters. The record matters: a translation that preserves the probability of the first response may say nothing about what follows a failed attempt.

For each model we state which of three cases holds: (i) the package's operations compute the published law for a finite experiment; (ii) the package shares a mechanism with the model but lacks some of the model's other operations; or (iii) the study gives an observation that constrains a model without specifying one. The [coverage table](COVERAGE.md) summarizes the result for each model, and [Reductions between models](REDUCTIONS.md) covers the cases that are implemented. The sections follow the nine domains of the table.

## Short-term and working memory

### Atkinson–Shiffrin rehearsal and control

The modal architecture distinguishes a sensory register, an auditory-verbal-
linguistic short-term store (STS), and a long-term store (LTS). Copying a
selected representation preserves its source. A rehearsal buffer is one
control policy within STS. The chapter leaves the selection of this policy,
the form of register decay, and much of the coding and search machinery open.
These commitments constrain a model family. The continuous tasks specify
particular members of that family ([Atkinson and Shiffrin, 1968, §§II–IV](../REFERENCES.md#atkinson-and-shiffrin-1968)).

In Experiment 1, store the current stimulus-response tokens in an $r$-slot
buffer and give each current pairing a scalar LTS trace. Test the cue before
studying its replacement. A study token whose cue is already in the buffer
replaces that cue's old pairing with probability one. Otherwise, leave the
buffer unchanged with probability $1-\alpha$ or replace each resident with
probability $\alpha/r$. At lag zero, the most recent pairing is directly
available from STS. At other lags, a resident gives the correct response.
An item evicted after $j$ trials and tested at lag $i\ge j$ has strength
$u=j\theta\tau^{i-j}$, with $\theta$ the per-trial transfer and $\tau$ the
per-trial retention after eviction. A never-admitted pairing has $u=0$.
On an LTS miss after a recovery attempt of probability $1-e^{-u}$, guess
with correctness probability $g=1/26$. The split between successful
retrieval and guessing matters in Experiment 3 ([Atkinson and Shiffrin, 1968, §IV.A, pp. 127–130 and §IV.C, pp. 142–146](../REFERENCES.md#atkinson-and-shiffrin-1968)).

For a full buffer, a uniform target cue independent of its contents at study,
and independent uniform cue draws thereafter, condition on lag $i$ by excluding
the target during its $i$ intervening trials. Admission mass is then
$\eta=r/s+(1-r/s)\alpha$ in a stimulus set of size $s$. Conditional on
target residency, each intervening cue evicts it with constant probability
$h=\alpha(s-r)/(r(s-1))$. Thus the marks for absent from study, eviction at
$j=1,\ldots,i$, and still resident at test have masses $1-\eta$,
$\eta(1-h)^{j-1}h$, and $\eta(1-h)^i$. This yields the printed mixture
over residence times. The full buffer transition also handles intervening
all-same and all-different schedules, for which the scalar $h$ need not apply.
Experiment 2 admits every new pairing with probability $\alpha$ and uses
uniform replacement even if the preceding test makes a resident useless.
This gives $\eta=\alpha$ and $h=\alpha/r$ for its unconditional lag curve
after the buffer is full, so the active-set size drops out. Branch composition
preserves correctness under the supplied test and study sequence. Word or
letter identity on erroneous guesses requires an explicit guessing law ([Atkinson and Shiffrin, 1968, §§IV.A–B, Figs. 4–9](../REFERENCES.md#atkinson-and-shiffrin-1968)).

Experiment 3 retains the same pairing across its assigned reinforcements.
Keep the trace for that pairing across visits, add $\theta$ per resident
trial, and multiply by $\tau$ on subsequent out-of-buffer trials. A repeat
that is outside the buffer and was just retrieved from LTS bypasses admission.
A correct guess leaves the usual admission probability $\alpha$. Conditional
on the reinforcement and trial schedule, branching on the retrieval mark
before the buffer update preserves successive correctness, including
spacing-by-lag contrasts. It leaves the old-pair intrusion and the
success/error crossover in Fig. 16 unexplained. For Experiment 4, keep a
recency-ordered buffer. The overt regime admits every item and chooses rank
$k$ from oldest to newest with mass
$\delta(1-\delta)^{k-1}/[1-(1-\delta)^r]$. The covert regime uses $\alpha$
and the uniform limit as $\delta\to0$. The source leaves detailed rank
bookkeeping on an in-buffer cue replacement implicit. A translation must
use the same convention when conditioning on subsequent rank-sensitive
evictions ([Atkinson and Shiffrin, 1968, §§IV.C–D, Figs. 11–20](../REFERENCES.md#atkinson-and-shiffrin-1968)).

Experiments 5–7 give narrower readouts. Experiment 5 takes known items as
zero-admission events and compares all-known and all-unknown interveners.
This preserves the two buffer occupancy laws conditional on known status.
Experiment 6 gives mean latencies for a two-component retrieval/guess mixture.
Writing $x_i$ for recovery probability, $g$ for guessing accuracy, and
$\lambda,\lambda'$ for retrieval and guessing means, the law implies
$E[T\mid\mathrm{correct},i]=(x_i\lambda+(1-x_i)g\lambda')/
[x_i+(1-x_i)g]$. The expression printed on p. 161 uses $x_i$ as the
mixture weight where conditioning requires $x_i/[x_i+(1-x_i)g]$.
The two expressions agree at the endpoints. The chapter does not specify
a full timing distribution. In Experiment 7, the age readout uses true
lag as the mean for buffered items and an age-independent guess law
outside the buffer. This preserves the stated conditional means once
the mean guess is given ([Atkinson and Shiffrin, 1968, §IV.E, pp. 158–163](../REFERENCES.md#atkinson-and-shiffrin-1968)).

The translation uses marked finite branches in the experiment runner of
`interaction`, with affine strength increments and retention. The mark
carries the admitted or evicted token and the retrieval outcome to the next
transition. For Experiment 1 with the published
$r=2,\alpha=.39,\theta=.40,\tau=.93$ and $s=6$, enumerating the full-buffer
transitions for lags 1–8 gives the residence-time masses above, and the
lag-one accuracy is $.54931587$. This value assumes a full buffer at the
start. The published fits and the start of a session involve further
details of the design.

The 1974 working-memory proposal distinguishes a limited workspace for
control and storage from a peripheral phonemic response buffer. The buffer
can support a subspan digit load with relatively little demand on the
workspace. As the load approaches span, the executive may devote more of
its resources to recoding, rehearsal, and interpreting the retrieved
sequence. The concurrent-load experiments separate a cost to reasoning,
comprehension, or early-list recall from preservation of free-recall
recency. In Experiment IX the digit task runs through word-list input and
ends before recall. A reduction would need to preserve that intervention
and the resulting dissociation, with a separate account of recency. The
chapter provides no allocation or rehearsal probabilities. It also leaves
open whether the visual and verbal subsystems share a central processor ([Baddeley and Hitch, 1974, §§II–V, especially Experiment IX and Table X](../REFERENCES.md#baddeley-and-hitch-1974)).

The visual variable-precision model (VP) draws an independent precision
$J_i$ for each item at a given set size $N$. In the delayed-estimation version,
$J_i\sim\mathrm{Gamma}(\bar J/\tau,\tau)$ in shape–scale notation, where
$\bar J=J_1 N^{-\alpha}$. For the von Mises measurement law, the parameter
$\kappa$ satisfies $J=\kappa I_1(\kappa)/I_0(\kappa)$. The readout adds
independent circular motor error. If $G_B(\kappa)$ is the integral of the
resulting circular convolution over response bin $B$, the VP observation
is
$$
p_B=\int G_B(\kappa(J))\,dF_N(J).
$$
The finite readout represents the response law exactly with these integrated
bin masses. The infinite-limit and slots-and-averaging comparison models
in the supporting information have finitely many conditional precisions at
fixed set size. For those models, a finite branch per precision, plus the
unencoded uniform branch where specified, preserves the bin law given exact
component integrals. The 2008 slots-and-averaging mixture implemented at the
observation boundary in the matrix remains tied to its own report model ([van den Berg et al., 2012, SI S1–S15](../REFERENCES.md#van-den-berg-et-al-2012); [Zhang and Luck, 2008](../REFERENCES.md#zhang-and-luck-2008)).

A quadrature $\sum_i w_iG_B(\kappa_i)$ with nonnegative weights approximates VP.
If each node represents a cell of $J$ values with weight equal to that cell's
true probability, its error is bounded by the mass-weighted oscillation of
$G_B\circ\kappa$ on the cells. Any omitted tail contributes at most its
probability. The change-localization experiment has a different observer.
With the two noisy displays and the per-location precisions held fixed, the
uniform single-change prior and the likelihood ratios from S18–S23 give the
same winning location under a common maximum and tie rule. The model's
integration over what was encoded and over noisy measurements is needed to
predict accuracy. In particular, low precision can generate nearly uniform
reports even with an encoded item, so a uniform component by itself can leave
encoding failures and weak encodings empirically unresolved ([van den Berg et al., 2012, Figs. 2–5 and supporting information](../REFERENCES.md#van-den-berg-et-al-2012)).

## Episodic and contextual memory

In the original Temporal Context Model (TCM), take an orthonormal item
code $f_i$ and let $u_i=M^{FT}f_i$. Apply `drift` to update the unit
context $t_i$ with unit input $u_i$ and $0<\beta<1$. An unfilled interval with
zero input leaves $t$ fixed. At encoding, assume $c u_i+t_i\ne 0$ and
compute $B_i=\|c u_i+t_i\|^{-1}$ and $A_i=cB_i$, where $c$ controls the relative weight of retrieved prior
context and just-encoded context. With `bind` adding a value–key outer
product, the two learned associations update as
$$
M^{FT}_{i+1}=M^{FT}_i+\big[(A_i-1)u_i+B_i t_i\big]f_i^\top,\qquad
M^{TF}_{i+1}=M^{TF}_i+f_i t_i^\top .
$$
The first identity follows by expanding the projection onto unit $f_i$ in
Eq. 12. It updates only the probed column in the basis of item codes, so
orthogonal item inputs stay unchanged. The second uses post-item context
and starts with a fresh list matrix. Equality follows at each study step
given matched initial matrices and the same distractor inputs. The
effective distractor interval in the published fits is a parameter ([Howard and Kahana, 2002, Eqs. 1–12 and Table 1](../REFERENCES.md#howard-and-kahana-2002)).

At test, score each eligible item by $a_j=f_j^\top M^{TF}t$. The
squared-distance choice in Eq. 13 cancels the terms common to equal-norm
item codes, yielding the package's softmax with scale $\psi/2$. Given the
same first output, feed back its learned context by reading $M^{FT}$ and
applying `drift`, then repeat the categorical readout on the same
eligible set. The pair of choices preserves the first-output probabilities
and the transition contributions to the first lag curve under the same
analysis and eligibility rules. The original study evaluates these early
outputs. Later recall requires additional rules for editing or inhibiting
repetitions. No common clock or stopping law follows from the two draws ([Howard and Kahana, 2002, Eqs. 13–14 and §§4–5](../REFERENCES.md#howard-and-kahana-2002)).

In the original Context Maintenance and Retrieval model (CMR), carry a
temporal context and a source context, plus feature-to-context and
context-to-feature matrices. Initialize these matrices from the source's
pre-experimental blocks and the stated initial context. Apply the
pre-experimental and experimental gains per destination subregion or
association block, including the source-specific gain restrictions and the
context-to-feature primacy schedule. If $f_i$ is an item-and-source feature
vector and $c_i$ is context after processing that study item, the new
feature-to-context association is proportional to $c_i f_i^\top$ and the
new context-to-feature association to $f_i c_i^\top$. Separate calls to
`bind` implement the scaled block increments. `read`, `unit`, and
`drift` implement the corresponding matrix input and separate normalized
updates. Use the context index specified by the 2009 equations. Moving the
binding across the drift step generally changes the learned matrices ([Polyn et al., 2009, Eqs. 1–9 and Appendices A–C](../REFERENCES.md#polyn-et-al-2009)).

At study, an appropriately orthogonal input produces context disruption at a
task boundary without storing a word there. At test, retrieved features
include the item and omit the externally presented source feature, so the
source update depends on reinstatement. Induction over the study schedule
and a *given* sequence of prior test winners gives equality of $c$, the
association blocks, and the next cue input $M^{CF}c$. This equality extends
to the disjoint block state after specified changes to task boundaries or
association gains, provided those changes affect both executions at the
same event. For the unconditional recall record, the state also needs the
accumulator, noise, reset, and stopping law. Two trials with equal
$M^{CF}c$ can have different next-output laws when the inhibition state
differs. A conditional match on recalled items thus leaves the explanatory
claims about clustering and inter-response times open ([Polyn et al., 2009, Fig. 4 and Eqs. 8–10](../REFERENCES.md#polyn-et-al-2009)).

The Temporal Context Model with Dynamic Retrieval (TCM-DR) has a different
context update. Use a nonnegative association matrix $M$ and an
$L^1$-normalized context $c$. Let $C=M D_{\rm col}^{-1}$ and
$B=M^\top D_{\rm row}^{-1}$, where the diagonals are the positive column
and row sums of $M$. At encoding, apply $C$ to the item indicator, move
$c$ toward that input with rate $\zeta$ by a convex combination, then
bind the resulting context with primacy gain $\phi_t$. The two reads
and the bind use the package's matrix operations. The convex combination
preserves unit $L^1$ mass on this domain and generally differs from
`context.drift`'s unit-$L^2$ rule. Keep the unnormalized matrix during
encoding, since future increments interact with its scale ([Paron et al., 2025, Eqs. 1–7](../REFERENCES.md#paron-et-al-2025)).

For a fixed within-search matrix, write $h=Bc$ for the unsharpened
features and $F(h)=h^{\odot\eta}/\sum_j h_j^\eta$. The feature-space
state update follows by applying $B$ to the convex context update.
$$
h'=(1-\zeta)h+\zeta BC F(h).
$$
The same positive power normalization is obtained by proportional
choice on the powered scores, with no draw from the vector. This
eliminates context within an uninterrupted search while preserving all
iterations of $h$ and $F(h)$. With matched initialization, stopping and
decision thresholds, and an iteration deadline, it preserves the item
or omission and its iteration count. This is stronger than matching the
terminal fixed point, since the recurrence also preserves how early the
thresholds are met. For an adaptive recall experiment, retain $c$ at
search boundaries if suppressing a column and recomputing $B$, as two
contexts with the same old $Bc$ need not agree under the new read map ([Paron et al., 2025, Eqs. 8–11 and Table 1](../REFERENCES.md#paron-et-al-2025)).

The paper prints .7 in the text for the converged-item threshold and .8
in Table 1. Its free-recall simulation also uses an early threshold and
suppression after recovering an already reported item. The equality is
conditional on matching the chosen threshold, exact column suppression,
and restart schedule. Continuous variability in pre-experimental
associations and context, as used in the fit, requires marginalizing
over initial states. A finite fixture can preserve a finite mixture over
fixed initial states. The fitted distribution with uniform continuous
initial draws and comparison to diffusion are additional claims ([Paron et al., 2025, §§4–5](../REFERENCES.md#paron-et-al-2025)).

### Context Maintenance and Retrieval with Continuous Memory

The continuous-memory version (CMR2) carries episodic association
matrices across lists. For each study event use a one-hot item $f_i$,
compute its normalized input from the item-to-context matrix, and
apply unit context drift with the encoding rate. Save $c_{i-1}$ before
drift. Equation A3 binds $f_i$ and $c_{i-1}$ in both directions, which
differs from the post-update binding in original CMR. Equation A4
mixes the item-to-context store with a pre-experimental identity.
In the other direction it combines identity, an off-diagonal semantic
matrix scaled by $s$, and the episodic term weighted by the primacy
gain for the item's list position. For the stated distinct-item lists,
this gain can be folded into the episodic update for the corresponding
item row. Before the first study event, use the initialization
distractor to set a unit context. At subsequent list boundaries, insert
the specified distractor with the post-recall or post-pause drift rate.
The boundary distractors enter neither the learned matrices nor the
retrieval competition ([Lohnas et al., 2015, Fig. 1 and Appendix A, Eqs. A1–A6](../REFERENCES.md#lohnas-et-al-2015)).

This translation gives a deterministic transition after every generated
winner, including a winner that is subsequently censored. At that
event, evaluate the normalized item-driven input against the pre-update
context as in Eq. 2 and drift toward that input. Track each item's
threshold excess over one. Set the winner's excess to $\omega$ and
multiply the others' by $\alpha$, which implements Eq. A8 on generated
retrieval steps. Immediate free recall emits the accepted items.
Externalized free recall emits the same generated items with a rejection
mark when editing fails. Conditional on the same generated items,
timings, and order of events, projecting the externalized record
by dropping rejections gives the immediate-recall readout. This
result concerns the model assumption of a shared generator in
Simulation 2. It makes no claim that both experimental groups had
the same realized sequence ([Lohnas et al., 2015, Eq. 2, Simulation 2, Eq. A8, and Appendix C](../REFERENCES.md#lohnas-et-al-2015)).

List-before-last recall adds a mode before the first putative target
item when a band of similarity values is accepted. The erratum sets
the initial lower bound to zero for the first target list. After the
first putative target item it describes a criterion reset from the
current context and the final item of the list before the target,
with a zero-bound case in the early lists. Preserve that historical
reference and the mode change if modeling the corrected experiment.
The erratum also changes the fitted accumulator noise in all four
simulations and some editing parameters. For instance, the corrected
Simulation 2 values include $\eta=.041$ and $c_{\rm thresh}=.194$.
The context transition and editing rule do not generate the leaky
accumulator winner of Eq. A7. Its rectified state, lateral inhibition,
simultaneous crossings, and common recall deadline matter for the
unconditional law. Thus the conditional reduction leaves the
published multi-list intrusion and interference predictions open ([Lohnas et al., 2015, Simulation 3, Appendix A and author erratum](../REFERENCES.md#lohnas-et-al-2015)).

## Semantic and associative memory

The extended spreading-activation theory treats activation as
source-specific. It spreads across typed conceptual and lexical links,
attenuates with link accessibility and over time or intervening activity,
and triggers evaluation when contributions from different sources reach
threshold at an intersection. A finite synchronous specialization retains
one vector $x_s$ for each origin. If scalar persistence $d$ and weighted
propagation $W$ are fixed and additive, the next vector is
$x'_s=d x_s+W x_s+u_s$, where $u_s$ is the externally driven source.
The matrix product is a package `read`. Given source-specific path
evidence with matched arrival times, signed evidence can also be summed
to the first decision boundary. Reducing the trace to a single activation
per node loses the provenance needed to reconstruct paths. In particular,
fast rejection on discovering a mutually exclusive subordinate and slow
rejection under conflicting property evidence may require different
paths at similar activation levels. Neither the article's priming account
nor the network search it extends fixes the quantitative weights, a
stochastic clock, or a response-time distribution ([Collins and Loftus, 1975, Assumptions 1–13 and Table 1](../REFERENCES.md#collins-and-loftus-1975)).

In the four semantic-network walks, let $M$ contain outgoing probabilities
in columns, with uniform weights on edges or normalized association
frequencies. Initialize the node $v$ at the cue $c$. Read with indicator
vectors $e_v$ and $e_c$. For restart probability $\rho$, the next-node
vector is $(1-\rho)Me_v+\rho Me_c$. The restarted step draws *from* the cue
column. Inserting an additional observed step at the cue can change a
first-hit time. A branch weight is the corresponding vector entry.
The observation state consists of the step index, already emitted eligible
labels, and the last first-hit index. Ineligible nodes and revisits advance
the step index without emitting. On a first hit, emit the label and elapsed
steps. With the same fixed horizon, every node path has the same product of
column probabilities, and this deterministic observation map gives equality
of the full record law. The cluster-only walk substitutes the Eq. 6 column,
using valid within- and between-cluster denominators. The restriction on
elapsed time is substantive. The paper's simulation compares latent walk
steps with human inter-response patterns after normalization ([Abbott et al., 2015, Eqs. 2–4 and 6](../REFERENCES.md#abbott-et-al-2015)).

This translation reuses one mechanism across graph weights, restart
conditions, and response sets. The paper's graph walk and the walk on a
similarity space have different weight matrices. The simulations' partial
agreement with the behavioral signatures of patch departure leaves room
for competing search policies. A hint request that depends on search
progress would change the experiment. Equality in that experiment would
require the same hint acquisition and use laws ([Abbott et al., 2015, Figs. 1–5 and Discussion](../REFERENCES.md#abbott-et-al-2015)).

## Recognition

In the 1994 dual-process recognition model, fix a probe's status and its
test instruction. Let $R$ be the recollection probability for a studied
item, and let $U_j$ be its familiarity upper tail at confidence boundary
$j$. For new items use the corresponding lure tail and $R=0$. Assign the
recollected mass to the confidence endpoint licensed by the recovered
source and instruction. Thus an interior cumulative acceptance probability
is $R+(1-R)U_j$ for inclusion or ordinary old/new recognition and
$(1-R)U_j$ for exclusion. Assign each familiarity interval its Gaussian CDF
difference, and sum it with the recollection mass if routed to the same
category. This gives the same finite confidence probability vector as
thresholding the continuous familiarity independently of recollection. The
normal integrals are part of the adapter. A fixed logistic decision scale
in the package generically gives different tails. Matched criteria and
process probabilities across paired inclusion and exclusion conditions let
their acceptance difference recover $R$ at the corresponding cut. The
paper's departures at some extremes qualify the empirical adequacy of
this endpoint policy ([Yonelinas, 1994, pp. 1343–1345 and 1351–1353](../REFERENCES.md#yonelinas-1994)).

Retrieving Effectively from Memory (REM) also uses an explicit list of
occurrences, with positive integer features and zero for an unfilled
feature. Its match differs from the cubic MINERVA echo. Let
$G(v)=g(1-g)^{v-1}$ denote the system's base rate assigned to value
$v>0$. A trace coordinate contributes one if unfilled, $1-c$ for an
observed mismatch, and $1-c+c/G(v)$ for a match at $v$. Multiply across
coordinates to get image likelihood ratio $\lambda_i$. Pool the
likelihood ratios with unit values and divide by the number of images.
The resulting odds under REM.1 use unit prior odds and one equally
likely same-item image under the old hypothesis. Apply the same strict
threshold at one, or the ordered confidence criteria with the same
boundary convention. The printed vectors and
parameters of Fig. 1 give distractor odds $11027/12000$ and target
odds $96883/18000$, giving its correct rejection and hit respectively ([Shiffrin and Steyvers, 1997, Eqs. 1–4, Fig. 1, and Appendix A](../REFERENCES.md#shiffrin-and-steyvers-1997)).

For a fixed finite set of studied feature vectors and test probes, the
REM.1 encoding law also has an exact finite quotient. At each coordinate,
keep zero and the feature values that can ever be compared, and pool
the remaining positive values into one symbol. On an encoding attempt
at an empty coordinate, success with probability $u^*$ either copies the
input with probability $c$ or draws from a geometric base rate. Put the
sum of the probabilities of all collapsed values on their symbol. A
filled coordinate retains its value. Any collapsed value at a queried
coordinate always gives the same mismatch factor and receives the same
later storage updates. These conditions give equality of both transition
and observation laws, including shared-store dependence across test
probes. An arbitrarily generated new probe may itself have a tail value
whose identity and base rate matter. The quotient is for known comparisons ([Shiffrin and Steyvers, 1997, Storage, Retrieval, and Appendix A](../REFERENCES.md#shiffrin-and-steyvers-1997)).

REM.2 concatenates pairs and compares both half-images when recognizing one
word. Flattening those halves reproduces the single-word odds, while
recalling its associate needs the pair identity. REM.3 compares the
studied pair against previously encoded pairs to decide whether to add a
new image or complete the strongest qualifying image, using different
numbers of storage attempts in the two cases. Its recognition odds
component survives if given the resulting images. REM.4 thresholds
context-feature likelihood ratios before pooling word evidence. REM.5
applies that selection to extralist images with their own feature-replacement
context history and experience frequencies. With those images given,
the two-filter readout has the same odds as the source calculation.
The Appendix B variants implement a different single-pass rule. For a
feature with original ratio $\ell$, use $\ell/(b\ell+1-b)$, and filter by
both likelihood and number of represented shared coordinates before
pooling. This attenuates rare matches even when the original context
selection would accept the image. The exact feature-comparison quotient
above applies to REM.1's fixed design. A port of the full REM.3 or REM.5
study policy and fits for the other variants remain open ([Shiffrin and Steyvers, 1997, pp. 154–157 and Appendix B](../REFERENCES.md#shiffrin-and-steyvers-1997)).

## Free recall, cued recall, and serial order

Atkinson and Shiffrin's single-probe serial-display experiment uses eligible
tokens indexed by card position, even when colors repeat. The buffer starts
empty, admits every token, and uses the rank-weighted eviction of Experiment
4 once full. Model I gives each resident $\theta/j$ per interval when $j$
tokens are resident, and at probe uses the strength $u=I\tau^{d-1}$ for
accumulated information $I$ and list length $d$. If the queried card is
absent from the buffer, recover with $1-e^{-u}$ and guess among four colors
on failure. The most-confident rating has marginal probability
$1-e^{-c_1u}$ off-buffer and one in-buffer. A joint confidence-by-accuracy
law would require coupling the confidence and recall outcomes. Model II
instead allows one copy to be stored per item, with hazard $\theta/j$
while resident. Given $m>0$ copies including the target, $R$ independent
uniform searches with replacement find it with probability
$1-(1-1/m)^R$. Here $R$ is a nonnegative integer. The reported fit
$R=3.15$ needs an additional count or interpolation convention.
Model III uses the same copy state and may disrupt the target after
each unsuccessful sample with probability $R'$. If a target exists,
sampling with replacement to the first target encounter gives intact
recovery probability $1/[1+(m-1)R']$ by summing the surviving geometric
series. All three give a single-probe law under their stated assumptions.
The near matches of their fitted position curves leave interference and
search as competing explanations ([Atkinson and Shiffrin, 1968, §V.A, pp. 165–174, Figs. 25–26](../REFERENCES.md#atkinson-and-shiffrin-1968)).

For the free-recall variants, use uniform eviction once full, replace
buffer contents through the specified distractor schedule before testing,
and preserve each item’s exposure time in the buffer. Let $u_i$ be its
LTS strength from constant per-second transfer in Models I and III or
occupancy-divided transfer in Models II and IV. A search draws $i$ with
$w_i=u_i/\sum_k u_k$ from the current list. Let $r_i=1-e^{-u_i}$.
For $R$ independent searches, the inclusion probability in Models I and
II is $1-(1-w_i r_i)^R$. In Models III and IV, keep a persistent recovery
mark drawn once with probability $r_i$. The inclusion probability
becomes $r_i[1-(1-w_i)^R]$. These two finite constructions preserve
the joint set law and the ordered sequence of latent attempts. Emitting
only first successes gives a particular order rule with duplicate
suppression. The chapter compares serial-position marginals with direct
buffer recall removed or recency positions excluded. It leaves a complete
immediate-recall output policy, prior-list intrusions, and physical
response times open ([Atkinson and Shiffrin, 1968, §V.B, pp. 175–182 and Table I](../REFERENCES.md#atkinson-and-shiffrin-1968)).

In Search of Associative Memory Simulation (SAMS), let row $j$ contain
the strengths $S_{ji}$ from cue $j$ to each image $i$. At study, the
short-term buffer draws the replaced member uniformly once the buffer is
full. Total and joint dwell times determine context, self, and inter-item
strengths by the gains $a,c,b$, with residual $d$ for unpaired words.
Conditional on that realized matrix, read the strength rows for the offered
cue set. Candidate weight $w_i=\prod_j S_{ji}^{u_j}$ is normalized across
the search set, retaining zero-mass candidates as zeros if some other
weight is positive. This is also softmax on $\sum_j u_j\log S_{ji}$ for
strictly positive scores. Once an image has been sampled, a fresh name
recovery has probability $1-\exp(-\sum_j u_j S_{ji})$ under the stated
strength law. SAMS uses $u_j=1$. Sampling and recovery thus aggregate
the same strengths differently ([Raaijmakers and Shiffrin, 1981, Eqs. 1, 2, 4 and 7](../REFERENCES.md#raaijmakers-and-shiffrin-1981)).

The first sample of an image with a genuinely new cue can enable a fresh
recovery attempt. With previous failures recorded, reuse or suppress
recovery as specified, including failure with context alone after failure
with context plus a word. Keep already recovered items in the sampling
set. They can occupy attempts without producing a new response. At fixed
strength and zero increments, a new and an already failed retrieval
attempt for the same image and cues can thus have different outcome laws.
The full experiment requires the once-per-link increments of Eq. 3,
current-word switch and failure counters, control and cued strategies, and
the rechecking list in addition to the translated sampling and recovery
laws. In the part-list variant, a first recovery of an externally provided
item counts as successful for search while remaining outside critical
recall. This difference affects stopping even if the item is suppressed in
the emitted record. Counting attempts gives the step-based time measure
discussed in §IV. Predicting continuous inter-response time requires a
timing law. The published part-category variant's extracategory-cue
misprediction is relevant to any generalization of its cue-use policy ([Raaijmakers and Shiffrin, 1981, §§I, III–IV](../REFERENCES.md#raaijmakers-and-shiffrin-1981)).

CMR takes a different approach to selecting the next word. Its rectified,
noisy leaky accumulators receive the context-derived values and inhibit one
another. Retaining only the category with highest expected input erases
the first-crossing law and the possibility of a deadline without a
response. A finite-state reduction of SAMS-style attempts thus says nothing
about this CMR retrieval component ([Polyn et al., 2009, Eq. 10](../REFERENCES.md#polyn-et-al-2009)).

The Start–End Model (SEM) gives each token two pairs of markers, one for
item-in-group and one for group-in-list. With position $k$ and length $n$,
a pair takes the form $(S_0S^{k-1},E_0E^{n-k})$. The overlap of two pairs
$a,b$ is $\sqrt{a^\top b}\exp(-\lVert a-b\rVert_2)$. Multiply overlaps
over marker pairs, and reduce the token matches to a *maximum per type*
before applying the corresponding suppression multiplier $1-r_u$.
A trace fold initialized with a zero score per type can implement that
reduction with componentwise maxima. Addition would make repeated tokens
contribute extra support and change the relative weight of other types ([Henson, 1998, Eqs. 1–3 and B1–B4](../REFERENCES.md#henson-1998)).

For the single-trial variant with the phonological stage bypassed, let
$m_u$ be the resulting suppressed mean score for type $u$. For independent
Gaussian perturbations with common standard deviation $G_C>0$, write
$f_u,F_u$ for the density and distribution of that type's noisy score.
With threshold $T_O$, output $u$ has weight
$\int_{T_O}^\infty f_u(x)\prod_{v\ne u}F_v(x)\,dx$.
The omission weight is $\prod_v F_v(T_O)$. At zero noise, use deterministic
maximum, threshold, and a matched tie rule. After output, reset the
selected type's suppression to one, decay other suppression values by
$\exp(-R_S)$, and advance one position. On omission the existing
suppression values decay with the same clock. Given the paper's finite
candidate vocabulary, grouping, and horizon, exact branch integrals at
each history preserve the complete string of responses and omissions.
No assumption equating Gaussian competition to the package's Gumbel
choice is required ([Henson, 1998, Eqs. B4–B6 and demonstrations 1–4](../REFERENCES.md#henson-1998)).

The multiple-trial simulation also uses the overlap with a decayed token
context and recodes each successful response at its *output* position.
This makes a previous transposition an input to later intrusion
predictions. With phonological selection enabled, Eq. B5 reuses the
noisy categorical scores and adds similarity-weighted transient
activation and new noise. Passing on the categorical winner alone loses
that dependence. A port must carry the activations, match the episode
schedules and token retention limit, and integrate the two competitions
jointly to predict transpositions, protrusions, phonological confusions,
and omissions across trials ([Henson, 1998, demonstrations 5–6 and Eqs. B5–B9](../REFERENCES.md#henson-1998)).

## Retrieval and forgetting

Murre and Dros's replication records an initial learning cost $L_1>0$
and relearning cost $L_2$ to the same once-correct serial criterion.
The savings readout is $1-L_2/L_1$. The public experiment runner can
retain the order of the practice, study, first exposure at relearning,
and test events and report this functional of each pair of stopping
records. Costs can be counts or adjusted elapsed times, and averaging
the ratios can differ from taking the ratio of average costs. For
instance, the 20-minute first list in Table 2 gives
$1-670/1405\simeq .523$. Using the average repetition counts in Table 1
gives $1-16.26/30.77\simeq .472$ as in Table 3. First-attempt recall
in the replication follows another exposure to the row. Its relative
insensitivity at some serial positions and the savings curve measure
different records. An account of savings from item-level retrieval
requires a policy for rehearsal, output, repetition, and stopping ([Murre and Dros, 2015, pp. 3–7 and 12–15, Tables 1–3](../REFERENCES.md#murre-and-dros-2015)).

The article compares several aggregate curves, including a positive-time
power function with an optional step after one day and a two-store
Memory Chain Model (MCM). For the MCM let the store state start at
$(\mu_1,0)$, with decay rates $a_1,a_2$ and transfer $\mu_2$ from the
first store to the second. For an interval $\Delta$ the state transition
is a matrix read with diagonal entries $e^{-a_1\Delta},e^{-a_2\Delta}$
and lower-left entry
$c(\Delta)=\mu_2(e^{-a_2\Delta}-e^{-a_1\Delta})/(a_1-a_2)$.
For equal rates the coefficient is $\mu_2\Delta e^{-a_1\Delta}$.
Summing the states gives the reported savings curve. At unequal rates,
the two exponential amplitudes are
$(\mu_1-\mu_1\mu_2/(a_1-a_2),\mu_1\mu_2/(a_1-a_2))$. If
$a_1>a_2$ and $0\le\mu_2\le a_1-a_2$, both amplitudes are nonnegative.
This explains the matching fits in Table 5 and why the aggregate curve
cannot distinguish a transfer between stores from independent decay.
An intervention on one store would require the states themselves. The
optional one-day step adds an age-gated offset to the power curve. Its
fit varies across individuals and the experiment does not identify the
cause of that deviation ([Murre and Dros, 2015, pp. 15–21, Tables 4–5 and Figs. 2–4](../REFERENCES.md#murre-and-dros-2015)).

In scale-independent memory, perception, and learning (SIMPLE), store
each episode's offset $\tau_i$ and any nontemporal coordinates. At a
fixed probe time $T$, its temporal coordinate is $m_i=\log(T-\tau_i)$,
with strictly positive age. Let $D_{ij}$ be absolute separation for one
dimension or weighted city-block separation for several. Then
$$
s_{ij}=\exp(-cD_{ij}),\qquad
p(j\mid i,T)=\frac{s_{ij}^{\gamma}}{\sum_{k\in\mathcal C}s_{ik}^{\gamma}} .
$$
On the temporal dimension alone, $s_{ij}$ is the smaller age divided by
the larger, raised to power $c$. Use the same finite competition set
$\mathcal C$ for both views, including any eligible prior-list traces. In
the article's simulations $\gamma=1$. The package can compute the
similarities then use proportional choice, or use a softmax on the
distances with coefficient $-c\gamma$. The mechanism of forgetting
appears even with unchanging traces, since increasing $T$ may bring the
log ages closer together. When all relevant ages scale by the same
positive constant, the time-only distance and response law are invariant
for fixed parameters. A fixed response delay or an unscaled prior list
can break that equality ([Brown et al., 2007, Eqs. 1–5 and Appendix](../REFERENCES.md#brown-et-al-2007)).

For the 2007 recall summaries, apply `threshold_probability` to each
conditional score with threshold $t$ and scale $1/s$. The appendix then
uses the diagonal for forward serial recall and caps the column sums at
one for free recall. The age arrays of Table A1 with
$c=7$, $t=.6$, $s=8$ give free proportions $(.730385,.587195,.635830,.846897)$
and serial proportions $(.901072,.616400,.441507,.514154)$, which round
to the published summaries. The column sum is a reported scoring rule.
It generally differs from the probability of at least one success across
independent probes. Where the source renormalizes a row, preserve that
operation. Its reconstruction simulations also iteratively remove marginal
response bias. A matrix of adjusted marginals leaves a distribution on
whole permutations unspecified. Rehearsal generation, endogenous query
order, and latency are open ([Brown et al., 2007, Eq. 6, pp. 545 and 558–559, and Table A1](../REFERENCES.md#brown-et-al-2007)).

In the strength formulation of Anderson and Schooler, an occurrence has
an age $t_i$ and an exponent $d_i$. Store its presentation time and compute
its $d_i$ from the preceding positive study lag $\Delta_i$ at encoding.
The first occurrence uses $d_1$, and subsequent occurrences use
$\max(d_1,b\Delta_i^{-d_1})$. Here $\Delta_i$ denotes the positive elapsed
interval described in the text. Pool scalar values with match
$A t_i^{-d_i}$ at the test time. This gives Eq. 9 with the per-occurrence
strength of Eq. 10. In the common-exponent case with at least one positive
age, $\log S-\log A$ equals `traces.base_level`. With a common positive
exponent, making an earlier exposure older while holding the last exposure
fixed can only decrease the sum. The dependence of $d_i$ on spacing
permits the paper's crossover in predicted strength. The paper uses
need odds to motivate behavioral relationships and leaves the particular
strength-to-behavior map open. Savings, probability, and latency thus
remain distinct readouts ([Anderson and Schooler, 1991, pp. 400–407 and Eqs. 9–11](../REFERENCES.md#anderson-and-schooler-1991)).

## Consolidation and neural mechanisms

In the synaptic cascade, state $(\sigma,i)$ contains expressed sign and
metaplastic depth. For a positive attempt, a weak synapse at depth $i$
switches to the strongest plastic level of the strong sign with
probability $q_i$. A strong synapse at depth $i$ moves deeper with
probability $p_i^+$ where allowed. Allocate the remaining probability
to no change. Negative attempts implement the complementary transitions
with the paper's parameters. Two states with the same sign can have
different switch probabilities, so strength alone fails to preserve the
joint response and next-state kernel. Explicit weighted branches on the
full depth state give the same trajectory conditional on the finite attempt
schedule. For several conditionally independent synapses, the product
kernel gives joint occupancy, and the efficacy projection yields the
appropriate cohort readout. For independent Poisson attempt times of rate
$r$ and mark mix represented by transition matrix $P$, row-state
probabilities evolve with generator $r(P-I)$. A finite attempt computation
approximates a fixed-time marginal by the Poisson mixture up to a cutoff,
with omitted mass $\Pr[N_r(t)>K]$ at cutoff $K$. Exact integration over
attempt time and the neural-to-behavior map remain separate ([Fusi et al., 2005, Fig. 2 and Experimental Procedures](../REFERENCES.md#fusi-et-al-2005)).

The original Complementary Learning Systems (CLS) paper gives three
levels of specification. Its functional account links rapid encoding of
conjunctions to slow neocortical learning from interleaved episodes. Its
neural simulations train a three-layer cortical network and use a modeled
hippocampal signal as a source of training examples. One simulation
reinstates the target association once per day until lesion, at constant
hippocampal strength. The other draws background examples, interleaves
discrimination training and replay, gives each exposure its own decaying
trace, and samples trace-dependent reinstatements. The latter's
hippocampal retrieval gate, given trace strengths $H_i$ and per-trace
parameter $R$, is $1-\prod_i(1-RH_i)$ under independent attempts, with
the cortical response consulted after failure. That gate is expressible
as finite branch composition. This leaves the cortical learning history
and its generalization under modified interleaving open ([McClelland et al., 1995, pp. 440–444 and Figs. 12–13](../REFERENCES.md#mcclelland-et-al-1995)).

A separate fit uses hippocampal and cortical scalar strengths $H,S$,
initial values in $[0,1]$, hippocampal and cortical decay $D_h,D_c$, and
consolidation gain $C$ equal to learning rate times reinstatement rate.
The discrete update printed in Eqs. 3–5 is
$$
H'=(1-D_h)H,\qquad
S'=(1-D_c-CH)S+CH .
$$
The same affine recurrence as `motor.update` can express this step on
the vector $(H,S)$ with retention $(1-D_h,1-D_c-CH)$, sensitivity $(0,C)$,
and scalar input $H$. Set $H=0$ after lesion, preserving $S$. For a
single evaluation given replay to the selected lesion time and a fixed
test delay, the probability of a successful hippocampal retrieval is
$R_h H$, the cortical retrieval probability on the fallback branch is
$R_c S$, and the response guess probability after both fail is $b_p$.
The shared finite readout gives
$R_hH+(1-R_hH)[R_cS+(1-R_cS)b_p]$, which is Eqs. 6–9. Matching state
and administration of the lesion at the same step preserves the state
trajectory and conditional response probability. The translation concerns
the expected cortical-strength recurrence printed for the simplified
model. A stochastic trajectory of individually replayed episodes, the
backpropagation simulations, and an account of residual detail after
hippocampal damage make additional commitments ([McClelland et al., 1995, Fig. 14 and Eqs. 3–9](../REFERENCES.md#mcclelland-et-al-1995)).

In the modern Hopfield teacher used by Spens and Burgess, keep explicit
stored patterns $x_i$, cue $\xi$, and inverse temperature $\beta$.
`association.pool` with match $\exp(\beta x_i^\top\xi)$ can accumulate
$(\sum_i w_ix_i,\sum_i w_i)$. Dividing the first result by the second gives
Supplementary Eq. 3. This preserves the full update for each fixed cue
and every finite sequence of such updates with the same stopping rule.
The simulated basic teacher uses $\beta=20$. Treating a large finite
$\beta$ as a literal argmax generally changes the output. The noise cue
distribution also matters for which attractor will be replayed, even with
the update matched exactly ([Spens and Burgess, 2024, Methods and Supplementary A.2.2](../REFERENCES.md#spens-and-burgess-2024)).

The student in those simulations learns a variational model from replayed
teacher outputs using a reconstruction loss and a latent-distribution
penalty. In the extended model, changing the student's reconstruction
changes the sensory mask used for hippocampal encoding, and recall decodes
conceptual features before overwriting predicted details with stored
sensory details. If two students have different parameters while their
teacher stores coincide, some identical cues or replay episodes will
produce different subsequent images. A state translation that keeps
only the associative store cannot preserve this law. The printed
reconstruction and lure effects compare different readouts across tasks.
The simulation also leaves long-term teacher deletion and capacity
dynamics unspecified ([Spens and Burgess, 2024, Figs. 1–7 and Supplementary A.1–A.2](../REFERENCES.md#spens-and-burgess-2024)).

## Procedural and motor memory

### Contextual inference in motor adaptation

In Contextual Inference (COIN), a latent context determines the cue
distribution and which motor memory generates feedback. Fix the context
set and parameters $\Pi,\Phi,(a_j,d_j)_j,Q,R$, where $\Pi$ gives
context transitions, $\Phi$ gives cue likelihoods, and $Q,R$ are the
process and feedback variances. Given conditionally independent Gaussian
initial states, keep a weighted component for every discrete context
history. Propagate its state means and variances as
$m_j^-=a_jm_j+d_j$ and $V_j^-=a_j^2V_j+Q$. Extend a parent ending in $i$
by choice $j$, multiplying its weight by $\Pi_{ij}\Phi_{j,q}$ for
observed cue $q$. Normalize jointly over parents and choices. Before
feedback, the commanded compensation is the weighted mean of the
active $m_j^-$. After numeric feedback $y$, multiply each extended
component's weight by the normal density with mean $m_j^-$ and variance
$V_j^-+R$. Normalize again and update only its active coordinate with
$K_j=V_j^-/(V_j^-+R)$,
$m_j^+=m_j^-+K_j(y-m_j^-)$, and $V_j^+=(1-K_j)V_j^-$.
Both the feedback weight and the measurement update are skipped on a
channel trial. Branch composition and weighted pooling give the exact
motor command and history-conditional belief law for this finite,
fixed-parameter filter using caller-provided Gaussian densities and
numeric feedback. Collapsing the context histories can lose the
dependence between a state's mean and its assignment probability ([Heald et al., 2021, Methods Eqs. 3–6, 11–17 and SI Eqs. S14–S18, Algs. 2–3](../REFERENCES.md#heald-et-al-2021)).

The paper also derives a more restricted channel-phase solution starting
from the states and beliefs after the evoking trials. Hold $\Pi,a,d$ fixed,
omit informative cues and feedback, and start with state means $m_0$
independent of the initial context. Then a matrix read applies
$q_{n+1}=\Pi^\mathsf T q_n$, the motor update applies
$m_{n+1}=a\odot m_n+d$ with unit input, and a dot product gives
$u_n=q_n\cdot m_n$. This reproduces SI Eqs. S53–S55. With the published
coefficients $\Pi_{11}=.99,\Pi_{22}=.90$, $a_j=.95$, and
$d=(.0075,-.0075)$, use illustrative $m_0=(1,-1)$ and
$q_{0,1}=1/2$ or $1$. The two first channel commands are $.086175$
and $.93835$. As $n$ grows, both commands tend to $27/220$.
The equality with the paper's channel solution is exact. That solution
approximates the full learner, which can continue to update parameter
statistics in the absence of feedback ([Heald et al., 2021, SI §§2.7 and 5.2.2, Eqs. S53–S55](../REFERENCES.md#heald-et-al-2021)).

The single-trial learning derivation gives a further conditional readout.
With zero starting means, negligible retention and drift across the
channel–feedback–channel triplet (retention coefficient one and drift
zero in the equality), common signed error $e$ and common Kalman gain
$K$, the predicted change is $K e\,\gamma_t\cdot\psi_{t+1}$. The
responsibility for updating on the feedback trial and the prediction
of context on the second channel trial are separate inputs. Their
overlap captures the cue-consistency contrast conditional on those
vectors. Generating those vectors requires an inference model ([Heald et al., 2021, SI §5.3, Eqs. S59–S60](../REFERENCES.md#heald-et-al-2021)).

The sticky Chinese restaurant franchise for context transitions and the
corresponding cue franchise give finite categorical prior branches on a
finite horizon. Keep occupied tables, their served identities, and separate
considered-identity counts when stickiness overrides an assignment. Each
new identity can be represented by the next unused label. This preserves
the joint prior on partitions by induction over table updates.
The paper's full inference also learns continuous dynamics and cue
and transition probabilities, creates contexts in response to evidence, and
uses nested sequential Monte Carlo to integrate over feedback unavailable
to the experimenter. In particular, its motor expression averages
weighted states within each particle before averaging particles. Neither
the fixed-parameter filter nor the franchise update recovers the full
fitted motor trajectories, likelihood, or latent contextual statistics ([Heald et al., 2021, SI Eqs. S5–S10 and S37, §§2.7–2.9](../REFERENCES.md#heald-et-al-2021)).

Logan's instance theory stores each attended encounter with a stimulus
and goal separately. On the $r$th presentation under consistent mapping,
all $n=r-1$ earlier item instances race with an algorithm in the simulated
variant. With independent timers, per-instance survival $S(t)$, and
algorithm survival $S_A(t)$, the minimum has survival
$S_A(t)S(t)^n$. Removing the algorithm gives Eq. A1. Use a trace store keyed
by item and goal, and use `pool` to count eligible traces or to multiply
their survival terms. The count can be reused across clock queries when
the eligible traces share a fixed parent law. An item-only count includes
both task interpretations of the item and can be queried separately from
the goal-conditioned race. Predicting the actual frequency estimates from
Experiment 5 would require a response model ([Logan, 1988, pp. 495–501 and 509–510, and Appendix A](../REFERENCES.md#logan-1988)).

For the exponential case in Appendix A, the combined rate is
$\Lambda=\lambda_A+n\lambda_M$ and the algorithm wins with probability
$\lambda_A/\Lambda$. This winner is independent of the minimum duration.
More generally, the same result holds for independent Weibull clocks with
common shape $k$ and common time origin, using rates $a_i^{-k}$ for
scales $a_i$ on the transformed clock $t^k$. Consequently, for winner
class $j$ and bin $(l,u]$ measured from that origin, the complete finite
weight is
$$
\frac{\lambda_j}{\Lambda}
    \left[\exp(-\Lambda l^k)-\exp(-\Lambda u^k)\right].
$$
Here the memory class rate is $n\lambda_M$. Use rate-proportional choice
and branch over the time bins, including the appropriate survivor mass at
a finite deadline. This derives the finite joint readout from parameters
without providing the full response record in advance. When only the
identical Weibull retrieval clocks race, multiplying $n$ by a factor
contracts the entire duration distribution by that factor to power
$-1/k$. Appendix A also proposes a broader asymptotic power law. A
positive lower endpoint alone is insufficient. If a parent has
$F(t)=\exp(-1/t)$ near zero, then
$1-(1-F(t))^n=p$ for fixed $p$ implies $t$ is of order $1/\log n$.
The exact survival identity holds for this example while the exact
Weibull scaling does not. Different clock shapes generally make the
winner dependent on the duration. Truncated-normal fits, adaptive
strategy shifts, and errors under varied mapping do not follow from
the restricted joint readout ([Logan, 1988, Appendix A and Experiment 4](../REFERENCES.md#logan-1988)).

Production compilation in the ACT-R 5 application makes a new production
from two successive firings. It specializes to the observed declarative
binding, removes the intervening request and retrieval test, and combines
the compatible operations while limiting the result to at most one
retrieval. A compiled rule and its source steps can yield the same terminal
action if the retrieved declarative binding is fixed, both sequences
succeed, and the environment cannot intervene at the intermediate step.
That equality cannot account for the trial-by-trial acquisition of new
rules or the change in manual and visual concurrency. The two-timescale
motor state can fit adaptation and recovery with a fixed action interface.
The procedural model changes the executable action sequence itself ([Taatgen and Lee, 2003, pp. 62–75](../REFERENCES.md#taatgen-and-lee-2003); [Smith et al., 2006](../REFERENCES.md#smith-et-al-2006)).

## Prospective memory

### Delay Theory of ongoing-task costs

Delay Theory fits the two ongoing-task responses on retained nontarget
trials. For the Linear Ballistic Accumulator (LBA), use the two-clock
readout derived below, conditional on the fitted stimulus class, block,
participant, and any response-specific or order effects. Set the boundary
to $b_j=B_j+A_j$ and add $T_{\rm er}$ to the winning time. Experiments 1
and 2 use a common $A$ in their selected variants. In the instruction
contrast in Tables 5–6, the LBA changes the response-specific boundaries
before the trial, so the same parameter change affects both word and
nonword stimuli. These inputs preserve ongoing choice and RT-bin
probabilities given the same nonfinish convention. Keeping mean rates
fixed across blocks captures the selected restriction. Experiment 2's
selected LBA still allows the correct accumulator's rate variance to
change with PM demands ([Heathcote et al., 2015, pp. 387–389, 394–400, Tables 2 and 4–6](../REFERENCES.md#heathcote-et-al-2015)).

The Ratcliff diffusion (RD) comparison has one diffusion path with
boundaries $0$ and $a$, uniform start-point variability about $z$,
normally distributed drift across trials, within-trial diffusion
coefficient $s$, and a uniform delay over $[T_0,T_0+s_t]$. A change of
start point trades the distance to one boundary for distance to the
other. The independent-clock survivor product does not apply to the
two exits of this path. With externally evaluated two-boundary passage
probabilities, the runner can preserve the binned distribution after
mixing over start, drift, and delay. A native diffusion reduction
remains open. The two fits support a similar role for threshold
adjustment in these tasks, with some dependence on model choice for
non-decision time. Their fitted specifications concern ongoing-task
responses. To recover PM hits and misses one also needs a process for
the prospective response, as in PMDC ([Heathcote et al., 2015, pp. 384–386, 393–396 and 404–405](../REFERENCES.md#heathcote-et-al-2015)).

Smith and Bayen's original tree uses a common preparatory probability
$P$. The intention probabilities are $h_1=P[M_1+(1-M_1)g]$ on targets and
$h_0=P(1-M_2)g$ on nontargets. For color matches let
$y_1=C_1+(1-C_1)c$ be the Yes probability. For nonmatches let
$y_0=(1-C_2)c$. Holding trial type and parameters fixed, the
three-response model gives
$$
((1-h_x)y_z, (1-h_x)(1-y_z), h_x).
$$
Experiment 4 requires the color response on every trial. Its
four-category law retains color within the intention branches, replacing
the last cell by $h_x y_z$ and $h_x(1-y_z)$. The package can represent this
by returning an ordered color-and-intention record from a product of two
Bernoulli branches. Summing the last two outcomes recovers the
three-category implementation. Encoding-time and task-importance
conditions enter through parameter changes. The model does not generate
the change in parameters from exposure duration or instructions ([Smith and Bayen, 2004, Figs. 1 and 6, Experiment 4, and Appendix A](../REFERENCES.md#smith-and-bayen-2004)).

Appendix A gives inversion formulas when $M_1=M_2=M$ and the biases
are fixed. Then $h_1-h_0=PM$ and $h_0/g+(h_1-h_0)=P$. Recovery of
$M$ requires $P>0$. The three-category conditional color probabilities
also require nonzero probability of observing the color response in the
relevant cell. The unrestricted branch model can preserve the observable
law despite the nonidentifiability of its seven parameters. The
author-uploaded text of Eq. A8 includes two $M_1$ subscripts on the
nontarget branch, while the prose and Eqs. A9–A10 use $M_2$. The
translation follows the nontarget branch definition. For the illustration
in Eq. 1, the displayed expression sums one hit rate from each of two
color conditions. The hit rates per target trial are $.44$ and $.438$ for
the two parameter sets, since the color conditions have the same hit
probability within set ([Smith and Bayen, 2004, Eq. 1 and Appendix A](../REFERENCES.md#smith-and-bayen-2004)).

The Horn and colleagues' multinomial processing tree (MPT) shares preparation
and target-detection parameters across the color-detection branches.
Summing the branch products gives the intention masses
$P[M_1+(1-M_1)g]$ on target trials and $P(1-M_2)g$ on nontarget trials.
Given no intention response, a match report has probability
$C_1+(1-C_1)c$ when colors match and $(1-C_2)c$ when they differ. These
are the parameter translations in the [prospective memory example](https://github.com/aaronstevenwhite/memory/blob/main/examples/trials/src/memory_examples/prospective.qvr.md). For the constrained
fit, set $M_1=M_2$ and the two guessing rates to the study's values.
This preserves the three coded cells in each input type, including
Experiments 2A and 2B after the projection onto coded categories. A
difference in response instructions can also affect timing and whether
two responses occur. These observables cannot be recovered from the
three-way projection ([Horn et al., 2011, Fig. 1 and appendix](../REFERENCES.md#horn-et-al-2011); [Blondelle et al., 2024](../REFERENCES.md#blondelle-et-al-2024)).

In Laera and colleagues' time-based task, the subject can ask for the clock
and must act within a time window. The event-based version can instead
reveal an estimate of target appearance on request. The actual cue
schedule, displayed numbers, and participant's check requests are separate
parts of the experiment. The reported concentration of time checks before
the deadline and the more uniform event-based monitoring constrain a model
of when a check is made, what the subject learns from it, and how it changes
the intended and ongoing responses. Giving a model the observed check
schedule would condition on part of the record the study seeks to explain.
The printed hypotheses and analyses leave a generative check policy
underdetermined ([Laera et al., 2025, Experiments 1–2](../REFERENCES.md#laera-et-al-2025)).

### Prospective Memory Decision Control

The Prospective Memory Decision Control (PMDC) model uses two independent
Linear Ballistic Accumulator (LBA) clocks for control trials and adds
a third clock for the prospective response on every trial in a PM block.
On a given trial draw $Z_j$ uniformly on $[0,A]$ and $V_j$ normally with
mean $v_j$ and standard deviation $s_j$. Starts and rates are independent
within and across clocks conditional on the cell and participant. The
clock reaches threshold at $(B_j+A-Z_j)/V_j$ for $V_j>0$ and otherwise
has no finite finish. Thresholds are set before the stimulus and may
vary by block, day, and response accumulator. The stimulus and target
class affect the Gaussian rate parameters. Feedforward control is
expressed through these cell parameters. The observed response is the
first threshold crossing and its latency includes the common non-decision
shift $t_0$. The original experiments record a single replacing response.
Experiment 1 varies focality, with word-only targets. Experiment 2 varies
importance and uses substring targets in both words and nonwords ([Strickland et al., 2018, Figs. 1–2 and Experiments 1–2](../REFERENCES.md#strickland-et-al-2018)).

Let $F_j(t)$ be the probability of a finite finish by decision time $t>0$.
With $\Phi$ the standard normal cumulative distribution and $b_j=B_j+A$,
it is
$$
F_j(t)=A^{-1}\int_0^A
       \left[1-\Phi\left(\frac{(b_j-z)/t-v_j}{s_j}\right)\right]\,dz.
$$
The mass of winner $j$ and observed latency in $(l,u]$ is the integral of
$F'_j(t)\prod_{k\ne j}(1-F_k(t))$ over $(l-t_0,u-t_0]\cap(0,\infty)$.
A finite deadline at decision time $d$ leaves mass $\prod_j(1-F_j(d))$.
Without a deadline, the corresponding nonfinish mass for the raw
Gaussian clocks is $\prod_j\Phi(-v_j/s_j)$. If the observable is
conditional on a finite response, divide its finite bins by one minus
that mass. Conditioning each clock separately on positive rate would
give a different law. The article and supplement specify Gaussian rates
and the race. They leave the numerical likelihood treatment of the
all-nonpositive case implicit. The package's runner can use the integrated
race masses as finite branches with their winner and time-bin marks.
This preserves the joint binned law and thus categorical hits, misses,
false alarms, and accuracy, given the binning, parameters, and convention.
The package has no native continuous LBA likelihood or sampler ([Strickland et al., 2018, Fig. 1 and Experiment 1 Model Analysis](../REFERENCES.md#strickland-et-al-2018)).

The same readout applies to (i) the most flexible or top model with rates
allowed to differ on nontarget trials across blocks, (ii) PMDC with those
rates held fixed for matched nontarget stimuli and response accumulators,
and (iii) the reduced recovery model with $s_j=1$. The posterior
interventions replace thresholds by control values, equate selected
target-trial ongoing rates to their nontarget rates, or average prospective
thresholds or rates across PM blocks. These are interventions on the
model's inputs. Fits of constrained PMDC were visually similar to the top
model, while the reported information criterion favored the top model
in both experiments. The supplement's recovery checks concern the chosen
generating values, trial counts, and priors. Full-model recovery showed
greater uncertainty for rate variances, and fixing those variances
improved recovery of some mean rates. Allowing non-decision time to vary
weakened the focality threshold contrast and removed the Experiment 1
nonword increase. These comparisons leave serial checking,
within-trial feedback between accumulators, and a separate failure to
retrieve or initiate the intention outside the assessed model ([Strickland et al., 2018, Tables 2 and 7, SI Tables 3–5 and 10, Figs. 2–4, 9, 12, 19, and 23](../REFERENCES.md#strickland-et-al-2018)).

For instance, take rounded estimates for focal targets in Experiment 1,
$A=.34$, $t_0=.13$, and $(B,v,s)$ equal to
$(1.11,2.48,.39)$, $(1.30,.49,1.49)$, and $(1.19,-1.56,1.08)$
for prospective, word, and nonword responses respectively. In the latency
bin $(.5,.8]$ seconds, the joint masses of the three responses are
$.8432294064$, $.0532062707$, and $.0001212809$, and their sum equals the
change in the probability that no clock has finished. These values use one
parameter vector assembled from reported summaries, not the published
posteriors of the participants.
