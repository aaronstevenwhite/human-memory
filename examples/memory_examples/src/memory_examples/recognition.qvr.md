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
import memory_mechanisms.association as A
import memory_mechanisms.recognition as Rec

module DualRoc = Rec.Roc(Rec.DualProcess)

define fixture() : Rec.Strengths !{} =
    return {recollection = 0.3, separation = 1.1}

# Five familiarity criteria bound six confidence categories, from 0 (sure
# new) to 5 (sure old).
define criteria() : Real[Fin 5] !{} =
    return [-0.8, -0.2, 0.3, 0.8, 1.4]

# The cumulative acceptance of the audit, R + (1 - R) U_j when recollection
# is routed to the top and (1 - R) U_j when it is routed to the bottom.
define acceptance(p : Rec.Strengths, cuts : Real[Fin 5], item : Rec.Item, question : Rec.Question, boundary : Int) : Real !{} =
    let recalled <- Rec.recollection(p, item)
    let mean <- Rec.familiarity(p, item)
    let end <- Rec.endpoint(item, question)
    let tails <- Rec.upper_tails(mean, cuts)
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
module Cumulative : Rec.Recognition
    export family Params : Type = Rec.Strengths
    export family Status : Type = Rec.Tested
    export define mass(p : Rec.Strengths, status : Rec.Tested, cuts : Real[Fin 5], category : Int) : Real !{} =
        let low <- acceptance(p, cuts, status.item, status.question, category)
        let high <- acceptance(p, cuts, status.item, status.question, category + 1)
        return low - high

define drawn_mass(item : Rec.Item, question : Rec.Question, category : Int) : Real !{} =
    let p <- fixture()
    let cuts <- criteria()
    Rec.DualProcess.mass(p, {item = item, question = question}, cuts, category)

define cumulative_mass(item : Rec.Item, question : Rec.Question, category : Int) : Real !{} =
    let p <- fixture()
    let cuts <- criteria()
    Cumulative.mass(p, {item = item, question = question}, cuts, category)

property "drawing recollection and familiarity gives the audit's confidence law" [numbers=float64] forall (item : Rec.Item, question : Rec.Question, category : Int in [0, 1, 2, 3, 4, 5]) =
    expect drawn_mass(item, question, category) == cumulative_mass(item, question, category) within 1e-12

# Acceptance at a boundary under inclusion minus acceptance under exclusion.
define recovered(boundary : Int) : Real !{} =
    let masses <- traverse(for k : Fin 6. k, k -> inclusion_minus_exclusion(k))
    return sum(for k : Fin 6. select(k >= boundary, masses[k], 0.0))

define inclusion_minus_exclusion(category : Int) : Real !{} =
    let included <- drawn_mass(Rec.Named, Rec.WhichList, category)
    let excluded <- drawn_mass(Rec.Other, Rec.WhichList, category)
    return included - excluded

property "inclusion minus exclusion recovers recollection at every interior boundary" [numbers=float64] forall (boundary : Int in [1, 2, 3, 4, 5]) =
    expect recovered(boundary) == 0.3 within 1e-12

# The z-transformed ROC of Fig. 3: the line through the old/new operating
# points of the model at the criteria that give false-alarm rates .1 to .9.
define zroc(recollection : Real, separation : Real) : Real[Fin 2] !{} =
    let p : Rec.Strengths = {recollection = recollection, separation = separation}
    let cuts = for i : Fin 9. -ndtri(0.1 * real(i + 1))
    DualRoc.zline[9](p, {item = Rec.Named, question = Rec.OldNew}, {item = Rec.Lure, question = Rec.OldNew}, cuts)

define intercept(recollection : Real, separation : Real) : Real !{} =
    let line <- zroc(recollection, separation)
    return line[0]

# The values printed in the text of Fig. 3: intercepts .80, 1.28 and 1.39,
# and slopes .79 and about .79 for the curves at (.33, .42) and (.5, .94).
# The fit reproduces each within .015. The printed slope .58 at (.67, .42)
# is not reproduced: the fit gives .613.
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
# The parameters of Fig. 1, with u* = .5 and two storage attempts per
# feature, and a distractor for the two-feature study below.
define design(first : Int, second : Int) : Rec.RemDesign !{} =
    return {known_rate = 0.4, copying = 0.7, attempt_rate = 0.5, attempts = 2, distractor = [first, second]}

define features(values : Int[Fin 4]) : D.List[String] !{} =
    let names <- traverse(values, Rec.name)
    let empty : D.List[String] = D.Nil
    return D.Cons(names[0], D.Cons(names[1], D.Cons(names[2], D.Cons(names[3], empty))))

define likelihood(probe : D.List[String], image : D.List[String]) : Real !{} =
    let p <- design(2, 3)
    Rec.likelihood(p, probe, image)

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
# Study and test: the stored class of each feature of each image is drawn
# from its law, the odds of both probes are read from the four classes, and
# the record of both responses is observed at once, so that the four
# records receive the joint law that the shared store induces. A record is
# numbered 2 r + a for the rejection r of the distractor and the acceptance
# a of the target.
define recognition(d : Int[Fin 2], rejected : Bool, accepted : Bool) : Real !{} =
    let p <- design(d[0], d[1])
    let t <- Rec.target()
    let against_d <- Rec.ratio_table(p, d)
    let against_t <- Rec.ratio_table(p, t)
    let first <- Rec.image_law(p, 0)
    let second <- Rec.image_law(p, 1)
    let run <- Rec.tested(first, second, against_d, against_t, 2 * select(rejected, 1, 0) + select(accepted, 1, 0))
    return exp(weight_value(run[1]))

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

