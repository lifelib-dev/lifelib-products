# Tax-Qualified Pension Savings (연금저축보험)

This [short video](https://videos.lifelib.io/krlib/pension_savings.mp4)
explains the product and how `Pension_KR_S` models it.

```{raw} html
<p><video controls playsinline preload="metadata" width="1920" height="1080"
  style="width: 100%; height: auto" aria-label="Tax-Qualified Pension Savings (연금저축보험)"
  poster="https://videos.lifelib.io/krlib/pension_savings.png"
  src="https://videos.lifelib.io/krlib/pension_savings.mp4"></video></p>
```

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Pension_KR_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Pension_KR_SEC` extends `Pension_KR_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `Pension_KR_SEC` follows it.
Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Pension_KR_S/Pension_KR_S
model-sec
Pension_KR_SEC/Pension_KR_SEC
sources
```
