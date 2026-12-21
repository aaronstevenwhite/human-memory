---
title: "An example of active perception"
description: "Late reports and a continuous signal queried by availability, and a viewer whose gaze decides when the next picture appears."
---

A model may receive information some time after the event that it reports, and the timing of a task may depend on the model's own behavior. This example uses the interface in three ways: to read reports that arrive late, to integrate a continuous signal, and to model a viewer whose eye movements determine when the next picture is seen. All of its numbers are chosen so that the checks are exact.

## Reports and signals

A report with value 10 describes time 0 but arrives at time 2, and a report with value 1 arrives at time 1. The sum of the available reports is thus 1 at time 1 and 11 at time 2. A signal with rate 3 that lasts for 2 units has integral $3/2$ at time $1/2$ and $6$ from time 2 on.

`Reports` and `Signals` provide the same restriction interface, [`HistoryCut`](../../cognitive_interface.qvr.md#composing-history-restrictions), on finite, nonnegative real times. The first retains the reports available at the query time. The second takes the smaller of the query time and the signal's duration. Both restrictions thus compose by taking the earlier time, which is the equation that `HistoryCut` requires.

Because the times are real, Quivers records that equation as assumed for both providers. The test of repeated cuts checks it on one pair of times for each, in both orders of nesting. The observers then evaluate the restricted history by summing the reports or by multiplying the rate by the restricted duration.

## Looking and seeing

A viewer sees a scene and looks at a near location with probability $1/4$ or a far one with probability $3/4$. The next picture appears after $0.5$ units in the first case and $1.5$ in the second, and the viewer reports how much time has passed. The expected report is

$$\tfrac14 \cdot \tfrac12 + \tfrac34 \cdot \tfrac32 = \tfrac54.$$

With a maximum of one input, both paths stop before the second picture and are marked as truncated, so the truncated paths have total probability one and the finished paths have none. A scene whose availability precedes its occurrence is rejected with `InvalidClock`. In that test the availability also precedes the origin of the run. The three tests of the second block separate the conditions that `run` checks. A scene available at 0.5 and a frame available at 1.0, each after its occurrence, are admitted. A scene that occurs at 1.0 but is available at 0.5 is declined, where only the occurrence condition fails. A scene available at 2.0 followed by a frame available at 1.0 is declined, where only the condition against the previous input fails.

## Combining steps

The final tests combine two steps with [`bind`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction.qvr.md#operations-on-a-step). The first has probabilities $1/4$ and $3/4$, and success then has probability $1/2$ and $1/4$. Overall, success has probability $\frac14 \cdot \frac12 + \frac34 \cdot \frac14 = \frac{5}{16}$. A conditional law with a single branch of weight zero or of negative weight is rejected as `ZeroTotalWeight` or `InvalidWeight`.

The first block below defines the two providers, the viewer and its task, and eight tests. The second defines a queue of inputs and the three tests of the clock conditions.

```qvr
import std.data as D
import cognitive_interface as C
import cognitive_interface.finite as F
import interaction as R
import interaction.runs as Runs

define before(a : Real, b : Real) : Bool !{} =
    return a <= b

define earlier_time(s : Real, t : Real) : Real !{} =
    return select(s <= t, s, t)

module Reports : C.HistoryCut
    export family Time : Type = Real
    export family History : Type = D.List[C.Event[Real, Int]]

    export define earlier(s : Time, t : Time) : Time !{} =
        earlier_time(s, t)

    export define restrict(through : Time, history : History) : History !{} =
        C.prefix[Real, Int](before, through, history)

module ReportObserver = C.Observe(Reports)

define report_sum(until : Real, history : D.List[C.Event[Real, Int]]) : Int !{} =
    D.fold_left[C.Event[Real, Int], Int](add, 0, history)
where
    define add(total : Int, event : C.Event[Real, Int]) : Int !{} =
        return total + event.value

define reports() : D.List[C.Event[Real, Int]] !{} =
    return D.Cons({occurred = 0.0, available = 2.0, value = 10}, D.Cons({occurred = 1.0, available = 1.0, value = 1}, D.Nil))

define available_reports(at : Real) : Int !{} =
    let history <- reports()
    ReportObserver.at[Int](report_sum, at, history)

record Signal { rate : Real, duration : Real }

module Signals : C.HistoryCut
    export family Time : Type = Real
    export family History : Type = Signal

    export define earlier(s : Time, t : Time) : Time !{} =
        earlier_time(s, t)

    export define restrict(through : Time, signal : History) : History !{} =
        let duration <- earlier_time(through, signal.duration)
        return {rate = signal.rate, duration = duration}

module SignalObserver = C.Observe(Signals)

define integrate_signal(at : Real, signal : Signal) : Real !{} =
    return signal.rate * signal.duration

define signal_integral(at : Real) : Real !{} =
    SignalObserver.at[Real](integrate_signal, at, {rate = 3.0, duration = 2.0})

define early_report(history : D.List[C.Event[Real, Int]]) : Bool !{} =
    case history
        D.Cons(event, D.Nil) =>
            return event.occurred == 1.0 && event.available == 1.0 && event.value == 1
        _ =>
            return false

define report_cuts() : Bool !{} =
    let history <- reports()
    let early <- Reports.restrict(1.0, history)
    let late <- Reports.restrict(2.0, history)
    let early_then_late <- Reports.restrict(2.0, early)
    let late_then_early <- Reports.restrict(1.0, late)
    let forward <- early_report(early_then_late)
    let backward <- early_report(late_then_early)
    return forward && backward

define signal_cuts() : Bool !{} =
    let signal : Signal = {rate = 3.0, duration = 2.0}
    let early <- Signals.restrict(0.5, signal)
    let late <- Signals.restrict(3.0, signal)
    let early_then_late <- Signals.restrict(3.0, early)
    let late_then_early <- Signals.restrict(0.5, late)
    let forward = early_then_late.duration == early.duration && early_then_late.rate == signal.rate
    let backward = late_then_early.duration == early.duration && late_then_early.rate == signal.rate
    return forward && backward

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

test "repeated cuts retain the earlier history in both representations" =
    expect report_cuts()
    expect signal_cuts()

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

```qvr
define queued(world : D.List[C.Event[Real, Input]]) : D.Option[C.Event[Real, Input]] !{} =
    case world
        D.Cons(next, _) =>
            return D.Some(next)
        D.Nil =>
            return (D.None : D.Option[C.Event[Real, Input]])

define dequeue(world : D.List[C.Event[Real, Input]], input : C.Event[Real, Input], outputs : D.List[Output]) : D.List[C.Event[Real, Input]] * D.Option[Real] !{} =
    case world
        D.Cons(_, rest) =>
            return (rest, (D.None : D.Option[Real]))
        D.Nil =>
            return (world, (D.None : D.Option[Real]))

define clock_outcome(events : D.List[C.Event[Real, Input]]) : Int !{} =
    let protocol : F.Protocol[D.List[C.Event[Real, Input]], Real, Input, Output, Real] = {offer = queued, advance = dequeue}
    let outcome <- F.run[Real, Int, D.List[C.Event[Real, Input]], Input, Output, Real](before, 3, 0.0, visual_step, protocol, 0, events)
    case outcome
        D.Err(R.Declined(F.InvalidClock)) =>
            return -1
        D.Err(_) =>
            return -2
        D.Ok(_) =>
            return 0

define scene(occurred : Real, available : Real) : C.Event[Real, Input] !{} =
    return {occurred = occurred, available = available, value = Scene}

define frame(occurred : Real, available : Real) : C.Event[Real, Input] !{} =
    return {occurred = occurred, available = available, value = Frame}

define one_input(occurred : Real, available : Real) : Int !{} =
    let only <- scene(occurred, available)
    let outcome <- clock_outcome(D.Cons(only, D.Nil))
    return outcome

define two_inputs(first_occurred : Real, first_available : Real, second_occurred : Real, second_available : Real) : Int !{} =
    let first <- scene(first_occurred, first_available)
    let second <- frame(second_occurred, second_available)
    let outcome <- clock_outcome(D.Cons(first, D.Cons(second, D.Nil)))
    return outcome

test "inputs in order of availability, each after its occurrence, are admitted" =
    expect two_inputs(0.0, 0.5, 0.5, 1.0) == 0 exactly

test "an input available after the origin but before its occurrence is declined" =
    expect one_input(1.0, 0.5) == -1 exactly

test "an input available before the previous input is declined" =
    expect two_inputs(0.0, 2.0, 0.5, 1.0) == -1 exactly
```
