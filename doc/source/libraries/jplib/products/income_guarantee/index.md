# Survivor Income Term (収入保障保険)

This [short video](https://videos.lifelib.io/jplib/income_guarantee.mp4)
explains the product and how `IncomeTerm_JP_S` models it.

```{raw} html
<p><video controls playsinline preload="metadata" width="1920" height="1080"
  style="width: 100%; height: auto" aria-label="Survivor Income Term (収入保障保険)"
  poster="https://videos.lifelib.io/jplib/income_guarantee.png"
  src="https://videos.lifelib.io/jplib/income_guarantee.mp4"></video></p>
```

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `IncomeTerm_JP_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `IncomeTerm_JP_SEC` extends `IncomeTerm_JP_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `IncomeTerm_JP_SEC` follows
it. Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
IncomeTerm_JP_S/IncomeTerm_JP_S
model-sec
IncomeTerm_JP_SEC/IncomeTerm_JP_SEC
sources
```
