---
title: "Buffers, searches and positional codes in recall"
description: "Checked reductions of the recall models of Atkinson and Shiffrin (1968) and of the single-trial Start-End Model of Henson (1998)."
---

## Atkinson and Shiffrin 1968

The serial-display experiment with a single probe in Atkinson and Shiffrin (1968) uses eligible tokens indexed by card position, even when colors repeat. The buffer starts empty, admits every token, and once full uses the rank-weighted eviction of Experiment 4. The chapter fits three models to it.

Model I gives each resident $\theta/j$ per interval when $j$ tokens are resident, and at the probe it uses the strength $u=I\tau^{d-1}$ for accumulated information $I$ and list length $d$. If the queried card is absent from the buffer, recovery succeeds with probability $1-e^{-u}$, and a failure is followed by a guess among four colors. The most confident rating has marginal probability $1-e^{-c_1u}$ for a card outside the buffer and one for a card inside it. A joint law of confidence and accuracy would require a coupling of the two outcomes, which the chapter does not give.

Model II instead allows one copy to be stored for each item, with hazard $\theta/j$ while the item is resident. Given $m>0$ copies including the target, $R$ independent uniform searches with replacement find the target with probability $1-(1-1/m)^R$. Here $R$ is a nonnegative integer, and so the reported fit of $R=3.15$ needs a further convention for counting or interpolation.

Model III uses the same copies and may disrupt the target after each unsuccessful sample, with probability $R'$. If a target exists, sampling with replacement until the target is first encountered recovers it intact with probability $1/[1+(m-1)R']$, which is the sum of the geometric series over the samples that the target survives.

All three give a law for the single probe under their stated assumptions. The fitted position curves of the three nearly coincide, which leaves interference and search as competing explanations ([Atkinson and Shiffrin, 1968, §V.A, pp. 165–174, Figs. 25–26](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#atkinson-and-shiffrin-1968)).

The free-recall variants use uniform eviction once the buffer is full, replace the buffer's contents through the specified distractor schedule before the test, and preserve each item's exposure time in the buffer. Let $u_i$ be the LTS strength of item $i$, which accrues by constant transfer per second in Models I and III and by transfer divided by occupancy in Models II and IV. A search draws item $i$ from the current list with probability $w_i=u_i/\sum_k u_k$, and $r_i=1-e^{-u_i}$ is its probability of recovery.

For $R$ independent searches, Models I and II include item $i$ in recall with probability $1-(1-w_i r_i)^R$. Models III and IV instead draw a persistent mark of recoverability once for each item, with probability $r_i$, and the probability of inclusion becomes $r_i[1-(1-w_i)^R]$. These two finite constructions preserve the joint law of the recalled set and the ordered sequence of latent attempts. Emitting only first successes gives one particular order rule, with duplicates suppressed.

Atkinson and Shiffrin compare serial-position marginals with direct recall from the buffer removed or with the recency positions excluded. The chapter leaves open a complete output policy for immediate recall, intrusions from prior lists, and physical response times ([Atkinson and Shiffrin, 1968, §V.B, pp. 175–182 and Table I](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#atkinson-and-shiffrin-1968)).

```qvr
import std.math as M
import std.quadrature as Q
import memory_mechanisms.chance as Ch

object Trial : FinSet 1

# The state of the buffer during a list of at most eight items: row i < 8
# counts the intervals item i spent in the buffer with j + 1 residents, and
# row 8 lists the residents, oldest first, with -1 for an empty place.
define empty_buffer() : Real[Fin 9, Fin 5] !{} =
    return for i : Fin 9, j : Fin 5. select(i == 8, -1.0, 0.0)

define occupancy(state : Real[Fin 9, Fin 5]) : Int !{} =
    return sum(for q : Fin 5. select(state[8, q] >= 0.0, 1, 0))

# Eviction weights over the five places, oldest first, for n residents:
# Experiment 4's law delta (1 - delta)^(i - 1) / [1 - (1 - delta)^r] or a
# uniform choice.
define eviction(ranked : Bool, delta : Real, r : Int, n : Int) : Real[Fin 5] !{} =
    let z = select(ranked, 1.0 - exp(real(r) * log(1.0 - delta)), 1.0)
    return for q : Fin 5. select(q < n, select(ranked, delta * exp(real(q) * log(1.0 - delta)) / z, 1.0 / real(max(n, 1))), 0.0)

# Remove the resident in place p and close the gap.
define remove(state : Real[Fin 9, Fin 5], p : Int) : Real[Fin 9, Fin 5] !{} =
    return for i : Fin 9, q : Fin 5. select(i == 8, select(q < p, state[8, q], select(q < 4, state[8, min(q + 1, 4)], -1.0)), state[i, q])

# One interval: every resident gains one interval at the current occupancy.
define interval(state : Real[Fin 9, Fin 5]) : Real[Fin 9, Fin 5] !{} =
    let n <- occupancy(state)
    let present = for i : Fin 9. sum(for q : Fin 5. select(state[8, q] == real(i), 1.0, 0.0))
    return for i : Fin 9, j : Fin 5. state[i, j] + select(i < 8 && j == n - 1, present[i], 0.0)

# The buffer is drawn in the Chance effect, whose handler resumes once per
# outcome: each eviction's law depends on the residents that earlier draws
# left, so the draws cannot be summed as independent latents of a program.
# Event k < d presents item k; a later event is a distractor slot, which
# evicts a resident without an arrival.
define event(state : Real[Fin 9, Fin 5], k : Int, d : Int, r : Int, ranked : Bool, delta : Real) : Real[Fin 9, Fin 5] !{Ch.chance} =
    let n <- occupancy(state)
    let law <- eviction(ranked, delta, r, n)
    if k < d then
        if n < r then
            let admitted = for i : Fin 9, q : Fin 5. select(i == 8 && q == n, real(k), state[i, q])
            interval(admitted)
        else
            let place <- Ch.choose[5](law)
            let reduced <- remove(state, place)
            let admitted = for i : Fin 9, q : Fin 5. select(i == 8 && q == n - 1, real(k), reduced[i, q])
            interval(admitted)
    else
        if n == 0 then
            return state
        else
            let place <- Ch.choose[5](law)
            let reduced <- remove(state, place)
            interval(reduced)

define advance(state : Real[Fin 9, Fin 5], k : Int, d : Int, r : Int, ranked : Bool, delta : Real, distractors : Int) : Real[Fin 9, Fin 5] !{Ch.chance} =
    if k < d + distractors then
        event(state, k, d, r, ranked, delta)
    else
        return state

define history(d : Int, r : Int, ranked : Bool, delta : Real, distractors : Int) : Real[Fin 9, Fin 5] !{Ch.chance} =
    let start <- empty_buffer()
    let events = for k : Fin 13. k
    fold(events, start, state -> k -> advance(state, k, d, r, ranked, delta, distractors))

# One for each of the eight items that is resident, zero otherwise.
define residents(state : Real[Fin 9, Fin 5]) : Real[Fin 8] !{} =
    return for i : Fin 8. sum(for q : Fin 5. select(state[8, q] == real(i), 1.0, 0.0))

# A readout of the probability of a correct report of every item, given the
# history of the buffer; positions past the list read zero.
signature Readout
    define correct(state : Real[Fin 9, Fin 5], d : Int, seconds : Real) : Real[Fin 8] !{}

# The serial-position curve: one enumeration of the buffer's histories
# yields the expectation of every item's readout.
define curve(module M : Readout, d : Int, seconds : Real, r : Int, ranked : Bool, delta : Real, distractors : Int) : Real[Fin 8] !{} =
    handle Ch.chance with Ch.expectations[8] in
        recalled(M, d, seconds, r, ranked, delta, distractors)

define recalled(module M : Readout, d : Int, seconds : Real, r : Int, ranked : Bool, delta : Real, distractors : Int) : Real[Fin 8] !{Ch.chance} =
    let state <- history(d, r, ranked, delta, distractors)
    M.correct(state, d, seconds)

# The largest distance between a curve and the independent values.
define deviation(module M : Readout, d : Int, seconds : Real, r : Int, ranked : Bool, delta : Real, distractors : Int, row : Int) : Real !{} =
    let law <- curve(M, d, seconds, r, ranked, delta, distractors)
    let expected <- enumerated()
    return max(abs(law - expected[row]))

# The curves that enumeration of every buffer history gives in
# human-memory-notes/derivations/as_recall.py: Experiment 8 under Models I,
# I's most confident rating, II and III, then free recall of five items with
# a buffer of three places and three distractor slots, at one second per
# item under Models I, II and IV and two seconds under Model III.
define enumerated() : Real[Fin 8, Fin 8] !{} =
    let t : Real[Fin 8, Fin 8] = [[0.87129167799498353, 0.79245209954715978, 0.77347966295341908, 0.79690688291060774, 0.837409294696559, 0.90493729831467529, 0.95921965469271742, 0.99999999999999956], [0.71027062049652145, 0.62046643150693226, 0.62553843805171638, 0.68636470589213039, 0.76161367272036007, 0.86423234474586574, 0.94320315439094993, 0.99999999999999956], [0.79586187152461696, 0.77564771283692679, 0.81306834158514341, 0.8605694610973994, 0.90189822975512279, 0.95943054530070881, 1.0000000000000002, 0.0], [0.79012140137204434, 0.77856757932398679, 0.81463384561429786, 0.85950675971172108, 0.89915835461768312, 0.95772980459198398, 1.0, 0.0], [0.7629041977937403, 0.60042216568701845, 0.41491055356367734, 0.37981178826018486, 0.30708968451627527, 0.0, 0.0, 0.0], [0.65129313758917051, 0.34306356011311312, 0.20491237760481282, 0.20652896874826415, 0.20535829919685109, 0.0, 0.0, 0.0], [0.30078469046556278, 0.24218487668097807, 0.17678256953555602, 0.16402319720228339, 0.14316685196471288, 0.0, 0.0, 0.0], [0.09477242148212453, 0.057660313433681568, 0.037729029563674216, 0.037787306436321222, 0.037924528882557644, 0.0, 0.0, 0.0]]
    return t

# Experiment 8, Model I: theta / j of information per interval with j
# residents, reduced by the proportion tau for each other item of the list;
# an absent card is recovered with probability 1 - exp(-I tau^(d - 1)) and
# otherwise guessed among four colours. r = 5, delta = .38, theta = 2,
# tau = .85.
module Interference : Readout
    export define correct(state : Real[Fin 9, Fin 5], d : Int, seconds : Real) : Real[Fin 8] !{} =
        let held <- residents(state)
        let information = for i : Fin 8. 2.0 * sum(for j : Fin 5. state[i, j] / real(j + 1))
        let recovered = 1.0 - exp(-information * exp(real(d - 1) * log(0.85)))
        return for i : Fin 8. select(i < d, held[i] + (1.0 - held[i]) * (recovered[i] + (1.0 - recovered[i]) / 4.0), 0.0)

# The most confident rating under Model I: every card in the buffer, and an
# absent card with probability 1 - exp(-c1 I tau^(d - 1)), c1 = .66.
module MostConfident : Readout
    export define correct(state : Real[Fin 9, Fin 5], d : Int, seconds : Real) : Real[Fin 8] !{} =
        let held <- residents(state)
        let information = for i : Fin 8. 2.0 * sum(for j : Fin 5. state[i, j] / real(j + 1))
        let rated = 1.0 - exp(-0.66 * information * exp(real(d - 1) * log(0.85)))
        return for i : Fin 8. select(i < d, held[i] + (1.0 - held[i]) * rated[i], 0.0)

# Models II and III: a single copy of an item reaches LTS with probability
# theta / j per interval while none exists.
define stored(state : Real[Fin 9, Fin 5], theta : Real, k : Int) : Real !{} =
    return 1.0 - exp(sum(for j : Fin 5. state[k, j] * log(1.0 - theta / real(j + 1))))

define add_copy(law : Real[Fin 9], q : Real) : Real[Fin 9] !{} =
    return for m : Fin 9. law[m] * (1.0 - q) + select(m > 0, law[max(m - 1, 0)] * q, 0.0)

# The law of the number of copies of the other items of the list.
define other_copies(state : Real[Fin 9, Fin 5], theta : Real, d : Int, item : Int) : Real[Fin 9] !{} =
    let copies <- traverse(for k : Fin 8. k, k -> stored(state, theta, k))
    let none = for m : Fin 9. select(m == 0, 1.0, 0.0)
    fold(for k : Fin 8. k, none, law -> k -> add_copy(law, select(k == item || k >= d, 0.0, copies[k])))

# Model II: R = 3 searches with replacement among the copies (the fit's
# R = 3.15 is not a count); r = 5, delta = .39, theta = .72.
define searched_copy(state : Real[Fin 9, Fin 5], d : Int, item : Int) : Real !{} =
    let own <- stored(state, 0.72, item)
    let law <- other_copies(state, 0.72, d, item)
    return own * sum(for m : Fin 9. law[m] * (1.0 - exp(3.0 * log(1.0 - 1.0 / real(m + 1)))))

module Search : Readout
    export define correct(state : Real[Fin 9, Fin 5], d : Int, seconds : Real) : Real[Fin 8] !{} =
        let held <- residents(state)
        let found <- traverse(for i : Fin 8. i, i -> searched_copy(state, d, i))
        return for i : Fin 8. select(i < d, held[i] + (1.0 - held[i]) * (found[i] + (1.0 - found[i]) / 4.0), 0.0)

# Model III: each unsuccessful sample disrupts the copy with probability
# R' = .25; r = 5, delta = .38, theta = .80.
define disrupted_copy(state : Real[Fin 9, Fin 5], d : Int, item : Int) : Real !{} =
    let own <- stored(state, 0.8, item)
    let law <- other_copies(state, 0.8, d, item)
    return own * sum(for m : Fin 9. law[m] / (1.0 + real(m) * 0.25))

module Disruption : Readout
    export define correct(state : Real[Fin 9, Fin 5], d : Int, seconds : Real) : Real[Fin 8] !{} =
        let held <- residents(state)
        let found <- traverse(for i : Fin 8. i, i -> disrupted_copy(state, d, i))
        return for i : Fin 8. select(i < d, held[i] + (1.0 - held[i]) * (found[i] + (1.0 - found[i]) / 4.0), 0.0)

test "the serial-position curves of Experiment 8 against enumeration of the whole buffer" [numbers=float64] =
    expect deviation(Interference, 8, 2.0, 5, true, 0.38, 0, 0) == 0.0 within 1e-12
    expect deviation(MostConfident, 8, 2.0, 5, true, 0.38, 0, 1) == 0.0 within 1e-12
    expect deviation(Search, 7, 2.0, 5, true, 0.39, 0, 2) == 0.0 within 1e-12
    expect deviation(Disruption, 7, 2.0, 5, true, 0.38, 0, 3) == 0.0 within 1e-12

# Free recall: LTS strength accrues per second in the buffer, at theta or at
# theta / j with j residents, and R = 34 searches each find item i with
# probability w_i = u_i / sum_k u_k; recovery has probability 1 - exp(-u_i).
signature Transfer
    define strength(state : Real[Fin 9, Fin 5], seconds : Real, item : Int) : Real !{}

module Constant : Transfer
    export define strength(state : Real[Fin 9, Fin 5], seconds : Real, item : Int) : Real !{} =
        return 0.04 * seconds * sum(for j : Fin 5. state[item, j])

module Divided : Transfer
    export define strength(state : Real[Fin 9, Fin 5], seconds : Real, item : Int) : Real !{} =
        return 0.04 * seconds * sum(for j : Fin 5. state[item, j] / real(j + 1))

signature Retrieval
    define include(weight : Real, recovery : Real, searches : Int) : Real !{}

# Recovery is attempted afresh at every hit.
module Independent : Retrieval
    export define include(weight : Real, recovery : Real, searches : Int) : Real !{} =
        return 1.0 - exp(real(searches) * log(1.0 - weight * recovery))

# Recoverability is fixed once for each item.
module Dependent : Retrieval
    export define include(weight : Real, recovery : Real, searches : Int) : Real !{} =
        return recovery * (1.0 - exp(real(searches) * log(1.0 - weight)))

module FreeRecall(T : Transfer, V : Retrieval) : Readout
    export define correct(state : Real[Fin 9, Fin 5], d : Int, seconds : Real) : Real[Fin 8] !{} =
        let u <- traverse(for k : Fin 8. k, k -> T.strength(state, seconds, k))
        let w = u / sum(u)
        traverse(for k : Fin 8. k, k -> V.include(w[k], 1.0 - exp(-u[k]), 34))

module ModelI = FreeRecall(Constant, Independent)
module ModelII = FreeRecall(Divided, Independent)
module ModelIII = FreeRecall(Constant, Dependent)
module ModelIV = FreeRecall(Divided, Dependent)

test "free recall of S-5-1 under Model I with three places against enumeration of the whole buffer" [numbers=float64] =
    expect deviation(ModelI, 5, 1.0, 3, false, 0.0, 3, 4) == 0.0 within 1e-12

test "free recall of S-5-1 under Model II with three places against enumeration of the whole buffer" [numbers=float64] =
    expect deviation(ModelII, 5, 1.0, 3, false, 0.0, 3, 5) == 0.0 within 1e-12

test "free recall of S-5-2 under Model III with three places against enumeration of the whole buffer" [numbers=float64] =
    expect deviation(ModelIII, 5, 2.0, 3, false, 0.0, 3, 6) == 0.0 within 1e-12

test "free recall of S-5-1 under Model IV with three places against enumeration of the whole buffer" [numbers=float64] =
    expect deviation(ModelIV, 5, 1.0, 3, false, 0.0, 3, 7) == 0.0 within 1e-12

# The search itself for three attempts, as a program: one latent over the
# items the three attempts sample, each attempt sampling by weight. The
# observation is whether the item is recalled: after h hits, with
# probability 1 - (1 - r)^h when recovery is drawn afresh at every hit, and
# r [h > 0] when recoverability is fixed once for the item.
object Attempts : FinSet 216

define strengths() : Real[Fin 6] !{} =
    return [0.2, 0.16, 0.12, 0.08, 0.08, 0.04]

program search(weights : Real[Fin 6], recovery : Real, dependent : Bool, item : Int, included : Bool) : Trial -> Trial
    let sampled = for s : Fin 216. weights[s / 36] * weights[(s / 6) % 6] * weights[s % 6]
    let hits = for s : Fin 216. select(s / 36 == item, 1.0, 0.0) + select((s / 6) % 6 == item, 1.0, 0.0) + select(s % 6 == item, 1.0, 0.0)
    let fresh = 1.0 - exp(hits * log(1.0 - recovery))
    let fixed = recovery * select(hits > 0.0, 1.0, 0.0)
    let recall = select(dependent, fixed, fresh)
    marginalize s : Attempts <- Categorical(probs=sampled)
        let chance = recall[s]
        observe included <- Bernoulli(probs=chance)
    return included

define searched(dependent : Bool, item : Int) : Bool * Real !{} =
    let u <- strengths()
    let weights = u / sum(u)
    handle score with Ch.weigh[Bool](0.0) in
        search(weights, 1.0 - exp(-u[item]), dependent, item, true)

define drawn_search(dependent : Bool, item : Int) : Real !{} =
    let run <- searched(dependent, item)
    return exp(run[1])

define closed_search(dependent : Bool, item : Int) : Real !{} =
    let u <- strengths()
    let w = u[item] / sum(u)
    let recovery = 1.0 - exp(-u[item])
    if dependent then
        Dependent.include(w, recovery, 3)
    else
        Independent.include(w, recovery, 3)

property "the inclusion probabilities are the laws of three sampled attempts" [numbers=float64] forall (dependent : Bool, item : Int in [0, 4]) =
    expect drawn_search(dependent, item) == closed_search(dependent, item) within 1e-12
```

## Henson 1998

The Start-End Model (SEM) of Henson (1998) gives each token two pairs of markers, one for the position of the item in its group and one for the position of the group in the list. With position $k$ and length $n$, a pair has the form $(S_0S^{k-1},E_0E^{n-k})$. The overlap of two pairs $a$ and $b$ is $\sqrt{a^\top b}\exp(-\lVert a-b\rVert_2)$.

The overlaps are multiplied over the marker pairs, and the matches of the tokens are reduced to a maximum for each type before the suppression multiplier $1-r_u$ of that type is applied. A fold over the traces that starts from a zero score for each type can implement that reduction with componentwise maxima. Addition in its place would let repeated tokens contribute extra support and would change the relative weight of the other types ([Henson, 1998, Eqs. 1–3 and B1–B4](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#henson-1998)).

For the single-trial variant with the phonological stage bypassed, let $m_u$ be the resulting suppressed mean score for type $u$. With independent Gaussian perturbations of common standard deviation $G_C>0$, write $f_u$ and $F_u$ for the density and the distribution function of that type's noisy score. With threshold $T_O$, the output $u$ has weight $\int_{T_O}^\infty f_u(x)\prod_{v\ne u}F_v(x)\,dx$, and an omission has weight $\prod_v F_v(T_O)$. At zero noise, the rule is the deterministic maximum against the threshold, with a matched rule for ties.

After an output, the suppression of the selected type is reset to one, the other suppression values decay by $\exp(-R_S)$, and the position advances by one. On an omission, the existing suppression values decay with the same clock. Given the paper's finite candidate vocabulary, grouping, and horizon, exact branch integrals at each history thus preserve the complete string of responses and omissions. This derivation takes the Gaussian integrals as given, and it requires no assumption that equates Gaussian competition with the Gumbel rule of `gumbel_probabilities` ([Henson, 1998, Eqs. B4–B6 and demonstrations 1–4](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#henson-1998)).

```qvr
# Demonstration 1: six ungrouped items, start markers S0 = 1 and S = .8, end
# markers E0 = F0 S0 = .6 and E = F S = .48, as [S0, S, E0, E].
define markers() : Real[Fin 4] !{} =
    return [1.0, 0.8, 0.6, 0.48]

# Eq. B1: the code of position i, counted from 1, in a group of n.
define code(m : Real[Fin 4], i : Int, n : Int) : Real[Fin 2] !{} =
    return [m[0] * exp(real(i - 1) * log(m[1])), m[2] * exp(real(n - i) * log(m[3]))]

# Eq. B3: the overlap of two positional codes.
define overlap(a : Real[Fin 2], b : Real[Fin 2]) : Real !{} =
    let d0 = a[0] - b[0]
    let d1 = a[1] - b[1]
    return sqrt(a[0] * b[0] + a[1] * b[1]) * exp(-sqrt(d0 * d0 + d1 * d1))

define cued(m : Real[Fin 4], p : Int, cue : Real[Fin 2]) : Real !{} =
    let token <- code(m, p + 1, 6)
    overlap(token, cue)

# The support of each item type for response j: a fold over the tokens that
# keeps, for each type, the strongest of its tokens (Eq. B4).
define support(m : Real[Fin 4], items : Int[Fin 6], j : Int) : Real[Fin 6] !{} =
    let cue <- code(m, j + 1, 6)
    let strengths <- traverse(for p : Fin 6. p, p -> cued(m, p, cue))
    return max(for u : Fin 6, p : Fin 6. select(items[p] == u, strengths[p], 0.0), axis=1)

# The probability that item u's noisy strength is the largest and lies in
# [a, b], by Gauss-Legendre on one panel.
define panel(means : Real[Fin 6], noise : Real, u : Int, a : Real, b : Real) : Real !{} =
    let pi <- M.pi()
    let scale = noise * sqrt(2.0 * pi)
    Q.integrate[24](x -> exp(-0.5 * (x - means[u]) * (x - means[u]) / (noise * noise)) / scale * exp(sum over v : Fin 6. select(v == u, 0.0, 1.0) * log_ndtr((x - means[v]) / noise)), a, b)

define race(means : Real[Fin 6], noise : Real, u : Int, low : Real, high : Real) : Real !{} =
    let width = (high - low) / 48.0
    let parts <- traverse(for k : Fin 48. k, k -> panel(means, noise, u, low + real(k) * width, low + real(k + 1) * width))
    return sum(parts)

# The law of one response: the six items and, last, an omission. Without a
# threshold, the integrals start 14 noise deviations below the weakest mean.
define step_law(means : Real[Fin 6], noise : Real, thresholded : Bool, threshold : Real) : Real[Fin 7] !{} =
    let weakest = min(means)
    let strongest = max(means)
    let low = select(thresholded, threshold, weakest - 14.0 * noise)
    let high = max(low, strongest + 14.0 * noise)
    let outputs <- traverse(for u : Fin 6. u, u -> race(means, noise, u, low, high))
    let omission = select(thresholded, exp(sum over v : Fin 6. log_ndtr((threshold - means[v]) / noise)), 0.0)
    return [outputs[0], outputs[1], outputs[2], outputs[3], outputs[4], outputs[5], omission]

# One response of a report, observed: the state is the suppression of each
# item. Stage 4 sets the output's suppression to one and decays the others
# (Eq. B6); an omission decays them all.
program respond(state : Real[Fin 6], said : Int, law : Real[Fin 7], recovery : Real) : Trial -> Trial
    observe said <- Categorical(probs=law)
    let next = for u : Fin 6. select(u == said, 1.0, state[u] * exp(-recovery))
    return next

define step(state : Real[Fin 6], j : Int, said : Int, items : Int[Fin 6], m : Real[Fin 4], noise : Real, thresholded : Bool, threshold : Real, recovery : Real) : Real[Fin 6] !{score} =
    let strengths <- support(m, items, j)
    let means = strengths * (1.0 - state)
    let law <- step_law(means, noise, thresholded, threshold)
    respond(state, said, law, recovery)

define reported(report : Int[Fin 6], noise : Real, thresholded : Bool, threshold : Real, recovery : Real) : Real[Fin 6] !{score} =
    let m <- markers()
    let items = [0, 1, 2, 3, 4, 5]
    let start = for u : Fin 6. 0.0
    fold(for j : Fin 6. j, start, state -> j -> step(state, j, report[j], items, m, noise, thresholded, threshold, recovery))

define report_weight(report : Int[Fin 6], noise : Real, thresholded : Bool, threshold : Real, recovery : Real) : Real !{} =
    let run <- weighed(report, noise, thresholded, threshold, recovery)
    return exp(run[1])

define weighed(report : Int[Fin 6], noise : Real, thresholded : Bool, threshold : Real, recovery : Real) : Real[Fin 6] * Real !{} =
    handle score with Ch.weigh[Real[Fin 6]](0.0) in
        reported(report, noise, thresholded, threshold, recovery)

signature SerialReport
    define probability(report : Int[Fin 6]) : Real !{}

# The basic model: noise .08, no threshold, suppression that does not wear off.
module Basic : SerialReport
    export define probability(report : Int[Fin 6]) : Real !{} =
        report_weight(report, 0.08, false, 0.0, 0.0)

# With suppression that wears off at RS = .5 and an output threshold of .35.
module Omitting : SerialReport
    export define probability(report : Int[Fin 6]) : Real !{} =
        report_weight(report, 0.08, true, 0.35, 0.5)

define first_law(u : Int, thresholded : Bool) : Real !{} =
    let m <- markers()
    let strengths <- support(m, [0, 1, 2, 3, 4, 5], 0)
    let law <- step_law(strengths, 0.08, thresholded, 0.35)
    return law[u]

property "the law of the first response sums to one" [numbers=float64] forall (thresholded : Bool) =
    expect first_law(0, thresholded) + first_law(1, thresholded) + first_law(2, thresholded) + first_law(3, thresholded) + first_law(4, thresholded) + first_law(5, thresholded) + first_law(6, thresholded) == 1.0 within 1e-12

test "the first response against independent quadrature" [numbers=float64] =
    expect first_law(0, true) == 0.99107053815334501197 within 1e-12
    expect first_law(1, true) == 0.008897252262021725297 within 1e-12
    expect first_law(2, true) == 0.000032079373206496271114 within 1e-12

test "whole reports against independent quadrature" [numbers=float64] =
    expect Basic.probability([0, 1, 2, 3, 4, 5]) == 0.56797845074432990886 within 1e-12
    expect Omitting.probability([0, 1, 2, 3, 4, 5]) == 0.55660166016610053157 within 1e-12
    expect Omitting.probability([0, 2, 1, 3, 4, 5]) == 0.023972476093069436664 within 1e-12
    expect Omitting.probability([0, 1, 2, 3, 4, 6]) == 0.0000078131058900760249517 within 1e-12
    expect Omitting.probability([0, 1, 2, 3, 4, 0]) == 0.0000064761265725635523239 within 1e-12

test "the basic model recalls the list correctly on 57% of occasions, as printed" [numbers=float64] =
    expect Basic.probability([0, 1, 2, 3, 4, 5]) == 0.57 within 0.005
```

The multiple-trial simulation also uses the overlap with a decayed token context, and it recodes each successful response at its output position. A transposition on one trial thus becomes an input to the predictions of intrusions on later trials.

With phonological selection enabled, Eq. B5 reuses the noisy categorical scores and adds similarity-weighted transient activation and further noise. Passing on the categorical winner alone loses that dependence. A port must carry the activations, match the episode schedules and the limit on token retention, and integrate the two competitions jointly to predict transpositions, protrusions, phonological confusions, and omissions across trials ([Henson, 1998, demonstrations 5–6 and Eqs. B5–B9](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#henson-1998)).

