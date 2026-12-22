---
title: "Forgetting"
description: "Retention curves as a family with power, exponential and two-store instances, the strength of a history of uses as a sum over its occurrences, and the base-level activation of ACT-R."
---

A memory weakens with the time since it was formed, and a model of forgetting must say how. Many models answer in two parts: a retention curve $r(t)$ gives what remains of one occurrence after a delay $t$, and a history of several occurrences has the strength $\sum_i r(t_i)$, since each occurrence leaves its own trace. This module states the first part as a family of curves and the second as one construction over any curve.

## Retention curves

`RetentionCurve` is the signature of a curve. Its family `Parameters` holds what a curve is fitted with, and `log_retention` gives $\log r(t)$ at a delay $t > 0$; the logarithm keeps a long history from underflowing. The module gives four instances:

- `Power`: $r(t) = t^{-d}$ with the decay $d$ as its parameter;
- `Exponential`: $r(t) = e^{-a t}$ with the rate $a$ as its parameter;
- `MemoryChain`: the savings of the two-store Memory Chain Model of [Murre and Dros (2015)](../memory_mechanisms.qvr.md#murre-and-dros-2015), as the equation for $Q(t)$ on their p. 18,
  $$Q(t) = \mu_1 e^{-a_1 t} + \frac{\mu_1 \mu_2}{a_1 - a_2}\big(e^{-a_2 t} - e^{-a_1 t}\big),$$
  with the parameters as a `Chain` record;
- `Readout(S)`: the sum of the states of a two-store system `S` after a delay, described below.

None of the curves checks its parameters or the sign of the delay.

## Two stores

In the Memory Chain Model, a first store starts at $\mu_1$ and decays at rate $a_1$ while it transfers to a second store at rate $\mu_2$, and the second store decays at rate $a_2$. `TwoStores` is the signature of such a system, given by its initial state and its transition matrix over a delay $\Delta$. `Consolidation` is the chain itself, whose transition has diagonal entries $e^{-a_1\Delta}$ and $e^{-a_2\Delta}$ and lower-left entry $\mu_2 (e^{-a_2\Delta} - e^{-a_1\Delta})/(a_1 - a_2)$, or $\mu_2 \Delta e^{-a_1 \Delta}$ at equal rates. `Parallel` is a pair of stores that decay independently from the amplitudes $\mu_1 - \mu_1\mu_2/(a_1 - a_2)$ and $\mu_1\mu_2/(a_1 - a_2)$. `Readout(S)` is the retention curve of a two-store system: the sum of its two states after a delay.

Two laws hold for both systems, and the properties below check them: the transitions over successive delays compose to the transition over their sum, and the readout of either system is the printed curve $Q(t)$. The second law is why the aggregate curve cannot tell a transfer between stores from independent decay. The transition of `Consolidation` is also checked against an independent route, a Runge-Kutta solution of the linear equation $\dot r_1 = -a_1 r_1$, $\dot r_2 = \mu_2 r_1 - a_2 r_2$.

## The strength of a history

`History(R)` turns a curve `R` into the strength of a history of uses at delays $t_1, \ldots, t_N$: `History(R).strength` is $\log \sum_i r(t_i)$, computed as a log-sum-exp of the terms $\log r(t_i)$. Its law is that the strengths of separate uses add: the strength of two histories together is the log of the sum of their exponentiated strengths, which a property checks. A history with no uses has strength $-\infty$, the logarithm of an empty sum.

In ACT-R ([Anderson et al., 2004](https://doi.org/10.1037/0033-295X.111.4.1036)), a fact that was used at delays $t_1, \ldots, t_N$ has base-level activation

$$A = \log \sum_{i=1}^{N} t_i^{-d},$$

which is the strength of the history under the `Power` curve. `base_level` computes $A$ from a vector of ages and the decay, through `History(Power)`. The ages must be positive, and `base_level` does not check them: an age of zero gives $+\infty$ when $d > 0$, and a negative age has no real logarithm. The activation that ACT-R adds for the current context is not included.

The following block defines the signatures, the instances, `Readout`, `History` and `base_level`.

```qvr
import std.ode as O

#! The parameters of the Memory Chain Model.
export record Chain {mu1 : Real, a1 : Real, mu2 : Real, a2 : Real}

#! What remains of one occurrence after a delay, as a logarithm.
export signature RetentionCurve
    family Parameters : Type
    define log_retention(parameters : Parameters, age : Real) : Real !{}

#! r(t) = t^(-d).
export module Power : RetentionCurve
    export family Parameters : Type = Real
    export define log_retention(parameters : Real, age : Real) : Real !{} =
        return -parameters * log(age)

#! r(t) = exp(-a t).
export module Exponential : RetentionCurve
    export family Parameters : Type = Real
    export define log_retention(parameters : Real, age : Real) : Real !{} =
        return -parameters * age

#! The savings Q(t) printed by Murre and Dros (2015, p. 18).
export module MemoryChain : RetentionCurve
    export family Parameters : Type = Chain
    export define log_retention(parameters : Chain, age : Real) : Real !{} =
        let p = parameters
        return log(p.mu1 * exp(-p.a1 * age) + p.mu1 * p.mu2 * (exp(-p.a2 * age) - exp(-p.a1 * age)) / (p.a1 - p.a2))

#! A system of two stores, by its initial state and its transition over a delay.
export signature TwoStores
    define initial(parameters : Chain) : Real[Fin 2] !{}
    define transition(parameters : Chain, delay : Real) : Real[Fin 2, Fin 2] !{}

#! The first store decays at a1 and transfers to the second at mu2; the second decays at a2.
export module Consolidation : TwoStores
    export define initial(parameters : Chain) : Real[Fin 2] !{} =
        return [parameters.mu1, 0.0]
    export define transition(parameters : Chain, delay : Real) : Real[Fin 2, Fin 2] !{} =
        let p = parameters
        let c <- transfer()
        return [[exp(-p.a1 * delay), 0.0], [c, exp(-p.a2 * delay)]]
    where
        define transfer() : Real !{} =
            let p = parameters
            if p.a1 == p.a2 then
                return p.mu2 * delay * exp(-p.a1 * delay)
            else
                return p.mu2 * (exp(-p.a2 * delay) - exp(-p.a1 * delay)) / (p.a1 - p.a2)

#! Two stores that decay independently from the translated amplitudes.
export module Parallel : TwoStores
    export define initial(parameters : Chain) : Real[Fin 2] !{} =
        let p = parameters
        let second = p.mu1 * p.mu2 / (p.a1 - p.a2)
        return [p.mu1 - second, second]
    export define transition(parameters : Chain, delay : Real) : Real[Fin 2, Fin 2] !{} =
        let p = parameters
        return [[exp(-p.a1 * delay), 0.0], [0.0, exp(-p.a2 * delay)]]

#! The retention curve of a two-store system: the sum of its states.
export module Readout(S : TwoStores) : RetentionCurve
    export family Parameters : Type = Chain
    export define log_retention(parameters : Chain, age : Real) : Real !{} =
        let start <- S.initial(parameters)
        let step <- S.transition(parameters, age)
        return log(sum(matmul(step, start)))

#! The strength of a history of uses: log of the sum of the retention of each.
export module History(R : RetentionCurve)
    export define strength[k : Nat](parameters : R.Parameters, ages : Real[Fin k]) : Real !{} =
        let terms <- traverse(ages, age -> term(age))
        return logsumexp_over(terms, value -> value)
    where
        define term(age : Real) : Real !{} =
            R.log_retention(parameters, age)

module PowerHistory = History(Power)

export define base_level[k : Nat](ages : Real[Fin k], decay : Real) : Real !{} =
    PowerHistory.strength[k](decay, ages)
```

## Examples

The first test checks base-level activation for uses 1 and 4 units ago with $d = 1/2$, where $A = \log(1 + 1/2)$, to within $10^{-14}$ in double precision, and that a fact with no uses has activation $-\infty$. The properties check the laws stated above on a grid. The two-store laws use the parameters $\mu_1 = 0.6$, $a_1 = 0.3$, $\mu_2 = 0.1$ and $a_2 = 0.02$ at delays from $1/2$ to 20, illustrative values in the region $a_1 > a_2$, $0 \leq \mu_2 \leq a_1 - a_2$ where both amplitudes of `Parallel` are nonnegative.

```qvr
module ExponentialHistory = History(Exponential)
module Transfer = Readout(Consolidation)
module Independent = Readout(Parallel)

define two_uses() : Real !{} =
    base_level[2]([1.0, 4.0], 0.5)

define unused(decay : Real) : Bool !{} =
    let never : Real[Fin 0] = []
    let level <- base_level[0](never, decay)
    return level == log(0.0)

test "two earlier uses contribute distinct decayed strengths" [numbers=float64] =
    expect two_uses() == 0.4054651081081644 within 1e-14
    expect unused(0.5)

define power_split(a : Real, b : Real, c : Real, d : Real) : Real !{} =
    let together <- PowerHistory.strength[3](d, [a, b, c])
    let first <- PowerHistory.strength[1](d, [a])
    let rest <- PowerHistory.strength[2](d, [b, c])
    return exp(together) - exp(first) - exp(rest)

define exponential_split(a : Real, b : Real, c : Real, rate : Real) : Real !{} =
    let together <- ExponentialHistory.strength[3](rate, [a, b, c])
    let first <- ExponentialHistory.strength[2](rate, [a, b])
    let rest <- ExponentialHistory.strength[1](rate, [c])
    return exp(together) - exp(first) - exp(rest)

property "the strengths of separate uses add under the power curve" [numbers=float64] forall (a : Real in [1/2, 3], b : Real in [1, 10], c : Real in [2, 40], d : Real in [1/4, 1/2, 1]) =
    expect power_split(a, b, c, d) == 0.0 within 1e-12

property "the strengths of separate uses add under the exponential curve" [numbers=float64] forall (a : Real in [1/2, 3], b : Real in [1, 10], c : Real in [2, 40], rate : Real in [1/10, 1]) =
    expect exponential_split(a, b, c, rate) == 0.0 within 1e-12

define chain() : Chain !{} =
    return {mu1 = 0.6, a1 = 0.3, mu2 = 0.1, a2 = 0.02}

define composed_gap(module S : TwoStores, s : Real, t : Real) : Real !{} =
    let p <- chain()
    let first <- S.transition(p, s)
    let second <- S.transition(p, t)
    let whole <- S.transition(p, s + t)
    let gap = abs(matmul(second, first) - whole)
    return max(for i : Fin 2. max(gap[i]))

define readout_gap(module R : RetentionCurve with family Parameters = Chain, t : Real) : Real !{} =
    let p <- chain()
    let read <- R.log_retention(p, t)
    let printed <- MemoryChain.log_retention(p, t)
    return exp(read) - exp(printed)

property "transitions over successive delays compose to the transition over their sum" [numbers=float64] forall (s : Real in [1/2, 3, 20], t : Real in [1, 7]) =
    expect composed_gap(Consolidation, s, t) == 0.0 within 1e-12
    expect composed_gap(Parallel, s, t) == 0.0 within 1e-12

property "either two-store system reads out the printed curve" [numbers=float64] forall (t : Real in [1/2, 1, 3, 7, 20]) =
    expect readout_gap(Transfer, t) == 0.0 within 1e-12
    expect readout_gap(Independent, t) == 0.0 within 1e-12

# The two stores as dr1 = -a1 r1, dr2 = mu2 r1 - a2 r2, integrated by
# fourth-order Runge-Kutta in 200 steps.
define flowed(t : Real) : Real[Fin 2] !{} =
    let p <- chain()
    let a : Real[Fin 2, Fin 2] = [[-p.a1, 0.0], [p.mu2, -p.a2]]
    let f <- O.linear_field[2](a, [0.0, 0.0])
    let ts = for k : Fin 201. t * real(k) / 200.0
    let path <- O.rk4[2, 201](f, [p.mu1, 0.0], ts)
    return path[200]

define stepped(t : Real) : Real[Fin 2] !{} =
    let p <- chain()
    let start <- Consolidation.initial(p)
    let step <- Consolidation.transition(p, t)
    return matmul(step, start)

property "the transition of the store chain is the flow of the two-store equation" [numbers=float64] forall (t : Real in [1, 5]) =
    expect flowed(t) == stepped(t) within 1e-10
```

## References

- Anderson, J. R., Bothell, D., Byrne, M. D., Douglass, S., Lebiere, C., & Qin, Y. (2004). An integrated theory of the mind. *Psychological Review*, 111(4), 1036–1060. [doi:10.1037/0033-295X.111.4.1036](https://doi.org/10.1037/0033-295X.111.4.1036)
- Murre, J. M. J., & Dros, J. (2015). Replication and analysis of Ebbinghaus’ forgetting curve. *PLOS ONE*, 10(7), e0120644. [doi:10.1371/journal.pone.0120644](https://doi.org/10.1371/journal.pone.0120644)
