# Choosing a chart from the data

[日本語](../ja/choosing-a-chart.md)

A figure answers one question about one kind of data. Decide three things,
in this order, and the chart mostly follows:

1. **What kind of measure is it?** (continuous, skewed, bounded ordinal,
   ranking, count, proportion, signed difference, category, interval)
2. **How is it grouped?** (no grouping, one factor, two factors, a numeric
   predictor, a position or time axis)
3. **Who contributes to which group?** (the same people in every condition =
   *within*; different people = *between*)

`tools/suggest_chart.py` applies the rules below to a CSV and prints the
recipe with its reasons:

```bash
python tools/suggest_chart.py data/within_subject.csv --y score --x condition --lang en
python tools/suggest_chart.py my.csv --y rt --x cond --id subj --lang en
```

It is a first guess. Read its reasons, and override it when the question
you are answering calls for something else.

## Decision flow

```mermaid
flowchart TD
    A[What is the measure?] --> B{start + end columns?}
    B -- yes --> R11[11 timeline]
    B -- no --> C{type of y}
    C -- category --> R16[16 composition]
    C -- "permutation of 1..k per person" --> R10[10 ranking]
    C -- "integer on a 1..k scale" --> R05[05 Likert]
    C -- "0/1" --> R06[06 proportion bars]
    C -- "small integer counts" --> R14[14 count dots]
    C -- "signed, around 0" --> R12[12 signed dot]
    C -- continuous --> D{grouping}
    D -- none --> R15[15 histogram]
    D -- numeric x, many rows per person --> R08[08 profile + band]
    D -- numeric x, one row per person --> R09[09 scatter + fit]
    D -- two factors --> R04[04 interaction / 03 bars]
    D -- one factor --> E{same people in every level?}
    E -- "yes, 2 levels" --> R07[07 slopegraph]
    E -- "yes, 3+ levels" --> R01[01 box + lines]
    E -- no --> R02[02 violin, log axis if skewed]
    G[several measures, no y] --> R13[13 correlation heat map]
```

## The rules, with reasons

| Measure | Design | Recipe | Why |
|---|---|---|---|
| Continuous | one within factor, 3+ levels | **01** box + points + lines | Boxes show the distribution, lines show each person's change, which is what a within test is about. |
| Continuous | one within factor, 2 levels | **07** slopegraph | With two levels the per-person change *is* the result; boxes hide it. |
| Continuous, positive, right-skewed | between groups | **02** violin, log axis | Use the axis transform that matches the analysis (log for durations / response times). No lines: different people. Write *n* under each group. |
| Continuous | two factors | **04** interaction plot; **03** grouped bars if 0 is meaningful | Non-parallel lines are the interaction. Bars imply "amount from zero", so use them only when zero is a meaningful bound. |
| Continuous | numeric x, many samples per person | **08** line + band | Interpolate each person onto a common grid, then average: raw samples would weight people by sampling rate. |
| Continuous | numeric x, one row per person | **09** scatter + fit | Fit only over the data range; *r* and *n* in the legend. |
| Continuous | no grouping | **15** histogram | Step outlines overlap without hiding each other. |
| Several measures | wide table | **13** correlation heat map | Fixed −1..1 diverging scale, lower triangle only. |
| Integer on a short bounded scale (Likert) | any | **05** stacked / diverging bars | Ordinal: means and boxes hide the shape of the answers. Keep every scale point as a level. |
| Ranking (1..k per person) | options | **10** rank distribution | A mean rank hides polarised preferences. |
| Binary (0/1 per trial) | conditions | **06** proportion bars | Aggregate per participant first (the participant is the unit). Near the ceiling a CI is invisible: show SD and say so. |
| Small integer counts | conditions | **14** dot strips | Many ties: spread them sideways in a fixed pattern, never vertically. |
| Signed difference (0 = none) | conditions | **12** point ± SD, line at 0 | A bar from 0 reads as an amount; a point with an interval does not. |
| Category per answer | conditions | **16** 100 % stacked bars | "Other" last and grey. |
| Intervals (start, end) | per person | **11** timeline | The common state in grey, rarer ones in colour and hatching. |
| Any, few participants (≤ 12) | within | **17** small multiples (R) | One panel per person shows patterns that averages hide. |

## Error bars: say which one

| Interval | Use when | Note |
|---|---|---|
| 95 % within-participant CI (Cousineau–Morey) | within designs, comparing conditions | Removes between-person variance, as the within test does. Valid only when everyone has every cell. `fs.within_ci()` / `fr_within_ci()`. |
| 95 % CI of the mean | between designs, profiles | |
| SD | describing spread; proportions near a bound | Not an inference interval. |
| SE | rarely | Easy to misread as a CI. Avoid unless the field expects it. |

Always state the interval in the caption.

## Things that should change the choice

- **The question.** If the paper asks "does the effect of A depend on B",
  draw the interaction plot even if a box plot was suggested.
- **The number of figures.** Many box plots of the same shape tire the
  reader. Summarise to means and CIs for the main text and move the full
  distributions to an appendix.
- **Statistical model.** Draw on the scale you analysed (log, logit,
  proportion), and draw significance marks only for the comparisons you
  tested, after correction.
