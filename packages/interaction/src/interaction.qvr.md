---
title: "Weighted steps of a model"
description: "The joint law of a model's next state and action as weighted branches, with normalization, sequential composition, interruption and the mass of a condition."
---

In many experiments the next input depends on what the participant just did. A person may be prompted for further words until they say that they can recall no more, or a picture may appear only once the eyes have reached a certain place. The probability of the resulting record then depends jointly on the model of the participant and on the task, and so neither can be evaluated alone.

This package takes a separate description of each and computes the probability exactly for models with finitely many possibilities at each step. This module describes one step of a model and the operations that combine steps, and [`interaction.runs`](interaction/runs.qvr.md) runs a model through a task.

## Models

Let a model have states $s$, and let it respond to an input $i$ with an action $a$. A `Step` gives the joint distribution of the action and the next state,

$$K(s', a \mid s, i).$$

The two are given jointly because they are usually dependent, as when recalling a word changes what is recalled next. With finitely many states and inputs, the next-state probabilities that $K$ determines are those of a probabilistic automaton in the sense of Rabin ([Rabin, "Probabilistic automata", 1963](https://doi.org/10.1016/S0019-9958(63)90290-0)), to which $K$ adds an action at each step. Here the sets of states, inputs and actions may be infinite, as long as each step has finitely many outcomes.

A step returns a list of `Branch` values, each with a weight, a next state and an action. Weights are finite and nonnegative and need not sum to one, and two branches that have the same state and action contribute the sum of their probabilities. A step can instead return a `Problem`, which ends the computation. Three of its constructors report an invalid horizon, an invalid weight and a total weight of zero, and `Declined(e)` carries a problem $e$ of a type that the model chooses.

The branches form a list because their number depends on the state and the input, and because the states and actions may be of any type, such as lists of traces or partial derivations. The operations below keep branches in order and never merge them, so two branches with equal states and actions stay distinct.

The following block declares the three types. The type checker establishes that a `Step` is pure (its effect row is empty) and that every branch of one step has the same state and action types. It does not establish that the weights are valid, which `normalize` checks when the step is used.

```qvr
import std.data as D
import std.math as Math

#! One weighted outcome of a step: the next state and the action.
export family Branch[S : Type, A : Type] : Type = { weight : Real, state : S, action : A }

#! Why a probability is undefined. `Declined` carries a problem of the model.
export family Problem[E : Type] : Type deriving (Eq)
    constructor InvalidHorizon : Problem[E]
    constructor InvalidWeight : Problem[E]
    constructor ZeroTotalWeight : Problem[E]
    constructor Declined : E -> Problem[E]

#! The outcomes of a model in a state, given an input.
export family Step[S : Type, I : Type, A : Type, E : Type] : Type = S * I -> D.Result[Problem[E], D.List[Branch[S, A]]] !{}
```

## Operations on a step

`normalize` divides the weights $w_j$ of a list of branches by their sum, $p_j = w_j / \sum_k w_k$, and drops the branches of weight zero. It returns `InvalidWeight` for a negative or nonfinite weight or a nonfinite sum, and `ZeroTotalWeight` for a sum of zero, so an empty list has no normalization. The sum is accumulated from the first branch to the last, and the first invalid weight decides the error.

`bind` combines a law $K$ with a second law $L$ that depends on the outcome of the first,

$$(K \mathbin{;} L)(u, b) = \sum_{s, a} K(s, a)\, L(u, b \mid s, a),$$

where $K$ and each conditional law are normalized separately. Its result lists the combinations $(s, a, u, b)$ as separate branches but keeps only $u$ and $b$, so an earlier action that is needed later must be included in $b$. Since $K$ is normalized first, the second law is never consulted for a branch of weight zero.

`bind` is a fold over the branches of $K$, in which each branch contributes its conditional law, scaled by its probability, ahead of the contributions of the branches after it. If several conditional laws have problems, the problem of the earliest branch is returned.

`replace` describes an interruption. In some tasks, a person performs one activity and must sometimes respond in a different way, for instance when a particular word appears. If this happens with probability $q$, yielding the state $s_0$ and the action $a_0$, then the interrupted law is

$$K'(s', a) = q\, \mathbf{1}[(s', a) = (s_0, a_0)] + (1 - q)\, K(s', a).$$

The branches of $K$ with positive weight remain separate and in order, after the interrupting branch. A value of $q$ outside $[0, 1]$ is an `InvalidWeight`. If $q = 1$, $K$ is not consulted, and so it may then be empty or invalid; if $q = 0$, the result is the normalized $K$ alone.

`mass` is the total weight of the branches whose state and action satisfy a condition. It does not normalize, so applied to the output of `normalize`, `bind` or `replace` it returns a probability, and applied to raw branches it returns a raw weight.

The next block defines the four exported operations and three private helpers: `total` validates and sums the weights, `divide` drops zero weights and rescales, and `scale` multiplies every weight by a constant.

```qvr
define total[S : Type, A : Type, E : Type](branches : D.List[Branch[S, A]]) : D.Result[Problem[E], Real] !{} =
    let sum <- D.fold_left[Branch[S, A], D.Result[Problem[E], Real]](add, D.Ok(0.0), branches)
    case sum
        D.Err(problem) =>
            return D.Err(problem)
        D.Ok(value) =>
            let valid <- Math.finite(value)
            if valid then
                if value > 0.0 then
                    return D.Ok(value)
                else
                    return D.Err(ZeroTotalWeight)
            else
                return D.Err(InvalidWeight)
where
    define add(running : D.Result[Problem[E], Real], branch : Branch[S, A]) : D.Result[Problem[E], Real] !{} =
        case running
            D.Err(problem) =>
                return D.Err(problem)
            D.Ok(value) =>
                let valid <- Math.finite(branch.weight)
                if valid && branch.weight >= 0.0 then
                    return D.Ok(value + branch.weight)
                else
                    return D.Err(InvalidWeight)

define divide[S : Type, A : Type](branches : D.List[Branch[S, A]], sum : Real) : D.List[Branch[S, A]] !{} =
    let kept <- D.filter[Branch[S, A]](positive, branches)
    D.List.map[Branch[S, A], Branch[S, A]](divided, kept)
where
    define positive(branch : Branch[S, A]) : Bool !{} =
        return branch.weight != 0.0
    define divided(branch : Branch[S, A]) : Branch[S, A] !{} =
        return {weight = branch.weight / sum, state = branch.state, action = branch.action}

define scale[S : Type, A : Type](branches : D.List[Branch[S, A]], multiplier : Real) : D.List[Branch[S, A]] !{} =
    D.List.map[Branch[S, A], Branch[S, A]](scaled, branches)
where
    define scaled(branch : Branch[S, A]) : Branch[S, A] !{} =
        return {weight = multiplier * branch.weight, state = branch.state, action = branch.action}

#! Divide the weights by their sum and drop the branches of weight zero.
export define normalize[S : Type, A : Type, E : Type](branches : D.List[Branch[S, A]]) : D.Result[Problem[E], D.List[Branch[S, A]]] !{} =
    let sum <- total[S, A, E](branches)
    case sum
        D.Err(problem) =>
            return D.Err(problem)
        D.Ok(value) =>
            let law <- divide[S, A](branches, value)
            return D.Ok(law)

#! Follow a law by one that depends on its state and action.
export define bind[S : Type, A : Type, U : Type, B : Type, E : Type](
    first : D.List[Branch[S, A]], next : S * A -> D.Result[Problem[E], D.List[Branch[U, B]]] !{},
) : D.Result[Problem[E], D.List[Branch[U, B]]] !{} =
    let normalized <- normalize[S, A, E](first)
    case normalized
        D.Err(problem) =>
            return D.Err(problem)
        D.Ok(law) =>
            D.List.fold[Branch[S, A], D.Result[Problem[E], D.List[Branch[U, B]]]](empty, combine, law)
where
    define empty(nothing : Unit) : D.Result[Problem[E], D.List[Branch[U, B]]] !{} =
        return D.Ok(D.Nil)
    define combine(branch : Branch[S, A], later : D.Result[Problem[E], D.List[Branch[U, B]]]) : D.Result[Problem[E], D.List[Branch[U, B]]] !{} =
        let result <- next(branch.state, branch.action)
        case result
            D.Err(problem) =>
                return D.Err(problem)
            D.Ok(second) =>
                let normalized <- normalize[U, B, E](second)
                case normalized
                    D.Err(problem) =>
                        return D.Err(problem)
                    D.Ok(conditional) =>
                        case later
                            D.Err(problem) =>
                                return D.Err(problem)
                            D.Ok(remaining) =>
                                let leading <- scale[U, B](conditional, branch.weight)
                                let combined <- D.append[Branch[U, B]](leading, remaining)
                                return D.Ok(combined)

#! Give one outcome the probability `chance`, and a fallback law the rest.
export define replace[S : Type, A : Type, E : Type](
    chance : Real, state : S, action : A, fallback : D.List[Branch[S, A]],
) : D.Result[Problem[E], D.List[Branch[S, A]]] !{} =
    let valid <- Math.finite(chance)
    if not valid || chance < 0.0 || chance > 1.0 then
        return D.Err(InvalidWeight)
    else
        if chance == 1.0 then
            return D.Ok(D.Cons({weight = 1.0, state = state, action = action}, D.Nil))
        else
            let normalized <- normalize[S, A, E](fallback)
            case normalized
                D.Err(problem) =>
                    return D.Err(problem)
                D.Ok(law) =>
                    let scaled <- scale[S, A](law, 1.0 - chance)
                    if chance == 0.0 then
                        return D.Ok(scaled)
                    else
                        return D.Ok(D.Cons({weight = chance, state = state, action = action}, scaled))

#! The total weight of the branches that satisfy a condition.
export define mass[S : Type, A : Type](matches : S * A -> Bool !{}, branches : D.List[Branch[S, A]]) : Real !{} =
    D.List.fold[Branch[S, A], Real](none, add, branches)
where
    define none(nothing : Unit) : Real !{} =
        return 0.0
    define add(branch : Branch[S, A], rest : Real) : Real !{} =
        let selected <- matches(branch.state, branch.action)
        if selected then
            return branch.weight + rest
        else
            return rest
```

`mass` uses `D.List.fold`, the right fold of the list, so the weights are added from the last branch to the first, $w_1 + (w_2 + (\cdots + 0))$. The order matters only for the rounding of floating-point sums.

## Examples

The tests check the operations on four small cases. With $q = 1/4$ and a fallback of two branches with weights 1 and 2, `replace` gives the probabilities $1/4$, $1/4$ and $1/2$, and each fallback branch keeps its state and action. An empty fallback is accepted if $q = 1$ and is a `ZeroTotalWeight` if $q < 1$, and $q = 1.1$ is an `InvalidWeight`.

Sequential laws are normalized separately. If the first has probabilities $1/4$ and $3/4$, and success then has probability $1/2$ and $1/4$, success has probability $\frac14 \cdot \frac12 + \frac34 \cdot \frac14 = \frac{5}{16}$ overall. The last test gives `normalize` single branches of weight $0$, $-1$ and $2$ and expects `ZeroTotalWeight`, `InvalidWeight` and success. These tests support the contracts above on the listed inputs only; the package states no property over generated laws.

```qvr
family Refusal : Type deriving (Eq)
    constructor GaveUp : Refusal

define replacement() : Bool !{} =
    let one : Branch[Int, Bool] = {weight = 1.0, state = 11, action = false}
    let two : Branch[Int, Bool] = {weight = 2.0, state = 22, action = true}
    let result <- replace[Int, Bool, Refusal](0.25, 33, false, D.Cons(one, D.Cons(two, D.Nil)))
    case result
        D.Ok(D.Cons(a, D.Cons(b, D.Cons(c, D.Nil)))) =>
            let weights = a.weight == 0.25 && b.weight == 0.25 && c.weight == 0.5
            let states = a.state == 33 && b.state == 11 && c.state == 22
            return weights && states && (not a.action) && (not b.action) && c.action
        _ =>
            return false

define replacement_boundaries() : Bool !{} =
    let fallback : Branch[Int, Bool] = {weight = 2.0, state = 11, action = false}
    let certain <- replace[Int, Bool, Refusal](1.0, 33, true, D.Nil)
    let absent <- replace[Int, Bool, Refusal](0.0, 33, true, D.Cons(fallback, D.Nil))
    let impossible <- replace[Int, Bool, Refusal](0.5, 33, true, D.Nil)
    let invalid <- replace[Int, Bool, Refusal](1.1, 33, true, D.Nil)
    case (certain, absent, impossible, invalid)
        (D.Ok(D.Cons(a, D.Nil)), D.Ok(D.Cons(b, D.Nil)), D.Err(ZeroTotalWeight), D.Err(InvalidWeight)) =>
            return a.weight == 1.0 && a.state == 33 && b.weight == 1.0 && b.state == 11
        _ =>
            return false

define second_stage(quick : Bool, action : Int) : D.Result[Problem[Refusal], D.List[Branch[Bool, Int]]] !{} =
    let yes : Branch[Bool, Int] = {weight = 1.0, state = true, action = action}
    let no : Branch[Bool, Int] = {weight = select(quick, 1.0, 3.0), state = false, action = action}
    return D.Ok(D.Cons(yes, D.Cons(no, D.Nil)))

define succeeded(state : Bool, action : Int) : Bool !{} =
    return state

define sequential_success() : Real !{} =
    let quick : Branch[Bool, Int] = {weight = 1.0, state = true, action = 0}
    let slow : Branch[Bool, Int] = {weight = 3.0, state = false, action = 0}
    let result <- bind[Bool, Int, Bool, Int, Refusal](D.Cons(quick, D.Cons(slow, D.Nil)), second_stage)
    case result
        D.Ok(law) =>
            mass[Bool, Int](succeeded, law)
        D.Err(_) =>
            return -1.0

define invalid_law(weight : Real) : Int !{} =
    let branch : Branch[Int, Int] = {weight = weight, state = 0, action = 0}
    let result <- normalize[Int, Int, Refusal](D.Cons(branch, D.Nil))
    case result
        D.Err(ZeroTotalWeight) =>
            return 1
        D.Err(InvalidWeight) =>
            return 2
        D.Err(_) =>
            return -1
        D.Ok(_) =>
            return 0

test "replacement keeps the state and action of each fallback branch" =
    expect replacement()

test "replacement needs a fallback exactly when the fallback is possible" =
    expect replacement_boundaries()

test "sequential laws are normalized separately" =
    expect sequential_success() == 5/16 exactly

test "a law needs nonnegative weights with a positive sum" =
    expect invalid_law(0.0) == 1 exactly
    expect invalid_law(-1.0) == 2 exactly
    expect invalid_law(2.0) == 0 exactly
```

## References

- Rabin, M. O. (1963). Probabilistic automata. *Information and Control*, 6(3), 230–245. [doi:10.1016/S0019-9958(63)90290-0](https://doi.org/10.1016/S0019-9958(63)90290-0)
