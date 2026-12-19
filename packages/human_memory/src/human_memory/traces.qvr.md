---
title: "Memory for separate occurrences"
description: "Multiple-trace computations: the MINERVA 2 echo for familiarity and cued recall, feature masking, and base-level activation in ACT-R."
---

In some models, every occurrence of an event leaves its own trace, and properties of memory such as familiarity and the effect of repetition arise from all the traces together. This module gives two computations of this kind.

## The echo in MINERVA 2

In MINERVA 2 ([Hintzman, 1984](https://doi.org/10.3758/BF03202365)), a probe $q$ and the traces $t_1, \ldots, t_N$ are vectors with entries $-1$, $0$, and $1$, where 0 means that a feature is absent or unknown. Let $U_i$ be the number of features that are nonzero in $q$ or $t_i$. The activation of trace $i$ is the cube of its similarity to the probe,

$$a_i = \Big(\frac{q^{\top} t_i}{U_i}\Big)^3,$$

and all traces together return an echo with intensity $\sum_i a_i$ and content $\sum_i a_i t_i$. The intensity serves as a measure of familiarity. The content can include features that the probe lacks, which is how the model recalls one member of a pair from the other. `echo` computes both, taking $a_i = 0$ if $U_i = 0$. The traces are the rows of a matrix, and two equal rows are two traces, each of which adds to the echo. The activations can be negative and are not normalized, so a trace that matches the opposite of the probe lowers the intensity. A row of zeros adds nothing to either part of the echo. `echo` computes the activations and the weighted traces row by row and adds them in the order of the rows, a fold for each part of the echo. [Reductions between models](../../docs/REDUCTIONS.md#minerva-2) discusses when the echo can be computed without storing each trace.

Each feature of an event is stored with some probability. `masked` sets the features that are not stored to zero, given which ones are.

## Base-level activation in ACT-R

In ACT-R ([Anderson et al., 2004](https://doi.org/10.1037/0033-295X.111.4.1036)), a fact that was used at times $t_1, \ldots, t_N$ before the present has base-level activation

$$A = \log \sum_{i=1}^{N} t_i^{-d},$$

which increases with practice and decreases with time at a rate set by $d$. `base_level` computes $A$ for a vector of positive times as a log-sum-exp, and it returns $-\infty$ for a fact that has never been used, the log of an empty sum. The activation that comes from the current context is not included.

```qvr
import human_memory.association as A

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

The pair $(1, -1)$ is stored along with the trace $(0, 1)$. Given the first feature alone, the first trace has similarity $1/2$ and the second $0$. The intensity is $1/8$, and the second feature is recalled with strength $-1/8$. Uses 1 and 4 units ago with $d = 1/2$ give $A = \log(1 + 1/2)$.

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

Two copies of the trace $(-1, 1)$ and one of $(1, -1)$, probed with $(1, 0)$, have activations $-1/8$, $-1/8$ and $1/8$. The copies count separately, so the intensity is $-1/8$ and the content is $(3/8, -3/8)$. A normalized weighting of the traces could not give a negative intensity. An empty memory, and a fact with no uses, give an echo of zero and a base-level activation of $-\infty$.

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

The final example gives two sets of four traces with the same means and the same products of pairs of features. The probe $(1, 1, 1)$ has an echo of intensity $8/9$ for the first set and $-8/9$ for the second. A matrix of associations between pairs of features is the same for both sets, so it cannot determine the echo.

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

## References

- Anderson, J. R., Bothell, D., Byrne, M. D., Douglass, S., Lebiere, C., & Qin, Y. (2004). An integrated theory of the mind. *Psychological Review*, 111(4), 1036–1060. [doi:10.1037/0033-295X.111.4.1036](https://doi.org/10.1037/0033-295X.111.4.1036)
- Hintzman, D. L. (1984). MINERVA 2: A simulation model of human memory. *Behavior Research Methods, Instruments, & Computers*, 16(2), 96–101. [doi:10.3758/BF03202365](https://doi.org/10.3758/BF03202365)
