# Notice: attribution and third-party terms

## Argoverse 2 Motion Forecasting (Argo AI)

The study evaluated forecasts for scenes from the **Argoverse 2 Motion Forecasting** dataset (validation split). Argoverse 2 is © Argo AI, LLC and is provided under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International** licence (CC BY-NC-SA 4.0): <https://creativecommons.org/licenses/by-nc-sa/4.0/>. The dataset terms of use are at <https://www.argoverse.org/about.html>. Please cite: *Argoverse 2: Next Generation Datasets for Self-Driving Perception and Forecasting* (NeurIPS 2021 Datasets and Benchmarks).

- This repository contains **no Argoverse 2 scenes, maps or trajectories**.
- The figures and tables under `docs/` are aggregate statistics computed from forecasts for those scenes. They are derived from the dataset and are to be used under the same terms: attribution, non-commercial use, share-alike.
- This project is not affiliated with or endorsed by Argo AI. Argo's trademarks, logos and name are not used as branding.

## Forecasting model (third party)

The forecasts come from a pretrained model in <https://github.com/ShriramJana/av2-trajectory-prediction> (code under the MIT licence, reproduced below). The trained weights are **not** MIT-licensed: the upstream project states they were trained on Argoverse 2 and are shared for research and educational use under the same non-commercial terms. Neither the code nor the weights are included in this repository.

`src/thesis_safety/frames.py` documents that its coordinate convention is identical to that repository's geometry module, so the MIT notice is preserved here:

```text
MIT License

Copyright (c) 2026 ShriramJana

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Python dependencies

numpy, matplotlib and pyarrow (installed from PyPI, not redistributed here) are used under their own licences.

## This repository's own licence and its scope

The [MIT License](LICENSE) (Copyright (c) 2026 Apurva Palaniappan) applies **only** to the own code listed below. It does not apply to the repository as a whole.

| Material | Terms |
|---|---|
| Own code: `examples/`, `tests/`, `viewer/` (template, builder and the generated synthetic demo), and the vendored selector files in `src/thesis_safety/` (own research code, byte-identical; see `VENDORED.md`) | MIT, see `LICENSE` |
| Text: README, `docs/*.md`, `NOTICE.md`, `media/README.md` | not covered by the MIT grant; no separate prose licence has been chosen yet |
| Aggregate figures and tables derived from Argoverse 2 (`docs/assets/results/`, `docs/data/`) | **not MIT.** Derived from CC BY-NC-SA 4.0 material: keep the attribution above and treat them as non-commercial, share-alike unless the maintainer's review concludes otherwise |
| Upstream model code and weights | not included; MIT (code, text reproduced above) and the upstream non-commercial weights terms, as stated above |
| Argoverse 2 data | not included; CC BY-NC-SA 4.0, © Argo AI, LLC |
