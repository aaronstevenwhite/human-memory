---
title: "Rehearsal buffers and continuous report"
description: "The buffer experiments of Atkinson and Shiffrin (1968) as weighted relations over explicit buffers, and the report laws of Zhang and Luck (2008) and van den Berg et al. (2012), each checked against an independent route."
---

## Atkinson and Shiffrin 1968

In Experiment 1, the state consists of an $r$-slot buffer that holds the current stimulus-response tokens and a scalar LTS trace for each current pairing. A cue is tested before its replacement pairing is studied. A study token whose cue is already in the buffer replaces that cue's old pairing with probability one. Otherwise, the buffer is left unchanged with probability $1-\alpha$, and each resident is replaced with probability $\alpha/r$.

At lag zero, the most recent pairing is directly available from STS, and at other lags a resident pairing gives the correct response. An item evicted after $j$ trials in the buffer and tested at lag $i\ge j$ has strength $u=j\theta\tau^{i-j}$, where $\theta$ is the transfer per trial and $\tau$ is the retention per trial after eviction. A pairing that was never admitted has $u=0$. A recovery attempt on the LTS trace succeeds with probability $1-e^{-u}$, and after a miss the participant guesses correctly with probability $g=1/26$. The split between successful retrieval and guessing matters in Experiment 3 ([Atkinson and Shiffrin, 1968, §IV.A, pp. 127–130 and §IV.C, pp. 142–146](https://doi.org/10.1016/S0079-7421%2808%2960422-3)).

The lag curve follows from three assumptions: (i) the buffer is full; (ii) the target cue is uniform over a stimulus set of size $s$ and independent of the buffer's contents at study; and (iii) the cues drawn thereafter are independent and uniform. Conditioning on lag $i$ excludes the target cue during the $i$ intervening trials. The probability that the target is admitted is then $\eta=r/s+(1-r/s)\alpha$, and while the target is resident, each intervening cue evicts it with the constant probability $h=\alpha(s-r)/(r(s-1))$.

Thus the three kinds of history (absent from the buffer after study, evicted at trial $j=1,\ldots,i$, and still resident at test) have probabilities $1-\eta$, $\eta(1-h)^{j-1}h$, and $\eta(1-h)^i$, which is the mixture over residence times that the chapter prints. The transition on the full buffer state also handles intervening schedules in which the cues are all the same or all different, for which the scalar $h$ need not apply.

Experiment 2 admits each newly presented pairing with probability $\alpha$ and uses uniform replacement even if the preceding test makes a resident useless. Its unconditional lag curve after the buffer is full thus has $\eta=\alpha$ and $h=\alpha/r$, and so the size of the active stimulus set drops out. Composing the branches preserves correctness under the supplied sequence of tests and studies. The identity of the word or letter given on an erroneous guess requires an explicit law of guessing, which the chapter does not state ([Atkinson and Shiffrin, 1968, §§IV.A–B, Figs. 4–9](https://doi.org/10.1016/S0079-7421%2808%2960422-3)).

Experiment 3 keeps the same pairing across the reinforcements assigned to it. The trace for that pairing persists across visits, gains $\theta$ for each trial in the buffer, and is multiplied by $\tau$ on each later trial outside it. A repeated pairing that is outside the buffer and was just retrieved from LTS bypasses admission, while a correct guess leaves the usual admission probability $\alpha$.

Conditional on the schedule of reinforcements and trials, branching on the outcome of retrieval before the buffer is updated preserves the joint correctness of successive tests, including the contrasts of spacing by lag. It leaves unexplained the intrusions of an old pairing and the crossover between successes and errors in Fig. 16.

Experiment 4 requires a buffer ordered by recency. In the overt regime, every item is admitted, and the resident of rank $k$ from oldest to newest is evicted with probability $\delta(1-\delta)^{k-1}/[1-(1-\delta)^r]$. The covert regime uses the admission probability $\alpha$ and the uniform limit of that law as $\delta\to0$. The chapter leaves implicit how ranks are kept when a cue already in the buffer has its pairing replaced, and so a translation must adopt the same convention as its comparison when conditioning on later evictions that depend on rank ([Atkinson and Shiffrin, 1968, §§IV.C–D, Figs. 11–20](https://doi.org/10.1016/S0079-7421%2808%2960422-3)).

```qvr
import std.weights as Weights
import std.data as D
import std.math as M
import std.quadrature as Q
import std.strings as S
import memory_mechanisms.choice as C
import memory_mechanisms.rehearsal as B

object Trial : FinSet 1
object Component : FinSet 2
object Cell : FinSet 10
object Kind : FinSet 10
object Outcome : FinSet 2

object Event : {study, trial, T, a, b, c, d, e}
object Mark : {admitted, absent, held, evicted, out}

signature Cues
    alphabet Cue

signature Schedule
    alphabet Symbol

# Each vector lists the residents from oldest to newest. T names the cue
# to be tested. The k places use the first k entries of a displacement
# law of width ranks. The input can name the intervening cue or leave
# the relation to sum over the cues other than T.
module Buffers(A : Cues, E : Schedule)
    export relation seats[k : Nat, ranks : Nat] [algebra=markov]
        input E.Symbol
        output Mark
        state pre[x : A.Cue[Fin k]], post[x : A.Cue[Fin k]]
        for x : A.Cue[Fin k] when distinct(x) == 1
            initial pre[x] [weight=start]
            final post[x] [weight=1.0]
            for t : A.Cue when t == T && contains(x, t) == 1
                arc pre[x] -> post[x] [labels=(study, admitted), weight=1.0]
                for event : E.Symbol when event == restudy
                    arc post[x] -> post[x] [labels=(event, admitted), weight=1.0]
                for event : E.Symbol when event == known
                    arc post[x] -> post[x] [labels=(event, admitted), weight=1.0]
            for t : A.Cue when t == T && contains(x, t) == 0
                arc pre[x] -> post[x] [labels=(study, absent), weight=skip]
                for event : E.Symbol when event == restudy
                    arc post[x] -> post[x] [labels=(event, absent), weight=skip]
                for event : E.Symbol when event == known
                    arc post[x] -> post[x] [labels=(event, absent), weight=1.0]
                for i : 0..ranks when i < k
                    arc pre[x] -> post[snoc(remove_at(x, i), t)] [labels=(study, admitted), weight=admit[i]]
                    for event : E.Symbol when event == restudy
                        arc post[x] -> post[snoc(remove_at(x, i), t)] [labels=(event, admitted), weight=admit[i]]
            for z : A.Cue when z != T && contains(x, T) == 1 && contains(x, z) == 1
                arc post[x] -> post[x] [labels=(trial, held), weight=hit]
                for cue : E.Symbol when cue == z
                    arc post[x] -> post[x] [labels=(cue, held), weight=1.0]
            for z : A.Cue when z != T && contains(x, T) == 1 && contains(x, z) == 0
                arc post[x] -> post[x] [labels=(trial, held), weight=miss]
                for cue : E.Symbol when cue == z
                    arc post[x] -> post[x] [labels=(cue, held), weight=skip]
                for i : 0..ranks when i < k && x[i] != T
                    arc post[x] -> post[snoc(remove_at(x, i), z)] [labels=(trial, held), weight=replace[i]]
                    for cue : E.Symbol when cue == z
                        arc post[x] -> post[snoc(remove_at(x, i), z)] [labels=(cue, held), weight=admit[i]]
            for z : A.Cue when z != T && contains(x, T) == 0 && contains(x, z) == 1
                arc post[x] -> post[x] [labels=(trial, out), weight=hit]
                for cue : E.Symbol when cue == z
                    arc post[x] -> post[x] [labels=(cue, out), weight=1.0]
            for z : A.Cue when z != T && contains(x, T) == 0 && contains(x, z) == 0
                arc post[x] -> post[x] [labels=(trial, out), weight=miss]
                for cue : E.Symbol when cue == z
                    arc post[x] -> post[x] [labels=(cue, out), weight=skip]
                for i : 0..ranks when i < k && x[i] != T
                    arc post[x] -> post[snoc(remove_at(x, i), z)] [labels=(trial, out), weight=replace[i]]
                    for cue : E.Symbol when cue == z
                        arc post[x] -> post[snoc(remove_at(x, i), z)] [labels=(cue, out), weight=admit[i]]
            for z : A.Cue when z != T && contains(x, z) == 0
                for i : 0..ranks when i < k && x[i] == T
                    arc post[x] -> post[snoc(remove_at(x, i), z)] [labels=(trial, evicted), weight=replace[i]]
                    for cue : E.Symbol when cue == z
                        arc post[x] -> post[snoc(remove_at(x, i), z)] [labels=(cue, evicted), weight=admit[i]]

module SixCues
    export object Cue : {T, a, b, c, d, e}

module EightCues
    export object Cue : {T, a, b, c, d, e, f, g}

module NamedTrials
    export object Symbol : {study, trial, T, a, b, c, d, e}

module Restudies
    export object Symbol : {study, trial, restudy, known}

module Named = Buffers(SixCues, NamedTrials)
module Six = Buffers(SixCues, Restudies)
module Eight = Buffers(EightCues, Restudies)
relation pairs = Named.seats[2, 3]
relation triples = Six.seats[3, 3]
relation repeats = Eight.seats[3, 3]

# With all stimuli different, the position of the target suffices.
# Removing an older resident moves the target one place toward the front.
relation different[k : Nat] [algebra=markov]
    input Event
    output Mark
    state start, absent, at[j : 0..k]
    initial start [weight=1.0]
    arc start -> at[k - 1] [labels=(study, admitted), weight=enter]
    arc start -> absent [labels=(study, absent), weight=skip]
    arc absent -> absent [labels=(trial, out), weight=1.0]
    final absent [weight=1.0]
    for j : 0..k
        final at[j] [weight=1.0]
        arc at[j] -> at[j] [labels=(trial, held), weight=skip]
        arc at[j] -> absent [labels=(trial, evicted), weight=evict]
        for i : 0..k when i < j
            arc at[j] -> at[j - 1] [labels=(trial, held), weight=evict]
        for i : 0..k when i > j
            arc at[j] -> at[j] [labels=(trial, held), weight=evict]

relation slots = different[2]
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
            return {alpha = 0.52, theta = 0.17, tau = 0.90, size = 2.0, cues = 6.0, delta = 0.0}
        Covert =>
            return {alpha = 0.58, theta = 0.97, tau = 0.90, size = 3.0, cues = 6.0, delta = 0.0}

define overt() : Design !{} =
    return {alpha = 1.0, theta = 0.97, tau = 0.90, size = 3.0, cues = 6.0, delta = 0.63}

define guess() : Real !{} =
    return 1.0 / 26.0

signature LagCurve
    define accuracy(e : Uniform, lag : Int) : Real !{}

# The fate of the target is drawn from its law, indexed as `fate` reads it
# (0 absent, j in 1..lag evicted on trial j, lag + 1 resident), and summed
# out, and so is whether the pairing is retrieved from LTS. The answer is
# observed: correct for a resident or retrieved pairing, and otherwise a
# guess. A latent ranges over a
# declared finite set or a static extent of integers, not over a variant
# type such as the fates, so the fate is drawn as its index and decoded.
program tested(p : Design, fates : Real[Fin 10], lag : Int, answer : Fin 2) : Trial -> Int
    marginalize kind : Kind <- Categorical(probs=fates)
        let target <- fate(int(kind), lag)
        let retrieval <- retrieved_at(p, target, lag)
        let guessing <- guessed_at(target)
        let recall = [1.0 - retrieval, retrieval]
        marginalize known : Outcome <- Categorical(probs=recall)
            let c = select(int(known) == 1, 1.0, guessing)
            let outcome = [1.0 - c, c]
            observe answer <- Categorical(probs=outcome)
    let result = int(answer)
    return result

define weigh_tested(p : Design, fates : Real[Fin 10], lag : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        tested(p, fates, lag, 1)

define accuracy_under(p : Design, fates : Real[Fin 10], lag : Int) : Real !{} =
    let run <- weigh_tested(p, fates, lag)
    return exp(weight_value(run[1]))

# The published mixture over residence times: absent with 1 - eta, evicted
# on trial j with eta (1 - h)^(j - 1) h, resident at test with
# eta (1 - h)^lag.
module Mixture : LagCurve
    export define accuracy(e : Uniform, lag : Int) : Real !{} =
        let p <- design(e)
        let rates <- residence(e)
        let eta = rates[0]
        let h = rates[1]
        let fates = for k : Fin 10. select(k == 0, 1.0 - eta, select(int(k) <= lag, eta * exp(real(int(k) - 1) * log(1.0 - h)) * h, select(int(k) == lag + 1, eta * exp(real(lag) * log(1.0 - h)), 0.0)))
        accuracy_under(p, fates, lag)
    define residence(e : Uniform) : Real[Fin 2] !{} =
        let p <- design(e)
        case e
            AllDifferent =>
                return [p.alpha, p.alpha / p.size]
            Repaired =>
                return [p.size / p.cues + (1.0 - p.size / p.cues) * p.alpha, p.alpha * (p.cues - p.size) / (p.size * (p.cues - 1.0))]
            Covert =>
                return [p.size / p.cues + (1.0 - p.size / p.cues) * p.alpha, p.alpha * (p.cues - p.size) / (p.size * (p.cues - 1.0))]

# The fate of the target over `lag` intervening trials: never admitted,
# evicted on intervening trial j in 1..lag, or resident at the test.
family Fate : Type = <absent, evicted : Int, resident>

# The fates in the order the sums run through them: index 0 is absent,
# index j in 1..lag evicted on trial j, and index lag + 1 resident.
define fate(index : Int, lag : Int) : Fate !{} =
    if index == 0 then
        let none : Fate = <absent>
        return none
    else
        if index > lag then
            let kept : Fate = <resident>
            return kept
        else
            let left : Fate = <evicted = index>
            return left

define stays(target : Fate) : Bool !{} =
    case target
        resident =>
            let kept = true
            return kept
        absent =>
            let gone = false
            return gone
        evicted(j) =>
            let gone = false
            return gone

define never_admitted(target : Fate) : Bool !{} =
    case target
        absent =>
            let never = true
            return never
        resident =>
            let entered = false
            return entered
        evicted(j) =>
            let entered = false
            return entered

# The marks a fate leaves on the output tape of a buffer relation.
define marks(target : Fate, lag : Int) : D.List[String] !{} =
    case target
        absent =>
            let outs <- D.replicate(lag, "out")
            return D.Cons("absent", outs)
        resident =>
            let helds <- D.replicate(lag, "held")
            return D.Cons("admitted", helds)
        evicted(j) =>
            let helds <- D.replicate(j - 1, "held")
            let outs <- D.replicate(lag - j, "out")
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
define strength(p : Design, start : Real, target : Fate, lag : Int) : Real !{} =
    let trials = for t : Fin 8. int(t)
    fold(trials, start, u -> t -> step(p, u, target, lag, t))

# Trial t of a fate: the target is out of the buffer after its eviction
# (and throughout when it was never admitted), held before the evicting
# trial or throughout when resident, and leaves on the evicting trial itself.
define step(p : Design, u : Real, target : Fate, lag : Int, trial : Int) : Real !{} =
    case target
        absent =>
            return select(trial >= lag, u, p.tau * u)
        resident =>
            return select(trial >= lag, u, u + p.theta)
        evicted(j) =>
            let out = trial >= j
            let held = trial < j - 1
            return select(trial >= lag, u, select(out, p.tau * u, select(held, u + p.theta, u)))

define admitted(p : Design, target : Fate) : Real !{} =
    case target
        absent =>
            let none = 0.0
            return none
        resident =>
            return p.theta
        evicted(j) =>
            return p.theta

# The probability that the pairing is retrieved from LTS at the test: zero
# for a resident pairing, which needs no retrieval.
define retrieved_at(p : Design, target : Fate, lag : Int) : Real !{} =
    let start <- admitted(p, target)
    let u <- strength(p, start, target, lag)
    let held <- stays(target)
    return select(held, 0.0, 1.0 - exp(-u))

# The probability of a correct answer without a retrieval: certain for a
# resident pairing, and otherwise a guess.
define guessed_at(target : Fate) : Real !{} =
    let held <- stays(target)
    let g <- guess()
    return select(held, 1.0, g)

# The displacement laws of the buffer: each of the two residents with
# probability 1/2 in Experiments 1 and 2, and by rank in Experiment 4, whose
# covert regime with delta zero is the uniform law.
define uniform_law(p : Design, places : Int) : Real[Fin 3] !{} =
    let b : B.Uniform.Params = {capacity = places, admission = p.alpha}
    B.Uniform.displacement[3](b, places)

define pairs_weights(p : Design) : pairs.Weights !{} =
    let draw = 1.0 / (p.cues - 1.0)
    let e <- uniform_law(p, 2)
    let entries = p.alpha * e
    return {start = 1.0 / 30.0, skip = 1.0 - p.alpha, admit = entries, hit = draw, miss = draw * (1.0 - p.alpha), replace = draw * entries}

define ranks(p : Design) : Real[Fin 3] !{} =
    if p.delta == 0.0 then
        uniform_law(p, 3)
    else
        let b : B.Ranked.Params = {capacity = 3, admission = p.alpha, delta = p.delta}
        B.Ranked.displacement[3](b, 3)

define triples_weights(p : Design) : triples.Weights !{} =
    let draw = 1.0 / (p.cues - 1.0)
    let e <- ranks(p)
    let entries = p.alpha * e
    return {start = 1.0 / 120.0, skip = 1.0 - p.alpha, admit = entries, hit = draw, miss = draw * (1.0 - p.alpha), replace = draw * entries}

define history(e : Uniform, target : Fate, lag : Int) : Real !{} =
    let p <- design(e)
    let lim <- S.limits()
    let said <- events(lag)
    let heard <- marks(target, lag)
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

# The law of the fate that the explicit buffer gives: the weight of the
# marks that each fate leaves on the output tape.
define buffer_fates(e : Uniform, lag : Int) : Real[Fin 10] !{} =
    traverse(for k : Fin 10. int(k), k -> weight(k))
where
    define weight(kind : Int) : Real !{} =
        if kind > lag + 1 then
            return 0.0
        else
            let target <- fate(int(kind), lag)
            history(e, target, lag)

module Buffer : LagCurve
    export define accuracy(e : Uniform, lag : Int) : Real !{} =
        let p <- design(e)
        let fates <- buffer_fates(e, lag)
        accuracy_under(p, fates, lag)

define buffer_total(e : Uniform, lag : Int) : Real !{} =
    let fates <- buffer_fates(e, lag)
    return sum(fates)

define overt_fates(lag : Int) : Real[Fin 10] !{} =
    let p <- overt()
    let lim <- S.limits()
    let w <- triples_weights(p)
    let said <- events(lag)
    let i <- triples.tape0_symbols(said)
    traverse(for k : Fin 10. int(k), k -> weight(i, w, lim, k))
where
    define weight(i : triples.Tape0, w : triples.Weights, lim : S.Limits, kind : Int) : Real !{} =
        if kind > lag + 1 then
            return 0.0
        else
            let target <- fate(int(kind), lag)
            let heard <- marks(target, lag)
            let o <- triples.tape1_symbols(heard)
            triples.weight(i, o, w, lim)

define overt_accuracy(lag : Int) : Real !{} =
    let p <- overt()
    let fates <- overt_fates(lag)
    accuracy_under(p, fates, lag)

define same_fates(lag : Int) : Real[Fin 10] !{} =
    let p <- design(Repaired)
    let lim <- S.limits()
    let w <- pairs_weights(p)
    let said <- schedule("a", lag)
    let i <- pairs.tape0_symbols(said)
    traverse(for k : Fin 10. int(k), k -> weight(i, w, lim, k))
where
    define weight(i : pairs.Tape0, w : pairs.Weights, lim : S.Limits, kind : Int) : Real !{} =
        if kind > lag + 1 then
            return 0.0
        else
            let target <- fate(int(kind), lag)
            let heard <- marks(target, lag)
            let o <- pairs.tape1_symbols(heard)
            pairs.weight(i, o, w, lim)

define all_same(lag : Int) : Real !{} =
    let p <- design(Repaired)
    let fates <- same_fates(lag)
    accuracy_under(p, fates, lag)

# The total weight of the fates of each buffer.
define fate_totals(lag : Int) : Real[Fin 3] !{} =
    let overt_law <- overt_fates(lag)
    let same_law <- same_fates(lag)
    let covert <- buffer_total(Covert, lag)
    return [sum(overt_law), sum(same_law), covert]

property "the explicit buffer gives the published mixture over residence times" [numbers=float64] forall (e : Uniform, lag : Int in [1, 2, 3, 4, 5, 6, 7, 8]) =
    expect Buffer.accuracy(e, lag) == Mixture.accuracy(e, lag) within 1e-12

# The program draws the fate of the item from this law, so the fates of each
# buffer must have total weight one for the accuracy to be the buffer's.
property "the fates of each explicit buffer have total weight one" [numbers=float64] forall (e : Uniform, lag : Int in [1, 2, 4, 8]) =
    expect buffer_total(e, lag) == 1.0 within 1e-12
    expect fate_totals(lag) == [1.0, 1.0, 1.0] within 1e-12

# The values of these tests come from checks/test_short_term_references.py,
# which enumerates every buffer explicitly and checks them here. The
# chapter draws its predicted lag curves without printing them.
test "the lag curves of Experiments 1, 2 and 4 against an independent enumeration" [numbers=float64] =
    expect Mixture.accuracy(Repaired, 1) == 0.54931587487718708 within 1e-12
    expect Mixture.accuracy(Repaired, 2) == 0.51387003692107396 within 1e-12
    expect Mixture.accuracy(Repaired, 4) == 0.475284102859406 within 1e-12
    expect Mixture.accuracy(AllDifferent, 1) == 0.42878511230400858 within 1e-12
    expect Mixture.accuracy(AllDifferent, 2) == 0.35843236957629421 within 1e-12
    expect Mixture.accuracy(AllDifferent, 4) == 0.27889958455626649 within 1e-12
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
    let entries = p.alpha * [1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0]
    return {start = 1.0 / 336.0, skip = 1.0 - p.alpha, admit = entries, hit = draw, miss = draw * (1.0 - p.alpha), replace = draw * entries}

# The two tests of one pairing studied, tested after `first` trials,
# restudied, and tested after `second` more. The fate before the first test
# is drawn, then whether the pairing is retrieved from LTS at that test,
# which decides whether the restudy finds it known, and then the fate after
# the restudy, from the weight of the whole tape given the first fate, and
# whether it is retrieved at the second test. With
# `joint`, the first test must also be correct; otherwise its outcome is not
# observed, which is a law of probability one.
program two_tests(firsts : Real[Fin 10], retrieval : Real[Fin 10], guessing : Real[Fin 2, Fin 10], paths : Real[Fin 2, Fin 10, Fin 10], seconds : Real[Fin 10, Fin 10], joint : Bool, first_answer : Fin 2, second_answer : Fin 2) : Trial -> Int
    marginalize k1 : Kind <- Categorical(probs=firsts)
        let recall = [1.0 - retrieval[k1], retrieval[k1]]
        marginalize known : Outcome <- Categorical(probs=recall)
            let right = select(int(known) == 1 || not joint, 1.0, guessing[0, k1])
            let first = [1.0 - right, right]
            observe first_answer <- Categorical(probs=first)
            let row = normalize(paths[known, k1])
            marginalize k2 : Kind <- Categorical(probs=row)
                let again = [1.0 - seconds[k1, k2], seconds[k1, k2]]
                marginalize found : Outcome <- Categorical(probs=again)
                    let c = select(int(found) == 1, 1.0, guessing[1, k2])
                    let second = [1.0 - c, c]
                    observe second_answer <- Categorical(probs=second)
    let result = int(second_answer)
    return result

define weigh_two(firsts : Real[Fin 10], retrieval : Real[Fin 10], guessing : Real[Fin 2, Fin 10], paths : Real[Fin 2, Fin 10, Fin 10], seconds : Real[Fin 10, Fin 10], joint : Bool) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        two_tests(firsts, retrieval, guessing, paths, seconds, joint, 1, 1)

# The strength after the first segment of each first fate.
define first_strength(p : Design, first : Int, k1 : Int) : Real !{} =
    let earlier <- fate(k1, first)
    let start <- admitted(p, earlier)
    strength(p, start, earlier, first)

# The input symbol of the restudy: `known` for a pairing just retrieved
# from LTS, which is not entered, and `restudy` otherwise.
define restudy_symbol(mode : Int) : String !{} =
    if mode == 1 then
        return "known"
    else
        return "restudy"

# The weight of the whole tape for a pair of fates, with the restudy found
# known (mode 1) or not (mode 0).
define path(k1 : Int, k2 : Int, first : Int, second : Int, mode : Int) : Real !{} =
    if k1 > first + 1 || k2 > second + 1 then
        return 0.0
    else
        let p <- repeated()
        let lim <- S.limits()
        let w <- repeats_weights(p)
        let before <- schedule("trial", first)
        let after <- D.replicate(second, "trial")
        let restudy <- restudy_symbol(mode)
        let said <- D.append(before, D.Cons(restudy, after))
        let earlier <- fate(k1, first)
        let later <- fate(k2, second)
        let early <- marks(earlier, first)
        let late <- marks(later, second)
        let heard <- D.append(early, late)
        let i <- repeats.tape0_symbols(said)
        let o <- repeats.tape1_symbols(heard)
        repeats.weight(i, o, w, lim)

# The probability that the pairing is retrieved from LTS at the second test
# for a pair of fates. It does not depend on whether the restudy found the
# pairing known: that changes only the weight of the tape, which `path` gives.
define second_retrieved(k1 : Int, k2 : Int, first : Int, second : Int) : Real !{} =
    let p <- repeated()
    let u <- first_strength(p, first, k1)
    let later <- fate(k2, second)
    let missed <- never_admitted(later)
    let restudied = select(missed, p.tau * u, u + p.theta)
    let v <- strength(p, restudied, later, second)
    let held <- stays(later)
    return select(held, 0.0, 1.0 - exp(-v))

define second_test(first : Int, second : Int, joint : Bool) : Real !{} =
    let p <- repeated()
    let paths <- traverse(for m : Fin 2. int(m), m -> tape(m))
    let seconds <- outcomes()
    let firsts = for k1 : Fin 10. sum(paths[0, k1])
    let retrieval <- traverse(for k1 : Fin 10. int(k1), k1 -> retrieved(k1))
    let guessing <- traverse([first, second], lag -> traverse(for k : Fin 10. int(k), k -> guessed(k, lag)))
    let run <- weigh_two(firsts, retrieval, guessing, paths, seconds, joint)
    return exp(weight_value(run[1]))
where
    define tape(mode : Int) : Real[Fin 10, Fin 10] !{} =
        traverse(for k1 : Fin 10. int(k1), k1 -> traverse(for k2 : Fin 10. int(k2), k2 -> path(k1, k2, first, second, mode)))
    define outcomes() : Real[Fin 10, Fin 10] !{} =
        traverse(for k1 : Fin 10. int(k1), k1 -> traverse(for k2 : Fin 10. int(k2), k2 -> second_retrieved(k1, k2, first, second)))
    define retrieved(k1 : Int) : Real !{} =
        let p <- repeated()
        let target <- fate(k1, first)
        retrieved_at(p, target, first)
    define guessed(kind : Int, lag : Int) : Real !{} =
        let target <- fate(kind, lag)
        guessed_at(target)

test "two tests of a repeated pairing in Experiment 3 against an independent enumeration" [numbers=float64] =
    expect second_test(1, 1, false) == 0.87659107274221474 within 1e-12
    expect second_test(1, 1, true) == 0.7144762764490128 within 1e-12
    expect second_test(2, 1, false) == 0.85679701766083741 within 1e-12
    expect second_test(4, 1, false) == 0.82899359951631917 within 1e-12
    expect second_test(2, 2, true) == 0.66895083473879179 within 1e-12
```

## Zhang and Luck 2008 and van den Berg et al. 2012

The variable-precision model (VP) of [van den Berg et al. (2012)](https://doi.org/10.1073/pnas.1117465109) draws an independent precision $J_i$ for each item at a given set size $N$. In the delayed-estimation version, $J_i\sim\mathrm{Gamma}(\bar J/\tau,\tau)$ in shape-scale notation, where $\bar J=J_1 N^{-\alpha}$. The measurement follows a von Mises law whose concentration $\kappa$ satisfies $J=\kappa I_1(\kappa)/I_0(\kappa)$, and the response adds independent circular motor error. If $G_B(\kappa)$ is the integral of the resulting circular convolution over the response bin $B$, and $F_N$ is the distribution of precision at set size $N$, then the probability of a response in $B$ is the following mixture over precisions.

$$
p_B=\int G_B(\kappa(J))\,dF_N(J).
$$

A finite readout with these integrated bin probabilities represents the response law exactly. The item-limit (IL) and slots-plus-averaging (SA) comparison models in the supporting information have finitely many conditional precisions at a fixed set size. For those models, one finite branch per precision, together with a uniform branch for an unencoded item where the model specifies one, preserves the law over bins given exact integrals for each component. The slots-and-averaging mixture of [Zhang and Luck (2008)](https://doi.org/10.1038/nature06860), which the coverage table lists as a law of the observation alone, remains tied to its own model of the report ([van den Berg et al., 2012, SI S1–S15](https://doi.org/10.1073/pnas.1117465109); [Zhang and Luck, 2008](https://doi.org/10.1038/nature06860)).

A quadrature $\sum_i w_iG_B(\kappa_i)$ with nonnegative weights approximates VP. If each node represents a cell of values of $J$, with weight equal to the true probability of that cell, then the error is bounded by the oscillation of $G_B\circ\kappa$ on the cells, weighted by their probabilities, and any omitted tail contributes at most its probability.

The change-localization experiment has a different observer. With the two noisy displays and the precision at each location held fixed, the uniform prior over a single change and the likelihood ratios of S16–S18 give the same winning location under a common rule for the maximum and for ties. Predicting accuracy further requires the model's integration over what was encoded and over the noisy measurements. In particular, low precision can generate nearly uniform reports even for an encoded item, and so a uniform component by itself can leave failures of encoding and weak encodings empirically unresolved ([van den Berg et al., 2012, Figs. 2–5 and supporting information](https://doi.org/10.1073/pnas.1117465109)).

The block below states the slots mixture and slots plus averaging as instances of one signature, `ReportLaw`, and the variable-precision law beside them. Its tests compare the bin masses of the two instances with independent quadrature and a numerical convolution, at one setting of the parameters and at a second setting away from it, and the variable-precision law with an independent integral over precision. The host check `checks/test_report_references.py` recomputes each stated bin mass of the two instances at 40 digits.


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
    let steps = for t : Fin 60. int(t)
    let start = max(information, sqrt(2.0 * information))
    if information == 0.0 then
        return 0.0
    else
        return fold(steps, start, k -> t -> k - (k * i1e(k) / i0e(k) - information) / (k * (1.0 - (i1e(k) / i0e(k)) * (i1e(k) / i0e(k)))))

# A report bin drawn from one of two component laws over the bins, the
# first with probability q.
program two_component(q : Real, first : Real[Fin 8], second : Real[Fin 8], bin : Fin 8) : Trial -> Int
    let weights = [1.0 - q, q]
    marginalize z : Component <- Categorical(probs=weights)
        let law = select(int(z) == 1, first, second)
        observe bin <- Categorical(probs=law)
    let result = int(bin)
    return result

define weighed(q : Real, first : Real[Fin 8], second : Real[Fin 8], bin : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        two_component(q, first, second, from_int[Fin 8](bin))

define component_mass(q : Real, first : Real[Fin 8], second : Real[Fin 8], bin : Int) : Real !{} =
    let run <- weighed(q, first, second, bin)
    return exp(weight_value(run[1]))

define uniform() : Real[Fin 8] !{} =
    return for b : Fin 8. 0.125

# The law of the report bin of a probed item in a display of a given size.
signature ReportLaw
    family Params : Type
    define mass(p : Params, items : Int, bin : Int) : Real !{}

# The probability that the probed item is in memory and the concentration
# of the von Mises error of its report.
record Slots {stored : Real, concentration : Real}

# Zhang and Luck (2008): the probed item is in memory with a fixed
# probability and then reported with von Mises error; otherwise the report
# is uniform.
module SlotsOnly : ReportLaw
    export family Params : Type = Slots
    export define mass(p : Slots, items : Int, bin : Int) : Real !{} =
        let stored <- traverse(for b : Fin 8. int(b), b -> von_mises_mass(p.concentration, b))
        let guess <- uniform()
        component_mass(p.stored, stored, guess, bin)

define zhang_luck() : Slots !{} =
    return {stored = 0.7, concentration = 8.0}

define slots_only(items : Int, bin : Int) : Real !{} =
    let p <- zhang_luck()
    SlotsOnly.mass(p, items, bin)

test "bin masses of the mixture against independent quadrature" [numbers=float64] =
    expect slots_only(3, 0) == 0.037500199545553420747 within 1e-12
    expect slots_only(3, 3) == 0.37576172218804972714 within 1e-12
    expect slots_only(3, 2) == 0.049205091732945117127 within 1e-12

define slots_at(stored : Real, concentration : Real, items : Int, bin : Int) : Real !{} =
    SlotsOnly.mass({stored = stored, concentration = concentration}, items, bin)

# A probed item in memory with probability 0.4, reported with von Mises
# error of concentration 3.
test "bin masses of the mixture away from the published values" [numbers=float64] =
    expect slots_at(0.4, 3.0, 3, 0) == 0.07571336119729966851 within 1e-12
    expect slots_at(0.4, 3.0, 3, 2) == 0.11257602805774931236 within 1e-12
    expect slots_at(0.4, 3.0, 3, 4) == 0.23266845631588490452 within 1e-12

# Slots plus averaging (van den Berg et al., 2012): K slots, the precision
# J1 of one chunk, and the concentration of the motor noise. S chunks give
# precision S J1 (SI Eq. S7). With more items than slots, the probed item
# holds one chunk with probability K / N and is otherwise guessed; with
# fewer, it holds floor(K / N) + 1 chunks with probability (K mod N) / N
# and floor(K / N) otherwise.
record Chunks {capacity : Int, unit : Real, motor : Real}

define chunk_law(p : Chunks, chunks : Real) : Real[Fin 8] !{} =
    let k <- concentration(chunks * p.unit)
    traverse(for b : Fin 8. int(b), b -> noisy_mass(k, p.motor, b))

module SlotsAveraging : ReportLaw
    export family Params : Type = Chunks
    export define mass(p : Chunks, items : Int, bin : Int) : Real !{} =
        let slots = p.capacity
        let low = floor(real(slots) / real(items))
        let one <- chunk_law(p, 1.0)
        let more <- chunk_law(p, low + 1.0)
        let fewer <- chunk_law(p, max(low, 1.0))
        let guess <- uniform()
        let crowded = items > slots
        let q = select(crowded, real(slots) / real(items), real(slots % items) / real(items))
        component_mass(q, select(crowded, one, more), select(crowded, guess, fewer), bin)

# The published values K = 3, J1 = 4 and motor concentration 20.
define van_den_berg() : Chunks !{} =
    return {capacity = 3, unit = 4.0, motor = 20.0}

define slots_averaging(items : Int, bin : Int) : Real !{} =
    let p <- van_den_berg()
    SlotsAveraging.mass(p, items, bin)

test "Phi inverts the Fisher information of a von Mises measurement" [numbers=float64] =
    expect concentration(4.0) == 4.5380364195550622755 within 1e-12
    expect concentration(8.0) == 8.5168330529283640433 within 1e-12

test "slots plus averaging over bins against a numerical convolution" [numbers=float64] =
    expect slots_averaging(2, 0) == 0.000082580671190159776066 within 1e-12
    expect slots_averaging(2, 4) == 0.44680024214911145946 within 1e-12
    expect slots_averaging(6, 0) == 0.062582417622795114583 within 1e-12
    expect slots_averaging(6, 4) == 0.27480966208397895309 within 1e-12
    expect slots_averaging(4, 0) == 0.031373626434192671874 within 1e-12
    expect slots_averaging(4, 3) == 0.34971449312596842963 within 1e-12

define chunks_at(capacity : Int, precision : Real, motor : Real, items : Int, bin : Int) : Real !{} =
    SlotsAveraging.mass({capacity = capacity, unit = precision, motor = motor}, items, bin)

# Two slots, a chunk of precision 3 and motor concentration 10: crowded
# displays of three and four items, and one item holding both chunks.
test "slots plus averaging away from the published values" [numbers=float64] =
    expect chunks_at(2, 3.0, 10.0, 3, 0) == 0.042346796959507624915 within 1e-12
    expect chunks_at(2, 3.0, 10.0, 3, 4) == 0.29786066549149681488 within 1e-12
    expect chunks_at(2, 3.0, 10.0, 1, 4) == 0.43411085392426241218 within 1e-12
    expect chunks_at(2, 3.0, 10.0, 4, 3) == 0.25464549911862261116 within 1e-12

# Variable precision (SI Eqs. S8 and S15): the precision of the probed item
# is drawn from a gamma law with mean 4 and scale 1, and the report adds
# motor noise of concentration 20. The gamma law with mean 4 and scale 1
# has shape 4 and rate 1, and its distribution function is the regularized
# lower incomplete gamma function.
define precision_density(j : Real) : Real !{} =
    return exp(weight_value(log_prob(Gamma(concentration=4.0, rate=1.0), j)))

define precise_mass(j : Real, bin : Int) : Real !{} =
    let k <- concentration(j)
    let p <- van_den_berg()
    noisy_mass(k, p.motor, bin)

define panel(bin : Int, low : Real, high : Real) : Real !{} =
    let rule = gauss_legendre(size=32)
    let half = 0.5 * (high - low)
    let nodes = half * rule.nodes + 0.5 * (low + high)
    let densities <- traverse(nodes, j -> precision_density(j))
    let masses <- traverse(nodes, j -> precise_mass(j, bin))
    return half * sum(rule.weights * densities * masses)

# The report law integrated over precision on [0, 40]; the omitted tail has
# gamma probability below 5e-14.
define variable_mass(bin : Int) : Real !{} =
    let edges = [0.0, 2.0, 4.0, 8.0, 16.0, 40.0]
    let parts <- traverse(for i : Fin 5. int(i), i -> panel(bin, edges[i], edges[i + 1]))
    return sum(parts)

define probability_below(j : Real) : Real !{} =
    return gammainc(4.0, j)

define cell_probability(cell : Int) : Real !{} =
    let high <- probability_below(2.0 * real(cell) + 2.0)
    let low <- probability_below(2.0 * real(cell))
    return high - low

# The approximation by ten cells of width 2 on [0, 20], each at its midpoint
# with its gamma probability; the tail beyond 20 is dropped. The
# program normalizes the cell probabilities, so it draws the cell given a
# precision below 20, and the mass is that conditional law times P(J < 20).
program cell_report(cells : Real[Fin 10], laws : Real[Fin 10, Fin 8], bin : Fin 8) : Trial -> Int
    marginalize c : Cell <- Categorical(probs=normalize(cells))
        let law = laws[c]
        observe bin <- Categorical(probs=law)
    let result = int(bin)
    return result

define cell_mass(bin : Int) : Real !{} =
    let cells <- traverse(for c : Fin 10. int(c), c -> cell_probability(c))
    let laws <- traverse(for c : Fin 10. int(c), c -> cell_law(c))
    let run <- cell_weighed(cells, laws, bin)
    let kept <- probability_below(20.0)
    return kept * exp(weight_value(run[1]))

define cell_law(c : Int) : Real[Fin 8] !{} =
    traverse(for b : Fin 8. int(b), b -> precise_mass(2.0 * real(c) + 1.0, b))

define cell_weighed(cells : Real[Fin 10], laws : Real[Fin 10, Fin 8], bin : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        cell_report(cells, laws, from_int[Fin 8](bin))

# The error bound of the audit: each cell's probability times the
# oscillation of the bin mass over the cell, plus the dropped tail. The bin
# masses of bins 0 and 3 are monotone in the precision.
define cell_bound(bin : Int) : Real !{} =
    let swings <- traverse(for c : Fin 10. int(c), c -> cell_swing(bin, c))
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
    let posterior <- C.Ratio.probabilities[3](unit, ratio)
    return posterior[location]

test "the posterior over the changed location against a numerical integral" [numbers=float64] =
    expect localization(0) == 0.52942388833934250924 within 1e-12
    expect localization(1) == 0.26332387559479231901 within 1e-12
    expect localization(2) == 0.20725223606586517175 within 1e-12
```

## References

- Atkinson, R. C., & Shiffrin, R. M. (1968). Human memory: A proposed system and its control processes. In K. W. Spence & J. T. Spence (Eds.), *The Psychology of Learning and Motivation* (Vol. 2, pp. 89–195). Academic Press. [doi:10.1016/S0079-7421(08)60422-3](https://doi.org/10.1016/S0079-7421%2808%2960422-3)
- van den Berg, R., Shin, H., Chou, W.-C., George, R., & Ma, W. J. (2012). Variability in encoding precision accounts for visual short-term memory limitations. *Proceedings of the National Academy of Sciences*, 109(22), 8780–8785. [doi:10.1073/pnas.1117465109](https://doi.org/10.1073/pnas.1117465109)
- Zhang, W., & Luck, S. J. (2008). Discrete fixed-resolution representations in visual working memory. *Nature*, 453(7192), 233–235. [doi:10.1038/nature06860](https://doi.org/10.1038/nature06860)
