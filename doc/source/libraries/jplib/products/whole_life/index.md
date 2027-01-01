# Whole Life (終身保険)

This [short video](https://videos.lifelib.io/jplib/whole_life.mp4)
explains the product and how `WholeLife_JP_S` models it.

```{raw} html
<p><video controls playsinline preload="metadata" width="1920" height="1080"
  style="width: 100%; height: auto" aria-label="Whole Life (終身保険)"
  poster="https://videos.lifelib.io/jplib/whole_life.png"
  src="https://videos.lifelib.io/jplib/whole_life.mp4"></video></p>
```

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `WholeLife_JP_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `WholeLife_JP_SEC` extends `WholeLife_JP_S` is explained in [In-Force
Implementation Notes](model-sec.md), and the cells reference of `WholeLife_JP_SEC` follows
it. Every source any of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
WholeLife_JP_S/WholeLife_JP_S
model-sec
WholeLife_JP_SEC/WholeLife_JP_SEC
sources
```
