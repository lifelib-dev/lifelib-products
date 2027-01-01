# Endowment (養老保険), with 学資保険

This [short video](https://videos.lifelib.io/jplib/endowment.mp4)
explains the product and how `Endowment_JP_S` models it.

```{raw} html
<p><video controls playsinline preload="metadata" width="1920" height="1080"
  style="width: 100%; height: auto" aria-label="Endowment (養老保険), with 学資保険"
  poster="https://videos.lifelib.io/jplib/endowment.png"
  src="https://videos.lifelib.io/jplib/endowment.mp4"></video></p>
```

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Endowment_JP_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Endowment_JP_SEC` extends `Endowment_JP_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `Endowment_JP_SEC` follows
it. Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Endowment_JP_S/Endowment_JP_S
model-sec
Endowment_JP_SEC/Endowment_JP_SEC
sources
```
