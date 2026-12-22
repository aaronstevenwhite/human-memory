---
title: "Contextual inference and the instance race"
description: "Checked reductions of the COIN model of Heald, Lengyel and Wolpert (2021) and of the instance theory of Logan (1988)."
---

## Heald et al. 2021

In the Contextual Inference (COIN) model of Heald et al., a latent context determines the distribution of cues and which motor memory generates the feedback. Fix the set of contexts and the parameters $\Pi,\Phi,(a_j,d_j)_j,Q,R$, where $\Pi$ gives the context transitions, $\Phi$ gives the cue likelihoods, and $Q$ and $R$ are the process and feedback variances. Given conditionally independent Gaussian initial states, keep a weighted component for every history of discrete contexts, and propagate its state means and variances as $m_j^-=a_jm_j+d_j$ and $V_j^-=a_j^2V_j+Q$.

Extend a parent component ending in context $i$ by each choice $j$, multiplying its weight by $\Pi_{ij}\Phi_{j,q}$ for the observed cue $q$, and normalize jointly over parents and choices. Before feedback, the commanded compensation is the weighted mean of the active $m_j^-$. After numeric feedback $y$, multiply the weight of each extended component by the normal density with mean $m_j^-$ and variance $V_j^-+R$, normalize again, and update only the active coordinate with $K_j=V_j^-/(V_j^-+R)$, $m_j^+=m_j^-+K_j(y-m_j^-)$, and $V_j^+=(1-K_j)V_j^-$. On a channel trial, skip both the feedback weight and the measurement update.

Composition of branches and weighted pooling give the exact motor command and the exact law of belief conditional on the history for this finite filter with fixed parameters, provided that the caller supplies the Gaussian densities and the numeric feedback. Collapsing the context histories can lose the dependence between the mean of a state and its assignment probability ([Heald et al., 2021, Methods Eqs. 3–6, 11–17 and SI Eqs. S14–S18, Algs. 2–3](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#heald-et-al-2021)).

```qvr
import std.data as D
import std.statespace as SS
import memory_mechanisms.association as A
import memory_mechanisms.chance as Ch

object Trial : FinSet 1
object History : FinSet 8

# Two contexts with Pi = [[.9, .1], [.2, .8]], cue likelihoods
# [[.8, .2], [.3, .7]], a = (.95, .9), d = (.01, -.01), Q = .0004 and
# R = .0025; initial means (.2, -.1) and variances (.01, .02); the first
# context has law (.6, .4). Trials 1 and 2 show cue 0 with feedback .25 and
# .3; trial 3 shows cue 1 on a channel.
define histories() : Int[Fin 8, Fin 3] !{} =
    let h : Int[Fin 8, Fin 3] = [[0, 0, 0], [0, 0, 1], [0, 1, 0], [0, 1, 1], [1, 0, 0], [1, 0, 1], [1, 1, 0], [1, 1, 1]]
    return h

define history_prior() : Real[Fin 8] !{} =
    let h <- histories()
    let pi : Real[Fin 2, Fin 2] = [[0.9, 0.1], [0.2, 0.8]]
    let first = [0.6, 0.4]
    return for k : Fin 8. first[h[k, 0]] * pi[h[k, 0], h[k, 1]] * pi[h[k, 1], h[k, 2]]

# The filter of one history is a linear-Gaussian state-space model whose
# loading picks the active context: one step is the builtin Kalman
# prediction and update that std.statespace is built from, and a channel
# trial is an observation of weight zero. The state is the Gaussian message
# over both memories, the log evidence so far, and the predicted mean of the
# active memory, which is the commanded compensation.
record Belief {command : Real, covariance : Real[Fin 2, Fin 2], evidence : Real, mean : Real[Fin 2]}

define dynamics() : Real[Fin 2, Fin 2] !{} =
    let f : Real[Fin 2, Fin 2] = [[0.95, 0.0], [0.0, 0.9]]
    return f

# The context of a trial is held as a real number, since the parameters of a
# declared distribution are real tensors.
define loading(c : Real) : Real[Fin 1, Fin 2] !{} =
    return for i : Fin 1, j : Fin 2. select(real(j) == c, 1.0, 0.0)

define coin_step(c : Real, y : Real, w : Real, s : Belief) : Belief !{} =
    let f <- dynamics()
    let h <- loading(c)
    let predicted = kalman_predict(s.mean, s.covariance, f, [0.01, -0.01], [[0.0004, 0.0], [0.0, 0.0004]])
    let updated = kalman_update(predicted.mean, predicted.covariance, [y], h, [0.0], [[0.0025]], w)
    return {command = sum(h[0] * predicted.mean), covariance = updated.covariance, evidence = s.evidence + updated.log_evidence, mean = updated.mean}

define start() : Belief !{} =
    return {command = 0.0, covariance = [[0.01, 0.0], [0.0, 0.02]], evidence = 0.0, mean = [0.2, -0.1]}

define filtered_history[m : Nat](contexts : Real[Fin m], ys : Real[Fin m], weights : Real[Fin m]) : Belief !{} =
    let first <- start()
    fold(for t : Fin m. t, first, s -> t -> coin_step(contexts[t], ys[t], weights[t], s))

# The law of the feedback on the two feedback trials given the contexts that
# produced them.
distribution Feedback(contexts : Real[Fin 2]) : Real[Fin 2]
    define log_density(ys : Real[Fin 2]) : Real !{} =
        let last <- filtered_history[2](contexts, ys, [1.0, 1.0])
        return last.evidence

# The filter as a program: the history is drawn from its law given the
# cues, and the feedback is observed from the law of its contexts.
program filtered(cued : Real[Fin 8], contexts : Real[Fin 8, Fin 2], fed : Real[Fin 2]) : Trial -> Trial
    marginalize k : History <- Categorical(probs=cued)
        let c = contexts[k]
        observe fed <- Feedback(contexts=c)
    return fed

# The law of the histories joint with the cues 0, 0, 1 that they show.
define cue_joint() : Real[Fin 8] !{} =
    let h <- histories()
    let prior <- history_prior()
    let phi : Real[Fin 2, Fin 2] = [[0.8, 0.2], [0.3, 0.7]]
    return for k : Fin 8. prior[k] * phi[h[k, 0], 0] * phi[h[k, 1], 0] * phi[h[k, 2], 1]

define fed_contexts() : Real[Fin 8, Fin 2] !{} =
    let h <- histories()
    return for k : Fin 8, t : Fin 2. real(h[k, t])

define feedback_weight(cued : Real[Fin 8], contexts : Real[Fin 8, Fin 2]) : Real[Fin 2] * Real !{} =
    handle score with Ch.weigh[Real[Fin 2]](0.0) in
        filtered(cued, contexts, [0.25, 0.3])

# The evidence for the cues and the feedback: the mass of the cues times the
# program's marginal likelihood of the feedback given them.
define evidence() : Real !{} =
    let joint <- cue_joint()
    let contexts <- fed_contexts()
    let run <- feedback_weight(joint / sum(joint), contexts)
    return sum(joint) * exp(run[1])

# The command on trial 3: each history's predicted mean of its active
# context, pooled by the history's weight given the cues and the feedback.
define command() : Real !{} =
    let h <- histories()
    let joint <- cue_joint()
    let contexts <- fed_contexts()
    let likelihoods <- traverse(for k : Fin 8. k, k -> Feedback.log_density(contexts[k], [0.25, 0.3]))
    let weights = joint * exp(likelihoods)
    let commands <- traverse(for k : Fin 8. k, k -> history_command(h[k]))
    return sum(weights * commands) / sum(weights)

define history_command(contexts : Int[Fin 3]) : Real !{} =
    let last <- filtered_history[3](for t : Fin 3. real(contexts[t]), [0.25, 0.3, 0.0], [1.0, 1.0, 0.0])
    return last.command

# The same feedback law from the varying-matrix likelihood of std.statespace.
define varying(k : Int) : Real !{} =
    let contexts <- fed_contexts()
    let f <- dynamics()
    let loadings = for t : Fin 2, i : Fin 1, j : Fin 2. select(real(j) == contexts[k, t], 1.0, 0.0)
    SS.log_likelihood_varying[2, 1, 2](for t : Fin 2. f, for t : Fin 2. [0.01, -0.01], for t : Fin 2. [[0.0004, 0.0], [0.0, 0.0004]], loadings, for t : Fin 2. [0.0], for t : Fin 2. [[0.0025]], [0.2, -0.1], [[0.01, 0.0], [0.0, 0.02]], [[0.25], [0.3]], [1.0, 1.0])

define declared(k : Int) : Real !{} =
    let contexts <- fed_contexts()
    Feedback.log_density(contexts[k], [0.25, 0.3])

property "the declared feedback law is the varying-matrix likelihood of std.statespace" [numbers=float64] forall (k : Int in [0, 1, 2, 3, 4, 5, 6, 7]) =
    expect declared(k) == varying(k) within 1e-12

test "the filter over histories against Gaussian conditioning on each history" [numbers=float64] =
    expect evidence() == 1.0966734095205161343 within 1e-12
    expect command() == 0.16178979554960550840 within 1e-12
```

Heald et al. also derive a more restricted solution for the channel phase, starting from the states and beliefs after the evoking trials. Hold $\Pi$, $a$, and $d$ fixed, omit informative cues and feedback, and start with state means $m_0$ that are independent of the initial context. A matrix read then applies $q_{n+1}=\Pi^\mathsf T q_n$, the motor update with unit input applies $m_{n+1}=a\odot m_n+d$, and a dot product gives the command $u_n=q_n\cdot m_n$. This reproduces SI Eqs. S53–S55.

For instance, take the published coefficients $\Pi_{11}=.99$, $\Pi_{22}=.90$, $a_j=.95$, and $d=(.0075,-.0075)$ with the illustrative starting values $m_0=(1,-1)$ and $q_{0,1}=1/2$ or $1$. The first channel commands for the two starting beliefs are $.086175$ and $.93835$, and as $n$ grows both commands tend to $27/220$. The equality with the channel solution of Heald et al. is exact, but that solution itself approximates the full learner, which can continue to update its parameter statistics in the absence of feedback ([Heald et al., 2021, SI §§2.7 and 5.2.2, Eqs. S53–S55](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#heald-et-al-2021)).

```qvr
# The channel phase: q_{n+1} = Pi^T q_n, m_{n+1} = a m_n + d, and the
# command is u_n = q_n . m_n. Pi_11 = .99, Pi_22 = .90, a = .95, d = (.0075, -.0075),
# and m_0 = (1, -1).
define channel_step(transposed : Real[Fin 2, Fin 2], state : Real[Fin 4]) : Real[Fin 4] !{} =
    let q = matmul(transposed, [state[0], state[1]])
    let m = [0.95, 0.95] * [state[2], state[3]] + [0.0075, -0.0075]
    return [q[0], q[1], m[0], m[1]]

define channel(start : Real, n : Int) : Real !{} =
    let pi : Real[Fin 2, Fin 2] = [[0.99, 0.01], [0.1, 0.9]]
    let transposed = for j : Fin 2, i : Fin 2. pi[i, j]
    let first = [start, 1.0 - start, 1.0, -1.0]
    let states <- scan(for k : Fin 1000. k, first, state -> k -> channel_step(transposed, state))
    let s = states[n - 1]
    return s[0] * s[2] + s[1] * s[3]

test "channel commands against the closed forms of the channel solution" [numbers=float64] =
    expect channel(0.5, 1) == 0.086175 within 1e-12
    expect channel(1.0, 1) == 0.93835 within 1e-12
    expect channel(0.5, 2) == 0.1560029625 within 1e-12
    expect channel(1.0, 2) == 0.882457675 within 1e-12
    expect channel(0.5, 10) == 0.37101421167847702995 within 1e-12
    expect channel(1.0, 10) == 0.57647879575740495255 within 1e-12
    expect channel(0.5, 1000) == 27.0 / 220.0 within 1e-12
    expect channel(1.0, 1000) == 27.0 / 220.0 within 1e-12
```

The derivation of single-trial learning gives a further conditional readout. Assume zero starting means, negligible retention loss and drift across the channel–feedback–channel triplet (a retention coefficient of one and a drift of zero in the equality), a common signed error $e$, and a common Kalman gain $K$. The predicted change is then $K e\,\gamma_t\cdot\psi_{t+1}$, where the responsibility $\gamma_t$ for updating on the feedback trial and the predicted context $\psi_{t+1}$ on the second channel trial are separate inputs. Their overlap captures the contrast in cue consistency conditional on those vectors, but generating the vectors requires a model of inference ([Heald et al., 2021, SI §5.3, Eqs. S59–S60](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#heald-et-al-2021)).

```qvr
object Context : FinSet 2

# One exposure trial between two channel trials, with zero starting means,
# a = 1, d = 0, a common variance and so a common Kalman gain, feedback .3,
# and the exposure cue 0. The responsibilities come from a program that
# observes the feedback; each context's state moves by its responsibility
# times its gain times its own error.
program feedback(predicted : Real[Fin 2], means : Real[Fin 2], scales : Real[Fin 2], context : Int, y : Real) : Trial -> Trial
    observe context <- Categorical(probs=predicted)
    let mean = means[context]
    let scale = scales[context]
    observe y <- Normal(loc=mean, scale=scale)
    return context

define responsibility(predicted : Real[Fin 2], means : Real[Fin 2], scales : Real[Fin 2], context : Int, y : Real) : Real !{} =
    let run <- answered(predicted, means, scales, context, y)
    return exp(run[1])

define answered(predicted : Real[Fin 2], means : Real[Fin 2], scales : Real[Fin 2], context : Int, y : Real) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        feedback(predicted, means, scales, context, y)

# The responsibilities of the two contexts for the feedback: the program's
# weight of each context, normalized.
define posterior(predicted : Real[Fin 2], means : Real[Fin 2], scales : Real[Fin 2], y : Real) : Real[Fin 2] !{} =
    let weights <- traverse(for j : Fin 2. j, j -> responsibility(predicted, means, scales, j, y))
    return weights / sum(weights)

define cued(transposed : Real[Fin 2, Fin 2], beliefs : Real[Fin 2], cues : Real[Fin 2, Fin 2], cue : Int) : Real[Fin 2] !{} =
    let ahead = matmul(transposed, beliefs)
    let joint = for j : Fin 2. ahead[j] * cues[j, cue]
    return joint / sum(joint)

define single_trial(next_cue : Int) : Real !{} =
    let pi : Real[Fin 2, Fin 2] = [[0.9, 0.1], [0.2, 0.8]]
    let cues : Real[Fin 2, Fin 2] = [[0.8, 0.2], [0.3, 0.7]]
    let transposed = for j : Fin 2, i : Fin 2. pi[i, j]
    let retention = [1.0, 1.0]
    let drift = [0.0, 0.0]
    let r = 0.0025
    let y = 0.3
    let means = [0.0, 0.0]
    let before = sum([0.5, 0.5] * means)
    let predicted <- cued(transposed, [0.5, 0.5], cues, 0)
    let m = retention * means + drift
    let v = retention * retention * [0.04, 0.04] + 0.0004
    let scales = sqrt(v + r)
    let gamma <- posterior(predicted, m, scales, y)
    let gain = v / (v + r)
    let learned = m + gamma * gain * (y - m)
    let next = retention * learned + drift
    let ahead <- cued(transposed, gamma, cues, next_cue)
    let after = sum(ahead * next)
    return after - before

define unequal_posterior() : Real[Fin 2] !{} =
    let pi : Real[Fin 2, Fin 2] = [[0.9, 0.1], [0.2, 0.8]]
    let cues : Real[Fin 2, Fin 2] = [[0.8, 0.2], [0.3, 0.7]]
    let transposed = for j : Fin 2, i : Fin 2. pi[i, j]
    let predicted <- cued(transposed, [0.5, 0.5], cues, 0)
    let scales = sqrt([0.0404, 0.0404] + 0.0025)
    posterior(predicted, [0.1, -0.1], scales, 0.3)

# With zero starting means the feedback cannot tell the contexts apart, and
# the responsibilities equal the predicted law; with means .1 and -.1 they
# are Bayes' rule over the two Gaussian feedback laws.
test "responsibilities against Bayes' rule when the contexts predict different feedback" [numbers=float64] =
    expect unequal_posterior() == [0.9295699045583761, 0.07043009544162396] within 1e-12

test "single-trial learning against K e gamma . psi" [numbers=float64] =
    expect single_trial(0) == 0.19839176041349954393 within 1e-12
    expect single_trial(1) == 0.13270668689380275995 within 1e-12
```

The sticky Chinese restaurant franchise for context transitions and the corresponding franchise for cues give finite categorical prior branches on a finite horizon. Keep the occupied tables, the identities that they serve, and separate counts of considered identities for the cases wherein stickiness overrides an assignment. Each new identity can be represented by the next unused label. This preserves the joint prior on partitions, by induction over table updates.

```qvr
# The sticky franchise for context transitions over three trials, with
# alpha = 1, kappa = 2 and gamma = .5. The state is one tensor, since a
# resumption of the Chance effect cannot hold a record: row r, columns 0 to 2
# hold the counts of restaurant r's tables; columns 3 to 5 the contexts that
# those tables serve; column 6 the number of tables that considered context
# r; and column 7 holds the next unused label (row 0), the current context
# (row 1), and the sequence of contexts so far in base 4 (row 2). The context
# before the first trial is 0, and no table is occupied.
define franchise_start() : Real[Fin 4, Fin 8] !{} =
    return for r : Fin 4, k : Fin 8. select(k == 7 && r == 0, 1.0, 0.0)

# One customer, drawn in the Chance effect, whose handler resumes once per
# outcome: the laws of the table, the considered context and the override
# depend on the tables that earlier draws left.
define seat(state : Real[Fin 4, Fin 8], t : Int) : Real[Fin 4, Fin 8] !{Ch.chance} =
    let alpha = 1.0
    let kappa = 2.0
    let gamma = 0.5
    let here = for r : Fin 4. select(real(r) == state[1, 7], 1.0, 0.0)
    let counts = for s : Fin 3. sum over r : Fin 4. here[r] * state[r, s]
    let dishes = for s : Fin 3. sum over r : Fin 4. here[r] * state[r, s + 3]
    let total = sum(counts)
    let tables = [counts[0], counts[1], counts[2], alpha + kappa] / (total + alpha + kappa)
    let table <- Ch.choose[4](tables)
    if table < 3 then
        let served = dishes[min(table, 2)]
        let seated = for r : Fin 4, k : Fin 8. state[r, k] + select(here[r] > 0.0 && k == table, 1.0, 0.0)
        moved(seated, served)
    else
        let considered = for r : Fin 4. state[r, 6]
        let menu = [considered[0], considered[1], considered[2], considered[3], gamma] / (sum(considered) + gamma)
        let dish <- Ch.choose[5](menu)
        let label = select(dish == 4, state[0, 7], real(min(dish, 3)))
        let override <- perform Ch.chance.flip(kappa / (alpha + kappa))
        let served = select(override, state[1, 7], label)
        let slot = sum(select(counts > 0.0, 1.0, 0.0))
        let opened = for r : Fin 4, k : Fin 8. select(here[r] > 0.0 && real(k) == slot, 1.0, select(here[r] > 0.0 && real(k) == slot + 3.0, served, state[r, k]))
        let noted = for r : Fin 4, k : Fin 8. opened[r, k] + select(k == 6 && real(r) == label, 1.0, select(k == 7 && r == 0 && dish == 4, 1.0, 0.0))
        moved(noted, served)

define moved(state : Real[Fin 4, Fin 8], served : Real) : Real[Fin 4, Fin 8] !{} =
    return for r : Fin 4, k : Fin 8. select(k == 7 && r == 1, served, select(k == 7 && r == 2, 4.0 * state[r, k] + served, state[r, k]))

# The sequence of three contexts as one of 64 outcomes, indexed by
# 16 a + 4 b + c.
define contexts() : Real[Fin 64] !{Ch.chance} =
    let start <- franchise_start()
    let last <- fold(for t : Fin 3. t, start, state -> t -> seat(state, t))
    return for s : Fin 64. select(real(s) == last[2, 7], 1.0, 0.0)

# One enumeration of every seating gives the whole prior law.
define prior() : Real[Fin 64] !{} =
    handle Ch.chance with Ch.expectations[64] in
        contexts()

# The law that recursive enumeration in exact rationals gives in
# human-memory-notes/derivations/franchise.py.
define enumerated_prior() : Real[Fin 64] !{} =
    let law : Real[Fin 64] = [0.4, 0.06666666666666667, 0.028888888888888888, 0.0044444444444444444, 0.0, 0.1037037037037037, 0.007407407407407408, 0.0, 0.0, 0.007407407407407408, 0.044444444444444446, 0.003703703703703704, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2740740740740741, 0.018518518518518517, 0.003703703703703704, 0.0, 0.0049382716049382715, 0.02962962962962963, 0.0024691358024691358, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    return law

define prior_deviation() : Real !{} =
    let law <- prior()
    let expected <- enumerated_prior()
    return max(abs(law - expected))

test "the franchise prior over all 64 sequences against recursive enumeration of every seating" [numbers=float64] =
    expect prior_deviation() == 0.0 within 1e-12
```

The full inference of Heald et al. also learns the continuous dynamics and the cue and transition probabilities, creates contexts in response to evidence, and uses nested sequential Monte Carlo to integrate over feedback that is unavailable to the experimenter. In particular, its motor expression averages weighted states within each particle before averaging over particles. Neither the filter with fixed parameters nor the franchise update thus recovers the fitted motor trajectories, the likelihood, or the latent contextual statistics of the full model ([Heald et al., 2021, SI Eqs. S5–S10 and S37, §§2.7–2.9](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#heald-et-al-2021)).

## Logan 1988

Logan's instance theory stores each attended encounter with a stimulus and a goal separately. On the $r$th presentation under consistent mapping, all $n=r-1$ earlier instances of the item race with one another and, in the simulated variant, with an algorithm. With independent timers, per-instance survival $S(t)$, and algorithm survival $S_A(t)$, the minimum finishing time has survival $S_A(t)S(t)^n$, and removing the algorithm gives Eq. A1.

Use a store of traces keyed by item and goal, and use `pool` to count the eligible traces or to multiply their survival terms. The count can be reused across queries of the clock when the eligible traces share a fixed parent law. A count keyed by item alone includes both task interpretations of the item and can be queried separately from the race conditional on the goal. Predicting the frequency estimates of Experiment 5 would require a response model ([Logan, 1988, pp. 495–501 and 509–510, and Appendix A](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#logan-1988)).

For the exponential case in Appendix A, the combined rate is $\Lambda=\lambda_A+n\lambda_M$, the algorithm wins with probability $\lambda_A/\Lambda$, and the winner is independent of the minimum duration. The same result holds more generally for independent Weibull clocks with a common shape $k$ and a common time origin, using rates $a_i^{-k}$ for scales $a_i$ on the transformed clock $t^k$. Thus, for a winner of class $j$ and a bin $(l,u]$ measured from that origin, the complete finite weight is

$$
\frac{\lambda_j}{\Lambda}
    \left[\exp(-\Lambda l^k)-\exp(-\Lambda u^k)\right].
$$

Here, the rate of the memory class is $n\lambda_M$. Use choice proportional to rate and branch over the time bins, including the survivor mass at a finite deadline where there is one. This derives the finite joint readout from the parameters alone, without the full response record being provided in advance.

```qvr
# Each attended encounter is one trace, keyed by item and goal.
record Instance {item : String, goal : String}

define store() : D.List[Instance] !{} =
    let empty : D.List[Instance] = D.Nil
    let lexical : Instance = {item = "dog", goal = "lexical"}
    let semantic : Instance = {item = "dog", goal = "semantic"}
    let other : Instance = {item = "cat", goal = "lexical"}
    return D.Cons(lexical, D.Cons(semantic, D.Cons(lexical, D.Cons(other, D.Cons(semantic, D.Cons(lexical, empty))))))

# Two memories over the same traces: an instance counts toward a cue when it
# shares the cue's item and goal, or its item alone.
module SameGoal : A.TraceMemory
    export family Trace : Type = Instance
    export family Cue : Type = Instance
    export family Content : Type = Real
    export define zero() : Real !{} =
        return 0.0
    export define match(cue : Instance, trace : Instance) : Real !{} =
        return select(cue.item == trace.item && cue.goal == trace.goal, 1.0, 0.0)
    export define accumulate(total : Real, weight : Real, trace : Instance) : Real !{} =
        return total + weight

module SameItem : A.TraceMemory
    export family Trace : Type = Instance
    export family Cue : Type = Instance
    export family Content : Type = Real
    export define zero() : Real !{} =
        return 0.0
    export define match(cue : Instance, trace : Instance) : Real !{} =
        return select(cue.item == trace.item, 1.0, 0.0)
    export define accumulate(total : Real, weight : Real, trace : Instance) : Real !{} =
        return total + weight

module Eligible = A.Pooled(SameGoal)
module Encountered = A.Pooled(SameItem)

define eligible(cue : Instance) : Real !{} =
    let traces <- store()
    Eligible.read(cue, traces)

define encountered(cue : Instance) : Real !{} =
    let traces <- store()
    Encountered.read(cue, traces)

# Weibull finishing times of common shape 2 from a common origin: scale 1.2
# for the algorithm and 1.5 for each instance. On the clock t^2 the classes
# have rates 1.2^-2 and n 1.5^-2, and the minimum is a Weibull time of shape
# 2 whose rate is their sum.
define rates(n : Real) : Real[Fin 2] !{} =
    return [exp(-2.0 * log(1.2)), n * exp(-2.0 * log(1.5))]

define fastest(n : Real) : Real !{} =
    let r <- rates(n)
    return exp(-0.5 * log(sum(r)))

define edges() : Real[Fin 5] !{} =
    return [0.0, 0.3, 0.6, 1.0, 2.0]

# The restricted readout: the winner by choice proportional to rate, and the
# minimum recorded as the bin that holds it, or as past the deadline of 2.
program respond(rates : Real[Fin 2], scale : Real, winner : Int, time : Real, upper : Real, status : Int) : Trial -> Trial
    let chances = rates / sum(rates)
    observe winner <- Categorical(probs=chances)
    observe time <- Weibull(scale=scale, concentration=2.0) [cens=status, cens_upper=upper]
    return winner

define weighed(rates : Real[Fin 2], scale : Real, winner : Int, time : Real, upper : Real, status : Int) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        respond(rates, scale, winner, time, upper, status)

# Bin b < 4 is the interval (e_b, e_(b+1)]; bin 4 is the survivor mass past
# the deadline.
define joint(cue : Instance, winner : Int, bin : Int) : Real !{} =
    let n <- eligible(cue)
    let r <- rates(n)
    let scale <- fastest(n)
    let e <- edges()
    let run <- weighed(r, scale, winner, e[min(bin, 4)], e[min(bin + 1, 4)], select(bin == 4, 1, 2))
    return exp(run[1])

# The race itself: the winner's finishing density times the survival of
# every other clock, integrated over the bin.
define survival(scale : Real, t : Real) : Real !{} =
    return exp(-(t / scale) * (t / scale))

define density(scale : Real, t : Real) : Real !{} =
    return exp(weight_value(log_prob(Weibull(scale=scale, concentration=2.0), t)))

define finishing(n : Real, winner : Int, t : Real) : Real !{} =
    let fa <- density(1.2, t)
    let fm <- density(1.5, t)
    let sa <- survival(1.2, t)
    let sm <- survival(1.5, t)
    return select(winner == 0, fa * exp(n * log(sm)), n * fm * exp((n - 1.0) * log(sm)) * sa)

define raced(cue : Instance, winner : Int, bin : Int) : Real !{} =
    let n <- eligible(cue)
    let e <- edges()
    let rule = gauss_legendre(size=24)
    let half = 0.5 * (e[bin + 1] - e[bin])
    let nodes = half * rule.nodes + 0.5 * (e[bin] + e[bin + 1])
    let values <- traverse(nodes, t -> finishing(n, winner, t))
    return half * sum(rule.weights * values)

# Retrieval alone: the probability that the fastest of n instances finishes
# by x.
define retrieved(n : Real, x : Real) : Real !{} =
    let rule = gauss_legendre(size=24)
    let nodes = 0.5 * x * rule.nodes + 0.5 * x
    let values <- traverse(nodes, t -> instances(n, t))
    return 0.5 * x * sum(rule.weights * values)

define instances(n : Real, t : Real) : Real !{} =
    let fm <- density(1.5, t)
    let sm <- survival(1.5, t)
    return n * fm * exp((n - 1.0) * log(sm))

define unfinished(cue : Instance) : Real !{} =
    let n <- eligible(cue)
    let scale <- fastest(n)
    survival(scale, 2.0)

define probe() : Instance !{} =
    return {item = "dog", goal = "lexical"}

# The probed item and goal: the dog under the lexical goal.
define probe_counts() : Real[Fin 2] !{} =
    let cue <- probe()
    let n <- eligible(cue)
    let m <- encountered(cue)
    return [n, m]

define probe_joint(winner : Int, bin : Int) : Real !{} =
    let cue <- probe()
    joint(cue, winner, bin)

define probe_raced(winner : Int, bin : Int) : Real !{} =
    let cue <- probe()
    raced(cue, winner, bin)

define probe_unfinished() : Real !{} =
    let cue <- probe()
    unfinished(cue)

define contracted(c : Real, n : Real) : Real !{} =
    retrieved(c * n, 0.7 * exp(-0.5 * log(c)))

test "pool counts the instances of the attended item and goal" =
    expect probe_counts() == [3.0, 5.0] exactly

property "the rate-proportional winner and the binned minimum are the integrated race" [numbers=float64] forall (winner : Int in [0, 1], bin : Int in [0, 1, 2, 3]) =
    expect probe_joint(winner, bin) == probe_raced(winner, bin) within 1e-12

test "the joint readout against the closed form of Appendix A" [numbers=float64] =
    expect probe_joint(0, 1) == 0.12029988145141371304 within 1e-12
    expect probe_joint(0, 3) == 0.044975177136633411028 within 1e-12
    expect probe_joint(1, 0) == 0.10968680947178270526 within 1e-12
    expect probe_joint(1, 2) == 0.23032194259888032655 within 1e-12
    expect probe_unfinished() == 0.0003001851487690368332 within 1e-12

property "multiplying the instances by c contracts retrieval times by c^(-1/k)" [numbers=float64] forall (c : Real in [2.0, 4.0], n : Real in [1.0, 3.0]) =
    expect contracted(c, n) == retrieved(n, 0.7) within 1e-12
```

When only the identical Weibull retrieval clocks race, multiplying $n$ by a factor contracts the entire distribution of durations by that factor raised to the power $-1/k$. Appendix A also proposes a broader asymptotic power law, for which a positive lower endpoint alone is insufficient. If a parent distribution has $F(t)=\exp(-1/t)$ near zero, then $1-(1-F(t))^n=p$ for fixed $p$ implies that $t$ is of order $1/\log n$. The exact survival identity holds for this example, while the exact Weibull scaling does not.

Clocks of different shapes generally make the winner dependent on the duration. Truncated-normal fits, adaptive shifts of strategy, and errors under varied mapping do not follow from the restricted joint readout ([Logan, 1988, Appendix A and Experiment 4](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#logan-1988)).
