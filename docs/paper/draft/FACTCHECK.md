# Fact-check log for the first draft (2026-11-29)

The draft was checked by independent subagents. They read the result files, the code (ours and the authors'
MATLAB) and the full texts of the cited papers, recomputed numbers from the per-image score files, and could not
edit anything.

## Round 1: four checks in parallel, on the first version

| Check | Scope | Outcome |
|---|---|---|
| Numbers | about 150 quantitative claims, all 360 comparison-table cells, bold marks, every table | Tables all correct. One wrong claim ("reproduces the raw scores exactly"), five imprecise, several missing qualifiers |
| Method vs code | about 55 technical statements | 13 findings: attribution errors (8-bit fusion measures are not from the authors' code), an incomplete list of code-derived settings, equation details (patch size, guided filter and clipping not from ICSP), wrong-channel gamma values, test protocol |
| Other papers | about 65 claims, quotes and equation numbers | 18 findings: LIME equation numbers off by one; CDEF named after its code (it names itself); ICSP model, notation and the varpi value; MLLE section; Ancuti 2012 vs 2018; metric-limitation claims beyond their sources |
| JOE rules and consistency | format, bibliography, overclaiming, project decisions | 53 findings: two bib errors that break compilation, DOIs not printed, months, Overleaf paths, line numbers around equations, undisclosed URanker-based first choice of the F1/F2 position, the gamma = 1 sensitivity point, symbol clashes, figure labels |

All confirmed findings were fixed. Two of them led to new evidence:
- **ICSP clipping** (`scripts/clipping_mean_vs_max.py`): the mean-based estimate clips more than 1% of the
  pixels in 70 of 141 sample images; the brightest channel clips none.
- **UIEB 909's 97%** was recomputed (97.2%).

## Round 2: one check on the revised version

About 160 statements were checked, and no wrong numbers were found. Eight wording issues were fixed:
- ICSP's varpi term;
- which channel the gamma range refers to;
- median lightness vs median change;
- Eq. 2's undefined intensity stated as our reading;
- Fusion run with a reimplementation, and MCLA's toolbox stand-in;
- the dagger convention;
- the 1e-3 floor in Eq. (binit);
- the clipping sentence tied to the bound.

One possible transcription slip (Fusion, UIEB, URanker = 0.5386) was checked against CDEF's Table II image. It is
as printed.

## Not changed (code comments; asking the user before touching main code)

- `cdef_paper/luminance_icsp.py` and `extensions/icsp_luminance.yaml` cite "LIME Eqs. 3-4" for the brightest
  channel. It is Eq. 2, with the quoted sentence leading into Eq. 3.
- The `luminance_icsp.py` docstring says "only where the refined B rises above B^ can a pixel still clip". This
  is wrong: the relit image cannot exceed 1.
- `cdef_paper/README.md` lists "fusion measures on 8-bit values" under settings taken from the authors' code. The
  authors' code uses [0, 1] values; the 8-bit scale comes from Eq. 6's output range.

## Open placeholders in the draft

- Authors and ORCID.
- Appendix table of all deviations from CDEF.
- MLLE black-box numbers (std vs variance).
- How EUVP's test inputs were produced.
- Smaller comparison figure with crops.
- Failure-case figure.
- Code-availability URL.
- Funding.
- Adjusting the AI disclosure.
