---
title: "Timed models in interaction with a task"
description: "Exact runs of a model through a task with timed input events, whose arrival times may depend on earlier outputs."
---

In some tasks the next input depends on when the participant responded, as well as on what the response was. A picture may appear some time after the eyes reach a certain place, for instance. This module adds time to the [interaction](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction.qvr.md) of a model with a task, for models whose outputs at each step have finitely many possibilities. Inputs are [events](../cognitive_interface.qvr.md#events-and-availability), and so are the outputs and observations that result.

## Models and tasks

Let the model be in state $s$, let $t$ be the time of the last input, and let $e$ be a new input event. A `Step` gives the joint probability of the next state and a list of outputs,

$$K(s', o \mid s, t, e),$$

as a list of branches whose action is the list of outputs. Because $t$ and the time of $e$ are both given, the model can take into account how much time has passed. Steps are combined with the [operations](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction.qvr.md#operations-on-a-step) `normalize`, `bind` and `replace` of `interaction`.

A `Protocol` offers input events and receives each event together with the outputs it led to. The time of the next input can thus depend on the outputs.

The following block declares these types as instances of the corresponding types of `interaction`, with events as inputs and lists of outputs as actions. `Problem` fixes the model-specific problem to `ClockProblem`, whose one constructor, `InvalidClock`, reports an input with an inadmissible time.

```qvr
import std.data as D
import cognitive_interface as C
import interaction as R
import interaction.runs as Runs

#! An input that became available before it occurred, or before the last one.
export family ClockProblem : Type deriving (Eq)
    constructor InvalidClock : ClockProblem

#! Why a run has no probability.
export family Problem : Type = R.Problem[ClockProblem]

#! A weighted outcome: the next state, and the list of outputs as its action.
export family Branch[S : Type, O : Type] : Type = R.Branch[S, D.List[O]]

#! The outcomes of a state, the time of the last input, and a new input.
export family Step[S : Type, T : Type, I : Type, O : Type] : Type = S * T * C.Event[T, I] -> D.Result[Problem, D.List[Branch[S, O]]] !{}

#! A task that offers timed inputs.
export family Protocol[W : Type, T : Type, I : Type, O : Type, V : Type] : Type = Runs.Protocol[W, C.Event[T, I], D.List[O], V]
```

## Runs in time

A model with time is a model without it whose state also includes the time of the last input and the outputs so far. `run` applies [`interaction.runs.run`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction/runs.qvr.md#tasks-and-the-probability-of-a-record) to the states $(s, t, h)$ with the law

$$K^{\ast}\big((s', t', h'), o \mid (s, t, h), e\big) = K(s', o \mid s, t, e)\; \mathbf{1}[t' = \mathrm{available}(e)]\; \mathbf{1}[h' = h \cdot o],$$

so that a path has probability $\prod_n K(s_{n+1}, o_n \mid s_n, t_n, e_n)$, with $K$ normalized at each step. A path contains the final state and time, the outputs and observations as events, and whether the task ended or the maximum number of inputs was reached. Outputs and observations take the time at which the input became available, both as the time at which they occurred and as the time at which they became available.

`run` admits an input only if the clock places the time of the last input at or before the input's availability, and the input's occurrence at or before its availability. An input may thus not become available before the previous one or before it occurs, and a violation is reported as `Declined(InvalidClock)`. The first input is compared with the `origin` that the caller passes. With a reflexive clock, inputs at the same time are admitted and are processed in the order offered.

The remaining failures are those of `interaction.runs.run`: a negative horizon, an invalid law, or a problem that the model's step returns. The next block defines `Path` and `run`, with the private state `Timed` that holds the model's state, the time of the last input and the outputs so far.

```qvr
#! One path: its probability, its final state and time, its outputs and
#! observations as events, and how it ended.
export family Path[T : Type, S : Type, O : Type, V : Type] : Type = { weight : Real, state : S, at : T, outputs : D.List[C.Event[T, O]], records : D.List[C.Event[T, V]], status : Runs.End }

# The state of a timed model: its own state, the time of the last input, and
# the outputs so far, latest first.
family Timed[T : Type, S : Type, O : Type] : Type = { state : S, at : T, outputs : D.List[C.Event[T, O]] }

define stamp[T : Type, O : Type](at : T, outputs : D.List[O], seen : D.List[C.Event[T, O]]) : D.List[C.Event[T, O]] !{} =
    D.fold_left[O, D.List[C.Event[T, O]]](push, seen, outputs)
where
    define push(stamped : D.List[C.Event[T, O]], output : O) : D.List[C.Event[T, O]] !{} =
        return D.Cons({occurred = at, available = at, value = output}, stamped)

define timed_branches[T : Type, S : Type, O : Type](
    at : T, seen : D.List[C.Event[T, O]], branches : D.List[Branch[S, O]],
) : D.List[R.Branch[Timed[T, S, O], D.List[O]]] !{} =
    D.List.map[Branch[S, O], R.Branch[Timed[T, S, O], D.List[O]]](timed, branches)
where
    define timed(branch : Branch[S, O]) : R.Branch[Timed[T, S, O], D.List[O]] !{} =
        let outputs <- stamp[T, O](at, branch.action, seen)
        let state : Timed[T, S, O] = {state = branch.state, at = at, outputs = outputs}
        return {weight = branch.weight, state = state, action = branch.action}

define timed_paths[T : Type, S : Type, O : Type, V : Type](paths : D.List[Runs.Path[Timed[T, S, O], C.Event[T, V]]]) : D.List[Path[T, S, O, V]] !{} =
    D.List.map[Runs.Path[Timed[T, S, O], C.Event[T, V]], Path[T, S, O, V]](untimed, paths)
where
    define untimed(path : Runs.Path[Timed[T, S, O], C.Event[T, V]]) : Path[T, S, O, V] !{} =
        let last = path.state
        let outputs <- D.reverse[C.Event[T, O]](last.outputs)
        return {weight = path.weight, state = last.state, at = last.at, outputs = outputs, records = path.records, status = path.status}

#! Every path of a timed model through a task, from the time `origin`.
export define run[T : Type, S : Type, W : Type, I : Type, O : Type, V : Type](
    clock : C.Clock[T], horizon : Int, origin : T, step : Step[S, T, I, O],
    protocol : Protocol[W, T, I, O, V], initial : S, world : W,
) : D.Result[Problem, D.List[Path[T, S, O, V]]] !{} =
    let start : Timed[T, S, O] = {state = initial, at = origin, outputs = D.Nil}
    let task : Runs.Protocol[W, C.Event[T, I], D.List[O], C.Event[T, V]] = {offer = protocol.offer, advance = advance}
    let result <- Runs.run[Timed[T, S, O], W, C.Event[T, I], D.List[O], C.Event[T, V], ClockProblem](horizon, timed_step, task, start, world)
    case result
        D.Err(problem) =>
            return D.Err(problem)
        D.Ok(paths) =>
            let timed <- timed_paths[T, S, O, V](paths)
            return D.Ok(timed)
where
    define timed_step(last : Timed[T, S, O], input : C.Event[T, I]) : D.Result[Problem, D.List[R.Branch[Timed[T, S, O], D.List[O]]]] !{} =
        let forward <- clock(last.at, input.available)
        let available <- clock(input.occurred, input.available)
        if forward && available then
            let result <- step(last.state, last.at, input)
            case result
                D.Err(problem) =>
                    return D.Err(problem)
                D.Ok(branches) =>
                    let timed <- timed_branches[T, S, O](input.available, last.outputs, branches)
                    return D.Ok(timed)
        else
            return D.Err(R.Declined(InvalidClock))
    define advance(current : W, input : C.Event[T, I], outputs : D.List[O]) : W * D.Option[C.Event[T, V]] !{} =
        let (next, observation) <- protocol.advance(current, input, outputs)
        case observation
            D.None =>
                return (next, (D.None : D.Option[C.Event[T, V]]))
            D.Some(value) =>
                return (next, D.Some({occurred = input.available, available = input.available, value = value}))
```

The module has no tests of its own. The [example of active perception](examples/active_perception.qvr.md) checks a run of two inputs, a truncated run, and each of the two clock conditions rejected separately.
