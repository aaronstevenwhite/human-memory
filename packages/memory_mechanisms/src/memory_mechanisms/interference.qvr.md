---
title: "Interference in working memory"
description: "Item-context bindings, cued activations, and proportional or Gumbel choice rules for direct retrieval in an interference model of working memory."
---

In the interference model of working memory ([Oberauer & Lin, 2024](https://doi.org/10.1037/xlm0001303)), items are bound to contexts, such as locations or positions in a list. Retrieving the item in one context also partly activates the items in similar contexts. This module implements direct retrieval in that model, without its focus of attention.

## Encoding and retrieval

Let item $i$ have a profile $u_i$ over the possible responses, and let $d_i$ give the similarity of its context to each possible context. Encoding an item updates the matrix of bindings by

$$B \leftarrow \delta B + g_i\, u_i d_i^{\top},$$

where $\delta$ is the proportion of earlier bindings retained and the gain $g_i$ can be larger for early items. At retrieval with cue $q$, the responses have activations

$$a = \delta_o\, B q + r + b,$$

where $\delta_o$ is what remains after earlier responses, $r$ is activation that does not depend on the cue, and $b$ is background noise. `encode` and `activation` compute these.

The profile $u_i$ has a single nonzero entry if the responses are discrete items. For a feature such as color, it can be a density evaluated at each of a finite set of values.

## Response probabilities

Two rules relate the activations to the response. `choice_probabilities` makes the probabilities proportional to them,

$$P(x) = \frac{a_x}{\sum_y a_y},$$

for nonnegative activations with a positive sum. `gumbel_probabilities` assumes that each activation is perturbed by independent Gumbel noise of scale $s$ and that the largest is chosen, which gives

$$P(x) = \frac{e^{a_x/s}}{\sum_y e^{a_y/s}}.$$

## Example

Two items are studied in contexts with similarity $1/4$, the first with gain 2 and the second with gain 1, and $\delta = \delta_o = 1/2$. When the first context is the cue, the activations are $(0.875, 0.5)$, and the first item is chosen with probability $7/11$.

```qvr
import memory_mechanisms.association as A

export define encode[n : Nat, m : Nat](bindings : Real[Fin n, Fin m], profile : Real[Fin n], similarity : Real[Fin m], primacy : Real, retention : Real) : Real[Fin n, Fin m] !{} =
    A.bind[n, m](retention * bindings, similarity, profile, primacy)

export define activation[n : Nat, m : Nat](bindings : Real[Fin n, Fin m], cue : Real[Fin m], output_retention : Real, uncued : Real[Fin n], background : Real) : Real[Fin n] !{} =
    let cued <- A.read[n, m](bindings, cue)
    return output_retention * cued + uncued + background

export define choice_probabilities[n : Nat](strengths : Real[Fin n]) : Real[Fin n] !{} =
    return strengths / sum(strengths)

export define gumbel_probabilities[n : Nat](strengths : Real[Fin n], scale : Real) : Real[Fin n] !{} =
    let weights = exp((strengths - max(strengths)) / scale)
    return weights / sum(weights)

define example_choice(index : Int) : Real !{} =
    let early <- encode[2, 2]([[0.0, 0.0], [0.0, 0.0]], [1.0, 0.0], [1.0, 0.25], 2.0, 0.5)
    let later <- encode[2, 2](early, [0.0, 1.0], [0.25, 1.0], 1.0, 0.5)
    let signal <- activation[2, 2](later, [1.0, 0.0], 0.5, [0.25, 0.25], 0.125)
    let probabilities <- choice_probabilities[2](signal)
    return probabilities[index]

test "primacy, updating, and context overlap predict both response masses" [numbers=float64] =
    expect example_choice(0) == 0.6363636363636364 within 1e-14
    expect example_choice(1) == 0.36363636363636365 within 1e-14
```

## References

- Oberauer, K., & Lin, H.-Y. (2024). An interference model for visual and verbal working memory. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, 50(6), 858–888. [doi:10.1037/xlm0001303](https://doi.org/10.1037/xlm0001303)
