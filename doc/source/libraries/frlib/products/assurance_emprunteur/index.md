# Borrower's Protection (assurance emprunteur, ADE)

[Product Specification](product-spec.md) defines the representative product and
[Technical Notes](technical-notes.md) derive its liability cash flow model.
[Implementation Notes](model.md) explain how `ADE_FR_S` implements those notes and what was
standardized to do so; the cells reference generated from the model's own docstrings
follows it. How `ADE_FR_SEC` extends `ADE_FR_S` is explained in [In-Force Implementation
Notes](model-sec.md), and the cells reference of `ADE_FR_SEC` follows it. Every source any
of them cites is in [Sources](sources.md).

```{toctree}
:maxdepth: 1

product-spec
technical-notes
model
ADE_FR_S/ADE_FR_S
model-sec
ADE_FR_SEC/ADE_FR_SEC
sources
```
