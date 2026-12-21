---
title: "Models in interaction with a task"
description: "Task protocols that choose each input from earlier actions, every path of a model through a task, and the exact probability of a record."
---

In an adaptive task, each input is chosen from the participant's earlier responses. This module runs a model, given by the [steps](../interaction.qvr.md#models) of `interaction`, through such a task and returns every path with its probability, from which the probability of any record follows by summation.

## Tasks and the probability of a record

A task is described by a `Protocol` with a state $w$ of its own. `offer` gives the next input, or none if the task is over, and `advance` updates $w$ after an input and the action it led to, and may record an observation. The next input can thus depend on earlier actions.

`run` follows every sequence of branches with positive probability, up to a maximum number of inputs that we refer to as the *horizon*. A path has probability

$$\prod_n K(s_{n+1}, a_n \mid s_n, i_n),$$

where $i_n$ is what the protocol offers at step $n$ and $K$ is normalized at each step. Each `Path` is returned with its final state, its observations in order, and a mark that states whether the protocol ended (`Finished`) or the horizon was reached with an input still on offer (`Truncated`). The protocol is asked for an input before the horizon is checked, so a task that has ended is `Finished` even when no inputs remain.

`run` returns `InvalidHorizon` for a negative horizon and otherwise the first problem that a step or its normalization reports, in the order described below. If no step reports a problem, the probabilities of the paths sum to one up to floating-point rounding, since each round replaces a partial path by children whose normalized weights sum to its own.

Several paths can have the same observations, since the states are not observed. `probability` sums the weights of the paths that satisfy a condition. If the observations have a further error distribution, apply it to each path before summing.

The number of paths can grow exponentially with the horizon, as $b^n$ for a step with $b$ branches, since paths that reach the same state are not merged.

## The frontier of a run

`run` keeps a list of partial paths, which we refer to as the *frontier*, in the order of a depth-first enumeration. Each entry is either open or closed, and a closed entry has either ended or met a problem. One round replaces each open entry, in place, by the open entries for its branches, in the order of the branches, or by its end if the task offers no input.

After $h$ rounds, where $h$ is the horizon, every open entry has received $h$ inputs, and it ends as `Finished` if the task offers no further input and as `Truncated` otherwise. A run is thus a fold of $h$ rounds over the frontier followed by one closing pass.

Expanding in place keeps the frontier in the order in which a depth-first search would reach its entries. The paths are thus returned in that order, and if several steps report problems, the problem returned is the one that a depth-first search would meet first. Every open entry is expanded in each round, including entries after a failure, so a model's step may be called on states that a search stopping at the first problem would not reach. Since steps and protocols are pure, this does not change the result.

The frontier is a list because its length varies from round to round and its entries hold states, task states and observations of any type. The following block defines the exported types `Protocol`, `End` and `Path`, the private types of the frontier, and the operations `run` and `probability`.

```qvr
import std.data as D
import interaction as K

#! A task: what it offers next, and how an action changes it.
export family Protocol[W : Type, I : Type, A : Type, R : Type] : Type = { offer : W -> D.Option[I] !{}, advance : W * I * A -> W * D.Option[R] !{} }

#! Whether the protocol ended or the horizon was reached first.
export family End : Type deriving (Eq)
    constructor Finished : End
    constructor Truncated : End

#! One sequence of branches: its probability, its final state, its
#! observations in order, and how it ended.
export family Path[S : Type, R : Type] : Type = { weight : Real, state : S, records : D.List[R], status : End }

# A partial path: the model's and the task's states, the probability so far,
# and the observations, latest first.
family Partial[S : Type, W : Type, R : Type] : Type = { state : S, world : W, weight : Real, seen : D.List[R] }

# How a closed entry of the frontier ended.
family Settled[S : Type, R : Type, E : Type] : Type
    constructor Ended : Path[S, R] -> Settled[S, R, E]
    constructor Failed : K.Problem[E] -> Settled[S, R, E]

# An entry of the frontier.
family Entry[S : Type, W : Type, R : Type, E : Type] : Type
    constructor Live : Partial[S, W, R] -> Entry[S, W, R, E]
    constructor Done : Settled[S, R, E] -> Entry[S, W, R, E]

define observe[R : Type](observation : D.Option[R], seen : D.List[R]) : D.List[R] !{} =
    case observation
        D.None =>
            return seen
        D.Some(record) =>
            return D.Cons(record, seen)

define finish[S : Type, W : Type, R : Type](partial : Partial[S, W, R], status : End) : Path[S, R] !{} =
    let records <- D.reverse[R](partial.seen)
    return {weight = partial.weight, state = partial.state, records = records, status = status}

# The open entries for the branches of a normalized law, in order.
define children[S : Type, W : Type, I : Type, A : Type, R : Type, E : Type](
    protocol : Protocol[W, I, A, R], partial : Partial[S, W, R], input : I, law : D.List[K.Branch[S, A]],
) : D.List[Entry[S, W, R, E]] !{} =
    D.List.map[K.Branch[S, A], Entry[S, W, R, E]](follow, law)
where
    define follow(branch : K.Branch[S, A]) : Entry[S, W, R, E] !{} =
        let (next_world, observation) <- protocol.advance(partial.world, input, branch.action)
        let records <- observe[R](observation, partial.seen)
        let next : Partial[S, W, R] = {state = branch.state, world = next_world, weight = partial.weight * branch.weight, seen = records}
        return Live(next)

# The entries that replace an open entry that may still receive an input.
define expand[S : Type, W : Type, I : Type, A : Type, R : Type, E : Type](
    step : K.Step[S, I, A, E], protocol : Protocol[W, I, A, R], partial : Partial[S, W, R],
) : D.List[Entry[S, W, R, E]] !{} =
    let offered <- protocol.offer(partial.world)
    case offered
        D.None =>
            let finished <- finish[S, W, R](partial, Finished)
            return D.Cons(Done(Ended(finished)), D.Nil)
        D.Some(input) =>
            let result <- step(partial.state, input)
            case result
                D.Err(problem) =>
                    return D.Cons(Done(Failed(problem)), D.Nil)
                D.Ok(branches) =>
                    let normalized <- K.normalize[S, A, E](branches)
                    case normalized
                        D.Err(problem) =>
                            return D.Cons(Done(Failed(problem)), D.Nil)
                        D.Ok(law) =>
                            children[S, W, I, A, R, E](protocol, partial, input, law)

# One round: every open entry is replaced in place.
define expand_all[S : Type, W : Type, I : Type, A : Type, R : Type, E : Type](
    step : K.Step[S, I, A, E], protocol : Protocol[W, I, A, R], frontier : D.List[Entry[S, W, R, E]],
) : D.List[Entry[S, W, R, E]] !{} =
    D.List.fold[Entry[S, W, R, E], D.List[Entry[S, W, R, E]]](nothing, place, frontier)
where
    define nothing(empty : Unit) : D.List[Entry[S, W, R, E]] !{} =
        return D.Nil
    define place(entry : Entry[S, W, R, E], later : D.List[Entry[S, W, R, E]]) : D.List[Entry[S, W, R, E]] !{} =
        case entry
            Live(partial) =>
                let replaced <- expand[S, W, I, A, R, E](step, protocol, partial)
                D.append[Entry[S, W, R, E]](replaced, later)
            Done(outcome) =>
                return D.Cons(Done(outcome), later)

# The outcome of an entry once the horizon is reached.
define settle[S : Type, W : Type, I : Type, A : Type, R : Type, E : Type](
    protocol : Protocol[W, I, A, R], entry : Entry[S, W, R, E],
) : Settled[S, R, E] !{} =
    case entry
        Done(outcome) =>
            return outcome
        Live(partial) =>
            let offered <- protocol.offer(partial.world)
            case offered
                D.None =>
                    let finished <- finish[S, W, R](partial, Finished)
                    return Ended(finished)
                D.Some(_) =>
                    let truncated <- finish[S, W, R](partial, Truncated)
                    return Ended(truncated)

#! Every path of a model through a task, with at most `horizon` inputs.
export define run[S : Type, W : Type, I : Type, A : Type, R : Type, E : Type](
    horizon : Int, step : K.Step[S, I, A, E], protocol : Protocol[W, I, A, R], initial : S, world : W,
) : D.Result[K.Problem[E], D.List[Path[S, R]]] !{} =
    if horizon < 0 then
        return D.Err(K.InvalidHorizon)
    else
        let start : Partial[S, W, R] = {state = initial, world = world, weight = 1.0, seen = D.Nil}
        let rounds <- D.range(0, horizon)
        let frontier <- D.fold_left[Int, D.List[Entry[S, W, R, E]]](next_round, D.Cons(Live(start), D.Nil), rounds)
        D.List.fold[Entry[S, W, R, E], D.Result[K.Problem[E], D.List[Path[S, R]]]](complete, collect, frontier)
where
    define next_round(frontier : D.List[Entry[S, W, R, E]], index : Int) : D.List[Entry[S, W, R, E]] !{} =
        expand_all[S, W, I, A, R, E](step, protocol, frontier)
    define complete(empty : Unit) : D.Result[K.Problem[E], D.List[Path[S, R]]] !{} =
        return D.Ok(D.Nil)
    define collect(entry : Entry[S, W, R, E], later : D.Result[K.Problem[E], D.List[Path[S, R]]]) : D.Result[K.Problem[E], D.List[Path[S, R]]] !{} =
        let outcome <- settle[S, W, I, A, R, E](protocol, entry)
        case outcome
            Failed(problem) =>
                return D.Err(problem)
            Ended(found) =>
                case later
                    D.Err(problem) =>
                        return D.Err(problem)
                    D.Ok(paths) =>
                        return D.Ok(D.Cons(found, paths))

#! The total probability of the paths that satisfy a condition.
export define probability[S : Type, R : Type](matches : Path[S, R] -> Bool !{}, paths : D.List[Path[S, R]]) : Real !{} =
    D.List.fold[Path[S, R], Real](none, add, paths)
where
    define none(empty : Unit) : Real !{} =
        return 0.0
    define add(found : Path[S, R], rest : Real) : Real !{} =
        let selected <- matches(found)
        if selected then
            return found.weight + rest
        else
            return rest
```

`probability` uses the right fold of the list, so it adds the weights from the last path to the first.

## Examples

The tests run one small task. A person attempts an item up to three times and stops once they succeed. An attempt succeeds with probability $1/2$, and each failure is counted in the state. The task thus ends on the first attempt with probability $1/2$, on the second with $1/4$, and on the third with $1/8$. With a horizon of three, the remaining $1/8$ is returned as truncated, since the task would offer a fourth attempt.

The second test checks the problems. A model that declines a second attempt ends the computation with its own problem when the horizon admits that attempt, a horizon of one returns paths because the declined attempt is never made, and a negative horizon is an `InvalidHorizon`.

```qvr
family Refusal : Type deriving (Eq)
    constructor GaveUp : Refusal

# An attempt succeeds with probability 1/2; the state counts failures.
define attempt(failures : Int, patience : Int) : D.Result[K.Problem[Refusal], D.List[K.Branch[Int, Bool]]] !{} =
    if failures >= patience then
        return D.Err(K.Declined(GaveUp))
    else
        let success : K.Branch[Int, Bool] = {weight = 3.0, state = failures, action = true}
        let failure : K.Branch[Int, Bool] = {weight = 3.0, state = failures + 1, action = false}
        return D.Ok(D.Cons(success, D.Cons(failure, D.Nil)))

# Whether the task is open, and the patience it offers as input.
family World : Type
    constructor Open : Int -> World
    constructor Closed : World

define offer_attempt(world : World) : D.Option[Int] !{} =
    case world
        Open(patience) =>
            return D.Some(patience)
        Closed =>
            return D.None

define after_attempt(world : World, patience : Int, success : Bool) : World * D.Option[Bool] !{} =
    if success then
        return (Closed, D.Some(success))
    else
        return (Open(patience), D.Some(success))

define attempts(horizon : Int, patience : Int) : D.Result[K.Problem[Refusal], D.List[Path[Int, Bool]]] !{} =
    let task : Protocol[World, Int, Bool, Bool] = {offer = offer_attempt, advance = after_attempt}
    run[Int, World, Int, Bool, Bool, Refusal](horizon, attempt, task, 0, Open(patience))

define ended_after(failures : Int, status : End) : Real !{} =
    let result <- attempts(3, 10)
    case result
        D.Ok(paths) =>
            probability[Int, Bool](matches, paths)
        D.Err(_) =>
            return -1.0
where
    define matches(path : Path[Int, Bool]) : Bool !{} =
        let observed <- D.length[Bool](path.records)
        let expected = select(status == Finished, failures + 1, failures)
        return path.state == failures && path.status == status && observed == expected

define refused(horizon : Int, patience : Int) : Int !{} =
    let result <- attempts(horizon, patience)
    case result
        D.Err(K.Declined(GaveUp)) =>
            return 1
        D.Err(K.InvalidHorizon) =>
            return 2
        D.Err(_) =>
            return 3
        D.Ok(_) =>
            return 0

test "the task ends when the person succeeds, and the rest is truncated" =
    expect ended_after(0, Finished) == 1/2 exactly
    expect ended_after(1, Finished) == 1/4 exactly
    expect ended_after(2, Finished) == 1/8 exactly
    expect ended_after(3, Truncated) == 1/8 exactly

test "a model that declines an input ends the computation" =
    expect refused(3, 1) == 1 exactly
    expect refused(1, 1) == 0 exactly
    expect refused(-1, 1) == 2 exactly
```
