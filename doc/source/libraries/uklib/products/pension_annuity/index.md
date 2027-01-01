# Pension Annuity (PA)

This [short video](https://videos.lifelib.io/uklib/pension_annuity.mp4)
explains the product and how `PA_UK_S` models it.

```{raw} html
<p><video controls playsinline preload="metadata" width="1920" height="1080"
  style="width: 100%; height: auto" aria-label="Pension Annuity (PA)"
  poster="https://videos.lifelib.io/uklib/pension_annuity.png"
  src="https://videos.lifelib.io/uklib/pension_annuity.mp4"></video></p>
```

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `PA_UK_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `PA_UK_SEC` extends `PA_UK_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `PA_UK_SEC` follows it. Every source any of
them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
PA_UK_S/PA_UK_S
model-sec
PA_UK_SEC/PA_UK_SEC
sources
```
