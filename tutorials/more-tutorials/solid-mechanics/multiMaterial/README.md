---
sort: 4
---

# Tutorials for Multiple Materials

## Overview

The tutorials described in this section are located in the
`tutorials/solids/multiMaterial` directory. These tutorials demonstrate how to
use multiple materials in a `solids4foam` analysis. Multiple materials can be
defined in `constant/mechanicalProperties` as, for example,

```c++
    steel
    {
        type            linearElastic;
        rho             rho [1 -3 0 0 0 0 0] 7800;
        E               E [1 -1 -2 0 0 0 0] 210e+09;
        nu              nu [0 0 0 0 0 0 0] 0.3;
    }
    rubber
    {
        type            linearElastic;
        rho             rho [1 -3 0 0 0 0 0] 2000;
        E               E [1 -1 -2 0 0 0 0] 100e+06;
        nu              nu [0 0 0 0 0 0 0] 0.4;
    }
```

where the `solids4Foam` solver expects to find a `cellZone` defined in the mesh
for each material, with the same name as the material, e.g. `steel`, `rubber`.
Every cell must be in exactly one of these `cellZones`. The cell-centred solid
models also need a displacement gradient scheme that keeps the stencil of each
cell within its own material, which is set in `system/fvSchemes`:

```c++
gradSchemes
{
    grad(D)         leastSquaresS4f;    // grad(DD) for incremental models
}
```

See [material models](../../../../documentation/material-models/README.md#multi-material-cases)
for further details.

---

## Tutorial Guides

{% include list.liquid all=true %}
