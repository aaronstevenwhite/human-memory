---
title: "An example of active perception"
description: "Late reports and a continuous signal queried by availability, and a viewer whose gaze decides when the next picture appears."
---

A model may receive information some time after the event that it reports, and the timing of a task may depend on the model's own behavior. This example uses the interface in three ways: to read reports that arrive late, to integrate a continuous signal, and to model a viewer whose eye movements determine when the next picture is seen. All of its numbers are chosen so that the checks are exact.

## Reports and signals

A report with value 10 describes time 0 but arrives at time 2, and a report with value 1 arrives at time 1. The sum of the available reports is thus 1 at time 1 and 11 at time 2. A signal with rate 3 that lasts for 2 units has integral $3/2$ at time $1/2$ and $6$ from time 2 on.

`Reports` and `Signals` provide the same restriction interface, [`HistoryCut`](../../cognitive_interface.qvr.md#composing-history-restrictions), on finite, nonnegative real times. The first is the event provider `EventPrefix` applied to real time and integer reports, and retains the reports available at the query time. The second takes the smaller of the query time and the signal's duration. Both restrictions thus compose by taking the earlier time, which is the equation that `HistoryCut` requires.

Because the times are real, Quivers records that equation as assumed for both providers. The test of repeated cuts checks it on one pair of times for each, in both orders of nesting, and a property checks it for the reports at every pair of five times. The observers then evaluate the restricted history by summing the reports or by multiplying the rate by the restricted duration.

## Looking and seeing

A viewer sees a scene and looks at a near location with probability $1/4$ or a far one with probability $3/4$. The next picture appears after $0.5$ units in the first case and $1.5$ in the second, and the viewer reports how much time has passed. The task is thus part of the viewer's program: the program observes the gaze, and the gaze sets the delay to the next picture, which the program observes too. A record of the viewer is its gaze, whether the next picture was seen, and the delay before it.

The probability of a record that includes the picture is the probability of the gaze, since the delay follows from it, and the expected report is

$$\tfrac14 \cdot \tfrac12 + \tfrac34 \cdot \tfrac32 = \tfrac54.$$

A record that ends before the second picture, as it does when the run is limited to one input, holds the gaze alone, and the two such records have total probability one. A scene whose availability precedes its occurrence is rejected with `InvalidClock`; in that test the availability also precedes the origin of the run. The three tests of the second block separate the two conditions that `admitted` checks. A scene available at 0.5 and a frame available at 1.0, each after its occurrence, are admitted. A scene that occurs at 1.0 but is available at 0.5 is declined, where only the occurrence condition fails. A scene available at 2.0 followed by a frame available at 1.0 is declined, where only the condition against the previous input fails.

## Combining steps

The viewer's program composes two steps, the gaze and then the delay that depends on it, which is the [sequential composition](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction.qvr.md#operations-on-a-step) of `interaction`. A record whose delay does not match its gaze has probability zero, which a test checks.

The first block below defines the two providers, the viewer and seven tests. The second defines the three tests of the clock conditions.

```qvr
import std.data as D
import cognitive_interface as C
import cognitive_interface.finite as F
import std.weights as Weights

define earlier_time(s : Real, t : Real) : Real !{} =
    return select(s <= t, s, t)

#! Real time, ordered as usual.
module RealTime : C.Clock
    export family Time : Type = Real
    export define before(s : Real, t : Real) : Bool !{} =
        return s <= t

module Counts : C.Payload
    export family Value : Type = Int

module Reports = C.EventPrefix(RealTime, Counts)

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

# Whether two cuts of the reports keep the same reports as one cut at the
# earlier time.
define reports_nest(s : Real, t : Real) : Bool !{} =
    let history <- reports()
    let inner <- Reports.restrict(t, history)
    let twice <- Reports.restrict(s, inner)
    let at <- Reports.earlier(s, t)
    let once <- Reports.restrict(at, history)
    let a <- report_sum(at, twice)
    let b <- report_sum(at, once)
    let m <- D.length[C.Event[Real, Int]](twice)
    let k <- D.length[C.Event[Real, Int]](once)
    return a == b && m == k

# Whether two cuts of a signal keep the signal of one cut at the earlier time.
define signals_nest(s : Real, t : Real, duration : Real) : Bool !{} =
    let signal : Signal = {rate = 3.0, duration = duration}
    let inner <- Signals.restrict(t, signal)
    let twice <- Signals.restrict(s, inner)
    let at <- Signals.earlier(s, t)
    let once <- Signals.restrict(at, signal)
    return twice.duration == once.duration && twice.rate == once.rate

define signal_cuts() : Bool !{} =
    let signal : Signal = {rate = 3.0, duration = 2.0}
    let early <- Signals.restrict(0.5, signal)
    let late <- Signals.restrict(3.0, signal)
    let early_then_late <- Signals.restrict(3.0, early)
    let late_then_early <- Signals.restrict(0.5, late)
    let forward = early_then_late.duration == early.duration && early_then_late.rate == signal.rate
    let backward = late_then_early.duration == early.duration && late_then_early.rate == signal.rate
    return forward && backward

family Picture : Type
    constructor Scene : Picture
    constructor Frame : Picture

object Trial : FinSet 1

#! A record of the viewer: the gaze (0 far, 1 near), whether the next
#! picture was seen, and the delay before it (0 for 0.5, 1 for 1.5).
record Viewing {gaze : Int, framed : Bool, delay : Int}

# The gaze alone, for a record that ends before the next picture.
program glance(gaze : Int) : Trial -> Trial
    observe gaze <- Categorical(probs=[3.0, 1.0])
    return gaze

# The gaze and then the delay that it sets.
program look(gaze : Int, delay : Int) : Trial -> Trial
    observe gaze <- Categorical(probs=[3.0, 1.0])
    let delays = select(gaze == 1, [1.0, 0.0], [0.0, 1.0])
    observe delay <- Categorical(probs=delays)
    return gaze

define weigh_glance(gaze : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        glance(gaze)

define weigh_look(gaze : Int, delay : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        look(gaze, delay)

module Viewer : F.TimedModel
    export family Time : Type = Real
    export family Input : Type = Picture
    export family Record : Type = Viewing

    export define before(s : Real, t : Real) : Bool !{} =
        return s <= t

    export define probability(inputs : D.List[C.Event[Real, Picture]], viewing : Viewing) : Real !{} =
        if viewing.framed then
            let run <- weigh_look(viewing.gaze, viewing.delay)
            return exp(weight_value(run[1]))
        else
            let run <- weigh_glance(viewing.gaze)
            return exp(weight_value(run[1]))

module TimedViewer = F.Timed(Viewer)

define scene(occurred : Real, available : Real) : C.Event[Real, Picture] !{} =
    return {occurred = occurred, available = available, value = Scene}

define frame(occurred : Real, available : Real) : C.Event[Real, Picture] !{} =
    return {occurred = occurred, available = available, value = Frame}

define viewed(available : Real, viewing : Viewing) : D.Result[F.ClockProblem, Real] !{} =
    let first <- scene(0.0, available)
    TimedViewer.probability(0.0, D.Cons(first, D.Nil), viewing)

# Whether the record is admitted and has the given probability.
define has(available : Real, gaze : Int, framed : Bool, delay : Int, expected : Real) : Bool !{} =
    let outcome <- viewed(available, {gaze = gaze, framed = framed, delay = delay})
    case outcome
        D.Ok(p) =>
            return abs(p - expected) <= 1e-15
        D.Err(_) =>
            return false

define rejected(available : Real, gaze : Int) : Bool !{} =
    let outcome <- viewed(available, {gaze = gaze, framed = false, delay = 0})
    case outcome
        D.Ok(_) =>
            return false
        D.Err(problem) =>
            return problem == F.InvalidClock

define expected_report() : Bool !{} =
    let far <- viewed(0.0, {gaze = 0, framed = true, delay = 1})
    let near <- viewed(0.0, {gaze = 1, framed = true, delay = 0})
    case (far, near)
        (D.Ok(a), D.Ok(b)) =>
            return abs(a * 1.5 + b * 0.5 - 1.25) <= 1e-15
        _ =>
            return false

define before_the_frame() : Bool !{} =
    let far <- viewed(0.0, {gaze = 0, framed = false, delay = 0})
    let near <- viewed(0.0, {gaze = 1, framed = false, delay = 0})
    case (far, near)
        (D.Ok(a), D.Ok(b)) =>
            return abs(a + b - 1.0) <= 1e-15
        _ =>
            return false

test "prefix excludes a report until its availability" =
    expect available_reports(1.0) == 1 exactly
    expect available_reports(2.0) == 11 exactly

test "the same process interface restricts a continuous segment" =
    expect signal_integral(0.5) == 3/2 exactly
    expect signal_integral(3.0) == 6 exactly

test "repeated cuts retain the earlier history in both representations" =
    expect report_cuts()
    expect signal_cuts()

property "two cuts of the reports keep the reports of one cut at the earlier time" forall (s : Real in [0, 1, 3/2, 2, 3], t : Real in [0, 1, 3/2, 2, 3]) =
    expect reports_nest(s, t)

property "two cuts of the signal keep the signal of one cut at the earlier time" forall (s : Real in [0, 1/2, 1, 2, 3], t : Real in [0, 1/2, 1, 2, 3], duration : Real in [1/2, 2, 5]) =
    expect signals_nest(s, t, duration)

test "gaze changes the next frame and the expected elapsed time" [numbers=float64] =
    expect expected_report()
    expect has(0.0, 1, true, 0, 0.25)

test "the records that end before the next picture have total probability one" [numbers=float64] =
    expect before_the_frame()

test "a report cannot be available before its occurrence" [numbers=float64] =
    expect rejected(-1.0, 1)

test "a delay that does not match the gaze has probability zero" [numbers=float64] =
    expect has(0.0, 1, true, 1, 0.0)
    expect has(0.0, 0, true, 0, 0.0)
```

```qvr
module RealAdmission = F.Admitted(RealTime)

define clock_outcome(events : D.List[C.Event[Real, Picture]]) : Int !{} =
    let outcome <- RealAdmission.admitted[Picture](0.0, events)
    case outcome
        D.Err(F.InvalidClock) =>
            return -1
        D.Ok(_) =>
            return 0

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
