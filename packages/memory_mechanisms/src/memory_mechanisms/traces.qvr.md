---
title: "Memory for separate occurrences"
description: "Multiple-trace memory: the MINERVA 2 echo as an associative store with a cubic match, and feature masking."
---

Memory for an event depends on the number of times the event occurred and on when. In multiple-trace models, every occurrence leaves its own trace, and properties such as familiarity and the effect of repetition arise from all the traces together. This module gives the echo of MINERVA 2. Base-level activation in ACT-R, the other computation of this kind, is the strength of a history in [`memory_mechanisms.forgetting`](forgetting.qvr.md#the-strength-of-a-history).

## The echo in MINERVA 2

In MINERVA 2 ([Hintzman, 1984](https://doi.org/10.3758/BF03202365)), a probe $q$ and the traces $t_1, \ldots, t_N$ are vectors with entries $-1$, $0$ and $1$, where 0 means that a feature is absent or unknown. Let $U_i$ be the number of features that are nonzero in $q$ or in $t_i$. The activation of trace $i$ is the cube of its similarity to the probe,

$$a_i = \Big(\frac{q^{\top} t_i}{U_i}\Big)^3.$$

All traces together return an echo with intensity $\sum_i a_i$ and content $\sum_i a_i t_i$. The intensity is the model's measure of familiarity. The content can be nonzero at features where the probe is zero, which is how the model recalls one member of a studied pair from the other.

The echo is the read of an [associative store](association.qvr.md#association-matrices) whose match is the cubed similarity and whose value for trace $t_i$ is the pair $(1, t_i)$, kept as an `Echo` record. `Minerva` is this instance of `AssociativeStore`: `Minerva.bind` keeps a trace with its key, value and gain, `Minerva.match` is the activation $a_i$, and `Minerva.read` returns the `Echo` with both parts. Since the read is a sum of weighted values, `Minerva` satisfies superposition, which a property below checks. `stored` studies the rows of a matrix of events in order, binding each to $(1, t_i)$ with gain 1, and the read adds the traces with a fold over the stored list, latest first. Two equal rows are two traces, and each adds to the echo. Since the activations are signed and are not normalized, a trace that matches the opposite of the probe lowers the intensity. A row of zeros adds nothing to either part of the echo. `Minerva.match` takes $a_i = 0$ when $U_i = 0$, which arises only when the probe is zero as well, and a matrix with no rows gives an intensity of zero and a content of zeros.

The type checker establishes that the probe and every trace have the same number of features. It does not restrict the entries to $-1$, $0$ and $1$, and for other entries the similarity is no longer bounded by one in absolute value. The [section on MINERVA 2](#minerva-2) below says when the echo can be computed without storing each trace.

In Hintzman's model each feature of an event is stored with some probability. `masked` takes an event and a Boolean vector that says which features were stored, and sets the others to zero. Drawing that vector is left to the caller.

The following block defines `Echo`, `Minerva`, `stored` and `masked`.

```qvr
import std.data as D
import memory_mechanisms.association as A

export family Echo[n : Nat] : Type = {intensity : Real, content : Real[Fin n]}

#! One trace of MINERVA 2: its features as key, (1, t) as value, and a gain.
export family Kept[n : Nat, m : Nat] : Type = {key : Real[Fin m], value : Echo[n], gain : Real}

#! MINERVA 2 as an associative store: the cubed similarity as match, (1, t) as value.
export module Minerva : A.AssociativeStore
    export family Key[m : Nat] : Type = Real[Fin m]
    export family Value[n : Nat] : Type = Echo[n]
    export family Memory[n : Nat, m : Nat] : Type = D.List[Kept[n, m]]
    export define empty[n : Nat, m : Nat]() : D.List[Kept[n, m]] !{} =
        return D.Nil
    export define bind[n : Nat, m : Nat](store : D.List[Kept[n, m]], key : Real[Fin m], value : Echo[n], gain : Real) : D.List[Kept[n, m]] !{} =
        return D.Cons({key = key, value = value, gain = gain}, store)
    export define match[m : Nat](key : Real[Fin m], cue : Real[Fin m]) : Real !{} =
        let support = sum(select((cue != 0.0) || (key != 0.0), 1.0, 0.0))
        if support == 0.0 then
            return 0.0
        else
            let similarity = sum(cue * key) / support
            return similarity * similarity * similarity
    export define combine[n : Nat](left : Echo[n], right : Echo[n]) : Echo[n] !{} =
        return {intensity = left.intensity + right.intensity, content = left.content + right.content}
    export define weigh[n : Nat](weight : Real, value : Echo[n]) : Echo[n] !{} =
        return {intensity = weight * value.intensity, content = weight * value.content}
    export define read[n : Nat, m : Nat](store : D.List[Kept[n, m]], cue : Real[Fin m]) : Echo[n] !{} =
        D.fold_left[Kept[n, m], Echo[n]](add, {intensity = 0.0, content = for i : Fin n. 0.0}, store)
    where
        define add(total : Echo[n], trace : Kept[n, m]) : Echo[n] !{} =
            let activation <- match[m](trace.key, cue)
            let added <- weigh[n](trace.gain * activation, trace.value)
            combine[n](total, added)

#! Study each row of a matrix of events once.
export define stored[k : Nat, n : Nat](events : Real[Fin k, Fin n]) : D.List[Kept[n, n]] !{} =
    let start <- Minerva.empty[n, n]()
    fold(events, start, store -> event -> study(store, event))
where
    define study(store : D.List[Kept[n, n]], event : Real[Fin n]) : D.List[Kept[n, n]] !{} =
        Minerva.bind[n, n](store, event, {intensity = 1.0, content = event}, 1.0)

export define masked[n : Nat](event : Real[Fin n], keep : Bool[Fin n]) : Real[Fin n] !{} =
    return select(keep, event, 0.0)
```

## Examples

The first test illustrates cued recall on one case. The pair $(1, -1)$ is stored along with the trace $(0, 1)$, and the probe $(1, 0)$ gives the first feature alone. The first trace has similarity $1/2$ and the second $0$, so the intensity is $1/8$ and the second feature is recalled with strength $-1/8$.

```qvr
define echo[k : Nat, n : Nat](cue : Real[Fin n], events : Real[Fin k, Fin n]) : Echo[n] !{} =
    let memory <- stored[k, n](events)
    Minerva.read[n, n](memory, cue)

define paired_associate(intensity : Bool) : Real !{} =
    let result <- echo[2, 2]([1.0, 0.0], [[1.0, -1.0], [0.0, 1.0]])
    if intensity then
        return result.intensity
    else
        return result.content[1]

test "a partial probe recalls a feature outside the probe support" =
    expect paired_associate(true) == 1/8 exactly
    expect paired_associate(false) == -1/8 exactly
```

The next test checks that copies of a trace count separately and that activations are signed. Two copies of the trace $(-1, 1)$ and one of $(1, -1)$, probed with $(1, 0)$, have activations $-1/8$, $-1/8$ and $1/8$, so the intensity is $-1/8$ and the content is $(3/8, -3/8)$. No weighting of the traces by nonnegative weights that sum to one could give a negative intensity. The test after it checks that a memory with no traces returns an echo of zero.

```qvr
define duplicates(index : Int) : Real !{} =
    let result <- echo[3, 2]([1.0, 0.0], [[-1.0, 1.0], [-1.0, 1.0], [1.0, -1.0]])
    if index < 0 then
        return result.intensity
    else
        return result.content[index]

define empty_echo(index : Int) : Real !{} =
    let nothing : Real[Fin 0, Fin 2] = []
    let result <- echo[0, 2]([1.0, 0.0], nothing)
    if index < 0 then
        return result.intensity
    else
        return result.content[index]

test "duplicate traces add separately and an opposite trace subtracts" =
    expect duplicates(-1) == -1/8 exactly
    expect duplicates(0) == 3/8 exactly
    expect duplicates(1) == -3/8 exactly

test "an empty memory returns nothing" [numbers=float64] =
    expect empty_echo(-1) == 0.0 within 0
    expect empty_echo(0) == 0.0 within 0
    expect empty_echo(1) == 0.0 within 0
```

The final test gives two sets of four traces over three features. In both sets each feature has mean zero and each pair of features has the same sum of products, since the second set is the first with every sign reversed. The probe $(1, 1, 1)$ has an echo of intensity $1 - 3/27 = 8/9$ for the first set and $-8/9$ for the second. A matrix of associations between pairs of features is thus the same for both sets and cannot determine the echo, which depends on a third-order statistic of the traces.

```qvr
define parity_fixture(positive : Bool) : Real !{} =
    let sign = select(positive, 1.0, -1.0)
    let first : Real[Fin 3] = [1.0, 1.0, 1.0]
    let second : Real[Fin 3] = [1.0, -1.0, -1.0]
    let third : Real[Fin 3] = [-1.0, 1.0, -1.0]
    let fourth : Real[Fin 3] = [-1.0, -1.0, 1.0]
    let traces : Real[Fin 4, Fin 3] = [sign * first, sign * second, sign * third, sign * fourth]
    let result <- echo[4, 3]([1.0, 1.0, 1.0], traces)
    return result.intensity

test "opposite trace parities have different echoes despite equal first and second moments" =
    expect parity_fixture(true) == 8/9 exactly
    expect parity_fixture(false) == -8/9 exactly

module MinervaLaw = A.Superposition(Minerva)

define minerva_gap(gain : Real, first : Real, cue : Real) : Real !{} =
    let memory <- stored[2, 3]([[1.0, -1.0, 0.0], [0.0, 1.0, 1.0]])
    let event = [first, 1.0, -1.0]
    let value : Echo[3] = {intensity = 1.0, content = event}
    let left <- MinervaLaw.bound[3, 3](memory, event, value, gain, [cue, 1.0, 0.0])
    let right <- MinervaLaw.superposed[3, 3](memory, event, value, gain, [cue, 1.0, 0.0])
    return abs(left.intensity - right.intensity) + max(abs(left.content - right.content))

property "the echo satisfies superposition" [numbers=float64] forall (gain : Real in [0, 1, 1/2], first : Real in [-1, 0, 1], cue : Real in [-1, 0, 1]) =
    expect minerva_gap(gain, first, cue) == 0.0 within 1e-12
```

## MINERVA 2

In MINERVA 2 ([Hintzman, 1984](../memory_mechanisms.qvr.md#hintzman-1984)), the state is one ternary feature vector $t_i$ for each studied occurrence. For a probe $q$, let $U_i$ be the number of coordinates that are nonzero in the probe or in the trace. Equations 1–4 give the activation $a_i=(q^\top t_i/U_i)^3$, the intensity $\sum_i a_i$, and the content $\sum_i a_i t_i$, which `Minerva.read` computes together as a single weighted sum of the values $(1,t_i)$. When $U_i=0$ the normalization in the printed formula is undefined, and the implementation assigns that trace zero activation.

The model's parameter $L$ is the probability that a feature survives study. A client represents that event by drawing a mask and passing the surviving features to `masked`. The [recognition example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/experiments.qvr.md) of the workspace enumerates the independent masks of two features at $L=1/2$ and then tests the same stored trace with two probes.

The matrix representation extends to traces with arbitrary supports. For a fixed trace support $S$, the cubic numerator equals $\langle q^{\otimes3},t_i^{\otimes3}\rangle$. Store a separate matrix for each support, with key $t_i^{\otimes3}$ and value $(1,t_i)$, read each block with $q^{\otimes3}$, divide by $|S\cup\operatorname{supp}(q)|^3$, and sum over the supports. This is an exact algebraic compression of the realized echo, though the number of occupied supports and of cubic features can make the direct sum over traces cheaper.

A matrix of second moments alone fails even when every trace has full support. Consider the four ternary sign vectors of length three whose coordinates have a positive product and the four whose coordinates have a negative product. The two sets have identical first and second moments, but their intensities against the probe $(1,1,1)$ are $8/9$ and $-8/9$, respectively. The [`traces` module](traces.qvr.md) tests these two values.

A threshold on the intensity yields an old/new judgment or a confidence category, and comparing two intensities yields the preferred alternative, given a rule for ties. A partial probe can return content in coordinates that it lacks, which gives a paired-associate readout. Two finite checks correspond to these readouts: the recognition example checks that one encoding event is shared by the two judgments that follow it, and a test in the `traces` module checks that a partially specified cue recalls a feature outside its support.

The translation extends to trace erasure that the experiment specifies, provided that the two representations use the same masks. The compressed echo alone does not identify which occurrence was erased. Iterative normalization of the echo and the learning-to-criterion simulations of the source require further design choices, and the package makes none of them.

## References

- Hintzman, D. L. (1984). MINERVA 2: A simulation model of human memory. *Behavior Research Methods, Instruments, & Computers*, 16(2), 96–101. [doi:10.3758/BF03202365](https://doi.org/10.3758/BF03202365)
