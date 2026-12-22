---
title: "Interference in working memory"
description: "Item-context bindings, cued activations, and proportional or Gumbel choice rules for direct retrieval in an interference model of working memory."
---

A person asked for the item at one position of a short list sometimes reports the item at a neighboring position. In the interference model of working memory ([Oberauer & Lin, 2024](https://doi.org/10.1037/xlm0001303)), items are bound to contexts, such as locations or positions in a list, and retrieving the item in one context also partly activates the items in similar contexts. This module implements direct retrieval in that model. It omits the model's focus of attention, and with it the predictions that depend on the focus.

## Encoding and retrieval

Let item $i$ have a profile $u_i$ over the $n$ possible responses, and let $d_i$ give the similarity of its context to each of the $m$ possible contexts. Encoding an item updates the $n \times m$ matrix of bindings by

$$B \leftarrow \delta B + g_i\, u_i d_i^{\top},$$

where $\delta$ is the proportion of earlier bindings retained and the gain $g_i$ can be larger for early items. `encode` computes this update with [`Matrix.bind`](association.qvr.md#association-matrices), taking the bindings, the profile, the similarity vector, the gain and $\delta$, in that order.

At retrieval with cue $q$, the responses have activations

$$a = \delta_o\, B q + r + b,$$

where $\delta_o$ is what remains after earlier responses, $r$ is a vector of activation that does not depend on the cue, and $b$ is a constant background activation added to every response. `activation` computes $a$ from the bindings, the cue, $\delta_o$, $r$ and $b$.

The profile $u_i$ has a single nonzero entry if the responses are discrete items. For a continuous feature such as color, it can be a density evaluated at each of a finite set of values.

## Response probabilities

Two rules relate the activations to the response: the ratio rule makes the probabilities proportional to the activations, and the Gumbel rule takes the softmax of the activations divided by a scale. Both are instances of [`ChoiceRule`](choice.qvr.md#choosing-among-alternatives) in `memory_mechanisms.choice`, which states and tests them.

`Retrieval(R)` is the decision model of direct retrieval under a rule `R`: its program `respond` reads the activations of the responses from the bindings at the probed cue and observes the response under the rule's probabilities, and `probability` reads the probability of a response from the program's weight.

## Example

The test illustrates the model on two items studied in two contexts with similarity $1/4$, the first with gain 2 and the second with gain 1, and $\delta = \delta_o = 1/2$. After both are encoded, the bindings are $B = \begin{pmatrix} 1 & 1/4 \\ 1/4 & 1 \end{pmatrix}$. With the first context as the cue, $r = (1/4, 1/4)$ and $b = 1/8$, the activations are $(0.875, 0.5)$. Under the ratio rule the first item is chosen with probability $7/11$ and the second with probability $4/11$, which the test checks through `Retrieval(Ratio)` to within $10^{-14}$ in double precision. These parameter values are chosen for the arithmetic and are not estimates from the source.

The block below defines `encode`, `activation` and `Retrieval`, followed by a test.

```qvr
import memory_mechanisms.association as A
import std.weights as Weights
import memory_mechanisms.choice as C

export define encode[n : Nat, m : Nat](bindings : Real[Fin n, Fin m], profile : Real[Fin n], similarity : Real[Fin m], primacy : Real, retention : Real) : Real[Fin n, Fin m] !{} =
    A.Matrix.bind[n, m](retention * bindings, similarity, profile, primacy)

export define activation[n : Nat, m : Nat](bindings : Real[Fin n, Fin m], cue : Real[Fin m], output_retention : Real, uncued : Real[Fin n], background : Real) : Real[Fin n] !{} =
    let cued <- A.Matrix.read[n, m](bindings, cue)
    return output_retention * cued + uncued + background

object Probe : FinSet 1

#! Direct retrieval of one of two responses under the rule R.
export module Retrieval(R : C.ChoiceRule)
    export program respond(bindings : Real[Fin 2, Fin 2], cue : Real[Fin 2], output_retention : Real, uncued : Real[Fin 2], background : Real, spread : Real, response : Int) : Probe -> Probe
        let signal <- activation[2, 2](bindings, cue, output_retention, uncued, background)
        let law <- R.probabilities[2](signal, spread)
        observe response <- Categorical(probs=law)
        return response

    define weighed(bindings : Real[Fin 2, Fin 2], cue : Real[Fin 2], output_retention : Real, uncued : Real[Fin 2], background : Real, spread : Real, response : Int) : Int * LogWeight !{} =
        handle score with Weights.weigh[Int] in
            respond(bindings, cue, output_retention, uncued, background, spread, response)

    export define probability(bindings : Real[Fin 2, Fin 2], cue : Real[Fin 2], output_retention : Real, uncued : Real[Fin 2], background : Real, spread : Real, response : Int) : Real !{} =
        let run <- weighed(bindings, cue, output_retention, uncued, background, spread, response)
        return exp(weight_value(run[1]))

module RatioRetrieval = Retrieval(C.Ratio)

define example_choice(index : Int) : Real !{} =
    let early <- encode[2, 2]([[0.0, 0.0], [0.0, 0.0]], [1.0, 0.0], [1.0, 0.25], 2.0, 0.5)
    let later <- encode[2, 2](early, [0.0, 1.0], [0.25, 1.0], 1.0, 0.5)
    RatioRetrieval.probability(later, [1.0, 0.0], 0.5, [0.25, 0.25], 0.125, 1.0, index)

test "primacy, updating, and context overlap predict both response masses" [numbers=float64] =
    expect example_choice(0) == 0.6363636363636364 within 1e-14
    expect example_choice(1) == 0.36363636363636365 within 1e-14
```

## Direct working-memory interference

The package covers the restriction of Oberauer and Lin's Interference Model (IM) to its direct route, with no focus of attention ([Oberauer and Lin, 2024](../memory_mechanisms.qvr.md#oberauer-and-lin-2024)). Let $u_i(x)$ be the response profile of item $i$, which is a von Mises density in the visual model and a one-hot profile in the categorical model, and let $d_i(\ell)=\exp[-sD(L_i,\ell)]$ at each cue $\ell$ on a fixed finite grid. At encoding step $i$, multiply the current binding matrix by $\delta$ and add $(1+\beta\pi^{i-1})u_i d_i^\top$. After $n$ study events, read the column at the probed cue and multiply the resulting vector by $\delta^{o-1}$ at output position $o$. This yields the coefficient of each item in Equation 9 and the cue-dependent activation in Equations 2 and 10, with the uncued profile and the background entering as separate terms.

Two response rules follow the activation. For the version with an additive background, normalize the activation (Equation 5). For the signal-detection version, set the background contribution to zero and use a softmax with the stated Gumbel scale (Equation 6). With fixed item profiles and a fixed cue grid, this preserves the full categorical response law at every output position. For the visual experiment, the grid indexes the finite response options, and the values on the grid must use the same convention for the response density as the source does. If the target is a density over a continuous angle, a normalized finite grid is an approximation.

Appendix A of the source equates automatic updating with multiplicative cues, from temporal context or from end markers, for the same number of events. An intervention that adds retention events to only one of these mechanisms falls outside that equivalence. The direct-route restriction sets aside (i) the fitted mixture of direct and indirect access, the latter of which Appendix B defines separately for mediation and for scanning; and (ii) the last-in-first-out contribution of attention.

The first test of this module thus checks the proportional rule of the restricted categorical law, for two items at illustrative parameter values. It does not reproduce the authors' best-fitting model or the results of their model selection.

The slots-and-averaging model of [Zhang and Luck (2008)](../memory_mechanisms.qvr.md#zhang-and-luck-2008) uses the response rules differently. Given the center of the probed color and $P_m$, its measurement model mixes the informed von Mises response law with uniform guessing. A finite protocol preserves the probabilities of response bins exactly when it is passed the integrals of each component over the bins. A fitted width specifies the measurement law for one condition. A rule that allocates slots is a separate hypothesis, and its square-root prediction for the width does not follow from the mixture alone. This translation of the observation law is argued on paper and has no test.

## References

- Oberauer, K., & Lin, H.-Y. (2024). An interference model for visual and verbal working memory. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, 50(6), 858–888. [doi:10.1037/xlm0001303](https://doi.org/10.1037/xlm0001303)
