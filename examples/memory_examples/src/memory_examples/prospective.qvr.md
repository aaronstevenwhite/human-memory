---
title: "Remembering to act"
description: "Encode a multinomial processing tree for event-based prospective memory and derive the twelve response probabilities across four trial types."
---

In studies of event-based prospective memory, a person performs an ongoing task and must respond differently when a target occurs. [Blondelle et al. (2024)](https://doi.org/10.5334/joc.367) analyze such an experiment with a multinomial processing tree. The ongoing task is to judge whether two colors match, and each trial does or does not contain a target.

Let $P$ be the probability that the person is prepared to respond to a target, $M_1$ and $M_2$ the probabilities of recognizing targets and nontargets as such, and $g$ the probability of guessing that a target is present. The probability of the prospective response is then

$$q = \begin{cases} P\,[M_1 + (1 - M_1)\, g] & \text{target}\\ P\,(1 - M_2)\, g & \text{nontarget.} \end{cases}$$

Let $C_1$ and $C_2$ be the probabilities of detecting that colors match and that they do not, and $c$ the probability of guessing that they match. If the prospective response is not made, the person responds that the colors match with probability

$$b = \begin{cases} C_1 + (1 - C_1)\, c & \text{match}\\ (1 - C_2)\, c & \text{nonmatch.} \end{cases}$$

The three responses thus have probabilities $q$, $(1 - q)\, b$ and $(1 - q)(1 - b)$, which [`replace`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/src/interaction.qvr.md#operations-on-a-step) computes from $q$ and the weights $b$ and $1 - b$.

The test gives all twelve probabilities for the four kinds of trial, with $P = 1/2$, $M_1 = M_2 = 3/4$, $g = 0.08$, $C_1 = 0.8$, $C_2 = 0.6$ and $c = 1/2$. For a target trial, for instance, $q = \tfrac12(\tfrac34 + \tfrac14 \cdot 0.08) = 77/200$. The test checks the response law of the tree at this one parameter vector; it does not estimate the parameters or reproduce the fit that the study reports.

```qvr
import std.data as D
import interaction as R

family Answer : Type deriving (Eq)
    constructor Intention : Answer
    constructor ColorMatch : Answer
    constructor ColorNonmatch : Answer

# The task declines no trial.
family NoProblem : Type deriving (Eq)
    constructor Impossible : NoProblem

family Parameters : Type = {preparation : Real, target_detection : Real, nontarget_detection : Real, target_guess : Real, match_detection : Real, nonmatch_detection : Real, match_guess : Real}

define responses(params : Parameters, target : Bool, color_matches : Bool) : D.Result[R.Problem[NoProblem], D.List[R.Branch[Int, Answer]]] !{} =
    let judged_target = select(target, params.target_detection, 0.0)
    let uncertain = 1.0 - select(target, params.target_detection, params.nontarget_detection)
    let intention = params.preparation * (judged_target + uncertain * params.target_guess)
    let detected = select(color_matches, params.match_detection, params.nonmatch_detection)
    let match_report = select(color_matches, detected, 0.0) + (1.0 - detected) * params.match_guess
    let matching : R.Branch[Int, Answer] = {weight = match_report, state = 0, action = ColorMatch}
    let nonmatching : R.Branch[Int, Answer] = {weight = 1.0 - match_report, state = 0, action = ColorNonmatch}
    R.replace[Int, Answer, NoProblem](intention, 0, Intention, D.Cons(matching, D.Cons(nonmatching, D.Nil)))

define fixture(target : Bool, matches : Bool, response : Answer) : Real !{} =
    let params : Parameters = {preparation = 0.5, target_detection = 0.75, nontarget_detection = 0.75, target_guess = 0.08, match_detection = 0.8, nonmatch_detection = 0.6, match_guess = 0.5}
    let possible <- responses(params, target, matches)
    case possible
        D.Ok(law) =>
            R.mass[Int, Answer](matches_response, law)
        D.Err(_) =>
            return -1.0
where
    define matches_response(state : Int, answer : Answer) : Bool !{} =
        return answer == response

test "the four prospective-memory trial cells preserve the complete response law" =
    expect fixture(true, true, Intention) == 77/200 exactly
    expect fixture(true, true, ColorMatch) == 1107/2000 exactly
    expect fixture(true, true, ColorNonmatch) == 123/2000 exactly
    expect fixture(true, false, Intention) == 77/200 exactly
    expect fixture(true, false, ColorMatch) == 123/1000 exactly
    expect fixture(true, false, ColorNonmatch) == 123/250 exactly
    expect fixture(false, true, Intention) == 1/100 exactly
    expect fixture(false, true, ColorMatch) == 891/1000 exactly
    expect fixture(false, true, ColorNonmatch) == 99/1000 exactly
    expect fixture(false, false, Intention) == 1/100 exactly
    expect fixture(false, false, ColorMatch) == 99/500 exactly
    expect fixture(false, false, ColorNonmatch) == 99/125 exactly
```

## References

- Blondelle, G., Quaglino, V., Gounden, Y., Dethoor, A., Duclos, H., & Hainselin, M. (2024). I won’t forget to do it if it’s important: A multinomial processing tree analysis of social importance and monetary reward on event-based prospective memory. *Journal of Cognition*, 7(1), 43. [doi:10.5334/joc.367](https://doi.org/10.5334/joc.367)
