---
title: "Interfaces between cognitive models"
description: "Events with occurrence and availability times, and processes that connect parsing, memory and vision models using only available information."
---

Two cognitive models must share some conventions before the output of one can be the input of the other. Models of parsing, memory and vision represent different things, but each receives information over time and produces something that others can use. This module states the two things that such models must agree on: a clock, and a distinction between when something happened and when it became known.

## Events and availability

An `Event` records when something occurred, when it became available to the model, and what it was. The two times differ, for instance, when a memory of an earlier event is retrieved. A `Clock` is a function that states whether one time is at or before another, so any ordered set of times can be used.

`prefix` returns the events of a history $h$ that are available at time $t$,

$$h|_t = \{ e \in h : \mathrm{available}(e) \leq t \},$$

in their original order. For instance, a report that describes time 0 and arrives at time 2 first enters the history available to the model at time 2, and both of its times are preserved. `prefix` consults only the availability time, and it applies whatever relation the caller passes as the clock without checking that the relation is an order.

## Processes

A `Process` consists of a function that restricts a history to a time and a function that evaluates the result. `query` applies these functions in sequence,

$$\mathrm{query}(t, h) = F(t,\, h|_t).$$

When two histories have the same restriction at $t$, a process thus gives the same output at $t$ for each, by the definition of `query`. This is a statement about the restriction that the caller supplies: it bears on a model only if that restriction removes the information that becomes available after $t$. Since `Process` accepts any restriction, the history can be a list of events, a sampled signal or a continuous signal.

The following block defines the three types and the two operations. All five are pure, and none can fail.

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

The `HistoryCut` signature names the time and history types of a provider and the operations `earlier` and `restrict`. `earlier` selects the earlier of two times in the provider's clock. The signature requires two restrictions to give the same history as one restriction to the earlier time,

$$\mathrm{restrict}(s, \mathrm{restrict}(t, h)) = \mathrm{restrict}(\mathrm{earlier}(s, t), h).$$

For a list filtered by availability on a totally ordered clock, a report survives both cuts exactly when it is available at the earlier time, and so the two sides retain the same events in the same order. A provider for another representation states the domain of times on which its clock is valid and interprets the equation on that domain.

When Quivers loads a provider whose carriers are finite and enumerable, it checks the equation exhaustively. For histories over real time it records the equation as assumed, and so the equation is then an obligation of the provider that no check discharges. The provider determines which fields are available at a time, and whether readouts at different times agree depends on the evaluator.

`Observe` takes a `HistoryCut` provider. The `at` operation of the resulting module builds a `Process` from that provider's restriction and the evaluator that the caller passes, and then runs `query`. The next block declares the signature and the module.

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

The [example of active perception](cognitive_interface/examples/active_perception.qvr.md) applies these definitions to a list of reports and to a continuous signal, and its tests check the equation on particular cuts of each. [`cognitive_interface.finite`](cognitive_interface/finite.qvr.md) connects a model to an experiment.
