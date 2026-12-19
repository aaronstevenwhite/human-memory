---
title: "Interfaces between cognitive models"
description: "Events with occurrence and availability times, and processes that connect parsing, memory and vision models using only available information."
---

Models of parsing, memory, and vision represent different things, but each receives information over time and produces something that others can use. This module states what such models must share to be connected: a clock, and a distinction between what has happened and what is known.

## Events and availability

An `Event` records when something occurred, when it became available to the model, and what it was. The two times differ, for instance, when a memory of an earlier event is retrieved. A `Clock` is a function that states whether one time is at or before another, and any ordered set of times can be used.

`prefix` returns the events that are available at time $t$,

$$h|_t = \{ e \in h : \mathrm{available}(e) \leq t \},$$

in their original order. An event that has occurred but is not yet available is left out. The history is a list because events may carry values of any type and their number is not fixed, and `prefix` filters it by availability, never by the time of occurrence.

## Processes

A `Process` consists of a function that restricts a history to a time and a function that evaluates the result. `query` applies one after the other,

$$\mathrm{query}(t, h) = F(t,\, h|_t).$$

The output at $t$ thus cannot depend on later information, provided that the restriction removes it. The history need not be a list of events. It can be a sampled or continuous signal, as long as it can be cut off at a time.

Two properties are left to the definition of each process, since the types cannot express them. Restricting to $t$ and then to $s \leq t$ should be the same as restricting to $s$, and an output that covers the time up to $t$ should agree with earlier outputs about the time that both cover.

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

The [example of use](cognitive_interface/examples/active_perception.qvr.md) applies these definitions to a list of reports and to a continuous signal. [`cognitive_interface.finite`](cognitive_interface/finite.qvr.md) connects a model to an experiment.
