---
name: paper-figure
description: "Generate publication-quality figures and tables from experiment results. Use when user says \"画图\", \"作图\", \"generate figures\", \"paper figures\", or needs plots for a paper."
argument-hint: "[figure-plan-or-data-path] [--illustration <mode>]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob, Skill, mcp__antigravity__antigravity, mcp__antigravity__antigravity-reply, mcp__grok__grok, mcp__grok__grok-reply, mcp__claude-review__review, mcp__claude-review__review_reply, mcp__claude-review__review_start, mcp__claude-review__review_reply_start, mcp__claude-review__review_status
---

# Paper Figure: Publication-Quality Plots from Experiment Data

> **Paper reviewer profile:** resolve each Codex reviewer slot with `--profile paper`; use the selected model and effort on the first call, including deep audits.
> **Before each reviewer slot**, follow [Selectable Reviewers](../shared-references/reviewer-backends.md):
> resolve invocation → `.aris/reviewer.json` → Claude Code default (Codex CLI)
> with `reviewer_route.py` through the canonical helper resolver, preserving this
> slot's tier, fresh contexts, source/image inputs and deterministic gates.
> Codex examples/pins below apply only to `backend=codex`; other routes use their
> own first-call/reply contract. Save the route and actual returned identity;
> unavailable selections are `REVIEW_UNAVAILABLE`. Classify acceptance from actual
> families/completion/scope. Forward invocation reviewer/model/effort overrides
> to reviewer-bearing children. Generation workers are unchanged.
> For a project with `CODEX-PARALLEL-REVIEW.md`, use its launcher for direct
> `codex exec` reviews with `--profile paper` (personal default `gpt-6-sol` +
> `xhigh`). Preserve the selected pair. On model, login or quota failure,
> save the partial work, report the failure and pause. Do not substitute a
> different reviewer, reduce effort or mark the review complete.


Generate all figures and tables for a paper based on: **$ARGUMENTS**

## Scope: What This Skill Can and Cannot Do

| Category | Can auto-generate? | Examples |
|----------|-------------------|----------|
| **Data-driven plots** | ✅ Yes | Line plots (training curves), bar charts (method comparison), scatter plots, heatmaps, box/violin plots |
| **Comparison tables** | ✅ Yes | LaTeX tables comparing prior bounds, method features, ablation results |
| **Multi-panel figures** | ✅ Yes | Subfigure grids combining multiple plots (e.g., 3×3 dataset × method) |
| **Architecture/pipeline diagrams** | Use the selected illustration mode | `/figure-spec` handles deterministic JSON→SVG or offline HTML/CSS+SVG→PDF. Preserve manual artwork and placeholders |
| **Experimental image grids** | ⚠️ Source-bound | Samples, reconstructions, ground truth, and comparisons come from actual model/data outputs. Render them through the project's reproducible figure workflow if one exists; never synthesize evidence with an image generator |
| **Photographs / screenshots** | ⚠️ Source-bound | Preserve actual captures and their provenance; layout and annotation may be automated |
| **3D experimental renders** | ⚠️ Project workflow | If `3D-EXPERIMENT-FIGURES.md` exists, use its Blender/native-renderer route only when useful and when actual source assets exist; preserve camera, scene, and script provenance |

### Illustration selection

Resolve `ILLUSTRATION` for concept, architecture and workflow figures **once**, in this order.

1. An explicit `--illustration <mode>` wins for this invocation. Accept the existing `— illustration: <mode>` syntax too. Keep `mermaid` and `false` (manual only) as invocation-only options.
2. Otherwise read the **top-level** `illustration` string in the project root's `.aris/paper-illustration.json`. Accept `html`, `figurespec`, `gemini` or `codex-image2`. For example, `{"illustration":"html"}` selects offline HTML. Ignore and preserve other fields. Never rewrite the file for an override.
3. If the file or `illustration` field is absent, use the native FigureSpec default (`figurespec`). For malformed JSON, a non-object configuration or an invalid selection, report the error and pause the affected illustration. Never switch renderers silently.

Mode selection grants no additional permission to upload material, call a service or incur charges. If the chosen renderer needs unavailable credentials, a model or quota, retain the source, report the issue and pause the affected work.

Preserve existing artwork and any explicit manual placeholder. For a mixed figure, compose verified panels and schematic elements in a reproducible layout. Only the conceptual part may use generative illustration, subject to venue rules. Never generate or retouch evidence pixels or invent facts. Source every label, equation, value and arrow direction from the paper, code or experiment artifacts.

## Constants

- **STYLE = `publication`** — Visual style preset. Options: `publication` (default, clean for print), `poster` (larger fonts), `slide` (bold colors)
- **DPI = 300** — Output resolution
- **FORMAT = `pdf`** — Output format. Options: `pdf` (vector, best for LaTeX), `png` (raster fallback)
- **COLOR_PALETTE = `okabe-ito`** — Colorblind-safe low-saturation default (`#0072B2`, `#D55E00`, `#009E73`, `#CC79A7`, `#E69F00`, `#56B4E9`, `#000000`). Alternatives: NPG-inspired tones, `Set2`, or explicit optional packages in [`references/open-source-plotting.md`](references/open-source-plotting.md).
- **FONT_SIZE = 10** — Base font size (matches typical conference body text)
- **FIG_DIR = `figures/`** — Output directory for generated figures
- **REVIEWER_MODEL = `gpt-6-sol`** — Model used via Codex CLI for figure quality review.

## Inputs

1. **PAPER_PLAN.md** — figure plan table (from `/paper-plan`)
2. **Experiment data** — JSON files, CSV files, or screen logs in `figures/` or project root
3. **Existing figures** — any manually created figures to preserve

If no PAPER_PLAN.md exists, scan for data files and ask the user which figures to generate.

## Workflow

### Step 1: Read Figure Plan

Parse the Figure Plan table from PAPER_PLAN.md:

```markdown
| ID | Type | Description | Data Source | Priority |
|----|------|-------------|-------------|----------|
| Fig 1 | Architecture | ... | verified method description + code | HIGH |
| Fig 2 | Line plot | ... | figures/exp.json | HIGH |
```

Identify:
- Which figures can be auto-generated from data
- Which concept figures need the selected renderer, which already exist and which are reserved for manual design
- Which are comparison tables (generate as LaTeX)
- Which qualitative/3D evidence figures require actual source assets and the project's `3D-EXPERIMENT-FIGURES.md` workflow. Render available source assets faithfully and log the inputs, camera, scene, renderer and scripts. Keep missing assets visibly pending. Never substitute an illustration, even if it resembles the expected result.

### Step 2: Set Up Plotting Environment

Apply any project `DATA-FIGURE-PREFERENCES.md` to data plots. Choose encodings from the evidence and the question. The table below gives starting points only. Use Okabe-Ito for categories by default and a suitable sequential or diverging map for continuous values. Keep method colors consistent and use markers or line styles to support grayscale printing.

Create a shared style configuration script. Run figure scripts from the project root with the shared module alongside them. Set `PAPER_FONT` to the template's intended family before running.

```python
# paper_plot_style.py — shared across all figure scripts
import matplotlib.pyplot as plt
import matplotlib
import os

FONT_SIZE, DPI, FORMAT, FIG_DIR = 10, 300, 'pdf', 'figures'
matplotlib.rcParams.update({
    'font.size': FONT_SIZE,
    'font.family': 'serif',
    'font.serif': [os.environ.get('PAPER_FONT', 'Times New Roman')],
    'axes.labelsize': FONT_SIZE,
    'axes.titlesize': FONT_SIZE + 1,
    'xtick.labelsize': FONT_SIZE - 1,
    'ytick.labelsize': FONT_SIZE - 1,
    'legend.fontsize': FONT_SIZE - 1,
    'figure.dpi': DPI,
    'savefig.dpi': DPI,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.05,
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'svg.fonttype': 'none',
    'axes.grid': False,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'text.usetex': False,  # set True if LaTeX is available
    'mathtext.fontset': 'stix',
})

# Colorblind-safe default palette (Okabe-Ito); see references/open-source-plotting.md
# for NPG tones, subplot_mosaic archetypes, and explicit opt-in packages.
COLORS = ['#0072B2', '#D55E00', '#009E73', '#CC79A7', '#E69F00', '#56B4E9', '#000000']

matplotlib.rcParams['axes.prop_cycle'] = matplotlib.cycler(color=COLORS)

def save_fig(fig, name, fmt=FORMAT):
    """Save figure to FIG_DIR with consistent naming."""
    fig.savefig(f'{FIG_DIR}/{name}.{fmt}')
    print(f'Saved: {FIG_DIR}/{name}.{fmt}')
```

### Step 3: Auto-Select Figure Type

Use this decision tree for data-driven figures (inspired by Imbad0202/academic-research-skills):

| Data Pattern | Recommended Type | Size |
|-------------|-----------------|------|
| X=time/steps, Y=metric | Line plot | 0.48\textwidth |
| Methods × 1 metric | Bar chart | 0.48\textwidth |
| Methods × multiple metrics | Grouped bar / radar | 0.95\textwidth |
| Two continuous variables | Scatter plot | 0.48\textwidth |
| Matrix / grid values | Heatmap | 0.48\textwidth |
| Distribution comparison | Box/violin plot | 0.48\textwidth |
| Multi-dataset results | Multi-panel (subfigure) | 0.95\textwidth |
| Prior work comparison | LaTeX table | — |

### Step 4: Generate Each Figure

For each data plot, create a standalone Python script. Adapt these schemas and labels to the actual experiment artifacts.

**Line plots** (training curves, scaling):
```python
# gen_fig2_training_curves.py
from paper_plot_style import *
import json

with open('figures/exp_results.json') as f:
    data = json.load(f)

fig, ax = plt.subplots(1, 1, figsize=(5, 3.5))
ax.plot(data['steps'], data['fac_loss'], label='Factorized', color=COLORS[0])
ax.plot(data['steps'], data['crf_loss'], label='CRF-LR', color=COLORS[1])
ax.set_xlabel('Training Steps')
ax.set_ylabel('Cross-Entropy Loss')
ax.legend(frameon=False)
save_fig(fig, 'fig2_training_curves')
```

**Bar charts** (comparison, ablation):
```python
from paper_plot_style import *
import json

with open('figures/comparison.json') as f:
    results = json.load(f)
methods, values = results['methods'], results['accuracy_percent']
fig, ax = plt.subplots(1, 1, figsize=(5, 3))
bars = ax.bar(methods, values, color=[COLORS[i % len(COLORS)] for i in range(len(methods))])
ax.set_ylabel('Accuracy (%)')
# Add value labels on bars
for bar, val in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f'{val:.1f}', ha='center', va='bottom', fontsize=FONT_SIZE-1)
save_fig(fig, 'fig3_comparison')
```

**Comparison tables** (LaTeX, for theory papers):
```latex
\begin{table}[t]
\centering
\caption{Comparison of estimation error bounds. $n$: sample size, $D$: ambient dim, $d$: latent dim, $K$: subspaces, $n_k$: modes.}
\label{tab:bounds}
\begin{tabular}{lccc}
\toprule
Method & Rate & Depends on $D$? & Multi-modal? \\
\midrule
\citet{MinimaxOkoAS23} & $n^{-s'/D}$ & Yes (curse) & No \\
\citet{ScoreMatchingdistributionrecovery} & $n^{-2/d}$ & No & No \\
\textbf{Ours} & $\sqrt{\sum n_k d_k / n}$ & No & Yes \\
\bottomrule
\end{tabular}
\end{table}
```

**Architecture/pipeline diagrams.** When called by `/paper-writing` for Phase 2, leave concept generation to its Phase 2b. In a standalone run, apply the resolved mode here.

- `figurespec` → `/figure-spec` for deterministic JSON→SVG→PDF. `html` → the same skill's offline `figure_renderer.py render-html` route. Preserve the HTML and report `pdf_verified: false` if rendering fails.
- `gemini` → `/paper-illustration`. `codex-image2` → `/paper-illustration-image2`. Only use these for concept artwork. Missing prerequisites or quota failures leave that work pending.
- `mermaid` → `/mermaid-diagram`. `false` → retain manual placeholders. This choice never disables evidence rendering.

### Step 5: Run All Scripts & Verify Fonts/Embedding

Use Bash from the project root. Run the Matplotlib portion when generating data plots. Check each output against the figure plan, including PDFs generated outside the plot scripts.

```bash
FIG_DIR=figures
mkdir -p "$FIG_DIR" || exit 1
export PAPER_FONT="${PAPER_FONT:-Times New Roman}"
shopt -s nullglob
scripts=("$FIG_DIR"/gen_fig*.py)
if (( ${#scripts[@]} )); then
    python -c "import os, matplotlib.font_manager as fm; print(fm.findfont(os.environ['PAPER_FONT'], fallback_to_default=False))" || exit 1
    for script in "${scripts[@]}"; do
        python "$script" || exit 1
    done
fi

rc=0
for pdf in "$FIG_DIR"/*.pdf; do
    if ! out="$(pdffonts "$pdf")"; then
        echo "ERROR: pdffonts failed for $pdf" >&2; rc=1; continue
    fi
    printf '%s\n' "$out" | awk -v f="$pdf" 'NR>2 && (tolower($0) ~ /type 3/ || $(NF-4) == "no") {print f ": " $0; bad=1} END {exit bad}' || rc=1
done
[ "$rc" -eq 0 ] || exit 1
```

Check actual font names and missing glyphs. Inspect `emb` separately from `sub` and `uni`. Resolve unexpected fallback, unembedded fonts or Type 3, then rerender and recheck. A failed `pdffonts` call leaves verification incomplete.

For multi-panel figures (main + residual + CI, shared-axis comparisons, scatter + marginals), use native `plt.subplot_mosaic(...)` (patterns in [`references/open-source-plotting.md`](references/open-source-plotting.md)). When running a visual review, pass the **real rendered PDF/PNG** — never review only the plotting script or caption.

Verify all output files exist and are non-empty. Then **render-then-verify**:
re-open each RENDERED PDF/PNG (not the script) and self-check — no clipped
labels, no legend covering data, every number/label readable at final print
size. This self-check happens BEFORE the Step 7 review, so the reviewer's
budget goes to substance, not to catching clipped axes.

### Step 6: Generate LaTeX Include Snippets

For each verified figure, output the LaTeX code to include it. Leave manual placeholders and missing assets explicitly pending.

```latex
% === Fig 2: Training Curves ===
\begin{figure}[t]
    \centering
    \includegraphics[width=0.48\textwidth]{figures/fig2_training_curves.pdf}
    \caption{Training curves comparing factorized and CRF-LR denoising.}
    \label{fig:training_curves}
\end{figure}
```

Save all snippets to `figures/latex_includes.tex` for easy copy-paste into the paper.

### Step 7: Figure Quality Review with REVIEWER_MODEL

Pass the **real rendered PDF/PNG files**, source data paths, descriptions and captions to the selected reviewer. Confirm the reviewer actually inspected the rendered files. If PDF viewing is unavailable, supply legible page renders. A script or caption alone cannot establish visual quality.

> Resolve this reviewer slot first; the following is the `backend=codex` example.

```
codex exec:
  model: gpt-6-sol
  config: {"model_reasoning_effort": "xhigh"}
  prompt: |
    Review these rendered figures/tables for a [VENUE] submission. Inspect each attached PDF/PNG directly.

    For each figure:
    1. Is the caption informative and self-contained?
    2. Does the figure type match the data being shown?
    3. Is the comparison fair and clear?
    4. Any clipping, overlap, readability issues, missing baselines, or ablations?
    5. Would a different visualization be more effective?

    [list all figures with rendered PDF/PNG paths, captions, and descriptions]
```

### Step 8: Quality Checklist

The checklist is PARTITIONED (pattern from Anthropic's Claude Science
`figure-style` skill, Apache-2.0): **correctness rules always bind** — they are
about whether the figure tells the truth, have no aesthetic content, and no
style choice may override them; **guidance rules are defaults** — they produce
a clean result, but a deliberate, stated alternative may override them.

**Correctness — always binds, verify against the DATA before the render:**

- [ ] **Excluded data never enters summaries** — a row excluded/flagged in the
      source either disappears entirely or is drawn visibly distinct (open /
      hatched marker, named in the key); it never feeds a mean/CI plotted
      alongside included rows
- [ ] **Captions and any claim-like title text are tested against EVERY plotted
      row** — if one category contradicts the claim, qualify it ("on 3 of 4
      benchmarks") or downgrade to a description; a figure that overclaims is
      wrong even if it renders beautifully
- [ ] **Comparable conditions only** — arms measured under different N / budget
      / protocol are not drawn as visual peers; separate them or mark the
      difference in the caption
- [ ] **State n and what was held fixed** — every panel with a summary mark
      says n and the unit of replication (panel or caption)
- [ ] **Render-then-verify** — the Step-5 self-check on the RENDERED PDF/PNG
      (not the script) actually happened: no clipped labels, no legend covering
      data, every number/label readable at final print size

**Guidance — strong defaults (from pedrohcgs/claude-code-my-workflow), a
deliberate stated alternative may override — EXCEPT items that Key Rules below
make hard (vector-PDF output and no-titles-inside-figures are Key Rules: treat
those two as binding, not overridable):**

- [ ] Font size readable at printed paper size (not too small)
- [ ] Colors distinguishable in grayscale (print-friendly)
- [ ] **No title inside figures** — titles go only in LaTeX `\caption{}` (from pedrohcgs)
- [ ] Legend does not overlap data
- [ ] Axis labels have units where applicable
- [ ] Axis labels are publication-quality (not variable names like `emp_rate`)
- [ ] Figure width fits single column (0.48\textwidth) or full width (0.95\textwidth)
- [ ] PDF output is vector (not rasterized text)
- [ ] No matplotlib default title (remove `plt.title` for publications)
- [ ] Serif font matches paper body text (Times / Computer Modern)
- [ ] Colorblind-accessible (if using colorblind palette)

## Output

```
figures/
├── paper_plot_style.py          # shared style config
├── fig1.html                  # concept source for HTML mode
├── gen_fig2_training_curves.py
├── gen_fig3_comparison.py
├── fig1.pdf                   # verified rendered concept
├── fig2_training_curves.pdf
├── fig3_comparison.pdf
├── latex_includes.tex           # LaTeX snippets for all figures
└── TABLE_*.tex                  # standalone table LaTeX files
```

## Key Rules

- **Every figure needs provenance** — save generation scripts, editable sources and, for existing captures or manual art, the original file and any layout steps
- **Do NOT hardcode data** — always read from JSON/CSV files
- **Use vector format (PDF)** for all plots — PNG only as fallback
- **No decorative elements** — no background colors, no 3D effects, no chart junk
- **Consistent style across all figures** — same fonts, colors, line widths
- **Colorblind-safe** — verify with https://davidmathlogic.com/colorblind/ if needed
- **One script per data plot** — save concept sources, render settings and any manual placeholders separately
- **No titles inside figures** — captions are in LaTeX only
- **Comparison tables** — generate standalone .tex files. Keep table and figure numbering separate. Tables do not count toward a project minimum for main-text figures.

## Figure Type Reference

| Type | When to Use | Typical Size |
|------|------------|--------------|
| Line plot | Training curves, scaling trends | 0.48\textwidth |
| Bar chart | Method comparison, ablation | 0.48\textwidth |
| Grouped bar | Multi-metric comparison | 0.95\textwidth |
| Scatter plot | Correlation analysis | 0.48\textwidth |
| Heatmap | Attention, confusion matrix | 0.48\textwidth |
| Box/violin | Distribution comparison | 0.48\textwidth |
| Architecture | System overview | 0.95\textwidth |
| Multi-panel | Combined results (subfigures) | 0.95\textwidth |
| Comparison table | Prior bounds vs. ours (theory) | full width |

## Acknowledgements

Design pattern (type × style matrix) inspired by [baoyu-skills](https://github.com/jimliu/baoyu-skills). Publication style defaults and figure rules from [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow). Visualization decision tree from [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills).
