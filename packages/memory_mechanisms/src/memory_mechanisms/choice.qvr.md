---
title: "From evidence to responses"
description: "Two response rules: confidence ratings from ordered criteria, and the logistic retrieval probability of ACT-R given activation and threshold."
---

Retrieval yields evidence, such as the familiarity of a word, and a rule must turn that evidence into a response. The same evidence gives different response probabilities under different rules, so the rule is part of a model and has to be stated with it. This module gives two rules for a single source of evidence. Rules for choosing among several alternatives are in [`memory_mechanisms.interference`](interference.qvr.md#response-probabilities).

## Ratings from ordered criteria

`rating` compares a score $x$ with criteria $c_1 \leq \cdots \leq c_K$ and returns the number of criteria that the score reaches, an integer from 0 to $K$. With one criterion this is an old/new judgment and with several it is a confidence rating.

The criteria are a vector in increasing order. `rating` marks each criterion with $x \geq c_k$, takes the running conjunction of the marks with a scan from the first criterion, and sums the result. It thus counts the criteria before the first one that the score fails to reach: a score equal to a criterion reaches it, and a score with no criteria has rating 0. `rating` does not check the order. For criteria out of order it still counts only up to the first criterion not reached, which is the documented behavior and is tested below.

## Retrieval against a noisy threshold

`threshold_probability` gives the probability that an activation $A$ exceeds a threshold $\tau$ under logistic noise of scale $s > 0$, as in the retrieval probability of ACT-R ([Anderson et al., 2004](https://doi.org/10.1037/0033-295X.111.4.1036)),

$$P(\text{retrieved}) = \frac{1}{1 + e^{-(A - \tau)/s}}.$$

Its arguments are the activation, the threshold and the scale, in that order. The scale is not checked, and a call with a scale of zero stops with the runtime error `div_real divides by zero`.

The block below defines both rules.

```qvr
export define rating[k : Nat](score : Real, criteria : Real[Fin k]) : Int !{} =
    let reached = map(criteria, cut -> select(score >= cut, 1, 0))
    let leading = scan(reached, 1, still -> hit -> still * hit)
    return fold(leading, 0, count -> hit -> count + hit)

export define threshold_probability(activation : Real, threshold : Real, scale : Real) : Real !{} =
    return sigmoid((activation - threshold) / scale)
```

## Examples

The tests check `rating` on the criteria $1/4$, $1/2$ and $3/4$: a score of $1/2$ reaches the first two, a score of 1 reaches all three, and a score of 0 reaches none. With the criteria given as $1/4$, $3/4$ and $1/2$, the rating of $1/2$ is 1, since counting stops at $3/4$. The last test checks that an activation equal to the threshold is retrieved with probability $1/2$, to within $10^{-15}$ in double precision.

```qvr
define confidence(score : Real) : Int !{} =
    rating[3](score, [0.25, 0.5, 0.75])

define no_criteria(score : Real) : Int !{} =
    let none : Real[Fin 0] = []
    rating[0](score, none)

define out_of_order(score : Real) : Int !{} =
    rating[3](score, [0.25, 0.75, 0.5])

test "a rating counts the criteria that the score reaches" =
    expect confidence(0.5) == 2 exactly
    expect confidence(1.0) == 3 exactly
    expect confidence(0.0) == 0 exactly
    expect no_criteria(0.5) == 0 exactly

test "counting stops at the first criterion that is not reached" =
    expect out_of_order(0.5) == 1 exactly

test "an activation at the threshold is retrieved with probability one half" [numbers=float64] =
    expect threshold_probability(1.0, 1.0, 0.5) == 0.5 within 1e-15
```

## References

- Anderson, J. R., Bothell, D., Byrne, M. D., Douglass, S., Lebiere, C., & Qin, Y. (2004). An integrated theory of the mind. *Psychological Review*, 111(4), 1036–1060. [doi:10.1037/0033-295X.111.4.1036](https://doi.org/10.1037/0033-295X.111.4.1036)
