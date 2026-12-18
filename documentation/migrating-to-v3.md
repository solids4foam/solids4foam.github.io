---
sort: 4
---

# Migrating from v2.4 to v3.0

**v3.0 is not yet released: this page describes the `development` branch.**

This guide lists what to change in a v2.4 case, and in your own code, to use it
with v3.0. Most cases need only the first three steps:

1. delete or rename `solutionTolerance` and `alternativeTolerance` in
   `solidProperties`
   ([Solid model tolerances](#solid-model-tolerances));
2. check each law of `mechanicalProperties` in the
   [table of material laws](#material-laws);
3. for fluid-solid interaction, check the interface velocity condition and that
   the coupling converges ([Fluid-solid interaction](#fluid-solid-interaction)).

Then compare the results with those from v2.4: several defaults and
discretisations have changed, as listed in
[Changes that alter results](#changes-that-alter-results).

```note
Finish running v2.4 simulations with v2.4. Not all of them can be continued with v3.0: see [Restarting](#restarting).
```

## OpenFOAM version

v3.0 builds with OpenFOAM.com v2312, v2406, v2412, v2506, v2512 and v2606,
OpenFOAM.org 9 and foam-extend 4.1. With any other version, `./Allwmake` stops
with `Unsupported OpenFOAM version sourced`. OpenFOAM.com v2012 to v2306, which
v2.4 accepted, are no longer supported.

If v2.4 is installed for the same OpenFOAM version, delete
`libblockCoupledSolids4FoamTools` from `$FOAM_USER_LIBBIN`, and remove it from
the `libs` entry of any `controlDict`: the library no longer exists.

## Solid model tolerances

The solid models now share one set of convergence controls, in the coefficients
dictionary of `solidProperties`:

| Entry | Default | Meaning |
| --- | --- | --- |
| `rTol` | `1e-6` | Relative residual tolerance |
| `aTol` | `1e-50` | Absolute residual tolerance |
| `sTol` | `1e-10` | Tolerance on the change in the solution |
| `nCorrectors` | `10000` | Maximum number of iterations per time step |
| `stopOnError` | `yes` | Stop if a time step does not converge |

The v2.4 entries `solutionTolerance` and `alternativeTolerance`, and
`absoluteTemperatureTolerance` in the thermal models, stop the run:

```text
solutionTolerance and alternativeTolerance are no longer used by
nonLinearGeometryUpdatedLagrangian. Remove them.
```

What replaces them depends on the solid model:

| Solid model | What to do |
| --- | --- |
| `linearGeometryTotalDisplacement`, `nonLinearGeometryTotalLagrangianTotalDisplacement` | Delete them: v2.4 already ignored them |
| `nonLinearGeometryUpdatedLagrangian` | Rename `solutionTolerance` to `aTol` and `alternativeTolerance` to `sTol` |
| `thermalLinearGeometry`, `thermalSolid`, `poroLinearGeometry`, `kirchhoffPlate` | Rename `solutionTolerance` to `rTol`, and delete the others |
| `coupledPressureDisplacementSolid` | Rename `solutionTolerance` to `sTol`, the only tolerance it reads (default `1e-6`), and delete the others |
| Any model with `solutionAlgorithm PETScSNES` | Delete them: the tolerances are the PETSc options, such as `snes_rtol` and `snes_atol` |

For example, before:

```c++
nonLinearGeometryUpdatedLagrangianCoeffs
{
    nCorrectors          1000;
    solutionTolerance    1e-06;
    alternativeTolerance 1e-07;
    materialTolerance    1e-05;
}
```

After:

```c++
nonLinearGeometryUpdatedLagrangianCoeffs
{
    nCorrectors          1000;
    aTol                 1e-06;
    sTol                 1e-07;
}
```

- For `nonLinearGeometryUpdatedLagrangian`, do not copy the values that the
  error message suggests: they are the defaults, which are much stricter than
  the v2.4 tolerances, and plastic cases may not reach them.
- Old names inside a pattern, such as `"solutionTolerance|sTol"`, also stop the
  run. Keep only the new name.
- The new tolerances are not defined in the same way as the old ones, so check
  that the results are converged.
- `materialTolerance` is ignored, with a note in the log.
- `residualFile` is ignored and `residual.dat` is no longer written. Scripts
  that read the `Corr, res, relRes, matRes, iters` output need changing.

**A time step that reaches `nCorrectors` now stops the run** with
`Failed - Maximum iterations reached.` in `nonLinearGeometryUpdatedLagrangian`,
`thermalSolid`, `thermalLinearGeometry`, `poroLinearGeometry` and
`kirchhoffPlate`. In v2.4 these printed a warning and went on to the next time
step. Increase `nCorrectors`, loosen the tolerances, or set `stopOnError no;`
for the v2.4 behaviour. Several of the v2.4 plasticity and poroelasticity
tutorials need `stopOnError no;`.

If a `nonLinearGeometryUpdatedLagrangian` case still fails, and its `fvSchemes`
uses `pointCellsLeastSquares`, change it to `leastSquaresS4f`, as the v3.0
tutorials do: `solids/elastoplasticity/impactBar` runs only with this change.
It also changes the results on a coarse mesh: the tip displacement of
`solids/elastoplasticity/cooksMembrane` falls by 11 %.

## `mechanicalProperties`

The file keeps its name, place and format. The laws have been rewritten on a new
framework, with the following consequences.

### Entries that are ignored

These entries are no longer read. The log names them in a warning, and they can
be deleted:

```text
pressureDisplacement            impKcoeff
pressureDisplacementCoeff       tangentEps
alternatePressureDefinition     maxDeltaErr
calculateStressInLocalCoordinateSystem
solvePressureEquation           pressureFieldRegion
writeS0N0R                      writeSubMeshes
regionName
```

`planeStress` is given once, at the top of the file. Inside a law it is an
error.

### Material laws

Every law kept its name, but some read different entries. Laws that are not in
this table need no change. A removed law stops the run with
`Unknown mechanicalConstitutiveLaw type`, followed by the list of available
laws.

| v2.4 law | v3.0 law | What to do |
| --- | --- | --- |
| `linearElastic`, `viscousHookeanElastic` | same | `nu 0.5` is now an error: use a smaller value, and see [Nearly incompressible materials](#nearly-incompressible-materials) |
| [`neoHookeanElasticMisesPlastic`](material-models/neoHookeanElasticMisesPlastic.md) | same | `planeStress yes` is now an error |
| [`MooneyRivlinElastic`](material-models/MooneyRivlinElastic.md) | same | `c10`, `c01`, `c11` and `sigma0` fields are no longer read: the coefficients are uniform |
| [`GuccioneElastic`](material-models/GuccioneElastic.md) | same | `bulkModulus` is always required; `f0f` is not needed |
| [`HolzapfelGasserOgdenElastic`](material-models/HolzapfelGasserOgdenElastic.md) | same | Replace `E` and `nu` with `mu`, and add `bulkModulus` (see below) |
| [`isotropicFungElastic`](material-models/isotropicFungElastic.md) | same name, different material | `c1`, `c2`, `K` and `nu` are replaced by `c`, `a` and `bulkModulus`, with another strain energy: the parameters must be fitted again |
| [`electroMechanicalLaw`](material-models/electroMechanicalLaw.md) | same | To use a `Ta` field, set `activeTensionFromField yes`; otherwise the constant `activeTension` is used. `f0f` is not needed |
| [`poroMechanicalLaw`](material-models/poroMechanicalLaw.md) | same | The default pressure field is now `porePressure` ([Poroelasticity](#poroelasticity)) |
| [`thermoMechanicalLaw`](material-models/thermoMechanicalLaw.md) | same | To read `T` from another case, always give `TcaseDirectory`: it no longer defaults to `.` |
| [`anisotropicBiotElastic`](material-models/anisotropicBiotElastic.md) | same | A 2-D case needs `planeStress yes` |
| [`diffusionElastic`](material-models/diffusionElastic.md), [`diffusionHyperElastic`](material-models/diffusionHyperElastic.md) | same | Move `diffusivity`, `maxFactor`, `minFactor` and `writeStiffScaleFactor` to `constant/fluid/dynamicMeshDict` |
| `linearElasticFromFile` | removed | No replacement |
| `orthotropicLinearElastic` | removed | No replacement |
| `StVenantKirchhoffOrthotropicElastic` | removed | No replacement |
| `GentElastic` | removed | No replacement |
| `YeohElastic` | removed | No replacement |
| `viscoNeoHookeanElastic` | removed | No replacement |
| `abaqusUmatLinearElastic` and the `abaqusUMATs` library | removed | No replacement; Abaqus UMATs cannot be used |

For example, for `HolzapfelGasserOgdenElastic`, before:

```c++
E               E  [1 -1 -2 0 0 0 0] 132.69e3;
nu              nu [0 0 0 0 0 0 0]   0.5;
impKcoeff       1;
```

After, with `mu = E/(2*(1 + nu))` and a bulk modulus that is large compared
with `mu`:

```c++
mu              mu          [1 -1 -2 0 0 0 0] 44.23e3;
bulkModulus     bulkModulus [1 -1 -2 0 0 0 0] 44.23e6;
```

The plasticity laws write fewer fields: check that the fields your
post-processing reads are still there. `linearElasticMohrCoulombPlastic`, for
example, no longer writes `epsilonP` and `epsilonPEq`. In the log,
`cells are actively yielding` is now `Number of yielding integration points`.

### Nearly incompressible materials

The pressure-displacement formulation is now chosen in `solidProperties`, not by
the law. Delete `pressureDisplacement` from the law, and select one of:

- `solvePressure yes;` with `solutionAlgorithm PETScSNES;`, in
  [`linearGeometryTotalDisplacement`](solid-models/linGeomTotalDispSolid.md) or
  [`nonLinearGeometryTotalLagrangianTotalDisplacement`](solid-models/nonLinGeomTotalLagTotalDispSolid.md);
- [`coupledPressureDisplacementSolid`](solid-models/coupledPressureDisplacementSolid.md),
  with foam-extend only, as in v2.4.

`nonLinearGeometryUpdatedLagrangian` does not support `solvePressure`. The PETSc
system with `solvePressure yes` is now scaled, so `snes_atol` and `snes_rtol`
values tuned with v2.4 may need changing.

The smoothing of the hydrostatic stress is still requested in the law, with
`solvePressureEqn yes;`, but the run now stops if it cannot be applied, where
some laws ignored it in v2.4. It needs all of:

- a single material;
- a law that separates its volumetric stress, which excludes
  `StVenantKirchhoffElastic`, `OgdenElastic`, `viscousHookeanElastic`,
  `linearElasticMohrCoulombPlastic`, `anisotropicBiotElastic`,
  `thermoMechanicalLaw` and `poroMechanicalLaw`;
- `linearGeometryTotalDisplacement`,
  `nonLinearGeometryTotalLagrangianTotalDisplacement` or
  `nonLinearGeometryUpdatedLagrangian`, with the default
  `solutionAlgorithm implicitSegregated` and without `solvePressure`.

### More than one material

As in v2.4, each entry of `mechanical` must have the name of a `cellZone`. Every
cell must be in exactly one of these zones. In addition, `fvSchemes` must now
select a gradient scheme that respects the material interfaces, or the run stops
with `More than one material needs a material-aware gradient`:

```c++
gradSchemes
{
    // v2.4: grad(D) pointCellsLeastSquares;
    grad(D)         leastSquaresS4f;
}
```

Use `grad(DD)` for `nonLinearGeometryUpdatedLagrangian`.
`coupledPressureDisplacementSolid` supports a single material only.

## Solid models

A removed solid model stops the run with `Unknown solidModel type`.

| v2.4 solid model | Use instead |
| --- | --- |
| `unsLinearGeometry` | [`linearGeometryTotalDisplacement`](solid-models/linGeomTotalDispSolid.md) |
| `coupledUnsLinearGeometryLinearElastic` | `linearGeometryTotalDisplacement` with `solutionAlgorithm PETScSNES` |
| `unsNonLinearGeometryTotalLagrangian` | [`nonLinearGeometryTotalLagrangianTotalDisplacement`](solid-models/nonLinGeomTotalLagTotalDispSolid.md) |
| `unsNonLinearGeometryUpdatedLagrangian` | [`nonLinearGeometryUpdatedLagrangian`](solid-models/nonLinGeomUpdatedLagSolid.md) |
| `vertexCentredNonLinTotalLagGeometry` | No vertex-centred replacement; `nonLinearGeometryTotalLagrangianTotalDisplacement` solves the same equations with a cell-centred method |
| `weakThermalLinearGeometry` | [`thermalLinearGeometry`](solid-models/thermalLinGeomSolid.md) may suit |

These are replacements, not renamings: the discretisation differs, and so will
the results. The boundary conditions of `coupledUnsLinearGeometryLinearElastic`
are removed with it: replace `blockSolidTraction` and `blockFixedDisplacement`
with `solidTraction` and `fixedDisplacement`.

Other changes to the solid models:

| v2.4 entry | v3.0 |
| --- | --- |
| `approximateJacobian yes;` or `no;` in `vertexCentredLinearGeometry` | Deprecated, with a warning: use `jacobianTangent scalar;` or `jacobianTangent fourthOrder;` |
| `stabilisation` of type `gradDiv` or `volStrainRate` | Removed: use [another type](under-the-hood/stabilisation-models.md) |
| `solidTraction` with `secondOrder yes` or `nonOrthogonalCorrections no` | Error with `solutionAlgorithm PETScSNES`: remove the entry |

The inertia term now takes its scheme only from `d2dt2Schemes`. In v2.4, parts
of it used `ddtSchemes`. If `ddtSchemes` and `d2dt2Schemes` have different
defaults, or the case sets the scheme of the inertia term by name in
`ddtSchemes`, give the scheme you want in `d2dt2Schemes`.

## Poroelasticity

The pore pressure in `poroLinearGeometry` is now called `porePressure`, not `p`.
In the case:

1. rename `0/p` to `0/porePressure`, and change its `object` entry;
2. in `fvSchemes`, rename `ddt(p)` and `laplacian(p)` to `ddt(porePressure)` and
   `laplacian(porePressure)`;
3. in `fvSolution`, rename the `p` solver and the `p` entries of
   `relaxationFactors`, both `fields` and `equations`;
4. rename `p` anywhere else it is used, such as in function objects and in the
   files that `timeVaryingMappedFixedValue` reads from `constant/boundaryData`.

Otherwise, the run stops with:

```text
Mechanical constitutive law 'poroMechanicalLaw' reads the coupling input
'porePressure', which is neither registered nor present as a field
```

## Fluid-solid interaction

No fluid model or fluid-solid interface was removed or renamed. The following
can stop a case that ran with v2.4.

**Unconverged coupling.** `fixedRelaxation`, `Aitken`, `IQNILS` and `thermal`
now stop if a time step reaches `nOuterCorr` (default 30) without meeting
`outerCorrTolerance` (default `1e-6`). v2.4 went on to the next time step
without an error.

```text
FSI coupling did not converge after 30 outer corrections.
```

The residuals in the log show what to do. If they are still falling, increase
`nOuterCorr`. If they have stalled just above the tolerance, increase
`outerCorrTolerance`: the v2.4 tutorial `flexibleDamBreak` stalls at `6e-6`, and
runs with `1e-5`. For debugging, `allowUnconvergedCoupling yes;` in the coupling
coefficients of `fsiProperties` restores the v2.4 behaviour.

**Interface velocity.** The fluid velocity on a coupled interface patch can no
longer be `fixedValue` or `noSlip`, except with `oneWayCoupling`:

```text
The fluid velocity U on the coupled interface patch interface is of type
fixedValue, which ignores the motion of the interface
```

Use a moving wall condition in `0/fluid/U`:

```c++
interface
{
    type            newMovingWallVelocity;
    value           uniform (0 0 0);
}
```

or `elasticWallVelocity` if the pressure condition is `elasticWallPressure`.

**Gradient caching.** `grad(U)` and `grad(p)` in the `cache` dictionary of the
fluid `fvSolution` stop the run, except with OpenFOAM.com v2512 and later.
Delete them.

## Changes that alter results

These need no change to the case, but they can change its results. Where there is
an entry that restores the v2.4 behaviour, use it to find the cause of a
difference, rather than as a permanent setting.

| What changed | v2.4 behaviour |
| --- | --- |
| Fluid-solid interaction: the interface motion is predicted at the start of each time step | `predictor no;` in the coupling coefficients |
| `newMovingWallVelocity`, `elasticWallVelocity`: the normal gradient of the normal velocity comes from continuity | `continuityNormalGradient no;` on the patch |
| `movingWallPressure`, `elasticWallPressure`: the viscous term is included | `viscousTerm no;` on the patch |
| `elasticWallPressure` without `constantHs`: the Robin coefficient is adapted during the run | `hsModel pWaveSpeed;` on the patch |
| `IQNILS` with `couplingReuse`: reused modes are filtered, and are not applied to the first iteration, after the solid is predicted | `relMinSignificant -1;` and `skipModesOnSolidPredictor no;` |
| `RBFMeshMotionSolver`: the interpolation error is blended into the mesh near the moving and fixed patches | `errorBlending no;` in `RBFMeshMotionSolverCoeffs` |
| `pimpleFluid`: `fvOptions` are now applied, where they were read but ignored | Remove them |
| `thermoMechanicalLaw` in plane stress: the thermal stress is corrected; it was too large by a factor `(1 + 2*nu)/(1 + nu)` | None |
| `anisotropicBiotElastic` on a 3-D mesh, even one cell thick: all nine elastic constants are used. The largest strain in the `rodAndSeabed` tutorial is about 20 times larger | None |
| `OgdenElastic`: the stress is corrected for large rotations | None |
| Several boundary conditions now include the non-orthogonal correction, such as `newMovingWallVelocity`, `fixedTemperature`, `normalDisplacement` and `solidSymmetry` | None |

## Restarting

To be able to continue a solid or fluid-solid interaction run, set `restart` in
the coefficients of the solid model from the start of the run:

```c++
linearGeometryTotalDisplacementCoeffs
{
    restart         yes;
}
```

Without it, v2.4 continued with part of the solution missing. v3.0 stops with
`the fields a consistent restart needs were never written`. Run again from the
start with `restart yes;`, or continue with `restart no;`, which is acceptable
only for a material without history. See
[Restarting a solid model](solid-models/README.md#restarting-a-solid-model).

A v2.4 run of a history-dependent material, such as plasticity or
viscoelasticity, cannot be continued with v3.0, as the laws store their history
in new files:

```text
Restarting from time 1 but the constitutive state field '...' is not there.
A history dependent material cannot continue without it.
```

Finish the run with v2.4, or run it again from the start.

## Function objects

`solidPointDisplacementAlongLine` now writes one row per time, with the time
followed by the three displacement components of each point, to
`postProcessing/<startTime>/solidPointDisplacementAlongLine_<name>.dat`. Plotting
scripts need changing.

## Tutorials

| v2.4 tutorial | v3.0 |
| --- | --- |
| `fluidSolidInteraction/HronTurekFsi3` | `fluidSolidInteraction/TurekHron2006` |
| `solids/hyperelasticity/heartTissueBeam` | `solids/hyperelasticity/LandEtAl2015/problem1` |
| `solids/hyperelasticity/idealisedVentricle` | `solids/hyperelasticity/LandEtAl2015/problem2` |
| `fluidSolidInteraction-preCICE` | Removed: see the [preCICE tutorials](https://precice.org/tutorials.html) |
| `solids/abaqusUMATs/plateHoleTotalDispUMAT` | Removed |

`fluidSolidInteraction/beamInCrossFlow` has a new set-up, so its results are not
comparable with those from v2.4.

## Your own code

Code that derives from or calls solids4foam classes needs these changes:

| v2.4 | v3.0 |
| --- | --- |
| A law derived from `mechanicalLaw` | Derive from `mechanicalConstitutiveLaw` (see below) |
| `#include "mechanicalModel.H"` | Remove it |
| `solidModel::mechanical()` | `mechanicalManager()`, but only in a class derived from `solidModel`. Elsewhere, such as in a boundary condition, use `solidModel::shearModulus()`, or read `mechanicalProperties` |
| `solidModel::displacementMLS()` | `displacementLeastSquares()` |
| `solidModel::converged()`, `solutionTol()`, `alternativeTol()`, `materialTol()`, `maxIterReached()` | `checkConvergence`, in `checkConvergence.H` |
| `solidModel::newDeltaT()` | Removed |
| `fluidSolidInterface::updateMovingWallPressureAcceleration()` | Removed: `movingWallPressure` takes the acceleration from `newMovingWallVelocity` |
| `foamPetscSnesHelper::initialiseSnes()` | Override `customiseSolver(SNES)` |
| `flipSign` argument of the `foamPetscSnesHelper` assembly functions | `scale`, a factor, usually `1` or `-1` |
| `-lblockCoupledSolids4FoamTools` in `Make/options` | Remove it |

A law can no longer be ported by editing its includes. In v2.4, a law read the
fields of the mesh and corrected a stress field. In v3.0, a law:

- is constructed from its dictionary only, and has no mesh;
- implements `evaluate(...)` for small-strain kinematics, finite-strain
  kinematics or both, which computes the stress at a list of integration points;
- declares its history variables in `declareState(...)`, and does not store
  them itself.

```c++
addToRunTimeSelectionTable
(
    mechanicalConstitutiveLaw,
    myLaw,
    mechanicalConstitutiveLaw
);
```

Start from
[Mechanical constitutive laws](material-models/mechanical-law.md), and from the
source of `linearElastic`, or of `linearElasticMisesPlastic` for a law with
history.
