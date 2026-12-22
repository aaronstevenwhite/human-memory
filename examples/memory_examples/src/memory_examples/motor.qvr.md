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
import memory_mechanisms.association as A
import memory_mechanisms.chance as Ch
import memory_mechanisms.motor as Mo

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

# One trial of one history: predict both states, read the active context's
# feedback law, and update only the active coordinate when there is
# feedback. The state holds both means, both variances, and the active
# predicted mean and feedback variance.
define kalman_step(c : Int, y : Real, observed : Bool, s : Real[Fin 6]) : Real[Fin 6] !{} =
    let a = [0.95, 0.9]
    let r = 0.0025
    let m <- Mo.update[2]([s[0], s[1]], a, [0.01, -0.01], 1.0)
    let v = a * a * [s[2], s[3]] + 0.0004
    let k = select(observed, v[c] / (v[c] + r), 0.0)
    let after = for j : Fin 2. select(j == c, m[j] + k * (y - m[j]), m[j])
    let spread = for j : Fin 2. select(j == c, (1.0 - k) * v[j], v[j])
    return [after[0], after[1], spread[0], spread[1], m[c], v[c] + r]

define trajectory(k : Int) : Real[Fin 3, Fin 6] !{} =
    let h <- histories()
    let ys = [0.25, 0.3, 0.0]
    let observed = [true, true, false]
    let first = [0.2, -0.1, 0.01, 0.02, 0.0, 0.0]
    scan(for t : Fin 3. t, first, s -> t -> kalman_step(h[k, t], ys[t], observed[t], s))

# The filter as a program: draw a history, observe the three cues, and
# observe each feedback from the active context's predictive law.
program filtered(prior : Real[Fin 8], contexts : Int[Fin 8, Fin 3], cues : Real[Fin 2, Fin 2], means : Real[Fin 8, Fin 2], scales : Real[Fin 8, Fin 2], first_cue : Int, second_cue : Int, third_cue : Int, first : Real, second : Real) : Trial -> Trial
    marginalize k : History <- Categorical(probs=prior)
        let c = contexts[k]
        let l0 = cues[c[0]]
        let l1 = cues[c[1]]
        let l2 = cues[c[2]]
        observe first_cue <- Categorical(probs=l0)
        observe second_cue <- Categorical(probs=l1)
        observe third_cue <- Categorical(probs=l2)
        let m = means[k]
        let s = scales[k]
        let m0 = m[0]
        let s0 = s[0]
        let m1 = m[1]
        let s1 = s[1]
        observe first <- Normal(loc=m0, scale=s0)
        observe second <- Normal(loc=m1, scale=s1)
    return first_cue

# The same program with the history observed, which gives each history's
# weight for pooling the commands.
program weighted_history(prior : Real[Fin 8], contexts : Int[Fin 8, Fin 3], cues : Real[Fin 2, Fin 2], means : Real[Fin 8, Fin 2], scales : Real[Fin 8, Fin 2], k : Int, first_cue : Int, second_cue : Int, third_cue : Int, first : Real, second : Real) : Trial -> Trial
    observe k <- Categorical(probs=prior)
    let c = contexts[k]
    let l0 = cues[c[0]]
    let l1 = cues[c[1]]
    let l2 = cues[c[2]]
    observe first_cue <- Categorical(probs=l0)
    observe second_cue <- Categorical(probs=l1)
    observe third_cue <- Categorical(probs=l2)
    let m = means[k]
    let s = scales[k]
    let m0 = m[0]
    let s0 = s[0]
    let m1 = m[1]
    let s1 = s[1]
    observe first <- Normal(loc=m0, scale=s0)
    observe second <- Normal(loc=m1, scale=s1)
    return k

define inputs() : Real[Fin 8, Fin 3, Fin 6] !{} =
    traverse(for k : Fin 8. k, k -> trajectory(k))

define cue_laws() : Real[Fin 2, Fin 2] !{} =
    let cues : Real[Fin 2, Fin 2] = [[0.8, 0.2], [0.3, 0.7]]
    return cues

define marginal(prior : Real[Fin 8], contexts : Int[Fin 8, Fin 3], cues : Real[Fin 2, Fin 2], means : Real[Fin 8, Fin 2], scales : Real[Fin 8, Fin 2]) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        filtered(prior, contexts, cues, means, scales, 0, 0, 1, 0.25, 0.3)

define conditional(prior : Real[Fin 8], contexts : Int[Fin 8, Fin 3], cues : Real[Fin 2, Fin 2], means : Real[Fin 8, Fin 2], scales : Real[Fin 8, Fin 2], k : Int) : Real !{} =
    let run <- history_run(prior, contexts, cues, means, scales, k)
    return exp(run[1])

define history_run(prior : Real[Fin 8], contexts : Int[Fin 8, Fin 3], cues : Real[Fin 2, Fin 2], means : Real[Fin 8, Fin 2], scales : Real[Fin 8, Fin 2], k : Int) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        weighted_history(prior, contexts, cues, means, scales, k, 0, 0, 1, 0.25, 0.3)

# The evidence for the cues and feedback, and the command on trial 3: the
# predicted mean of the active context pooled over histories by weight.
define filter_readout(part : Int) : Real !{} =
    let tr <- inputs()
    let prior <- history_prior()
    let contexts <- histories()
    let cues <- cue_laws()
    let means = for k : Fin 8, t : Fin 2. tr[k, t, 4]
    let scales = for k : Fin 8, t : Fin 2. sqrt(tr[k, t, 5])
    let run <- marginal(prior, contexts, cues, means, scales)
    let weights <- traverse(for k : Fin 8. k, k -> conditional(prior, contexts, cues, means, scales, k))
    let commands = for k : Fin 8. tr[k, 2, 4]
    return select(part == 0, exp(run[1]), sum(weights * commands) / sum(weights))

test "the filter over histories against Gaussian conditioning on each history" [numbers=float64] =
    expect filter_readout(0) == 1.0966734095205161343 within 1e-12
    expect filter_readout(1) == 0.16178979554960550840 within 1e-12
```

Heald et al. also derive a more restricted solution for the channel phase, starting from the states and beliefs after the evoking trials. Hold $\Pi$, $a$, and $d$ fixed, omit informative cues and feedback, and start with state means $m_0$ that are independent of the initial context. A matrix read then applies $q_{n+1}=\Pi^\mathsf T q_n$, the motor update with unit input applies $m_{n+1}=a\odot m_n+d$, and a dot product gives the command $u_n=q_n\cdot m_n$. This reproduces SI Eqs. S53–S55.

For instance, take the published coefficients $\Pi_{11}=.99$, $\Pi_{22}=.90$, $a_j=.95$, and $d=(.0075,-.0075)$ with the illustrative starting values $m_0=(1,-1)$ and $q_{0,1}=1/2$ or $1$. The first channel commands for the two starting beliefs are $.086175$ and $.93835$, and as $n$ grows both commands tend to $27/220$. These values are worked on paper and are not among the package's tests. The equality with the channel solution of Heald et al. is exact, but that solution itself approximates the full learner, which can continue to update its parameter statistics in the absence of feedback ([Heald et al., 2021, SI §§2.7 and 5.2.2, Eqs. S53–S55](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#heald-et-al-2021)).

```qvr
# The channel phase: a matrix read applies q_{n+1} = Pi^T q_n, the motor
# update with unit input applies m_{n+1} = a m_n + d, and the command is
# u_n = q_n . m_n. Pi_11 = .99, Pi_22 = .90, a = .95, d = (.0075, -.0075),
# and m_0 = (1, -1).
define channel_step(transposed : Real[Fin 2, Fin 2], state : Real[Fin 4]) : Real[Fin 4] !{} =
    let q <- A.read[2, 2](transposed, [state[0], state[1]])
    let m <- Mo.update[2]([state[2], state[3]], [0.95, 0.95], [0.0075, -0.0075], 1.0)
    return [q[0], q[1], m[0], m[1]]

define channel(start : Real, n : Int) : Real !{} =
    let pi : Real[Fin 2, Fin 2] = [[0.99, 0.01], [0.1, 0.9]]
    let transposed = for j : Fin 2, i : Fin 2. pi[i, j]
    let first = [start, 1.0 - start, 1.0, -1.0]
    let states <- scan(for k : Fin 1000. k, first, state -> k -> channel_step(transposed, state))
    let s = states[n - 1]
    A.dot[2]([s[0], s[1]], [s[2], s[3]])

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

define cued(transposed : Real[Fin 2, Fin 2], beliefs : Real[Fin 2], cues : Real[Fin 2, Fin 2], cue : Int) : Real[Fin 2] !{} =
    let ahead <- A.read[2, 2](transposed, beliefs)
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
    let before <- A.dot[2]([0.5, 0.5], means)
    let predicted <- cued(transposed, [0.5, 0.5], cues, 0)
    let m <- Mo.update[2](means, retention, drift, 1.0)
    let v = retention * retention * [0.04, 0.04] + 0.0004
    let scales = sqrt(v + r)
    let weights <- traverse(for j : Fin 2. j, j -> responsibility(predicted, m, scales, j, y))
    let gamma = weights / sum(weights)
    let gain = v / (v + r)
    let learned = m + gamma * gain * (y - m)
    let next <- Mo.update[2](learned, retention, drift, 1.0)
    let ahead <- cued(transposed, gamma, cues, next_cue)
    let after <- A.dot[2](ahead, next)
    return after - before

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

define same_goal(cue : Instance, trace : Instance) : Real !{} =
    return select(cue.item == trace.item && cue.goal == trace.goal, 1.0, 0.0)

define same_item(cue : Instance, trace : Instance) : Real !{} =
    return select(cue.item == trace.item, 1.0, 0.0)

define tally(total : Real, weight : Real, trace : Instance) : Real !{} =
    return total + weight

define eligible(cue : Instance) : Real !{} =
    let traces <- store()
    A.pool[Instance, Instance, Real](0.0, tally, same_goal, cue, traces)

define encountered(cue : Instance) : Real !{} =
    let traces <- store()
    A.pool[Instance, Instance, Real](0.0, tally, same_item, cue, traces)

# Weibull finishing times of common shape 2 from a common origin: scale 1.2
# for the algorithm and 1.5 for each instance.
distribution Clock(scale : Real, shape : Real) [scale=positive, shape=positive] : Real
    define log_density(t : Real) : Real !{} =
        return weight_value(log_prob(Weibull(scale=scale, concentration=shape), t))
    define log_cdf(t : Real) : Real !{} =
        return log(1.0 - exp(-exp(shape * log(t / scale))))
    define log_ccdf(t : Real) : Real !{} =
        return -exp(shape * log(t / scale))

# The survival of the minimum: the algorithm and n instances all running.
define survival(n : Real, t : Real) : Real !{} =
    let algorithm <- Clock.log_ccdf(1.2, 2.0, t)
    let instance <- Clock.log_ccdf(1.5, 2.0, t)
    return exp(algorithm + n * instance)

define edges() : Real[Fin 5] !{} =
    return [0.0, 0.3, 0.6, 1.0, 2.0]

# The law of the binned minimum, with the survivor mass past the deadline as
# its last entry, and the rates a^-k of the two classes.
define bins(n : Real) : Real[Fin 5] !{} =
    let e <- edges()
    let s <- traverse(e, t -> survival(n, t))
    return for b : Fin 5. select(b == 4, s[4], s[min(b, 3)] - s[min(b + 1, 4)])

define rates(n : Real) : Real[Fin 2] !{} =
    return [exp(-2.0 * log(1.2)), n * exp(-2.0 * log(1.5))]

# The restricted readout: the winner by choice proportional to rate, and the
# bin of the minimum.
program respond(rates : Real[Fin 2], bins : Real[Fin 5], winner : Int, bin : Int) : Trial -> Trial
    observe winner <- Categorical(probs=rates)
    observe bin <- Categorical(probs=bins)
    return bin

define weighed(rates : Real[Fin 2], bins : Real[Fin 5], winner : Int, bin : Int) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        respond(rates, bins, winner, bin)

define joint(cue : Instance, winner : Int, bin : Int) : Real !{} =
    let n <- eligible(cue)
    let r <- rates(n)
    let b <- bins(n)
    let run <- weighed(r, b, winner, bin)
    return exp(run[1])

# The race itself: the winner's finishing density times the survival of
# every other clock, integrated over the bin.
define finishing(n : Real, winner : Int, t : Real) : Real !{} =
    let fa <- Clock.log_density(1.2, 2.0, t)
    let fm <- Clock.log_density(1.5, 2.0, t)
    let sa <- Clock.log_ccdf(1.2, 2.0, t)
    let sm <- Clock.log_ccdf(1.5, 2.0, t)
    return select(winner == 0, exp(fa + n * sm), n * exp(fm + (n - 1.0) * sm + sa))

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
    let fm <- Clock.log_density(1.5, 2.0, t)
    let sm <- Clock.log_ccdf(1.5, 2.0, t)
    return n * exp(fm + (n - 1.0) * sm)

define unfinished(cue : Instance) : Real !{} =
    let n <- eligible(cue)
    let b <- bins(n)
    return b[4]

define probe() : Instance !{} =
    return {item = "dog", goal = "lexical"}

# The probed item and goal: the dog under the lexical goal.
define probe_counts() : Real[Fin 2] !{} =
    let cue <- probe()
    let n <- eligible(cue)
    let m <- encountered(cue)
    return [n, m]

define probe_count(part : Int) : Real !{} =
    let counts <- probe_counts()
    return counts[part]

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
    expect probe_count(0) == 3.0 exactly
    expect probe_count(1) == 5.0 exactly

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
