---
title: "Interference in working memory"
description: "Item-context bindings, cued activations, and proportional or Gumbel choice rules for direct retrieval in an interference model of working memory."
---

A person asked for the item at one position of a short list sometimes reports the item at a neighboring position. In the interference model of working memory ([Oberauer & Lin, 2024](https://doi.org/10.1037/xlm0001303)), items are bound to contexts, such as locations or positions in a list, and retrieving the item in one context also partly activates the items in similar contexts. This module implements direct retrieval in that model. It omits the model's focus of attention, and with it the predictions that depend on the focus.

## Encoding and retrieval

Let item $i$ have a profile $u_i$ over the $n$ possible responses, and let $d_i$ give the similarity of its context to each of the $m$ possible contexts. Encoding an item updates the $n \times m$ matrix of bindings by

$$B \leftarrow \delta B + g_i\, u_i d_i^{\top},$$

where $\delta$ is the proportion of earlier bindings retained and the gain $g_i$ can be larger for early items. `encode` computes this update with [`bind`](association.qvr.md#association-matrices), taking the bindings, the profile, the similarity vector, the gain and $\delta$, in that order.

At retrieval with cue $q$, the responses have activations

$$a = \delta_o\, B q + r + b,$$

where $\delta_o$ is what remains after earlier responses, $r$ is a vector of activation that does not depend on the cue, and $b$ is a constant background activation added to every response. `activation` computes $a$ from the bindings, the cue, $\delta_o$, $r$ and $b$.

The profile $u_i$ has a single nonzero entry if the responses are discrete items. For a continuous feature such as color, it can be a density evaluated at each of a finite set of values.

## Response probabilities

Two rules relate the activations to the response. `choice_probabilities` makes the probabilities proportional to the activations,

$$P(x) = \frac{a_x}{\sum_y a_y},$$

which is a distribution only for nonnegative activations with a positive sum. The function does not check this condition. On signed activations it returns values that are not a distribution, and when the sum is zero the call stops with the runtime error `div_real divides by zero`.

`gumbel_probabilities` assumes that each activation is perturbed by independent Gumbel noise of scale $s > 0$ and that the largest perturbed activation is chosen, which gives

$$P(x) = \frac{e^{a_x/s}}{\sum_y e^{a_y/s}}.$$

It subtracts the largest activation before taking exponentials, which leaves the probabilities unchanged and keeps the largest exponent at zero.

## Example

The test illustrates the two formulas on two items studied in two contexts with similarity $1/4$, the first with gain 2 and the second with gain 1, and $\delta = \delta_o = 1/2$. After both are encoded, the bindings are $B = \begin{pmatrix} 1 & 1/4 \\ 1/4 & 1 \end{pmatrix}$. With the first context as the cue, $r = (1/4, 1/4)$ and $b = 1/8$, the activations are $(0.875, 0.5)$. Under the proportional rule the first item is chosen with probability $7/11$ and the second with probability $4/11$, which the test checks to within $10^{-14}$ in double precision. These parameter values are chosen for the arithmetic and are not estimates from the source.

The first block below defines the four exported functions, followed by a test. The second block tests the two response rules. The Gumbel rule is checked at scales of 1, 2 and $3/8$ against closed forms, and at strengths of 1000 and 1001, where the result $(1/(1+e), e/(1+e))$ is finite only because the largest strength is subtracted first. The proportional rule on $(3, -1)$ returns $(3/2, -1/2)$ exactly, which shows that it neither rejects negative strengths nor returns a distribution for them.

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

```qvr
define gumbel_entry(strengths : Real[Fin 2], scale : Real, index : Int) : Real !{} =
    let probabilities <- gumbel_probabilities[2](strengths, scale)
    return probabilities[index]

define proportional_entry(strengths : Real[Fin 2], index : Int) : Real !{} =
    let probabilities <- choice_probabilities[2](strengths)
    return probabilities[index]

define ratio_scores(scale : Real, index : Int) : Real !{} =
    gumbel_entry([1.0 - log(2.0), -log(4.0)], scale, index)

test "the Gumbel rule is the softmax of the strengths divided by the scale" [numbers=float64] =
    expect ratio_scores(1.0, 0) == 0.8446375965030364 within 1e-14
    expect ratio_scores(1.0, 1) == 0.15536240349696362 within 1e-14
    expect ratio_scores(2.0, 0) == 0.6998478812491185 within 1e-14
    expect ratio_scores(2.0, 1) == 0.3001521187508816 within 1e-14
    expect gumbel_entry([0.875, 0.5], 0.375, 0) == 0.7310585786300049 within 1e-14
    expect gumbel_entry([0.875, 0.5], 0.375, 1) == 0.2689414213699951 within 1e-14

test "the Gumbel rule subtracts the largest strength before taking exponentials" [numbers=float64] =
    expect gumbel_entry([1000.0, 1001.0], 1.0, 0) == 0.2689414213699951 within 1e-14
    expect gumbel_entry([1000.0, 1001.0], 1.0, 1) == 0.7310585786300049 within 1e-14

test "the proportional rule divides strengths of any sign by their sum" =
    expect proportional_entry([3.0, -1.0], 0) == 3/2 exactly
    expect proportional_entry([3.0, -1.0], 1) == -1/2 exactly
```

## Direct working-memory interference

The package covers the restriction of Oberauer and Lin's Interference Model (IM) to its direct route, with no focus of attention ([Oberauer and Lin, 2024](../memory_mechanisms.qvr.md#oberauer-and-lin-2024)). Let $u_i(x)$ be the response profile of item $i$, which is a von Mises density in the visual model and a one-hot profile in the categorical model, and let $d_i(\ell)=\exp[-sD(L_i,\ell)]$ at each cue $\ell$ on a fixed finite grid. At encoding step $i$, multiply the current binding matrix by $\delta$ and add $(1+\beta\pi^{i-1})u_i d_i^\top$. After $n$ study events, read the column at the probed cue and multiply the resulting vector by $\delta^{o-1}$ at output position $o$. This yields the coefficient of each item in Equation 9 and the cue-dependent activation in Equations 2 and 10, with the uncued profile and the background entering as separate terms.

Two response rules follow the activation. For the version with an additive background, normalize the activation (Equation 5). For the signal-detection version, set the background contribution to zero and use a softmax with the stated Gumbel scale (Equation 6). With fixed item profiles and a fixed cue grid, this preserves the full categorical response law at every output position. For the visual experiment, the grid indexes the finite response options, and the values on the grid must use the same convention for the response density as the source does. If the target is a density over a continuous angle, a normalized finite grid is an approximation.

Appendix A of the source equates automatic updating with multiplicative cues, from temporal context or from end markers, for the same number of events. An intervention that adds retention events to only one of these mechanisms falls outside that equivalence. The direct-route restriction sets aside (i) the fitted mixture of direct and indirect access, the latter of which Appendix B defines separately for mediation and for scanning; and (ii) the last-in-first-out contribution of attention.

The first test of this module thus checks the proportional rule of the restricted categorical law, for two items at illustrative parameter values. It does not reproduce the authors' best-fitting model or the results of their model selection.

The slots-and-averaging model of [Zhang and Luck (2008)](../memory_mechanisms.qvr.md#zhang-and-luck-2008) uses the response rules differently. Given the center of the probed color and $P_m$, its measurement model mixes the informed von Mises response law with uniform guessing. A finite protocol preserves the probabilities of response bins exactly when it is passed the integrals of each component over the bins. A fitted width specifies the measurement law for one condition. A rule that allocates slots is a separate hypothesis, and its square-root prediction for the width does not follow from the mixture alone. This translation of the observation law is argued on paper and has no test.

## References

- Oberauer, K., & Lin, H.-Y. (2024). An interference model for visual and verbal working memory. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, 50(6), 858–888. [doi:10.1037/xlm0001303](https://doi.org/10.1037/xlm0001303)
