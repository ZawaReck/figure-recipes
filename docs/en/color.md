# Colour and colour-vision safety

[日本語](../ja/color.md)

About 1 in 12 men and 1 in 200 women have a colour-vision deficiency
(CVD), most often red–green (protan / deutan). Figures are also printed in
greyscale and projected on washed-out screens. Choose colours that survive
all three, and never let colour be the only way to tell things apart.

## Checking a palette

```bash
figrecipes check-colors                         # every palette (bundled + your style/palettes.csv)
figrecipes check-colors cat4                    # one palette
figrecipes check-colors "#E69F00,#56B4E9,#009E73"   # your own colours
figrecipes check-colors cat4 --preview cat4.png     # swatches as each vision type sees them
```

The report is in Japanese by default; add `--lang en` for English.
In R the same check is `fr_check_colors("cat4", lang = "en")` (the preview image is Python only).

For each palette the script:

1. **Simulates CVD**: protanopia, deuteranopia and tritanopia with the
   Machado, Oliveira & Fernandes (2009) matrices at severity 1.0, applied in
   linear RGB. The results are identical to R's `colorspace::protan()`,
   `deutan()` and `tritan()`.
2. **Measures every pair** with CIEDE2000 (ΔE₀₀), in normal vision and in
   each simulation. The implementation reproduces the Sharma, Wu & Dalal
   (2005) test values.
3. **Checks lightness (L\*)**. A sequential palette must step in lightness
   in its own order, or it cannot be read in greyscale. For qualitative and
   diverging palettes the result is only reported: a diverging palette pairs
   equal lightness on purpose.
4. **Checks contrast against the background** (WCAG 2.x, 1.4.11 asks for
   3:1 for graphical objects). Light fills fail this by nature; give them a
   dark outline.

| ΔE₀₀ (minimum over pairs) | Verdict | Meaning |
|---|---|---|
| < 6 | **FAIL** | Easily confused. Do not use. |
| 6 – 12 | **warn** | Distinguishable side by side as large areas, but not as small points, thin lines or legend keys far from the data. Add a second cue. |
| ≥ 12 | ok | |

The thresholds are pragmatic defaults (`--fail`, `--warn` to change them),
not a standard. Adobe Color's accessibility tool
(<https://color.adobe.com/create/color-accessibility>) uses its own,
unpublished rule. Use it as a second opinion: paste the hex codes, choose
the deficiency type, and look for flagged pairs.

![Palettes as seen with each vision type](../img/palettes_cvd.png)

## Palettes in this repository

`style/palettes.csv` is the single source for both Python and R. The table
is the output of `figrecipes check-colors` (minimum ΔE₀₀ over all pairs; `fr_check_colors()` in R gives the same numbers).

| palette | kind | n | normal | protan | deutan | tritan | result |
|---|---|---|---|---|---|---|---|
| `okabe_ito` | qualitative | 8 | 21.7 | 12.2 | 11.6 | 10.9 | warn |
| `cat4` | qualitative | 4 | 21.6 | 17.9 | 14.8 | 12.4 | pass |
| `cat4_light` | qualitative | 4 | 21.2 | 19.4 | 21.7 | 17.4 | pass |
| `okabe_ito4` | qualitative | 4 | 21.3 | 13.4 | 6.2 | 12.1 | warn |
| `fourtone_dark` | qualitative | 4 | 22.7 | 9.7 | 7.3 | 13.6 | warn |
| `fourtone_light` | qualitative | 4 | 18.8 | 7.2 | 5.9 | 9.1 | FAIL |
| `pastel4` | qualitative | 4 | 17.6 | 5.5 | 5.1 | 7.6 | FAIL |
| `contrast2` | qualitative | 2 | 37.3 | 9.7 | 25.8 | 60.4 | warn |
| `dark2_6` | qualitative | 6 | 19.3 | 6.0 | 3.3 | 5.8 | FAIL |
| `likert7` | diverging | 7 | 10.0 | 7.8 | 9.3 | 13.1 | warn |
| `likert5` | diverging | 5 | 19.6 | 15.9 | 18.9 | 23.6 | pass |
| `rank4` | diverging | 4 | 23.7 | 9.8 | 8.9 | 25.9 | warn |
| `seq3_green` | sequential | 3 | 26.9 | 24.3 | 24.9 | 26.9 | pass |

The failing palettes are kept **as counter-examples**. They look fine to
normal vision (ΔE₀₀ 17–19), which is exactly why they get used:

- `pastel4`: pink and cyan of the same lightness become the same grey-blue
  for protan and deutan viewers (ΔE₀₀ ≈ 5).
- `fourtone_light`: the light versions of a passing dark set. See the next
  section.
- `dark2_6` (ColorBrewer Dark2): orange and green collapse for deutan
  viewers (ΔE₀₀ 3.3).

Even Okabe–Ito, designed for CVD, has pairs in the warn range once the
grey is added (`okabe_ito4`: grey vs reddish purple for deutan, 6.2).
**Check the exact subset you use, in the order you use it.**

## Lessons

- **Lightening shrinks differences.** A palette that passes as dark colours
  can fail when blended with white for fills: `okabe_ito4` blended at 55 %
  fails (deutan ΔE₀₀ 4.6). Check the light set separately (`cat4_light` was
  chosen that way), or keep the fill as a secondary cue.
- **Vary lightness, not only hue.** Two colours of equal L\* are the same in
  greyscale and close for many CVD viewers. `cat4_light` keeps its green dark
  on purpose: a light green collides with light blue under deuteranopia.
- **Give colour a partner.** Position and direct labels first, then marker
  shape (open vs filled, circle vs triangle), line style, or hatching.
  The recipes do this: the profile lines (08) differ in style because their
  pale bands alone fail a check; the timeline (11) hatches one state; the
  interaction plot (04) uses open and filled markers.
- **Pre-blend instead of alpha.** `opaque_over_white(col, a)` /
  `fr_opaque(col, a)` turn a transparent fill into the opaque colour it
  would look like on white. Grid lines then do not show through, and
  overlaps do not create new colours.
- **Text on a fill**: `text_color_on(fill)` / `fr_text_on(fill)` choose black
  or white from the fill's luminance.
- **Encode meaning consistently.** A neutral or reference level in grey; a
  diverging scale for agree ↔ disagree or good ↔ bad (dark ends, light grey
  centre); a sequential scale for ordered intensity. Two figures that show
  the same factor use the same colours for it.
- **Avoid rainbow colour maps** (jet) for continuous values: they are not
  CVD-safe and create boundaries the data does not have.
