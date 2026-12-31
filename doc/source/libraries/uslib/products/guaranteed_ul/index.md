# Guaranteed Universal Life (ULSG)

This [short video](https://videos.lifelib.io/uslib/guaranteed_ul.mp4)
explains the product and how `ULSG_US_S` models it.

```{raw} html
<p><video controls playsinline preload="metadata" width="1920" height="1080"
  style="width: 100%; height: auto" aria-label="Guaranteed Universal Life (ULSG)"
  poster="https://videos.lifelib.io/uslib/guaranteed_ul.png"
  src="https://videos.lifelib.io/uslib/guaranteed_ul.mp4"></video></p>
```

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `ULSG_US_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `ULSG_US_SEC` extends `ULSG_US_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `ULSG_US_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
ULSG_US_S/ULSG_US_S
model-sec
ULSG_US_SEC/ULSG_US_SEC
sources
```
