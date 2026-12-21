---
title: "Memory for separate occurrences"
description: "Multiple-trace computations: the MINERVA 2 echo for familiarity and cued recall, feature masking, and base-level activation in ACT-R."
---

Memory for an event depends on the number of times the event occurred and on when. In multiple-trace models, every occurrence leaves its own trace, and properties such as familiarity and the effect of repetition arise from all the traces together. This module gives two computations of this kind: the echo of MINERVA 2 and base-level activation in ACT-R.

## The echo in MINERVA 2

In MINERVA 2 ([Hintzman, 1984](https://doi.org/10.3758/BF03202365)), a probe $q$ and the traces $t_1, \ldots, t_N$ are vectors with entries $-1$, $0$ and $1$, where 0 means that a feature is absent or unknown. Let $U_i$ be the number of features that are nonzero in $q$ or in $t_i$. The activation of trace $i$ is the cube of its similarity to the probe,

$$a_i = \Big(\frac{q^{\top} t_i}{U_i}\Big)^3.$$

All traces together return an echo with intensity $\sum_i a_i$ and content $\sum_i a_i t_i$. The intensity is the model's measure of familiarity. The content can be nonzero at features where the probe is zero, which is how the model recalls one member of a studied pair from the other.

`echo` takes the probe and a matrix whose rows are the traces, and returns an `Echo` record with both parts. It computes the activations and the weighted traces row by row and adds each in the order of the rows, with one fold per part. Two equal rows are two traces, and each adds to the echo. Since the activations are signed and are not normalized, a trace that matches the opposite of the probe lowers the intensity. A row of zeros adds nothing to either part of the echo. `echo` takes $a_i = 0$ when $U_i = 0$, which arises only when the probe is zero as well, and a matrix with no rows gives an intensity of zero and a content of zeros.

The type checker establishes that the probe and every trace have the same number of features. It does not restrict the entries to $-1$, $0$ and $1$, and for other entries the similarity is no longer bounded by one in absolute value. The [section on MINERVA 2](#minerva-2) below says when the echo can be computed without storing each trace.

In Hintzman's model each feature of an event is stored with some probability. `masked` takes an event and a Boolean vector that says which features were stored, and sets the others to zero. Drawing that vector is left to the caller.

## Base-level activation in ACT-R

In ACT-R ([Anderson et al., 2004](https://doi.org/10.1037/0033-295X.111.4.1036)), a fact that was used at times $t_1, \ldots, t_N$ before the present has base-level activation

$$A = \log \sum_{i=1}^{N} t_i^{-d},$$

which increases with practice and decreases with time at a rate set by the decay $d$. `base_level` computes $A$ from a vector of ages as a log-sum-exp of the terms $-d \log t_i$. For a fact that has never been used it returns $-\infty$, the logarithm of an empty sum.

The ages must be positive, and `base_level` does not check them: an age of zero gives $+\infty$ when $d > 0$, and a negative age has no real logarithm. The activation that ACT-R adds for the current context is not included.

The following block defines `Echo`, `echo`, `masked` and `base_level`. The helpers `activation` and `contribution` are private.

```qvr
import memory_mechanisms.association as A

export family Echo[n : Nat] : Type = {intensity : Real, content : Real[Fin n]}

define activation[n : Nat](cue : Real[Fin n], trace : Real[Fin n]) : Real !{} =
    let support = sum(select((cue != 0.0) || (trace != 0.0), 1.0, 0.0))
    if support == 0.0 then
        return 0.0
    else
        let product <- A.dot[n](cue, trace)
        let similarity = product / support
        return similarity * similarity * similarity

define contribution[n : Nat](cue : Real[Fin n], trace : Real[Fin n]) : Real[Fin n] !{} =
    let weight <- activation[n](cue, trace)
    return weight * trace

export define echo[k : Nat, n : Nat](cue : Real[Fin n], traces : Real[Fin k, Fin n]) : Echo[n] !{} =
    let weights <- traverse(traces, trace -> activation(cue, trace))
    let parts <- traverse(traces, trace -> contribution(cue, trace))
    let intensity = fold(weights, 0.0, total -> weight -> total + weight)
    let content = fold(parts, 0.0 * cue, total -> part -> total + part)
    return {intensity = intensity, content = content}

export define masked[n : Nat](event : Real[Fin n], keep : Bool[Fin n]) : Real[Fin n] !{} =
    return select(keep, event, 0.0)

export define base_level[k : Nat](ages : Real[Fin k], decay : Real) : Real !{} =
    return logsumexp_over(ages, age -> -decay * log(age))
```

## Examples

The first test illustrates cued recall on one case. The pair $(1, -1)$ is stored along with the trace $(0, 1)$, and the probe $(1, 0)$ gives the first feature alone. The first trace has similarity $1/2$ and the second $0$, so the intensity is $1/8$ and the second feature is recalled with strength $-1/8$. The second test checks base-level activation for uses 1 and 4 units ago with $d = 1/2$, where $A = \log(1 + 1/2)$, to within $10^{-14}$ in double precision.

```qvr
define paired_associate(intensity : Bool) : Real !{} =
    let result <- echo[2, 2]([1.0, 0.0], [[1.0, -1.0], [0.0, 1.0]])
    if intensity then
        return result.intensity
    else
        return result.content[1]

test "a partial probe recalls a feature outside the probe support" =
    expect paired_associate(true) == 1/8 exactly
    expect paired_associate(false) == -1/8 exactly

test "two earlier uses contribute distinct decayed strengths" [numbers=float64] =
    expect two_uses() == 0.4054651081081644 within 1e-14
```

The next test checks that copies of a trace count separately and that activations are signed. Two copies of the trace $(-1, 1)$ and one of $(1, -1)$, probed with $(1, 0)$, have activations $-1/8$, $-1/8$ and $1/8$, so the intensity is $-1/8$ and the content is $(3/8, -3/8)$. No weighting of the traces by nonnegative weights that sum to one could give a negative intensity. The test after it checks the two empty cases: a memory with no traces returns an echo of zero, and a fact with no uses has a base-level activation of $-\infty$.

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

define unused(decay : Real) : Bool !{} =
    let never : Real[Fin 0] = []
    let level <- base_level[0](never, decay)
    return level == log(0.0)

define two_uses() : Real !{} =
    base_level[2]([1.0, 4.0], 0.5)

test "duplicate traces add separately and an opposite trace subtracts" =
    expect duplicates(-1) == -1/8 exactly
    expect duplicates(0) == 3/8 exactly
    expect duplicates(1) == -3/8 exactly

test "an empty memory returns nothing" [numbers=float64] =
    expect empty_echo(-1) == 0.0 within 0
    expect empty_echo(0) == 0.0 within 0
    expect empty_echo(1) == 0.0 within 0
    expect unused(0.5)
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
```

## MINERVA 2

In MINERVA 2 ([Hintzman, 1984](../memory_mechanisms.qvr.md#hintzman-1984)), the state is one ternary feature vector $t_i$ for each studied occurrence. For a probe $q$, let $U_i$ be the number of coordinates that are nonzero in the probe or in the trace. Equations 1–4 give the activation $a_i=(q^\top t_i/U_i)^3$, the intensity $\sum_i a_i$, and the content $\sum_i a_i t_i$, which `traces.echo` computes together as a single weighted sum of the values $(1,t_i)$. When $U_i=0$ the normalization in the printed formula is undefined, and the implementation assigns that trace zero activation.

The model's parameter $L$ is the probability that a feature survives study. A client represents that event by drawing a mask and passing the surviving features to `masked`. The [recognition example](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples/experiments.qvr.md) of the workspace enumerates the independent masks of two features at $L=1/2$ and then tests the same stored trace with two probes.

The matrix representation extends to traces with arbitrary supports. For a fixed trace support $S$, the cubic numerator equals $\langle q^{\otimes3},t_i^{\otimes3}\rangle$. Store a separate matrix for each support, with key $t_i^{\otimes3}$ and value $(1,t_i)$, read each block with $q^{\otimes3}$, divide by $|S\cup\operatorname{supp}(q)|^3$, and sum over the supports. This is an exact algebraic compression of the realized echo, though the number of occupied supports and of cubic features can make the direct sum over traces cheaper.

A matrix of second moments alone fails even when every trace has full support. Consider the four ternary sign vectors of length three whose coordinates have a positive product and the four whose coordinates have a negative product. The two sets have identical first and second moments, but their intensities against the probe $(1,1,1)$ are $8/9$ and $-8/9$, respectively. The [`traces` module](traces.qvr.md) tests these two values.

A threshold on the intensity yields an old/new judgment or a confidence category, and comparing two intensities yields the preferred alternative, given a rule for ties. A partial probe can return content in coordinates that it lacks, which gives a paired-associate readout. Two finite checks correspond to these readouts: the recognition example checks that one encoding event is shared by the two judgments that follow it, and a test in the `traces` module checks that a partially specified cue recalls a feature outside its support.

The translation extends to trace erasure that the experiment specifies, provided that the two representations use the same masks. The compressed echo alone does not identify which occurrence was erased. Iterative normalization of the echo and the learning-to-criterion simulations of the source require further design choices, and the package makes none of them.

## References

- Anderson, J. R., Bothell, D., Byrne, M. D., Douglass, S., Lebiere, C., & Qin, Y. (2004). An integrated theory of the mind. *Psychological Review*, 111(4), 1036–1060. [doi:10.1037/0033-295X.111.4.1036](https://doi.org/10.1037/0033-295X.111.4.1036)
- Hintzman, D. L. (1984). MINERVA 2: A simulation model of human memory. *Behavior Research Methods, Instruments, & Computers*, 16(2), 96–101. [doi:10.3758/BF03202365](https://doi.org/10.3758/BF03202365)
