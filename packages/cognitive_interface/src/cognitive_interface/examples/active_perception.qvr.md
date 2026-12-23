---
title: "An example of active perception"
description: "Late reports and a continuous signal queried by availability, and a viewer whose gaze decides when the next picture appears."
---

A model may receive information some time after the event that it reports, and the timing of a task may depend on the model's own behavior. This example uses the interface in three ways: to read reports that arrive late, to integrate a continuous signal, and to model a viewer whose eye movements determine when the next picture is seen. Its numbers are chosen so that the expected values are simple rationals, which the tests compare exactly for the reports and the signal and to within $10^{-15}$ in double precision for the viewer's probabilities.

## Reports and signals

A report with value 10 describes time 0 but arrives at time 2, and a report with value 1 arrives at time 1. The sum of the available reports is thus 1 at time 1 and 11 at time 2. A signal with rate 3 that lasts for 2 units has integral $3/2$ at time $1/2$ and $6$ from time 2 on.

`Reports` and `Signals` provide the same restriction interface, [`HistoryCut`](../../cognitive_interface.qvr.md#composing-history-restrictions), on finite, nonnegative real times. The first is the instance `EventPrefix` for events, applied to real time and integer reports, and retains the reports available at the query time. The second takes the smaller of the query time and the signal's duration. Both restrictions thus compose by taking the earlier time, which is the equation that `HistoryCut` requires.

Because the times are real, Quivers tests that equation for both instances at generated times when it loads them. The test of repeated cuts checks it on one pair of times for each, in both orders of nesting, and two properties check it at every pair of five times, including equal times, which generated times rarely give. The observers then evaluate the restricted history by summing the reports or by multiplying the rate by the restricted duration.

Both instances use real time as their clock. A property checks with [`Order`](../../cognitive_interface.qvr.md#events-and-availability) that real time orders its times as a total preorder, at every triple of four times. Two tests show what `Order` counts for relations that are not clocks. A strict order of times fails reflexivity at every time, so it has one failure at three distinct times and two at three equal times, where totality fails as well. A cyclic order of three times, in which each time is before itself and the next, is reflexive and total, and it has one failure of transitivity around the cycle.

## A viewer whose gaze sets the delay of the next picture

A viewer sees a scene and looks at a near location with probability $1/4$ or a far one with probability $3/4$. The next picture becomes available after a delay that is uniform up to $1$ unit after a near gaze and up to $3$ after a far one, and the viewer reports how much time has passed. The task is thus part of the viewer's program: the program observes the gaze, and it observes the time between the availabilities of the scene and the next picture, which it reads from its inputs, under the law that the gaze sets. A record of the viewer is its gaze and whether the next picture was seen.

The probability of a record that includes the picture is the probability of the gaze times the density of the delay between the two inputs, and the expected report is

$$\tfrac14 \cdot \tfrac12 + \tfrac34 \cdot \tfrac32 = \tfrac54.$$

A test computes this expectation, and the total probability, from the viewer's density at the midpoints of cells of width $1/2$, which is exact since the density is constant on each cell. Another test checks that moving the next picture's availability changes the probability of a record. A record that ends before the second picture, as it does when the run is limited to one input, holds the gaze alone, and the two such records have total probability one.

The first block tests a scene whose availability precedes its occurrence, which is rejected with `InvalidClock`, though there the availability also precedes the origin of the run. The four tests of the second block thus separate the two conditions that `admitted` checks. A scene available at 0.5 and a frame available at 1.0, each after its occurrence, are admitted. A scene that occurs at 1.0 but is available at 0.5 is rejected, and only the occurrence condition fails. A scene available at 2.0 followed by a frame available at 1.0 is rejected, and only the condition against the previous input fails. A frame that occurs before the scene is available, and becomes available after it, is admitted, both by the clock and by the viewer.

## Combining steps

The viewer's program composes two steps, the gaze and then the delay that depends on it, which is the [sequential composition](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction.qvr.md#operations-on-a-step) of `interaction`. A frame that arrives later than the gaze allows, or a record that does not fit its inputs, has probability zero, which tests check. The viewer also gives probability zero to inputs of the wrong kind, and the last test of the first block checks this for two scenes, two frames, a frame followed by a scene, and a frame alone.

The first block below defines the two instances and the viewer, followed by twelve tests and three properties. The second defines the four tests of the clock conditions.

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

family Picture : Type deriving (Eq)
    constructor Scene : Picture
    constructor Frame : Picture

object Trial : FinSet 1

#! A record of the viewer: the gaze (0 far, 1 near) and whether the next
#! picture was seen.
record Viewing {gaze : Int, framed : Bool}

# The gaze alone, for a record that ends before the next picture.
program glance(gaze : Int) : Trial -> Trial
    observe gaze <- Categorical(probs=[0.75, 0.25])
    return gaze

# The gaze, and then the time that passes before the next picture is
# available: uniform up to one unit after a near gaze and up to three
# after a far one.
program look(gaze : Int, elapsed : Real) : Trial -> Trial
    observe gaze <- Categorical(probs=[0.75, 0.25])
    let longest = select(gaze == 1, 1.0, 3.0)
    observe elapsed <- Uniform(low=0.0, high=longest)
    return gaze

define weigh_glance(gaze : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        glance(gaze)

define weigh_look(gaze : Int, elapsed : Real) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        look(gaze, elapsed)

# The viewer reads the admitted inputs: a scene alone gives the law of the
# gaze, and a scene followed by a frame gives the joint density of the gaze
# and of the time between their availabilities. A record that does not fit
# its inputs has probability zero.
module Viewer : F.TimedModel
    export family Time : Type = Real
    export family Input : Type = Picture
    export family Record : Type = Viewing

    export define before(s : Real, t : Real) : Bool !{} =
        return s <= t

    export define probability(inputs : D.List[C.Event[Real, Picture]], viewing : Viewing) : Real !{} =
        case inputs
            D.Cons(seen, D.Nil) =>
                if seen.value == Scene && not viewing.framed then
                    let run <- weigh_glance(viewing.gaze)
                    return exp(weight_value(run[1]))
                else
                    return 0.0
            D.Cons(seen, D.Cons(next, D.Nil)) =>
                if seen.value == Scene && next.value == Frame && viewing.framed then
                    let run <- weigh_look(viewing.gaze, next.available - seen.available)
                    return exp(weight_value(run[1]))
                else
                    return 0.0
            _ =>
                return 0.0

module TimedViewer = F.Timed(Viewer)

define scene(occurred : Real, available : Real) : C.Event[Real, Picture] !{} =
    return {occurred = occurred, available = available, value = Scene}

define frame(occurred : Real, available : Real) : C.Event[Real, Picture] !{} =
    return {occurred = occurred, available = available, value = Frame}

define viewed(available : Real, viewing : Viewing) : D.Result[F.ClockProblem, Real] !{} =
    let first <- scene(0.0, available)
    TimedViewer.probability(0.0, D.Cons(first, D.Nil), viewing)

# The scene at its availability, then the frame, each with its occurrence
# and availability.
define framed(shown : Real, ready : Real, occurred : Real, available : Real, gaze : Int) : D.Result[F.ClockProblem, Real] !{} =
    let first <- scene(shown, ready)
    let second <- frame(occurred, available)
    TimedViewer.probability(0.0, D.Cons(first, D.Cons(second, D.Nil)), {gaze = gaze, framed = true})

# Whether the result is admitted and has the given probability.
define holds(outcome : D.Result[F.ClockProblem, Real], expected : Real) : Bool !{} =
    case outcome
        D.Ok(p) =>
            return abs(p - expected) <= 1e-15
        D.Err(_) =>
            return false

define has(available : Real, gaze : Int, expected : Real) : Bool !{} =
    let outcome <- viewed(available, {gaze = gaze, framed = false})
    holds(outcome, expected)

define frame_at(available : Real, gaze : Int, expected : Real) : Bool !{} =
    let outcome <- framed(0.0, 0.0, available, available, gaze)
    holds(outcome, expected)

define rejected(available : Real, gaze : Int) : Bool !{} =
    let outcome <- viewed(available, {gaze = gaze, framed = false})
    case outcome
        D.Ok(_) =>
            return false
        D.Err(problem) =>
            return problem == F.InvalidClock

# The density of the record at a frame available t after the scene, summed
# over the gaze.
define density(t : Real) : Real !{} =
    let outcome_far <- framed(0.0, 0.0, t, t, 0)
    let outcome_near <- framed(0.0, 0.0, t, t, 1)
    case (outcome_far, outcome_near)
        (D.Ok(a), D.Ok(b)) =>
            return a + b
        _ =>
            return 0.0

# The total probability and the expected elapsed time, by the midpoint rule
# on cells of width 1/2 over [0, 3]. The density is constant on each cell,
# so the rule is exact for both.
define moments() : Real[Fin 2] !{} =
    let mids = for j : Fin 6. 0.25 + 0.5 * real(j)
    let values <- traverse(mids, t -> density(t))
    return [0.5 * sum(values), 0.5 * sum(mids * values)]

# A frame that occurs before the scene is available and becomes available
# half a unit after it, after a near gaze.
define late_frame() : Bool !{} =
    let outcome <- framed(0.0, 1.0, 0.5, 1.5, 1)
    holds(outcome, 0.25)

# A record that says the frame was seen, given the scene alone.
define framed_without_frame() : Bool !{} =
    let outcome <- viewed(0.0, {gaze = 1, framed = true})
    holds(outcome, 0.0)

define before_the_frame() : Bool !{} =
    let far <- viewed(0.0, {gaze = 0, framed = false})
    let near <- viewed(0.0, {gaze = 1, framed = false})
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

module RealOrder = C.Order(RealTime)

# Times strictly before others: not reflexive, so not a clock for the cuts.
module StrictTime : C.Clock
    export family Time : Type = Real
    export define before(s : Real, t : Real) : Bool !{} =
        return s < t

module StrictOrder = C.Order(StrictTime)

# Three times on a cycle, each before itself and the next: reflexive and
# total, but not transitive, so not a clock for the cuts either.
module CyclicTime : C.Clock
    export family Time : Type = Int
    export define before(s : Int, t : Int) : Bool !{} =
        return (t - s + 3) % 3 <= 1

module CyclicOrder = C.Order(CyclicTime)

property "real time orders its times as a total preorder" forall (s : Real in [-1, 0, 1/2, 3], t : Real in [-1, 0, 1/2, 3], u : Real in [-1, 0, 1/2, 3]) =
    expect RealOrder.failures(s, t, u) == 0 exactly

test "a strict order of times fails reflexivity at every time" =
    expect StrictOrder.failures(0.0, 1.0, 2.0) == 1 exactly
    expect StrictOrder.failures(1.0, 1.0, 1.0) == 2 exactly

test "a cyclic order of three times fails transitivity around the cycle" =
    expect CyclicOrder.failures(0, 1, 2) == 1 exactly
    expect CyclicOrder.failures(0, 2, 1) == 0 exactly
    expect CyclicOrder.failures(1, 1, 1) == 0 exactly

property "two cuts of the reports keep the reports of one cut at the earlier time" forall (s : Real in [0, 1, 3/2, 2, 3], t : Real in [0, 1, 3/2, 2, 3]) =
    expect reports_nest(s, t)

property "two cuts of the signal keep the signal of one cut at the earlier time" forall (s : Real in [0, 1/2, 1, 2, 3], t : Real in [0, 1/2, 1, 2, 3], duration : Real in [1/2, 2, 5]) =
    expect signals_nest(s, t, duration)

test "gaze changes the next frame and the expected elapsed time" [numbers=float64] =
    expect moments() == [1.0, 1.25] within 1e-15
    expect has(0.0, 1, 0.25)
    expect has(0.0, 0, 0.75)

test "the availability of the frame changes the probability of the record" [numbers=float64] =
    expect frame_at(0.5, 1, 0.25)
    expect frame_at(0.5, 0, 0.25)
    expect frame_at(2.0, 1, 0.0)
    expect frame_at(2.0, 0, 0.25)

test "the records that end before the next picture have total probability one" [numbers=float64] =
    expect before_the_frame()

test "a report cannot be available before its occurrence" [numbers=float64] =
    expect rejected(-1.0, 1)

# The frame occurs before the scene is available and becomes available
# after it, so the clock admits it.
test "the viewer reads a frame that occurred before the scene was available" [numbers=float64] =
    expect late_frame()

# Two pictures of the given kinds, the first at 0 and the second half a unit
# later, read as a record that saw a frame after a near gaze.
define pictures(first_value : Picture, second_value : Picture) : Bool !{} =
    let first : C.Event[Real, Picture] = {occurred = 0.0, available = 0.0, value = first_value}
    let second : C.Event[Real, Picture] = {occurred = 0.5, available = 0.5, value = second_value}
    let outcome <- TimedViewer.probability(0.0, D.Cons(first, D.Cons(second, D.Nil)), {gaze = 1, framed = true})
    holds(outcome, 0.0)

# A frame alone, read as a record that saw no frame.
define frame_alone() : Bool !{} =
    let first <- frame(0.0, 0.0)
    let outcome <- TimedViewer.probability(0.0, D.Cons(first, D.Nil), {gaze = 1, framed = false})
    holds(outcome, 0.0)

test "a record that does not fit its inputs has probability zero" [numbers=float64] =
    expect has(0.0, 1, 0.25)
    expect framed_without_frame()

# The viewer reads a scene first and a frame second, and no other inputs.
test "inputs of the wrong kind give probability zero" [numbers=float64] =
    expect pictures(Scene, Scene)
    expect pictures(Frame, Frame)
    expect pictures(Frame, Scene)
    expect not pictures(Scene, Frame)
    expect frame_alone()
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

test "an input that occurred before the previous availability is admitted once available" =
    expect two_inputs(0.0, 1.0, 0.5, 1.5) == 0 exactly
```
