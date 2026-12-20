# Reproducible Lighthouse Benchmark of 112 Healthcare Websites

Code and data for: *A Reproducible Framework for Multi-Dimensional Quality Assessment and Fuzzy Ranking of Healthcare Websites Using Google Lighthouse* (S. Devi, S. Kaur).

## What is in this repository
| Path | Content |
|---|---|
| `data/urls.txt` | The 112 audited URLs (SimilarWeb ranking, 28-29 Dec 2025: top 75 desktop + top 75 mobile, duplicates removed) |
| `data/scores_all.csv` | One row per website x platform (224 rows): four Lighthouse scores, `included` (Yes/No) and `note` (failure reason or exclusion reason) |
| `data/raw_json/` | Raw Lighthouse JSON reports (add from Zenodo archive; see below) |
| `scripts/run_audit_mobile.sh`, `scripts/run_audit_desktop.sh` | Commands used to collect the audits |
| `scripts/analysis.py` | Reproduces every table value and Figures 2-5 from `scores_all.csv` |
| `results/` | Output of `analysis.py` (`tables.txt` and figure PNGs) |

## Environment used for the original audits
- Lighthouse 13.0.1, Chrome 144, macOS (MacBook), Node.js v24.13.0
- Desktop: 22 Jan 2026, --preset=desktop (1350 × 940 viewport, simulated throttling RTT 40 ms / 10 Mbps, - no CPU slowdown)
- Mobile: 23 Jan 2026, --preset=perf (Moto G Power 2022 emulation, 4× CPU slowdown, DevTools throttling 562.5 ms request latency, ~1.47 Mbps download)
- One run per website and platform
- Python 3 with the packages in `requirements.txt`

## Validity rule
An audit is analysed only if the page loaded with HTTP 2xx and Lighthouse returned its category scores.
Four websites returned HTTP 403 (a block page was scored) and are excluded on both platforms: doctolib.de, doctolib.fr, tabletki.ua, therapynotes.com.
Result: 97 desktop and 83 mobile valid audits (mobile Performance available for 65; 64 paired for the t-test).

## How to reproduce the analysis
```bash
pip install -r requirements.txt
python3 scripts/analysis.py
```
Outputs appear in `results/`. Missing scores (blank cells) are not imputed; when one dimension is missing, FOQI is computed from the remaining dimensions with renormalised weights.

## How to re-collect the audits (results will differ because websites change)
```bash
npm install -g lighthouse@13.0.1
bash scripts/run_audit_mobile.sh
bash scripts/run_audit_desktop.sh
```
Keep the Chrome window in the foreground and do not use headless mode: some sites (e.g., nih.gov) return HTTP 403 to headless Chrome.

## Fuzzy weights
FOQI weights (Performance 0.248, Accessibility 0.327, Best Practices 0.177, SEO 0.248) come from a 15-expert linguistic assessment aggregated with the Tsabadze method (paper, Table 4).

## Citation and licence
Cite the paper above and the archived release (DOI: <10.5281/zenodo.23458632 >). Code: MIT licence. Data: CC BY 4.0.
