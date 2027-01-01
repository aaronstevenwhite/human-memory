---
title: Reading a weighted response
description: A step has two possible actions. The probability of the selected action is the weight of a program that observes it.
---

A record gives the action that a model took at a step, and the probability of that action is its weight in the law that the step assigns to its possible actions. This example reads that probability as the weight of a program that observes the action.

The step has two possible actions: it recalls an item with weight $3/4$ and omits it with weight $1/4$. The program `respond` observes the given action under a categorical law with these weights and returns the position of the action as an integer. `weighed` runs it under `std.weights.weigh`, the handler that returns a program's log weight with its value. At the recall action, the exponential of that log weight is the probability of the action, $3/4$, which the test checks in float64 to within $10^{-15}$.

```qvr
import std.weights as Weights

object Trial : FinSet 1
object ResponsePosition : Int

# Action 0 is recall and action 1 is omit.
program respond(action : Fin 2) : Trial -> ResponsePosition
    observe action <- Categorical(probs=[0.75, 0.25])
    let position = int(action)
    return position

define weighed(action : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        respond(from_int[Fin 2](action))

define probability() : Real !{} =
    let run <- weighed(0)
    return exp(weight_value(run[1]))

test "the selected action has three quarters of the mass" [numbers=float64] =
    expect probability() == 0.75 within 1e-15
```
