# Deferred Annuity, classic (klassische private Rentenversicherung)

This [short video](https://videos.lifelib.io/delib/klassische_rentenversicherung.mp4)
explains the product and how `RV_DE_S` models it.

```{raw} html
<p><video controls playsinline preload="metadata" width="1920" height="1080"
  style="width: 100%; height: auto" aria-label="Deferred Annuity, classic (klassische private Rentenversicherung)"
  poster="https://videos.lifelib.io/delib/klassische_rentenversicherung.png"
  src="https://videos.lifelib.io/delib/klassische_rentenversicherung.mp4"></video></p>
```

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `RV_DE_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `RV_DE_SEC` extends `RV_DE_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `RV_DE_SEC` follows it. Every source any of
them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
RV_DE_S/RV_DE_S
model-sec
RV_DE_SEC/RV_DE_SEC
sources
```
