---
title: "An example of active perception"
description: "Late reports and a continuous signal queried by availability, and a viewer whose gaze decides when the next picture appears."
---

This module uses the interface in three ways: to read reports that arrive late, to integrate a continuous signal, and to model a viewer whose eye movements determine what is seen next.

## Reports and signals

A report with value 10 describes time 0 but arrives at time 2, and a report with value 1 arrives at time 1. The sum of the available reports is thus 1 at time 1 and 11 at time 2. A signal with rate 3 that lasts for 2 units has integral $3/2$ at time $1/2$ and $6$ from time 2 on.

## Looking and seeing

A viewer sees a scene and looks at a near location with probability $1/4$ or a far one with probability $3/4$. The next picture appears after $0.5$ units in the first case and $1.5$ in the second, and the viewer reports how much time has passed. The expected report is

$$\tfrac14 \cdot \tfrac12 + \tfrac34 \cdot \tfrac32 = \tfrac54.$$

With a maximum of one input, both paths stop before the second picture and are marked as truncated.

## Combining steps

The final examples combine two steps. The first has probabilities $1/4$ and $3/4$, and success then has probability $1/2$ and $1/4$. Overall, success has probability $\frac14 \cdot \frac12 + \frac34 \cdot \frac14 = \frac{5}{16}$.

```qvr
import std.data as D
import cognitive_interface as C
import cognitive_interface.finite as F
import interaction as R
import interaction.runs as Runs

define before(a : Real, b : Real) : Bool !{} =
    return a <= b

define restrict_reports(at : Real, history : D.List[C.Event[Real, Int]]) : D.List[C.Event[Real, Int]] !{} =
    C.prefix[Real, Int](before, at, history)

define report_sum(until : Real, history : D.List[C.Event[Real, Int]]) : Int !{} =
    D.fold_left[C.Event[Real, Int], Int](add, 0, history)
where
    define add(total : Int, event : C.Event[Real, Int]) : Int !{} =
        return total + event.value

define available_reports(at : Real) : Int !{} =
    let model : C.Process[Real, D.List[C.Event[Real, Int]], Int] = {restrict = restrict_reports, evaluate = report_sum}
    let reports : D.List[C.Event[Real, Int]] = D.Cons({occurred = 0.0, available = 2.0, value = 10}, D.Cons({occurred = 1.0, available = 1.0, value = 1}, D.Nil))
    C.query[Real, D.List[C.Event[Real, Int]], Int](model, at, reports)

record Signal { rate : Real, duration : Real }

define restrict_signal(at : Real, signal : Signal) : Signal !{} =
    return {rate = signal.rate, duration = select(at < signal.duration, at, signal.duration)}

define integrate_signal(at : Real, signal : Signal) : Real !{} =
    return signal.rate * signal.duration

define signal_integral(at : Real) : Real !{} =
    let process : C.Process[Real, Signal, Real] = {restrict = restrict_signal, evaluate = integrate_signal}
    C.query[Real, Signal, Real](process, at, {rate = 3.0, duration = 2.0})

family Input : Type
    constructor Scene : Input
    constructor Frame : Input

family Output : Type
    constructor Gaze : Bool -> Output
    constructor Percept : Real -> Output

define visual_step(state : Int, previous : Real, input : C.Event[Real, Input]) : D.Result[F.Problem, D.List[F.Branch[Int, Output]]] !{} =
    case input.value
        Scene =>
            let near : F.Branch[Int, Output] = {weight = 1.0, state = state + 1, action = D.Cons(Gaze(true), D.Nil)}
            let far : F.Branch[Int, Output] = {weight = 3.0, state = state + 2, action = D.Cons(Gaze(false), D.Nil)}
            return D.Ok(D.Cons(near, D.Cons(far, D.Nil)))
        Frame =>
            let branch : F.Branch[Int, Output] = {weight = 1.0, state = state, action = D.Cons(Percept(input.available - previous), D.Nil)}
            return D.Ok(D.Cons(branch, D.Nil))

define offer(world : D.Option[C.Event[Real, Input]]) : D.Option[C.Event[Real, Input]] !{} =
    return world

define advance(world : D.Option[C.Event[Real, Input]], input : C.Event[Real, Input], outputs : D.List[Output]) : D.Option[C.Event[Real, Input]] * D.Option[Real] !{} =
    case outputs
        D.Cons(Gaze(near), _) =>
            let delay = select(near, 0.5, 1.5)
            let next : C.Event[Real, Input] = {occurred = input.available, available = input.available + delay, value = Frame}
            return (D.Some(next), (D.None : D.Option[Real]))
        D.Cons(Percept(value), _) =>
            return ((D.None : D.Option[C.Event[Real, Input]]), D.Some(value))
        D.Nil =>
            return ((D.None : D.Option[C.Event[Real, Input]]), (D.None : D.Option[Real]))

define visual_protocol() : F.Protocol[D.Option[C.Event[Real, Input]], Real, Input, Output, Real] !{} =
    return {offer = offer, advance = advance}

define observed_mass(paths : D.List[F.Path[Real, Int, Output, Real]], end : Runs.End) : Real !{} =
    D.List.fold[F.Path[Real, Int, Output, Real], Real](none, add, paths)
where
    define none(empty : Unit) : Real !{} =
        return 0.0
    define add(path : F.Path[Real, Int, Output, Real], rest : Real) : Real !{} =
        if path.status == end then
            case path.records
                D.Cons(event, _) =>
                    return path.weight * event.value + rest
                D.Nil =>
                    return path.weight + rest
        else
            return rest

define perception(horizon : Int, finished : Bool, available : Real) : Real !{} =
    let first : C.Event[Real, Input] = {occurred = 0.0, available = available, value = Scene}
    let protocol <- visual_protocol()
    let outcome <- F.run[Real, Int, D.Option[C.Event[Real, Input]], Input, Output, Real](before, horizon, 0.0, visual_step, protocol, 0, D.Some(first))
    case outcome
        D.Err(R.Declined(F.InvalidClock)) =>
            return -1.0
        D.Err(_) =>
            return -2.0
        D.Ok(paths) =>
            if finished then
                observed_mass(paths, Runs.Finished)
            else
                observed_mass(paths, Runs.Truncated)

define conditional(quick : Bool, outputs : D.List[Int]) : D.Result[F.Problem, D.List[F.Branch[Bool, Int]]] !{} =
    let no_weight = select(quick, 1.0, 3.0)
    let yes : F.Branch[Bool, Int] = {weight = 1.0, state = true, action = outputs}
    let no : F.Branch[Bool, Int] = {weight = no_weight, state = false, action = outputs}
    return D.Ok(D.Cons(yes, D.Cons(no, D.Nil)))

define weighted_success(law : D.List[F.Branch[Bool, Int]]) : Real !{} =
    D.List.fold[F.Branch[Bool, Int], Real](none, add, law)
where
    define none(empty : Unit) : Real !{} =
        return 0.0
    define add(branch : F.Branch[Bool, Int], rest : Real) : Real !{} =
        return select(branch.state, branch.weight, 0.0) + rest

define composed_law() : Real !{} =
    let quick : F.Branch[Bool, Int] = {weight = 1.0, state = true, action = D.Nil}
    let slow : F.Branch[Bool, Int] = {weight = 3.0, state = false, action = D.Nil}
    let result <- R.bind[Bool, D.List[Int], Bool, D.List[Int], F.ClockProblem](D.Cons(quick, D.Cons(slow, D.Nil)), conditional)
    case result
        D.Ok(law) =>
            weighted_success(law)
        D.Err(_) =>
            return -1.0

define invalid_law(weight : Real) : Int !{} =
    let branch : F.Branch[Int, Int] = {weight = weight, state = 0, action = D.Nil}
    let result <- R.normalize[Int, D.List[Int], F.ClockProblem](D.Cons(branch, D.Nil))
    case result
        D.Err(R.ZeroTotalWeight) =>
            return 1
        D.Err(R.InvalidWeight) =>
            return 2
        D.Err(_) =>
            return -1
        D.Ok(_) =>
            return 0

test "prefix excludes a report until its availability" =
    expect available_reports(1.0) == 1 exactly
    expect available_reports(2.0) == 11 exactly

test "the same process interface restricts a continuous segment" =
    expect signal_integral(0.5) == 3/2 exactly
    expect signal_integral(3.0) == 6 exactly

test "gaze changes the next frame and the elapsed-time record" =
    expect perception(2, true, 0.0) == 5/4 exactly

test "a branch with more input stops at the budget" =
    expect perception(1, false, 0.0) == 1 exactly
    expect perception(1, true, 0.0) == 0 exactly

test "a report cannot be available before its occurrence" =
    expect perception(2, true, -1.0) == -1 exactly

test "sequential kernels normalize each conditional separately" =
    expect composed_law() == 5/16 exactly

test "a conditional law needs nonnegative weights and positive total" =
    expect invalid_law(0.0) == 1 exactly
    expect invalid_law(-1.0) == 2 exactly
```
