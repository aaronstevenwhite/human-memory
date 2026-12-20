---
title: "Interfaces between cognitive models"
description: "Events with occurrence and availability times, and processes that connect parsing, memory and vision models using only available information."
---

Models of parsing, memory, and vision represent different things, but each receives information over time and produces something that others can use. This module states what such models must share to be connected: a clock, and a distinction between what has happened and what is known.

## Events and availability

An `Event` records when something occurred, when it became available to the model, and what it was. The two times differ, for instance, when a memory of an earlier event is retrieved. A `Clock` is a function that states whether one time is at or before another, and any ordered set of times can be used.

`prefix` returns the events that are available at time $t$,

$$h|_t = \{ e \in h : \mathrm{available}(e) \leq t \},$$

in their original order. For instance, a report that describes time 0 and arrives at time 2 first enters the history available to the model at time 2. Both of the report's timestamps are preserved.

## Processes

A `Process` consists of a function that restricts a history to a time and a function that evaluates the result. `query` applies these functions in sequence,

$$\mathrm{query}(t, h) = F(t,\, h|_t).$$

When two histories have the same restriction at $t$, a process gives the same output at $t$ for each. Applying this result to a model requires its restriction to remove information that becomes available after $t$. `Process` accepts the restriction provided by the caller, so the history can be a list of events, a sampled signal, or a continuous signal.

```qvr
import std.data as D

export family Clock[T : Type] : Type = T * T -> Bool !{}

export family Event[T : Type, A : Type] : Type = { occurred : T, available : T, value : A }

export family Process[T : Type, H : Type, L : Type] : Type = { restrict : T * H -> H !{}, evaluate : T * H -> L !{} }

export define query[T : Type, H : Type, L : Type](process : Process[T, H, L], through : T, history : H) : L !{} =
    let inputs <- process.restrict(through, history)
    process.evaluate(through, inputs)

export define prefix[T : Type, A : Type](clock : Clock[T], through : T, history : D.List[Event[T, A]]) : D.List[Event[T, A]] !{} =
    D.filter[Event[T, A]](ready, history)
where
    define ready(event : Event[T, A]) : Bool !{} =
        clock(event.available, through)
```

## Composing history restrictions

The `HistoryCut` signature names the time and history types and the operations `earlier` and `restrict`. `earlier` selects the earlier of two times in the provider's clock. The signature requires two restrictions to give the same history as one restriction to the earlier time,

$$\mathrm{restrict}(s, \mathrm{restrict}(t, h)) = \mathrm{restrict}(\mathrm{earlier}(s, t), h).$$

For a list filtered by availability on a totally ordered clock, a report survives both cuts exactly when it is available at the earlier time. This gives the same surviving events in the same order. A provider for another representation states its valid clock domain and interprets the equation on that domain.

When Quivers loads a provider with enumerable finite carriers, it checks the equation exhaustively. It records the equation as assumed for histories over real time. The provider determines which fields are available at a time, and agreement between readouts at different times depends on the evaluator.

`Observe` takes a `HistoryCut` provider. The resulting module's `at` operation builds a `Process` from that provider's restriction and the evaluator passed by the caller, then runs `query`.

```qvr
export signature HistoryCut
    family Time : Type
    family History : Type
    define earlier(s : Time, t : Time) : Time !{}
    define restrict(through : Time, history : History) : History !{}
    equations
        nested : restrict(s, restrict(t, h)) = restrict(earlier(s, t), h)

export module Observe(H : HistoryCut)
    export define at[L : Type](evaluate : H.Time * H.History -> L !{}, through : H.Time, history : H.History) : L !{} =
        let process : Process[H.Time, H.History, L] = {restrict = H.restrict, evaluate = evaluate}
        query[H.Time, H.History, L](process, through, history)
```

The [example of use](cognitive_interface/examples/active_perception.qvr.md) applies these definitions to a list of reports and to a continuous signal. [`cognitive_interface.finite`](cognitive_interface/finite.qvr.md) connects a model to an experiment.
