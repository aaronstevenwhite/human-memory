---
title: "Rehearsal buffers and continuous report"
description: "The buffer experiments of Atkinson and Shiffrin (1968) as weighted relations over explicit buffers, and the report laws of Zhang and Luck (2008) and van den Berg et al. (2012), each checked against an independent route."
---

## Atkinson and Shiffrin 1968

In Experiment 1, the state consists of an $r$-slot buffer that holds the current stimulus-response tokens and a scalar LTS trace for each current pairing. A cue is tested before its replacement pairing is studied. A study token whose cue is already in the buffer replaces that cue's old pairing with probability one. Otherwise, the buffer is left unchanged with probability $1-\alpha$, and each resident is replaced with probability $\alpha/r$.

At lag zero, the most recent pairing is directly available from STS, and at other lags a resident pairing gives the correct response. An item evicted after $j$ trials in the buffer and tested at lag $i\ge j$ has strength $u=j\theta\tau^{i-j}$, where $\theta$ is the transfer per trial and $\tau$ is the retention per trial after eviction. A pairing that was never admitted has $u=0$. A recovery attempt on the LTS trace succeeds with probability $1-e^{-u}$, and after a miss the participant guesses correctly with probability $g=1/26$. The split between successful retrieval and guessing matters in Experiment 3 ([Atkinson and Shiffrin, 1968, §IV.A, pp. 127–130 and §IV.C, pp. 142–146](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#atkinson-and-shiffrin-1968)).

The lag curve follows from three assumptions: (i) the buffer is full; (ii) the target cue is uniform over a stimulus set of size $s$ and independent of the buffer's contents at study; and (iii) the cues drawn thereafter are independent and uniform. Conditioning on lag $i$ excludes the target cue during the $i$ intervening trials. The probability that the target is admitted is then $\eta=r/s+(1-r/s)\alpha$, and while the target is resident, each intervening cue evicts it with the constant probability $h=\alpha(s-r)/(r(s-1))$.

Thus the three kinds of history (absent from the buffer after study, evicted at trial $j=1,\ldots,i$, and still resident at test) have probabilities $1-\eta$, $\eta(1-h)^{j-1}h$, and $\eta(1-h)^i$, which is the mixture over residence times that the chapter prints. The transition on the full buffer state also handles intervening schedules in which the cues are all the same or all different, for which the scalar $h$ need not apply.

Experiment 2 admits each newly presented pairing with probability $\alpha$ and uses uniform replacement even if the preceding test makes a resident useless. Its unconditional lag curve after the buffer is full thus has $\eta=\alpha$ and $h=\alpha/r$, and so the size of the active stimulus set drops out. Composing the branches preserves correctness under the supplied sequence of tests and studies. The identity of the word or letter given on an erroneous guess requires an explicit law of guessing, which the chapter does not state ([Atkinson and Shiffrin, 1968, §§IV.A–B, Figs. 4–9](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#atkinson-and-shiffrin-1968)).

Experiment 3 keeps the same pairing across the reinforcements assigned to it. The trace for that pairing persists across visits, gains $\theta$ for each trial in the buffer, and is multiplied by $\tau$ on each later trial outside it. A repeated pairing that is outside the buffer and was just retrieved from LTS bypasses admission, while a correct guess leaves the usual admission probability $\alpha$.

Conditional on the schedule of reinforcements and trials, branching on the outcome of retrieval before the buffer is updated preserves the joint correctness of successive tests, including the contrasts of spacing by lag. It leaves unexplained the intrusions of an old pairing and the crossover between successes and errors in Fig. 16.

Experiment 4 requires a buffer ordered by recency. In the overt regime, every item is admitted, and the resident of rank $k$ from oldest to newest is evicted with probability $\delta(1-\delta)^{k-1}/[1-(1-\delta)^r]$. The covert regime uses the admission probability $\alpha$ and the uniform limit of that law as $\delta\to0$. The chapter leaves implicit how ranks are kept when a cue already in the buffer has its pairing replaced, and so a translation must adopt the same convention as its comparison when conditioning on later evictions that depend on rank ([Atkinson and Shiffrin, 1968, §§IV.C–D, Figs. 11–20](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#atkinson-and-shiffrin-1968)).

```qvr
import std.data as D
import std.math as M
import std.quadrature as Q
import std.strings as S
import memory_mechanisms.chance as Ch
import memory_mechanisms.choice as C
import memory_mechanisms.rehearsal as B

object Trial : FinSet 1
object Component : FinSet 2
object Cell : FinSet 10

object Cue : {T, a, b, c, d, e}
object Event : {study, trial, T, a, b, c, d, e}
object Mark : {admitted, absent, held, evicted, out}
object Cue8 : {T, a, b, c, d, e, f, g}
object Repeat : {study, trial, restudy, known}

# A buffer of two cues, oldest first. T is the cue of the tested pairing,
# which is studied first and then never presented again before its test.
relation pairs [algebra=markov]
    input Event
    output Mark
    state pre[x : Cue, y : Cue], post[x : Cue, y : Cue]
    for x in Cue, y in Cue when x != y
        initial pre[x, y] [weight=start]
        final post[x, y] [weight=1.0]
    for x in Cue, y in Cue when x != y && (x == T || y == T)
        arc pre[x, y] -> post[x, y] [labels=(study, admitted), weight=1.0]
    for x in Cue, y in Cue when x != y && x != T && y != T
        arc pre[x, y] -> post[x, y] [labels=(study, absent), weight=skip]
        arc pre[x, y] -> post[y, T] [labels=(study, admitted), weight=enter0]
        arc pre[x, y] -> post[x, T] [labels=(study, admitted), weight=enter1]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && (z == x || z == y) && (x == T || y == T)
        arc post[x, y] -> post[x, y] [labels=(trial, held), weight=hit]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && (z == x || z == y) && x != T && y != T
        arc post[x, y] -> post[x, y] [labels=(trial, out), weight=hit]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && (x == T || y == T)
        arc post[x, y] -> post[x, y] [labels=(trial, held), weight=miss]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && x != T && y != T
        arc post[x, y] -> post[x, y] [labels=(trial, out), weight=miss]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && x == T
        arc post[x, y] -> post[y, z] [labels=(trial, evicted), weight=miss0]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && (y == T)
        arc post[x, y] -> post[y, z] [labels=(trial, held), weight=miss0]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && x != T && y != T
        arc post[x, y] -> post[y, z] [labels=(trial, out), weight=miss0]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && y == T
        arc post[x, y] -> post[x, z] [labels=(trial, evicted), weight=miss1]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && (x == T)
        arc post[x, y] -> post[x, z] [labels=(trial, held), weight=miss1]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && x != T && y != T
        arc post[x, y] -> post[x, z] [labels=(trial, out), weight=miss1]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && (z == x || z == y) && (x == T || y == T)
        arc post[x, y] -> post[x, y] [labels=(z, held), weight=1.0]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && (z == x || z == y) && x != T && y != T
        arc post[x, y] -> post[x, y] [labels=(z, out), weight=1.0]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && (x == T || y == T)
        arc post[x, y] -> post[x, y] [labels=(z, held), weight=stay]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && x != T && y != T
        arc post[x, y] -> post[x, y] [labels=(z, out), weight=stay]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && x == T
        arc post[x, y] -> post[y, z] [labels=(z, evicted), weight=enter0]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && (y == T)
        arc post[x, y] -> post[y, z] [labels=(z, held), weight=enter0]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && x != T && y != T
        arc post[x, y] -> post[y, z] [labels=(z, out), weight=enter0]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && y == T
        arc post[x, y] -> post[x, z] [labels=(z, evicted), weight=enter1]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && (x == T)
        arc post[x, y] -> post[x, z] [labels=(z, held), weight=enter1]
    for x in Cue, y in Cue, z in Cue when x != y && z != T && z != x && z != y && x != T && y != T
        arc post[x, y] -> post[x, z] [labels=(z, out), weight=enter1]

# A buffer of three cues, oldest first, for Experiment 4.
relation triples [algebra=markov]
    input Event
    output Mark
    state pre[x : Cue, y : Cue, w : Cue], post[x : Cue, y : Cue, w : Cue]
    for x in Cue, y in Cue, w in Cue when x != y && x != w && y != w
        initial pre[x, y, w] [weight=start]
        final post[x, y, w] [weight=1.0]
    for x in Cue, y in Cue, w in Cue when x != y && x != w && y != w && (x == T || y == T || w == T)
        arc pre[x, y, w] -> post[x, y, w] [labels=(study, admitted), weight=1.0]
    for x in Cue, y in Cue, w in Cue when x != y && x != w && y != w && x != T && y != T && w != T
        arc pre[x, y, w] -> post[x, y, w] [labels=(study, absent), weight=skip]
        arc pre[x, y, w] -> post[y, w, T] [labels=(study, admitted), weight=enter0]
        arc pre[x, y, w] -> post[x, w, T] [labels=(study, admitted), weight=enter1]
        arc pre[x, y, w] -> post[x, y, T] [labels=(study, admitted), weight=enter2]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && (z == x || z == y || z == w) && (x == T || y == T || w == T)
        arc post[x, y, w] -> post[x, y, w] [labels=(trial, held), weight=hit]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && (z == x || z == y || z == w) && x != T && y != T && w != T
        arc post[x, y, w] -> post[x, y, w] [labels=(trial, out), weight=hit]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && (x == T || y == T || w == T)
        arc post[x, y, w] -> post[x, y, w] [labels=(trial, held), weight=miss]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x != T && y != T && w != T
        arc post[x, y, w] -> post[x, y, w] [labels=(trial, out), weight=miss]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x == T
        arc post[x, y, w] -> post[y, w, z] [labels=(trial, evicted), weight=miss0]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && (y == T || w == T)
        arc post[x, y, w] -> post[y, w, z] [labels=(trial, held), weight=miss0]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x != T && y != T && w != T
        arc post[x, y, w] -> post[y, w, z] [labels=(trial, out), weight=miss0]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && y == T
        arc post[x, y, w] -> post[x, w, z] [labels=(trial, evicted), weight=miss1]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && (x == T || w == T)
        arc post[x, y, w] -> post[x, w, z] [labels=(trial, held), weight=miss1]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x != T && y != T && w != T
        arc post[x, y, w] -> post[x, w, z] [labels=(trial, out), weight=miss1]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && w == T
        arc post[x, y, w] -> post[x, y, z] [labels=(trial, evicted), weight=miss2]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && (x == T || y == T)
        arc post[x, y, w] -> post[x, y, z] [labels=(trial, held), weight=miss2]
    for x in Cue, y in Cue, w in Cue, z in Cue when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x != T && y != T && w != T
        arc post[x, y, w] -> post[x, y, z] [labels=(trial, out), weight=miss2]

# Experiment 3: a buffer of three of eight cues. At the restudy, `known`
# marks a target just retrieved from LTS, which is not entered.
relation repeats [algebra=markov]
    input Repeat
    output Mark
    state pre[x : Cue8, y : Cue8, w : Cue8], post[x : Cue8, y : Cue8, w : Cue8]
    for x in Cue8, y in Cue8, w in Cue8 when x != y && x != w && y != w
        initial pre[x, y, w] [weight=start]
        final post[x, y, w] [weight=1.0]
    for x in Cue8, y in Cue8, w in Cue8 when x != y && x != w && y != w && (x == T || y == T || w == T)
        arc pre[x, y, w] -> post[x, y, w] [labels=(study, admitted), weight=1.0]
    for x in Cue8, y in Cue8, w in Cue8 when x != y && x != w && y != w && x != T && y != T && w != T
        arc pre[x, y, w] -> post[x, y, w] [labels=(study, absent), weight=skip]
        arc pre[x, y, w] -> post[y, w, T] [labels=(study, admitted), weight=enter0]
        arc pre[x, y, w] -> post[x, w, T] [labels=(study, admitted), weight=enter1]
        arc pre[x, y, w] -> post[x, y, T] [labels=(study, admitted), weight=enter2]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && (z == x || z == y || z == w) && (x == T || y == T || w == T)
        arc post[x, y, w] -> post[x, y, w] [labels=(trial, held), weight=hit]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && (z == x || z == y || z == w) && x != T && y != T && w != T
        arc post[x, y, w] -> post[x, y, w] [labels=(trial, out), weight=hit]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && (x == T || y == T || w == T)
        arc post[x, y, w] -> post[x, y, w] [labels=(trial, held), weight=miss]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x != T && y != T && w != T
        arc post[x, y, w] -> post[x, y, w] [labels=(trial, out), weight=miss]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x == T
        arc post[x, y, w] -> post[y, w, z] [labels=(trial, evicted), weight=miss0]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && (y == T || w == T)
        arc post[x, y, w] -> post[y, w, z] [labels=(trial, held), weight=miss0]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x != T && y != T && w != T
        arc post[x, y, w] -> post[y, w, z] [labels=(trial, out), weight=miss0]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && y == T
        arc post[x, y, w] -> post[x, w, z] [labels=(trial, evicted), weight=miss1]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && (x == T || w == T)
        arc post[x, y, w] -> post[x, w, z] [labels=(trial, held), weight=miss1]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x != T && y != T && w != T
        arc post[x, y, w] -> post[x, w, z] [labels=(trial, out), weight=miss1]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && w == T
        arc post[x, y, w] -> post[x, y, z] [labels=(trial, evicted), weight=miss2]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && (x == T || y == T)
        arc post[x, y, w] -> post[x, y, z] [labels=(trial, held), weight=miss2]
    for x in Cue8, y in Cue8, w in Cue8, z in Cue8 when x != y && x != w && y != w && z != T && z != x && z != y && z != w && x != T && y != T && w != T
        arc post[x, y, w] -> post[x, y, z] [labels=(trial, out), weight=miss2]
    for x in Cue8, y in Cue8, w in Cue8 when x != y && x != w && y != w && (x == T || y == T || w == T)
        arc post[x, y, w] -> post[x, y, w] [labels=(restudy, admitted), weight=1.0]
        arc post[x, y, w] -> post[x, y, w] [labels=(known, admitted), weight=1.0]
    for x in Cue8, y in Cue8, w in Cue8 when x != y && x != w && y != w && x != T && y != T && w != T
        arc post[x, y, w] -> post[x, y, w] [labels=(restudy, absent), weight=skip]
        arc post[x, y, w] -> post[y, w, T] [labels=(restudy, admitted), weight=enter0]
        arc post[x, y, w] -> post[x, w, T] [labels=(restudy, admitted), weight=enter1]
        arc post[x, y, w] -> post[x, y, T] [labels=(restudy, admitted), weight=enter2]
        arc post[x, y, w] -> post[x, y, w] [labels=(known, absent), weight=1.0]

# All-different stimuli (Experiment 2): only the target's slot matters.
relation slots [algebra=markov]
    input Event
    output Mark
    state start, absent, older, newer
    initial start [weight=1.0]
    arc start -> newer [labels=(study, admitted), weight=enter]
    arc start -> absent [labels=(study, absent), weight=skip]
    arc newer -> newer [labels=(trial, held), weight=skip]
    arc newer -> older [labels=(trial, held), weight=evict]
    arc newer -> absent [labels=(trial, evicted), weight=evict]
    arc older -> older [labels=(trial, held), weight=skip]
    arc older -> older [labels=(trial, held), weight=evict]
    arc older -> absent [labels=(trial, evicted), weight=evict]
    arc absent -> absent [labels=(trial, out), weight=1.0]
    final absent [weight=1.0]
    final older [weight=1.0]
    final newer [weight=1.0]
```

The translation uses weighted relations over explicit buffers, each arc marked with the token that was admitted or evicted and with the outcome of retrieval, so that the mark is available to the next transition, and it uses affine increments and retention for the strengths. For Experiment 1 with the published $r=2$, $\alpha=.39$, $\theta=.40$, $\tau=.93$ and $s=6$, enumerating the full-buffer transitions for lags 1–8 gives the residence-time probabilities above, and the accuracy at lag one is $.54931587$. This value assumes a full buffer at the start. The published fits and the start of a session involve further details of the design.

```qvr
record Design {alpha : Real, theta : Real, tau : Real, size : Real, cues : Real, delta : Real}

# Published estimates: Experiment 1 (s = 6 condition), Experiment 2, and
# Experiment 4 (s = 6, covert with delta zero, overt with alpha one).
family Uniform : Type
    constructor Repaired : Uniform
    constructor AllDifferent : Uniform
    constructor Covert : Uniform

define design(e : Uniform) : Design !{} =
    case e
        Repaired =>
            return {alpha = 0.39, theta = 0.40, tau = 0.93, size = 2.0, cues = 6.0, delta = 0.0}
        AllDifferent =>
            return {alpha = 0.17, theta = 0.52, tau = 0.90, size = 2.0, cues = 6.0, delta = 0.0}
        Covert =>
            return {alpha = 0.58, theta = 0.97, tau = 0.90, size = 3.0, cues = 6.0, delta = 0.0}

define overt() : Design !{} =
    return {alpha = 1.0, theta = 0.97, tau = 0.90, size = 3.0, cues = 6.0, delta = 0.63}

define guess() : Real !{} =
    return 1.0 / 26.0

signature LagCurve
    define accuracy(e : Uniform, lag : Int) : Real !{}

# The mixture over residence times: absent with 1 - eta, evicted on trial j
# with eta (1 - h)^(j - 1) h, resident at test with eta (1 - h)^i.
module Mixture : LagCurve
    export define accuracy(e : Uniform, lag : Int) : Real !{} =
        let p <- design(e)
        let g <- guess()
        let rates <- residence(e)
        let eta = rates[0]
        let h = rates[1]
        let trials = for j : Fin 8. j + 1
        let terms = map(trials, j -> select(j <= lag, eta * exp(real(j - 1) * log(1.0 - h)) * h * (1.0 - (1.0 - g) * exp(-real(j) * p.theta * exp(real(lag - j) * log(p.tau)))), 0.0))
        return (1.0 - eta) * g + sum(terms) + eta * exp(real(lag) * log(1.0 - h))
    define residence(e : Uniform) : Real[Fin 2] !{} =
        let p <- design(e)
        case e
            AllDifferent =>
                return [p.alpha, p.alpha / p.size]
            Repaired =>
                return [p.size / p.cues + (1.0 - p.size / p.cues) * p.alpha, p.alpha * (p.cues - p.size) / (p.size * (p.cues - 1.0))]
            Covert =>
                return [p.size / p.cues + (1.0 - p.size / p.cues) * p.alpha, p.alpha * (p.cues - p.size) / (p.size * (p.cues - 1.0))]

# A history of the target: kind 0 was never admitted, kind k in 1..lag was
# evicted on intervening trial k, and kind lag + 1 is resident at the test.
define marks(kind : Int, lag : Int) : D.List[String] !{} =
    if kind == 0 then
        let outs <- D.replicate(lag, "out")
        return D.Cons("absent", outs)
    else
        if kind > lag then
            let helds <- D.replicate(lag, "held")
            return D.Cons("admitted", helds)
        else
            let helds <- D.replicate(kind - 1, "held")
            let outs <- D.replicate(lag - kind, "out")
            let tail <- D.append(helds, D.Cons("evicted", outs))
            return D.Cons("admitted", tail)

# The study of the target followed by `lag` presentations of one symbol.
define schedule(symbol : String, lag : Int) : D.List[String] !{} =
    let tail <- D.replicate(lag, symbol)
    return D.Cons("study", tail)

define events(lag : Int) : D.List[String] !{} =
    schedule("trial", lag)

# The strength in LTS after a history: an affine update per trial, adding
# theta while resident and multiplying by tau after the evicting trial.
define strength(p : Design, start : Real, kind : Int, lag : Int) : Real !{} =
    let trials = for t : Fin 8. t
    fold(trials, start, u -> t -> step(p, u, kind, lag, t))

# Trial t of the history of kind k: the target is out of the buffer after
# its eviction (and throughout when k = 0), held before the evicting trial
# or throughout when k > lag, and leaves on the evicting trial itself.
define step(p : Design, u : Real, kind : Int, lag : Int, trial : Int) : Real !{} =
    let out = kind == 0 || trial >= kind
    let held = kind > lag || trial < kind - 1
    return select(trial >= lag, u, select(out, p.tau * u, select(held, u + p.theta, u)))

define admitted(p : Design, kind : Int) : Real !{} =
    return select(kind == 0, 0.0, p.theta)

define correct(p : Design, kind : Int, lag : Int) : Real !{} =
    let start <- admitted(p, kind)
    let u <- strength(p, start, kind, lag)
    let g <- guess()
    return select(kind == lag + 1, 1.0, 1.0 - (1.0 - g) * exp(-u))

# The displacement laws of the buffer: each of the two residents with
# probability 1/2 in Experiments 1 and 2, and by rank in Experiment 4, whose
# covert regime with delta zero is the uniform law.
define uniform_law(p : Design, places : Int) : Real[Fin 3] !{} =
    let b : B.Uniform.Params = {capacity = places, admission = p.alpha}
    B.Uniform.displacement[3](b, places)

define pairs_weights(p : Design) : pairs.Weights !{} =
    let draw = 1.0 / (p.cues - 1.0)
    let e <- uniform_law(p, 2)
    return {start = 1.0 / 30.0, skip = 1.0 - p.alpha, enter0 = p.alpha * e[0], enter1 = p.alpha * e[1], hit = draw, miss = draw * (1.0 - p.alpha), miss0 = draw * p.alpha * e[0], miss1 = draw * p.alpha * e[1], stay = 1.0 - p.alpha}

define ranks(p : Design) : Real[Fin 3] !{} =
    if p.delta == 0.0 then
        uniform_law(p, 3)
    else
        let b : B.Ranked.Params = {capacity = 3, admission = p.alpha, delta = p.delta}
        B.Ranked.displacement[3](b, 3)

define triples_weights(p : Design) : triples.Weights !{} =
    let draw = 1.0 / (p.cues - 1.0)
    let e <- ranks(p)
    return {start = 1.0 / 120.0, skip = 1.0 - p.alpha, enter0 = p.alpha * e[0], enter1 = p.alpha * e[1], enter2 = p.alpha * e[2], hit = draw, miss = draw * (1.0 - p.alpha), miss0 = draw * p.alpha * e[0], miss1 = draw * p.alpha * e[1], miss2 = draw * p.alpha * e[2]}

define history(e : Uniform, kind : Int, lag : Int) : Real !{} =
    let p <- design(e)
    let lim <- S.limits()
    let said <- events(lag)
    let heard <- marks(kind, lag)
    case e
        Repaired =>
            let w <- pairs_weights(p)
            let i <- pairs.tape0_symbols(said)
            let o <- pairs.tape1_symbols(heard)
            pairs.weight(i, o, w, lim)
        AllDifferent =>
            let law <- uniform_law(p, 2)
            let w : slots.Weights = {enter = p.alpha, skip = 1.0 - p.alpha, evict = p.alpha * law[0]}
            let i <- slots.tape0_symbols(said)
            let o <- slots.tape1_symbols(heard)
            slots.weight(i, o, w, lim)
        Covert =>
            let w <- triples_weights(p)
            let i <- triples.tape0_symbols(said)
            let o <- triples.tape1_symbols(heard)
            triples.weight(i, o, w, lim)

module Buffer : LagCurve
    export define accuracy(e : Uniform, lag : Int) : Real !{} =
        let p <- design(e)
        let kinds = for k : Fin 10. k
        let terms <- traverse(kinds, k -> term(e, p, k, lag))
        return sum(terms)
    define term(e : Uniform, p : Design, kind : Int, lag : Int) : Real !{} =
        if kind > lag + 1 then
            return 0.0
        else
            let weight <- history(e, kind, lag)
            let c <- correct(p, kind, lag)
            return weight * c

define overt_accuracy(lag : Int) : Real !{} =
    let p <- overt()
    let lim <- S.limits()
    let w <- triples_weights(p)
    let said <- events(lag)
    let i <- triples.tape0_symbols(said)
    let kinds = for k : Fin 10. k
    let terms <- traverse(kinds, k -> overt_term(p, i, w, lim, k, lag))
    return sum(terms)

define overt_term(p : Design, i : triples.Tape0, w : triples.Weights, lim : S.Limits, kind : Int, lag : Int) : Real !{} =
    if kind > lag + 1 then
        return 0.0
    else
        let heard <- marks(kind, lag)
        let o <- triples.tape1_symbols(heard)
        let weight <- triples.weight(i, o, w, lim)
        let c <- correct(p, kind, lag)
        return weight * c

define all_same(lag : Int) : Real !{} =
    let e = Repaired
    let p <- design(e)
    let lim <- S.limits()
    let w <- pairs_weights(p)
    let said <- schedule("a", lag)
    let i <- pairs.tape0_symbols(said)
    let kinds = for k : Fin 10. k
    let terms <- traverse(kinds, k -> same_term(p, i, w, lim, k, lag))
    return sum(terms)

define same_term(p : Design, i : pairs.Tape0, w : pairs.Weights, lim : S.Limits, kind : Int, lag : Int) : Real !{} =
    if kind > lag + 1 then
        return 0.0
    else
        let heard <- marks(kind, lag)
        let o <- pairs.tape1_symbols(heard)
        let weight <- pairs.weight(i, o, w, lim)
        let c <- correct(p, kind, lag)
        return weight * c

property "the explicit buffer gives the published mixture over residence times" [numbers=float64] forall (e : Uniform, lag : Int in [1, 2, 3, 4, 5, 6, 7, 8]) =
    expect Buffer.accuracy(e, lag) == Mixture.accuracy(e, lag) within 1e-12

# The values of these tests are our own: atkinson_shiffrin.py in
# human-memory-notes/derivations enumerates every buffer explicitly in
# 40-digit arithmetic. The chapter draws its predicted lag curves without
# printing them.
test "the lag curves of Experiments 1, 2 and 4 against an independent enumeration" [numbers=float64] =
    expect Mixture.accuracy(Repaired, 1) == 0.54931587487718708 within 1e-12
    expect Mixture.accuracy(Repaired, 2) == 0.51387003692107396 within 1e-12
    expect Mixture.accuracy(Repaired, 4) == 0.475284102859406 within 1e-12
    expect Mixture.accuracy(AllDifferent, 1) == 0.19366267123252951 within 1e-12
    expect Mixture.accuracy(AllDifferent, 2) == 0.18872821840573059 within 1e-12
    expect Mixture.accuracy(AllDifferent, 4) == 0.18275048079021562 within 1e-12
    expect Mixture.accuracy(Covert, 1) == 0.76467387537327359 within 1e-12
    expect Mixture.accuracy(Covert, 2) == 0.75007775299011502 within 1e-12
    expect Mixture.accuracy(Covert, 4) == 0.73217306727273601 within 1e-12

test "the all-same schedule of Experiment 1 against an independent enumeration" [numbers=float64] =
    expect all_same(1) == 0.54931587487718708 within 1e-12
    expect all_same(2) == 0.52322776192777922 within 1e-12
    expect all_same(3) == 0.51022949887073468 within 1e-12
    expect all_same(4) == 0.50235403937939077 within 1e-12

test "the overt condition of Experiment 4 against an independent enumeration" [numbers=float64] =
    expect overt_accuracy(1) == 0.95361531609295462 within 1e-12
    expect overt_accuracy(2) == 0.92876752414721455 within 1e-12
    expect overt_accuracy(3) == 0.91108758858205813 within 1e-12
    expect overt_accuracy(4) == 0.89585466169756289 within 1e-12

define repeated() : Design !{} =
    return {alpha = 0.65, theta = 1.24, tau = 0.82, size = 3.0, cues = 8.0, delta = 0.0}

define repeats_weights(p : Design) : repeats.Weights !{} =
    let draw = 1.0 / (p.cues - 1.0)
    return {start = 1.0 / 336.0, skip = 1.0 - p.alpha, enter0 = p.alpha / 3.0, enter1 = p.alpha / 3.0, enter2 = p.alpha / 3.0, hit = draw, miss = draw * (1.0 - p.alpha), miss0 = draw * p.alpha / 3.0, miss1 = draw * p.alpha / 3.0, miss2 = draw * p.alpha / 3.0}

# The two tests of one pairing studied, tested after `first` trials,
# restudied, and tested after `second` more. With `joint`, the first test
# must also be correct.
define second_test(first : Int, second : Int, joint : Bool) : Real !{} =
    let kinds = for k : Fin 10. k
    let rows <- traverse(kinds, k -> split_on_first(k, first, second, joint))
    return sum(rows)

define split_on_first(k1 : Int, first : Int, second : Int, joint : Bool) : Real !{} =
    if k1 > first + 1 then
        return 0.0
    else
        let p <- repeated()
        let g <- guess()
        let start <- admitted(p, k1)
        let u <- strength(p, start, k1, first)
        let resident = k1 == first + 1
        let retrieved = select(resident, 0.0, 1.0 - exp(-u))
        let guessed = select(joint, g, 1.0)
        let known <- after_restudy(k1, first, second, "known", u)
        let studied <- after_restudy(k1, first, second, "restudy", u)
        return retrieved * known + (1.0 - retrieved) * select(resident, 1.0, guessed) * studied

define after_restudy(k1 : Int, first : Int, second : Int, mode : String, u : Real) : Real !{} =
    let kinds = for k : Fin 10. k
    let rows <- traverse(kinds, k2 -> path(k1, k2, first, second, mode, u))
    return sum(rows)

define path(k1 : Int, k2 : Int, first : Int, second : Int, mode : String, u : Real) : Real !{} =
    if k2 > second + 1 then
        return 0.0
    else
        let p <- repeated()
        let lim <- S.limits()
        let w <- repeats_weights(p)
        let before <- schedule("trial", first)
        let after <- D.replicate(second, "trial")
        let said <- D.append(before, D.Cons(mode, after))
        let early <- marks(k1, first)
        let late <- marks(k2, second)
        let heard <- D.append(early, late)
        let i <- repeats.tape0_symbols(said)
        let o <- repeats.tape1_symbols(heard)
        let weight <- repeats.weight(i, o, w, lim)
        let restudied = select(k2 == 0, p.tau * u, u + p.theta)
        let v <- strength(p, restudied, k2, second)
        let g <- guess()
        return weight * select(k2 == second + 1, 1.0, 1.0 - (1.0 - g) * exp(-v))

test "two tests of a repeated pairing in Experiment 3 against an independent enumeration" [numbers=float64] =
    expect second_test(1, 1, false) == 0.87659107274221474 within 1e-12
    expect second_test(1, 1, true) == 0.7144762764490128 within 1e-12
    expect second_test(2, 1, false) == 0.85679701766083741 within 1e-12
    expect second_test(4, 1, false) == 0.82899359951631917 within 1e-12
    expect second_test(2, 2, true) == 0.66895083473879179 within 1e-12
```

## Zhang and Luck 2008 and van den Berg et al. 2012

The variable-precision model (VP) of van den Berg et al. (2012) draws an independent precision $J_i$ for each item at a given set size $N$. In the delayed-estimation version, $J_i\sim\mathrm{Gamma}(\bar J/\tau,\tau)$ in shape-scale notation, where $\bar J=J_1 N^{-\alpha}$. The measurement follows a von Mises law whose concentration $\kappa$ satisfies $J=\kappa I_1(\kappa)/I_0(\kappa)$, and the response adds independent circular motor error. If $G_B(\kappa)$ is the integral of the resulting circular convolution over the response bin $B$, and $F_N$ is the distribution of precision at set size $N$, then the probability of a response in $B$ is the following mixture over precisions.

$$
p_B=\int G_B(\kappa(J))\,dF_N(J).
$$

A finite readout with these integrated bin probabilities represents the response law exactly. The infinite-limit and slots-and-averaging comparison models in the supporting information have finitely many conditional precisions at a fixed set size. For those models, one finite branch per precision, together with a uniform branch for an unencoded item where the model specifies one, preserves the law over bins given exact integrals for each component. The slots-and-averaging mixture of Zhang and Luck (2008), which the coverage table lists as a law of the observation alone, remains tied to its own model of the report ([van den Berg et al., 2012, SI S1–S15](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#van-den-berg-et-al-2012); [Zhang and Luck, 2008](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#zhang-and-luck-2008)).

A quadrature $\sum_i w_iG_B(\kappa_i)$ with nonnegative weights approximates VP. If each node represents a cell of values of $J$, with weight equal to the true probability of that cell, then the error is bounded by the oscillation of $G_B\circ\kappa$ on the cells, weighted by their probabilities, and any omitted tail contributes at most its probability.

The change-localization experiment has a different observer. With the two noisy displays and the precision at each location held fixed, the uniform prior over a single change and the likelihood ratios of S18–S23 give the same winning location under a common rule for the maximum and for ties. Predicting accuracy further requires the model's integration over what was encoded and over the noisy measurements. In particular, low precision can generate nearly uniform reports even for an encoded item, and so a uniform component by itself can leave failures of encoding and weak encodings empirically unresolved ([van den Berg et al., 2012, Figs. 2–5 and supporting information](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#van-den-berg-et-al-2012)).


```qvr
# Eight response bins of width pi/4 on [-pi, pi).
define edge(bin : Int) : Real !{} =
    let pi <- M.pi()
    return -pi + real(bin) * pi / 4.0

# The mass of a von Mises error with concentration kappa over one bin.
define von_mises_mass(kappa : Real, bin : Int) : Real !{} =
    let a <- edge(bin)
    let b <- edge(bin + 1)
    let pi <- M.pi()
    let scale = 2.0 * pi * i0e(kappa)
    Q.integrate[24](x -> exp(kappa * (cos(x) - 1.0)) / scale, a, b)

# The mass over one bin of a von Mises measurement convolved with von Mises
# motor noise, from the closed form of SI Eq. S11.
define noisy_mass(kappa : Real, motor : Real, bin : Int) : Real !{} =
    let a <- edge(bin)
    let b <- edge(bin + 1)
    let pi <- M.pi()
    let scale = 2.0 * pi * i0e(kappa) * i0e(motor)
    Q.integrate[24](x -> i0e(sqrt(kappa * kappa + motor * motor + 2.0 * kappa * motor * cos(x))) * exp(sqrt(kappa * kappa + motor * motor + 2.0 * kappa * motor * cos(x)) - kappa - motor) / scale, a, b)

# Phi of SI Eq. S2: the concentration whose Fisher information
# kappa I1(kappa) / I0(kappa) is J, by Newton steps from a starting point
# above the root.
define concentration(information : Real) : Real !{} =
    let steps = for t : Fin 60. t
    let start = max(information, sqrt(2.0 * information))
    if information == 0.0 then
        return 0.0
    else
        return fold(steps, start, k -> t -> k - (k * i1e(k) / i0e(k) - information) / (k * (1.0 - (i1e(k) / i0e(k)) * (i1e(k) / i0e(k)))))

# A report bin drawn from one of two component laws over the bins, the
# first with probability q.
program two_component(q : Real, first : Real[Fin 8], second : Real[Fin 8], bin : Int) : Trial -> Trial
    let weights = [1.0 - q, q]
    marginalize z : Component <- Categorical(probs=weights)
        let law = select(z == 1, first, second)
        observe bin <- Categorical(probs=law)
    return bin

define weighed(q : Real, first : Real[Fin 8], second : Real[Fin 8], bin : Int) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        two_component(q, first, second, bin)

define component_mass(q : Real, first : Real[Fin 8], second : Real[Fin 8], bin : Int) : Real !{} =
    let run <- weighed(q, first, second, bin)
    return exp(run[1])

define uniform() : Real[Fin 8] !{} =
    return for b : Fin 8. 0.125

# The law of the report bin of a probed item in a display of a given size.
signature ReportLaw
    define mass(items : Int, bin : Int) : Real !{}

# Zhang and Luck (2008): the probed item is in memory with probability .7
# and then reported with von Mises error of concentration 8; otherwise the
# report is uniform.
module SlotsOnly : ReportLaw
    export define mass(items : Int, bin : Int) : Real !{} =
        let stored <- traverse(for b : Fin 8. b, b -> von_mises_mass(8.0, b))
        let guess <- uniform()
        component_mass(0.7, stored, guess, bin)

test "bin masses of the mixture against independent quadrature" [numbers=float64] =
    expect SlotsOnly.mass(3, 0) == 0.037500199545553420747 within 1e-12
    expect SlotsOnly.mass(3, 3) == 0.37576172218804972714 within 1e-12
    expect SlotsOnly.mass(3, 2) == 0.049205091732945117127 within 1e-12

# van den Berg et al. (2012), slots plus averaging with K = 3, J1 = 4 and
# motor concentration 20. S chunks give precision S J1 (SI Eq. S7). With
# more items than slots, the probed item holds one chunk with probability
# K / N and is otherwise guessed; with fewer, it holds floor(K / N) + 1
# chunks with probability (K mod N) / N and floor(K / N) otherwise.
define capacity() : Int !{} =
    return 3

define unit() : Real !{} =
    return 4.0

define motor() : Real !{} =
    return 20.0

define chunk_law(chunks : Real) : Real[Fin 8] !{} =
    let j <- unit()
    let m <- motor()
    let k <- concentration(chunks * j)
    traverse(for b : Fin 8. b, b -> noisy_mass(k, m, b))

module SlotsAveraging : ReportLaw
    export define mass(items : Int, bin : Int) : Real !{} =
        let slots <- capacity()
        let low = floor(real(slots) / real(items))
        let one <- chunk_law(1.0)
        let more <- chunk_law(low + 1.0)
        let fewer <- chunk_law(max(low, 1.0))
        let guess <- uniform()
        let crowded = items > slots
        let q = select(crowded, real(slots) / real(items), real(slots % items) / real(items))
        component_mass(q, select(crowded, one, more), select(crowded, guess, fewer), bin)

test "Phi inverts the Fisher information of a von Mises measurement" [numbers=float64] =
    expect concentration(4.0) == 4.5380364195550622755 within 1e-12
    expect concentration(8.0) == 8.5168330529283640433 within 1e-12

test "slots plus averaging over bins against a numerical convolution" [numbers=float64] =
    expect SlotsAveraging.mass(2, 0) == 0.000082580671190159776066 within 1e-12
    expect SlotsAveraging.mass(2, 4) == 0.44680024214911145946 within 1e-12
    expect SlotsAveraging.mass(6, 0) == 0.062582417622795114583 within 1e-12
    expect SlotsAveraging.mass(6, 4) == 0.27480966208397895309 within 1e-12
    expect SlotsAveraging.mass(4, 0) == 0.031373626434192671874 within 1e-12
    expect SlotsAveraging.mass(4, 3) == 0.34971449312596842963 within 1e-12

# Variable precision (SI Eqs. S8 and S15): the precision of the probed item
# is drawn from a gamma law with mean 4 and scale 1, and the report adds
# motor noise of concentration 20.
distribution Precision(mean : Real, scale : Real) [mean=positive, scale=positive] : Real
    define log_density(j : Real) : Real !{} =
        return weight_value(log_prob(Gamma(concentration=mean / scale, rate=1.0 / scale), j))
    define log_cdf(j : Real) : Real !{} =
        return log(gammainc(mean / scale, j / scale))
    define log_ccdf(j : Real) : Real !{} =
        return log(1.0 - gammainc(mean / scale, j / scale))

define precise_mass(j : Real, bin : Int) : Real !{} =
    let k <- concentration(j)
    let m <- motor()
    noisy_mass(k, m, bin)

define panel(bin : Int, low : Real, high : Real) : Real !{} =
    let rule = gauss_legendre(size=32)
    let half = 0.5 * (high - low)
    let nodes = half * rule.nodes + 0.5 * (low + high)
    let densities <- traverse(nodes, j -> Precision.log_density(4.0, 1.0, j))
    let masses <- traverse(nodes, j -> precise_mass(j, bin))
    return half * sum(rule.weights * exp(densities) * masses)

# The report law integrated over precision on [0, 40]; the omitted tail has
# gamma probability below 5e-14.
define variable_mass(bin : Int) : Real !{} =
    let edges = [0.0, 2.0, 4.0, 8.0, 16.0, 40.0]
    let parts <- traverse(for i : Fin 5. i, i -> panel(bin, edges[i], edges[i + 1]))
    return sum(parts)

define probability_below(j : Real) : Real !{} =
    if j == 0.0 then
        return 0.0
    else
        let l <- Precision.log_cdf(4.0, 1.0, j)
        return exp(l)

define cell_probability(cell : Int) : Real !{} =
    let high <- probability_below(2.0 * real(cell) + 2.0)
    let low <- probability_below(2.0 * real(cell))
    return high - low

# The approximation by ten cells of width 2 on [0, 20], each at its midpoint
# with its gamma probability; the tail beyond 20 is dropped. Categorical
# normalizes the cell probabilities, so the program draws the cell given a
# precision below 20, and the mass is that conditional law times P(J < 20).
program cell_report(cells : Real[Fin 10], laws : Real[Fin 10, Fin 8], bin : Int) : Trial -> Trial
    marginalize c : Cell <- Categorical(probs=cells)
        let law = laws[c]
        observe bin <- Categorical(probs=law)
    return bin

define cell_mass(bin : Int) : Real !{} =
    let cells <- traverse(for c : Fin 10. c, c -> cell_probability(c))
    let laws <- traverse(for c : Fin 10. c, c -> cell_law(c))
    let run <- cell_weighed(cells, laws, bin)
    let kept <- probability_below(20.0)
    return kept * exp(run[1])

define cell_law(c : Int) : Real[Fin 8] !{} =
    traverse(for b : Fin 8. b, b -> precise_mass(2.0 * real(c) + 1.0, b))

define cell_weighed(cells : Real[Fin 10], laws : Real[Fin 10, Fin 8], bin : Int) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        cell_report(cells, laws, bin)

# The error bound of the audit: each cell's probability times the
# oscillation of the bin mass over the cell, plus the dropped tail. The bin
# masses of bins 0 and 3 are monotone in the precision.
define cell_bound(bin : Int) : Real !{} =
    let swings <- traverse(for c : Fin 10. c, c -> cell_swing(bin, c))
    let below <- probability_below(20.0)
    return sum(swings) + 1.0 - below

define cell_swing(bin : Int, cell : Int) : Real !{} =
    let p <- cell_probability(cell)
    let high <- precise_mass(2.0 * real(cell) + 2.0, bin)
    let low <- precise_mass(2.0 * real(cell), bin)
    return p * abs(high - low)

# How far the cell approximation's error exceeds the bound.
define cell_excess(bin : Int) : Real !{} =
    let exact <- variable_mass(bin)
    let approximate <- cell_mass(bin)
    let bound <- cell_bound(bin)
    return abs(exact - approximate) - bound

test "the variable-precision report law against an independent integral over precision" [numbers=float64] =
    expect variable_mass(0) == 0.0020182832965186793686 within 1e-12
    expect variable_mass(3) == 0.40969932329721424316 within 1e-12

test "the cell approximation stays within the audit's bound" [numbers=float64] =
    expect cell_mass(0) == 0.0028959223115791984623 within 1e-12
    expect cell_mass(3) == 0.40695575945588319285 within 1e-12
    expect cell_excess(0) <= 0.0
    expect cell_excess(3) <= 0.0

# Change localization, SI Eqs. S17 and S18: three locations with their
# concentrations and the measurements of the two displays.
define localization(location : Int) : Real !{} =
    let kappa = [2.0, 5.0, 9.0]
    let first = [0.3, -1.1, 2.0]
    let second = [0.9, -1.0, 2.2]
    let ratio = for l : Fin 3. i0e(kappa[l]) * i0e(kappa[l]) * exp(2.0 * kappa[l] - kappa[l] * sqrt(2.0 + 2.0 * cos(first[l] - second[l]))) / i0e(kappa[l] * sqrt(2.0 + 2.0 * cos(first[l] - second[l])))
    let posterior <- C.Ratio.probabilities[3](ratio, 1.0)
    return posterior[location]

test "the posterior over the changed location against a numerical integral" [numbers=float64] =
    expect localization(0) == 0.52942388833934250924 within 1e-12
    expect localization(1) == 0.26332387559479231901 within 1e-12
    expect localization(2) == 0.20725223606586517175 within 1e-12
```
