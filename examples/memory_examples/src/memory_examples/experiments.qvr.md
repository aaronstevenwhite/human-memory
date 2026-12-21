---
title: "Recognition and motor adaptation"
description: "Two repeated recognition tests that share one incomplete trace, and error-clamp trials that stop once spontaneous recovery appears."
---

The probability of a whole record is not a product of response probabilities when the responses share a memory state or when the experiment stops on a response. This module places models from `memory_mechanisms` in two experiments and computes the probabilities of their records with `interaction`. In the first, two responses depend on the same incomplete memory. In the second, the experiment ends when the participant's behavior meets a condition.

Both experiments use values chosen so that every probability is an exact rational number. They illustrate how the components compose, and they are not fits to data.

## Two tests of one event

An event with features $(1, 1)$ is studied once, and each feature is stored with probability $1/2$, independently. The same event is then tested twice, and the response is "old" if the intensity of its [echo](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms/traces.qvr.md#the-echo-in-minerva-2), in the sense of MINERVA 2 (Hintzman, 1984), is at least $1/2$.

If both features are stored, the intensity is 1. If one is stored, the similarity of the probe to the trace is $1/2$ and the intensity is $(1/2)^3 = 1/8$, and if neither is stored, the intensity is 0. The response is thus "old" on both tests with probability $1/4$, which is the probability that both features are stored, and the two responses never differ. Treating the tests as independent would instead give $1/16$.

The model's state is the matrix of its traces, with one row for the one studied event. Before the study trial the row is zero, and a row of zeros adds nothing to an echo, so the state needs no separate mark for an event not yet stored. The response is a [rating](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms/choice.qvr.md) against the single criterion $1/2$.

## Ending an experiment on a response

In the second experiment, the two processes of the [motor model](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms/motor.qvr.md) start in states $-1$ and $1$, with retention $1/2$ and $3/4$. The experiment consists of error-clamp trials, on which the error is zero whatever the response, and it ends once the compensation reaches $1/4$. The learning rates in the code, $1/2$ and $1/8$, multiply that zero error and so do not affect the record.

The compensation is $0$ on the first trial and $-1/2 + 3/4 = 1/4$ on the second, where the experiment ends. This is the pattern that Smith et al. (2006) term spontaneous recovery, in which compensation returns without any error because the fast process decays first. The example stipulates the two starting states, which have the signs that adaptation followed by a brief reversal would leave; it does not derive them from a training schedule.

With a horizon of two inputs the single path is `Finished` with probability one. If no inputs are allowed, the path is returned as `Truncated`, with no records and with probability one.

The following block defines both models, their tasks and the three checked examples.

```qvr
import std.data as D
import memory_mechanisms.choice as C
import memory_mechanisms.motor as Motor
import memory_mechanisms.traces as Trace
import interaction as R
import interaction.runs as Runs

# The models here decline no input.
family NoProblem : Type deriving (Eq)
    constructor Impossible : NoProblem

family RecognitionInput : Type
    constructor Study : RecognitionInput
    constructor Probe : RecognitionInput

define recognition_step(traces : Real[Fin 1, Fin 2], input : RecognitionInput) : D.Result[R.Problem[NoProblem], D.List[R.Branch[Real[Fin 1, Fin 2], D.Option[Int]]]] !{} =
    case input
        Study =>
            let both <- Trace.masked[2]([1.0, 1.0], [true, true])
            let left <- Trace.masked[2]([1.0, 1.0], [true, false])
            let right <- Trace.masked[2]([1.0, 1.0], [false, true])
            let neither <- Trace.masked[2]([1.0, 1.0], [false, false])
            let missing : D.Option[Int] = D.None
            let all_kept : R.Branch[Real[Fin 1, Fin 2], D.Option[Int]] = {weight = 1.0, state = [both], action = missing}
            let left_kept : R.Branch[Real[Fin 1, Fin 2], D.Option[Int]] = {weight = 1.0, state = [left], action = missing}
            let right_kept : R.Branch[Real[Fin 1, Fin 2], D.Option[Int]] = {weight = 1.0, state = [right], action = missing}
            let none_kept : R.Branch[Real[Fin 1, Fin 2], D.Option[Int]] = {weight = 1.0, state = [neither], action = missing}
            return D.Ok(D.Cons(all_kept, D.Cons(left_kept, D.Cons(right_kept, D.Cons(none_kept, D.Nil)))))
        Probe =>
            let echo <- Trace.echo[1, 2]([1.0, 1.0], traces)
            let report <- C.rating[1](echo.intensity, [0.5])
            return D.Ok(D.Cons({weight = 1.0, state = traces, action = D.Some(report)}, D.Nil))

define recognition_offer(trial : Int) : D.Option[RecognitionInput] !{} =
    if trial == 0 then
        return D.Some(Study)
    else
        if trial < 3 then
            return D.Some(Probe)
        else
            return D.None

define recognition_advance(trial : Int, input : RecognitionInput, action : D.Option[Int]) : Int * D.Option[Int] !{} =
    return (trial + 1, action)

define two_old(path : Runs.Path[Real[Fin 1, Fin 2], Int]) : Bool !{} =
    case path.records
        D.Cons(a, D.Cons(b, D.Nil)) =>
            return a == 1 && b == 1 && path.status == Runs.Finished
        _ =>
            return false

define mixed(path : Runs.Path[Real[Fin 1, Fin 2], Int]) : Bool !{} =
    case path.records
        D.Cons(a, D.Cons(b, D.Nil)) =>
            return a != b && path.status == Runs.Finished
        _ =>
            return false

define recognition(want_mixed : Bool) : Real !{} =
    let task : Runs.Protocol[Int, RecognitionInput, D.Option[Int], Int] = {offer = recognition_offer, advance = recognition_advance}
    let result <- Runs.run[Real[Fin 1, Fin 2], Int, RecognitionInput, D.Option[Int], Int, NoProblem](3, recognition_step, task, [[0.0, 0.0]], 0)
    case result
        D.Err(_) =>
            return -1.0
        D.Ok(paths) =>
            if want_mixed then
                Runs.probability[Real[Fin 1, Fin 2], Int](mixed, paths)
            else
                Runs.probability[Real[Fin 1, Fin 2], Int](two_old, paths)

example "joint recognition with a persistent encoding mask" =
    expect recognition(false) == 1/4 exactly
    expect recognition(true) == 0/1 exactly

family Reach : Type
    constructor Field : Real -> Reach
    constructor Clamp : Reach

define teaching_error(input : Reach, output : Real) : Real !{} =
    case input
        Field(force) =>
            return force - output
        Clamp =>
            return 0.0

define motor_step(state : Real[Fin 2], input : Reach) : D.Result[R.Problem[NoProblem], D.List[R.Branch[Real[Fin 2], Real]]] !{} =
    let output <- Motor.expression[2](state)
    let error <- teaching_error(input, output)
    let next_state <- Motor.update[2](state, [0.5, 0.75], [0.5, 0.125], error)
    return D.Ok(D.Cons({weight = 1.0, state = next_state, action = output}, D.Nil))

define clamp_offer(active : Bool) : D.Option[Reach] !{} =
    if active then
        return D.Some(Clamp)
    else
        return D.None

define clamp_advance(active : Bool, input : Reach, action : Real) : Bool * D.Option[Real] !{} =
    return (active && action < 0.25, D.Some(action))

define clamp(horizon : Int) : D.Result[R.Problem[NoProblem], D.List[Runs.Path[Real[Fin 2], Real]]] !{} =
    let task : Runs.Protocol[Bool, Reach, Real, Real] = {offer = clamp_offer, advance = clamp_advance}
    Runs.run[Real[Fin 2], Bool, Reach, Real, Real, NoProblem](horizon, motor_step, task, [-1.0, 1.0], true)

define rebound(horizon : Int, expected : Runs.End) : Real !{} =
    let result <- clamp(horizon)
    case result
        D.Ok(D.Cons(path, D.Nil)) =>
            case path.records
                D.Cons(first, D.Cons(second, D.Nil)) =>
                    if first == 0.0 && second == 0.25 && path.status == expected then
                        return path.weight
                    else
                        return -1.0
                _ =>
                    return -1.0
        _ =>
            return -1.0

example "a response-contingent clamp ends after the rebound is recorded" =
    expect rebound(2, Runs.Finished) == 1/1 exactly

define zero_horizon() : Real !{} =
    let trial <- clamp(0)
    case trial
        D.Ok(D.Cons(path, D.Nil)) =>
            let observed <- D.length[Real](path.records)
            if observed == 0 && path.status == Runs.Truncated then
                return path.weight
            else
                return -1.0
        _ =>
            return -1.0

example "a zero-input budget retains unresolved trial mass" =
    expect zero_horizon() == 1/1 exactly
```

## References

- Hintzman, D. L. (1984). MINERVA 2: A simulation model of human memory. *Behavior Research Methods, Instruments, & Computers*, 16(2), 96–101. [doi:10.3758/BF03202365](https://doi.org/10.3758/BF03202365)
- Smith, M. A., Ghazizadeh, A., & Shadmehr, R. (2006). Interacting adaptive processes with different timescales underlie short-term motor learning. *PLoS Biology*, 4(6), e179. [doi:10.1371/journal.pbio.0040179](https://doi.org/10.1371/journal.pbio.0040179)
