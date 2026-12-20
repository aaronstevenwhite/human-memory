---
title: "Temporal context"
description: "Drift of a unit-length context vector, as in the temporal context model, each time an item is studied or recalled."
---

In the temporal context model ([Howard & Kahana, 2002](https://doi.org/10.1006/jmps.2001.1388)), items are associated with a context that changes gradually as a list is studied. Recalling an item retrieves the context in which it occurred, which in turn favors items studied nearby.

The context is a vector $c$ of length one. When an item with input $u$, also of length one, is studied or recalled, the context becomes

$$c' = \rho\, c + \beta\, u, \qquad
\rho = \sqrt{1 - \beta^2 + \beta^2 (c^{\top} u)^2} - \beta\, c^{\top} u,$$

where $0 \leq \beta \leq 1$ determines how fast the context changes and $\rho$ is the value for which $c'$ again has length one. `drift` computes $c'$, and `unit` divides a vector by its length. `contexts` applies `drift` to the rows of a matrix of inputs in order, as a scan, and returns the context after each input. The associations between contexts and items can be stored with [`memory_mechanisms.association`](association.qvr.md).

```qvr
import memory_mechanisms.association as A

export define drift[n : Nat](context : Real[Fin n], input : Real[Fin n], beta : Real) : Real[Fin n] !{} =
    let overlap <- A.dot[n](context, input)
    let projected = beta * overlap
    let rho = sqrt(max(0.0, 1.0 - beta * beta + projected * projected)) - projected
    return rho * context + beta * input

export define contexts[k : Nat, n : Nat](context : Real[Fin n], inputs : Real[Fin k, Fin n], beta : Real) : Real[Fin k, Fin n] !{} =
    let states <- scan(inputs, context, current -> input -> drift(current, input, beta))
    return states

export define unit[n : Nat](input : Real[Fin n]) : Real[Fin n] !{} =
    let square <- A.dot[n](input, input)
    return input / sqrt(square)
```

`unit` requires a nonzero vector, so a model in which retrieval can fail must say what happens to the context when it does.

## Example

If the input is orthogonal to the context and $\beta = 0.6$, then $\rho = 0.8$. Studying the inputs $(0, 1)$, $(-1, 0)$ and $(1, 0)$ from the context $(1, 0)$ gives the same contexts as three calls of `drift`, and the last still has length one.

```qvr
define orthogonal_fixture(index : Int) : Real !{} =
    let next <- drift[2]([1.0, 0.0], [0.0, 1.0], 0.6)
    return next[index]

test "an orthogonal retrieval input reinstates context at the prescribed rate" [numbers=float64] =
    expect orthogonal_fixture(0) == 0.8 within 1e-14
    expect orthogonal_fixture(1) == 0.6 within 1e-14

define studied(index : Int) : Real !{} =
    let states <- contexts[3, 2]([1.0, 0.0], [[0.0, 1.0], [-1.0, 0.0], [1.0, 0.0]], 0.6)
    let first <- drift[2]([1.0, 0.0], [0.0, 1.0], 0.6)
    let second <- drift[2](first, [-1.0, 0.0], 0.6)
    let third <- drift[2](second, [1.0, 0.0], 0.6)
    let last = states[2]
    if index == 0 then
        return sum(abs(states[0] - first)) + sum(abs(states[1] - second)) + sum(abs(last - third))
    else
        return sqrt(sum(last * last))

test "a list of inputs gives the successive contexts, each of length one" [numbers=float64] =
    expect studied(0) == 0.0 within 0
    expect studied(1) == 1.0 within 1e-14
```

## References

- Howard, M. W., & Kahana, M. J. (2002). A distributed representation of temporal context. *Journal of Mathematical Psychology*, 46(3), 269–299. [doi:10.1006/jmps.2001.1388](https://doi.org/10.1006/jmps.2001.1388)
