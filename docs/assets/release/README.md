# Release artwork

## Files

- `molhands-cover.png`: final 3:2 release cover with title text overlaid in
  code.
- `social-preview.png`: 2:1 version for repository/social cards.
- `art/qwen-release-hero.png`: untitled base artwork used for the final cover,
  with its generation manifest beside it.
- `art/molecular-graph-resolution.png`: a second editorial concept illustration
  that contrasts ambiguous generated structure with a resolved graph; it is
  not a scientific figure.

## Provenance

The artwork was generated locally with Qwen-Image-2.1 through ComfyUI using
Qwen3VL-8B-Instruct GGUF and the Qwen-Image-2.1 GGUF/VAE files documented in
the manifest. Text, labels, and framing are overlaid programmatically so the
image model is not responsible for scientific content.

The image is editorial concept artwork. It is **not** a data figure, a
validated molecular structure, or evidence for a material property or
synthesis route. Quantitative figures are generated from frozen result JSON by
`scripts/generate_release_figures.py`; molecular figures are rendered from
canonical SMILES with RDKit.

To reproduce the generic local generation workflow, start ComfyUI with the
documented local models and use `scripts/generate_release_art.py` with one
prompt and one seed. Do not replace the checked-in output unless the prompt,
seed, manifest, and visual review are updated together.
