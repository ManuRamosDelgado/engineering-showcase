# Manu Ramos Delgado · Engineering showcase

Selected real code from four projects and the portfolio motion engine. These are small, independently reviewable excerpts, not complete products.

[Portfolio](https://manuramosdelgado.github.io/) · [FARO](https://faroia.app/)

## Projects

| Project | Sample | What it demonstrates |
|---|---|---|
| [FARO](faro/) | Python offer audit | Deterministic validation of synthetic offers; independent arithmetic and source hashes |
| [MANU OS](manu-os/) | Human-review scorecard | Evaluation template with unfilled human ratings, no invented results |
| [UNDERYARD](underyard/) | Unity C# marker | Camera-facing marker with gentle motion |
| [YA EN ORDEN](ya-en-orden/) | Swift date grouping | Calendar-aware names and backward-compatible album naming |
| [Motion](motion/) | Canvas 2D title particles | One-shot animation with real glyph sampling and reduced-motion handling |

## Run the Python tests

Python 3.10+; no third-party packages, API keys, or network access.

```sh
python -m unittest discover -s tests -v
```

The Swift sample requires a recent Swift toolchain (Swift 5.9+). The Unity component requires UnityEngine. The motion sample is the actual portfolio script, not a standalone library. See each folder for scope and test status.

## Development approach

Design, verify, iterate. I develop with AI assistance, reviewing decisions, evidence and acceptance criteria. These examples use synthetic data or generic presentation logic. Private repositories, infrastructure, production credentials and commercial product logic are not included.

## Rights

Copyright © 2026 Manu Ramos Delgado. All rights reserved. Publicly visible for technical review; no general redistribution or commercial-use licence is granted. Third-party rights remain with their respective holders.
