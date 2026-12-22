---
title: "Synaptic cascades and systems consolidation"
description: "Checked reductions of the synaptic cascade of Fusi, Drew and Abbott (2005) and of the simplified consolidation model of McClelland, McNaughton and O'Reilly (1995)."
---

## Fusi et al. 2005

In the synaptic cascade of Fusi et al., a state $(\sigma,i)$ contains the expressed sign of a synapse and its metaplastic depth. On a positive attempt, a weak synapse at depth $i$ switches to the most plastic level of the strong sign with probability $q_i$, and a strong synapse at depth $i$ moves one level deeper with probability $p_i^+$ where a deeper level exists. Allocate the remaining probability to no change. Negative attempts implement the complementary transitions with the parameters that Fusi et al. give.

Two states with the same sign can have different switch probabilities, and so strength alone fails to preserve the joint kernel of the response and the next state. Explicit weighted branches on the full depth state give the same trajectory conditional on a finite schedule of attempts. For several conditionally independent synapses, the product kernel gives the joint occupancy, and the projection onto efficacy yields the corresponding cohort readout.

For independent Poisson attempt times of rate $r$, with the mixture of attempt signs represented by the transition matrix $P$, the row vector of state probabilities evolves with generator $r(P-I)$. A computation over a finite number of attempts approximates the marginal at a fixed time by the Poisson mixture up to a cutoff $K$, with omitted mass $\Pr[N_r(t)>K]$. Exact integration over attempt times and the map from neural state to behavior remain separate questions ([Fusi et al., 2005, Fig. 2 and Experimental Procedures](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#fusi-et-al-2005)).

```qvr
import std.strings as S
import memory_mechanisms.chance as Ch

object Trial : FinSet 1

# Cascades of four levels. A synapse's state is its level in the weak
# cascade (0 to 3) or in the strong cascade (4 to 7).
signature Cascade
    define rates() : Real[Fin 2] !{}
    define switching() : Real[Fin 4] !{}
    define deepening(potentiate : Bool) : Real[Fin 4] !{}

# q_i = x^(i - 1), q_n = x^(n - 1) / (1 - x), and
# p_i = (f_other / f_own) x^i / (1 - x), with no deepening from the last level.
define powers(x : Real) : Real[Fin 4] !{} =
    return cumprod([1.0, x, x, x])

define switched(x : Real) : Real[Fin 4] !{} =
    let w <- powers(x)
    return for i : Fin 4. select(i == 3, w[i] / (1.0 - x), w[i])

define deeper(x : Real, ratio : Real) : Real[Fin 4] !{} =
    let w <- powers(x)
    return for i : Fin 4. select(i == 3, 0.0, ratio * x * w[i] / (1.0 - x))

module Uncompensated : Cascade
    export define rates() : Real[Fin 2] !{} =
        return [0.5, 0.5]
    export define switching() : Real[Fin 4] !{} =
        switched(0.5)
    export define deepening(potentiate : Bool) : Real[Fin 4] !{} =
        deeper(0.5, 1.0)

# The compensated cascade uses x = 1/3, a value chosen here: Fusi et al.
# use x = 1/2, at which f+ = .6 would give a deepening probability of 1.5 at
# the first level of the weak cascade.
module Compensated : Cascade
    export define rates() : Real[Fin 2] !{} =
        return [0.6, 0.4]
    export define switching() : Real[Fin 4] !{} =
        switched(1.0 / 3.0)
    export define deepening(potentiate : Bool) : Real[Fin 4] !{} =
        deeper(1.0 / 3.0, select(potentiate, 0.4 / 0.6, 0.6 / 0.4))

# The kernel of one attempt, column `from` holding the law of the next
# state. A synapse of the other sign switches to level 0 of the attempted
# sign with probability q at its level; a synapse of the attempted sign
# moves one level deeper with probability p at its level, which is zero at
# the last level.
define kernel(module C : Cascade, potentiate : Bool) : Real[Fin 8, Fin 8] !{} =
    let q <- C.switching()
    let p <- C.deepening(potentiate)
    let switches = for from : Fin 8. (from >= 4) != potentiate
    let level = for from : Fin 8. select(from >= 4, from - 4, from)
    let chance = for from : Fin 8. select(switches[from], q[level[from]], p[level[from]])
    let landing = for from : Fin 8. select(switches[from], select(potentiate, 4, 0), from + 1)
    return for to : Fin 8, from : Fin 8. select(to == landing[from], chance[from], 0.0) + select(to == from, 1.0 - chance[from], 0.0)

# Each weak level holds f- / 4 and each strong level f+ / 4 at equilibrium.
define equilibrium(module C : Cascade) : Real[Fin 8] !{} =
    let f <- C.rates()
    return for s : Fin 8. select(s >= 4, f[0], f[1]) / 4.0

define mixed(module C : Cascade) : Real[Fin 8, Fin 8] !{} =
    let f <- C.rates()
    let up <- kernel(C, true)
    let down <- kernel(C, false)
    return f[0] * up + f[1] * down

# The cascade as a weighted relation over its eight states, read by a word
# of attempts: p potentiates and m depresses. The initial weights are the
# law of the starting state, and the final weights a readout of the last.
object Attempt : {p, m}

relation cascade [algebra=markov]
    input Attempt
    state at[k : 0..8]
    for k in 0..8
        initial at[k] [weight=start[k]]
        final at[k] [weight=readout[k]]
    for a in Attempt, j in 0..8, k in 0..8
        arc at[k] -> at[j] [labels=(a), weight=move[a, j, k]]

define cascade_weights(module C : Cascade, readout : Real[Fin 8]) : cascade.Weights !{} =
    let up <- kernel(C, true)
    let down <- kernel(C, false)
    let start <- equilibrium(C)
    return {start = start, readout = readout, move = [up, down]}

# Storage of the tracked memory by potentiation, then the attempts
# -, +, -, -, + from equilibrium: the occupancy of state s is the weight of
# the word with the readout of s.
define occupied(module C : Cascade, s : Int) : Real !{} =
    let lim <- S.limits()
    let w <- cascade_weights(C, for k : Fin 8. select(k == s, 1.0, 0.0))
    cascade.weight(cascade.tape0("pmpmmp"), w, lim)

# Poisson attempts of mean count 3 after storage, as the mixture over at most
# 30 attempts; the omitted tail has mass below 5e-21.
define clocked(module C : Cascade) : Real[Fin 8] !{} =
    let up <- kernel(C, true)
    let p <- mixed(C)
    let start <- equilibrium(C)
    let stored = matmul(up, start)
    let later <- scan(for k : Fin 30. k, stored, f -> k -> matmul(p, f))
    let counts = for k : Fin 31. real(k)
    let poisson = exp(counts * log(3.0) - 3.0 - lgamma(counts + 1.0))
    let paths = for k : Fin 31, s : Fin 8. select(k == 0, stored[s], later[max(k - 1, 0), s])
    return matmul(poisson, paths)

define strong(f : Real[Fin 8]) : Real !{} =
    return sum(for s : Fin 8. select(s >= 4, f[s], 0.0))

define balanced(module C : Cascade, s : Int) : Real !{} =
    let p <- mixed(C)
    let e <- equilibrium(C)
    let next = matmul(p, e)
    return next[s] - e[s]

property "the weighted branches keep the equilibrium of each cascade" [numbers=float64] forall (s : Int in [0, 1, 2, 3, 4, 5, 6, 7]) =
    expect balanced(Uncompensated, s) == 0.0 within 1e-12
    expect balanced(Compensated, s) == 0.0 within 1e-12

define occupancies(module C : Cascade) : Real[Fin 8] !{} =
    traverse(for s : Fin 8. s, s -> occupied(C, s))

test "storage and a schedule of attempts against the occupancy jumps of Eqs. 7 to 12" [numbers=float64] =
    expect occupancies(Uncompensated) == [0.0, 0.294921875, 0.039459228515625, 0.092376708984375, 0.4033203125, 0.005859375, 0.062713623046875, 0.101348876953125] within 1e-12
    expect occupancies(Compensated) == [0.0, 0.22869354265101866, 0.07750850988162374, 0.10466566961337194, 0.28537988577283274, 0.04292028654168572, 0.12062465803144448, 0.14020744750802275] within 1e-12

# The strong occupancy and the occupancy of the first weak level.
define clocked_summary(module C : Cascade) : Real[Fin 2] !{} =
    let f <- clocked(C)
    let s <- strong(f)
    return [s, f[0]]

# The occupancy at time 1 under Poisson attempts of rate 3 is the matrix
# exponential of the generator 3 (P - I) applied to the stored state.
define generated(module C : Cascade) : Real[Fin 8] !{} =
    let up <- kernel(C, true)
    let p <- mixed(C)
    let start <- equilibrium(C)
    let identity = for i : Fin 8, j : Fin 8. select(i == j, 1.0, 0.0)
    return matmul(expm(3.0 * (p - identity)), matmul(up, start))

define clocked_at(module C : Cascade, s : Int) : Real !{} =
    let f <- clocked(C)
    return f[s]

define generated_at(module C : Cascade, s : Int) : Real !{} =
    let f <- generated(C)
    return f[s]

property "the truncated Poisson mixture is the matrix exponential of the generator" [numbers=float64] forall (s : Int in [0, 1, 2, 3, 4, 5, 6, 7]) =
    expect clocked_at(Uncompensated, s) == generated_at(Uncompensated, s) within 1e-12
    expect clocked_at(Compensated, s) == generated_at(Compensated, s) within 1e-12

test "Poisson attempts against the matrix exponential of the generator" [numbers=float64] =
    expect clocked_summary(Uncompensated) == [0.57931835157691677682, 0.13433530280952415935] within 1e-12
    expect clocked_summary(Compensated) == [0.6447009223952909767, 0.10149924858504427574] within 1e-12
```

## McClelland et al. 1995

A separate fit by McClelland et al. uses scalar hippocampal and cortical strengths $H$ and $S$ with initial values in $[0,1]$, hippocampal and cortical decay rates $D_h$ and $D_c$, and a consolidation gain $C$ equal to the learning rate times the reinstatement rate. The discrete update printed in their Eqs. 3–5 is

$$
H'=(1-D_h)H,\qquad
S'=(1-D_c-CH)S+CH .
$$

One step of this update has the affine form of `update` in [`memory_mechanisms.motor`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms/motor.qvr.md), applied to the vector $(H,S)$ with retention $(1-D_h,1-D_c-CH)$, sensitivity $(0,C)$, and scalar input $H$. Since the cortical retention depends on the current $H$, the retention vector must be recomputed before each step, and so `adapt`, which holds retention fixed over a schedule, does not express the trajectory. Set $H=0$ after the lesion, preserving $S$.

For a single evaluation, given replay up to the selected lesion time and a fixed test delay, hippocampal retrieval succeeds with probability $R_h H$, cortical retrieval on the fallback branch succeeds with probability $R_c S$, and a guess after both fail is correct with probability $b_p$. The finite readout shared by these branches is $R_hH+(1-R_hH)[R_cS+(1-R_cS)b_p]$, which is Eqs. 6–9. Matching the state and administering the lesion at the same step preserves the state trajectory and the conditional response probability.

```qvr
object Route : FinSet 3

# Table 1: D_h, C, D_c, S_h(0) and S_c(0).
signature Fit
    define parameters() : Real[Fin 5] !{}

module Winocur : Fit
    export define parameters() : Real[Fin 5] !{} =
        return [0.25, 0.4, 0.075, 0.9, 0.1]

module KimFanselow : Fit
    export define parameters() : Real[Fin 5] !{} =
        return [0.05, 0.04, 0.011, 0.8, 0.03]

# One day of Eqs. 3 and 5: H' = (1 - D_h) H and S' = (1 - D_c - C H) S + C H.
# A lesioned hippocampus holds no strength.
define day(w : Real[Fin 5], state : Real[Fin 2], intact : Bool) : Real[Fin 2] !{} =
    let h = select(intact, state[0], 0.0)
    return [(1.0 - w[0]) * h, (1.0 - w[2] - w[1] * h) * state[1] + w[1] * h]

# Lesion on day `lesion` (or a sham operation), test ten days later.
define tested(module F : Fit, lesion : Int, sham : Bool) : Real[Fin 2] !{} =
    let w <- F.parameters()
    let start = [w[3], w[4]]
    fold(for t : Fin 20. t, start, state -> t -> elapse(w, state, t, lesion, sham))

define elapse(w : Real[Fin 5], state : Real[Fin 2], t : Int, lesion : Int, sham : Bool) : Real[Fin 2] !{} =
    let next <- day(w, state, sham || t < lesion)
    if t < lesion + 10 then
        return next
    else
        return state

# Eqs. 6 to 9 with R_h = R_c = 1: the hippocampal trace answers, or else the
# cortical trace, or else a guess that is correct with probability b_p.
program respond(h : Real, s : Real, guess : Real, correct : Bool) : Trial -> Trial
    let routes = [h, (1.0 - h) * s, (1.0 - h) * (1.0 - s)]
    marginalize route : Route <- Categorical(probs=routes)
        let chances = [1.0, 1.0, guess]
        let chance = chances[route]
        observe correct <- Bernoulli(probs=chance)
    return correct

define answered(h : Real, s : Real) : Bool * Real !{} =
    handle score with Ch.weigh[Bool](0.0) in
        respond(h, s, 0.5, true)

define cortex(module F : Fit, lesion : Int, sham : Bool) : Real !{} =
    let state <- tested(F, lesion, sham)
    return state[1]

define correct(module F : Fit, lesion : Int, sham : Bool) : Real !{} =
    let state <- tested(F, lesion, sham)
    let run <- answered(state[0], state[1])
    return exp(run[1])

define days() : Int[Fin 4] !{} =
    return [0, 2, 5, 10]

define winocur_cortex() : Real[Fin 2, Fin 4] !{} =
    let t : Real[Fin 2, Fin 4] = [[0.04585823414247369, 0.24892193429290788, 0.27973531362324533, 0.23054996497119953], [0.5027449688858935, 0.44746650741590066, 0.36801613779327735, 0.25730947326126685]]
    return t

define winocur_correct() : Real[Fin 2, Fin 4] !{} =
    let t : Real[Fin 2, Fin 4] = [[0.5229291170712368, 0.6244609671464539, 0.6398676568116226, 0.6152749824855998], [0.7639734647719983, 0.7316092641452346, 0.6878085401623806, 0.6297145897100306]]
    return t

define kim_cortex() : Real[Fin 2, Fin 4] !{} =
    let t : Real[Fin 2, Fin 4] = [[0.02685864943184541, 0.07931950604684439, 0.14144324898203398, 0.2130584553411168], [0.23797747822178333, 0.2608621363120584, 0.28793597539769805, 0.31826884715956244]]
    return t

define kim_correct() : Real[Fin 2, Fin 4] !{} =
    let t : Real[Fin 2, Fin 4] = [[0.5134293247159227, 0.5396597530234222, 0.570721624491017, 0.6065292276705584], [0.8014891520389719, 0.7901913084829053, 0.7759251948630511, 0.7568908320440385]]
    return t

define cortex_on(module F : Fit, k : Int, sham : Bool) : Real !{} =
    let lesions <- days()
    cortex(F, lesions[k], sham)

define correct_on(module F : Fit, k : Int, sham : Bool) : Real !{} =
    let lesions <- days()
    correct(F, lesions[k], sham)

define winocur_value(table : Int, row : Int, k : Int) : Real !{} =
    let cortical <- winocur_cortex()
    let answers <- winocur_correct()
    return select(table == 0, cortical[row, k], answers[row, k])

define kim_value(table : Int, row : Int, k : Int) : Real !{} =
    let cortical <- kim_cortex()
    let answers <- kim_correct()
    return select(table == 0, cortical[row, k], answers[row, k])

property "Winocur 1990 against the closed form for the cortical strength" [numbers=float64] forall (k : Int in [0, 1, 2, 3]) =
    expect cortex_on(Winocur, k, false) == winocur_value(0, 0, k) within 1e-12
    expect cortex_on(Winocur, k, true) == winocur_value(0, 1, k) within 1e-12
    expect correct_on(Winocur, k, false) == winocur_value(1, 0, k) within 1e-12
    expect correct_on(Winocur, k, true) == winocur_value(1, 1, k) within 1e-12

property "Kim and Fanselow 1992 against the closed form for the cortical strength" [numbers=float64] forall (k : Int in [0, 1, 2, 3]) =
    expect cortex_on(KimFanselow, k, false) == kim_value(0, 0, k) within 1e-12
    expect cortex_on(KimFanselow, k, true) == kim_value(0, 1, k) within 1e-12
    expect correct_on(KimFanselow, k, false) == kim_value(1, 0, k) within 1e-12
    expect correct_on(KimFanselow, k, true) == kim_value(1, 1, k) within 1e-12
```

This translation concerns the recurrence for expected cortical strength that McClelland et al. print for the simplified model. A stochastic trajectory of individually replayed episodes, the backpropagation simulations, and an account of the detail that remains after hippocampal damage each make additional commitments ([McClelland et al., 1995, Fig. 14 and Eqs. 3–9](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#mcclelland-et-al-1995)).
