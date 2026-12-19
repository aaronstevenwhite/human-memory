# module human_memory.association

Imports: `std.data`

## `bind` (computation)

`define bind[n : Nat, m : Nat](store : Real[Fin n, Fin m], key : Real[Fin m], value : Real[Fin n], gain : Real) : Real[Fin n, Fin m] !{}`

## `bind_binary` (computation)

`define bind_binary[n : Nat](store : Real[Fin n, Fin n], bits : Real[Fin n]) : Real[Fin n, Fin n] !{}`

## `dot` (computation)

`define dot[n : Nat](left : Real[Fin n], right : Real[Fin n]) : Real !{}`

## `pool` (computation)

`define pool[T : Type, Q : Type, V : Type](zero : V, accumulate : V * Real * T -> V !{}, match : Q * T -> Real !{}, cue : Q, traces : D.List[T]) : V !{}`

## `read` (computation)

`define read[n : Nat, m : Nat](store : Real[Fin n, Fin m], cue : Real[Fin m]) : Real[Fin n] !{}`

## `update_site` (computation)

`define update_site[n : Nat](store : Real[Fin n, Fin n], bits : Real[Fin n], threshold : Real[Fin n], chosen : Bool[Fin n]) : Real[Fin n] !{}`

# module human_memory.choice

## `rating` (computation)

`define rating[k : Nat](score : Real, criteria : Real[Fin k]) : Int !{}`

## `threshold_probability` (computation)

`define threshold_probability(activation : Real, threshold : Real, scale : Real) : Real !{}`

# module human_memory.context

Imports: `human_memory.association`

## `contexts` (computation)

`define contexts[k : Nat, n : Nat](context : Real[Fin n], inputs : Real[Fin k, Fin n], beta : Real) : Real[Fin k, Fin n] !{}`

## `drift` (computation)

`define drift[n : Nat](context : Real[Fin n], input : Real[Fin n], beta : Real) : Real[Fin n] !{}`

## `unit` (computation)

`define unit[n : Nat](input : Real[Fin n]) : Real[Fin n] !{}`

# module human_memory.traces

Imports: `human_memory.association`

## `Echo` (family)

`family Echo[n : Nat] : Type = {intensity : Real, content : Real[Fin n]}`

## `base_level` (computation)

`define base_level[k : Nat](ages : Real[Fin k], decay : Real) : Real !{}`

## `echo` (computation)

`define echo[k : Nat, n : Nat](cue : Real[Fin n], traces : Real[Fin k, Fin n]) : Echo[n] !{}`

## `masked` (computation)

`define masked[n : Nat](event : Real[Fin n], keep : Bool[Fin n]) : Real[Fin n] !{}`

# module human_memory.motor

## `Trial` (record)

`record Trial {perturbation : Real, clamped : Bool}`

## `adapt` (computation)

`define adapt[k : Nat, n : Nat](states : Real[Fin n], retention : Real[Fin n], sensitivity : Real[Fin n], trials : Trial[Fin k]) : Real[Fin k, Fin n] !{}`

## `expression` (computation)

`define expression[n : Nat](states : Real[Fin n]) : Real !{}`

## `update` (computation)

`define update[n : Nat](states : Real[Fin n], retention : Real[Fin n], sensitivity : Real[Fin n], error : Real) : Real[Fin n] !{}`

# module human_memory.interference

Imports: `human_memory.association`

## `activation` (computation)

`define activation[n : Nat, m : Nat](bindings : Real[Fin n, Fin m], cue : Real[Fin m], output_retention : Real, uncued : Real[Fin n], background : Real) : Real[Fin n] !{}`

## `choice_probabilities` (computation)

`define choice_probabilities[n : Nat](strengths : Real[Fin n]) : Real[Fin n] !{}`

## `encode` (computation)

`define encode[n : Nat, m : Nat](bindings : Real[Fin n, Fin m], profile : Real[Fin n], similarity : Real[Fin m], primacy : Real, retention : Real) : Real[Fin n, Fin m] !{}`

## `gumbel_probabilities` (computation)

`define gumbel_probabilities[n : Nat](strengths : Real[Fin n], scale : Real) : Real[Fin n] !{}`
