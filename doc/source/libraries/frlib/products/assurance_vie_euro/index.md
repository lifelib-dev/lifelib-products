# Euro-Fund Savings (assurance vie, fonds en euros)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `Euro_FR_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `Euro_FR_SEC` extends `Euro_FR_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `Euro_FR_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
Euro_FR_S/Euro_FR_S
model-sec
Euro_FR_SEC/Euro_FR_SEC
sources
```
