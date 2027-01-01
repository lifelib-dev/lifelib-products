# Unit-Linked Investment Bond (ULB)

This [short video](https://videos.lifelib.io/uklib/unit_linked_bond.mp4)
explains the product and how `ULB_UK_S` models it.

```{raw} html
<p><video controls playsinline preload="metadata" width="1920" height="1080"
  style="width: 100%; height: auto" aria-label="Unit-Linked Investment Bond (ULB)"
  poster="https://videos.lifelib.io/uklib/unit_linked_bond.png"
  src="https://videos.lifelib.io/uklib/unit_linked_bond.mp4"></video></p>
```

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `ULB_UK_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `ULB_UK_SEC` extends `ULB_UK_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `ULB_UK_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
ULB_UK_S/ULB_UK_S
model-sec
ULB_UK_SEC/ULB_UK_SEC
sources
```
