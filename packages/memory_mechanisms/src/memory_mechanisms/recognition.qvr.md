---
title: "Recognition"
description: "The law of a confidence rating given the status of a probe and the criteria, with the dual-process model of Yonelinas (1994), REM.1 (Shiffrin and Steyvers, 1997) and the echo of MINERVA 2 (Hintzman, 1984) as instances, and ROC and zROC readouts written once for all of them."
---

In a recognition test with confidence ratings, a probe is either studied or not, and the participant rates it on a scale from "sure new" to "sure old". Models of recognition differ in the evidence that they compute for a probe, but each of them gives a law of the rating once the criteria that bound the categories are fixed. This module states a recognition model by that law, so that the receiver-operating characteristic (ROC) and its $z$-transform are computed once for every model.

## The confidence law

`Recognition` is the signature of a recognition model. Its family `Params` holds the parameters of a model and its design, `Status` holds the status of a probe, and `mass` gives the probability that a probe of a given status receives a given rating, when five nondecreasing criteria bound the six categories from 0 (sure new) to 5 (sure old). A probe whose evidence exceeds the first $j$ criteria and no others receives the rating $j$.

The number of criteria is fixed at five because an extent cannot be written as one more than a static parameter, so a law over $k + 1$ categories bounded by $k$ criteria has no type. Six categories are the scale of the experiments of Yonelinas (1994).

Every instance must satisfy two laws. First, the probabilities of the six ratings sum to one for each status. Second, the cumulative rate $P(\text{rating} \geq j)$ at each boundary $j$ does not increase when every criterion is raised by the same amount; for a studied probe this rate is a hit rate, and for an unstudied one a false-alarm rate. The laws mention operations with static extents and real arguments, so `Laws(R)` gives, for an instance `R`, the sum of the six probabilities and the largest increase of a cumulative rate when the criteria are raised, and a property of each instance checks on a grid that the first is one and the second zero, to within rounding.

`Roc(R)` reads the ROC of a model from its law. Its `points` gives the false-alarm and hit rates at the five boundaries for one setting of the criteria. Its `operating` gives the rates of an old/new judgment at one criterion, which is a rating with all five criteria equal, read at the top category. Its `zline` gives the intercept and slope of the least-squares line through the probit transforms of the operating points at a list of criteria.

```qvr
import std.data as D
import std.strings as S
import std.weights as Weights
import memory_mechanisms.choice as C
import memory_mechanisms.traces as Trace

#! A recognition model: the law of the rating of a probe of a given status
#! when five nondecreasing criteria bound six categories.
export signature Recognition
    family Params : Type
    family Status : Type
    define mass(p : Params, status : Status, criteria : Real[Fin 5], category : Int) : Real !{}

#! The two laws of a recognition model, stated for an instance.
export module Laws(R : Recognition)
    #! The sum of the probabilities of the six ratings.
    export define total(p : R.Params, status : R.Status, criteria : Real[Fin 5]) : Real !{} =
        let masses <- traverse(for c : Fin 6. int(c), c -> at(c))
        return sum(masses)
    where
        define at(category : Int) : Real !{} =
            R.mass(p, status, criteria, category)

    #! The probability of a rating at or above the boundary.
    export define rate(p : R.Params, status : R.Status, criteria : Real[Fin 5], boundary : Int) : Real !{} =
        let masses <- traverse(for c : Fin 6. int(c), c -> at(c))
        return sum(for c : Fin 6. select(int(c) >= boundary, masses[c], 0.0))
    where
        define at(category : Int) : Real !{} =
            R.mass(p, status, criteria, category)

    #! The largest increase of a cumulative rate when every criterion is
    #! raised by `shift`, or zero if none increases.
    export define rise(p : R.Params, status : R.Status, criteria : Real[Fin 5], shift : Real) : Real !{} =
        let before <- traverse(for j : Fin 5. int(j) + 1, j -> unshifted(j))
        let after <- traverse(for j : Fin 5. int(j) + 1, j -> shifted(j))
        return max(0.0, max(after - before))
    where
        define unshifted(boundary : Int) : Real !{} =
            rate(p, status, criteria, boundary)
        define shifted(boundary : Int) : Real !{} =
            rate(p, status, criteria + shift, boundary)

#! The receiver-operating characteristic of a recognition model.
export module Roc(R : Recognition)
    module Law = Laws(R)

    #! The false-alarm and hit rates at the five boundaries.
    export define points(p : R.Params, studied : R.Status, unstudied : R.Status, criteria : Real[Fin 5]) : Real[Fin 5, Fin 2] !{} =
        traverse(for j : Fin 5. int(j) + 1, j -> point(j))
    where
        define point(boundary : Int) : Real[Fin 2] !{} =
            let alarm <- Law.rate(p, unstudied, criteria, boundary)
            let hit <- Law.rate(p, studied, criteria, boundary)
            return [alarm, hit]

    #! The false-alarm and hit rates of an old/new judgment at one criterion.
    export define operating(p : R.Params, studied : R.Status, unstudied : R.Status, criterion : Real) : Real[Fin 2] !{} =
        let cuts = [criterion, criterion, criterion, criterion, criterion]
        let alarm <- R.mass(p, unstudied, cuts, 5)
        let hit <- R.mass(p, studied, cuts, 5)
        return [alarm, hit]

    #! The intercept and slope of the least-squares line through the probit
    #! transforms of the operating points at the given criteria.
    export define zline[m : Nat](p : R.Params, studied : R.Status, unstudied : R.Status, criteria : Real[Fin m]) : Real[Fin 2] !{} =
        let rates <- traverse(criteria, x -> point(x))
        let x = for i : Fin m. ndtri(rates[i, 0])
        let y = for i : Fin m. ndtri(rates[i, 1])
        let count = sum(for i : Fin m. 1.0)
        let mx = sum(x) / count
        let my = sum(y) / count
        let slope = sum(for i : Fin m. (x[i] - mx) * (y[i] - my)) / sum(for i : Fin m. (x[i] - mx) * (x[i] - mx))
        return [my - slope * mx, slope]
    where
        define point(criterion : Real) : Real[Fin 2] !{} =
            operating(p, studied, unstudied, criterion)
```

## Recollection and familiarity

In the dual-process model of [Yonelinas (1994)](../memory_mechanisms.qvr.md#yonelinas-1994), a studied probe is recollected with probability $R$, and otherwise its rating is that of an equal-variance Gaussian familiarity with mean $d'$ against the criteria. An unstudied probe has $R = 0$ and familiarity with mean 0. The status of a probe pairs its item, studied in the list that the question names, studied in the other list, or not studied, with the question, which asks either which list the item was studied in or whether it is old. A recollected item is rated at the endpoint that its recovered source and the question license: an item recollected from the other list is rated sure new under a list question, and every other recollected item sure old.

`DualProcess` is this model. Its program draws recollection and is summed over it, and the rating is observed from the routed endpoint or from the familiarity law. The familiarity law is the differences of the Gaussian upper tails at the criteria.

```qvr
object Trial : FinSet 1
object Recollected : FinSet 2

#! The status of an item relative to the question asked of it.
export family Item : Type
    constructor Named : Item
    constructor Other : Item
    constructor Lure : Item

#! The question of a test: which list an item was studied in, or whether it is old.
export family Question : Type
    constructor WhichList : Question
    constructor OldNew : Question

export record Strengths {recollection : Real, separation : Real}
export record Tested {item : Item, question : Question}

#! Recollection drawn first: a recollected item goes to the endpoint, and an
#! unrecollected one to the category its familiarity falls in.
program confidence(recalled : Real, familiar : Real[Fin 6], end : Int, category : Int) : Trial -> Trial
    let prior = [1.0 - recalled, recalled]
    let routed = for k : Fin 6. select(k == end, 1.0, 0.0)
    marginalize z : Recollected <- Categorical(probs=prior)
        let law = select(z == 1, routed, familiar)
        observe category <- Categorical(probs=law)
    return category

define weighed(recalled : Real, familiar : Real[Fin 6], end : Int, category : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        confidence(recalled, familiar, end, category)

#! The probability of recollection: R for a studied item and 0 for a lure.
export define recollection(p : Strengths, item : Item) : Real !{} =
    case item
        Lure =>
            return 0.0
        Named =>
            return p.recollection
        Other =>
            return p.recollection

#! The mean familiarity: d' for a studied item and 0 for a lure.
export define familiarity(p : Strengths, item : Item) : Real !{} =
    case item
        Lure =>
            return 0.0
        Named =>
            return p.separation
        Other =>
            return p.separation

#! The endpoint that a recollected source licenses: an item recollected
#! from the other list is excluded under a list question.
export define endpoint(item : Item, question : Question) : Int !{} =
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

#! The probability that equal-variance Gaussian familiarity with the given
#! mean exceeds each boundary, from the lowest category up.
export define upper_tails(mean : Real, cuts : Real[Fin 5]) : Real[Fin 7] !{} =
    return [1.0, ndtr(mean - cuts[0]), ndtr(mean - cuts[1]), ndtr(mean - cuts[2]), ndtr(mean - cuts[3]), ndtr(mean - cuts[4]), 0.0]

#! The dual-process model of Yonelinas (1994).
export module DualProcess : Recognition
    export family Params : Type = Strengths
    export family Status : Type = Tested

    export define mass(p : Strengths, status : Tested, criteria : Real[Fin 5], category : Int) : Real !{} =
        let recalled <- recollection(p, status.item)
        let mean <- familiarity(p, status.item)
        let end <- endpoint(status.item, status.question)
        let tails <- upper_tails(mean, criteria)
        let familiar = for k : Fin 6. tails[k] - tails[k + 1]
        let run <- weighed(recalled, familiar, end, category)
        return exp(weight_value(run[1]))
```

## Likelihood odds in REM.1

In REM.1 ([Shiffrin and Steyvers, 1997](../memory_mechanisms.qvr.md#shiffrin-and-steyvers-1997)), each studied word is stored as an image of feature values, positive integers with zero for an unfilled feature. Let $G(v) = g(1-g)^{v-1}$ be the base rate of the value $v > 0$. A coordinate of an image contributes a factor of one if it is unfilled, $1 - c$ for a mismatch with the probe, and $1 - c + c/G(v)$ for a match at $v$, and the product across coordinates is the likelihood ratio of the image. The odds of a probe are the mean of the likelihood ratios of the images, and a probe is rated by the number of criteria that its odds exceed strictly, so that a single criterion at one gives the old/new response of REM.1.

`Rem` is REM.1 on the first two features of the two words of Fig. 1, with $n$ storage attempts per feature. An attempt at an empty coordinate succeeds with probability $u^*$, and a successful attempt copies the studied value with probability $c$ and otherwise draws a value from the base rate; a filled coordinate keeps its value. For the target and one distractor, the law of the stored images has an exact finite quotient. At each coordinate it keeps the empty value, the distractor's value and the target's value, and pools every other value into one class, since every pooled value gives the same mismatch factor against both probes. Its parameters are $g$, $c$, $u^*$, $n$ and the distractor's two values, each at most 6; the target is the first word, with values $(6, 1)$.

The stored class of each feature of each image is drawn independently, so both programs draw the four classes by nested marginalization and read the odds of a probe from them. `study_and_test` observes the record of the responses to both probes of one store, whose joint law the shared store induces, and `rated` observes the rating of one probe, which `Rem` reads as its law.

```qvr
object Stored : FinSet 4
object Value : {v0, v1, v2, v3, v4, v5, v6, rest}

#! The parameters of REM.1 and the distractor of the two-feature study.
export record RemDesign {known_rate : Real, copying : Real, attempt_rate : Real, attempts : Int, distractor : Int[Fin 2]}

#! The status of a probe: the studied target or the distractor.
export family Probe : Type
    constructor Target : Probe
    constructor Distractor : Probe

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

#! The base rate g (1 - g)^(v - 1) of the value v.
export define base_rate(g : Real, value : Int) : Real !{} =
    return g * exp(real(value - 1) * log(1.0 - g))

define weights(p : RemDesign) : compare.Weights !{} =
    let c = p.copying
    let rates <- traverse(for v : Fin 8. v, v -> rate(v))
    let r = for v : Fin 8. (c + (1.0 - c) * rates[v]) / rates[v]
    let ratio : Real[Value] = [r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]]
    return {miss = 1.0 - c, ratio = ratio}
where
    define rate(value : Int) : Real !{} =
        base_rate(p.known_rate, value)

#! The symbol of a feature value, with -1 for the pooled class.
export define name(value : Int) : String !{} =
    if value < 0 then
        return "rest"
    else
        let digits <- D.show_int(value)
        D.append_string("v", digits)

#! The likelihood ratio of Eq. 4A of an image against a probe.
export define likelihood(p : RemDesign, probe : D.List[String], image : D.List[String]) : Real !{} =
    let w <- weights(p)
    let lim <- S.limits()
    let i <- compare.tape0_symbols(probe)
    let o <- compare.tape1_symbols(image)
    compare.weight(i, o, w, lim)

#! The two studied words of the Fig. 1 study, on their first two features.
export define studied(word : Int) : Int[Fin 2] !{} =
    if word == 0 then
        return [6, 1]
    else
        return [3, 2]

export define target() : Int[Fin 2] !{} =
    return [6, 1]

# The values a stored feature can take that the two probes tell apart at a
# coordinate: none, the distractor's value, the target's value, and any
# other value, pooled. When the two probes share a value, the third class
# is empty.
define classes(d : Int[Fin 2], k : Int) : Int[Fin 4] !{} =
    let t <- target()
    return [0, d[k], t[k], -1]

define stored_probability(p : RemDesign, studied : Int, value : Int) : Real !{} =
    let g <- base_rate(p.known_rate, value)
    let empty = exp(real(p.attempts) * log(1.0 - p.attempt_rate))
    return (1.0 - empty) * (p.copying * select(studied == value, 1.0, 0.0) + (1.0 - p.copying) * g)

define stored_law(p : RemDesign, studied : Int, k : Int) : Real[Fin 4] !{} =
    let values <- classes(p.distractor, k)
    let empty = exp(real(p.attempts) * log(1.0 - p.attempt_rate))
    let first <- stored_probability(p, studied, values[1])
    let second <- stored_probability(p, studied, values[2])
    let distinct = select(values[2] == values[1], 0.0, second)
    return [empty, first, distinct, 1.0 - empty - first - distinct]

#! The ratio of Eq. 4A that each stored class contributes against a probe.
export define ratio_table(p : RemDesign, probe : Int[Fin 2]) : Real[Fin 2, Fin 4] !{} =
    traverse(for k : Fin 2. k, k -> coordinate_ratios(p, probe[k], k))

define coordinate_ratios(p : RemDesign, value : Int, k : Int) : Real[Fin 4] !{} =
    let values <- classes(p.distractor, k)
    let shown <- name(value)
    let empty : D.List[String] = D.Nil
    let probe = D.Cons(shown, empty)
    traverse(values, v -> class_ratio(p, probe, v))

define class_ratio(p : RemDesign, probe : D.List[String], value : Int) : Real !{} =
    let stored <- name(value)
    let empty : D.List[String] = D.Nil
    likelihood(p, probe, D.Cons(stored, empty))

#! The values of a probe of the study.
export define shown(p : RemDesign, probe : Probe) : Int[Fin 2] !{} =
    case probe
        Target =>
            target()
        Distractor =>
            return p.distractor


#! The law of the stored class at each feature of one word's image.
export define image_law(p : RemDesign, word : Int) : Real[Fin 2, Fin 4] !{} =
    let values <- studied(word)
    traverse(for k : Fin 2. k, k -> stored_law(p, values[k], k))

#! Study and test: the stored class of each feature of each image is drawn
#! from its law, the odds of both probes are read from the four classes, and
#! the record of both responses is observed at once, so that the four
#! records receive the joint law that the shared store induces. A record is
#! numbered 2 r + a for the rejection r of the distractor and the acceptance
#! a of the target.
export program study_and_test(first : Real[Fin 2, Fin 4], second : Real[Fin 2, Fin 4], against_d : Real[Fin 2, Fin 4], against_t : Real[Fin 2, Fin 4], record : Int) : Trial -> Trial
    let first0 = first[0]
    let first1 = first[1]
    let second0 = second[0]
    let second1 = second[1]
    marginalize a : Stored <- Categorical(probs=first0)
        marginalize b : Stored <- Categorical(probs=first1)
            marginalize c : Stored <- Categorical(probs=second0)
                marginalize e : Stored <- Categorical(probs=second1)
                    let odds_d = 0.5 * (against_d[0, a] * against_d[1, b] + against_d[0, c] * against_d[1, e])
                    let odds_t = 0.5 * (against_t[0, a] * against_t[1, b] + against_t[0, c] * against_t[1, e])
                    let rejects = select(odds_d < 1.0, 1, 0)
                    let accepts = select(odds_t > 1.0, 1, 0)
                    let outcome = for r : Fin 4. select(r / 2 == rejects && r % 2 == accepts, 1.0, 0.0)
                    observe record <- Categorical(probs=outcome)
    return record

#! The value of a record of the study and test with its log weight.
export define tested(first : Real[Fin 2, Fin 4], second : Real[Fin 2, Fin 4], against_d : Real[Fin 2, Fin 4], against_t : Real[Fin 2, Fin 4], record : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        study_and_test(first, second, against_d, against_t, record)

#! The study and the rating of one probe: the stored classes are drawn as in
#! `study_and_test`, and the rating is the number of criteria that the odds
#! of the probe exceed.
export program rated(first : Real[Fin 2, Fin 4], second : Real[Fin 2, Fin 4], against : Real[Fin 2, Fin 4], criteria : Real[Fin 5], category : Int) : Trial -> Trial
    let first0 = first[0]
    let first1 = first[1]
    let second0 = second[0]
    let second1 = second[1]
    marginalize a : Stored <- Categorical(probs=first0)
        marginalize b : Stored <- Categorical(probs=first1)
            marginalize c : Stored <- Categorical(probs=second0)
                marginalize e : Stored <- Categorical(probs=second1)
                    let odds = 0.5 * (against[0, a] * against[1, b] + against[0, c] * against[1, e])
                    let exceeded = sum(for j : Fin 5. select(odds > criteria[j], 1, 0))
                    let outcome = for r : Fin 6. select(r == exceeded, 1.0, 0.0)
                    observe category <- Categorical(probs=outcome)
    return category

define rated_weight(first : Real[Fin 2, Fin 4], second : Real[Fin 2, Fin 4], against : Real[Fin 2, Fin 4], criteria : Real[Fin 5], category : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        rated(first, second, against, criteria, category)

#! REM.1 on the two-feature study of Fig. 1.
export module Rem : Recognition
    export family Params : Type = RemDesign
    export family Status : Type = Probe

    export define mass(p : RemDesign, status : Probe, criteria : Real[Fin 5], category : Int) : Real !{} =
        let first <- image_law(p, 0)
        let second <- image_law(p, 1)
        let values <- shown(p, status)
        let against <- ratio_table(p, values)
        let run <- rated_weight(first, second, against, criteria, category)
        return exp(weight_value(run[1]))
```

## The echo of MINERVA 2

In [MINERVA 2](traces.qvr.md#minerva-2) ([Hintzman, 1984](../memory_mechanisms.qvr.md#hintzman-1984)), a probe is rated by the intensity of its echo against the criteria. `Minerva` is the model of one studied event with two features, each stored with probability $L$ independently, so that the stored trace takes one of four masks. Its parameters are $L$, the studied event and the lure. A probe receives the rating that `C.rating` gives its intensity, so that an intensity equal to a criterion counts as exceeding it. `encoded` sums the observation of a record over the masks.

```qvr
object Mask : FinSet 4

#! The parameters of one studied event with two features.
export record Encoding {storage : Real, event : Real[Fin 2], lure : Real[Fin 2]}

#! The features kept by each of the four encoding masks: both, the first,
#! the second, and neither.
export define keep(mask : Int) : Bool[Fin 2] !{} =
    return [mask == 0 || mask == 1, mask == 0 || mask == 2]

#! The probabilities of the four masks when each feature is stored with
#! probability `storage`.
export define masks(storage : Real) : Real[Fin 4] !{} =
    let l = storage
    return [l * l, l * (1.0 - l), (1.0 - l) * l, (1.0 - l) * (1.0 - l)]

#! The features of a probe: the studied event or the lure.
export define probed(p : Encoding, status : Probe) : Real[Fin 2] !{} =
    case status
        Target =>
            return p.event
        Distractor =>
            return p.lure

#! The intensity of the echo of a probe from the event stored under a mask.
export define intensity(event : Real[Fin 2], probe : Real[Fin 2], mask : Int) : Real !{} =
    let kept <- keep(mask)
    let trace <- Trace.masked[2](event, kept)
    let memory <- Trace.stored[1, 2]([trace])
    let echo <- Trace.Minerva.read[2, 2](memory, probe)
    return echo.intensity

#! The encoding: the mask is drawn and summed out, and a record is observed
#! from the row of its law at the mask.
export program encoded(law : Real[Fin 4], records : Real[Fin 4, Fin 6], record : Int) : Trial -> Trial
    marginalize mask : Mask <- Categorical(probs=law)
        let outcome = records[mask]
        observe record <- Categorical(probs=outcome)
    return record

define encoded_weight(law : Real[Fin 4], records : Real[Fin 4, Fin 6], record : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        encoded(law, records, record)

#! MINERVA 2 with one studied event of two features.
export module Minerva : Recognition
    export family Params : Type = Encoding
    export family Status : Type = Probe

    export define mass(p : Encoding, status : Probe, criteria : Real[Fin 5], category : Int) : Real !{} =
        let law <- masks(p.storage)
        let ratings <- traverse(for k : Fin 4. int(k), k -> rated(k))
        let records = for k : Fin 4, c : Fin 6. select(int(c) == ratings[k], 1.0, 0.0)
        let run <- encoded_weight(law, records, category)
        return exp(weight_value(run[1]))
    where
        define rated(mask : Int) : Int !{} =
            let probe <- probed(p, status)
            let evidence <- intensity(p.event, probe, mask)
            C.rating[5](evidence, criteria)
```

## Examples

The first tests check the dual-process law against integration of the normal density, at $R = 0.3$, $d' = 1.1$ and the criteria $(-0.8, -0.2, 0.3, 0.8, 1.4)$, and the $z$-transformed ROCs of Fig. 3 of Yonelinas (1994) against an independent least-squares fit at the false-alarm rates $0.1, \ldots, 0.9$. The REM test checks the rated law of the target and of two distractors, at the parameters of Fig. 1 with $u^* = 1/2$ and two attempts, against an exact computation in rational arithmetic that groups the stored values of each coordinate by the ratio they give, not by the quotient above. It also checks that the rate of the target above one criterion at one is the probability of a hit in the joint law of the records of the Fig. 1 study. The MINERVA 2 test checks the law at $L = 1/2$ and $L = 3/10$ against the four masks worked by hand. The properties check the two laws of the signature for each instance.

```qvr
module DualLaws = Laws(DualProcess)
module DualRoc = Roc(DualProcess)
module RemLaws = Laws(Rem)
module MinervaLaws = Laws(Minerva)

define strengths() : Strengths !{} =
    return {recollection = 0.3, separation = 1.1}

define cuts() : Real[Fin 5] !{} =
    return [-0.8, -0.2, 0.3, 0.8, 1.4]

define dual(item : Item, question : Question, category : Int) : Real !{} =
    let p <- strengths()
    let criteria <- cuts()
    DualProcess.mass(p, {item = item, question = question}, criteria, category)

define dual_total(item : Item, question : Question) : Real !{} =
    let p <- strengths()
    let criteria <- cuts()
    DualLaws.total(p, {item = item, question = question}, criteria)

define dual_rise(item : Item, question : Question, shift : Real) : Real !{} =
    let p <- strengths()
    let criteria <- cuts()
    DualLaws.rise(p, {item = item, question = question}, criteria, shift)

define zroc(recollection : Real, separation : Real) : Real[Fin 2] !{} =
    let p : Strengths = {recollection = recollection, separation = separation}
    let criteria = for i : Fin 9. -ndtri(0.1 * real(i + 1))
    DualRoc.zline[9](p, {item = Named, question = OldNew}, {item = Lure, question = OldNew}, criteria)

test "the dual-process law against integration of the normal density" [numbers=float64] =
    expect dual(Named, WhichList, 0) == 0.020101591871201259581 within 1e-12
    expect dual(Named, WhichList, 5) == 0.56746200446773315389 within 1e-12
    expect dual(Other, WhichList, 0) == 0.32010159187120125958 within 1e-12
    expect dual(Other, WhichList, 3) == 0.11916322545935547398 within 1e-12
    expect dual(Lure, OldNew, 2) == 0.19717113162805566035 within 1e-12
    expect dual(Lure, OldNew, 5) == 0.080756659233771046496 within 1e-12

test "the z-transformed ROCs of Fig. 3 against an independent fit" [numbers=float64] =
    expect zroc(0.33, 0.42) == [0.802213761751175216, 0.78428898142516403239] within 1e-12
    expect zroc(0.67, 0.42) == [1.2864847544851770082, 0.61345702561481368404] within 1e-12
    expect zroc(0.5, 0.94) == [1.4026680008829323254, 0.78910895886541885279] within 1e-12

property "the dual-process ratings sum to one" [numbers=float64] forall (item : Item, question : Question) =
    expect dual_total(item, question) == 1.0 within 1e-12

property "raising the dual-process criteria lowers every cumulative rate" [numbers=float64] forall (item : Item, question : Question, shift : Real in [0, 1/4, 1]) =
    expect dual_rise(item, question, shift) == 0.0 within 1e-15

define rem_design(first : Int, second : Int) : RemDesign !{} =
    return {known_rate = 0.4, copying = 0.7, attempt_rate = 0.5, attempts = 2, distractor = [first, second]}

define rem_cuts() : Real[Fin 5] !{} =
    return [0.5, 0.8, 1.0, 1.5, 3.0]

define rem(first : Int, status : Probe, category : Int) : Real !{} =
    let p <- rem_design(first, 3)
    let criteria <- rem_cuts()
    Rem.mass(p, status, criteria, category)

define rem_total(first : Int, status : Probe) : Real !{} =
    let p <- rem_design(first, 3)
    let criteria <- rem_cuts()
    RemLaws.total(p, status, criteria)

define rem_rise(first : Int, status : Probe, shift : Real) : Real !{} =
    let p <- rem_design(first, 3)
    let criteria <- rem_cuts()
    RemLaws.rise(p, status, criteria, shift)

define target_hit() : Real !{} =
    let p <- rem_design(2, 3)
    RemLaws.rate(p, Target, [1.0, 1.0, 1.0, 1.0, 1.0], 5)

# The values are our own: rem_rated.py computes each law exactly.
test "the rated REM law against exact rational arithmetic" [numbers=float64] =
    expect rem(2, Target, 0) == 0.21962550959625832 within 1e-12
    expect rem(2, Target, 3) == 0.145269657 within 1e-12
    expect rem(2, Target, 5) == 0.53527366239744 within 1e-12
    expect rem(2, Distractor, 0) == 0.72735244022016 within 1e-12
    expect rem(2, Distractor, 1) == 0.17270272627968 within 1e-12
    expect rem(2, Distractor, 5) == 0.00596827185984 within 1e-12
    expect rem(6, Distractor, 0) == 0.3506520035260758 within 1e-12
    expect rem(6, Distractor, 2) == 0.019648082716130562 within 1e-12
    expect rem(6, Distractor, 5) == 0.536603978077248 within 1e-12

# The joint law of the Fig. 1 records gives a hit with probability
# 0.018858813095563396 + 0.6761595063018766.
test "the rate of the target above one is the hit rate of the joint law" [numbers=float64] =
    expect target_hit() == 0.69501831939744 within 1e-12

property "the REM ratings sum to one" [numbers=float64] forall (first : Int in [2, 6], status : Probe) =
    expect rem_total(first, status) == 1.0 within 1e-12

property "raising the REM criteria lowers every cumulative rate" [numbers=float64] forall (first : Int in [2, 6], status : Probe, shift : Real in [0, 1/4, 2]) =
    expect rem_rise(first, status, shift) == 0.0 within 1e-15

define encoding(storage : Real) : Encoding !{} =
    return {storage = storage, event = [1.0, 1.0], lure = [1.0, -1.0]}

define minerva_cuts() : Real[Fin 5] !{} =
    return [-0.1, 0.05, 0.1, 0.5, 0.9]

define minerva(storage : Real, status : Probe, category : Int) : Real !{} =
    let p <- encoding(storage)
    let criteria <- minerva_cuts()
    Minerva.mass(p, status, criteria, category)

define minerva_total(storage : Real, status : Probe) : Real !{} =
    let p <- encoding(storage)
    let criteria <- minerva_cuts()
    MinervaLaws.total(p, status, criteria)

define minerva_rise(storage : Real, status : Probe, shift : Real) : Real !{} =
    let p <- encoding(storage)
    let criteria <- minerva_cuts()
    MinervaLaws.rise(p, status, criteria, shift)

# The target (1, 1) has intensity 1 when both features are stored, 1/8 when
# one is, and 0 when neither is; the lure (1, -1) has 0, 1/8, -1/8 and 0.
test "the MINERVA 2 ratings of a target and a lure" [numbers=float64] =
    expect minerva(0.5, Target, 5) == 0.25 within 1e-15
    expect minerva(0.5, Target, 3) == 0.5 within 1e-15
    expect minerva(0.5, Target, 1) == 0.25 within 1e-15
    expect minerva(0.5, Distractor, 0) == 0.25 within 1e-15
    expect minerva(0.5, Distractor, 1) == 0.5 within 1e-15
    expect minerva(0.5, Distractor, 3) == 0.25 within 1e-15
    expect minerva(0.3, Target, 5) == 0.09 within 1e-15
    expect minerva(0.3, Target, 3) == 0.42 within 1e-15
    expect minerva(0.3, Distractor, 1) == 0.58 within 1e-15
    expect minerva(0.3, Distractor, 4) == 0.0 within 0

property "the MINERVA 2 ratings sum to one" [numbers=float64] forall (storage : Real in [0, 3/10, 1/2, 1], status : Probe) =
    expect minerva_total(storage, status) == 1.0 within 1e-15

property "raising the MINERVA 2 criteria lowers every cumulative rate" [numbers=float64] forall (storage : Real in [3/10, 1/2], status : Probe, shift : Real in [0, 1/10, 1/2]) =
    expect minerva_rise(storage, status, shift) == 0.0 within 1e-15
```

## References

- Hintzman, D. L. (1984). MINERVA 2: A simulation model of human memory. *Behavior Research Methods, Instruments, & Computers*, 16(2), 96–101. [doi:10.3758/BF03202365](https://doi.org/10.3758/BF03202365)
- Shiffrin, R. M., & Steyvers, M. (1997). A model for recognition memory: REM—retrieving effectively from memory. *Psychonomic Bulletin & Review*, 4(2), 145–166. [doi:10.3758/BF03209391](https://doi.org/10.3758/BF03209391)
- Yonelinas, A. P. (1994). Receiver-operating characteristics in recognition memory: Evidence for a dual-process model. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, 20(6), 1341–1354. [doi:10.1037/0278-7393.20.6.1341](https://doi.org/10.1037/0278-7393.20.6.1341)
