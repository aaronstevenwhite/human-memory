# Reductions between models of memory

A memory model has to specify how experience changes memory, how a cue
elicits evidence, and how that evidence generates a response. For instance,
a color report, a recognition judgment, and the order of several recalls
can depend on the same latent memory state while measuring different aspects
of that state. We ask which transformations preserve the law of those
measurements.

We make two structural claims. First, sums of independently cued trace
contributions admit a sufficient matrix representation when the matching
function factors through finite features and the allowed interventions
commute with the representation. Second, a state translation that commutes
with joint response and state transitions preserves complete records of a
shared adaptive experiment. We first state these claims and then
apply them to the models in the package, identifying for each the
predictions that require additional mechanisms.

## Cue-dependent superposition

Let occurrence $i$ have a key $k_i$, a value $v_i$, and gain $g_i$.
For real vectors and a fixed feature map $\phi$, suppose the response
evidence is

$$
E(q)=\sum_i g_i v_i\langle \phi(k_i),\phi(q)\rangle .
$$

Encode by adding $g_i v_i\phi(k_i)^\top$ to a matrix $B$, initialized
to zero or to a stated prior association matrix. Retrieve by multiplying
$B\phi(q)$. This gives the same evidence for every represented cue by
linearity. Distinct key and cue feature maps also work when their inner
product gives the match.

A potential worry is that any finite table can be represented with one-hot
keys. Such a representation can grow with the number of possible cues.
The useful reduction holds when the matrix dimensions are fixed before
the trial and the same read commutes with incremental encoding. The
matrix can then preserve retrieval while discarding occurrence identities.
Selective removal or metadata readout can require those identities. A
common retention factor $\delta$ commutes with the translation because
it acts by scalar multiplication on both sides. Since the commutation holds
for each encoding step, induction on the number of occurrences extends it to
any study sequence.

## Observable records

A protocol with state $w$ determines its next input from $w$, or declares
the trial complete. A model kernel at input $i$ gives a finite joint law of
the next state $s'$ and action $a$. The protocol uses $a$ to update $w$
and optionally records a value. The trial law is the sum, over paths with
a given record and ending, of the products of their conditional weights.

For a state map $f$, require
$$
(f\times \mathrm{id})_*K_{\mathrm{fine}}(s,i)
=K_{\mathrm{coarse}}(f(s),i)
$$
for every reachable state and offered input. This hypothesis preserves the
joint law of actions and translated successor states. It thus permits
induction through a protocol whose next input depends on a previous action.
In the simplest case the branches of the two kernels correspond one to one
after translation, and the induction gives equal lists of weighted records.
The condition also permits several fine successors to share one translated
successor. Their weights are then summed, and since multiplication
distributes over the sum, the mass of each complete record is unchanged.

The [runner](https://github.com/aaronstevenwhite/memory/blob/main/packages/interaction/src/interaction/runs.qvr.md#tasks-and-the-probability-of-a-record) distinguishes protocol completion from reaching the configured
input budget. If the protocol would still offer input, the record is marked
truncated. A recorded stop can be an action from the model, in which case
the choice between output and stopping is part of the transition law. A
single-probe match can leave both the stopping rule and the law of later
responses unidentified.

## MINERVA 2

In the 1984 model, state is one ternary feature vector $t_i$ per studied
occurrence. For a probe $q$, let $U_i$ be the number of coordinates
nonzero in either the probe or the trace. Equations 1–4 give
$a_i=(q^\top t_i/U_i)^3$, intensity $\sum_i a_i$, and content
$\sum_i a_i t_i$. `traces.echo` implements these as a single weighted
sum of values $(1,t_i)$. The probability of a feature surviving study is
the model's $L$. An adapter represents that event by drawing a mask and
passing the surviving features to `masked`. The recognition fixture
enumerates independent feature masks at $L=1/2$, then reuses the same
trace across both probes. The all-zero union has undefined normalization
in the printed formula. The implementation assigns it zero activation ([Hintzman, 1984](../REFERENCES.md#hintzman-1984)).

Arbitrary supports are handled directly. For a fixed trace support $S$,
the cubic numerator equals $\langle q^{\otimes3},t_i^{\otimes3}\rangle$.
Store a separate matrix for each support, with key $t_i^{\otimes3}$ and
value $(1,t_i)$. Read each block with $q^{\otimes3}$, divide by
$|S\cup\operatorname{supp}(q)|^3$, then sum. This gives an exact
algebraic compression of the realized echo, though the number of occupied
support blocks and cubic features can make direct pooling cheaper. A
second-moment matrix alone fails even for full supports. The two sets of
four ternary sign vectors with respectively positive and negative sign
products have identical first and second moments. Their intensities
against $(1,1,1)$ are respectively $8/9$ and $-8/9$.

A threshold yields an old/new or confidence category, and comparing two
intensities yields the preferred alternative given a tie rule. A partial
probe can return content in coordinates absent from the probe, giving a
paired-associate readout. The fixture checks that an independent encoding
event is shared by the two judgments and that a partially specified cue
recalls a feature outside its support. The translation extends to
externally specified trace erasure by coupling its masks. The compressed
echo alone does not identify which occurrence was erased. Iterative
normalization of the echo and the learning-to-criterion simulations
require further design choices.

## Direct working-memory interference

In the direct-route, no-focus restriction of Oberauer and Lin's
Interference Model (IM), let $u_i(x)$ be the response profile of item
$i$, either a von Mises density for the visual model or a one-hot profile
for the categorical model. Let $d_i(\ell)=\exp[-sD(L_i,\ell)]$ at each
cue on a fixed finite grid. At encoding step $i$, multiply the current
binding matrix by $\delta$ and add
$(1+\beta\pi^{i-1})u_i d_i^\top$. After $n$ study events, read the
column at the probed cue and multiply the resulting vector by
$\delta^{o-1}$ at output position $o$. This yields the per-item
coefficient in Equation 9 and the cue-dependent activation in
Equations 2 and 10. The uncued profile and background are separate ([Oberauer and Lin, 2024](../REFERENCES.md#oberauer-and-lin-2024)).

Normalize the resulting activation for the additive-background version
(Equation 5), or set the background contribution to zero and use softmax
with the stated Gumbel scale for the signal-detection version (Equation 6).
With fixed item profiles and cue grid, this preserves the full categorical
response law at every output position. For the visual experiment the grid
indexes the finite response options, and the values on the grid must use
the same response-density convention as the source. A normalized finite
grid is an approximation if the target is a continuous-angle density.

Appendix A equates automatic updating with multiplicative temporal-context
or end-marker cues for the same event count. An intervention that adds
retention events to only one mechanism falls outside that equivalence. The
direct-route restriction sets aside the fitted mixture of direct and
indirect access, the latter defined separately for mediation and scanning
in Appendix B, and the last-in-first-out attentional contribution. Thus
the fixture checks the restricted categorical law and does not reproduce
the authors' best-fit model or its model-selection results ([Oberauer and Lin, 2024](../REFERENCES.md#oberauer-and-lin-2024)).

The slots-and-averaging model provides a different use of the response
interface. Given a probe-color center and $P_m$, the measurement model
mixes the informed von Mises response law with uniform guessing. A finite
protocol can preserve bin probabilities exactly when passed integrals of
each component over the bins. A fitted width specifies the measurement
law for that condition. An allocation rule for slots is a separate
hypothesis, and its square-root prediction for width does not follow
from the mixture alone. This observation-law translation is analytic ([Zhang and Luck, 2008](../REFERENCES.md#zhang-and-luck-2008)).

## Binary attractor associations

For each stored binary pattern $v_i$, translate the key and value to
$2v_i-1$. Encode by an outer product with unit gain followed by
zeroing the diagonal, as in Hopfield's Equation 2. The read is the
postsynaptic field $Bv$ for the current binary state $v$. On an
asynchronous attempt, only the selected site changes, according to
the sign of its field relative to its threshold (Equation 1). The
implementation retains the old bit on a threshold tie. On a fixed
site-attempt schedule and away from ties, this preserves the entire
binary-state trajectory. A distribution over schedules preserves the
induced trajectory distribution if both representations use the same
clock law. The fixture fixes the first attempted site. The physical
clock, clipped synapses, and the asymmetric sequence extension are
outside the check ([Hopfield, 1982](../REFERENCES.md#hopfield-1982)).

## Time-variant fact recall

For the first factual probe in the second session, state is the earlier
encounter history of the probe item. In the scaled-age variant, compute
$t_j=t_{w,j}+h t_b$, where $t_b$ is time between sessions. The base
level is $A=\log\sum_j t_j^{-d}$. The recall law is
$\operatorname{Bernoulli}(\operatorname{logistic}((A-\tau)/s))$,
matching Equations 1, 2, and 5. The caller specifies which of
$h,d,\tau$ varies with the interval. With known parameters, the
translation preserves the conditional response law for each practice
history and corresponding probe. It does not constrain the architecture's
choice among competing chunks or its response times. The fixture uses
effective ages 4 and 6 and checks $5/17$ against the logistic transform
of $\log(1/4+1/6)$. The [fact recall example](../src/human_memory/examples/fact_recall.qvr.md)
uses the public activation and criterion operations ([van der Velde et al., 2026](../REFERENCES.md#van-der-velde-et-al-2026)).

The model comparison suggests caution about mechanistic identification.
Changing the retrieval threshold and changing the rate of memory loss can
fit the same cross-session accuracy pattern. A shared time-dependent
activation and threshold interface reflects that difference in state and
intervention, even when a single binary response does not distinguish
them ([van der Velde et al., 2026](../REFERENCES.md#van-der-velde-et-al-2026)).

## Multirate motor adaptation

The two-state model maps $(x_f,x_s)$ directly to a retained state
vector, with retention $(A_f,A_s)$ and sensitivity $(B_f,B_s)$.
Read $y=x_f+x_s$ before updating. The input is either a perturbation
$p$, giving error $p-y$, or the intervention $do(e=0)$. Then
$x_i'=A_ix_i+B_ie$ for each state. This gives the same point mass on
the entire output trajectory for every disturbance and clamp schedule,
including protocols that switch phase based on the previous response.
The one-state model is the same update at dimension one. Equation 2's
gain-specific model adds sign clipping and does not have the same
linear update ([Smith et al., 2006](../REFERENCES.md#smith-et-al-2006)).

There is a further exact equivalence for $B_f\ne 0$. Let
$r=B_s/B_f$, $z=x_s-rx_f$. Then
$z'=A_sz+r(A_s-A_f)x_f$ and $y=(1+r)x_f+z$.
The fast state still reads the teaching error directly. The translated
state $z$ reads the fast state and has no direct error term. This
gives the cascade realization of the same input-output law. A scalar
compression to $y$ fails even under a zero-error intervention.
States $(-1,1)$ and $(0,0)$ both yield zero, then yield distinct
outputs if $A_s\ne A_f$. The response-contingent fixture begins
with the former pair and stops at the first observed rebound. A second
fixture uses the parallel model's reported Figure 3D coefficients ([Smith et al., 2006](../REFERENCES.md#smith-et-al-2006)).

## Event-based prospective memory

Figure 1 in Blondelle et al. has four cue conditions, crossing target
status with the ongoing color match. Its latent branches are detection
of the color relation, prospective preparation, retrospective target
discrimination, and guessing on either dimension. Let $q$ denote
the intention response probability. On a target trial,
$q=P[M_1+(1-M_1)g]$. On a nontarget trial,
$q=P(1-M_2)g$. The same expression holds for either of the color
detection outcomes. Thus in the branches without an intention response,
the match response has conditional probability
$b=C_1+(1-C_1)c$ on a match trial and $b=(1-C_2)c$ otherwise ([Blondelle et al., 2024](../REFERENCES.md#blondelle-et-al-2024)).

Summing leaves yields $(q,(1-q)b,(1-q)(1-b))$ for the intention,
match, and nonmatch responses. The resulting three branches preserve
the categorical law for all four cue conditions, and the same transition
can be used inside a protocol offering arbitrary sequences of these
conditions. The fitted application imposes $M_1=M_2$ and uses
$c=.50,g=.08$. The reduction concerns Figure 1 and the category
counts. It makes no timing prediction and does not identify a causal
monitoring process from the frequencies alone ([Blondelle et al., 2024](../REFERENCES.md#blondelle-et-al-2024)).

The [prospective memory example](https://github.com/aaronstevenwhite/memory/blob/main/examples/trials/src/memory_examples/prospective.qvr.md)
computes $q$ and $b$, supplies its intention response with probability
$q$, and supplies the two ongoing branches as the fallback law with
weights $b$ and $1-b$. The [`replace`](https://github.com/aaronstevenwhite/memory/blob/main/packages/interaction/src/interaction.qvr.md#operations-on-a-step) operation composes these
transitions. It also admits a different successor state on the
replacement branch or on each fallback branch.

## Bounds on the generalization

The context module implements a reusable unit-vector update. If
$c' = \rho c + \beta u$ for unit vectors $c,u$, solving
$\|c'\|^2=1$ gives
$\rho = -\beta\langle c,u\rangle + \sqrt{1-\beta^2+\beta^2\langle c,u\rangle^2}$.
The fixture checks its geometry. Identifying a published model with
this operation also requires specifying when inputs come from
features, reinstatement, or source changes, and which race, suppression,
and stopping mechanism draws the next response. The package has no
checked full contextual free-recall reduction.

The main open questions are (i) which continuous-time response kernels
can preserve recall order, confidence, latency, and censoring jointly,
(ii) which replay-dependent updates preserve the predictions of
consolidation models, and (iii) which observable or intervention
distinguishes trace loss, context change, and response threshold shifts
when accuracy agrees. The [coverage matrix](COVERAGE.md) gives the
specific variants that motivate each question.
