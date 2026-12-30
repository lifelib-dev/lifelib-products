# Indexed Universal Life (IUL)

This [short video](https://videos.lifelib.io/uslib/indexed_ul.mp4)
explains the product and how `IUL_US_S` models it.

```{raw} html
<p><video controls playsinline preload="metadata" width="1920" height="1080"
  style="width: 100%; height: auto" aria-label="Indexed Universal Life (IUL)"
  poster="https://videos.lifelib.io/uslib/indexed_ul.png"
  src="https://videos.lifelib.io/uslib/indexed_ul.mp4"></video></p>
```

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `IUL_US_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `IUL_US_SEC` extends `IUL_US_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `IUL_US_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
IUL_US_S/IUL_US_S
model-sec
IUL_US_SEC/IUL_US_SEC
sources
```
