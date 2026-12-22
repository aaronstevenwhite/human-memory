---
title: "Recognition by recollection and by likelihood"
description: "Checked reductions of the dual-process model of Yonelinas (1994) and of REM.1 (Shiffrin and Steyvers, 1997)."
---

## Yonelinas 1994

In the dual-process model of recognition of Yonelinas (1994), fix the status of a probe and the instruction under which it is tested. Let $R$ be the probability of recollection for a studied item, and let $U_j$ be the upper tail of its familiarity at the confidence boundary $j$. An unstudied item has the corresponding tail of the lure distribution and $R=0$.

The mass of recollection is assigned to the confidence endpoint that the recovered source and the instruction license. Thus the cumulative probability of acceptance at an interior boundary is $R+(1-R)U_j$ under inclusion or ordinary old/new recognition and $(1-R)U_j$ under exclusion. Each familiarity interval receives its difference of Gaussian distribution functions, to which the mass of recollection is added if it is routed to the same category. This gives the same finite vector of confidence probabilities as thresholding the continuous familiarity independently of recollection.

The normal integrals are inputs to this readout and are not computed by the package. `threshold_probability` has logistic noise, and at a fixed scale its tails generically differ from the Gaussian ones.

With matched criteria and process probabilities across paired inclusion and exclusion conditions, the difference between their acceptance probabilities recovers $R$ at the corresponding boundary. Yonelinas reports departures from the model at some extremes, which qualify the empirical adequacy of this endpoint policy ([Yonelinas, 1994, pp. 1343–1345 and 1351–1353](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#yonelinas-1994)).

```qvr
import std.data as D
import std.strings as S
import memory_mechanisms.association as A
import memory_mechanisms.chance as Ch

object Trial : FinSet 1
object Recollected : FinSet 2
object Stored : FinSet 256

# The status of a probe relative to the question asked of it: studied in the
# list the question names, studied in the other list, or not studied.
family Item : Type
    constructor Named : Item
    constructor Other : Item
    constructor Lure : Item

family Question : Type
    constructor WhichList : Question
    constructor OldNew : Question

record DualProcess {recollection : Real, separation : Real}

define fixture() : DualProcess !{} =
    return {recollection = 0.3, separation = 1.1}

# Five familiarity criteria bound six confidence categories, from 0 (sure
# new) to 5 (sure old).
define criteria() : Real[Fin 5] !{} =
    return [-0.8, -0.2, 0.3, 0.8, 1.4]

define recollection(p : DualProcess, item : Item) : Real !{} =
    case item
        Lure =>
            return 0.0
        Named =>
            return p.recollection
        Other =>
            return p.recollection

define familiarity(p : DualProcess, item : Item) : Real !{} =
    case item
        Lure =>
            return 0.0
        Named =>
            return p.separation
        Other =>
            return p.separation

# The endpoint that a recollected source licenses: an item recollected from
# the other list is excluded under a list question.
define endpoint(item : Item, question : Question) : Int !{} =
    case item
        Other =>
            case question
                WhichList =>
                    return 0
                OldNew =>
                    return 5
        Named =>
            return 5
        Lure =>
            return 5

# The probability that equal-variance Gaussian familiarity with the given
# mean exceeds each boundary, from the lowest category up.
define upper_tails(mean : Real, cuts : Real[Fin 5]) : Real[Fin 7] !{} =
    return [1.0, ndtr(mean - cuts[0]), ndtr(mean - cuts[1]), ndtr(mean - cuts[2]), ndtr(mean - cuts[3]), ndtr(mean - cuts[4]), 0.0]

# Recollection drawn first: a recollected item goes to the endpoint, and an
# unrecollected one to the category its familiarity falls in.
program confidence(recalled : Real, familiar : Real[Fin 6], end : Int, category : Int) : Trial -> Trial
    let prior = [1.0 - recalled, recalled]
    let routed = for k : Fin 6. select(k == end, 1.0, 0.0)
    marginalize z : Recollected <- Categorical(probs=prior)
        let law = select(z == 1, routed, familiar)
        observe category <- Categorical(probs=law)
    return category

define weighed(recalled : Real, familiar : Real[Fin 6], end : Int, category : Int) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        confidence(recalled, familiar, end, category)

signature ConfidenceLaw
    define mass(p : DualProcess, cuts : Real[Fin 5], item : Item, question : Question, category : Int) : Real !{}

# The program above, weighed at the observed category.
module Drawn : ConfidenceLaw
    export define mass(p : DualProcess, cuts : Real[Fin 5], item : Item, question : Question, category : Int) : Real !{} =
        let recalled <- recollection(p, item)
        let mean <- familiarity(p, item)
        let end <- endpoint(item, question)
        let tails <- upper_tails(mean, cuts)
        let familiar = for k : Fin 6. tails[k] - tails[k + 1]
        let run <- weighed(recalled, familiar, end, category)
        return exp(run[1])

# The cumulative acceptance of the audit, R + (1 - R) U_j when recollection
# is routed to the top and (1 - R) U_j when it is routed to the bottom.
define acceptance(p : DualProcess, cuts : Real[Fin 5], item : Item, question : Question, boundary : Int) : Real !{} =
    let recalled <- recollection(p, item)
    let mean <- familiarity(p, item)
    let end <- endpoint(item, question)
    let tails <- upper_tails(mean, cuts)
    let routed = select(end == 5, recalled, 0.0)
    if boundary == 0 then
        return 1.0
    else
        if boundary == 6 then
            return 0.0
        else
            return routed + (1.0 - recalled) * tails[boundary]

# The confidence law as differences of cumulative acceptance between
# neighbouring boundaries.
module Cumulative : ConfidenceLaw
    export define mass(p : DualProcess, cuts : Real[Fin 5], item : Item, question : Question, category : Int) : Real !{} =
        let low <- acceptance(p, cuts, item, question, category)
        let high <- acceptance(p, cuts, item, question, category + 1)
        return low - high

define drawn_mass(item : Item, question : Question, category : Int) : Real !{} =
    let p <- fixture()
    let cuts <- criteria()
    Drawn.mass(p, cuts, item, question, category)

define cumulative_mass(item : Item, question : Question, category : Int) : Real !{} =
    let p <- fixture()
    let cuts <- criteria()
    Cumulative.mass(p, cuts, item, question, category)

property "drawing recollection and familiarity gives the audit's confidence law" [numbers=float64] forall (item : Item, question : Question, category : Int in [0, 1, 2, 3, 4, 5]) =
    expect drawn_mass(item, question, category) == cumulative_mass(item, question, category) within 1e-12

# Acceptance at a boundary under inclusion minus acceptance under exclusion.
define recovered(boundary : Int) : Real !{} =
    let masses <- traverse(for k : Fin 6. k, k -> inclusion_minus_exclusion(k))
    return sum(for k : Fin 6. select(k >= boundary, masses[k], 0.0))

define inclusion_minus_exclusion(category : Int) : Real !{} =
    let included <- drawn_mass(Named, WhichList, category)
    let excluded <- drawn_mass(Other, WhichList, category)
    return included - excluded

property "inclusion minus exclusion recovers recollection at every interior boundary" [numbers=float64] forall (boundary : Int in [1, 2, 3, 4, 5]) =
    expect recovered(boundary) == 0.3 within 1e-12

test "the confidence distributions against integration of the normal density" [numbers=float64] =
    expect drawn_mass(Named, WhichList, 0) == 0.020101591871201259581 within 1e-12
    expect drawn_mass(Named, WhichList, 5) == 0.56746200446773315389 within 1e-12
    expect drawn_mass(Other, WhichList, 0) == 0.32010159187120125958 within 1e-12
    expect drawn_mass(Other, WhichList, 3) == 0.11916322545935547398 within 1e-12
    expect drawn_mass(Lure, OldNew, 2) == 0.19717113162805566035 within 1e-12
    expect drawn_mass(Lure, OldNew, 5) == 0.080756659233771046496 within 1e-12
    expect drawn_mass(Other, OldNew, 0) == 0.020101591871201259581 within 1e-12
    expect drawn_mass(Other, OldNew, 5) == 0.56746200446773315389 within 1e-12

# The z-transformed ROC of Fig. 3: old/new hit rates of the drawn model at
# false-alarm rates .1 to .9, and the least-squares line through them.
define hit(p : DualProcess, alarm : Real) : Real !{} =
    let cut = -ndtri(alarm)
    Drawn.mass(p, [cut, cut, cut, cut, cut], Named, OldNew, 5)

define zroc(recollection : Real, separation : Real) : Real[Fin 2] !{} =
    let p = {recollection = recollection, separation = separation}
    let alarms = for i : Fin 9. 0.1 * real(i + 1)
    let hits <- traverse(alarms, a -> hit(p, a))
    let x = for i : Fin 9. ndtri(alarms[i])
    let y = for i : Fin 9. ndtri(hits[i])
    let mx = sum(x) / 9.0
    let my = sum(y) / 9.0
    let slope = sum(for i : Fin 9. (x[i] - mx) * (y[i] - my)) / sum(for i : Fin 9. (x[i] - mx) * (x[i] - mx))
    return [my - slope * mx, slope]

define intercept(recollection : Real, separation : Real) : Real !{} =
    let line <- zroc(recollection, separation)
    return line[0]

test "the z-transformed ROCs of Fig. 3 against an independent fit" [numbers=float64] =
    expect zroc(0.33, 0.42) == [0.802213761751175216, 0.78428898142516403239] within 1e-12
    expect zroc(0.67, 0.42) == [1.2864847544851770082, 0.61345702561481368404] within 1e-12
    expect zroc(0.5, 0.94) == [1.4026680008829323254, 0.78910895886541885279] within 1e-12

# The values printed in the text of Fig. 3: intercepts .80, 1.28 and 1.39,
# and slopes .79 and about .79 for the curves at (.33, .42) and (.5, .94).
# The fit above reproduces each within .015. The printed slope .58 at
# (.67, .42) is not reproduced: the fit gives .613.
test "the z-transformed ROCs of Fig. 3 against the printed values" [numbers=float64] =
    expect zroc(0.33, 0.42) == [0.80, 0.79] within 0.015
    expect intercept(0.67, 0.42) == 1.28 within 0.015
    expect zroc(0.5, 0.94) == [1.39, 0.79] within 0.015
```

## Shiffrin and Steyvers 1997

Retrieving Effectively from Memory (REM; Shiffrin and Steyvers, 1997) also uses an explicit list of occurrences, with positive integers for feature values and zero for an unfilled feature. Its match differs from the cubic echo of MINERVA 2. Let $G(v)=g(1-g)^{v-1}$ be the base rate that the system assigns to the value $v>0$. A coordinate of a trace contributes a factor of one if it is unfilled, $1-c$ for an observed mismatch, and $1-c+c/G(v)$ for a match at $v$, and the product across coordinates is the likelihood ratio $\lambda_i$ of image $i$.

The odds are the mean of the likelihood ratios, which `pool` computes with unit contents before division by the number of images. Under REM.1, these odds assume unit prior odds and, under the hypothesis that the probe is old, one image of the same item that is equally likely to be any of the images. The response applies the same strict threshold at one, or the ordered confidence criteria with the same convention at a boundary.

The vectors and parameters printed in Fig. 1 give odds of $11027/12000$ for the distractor and $96883/18000$ for the target, and thus a correct rejection and a hit respectively ([Shiffrin and Steyvers, 1997, Eqs. 1–4, Fig. 1, and Appendix A](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#shiffrin-and-steyvers-1997)).

```qvr
object Value : {v0, v1, v2, v3, v4, v5, v6, rest}

relation compare [algebra=markov]
    input Value
    output Value
    state here
    initial here [weight=1.0]
    final here [weight=1.0]
    for p in Value when p != v0
        arc here -> here [labels=(p, v0), weight=1.0]
    for p in Value, s in Value when p != v0 && s != v0 && p != s
        arc here -> here [labels=(p, s), weight=miss]
    for p in Value when p != v0 && p != rest
        arc here -> here [labels=(p, p), weight=ratio[p]]

define known_rate() : Real !{} =
    return 0.4

define copying() : Real !{} =
    return 0.7

define base_rate(value : Int) : Real !{} =
    let g <- known_rate()
    return g * exp(real(value - 1) * log(1.0 - g))

define weights() : compare.Weights !{} =
    let c <- copying()
    let rates <- traverse(for v : Fin 8. v, v -> base_rate(v))
    let r = for v : Fin 8. (c + (1.0 - c) * rates[v]) / rates[v]
    let ratio : Real[Value] = [r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]]
    return {miss = 1.0 - c, ratio = ratio}

define name(value : Int) : String !{} =
    if value < 0 then
        return "rest"
    else
        let digits <- D.show_int(value)
        D.append_string("v", digits)

define features(values : Int[Fin 4]) : D.List[String] !{} =
    let names <- traverse(values, name)
    let empty : D.List[String] = D.Nil
    return D.Cons(names[0], D.Cons(names[1], D.Cons(names[2], D.Cons(names[3], empty))))

define likelihood(probe : D.List[String], image : D.List[String]) : Real !{} =
    let w <- weights()
    let lim <- S.limits()
    let i <- compare.tape0_symbols(probe)
    let o <- compare.tape1_symbols(image)
    compare.weight(i, o, w, lim)

# The odds pool the likelihood ratios of the images: a trace memory whose
# match is the ratio and whose content is their sum.
module Images : A.TraceMemory
    export family Trace : Type = D.List[String]
    export family Cue : Type = D.List[String]
    export family Content : Type = Real
    export define zero() : Real !{} =
        return 0.0
    export define match(probe : D.List[String], image : D.List[String]) : Real !{} =
        likelihood(probe, image)
    export define accumulate(total : Real, ratio : Real, image : D.List[String]) : Real !{} =
        return total + ratio

module PooledImages = A.Pooled(Images)

define odds(probe : D.List[String], images : D.List[D.List[String]]) : Real !{} =
    let total <- PooledImages.read(probe, images)
    let n <- D.length(images)
    return total / real(n)

define figure_odds(target : Bool) : Real !{} =
    let first <- features([0, 1, 0, 3])
    let second <- features([2, 2, 1, 0])
    let empty : D.List[D.List[String]] = D.Nil
    let images = D.Cons(first, D.Cons(second, empty))
    if target then
        let probe <- features([6, 1, 1, 3])
        odds(probe, images)
    else
        let probe <- features([2, 3, 4, 3])
        odds(probe, images)

test "Fig. 1 odds" [numbers=float64] =
    expect figure_odds(false) == 0.91891666666666667 within 1e-12
    expect figure_odds(true) == 5.3823888888888889 within 1e-12
```

For a fixed finite set of studied feature vectors and test probes, the encoding law of REM.1 also has an exact finite quotient. At each coordinate, the quotient keeps zero and the feature values that can ever be compared, and it pools the remaining positive values into one symbol. An encoding attempt at an empty coordinate succeeds with probability $u^*$, in which case it copies the input with probability $c$ and otherwise draws from a geometric base rate. The pooled symbol receives the sum of the probabilities of all the values collapsed into it, and a filled coordinate retains its value.

Any collapsed value at a queried coordinate always gives the same mismatch factor and receives the same later storage updates. These conditions give equality of both the transition law and the observation law, including the dependence across test probes that a shared store induces. The quotient holds for comparisons known in advance. An arbitrarily generated probe may itself have a value in the pooled tail, whose identity and base rate would then matter ([Shiffrin and Steyvers, 1997, Storage, Retrieval, and Appendix A](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#shiffrin-and-steyvers-1997)).

The code checks the quotient on the first two features of the two words of Fig. 1, with two storage attempts per feature, not on the four features of the figure, whose enumeration runs for about an hour. Two features still exercise the dependence that the shared store induces between the two test probes. A second distractor, which shares its first value with the target, exercises the case in which two probes share a value at a coordinate. The expected values are our own enumeration of every stored image, not values from the source.

```qvr
# The Fig. 1 study on the first two features of each vector: two words, two
# storage attempts per feature with u* = .5, and a stored value copied with
# probability c or drawn from Eq. 1.
define attempts() : Int !{} =
    return 2

define attempt_rate() : Real !{} =
    return 0.5

define studied(word : Int) : Int[Fin 2] !{} =
    if word == 0 then
        return [6, 1]
    else
        return [3, 2]

define target() : Int[Fin 2] !{} =
    return [6, 1]

# The values a stored feature can take that the two probes tell apart at a
# coordinate: none, the distractor's value, the target's value, and any
# other value, pooled. When the two probes share a value, the third class
# is empty.
define classes(d : Int[Fin 2], k : Int) : Int[Fin 4] !{} =
    let t <- target()
    return [0, d[k], t[k], -1]

define stored_probability(studied : Int, value : Int) : Real !{} =
    let c <- copying()
    let u <- attempt_rate()
    let n <- attempts()
    let g <- base_rate(value)
    let empty = exp(real(n) * log(1.0 - u))
    return (1.0 - empty) * (c * select(studied == value, 1.0, 0.0) + (1.0 - c) * g)

define stored_law(d : Int[Fin 2], studied : Int, k : Int) : Real[Fin 4] !{} =
    let u <- attempt_rate()
    let n <- attempts()
    let values <- classes(d, k)
    let empty = exp(real(n) * log(1.0 - u))
    let first <- stored_probability(studied, values[1])
    let second <- stored_probability(studied, values[2])
    let distinct = select(values[2] == values[1], 0.0, second)
    return [empty, first, distinct, 1.0 - empty - first - distinct]

# The ratio of Eq. 4A that each stored class contributes against a probe.
define ratio_table(d : Int[Fin 2], probe : Int[Fin 2]) : Real[Fin 2, Fin 4] !{} =
    traverse(for k : Fin 2. k, k -> coordinate_ratios(d, probe[k], k))

define coordinate_ratios(d : Int[Fin 2], value : Int, k : Int) : Real[Fin 4] !{} =
    let values <- classes(d, k)
    let shown <- name(value)
    let empty : D.List[String] = D.Nil
    let probe = D.Cons(shown, empty)
    traverse(values, v -> class_ratio(probe, v))

define class_ratio(probe : D.List[String], value : Int) : Real !{} =
    let stored <- name(value)
    let empty : D.List[String] = D.Nil
    likelihood(probe, D.Cons(stored, empty))

# The probabilities of the 16 stored-class vectors of one word's image,
# coordinates in base 4 with the first most significant, and their ratios
# against a probe: both are products over the features.
define image_law(d : Int[Fin 2], word : Int) : Real[Fin 16] !{} =
    let values <- studied(word)
    let laws <- traverse(for k : Fin 2. k, k -> stored_law(d, values[k], k))
    return for c : Fin 16. laws[0, c / 4] * laws[1, c % 4]

define image_ratios(table : Real[Fin 2, Fin 4]) : Real[Fin 16] !{} =
    return for c : Fin 16. table[0, c / 4] * table[1, c % 4]

# Study and test: one latent over the stored classes of both images, and the
# record of both responses observed at once, so that the four records
# receive the joint law that the shared store induces. A record is numbered
# 2 r + a for the rejection r of the distractor and the acceptance a of the
# target.
object Record : FinSet 4

program study_and_test(law : Real[Fin 256], records : Real[Fin 256, Fin 4], record : Int) : Trial -> Trial
    marginalize s : Stored <- Categorical(probs=law)
        let outcome = records[s]
        observe record <- Categorical(probs=outcome)
    return record

define tested(law : Real[Fin 256], records : Real[Fin 256, Fin 4], record : Int) : Int * Real !{} =
    handle score with Ch.weigh[Int](0.0) in
        study_and_test(law, records, record)

define recognition(d : Int[Fin 2], rejected : Bool, accepted : Bool) : Real !{} =
    let t <- target()
    let against_d <- ratio_table(d, d)
    let against_t <- ratio_table(d, t)
    let first <- image_law(d, 0)
    let second <- image_law(d, 1)
    let rd <- image_ratios(against_d)
    let rt <- image_ratios(against_t)
    let law = for s : Fin 256. first[s / 16] * second[s % 16]
    let rejects = for s : Fin 256. 0.5 * (rd[s / 16] + rd[s % 16]) < 1.0
    let accepts = for s : Fin 256. 0.5 * (rt[s / 16] + rt[s % 16]) > 1.0
    let records = for s : Fin 256, c : Fin 4. select(c / 2 == select(rejects[s], 1, 0) && c % 2 == select(accepts[s], 1, 0), 1.0, 0.0)
    let run <- tested(law, records, 2 * select(rejected, 1, 0) + select(accepted, 1, 0))
    return exp(run[1])

# The values are our own: rem.py in human-memory-notes/derivations enumerates
# every stored value up to 90 without pooling. The source prints no law of
# records for this design.
test "the law of the four records of the Fig. 1 study against enumeration of every stored value" [numbers=float64] =
    expect recognition([2, 3], false, false) == 0.036276427664756604 within 1e-12
    expect recognition([2, 3], false, true) == 0.018858813095563396 within 1e-12
    expect recognition([2, 3], true, false) == 0.26870525293780329 within 1e-12
    expect recognition([2, 3], true, true) == 0.6761595063018766 within 1e-12

# A distractor that shares the target's value 6 at the first feature, so
# that one stored value is compared with both probes at the same value.
test "the law of the four records when the distractor shares a value with the target" [numbers=float64] =
    expect recognition([6, 3], false, false) == 0.016363207840353666 within 1e-12
    expect recognition([6, 3], false, true) == 0.53670128739744016 within 1e-12
    expect recognition([6, 3], true, false) == 0.28861847276220631 within 1e-12
    expect recognition([6, 3], true, true) == 0.158317032 within 1e-12
```

The later variants each add a mechanism. REM.2 concatenates pairs and compares both half-images when one word is recognized. Flattening those halves reproduces the single-word odds, while recalling the word's associate requires the identity of the pair. REM.3 compares the studied pair against previously encoded pairs to decide whether to add an image or to complete the strongest qualifying image, with different numbers of storage attempts in the two cases. Its component for recognition odds survives if the resulting images are given.

```qvr
# REM.2 stores a studied pair as one image of both words. A single word is
# compared with each half, and it may be either word of an s-pair.
record Pair {first : D.List[String], second : D.List[String]}

define pair_ratio(probe : D.List[String], pair : Pair) : Real !{} =
    let a <- likelihood(probe, pair.first)
    let b <- likelihood(probe, pair.second)
    return 0.5 * (a + b)

module Pairs : A.TraceMemory
    export family Trace : Type = Pair
    export family Cue : Type = D.List[String]
    export family Content : Type = Real
    export define zero() : Real !{} =
        return 0.0
    export define match(probe : D.List[String], pair : Pair) : Real !{} =
        pair_ratio(probe, pair)
    export define accumulate(total : Real, ratio : Real, pair : Pair) : Real !{} =
        return total + ratio

module PooledPairs = A.Pooled(Pairs)

define pair_odds(probe : D.List[String], pairs : D.List[Pair]) : Real !{} =
    let total <- PooledPairs.read(probe, pairs)
    let n <- D.length(pairs)
    return total / real(n)

define pair_images() : D.List[Pair] !{} =
    let a <- features([0, 1, 0, 3])
    let b <- features([2, 2, 1, 0])
    let c <- features([6, 0, 1, 0])
    let d <- features([0, 3, 0, 4])
    let empty : D.List[Pair] = D.Nil
    return D.Cons({first = a, second = b}, D.Cons({first = c, second = d}, empty))

define single_word_odds(target : Bool) : Real !{} =
    let pairs <- pair_images()
    if target then
        let probe <- features([6, 1, 1, 3])
        pair_odds(probe, pairs)
    else
        let probe <- features([2, 3, 4, 3])
        pair_odds(probe, pairs)

test "single-word odds over two pair images against exact rationals" [numbers=float64] =
    expect single_word_odds(false) == 0.86904166666666671 within 1e-12
    expect single_word_odds(true) == 14.401330761316872 within 1e-12
```

REM.4 thresholds the likelihood ratios of context features before pooling the word evidence. REM.5 applies that selection to extralist images, which have their own history of feature replacement in context and their own experience frequencies. With those images given, the readout with two filters has the same odds as the calculation in the source.

The variants of Appendix B implement a different single-pass rule. A feature whose original ratio is $\ell$ contributes $\ell/(b\ell+1-b)$, and images are filtered both by likelihood and by the number of represented shared coordinates before pooling. This attenuates rare matches even when the original context selection would accept the image.

The exact quotient over feature comparisons applies to the fixed design of REM.1. A port of the full study policy of REM.3 or REM.5, and fits for the other variants, remain open ([Shiffrin and Steyvers, 1997, pp. 154–157 and Appendix B](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms.qvr.md#shiffrin-and-steyvers-1997)).

