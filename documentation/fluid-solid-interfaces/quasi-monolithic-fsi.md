---
sort: 1
---

# Quasi-monolithic Newton FSI coupling: `NewtonQuasiMonolithic`

**v3.0 is not yet released: this page describes the `development` branch.**

This page is a user guide to the quasi-monolithic coupling: what it does, when
to use it, how to set up and run a case, and its limitations. Each entry is
described in full in the reference pages, which are kept with the source code:

- [`newtonQuasiMonolithicCouplingInterface`](newtonQuasiMonolithicCouplingInterface.md):
  the coupling, its `fsiProperties` entries, PETSc options and convergence
  test;
- [`newtonIcoFluid`](../fluid-models/newtonIcoFluid.md): the fluid model;
- [`nonLinGeomTotalLagVelocitySolid`](../solid-models/nonLinGeomTotalLagVelocitySolid.md)
  and [`linGeomVelocitySolid`](../solid-models/linGeomVelocitySolid.md): the
  solid models;
- [`meshMotionTotalDispSolid`](../solid-models/meshMotionTotalDispSolid.md):
  a solid model for moving the fluid mesh;
- [`decomposeParMonolithic`](../applications/decomposeParMonolithic.md): the
  decomposition utility for parallel runs.

---

## What it does

The partitioned couplings (`fixedRelaxation`, `Aitken`, `IQNILS` and the
others listed in [Fluid-solid interfaces](README.md)) solve the fluid and the
solid one after the other, and iterate between them within each time step
until the interface velocity and traction agree. `NewtonQuasiMonolithic`
instead solves the fluid velocity and pressure and the solid velocity together,
as one nonlinear system, with the PETSc SNES Newton solver. Each Newton
iteration solves

$$
\begin{bmatrix}
\mathbf{A}_{ff} & \mathbf{A}_{fs} \\
\mathbf{A}_{sf} & \mathbf{A}_{ss}
\end{bmatrix}
\begin{bmatrix}
\delta \mathbf{x}_f \\
\delta \mathbf{x}_s
\end{bmatrix}
= -
\begin{bmatrix}
\mathbf{r}_f \\
\mathbf{r}_s
\end{bmatrix}
$$

where $$\mathbf{x}_f$$ holds the fluid velocity and pressure,
$$\mathbf{x}_s$$ the solid velocity, $$\mathbf{r}_f$$ and $$\mathbf{r}_s$$ are
the fluid and solid residuals, and the off-diagonal blocks couple the interface
velocity of the solid to the fluid and the fluid traction to the solid. There
are no fluid-solid sub-iterations, so there is no added-mass instability.

The coupling is _quasi_-monolithic because the motion of the fluid mesh is not
part of the system: before each solve, the interface displacement is predicted
and the fluid mesh is moved once to it. The method follows Algorithm 2 of
Jaiman and Joshi (2022), Chapter 6.

---

## When to use it

Partitioned Dirichlet-Neumann couplings converge slowly, or need strong
under-relaxation, when the added-mass effect is strong: a solid that is light
compared with the fluid it displaces, a slender or very flexible structure, or
a fluid confined by the structure, as in blood vessels and collapsible tubes.
Use the quasi-monolithic coupling for such cases. On several tutorials it is
markedly faster than the partitioned couplings: for example, it takes about one
minute against four with IQN-ILS on `womersleyTube`, and about a sixth of the
run time of the partitioned high-order run on `mokLidDrivenCavity`.

Use a partitioned coupling instead when the case needs something the
quasi-monolithic coupling does not provide (see [Limitations](#limitations)),
for example a turbulent, compressible or multiphase fluid, a solid model other
than the velocity-based ones, or an adaptive time step.

The coupling needs:

- OpenFOAM.com: it is not built on OpenFOAM.org or foam-extend;
- solids4foam built with PETSc (see
  [Installing from source](../../installation/installFromSource.md#petsc)).
  The solver settings of the tutorials use the hypre BoomerAMG preconditioner,
  so PETSc must also be configured with hypre; without it, the `Allrun`
  scripts skip the monolithic variants.

---

## Setting up a case

Each tutorial with a quasi-monolithic variant stores its files next to the
partitioned ones, with the suffix `.monolithic`; `./Allrun monolithic` links
each of them to its base name and `./Allclean` restores the partitioned case.
Comparing a tutorial's `*.monolithic` files with their partitioned
counterparts is the quickest way to convert a case. They change the following:

| File                                     | Change                                                                                    |
| ---------------------------------------- | ----------------------------------------------------------------------------------------- |
| `constant/fsiProperties`                 | `fluidSolidInterface NewtonQuasiMonolithic`                                               |
| `constant/fluid/fluidProperties`         | `fluidModel newtonIcoFluid`, with `momentumBalanceWallPressure yes`                       |
| `constant/solid/solidProperties`         | a velocity-based solid model                                                              |
| `0/solid/U`                              | the solid velocity, the unknown of the solid model                                        |
| `0/fluid/U`, `0/fluid/p`                 | `fixedValue` velocity and `fixedGradient` pressure on the interface                       |
| `constant/fluid/dynamicMeshDict`         | the fluid mesh motion, usually by a solid model solved with PETSc SNES                    |
| `constant/fluid/solidProperties`, others | the mesh motion solid model, its material and fields                                      |
| `system/fvSolution`                      | the PETSc options of the coupled system, in a `solvers/UpU` entry                         |
| `system/fluid/fvSchemes`, `fvSolution`   | the schemes and solver settings of `newtonIcoFluid` and of the mesh motion                |
| `system/controlDict`                     | a fixed time step: `adjustTimeStep no`                                                    |

### `fsiProperties`

From the `TurekHron2006` tutorial (`constant/fsiProperties.monolithic`), whose
fluid and solid interface faces do not match:

```c++
fluidSolidInterface NewtonQuasiMonolithic;

NewtonQuasiMonolithicCoeffs
{
    // Solid and fluid interface patches
    solidPatch plate;
    fluidPatch plate;

    // The coupling starts once the flow past the cylinder has developed
    coupled         no;
    couplingStartTime 2.0;

    // Mapping data across the solid-fluid interface: AMI, as the fluid and
    // solid interface faces of the tutorial meshes do not match
    interfaceTransferMethod AMI;

    // Pass the viscous forces, as well as the pressure, from the fluid to the
    // solid interface
    passViscousStress yes;

    // Row scaling: the fluid rows times the fluid density, so that the fluid
    // and solid momentum residuals are both forces; the solid rows unscaled
    systemScaling forceBalanced;
}
```

For conformal interfaces, use `interfaceTransferMethod directMap`, and leave
out `coupled no` and `couplingStartTime` to couple from the first time step.
`systemScaling forceBalanced` is the recommended row scaling. The optional
entries, e.g. `conservativeTractionTransfer` for non-conformal interfaces and
`solidJacobian` for thin, bending structures, are described in
[Key settings](newtonQuasiMonolithicCouplingInterface.md#key-settings-fsiproperties).

### Fluid model

The fluid model must be `newtonIcoFluid`, an incompressible, laminar,
Newtonian model, with the interface pressure gradient taken from the
wall-normal momentum equation:

```c++
fluidModel    newtonIcoFluid;

newtonIcoFluidCoeffs
{
    momentumBalanceWallPressure yes;
}
```

The coupling stops if `momentumBalanceWallPressure` is not set. On the fluid
interface patch, the velocity is `fixedValue` and the pressure `fixedGradient`;
the coupling sets both values.

### Solid model

The solid model must be one of the velocity-based models, solved with PETSc
SNES:

- `nonLinearGeometryTotalLagrangianVelocity`, for finite strains and
  rotations, e.g. in `cavityFlexibleBottom`:

  ```c++
  solidModel    nonLinearGeometryTotalLagrangianVelocity;

  nonLinearGeometryTotalLagrangianVelocityCoeffs
  {
      // Velocity-proportional damping, which vanishes at steady state
      dampingCoeff [0 0 -1 0 0 0 0] 0.1;

      stabilisation
      {
          momentum
          {
              type        diffStencilLaplacian;
              scaleFactor 0.1;
          }
      }
  }
  ```

- `linearGeometryVelocity`, its small-strain variant, used by `ringAddedMass`,
  `womersleyTube` and `3dTube`.

Their unknown is the velocity `U`, so the case needs `0/solid/U`, with
`zeroGradient` on the interface; the displacement `D` follows from it. The
interface patch of `D` keeps the `solidTraction` condition of a partitioned
case, with a zero `pressure`: the coupling sets the traction.

### Fluid mesh motion

The fluid mesh is usually moved by a solid model through the
`solids4foamSolidModel` motion solver, as in `TurekHron2006`:

```c++
// constant/fluid/dynamicMeshDict
dynamicFvMesh dynamicMotionSolverFvMesh;

"solver|motionSolver" solids4foamSolidModel;

regionName fluid;
```

```c++
// constant/fluid/solidProperties
solidModel    meshMotionTotalDisplacement;

meshMotionTotalDisplacementCoeffs
{
    // Small-strain law evaluated on the current fluid mesh, i.e. the mesh of
    // the previous time step
    finiteStrain         no;

    solutionAlgorithm    PETScSNES;
}
```

The mesh motion solid model must be solved with `solutionAlgorithm PETScSNES`:
`meshMotionTotalDisplacement`, or a model formulated on the reference
configuration, such as `linearGeometryTotalDisplacement` (`ringAddedMass`,
`womersleyTube`, `3dTube`) or
`nonLinearGeometryTotalLagrangianTotalDisplacement` (`blobInTreacle`,
`cavityFlexibleBottom`, `collapsibleChannel`). It reads its material from
`constant/fluid/mechanicalProperties` and its fields `D` and `pointD` from
`0/fluid`; on the interface, `D` is `fixedDisplacement` with
`enforcePointPatchField no`. The [fluid mesh motion
section](README.md#solid-model-mesh-motion) of the fluid-solid interfaces page
describes these settings.

Velocity- or displacement-based OpenFOAM motion solvers, such as
`velocityLaplacian` and `displacementLaplacian`, also work
(`./Allrun monolithic velocityLaplacian` in `blobInTreacle`); see
[Fluid mesh motion](newtonQuasiMonolithicCouplingInterface.md#fluid-mesh-motion).

### Solver settings

The PETSc options of the coupled system are read from the `solvers/UpU` entry
of the case-level `system/fvSolution`. All the tutorials use Newton's method
with a matrix-free Jacobian (`snes_mf_operator`), LGMRES, and a `fieldsplit`
preconditioner between the fluid and solid blocks, with hypre BoomerAMG on the
fluid pressure. The block sizes of the fluid split depend on the dimension, so
copy the `UpU` entry of a tutorial with the same dimension, e.g.
`cavityFlexibleBottom` (2-D) or `3dTube` (3-D). Settings that make larger
cases faster are listed under
[PETSc options](newtonQuasiMonolithicCouplingInterface.md#petsc-options).

### Convergence controls

A time step's Newton solve converges when each block of the residual, fluid
momentum, fluid continuity and solid, is reduced by `snes_rtol` relative to its
magnitude at the start of the step (the larger of its norms at the first two
Newton iterations), or falls below a floor of `1e-7` times the largest such
magnitude of the block so far in the run. The test does not depend on
the row scaling, and a block cannot be left unconverged because another
dominates the norm. The tutorials set `snes_rtol "1e-6"`; the tolerances can
also be set per block in the `UpU` options, for example:

```c++
s4f_block_convergence_solid_rtol "1e-6";
s4f_block_convergence_solid_floor "1e-7";
```

The log prints one line per Newton iteration with the norm of each block; see
[Newton convergence test](newtonQuasiMonolithicCouplingInterface.md#newton-convergence-test)
for all the options. A Newton solve that does not converge within
`snes_max_it` iterations stops the run.

---

## Running in parallel

The fluid and solid regions can be decomposed separately, as for a partitioned
case:

```bash
decomposePar -region fluid
decomposePar -region solid
mpirun -np 4 solids4Foam -parallel
reconstructPar -region fluid
reconstructPar -region solid
```

Alternatively, `decomposeParMonolithic` decomposes the two regions as one graph,
so that a small solid region need not be spread over every rank; some ranks can
then hold cells of only one region. It reads the regions, their weights and the
interface patch pairs from a `monolithicCoeffs` sub-dictionary of
`system/decomposeParDict` (see the `ringAddedMass` tutorial's
`system/decomposeParDict.monolithic`), and replaces the two `decomposePar`
calls:

```bash
decomposeParMonolithic -force
```

---

## Tutorials

The tutorials below have a quasi-monolithic variant. Run each from its
directory, and run `./Allclean` before switching to another variant.

| Tutorial                                                                                                                                  | Command                                       | Notes                                                                                               |
| ----------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| [`ringAddedMass`](https://github.com/solids4foam/solids4foam/tree/development/tutorials/fluidSolidInteraction/ringAddedMass)               | `./Allrun monolithic [parallel]`              | Verified against the exact added-mass solution; `parallel` uses `decomposeParMonolithic`            |
| [`blobInTreacle`](https://github.com/solids4foam/solids4foam/tree/development/tutorials/fluidSolidInteraction/blobInTreacle)               | `./Allrun monolithic [parallel] [velocityLaplacian]` | `velocityLaplacian` moves the fluid mesh with the OpenFOAM motion solver                     |
| [`cavityFlexibleBottom`](../../tutorials/more-tutorials/fluid-solid-interaction/cavityFlexibleBottom.md)                                   | `./Allrun monolithic [parallel]`              |                                                                                                     |
| [`collapsibleChannel`](https://github.com/solids4foam/solids4foam/tree/development/tutorials/fluidSolidInteraction/collapsibleChannel)     | `./Allrun monolithic`                         | Serial; non-conformal (AMI) interface, conservative traction transfer, finite-difference solid block |
| [`TurekHron2006`](../../tutorials/more-tutorials/fluid-solid-interaction/TurekHron2006.md)                                                 | `./Allrun monolithic [parallel]`              | FSI3 benchmark only; non-conformal (AMI) interface                                                  |
| [`womersleyTube`](https://github.com/solids4foam/solids4foam/tree/development/tutorials/fluidSolidInteraction/womersleyTube)               | `./Allrun monolithic [parallel]`              | Compared with the exact Womersley solution                                                          |
| [`3dTube`](../../tutorials/tutorial4.md)                                                                                                   | `./Allrun monolithic`                         | Serial; 3-D pressure wave in an elastic tube                                                        |
| [`mokLidDrivenCavity`](https://github.com/solids4foam/solids4foam/tree/development/tutorials/fluidSolidInteraction/mokLidDrivenCavity)     | `./Allrun monolithic [highOrder] [parallel]` | The default on OpenFOAM.com, so plain `./Allrun` runs it; `highOrder` selects the high-order solid |

The verification drivers, in each tutorial's `verification` directory, run
their studies with the coupling: `./Allverify --monolithic` in `womersleyTube`,
`./Allverify --coupling monolithic` in `TurekHron2006` and `3dTube`, and
`./Allverify --study monolithic` and `--study nonconformal` in
`ringAddedMass`.

---

## Restarting

A run can be restarted from a written time, in serial or in parallel, and
continues as the uninterrupted run would, provided that:

- the velocity-based solid model sets `restart yes` in its coefficients from
  the start of the run, so that the old-time displacements are written; a run
  restarted without them stops with an error;
- `deltaT` is not changed: the coupling stops if it differs from that of the
  run being continued;
- each written time keeps its `uniform/blockConvergenceReferences` file, in the
  fluid time directory, which holds the run references of the convergence
  test. Without it, the restarted run warns, and its convergence decisions, and
  so its results, can differ slightly;
- a mesh motion solid model formulated on the reference configuration sets
  `restart yes`, so that its stiffness scale factor is read rather than
  recalculated.

The choice made by `solidJacobian automatic` is not written, so a restarted run
repeats its trials.

---

## Limitations

- OpenFOAM.com with PETSc only; the tutorial settings need PETSc with hypre.
- The fluid model must be `newtonIcoFluid`, and the solid model
  `nonLinearGeometryTotalLagrangianVelocity` or `linearGeometryVelocity`.
- The time step is fixed: `adjustTimeStep yes`, or a change of `deltaT` during
  the run or at a restart, stops it, and a time step whose Newton solve fails
  is not retried with a smaller one.
- Interface data are transferred by `directMap` or `AMI` only; `RBF` is not
  supported.
- The fluid mesh cannot be moved by a solid model that moves its own mesh,
  i.e. the updated Lagrangian models. With an OpenFOAM motion solver and a
  `couplingStartTime`, the fluid interface must not move before the coupling
  starts.
- The coupling sets the interface conditions itself, so it refuses
  `separatePressureTransfer` and interface conditions that would set their own
  values, e.g. a `solidTraction` with a nonzero `pressure`, a traction series
  or an under-relaxation factor.
- The matrix-free Jacobian needs boundary conditions that depend only on the
  unknowns: conditions that read stored values, such as `inletOutlet` on the
  fluid velocity, can make Newton stall; see
  [Boundary conditions and the matrix-free Jacobian](newtonQuasiMonolithicCouplingInterface.md#boundary-conditions-and-the-matrix-free-jacobian).

---

## Reference

Jaiman, R. K. and Joshi, V. (2022). _Computational Mechanics of Fluid-Structure
Interaction: Computational Methods for Coupled Fluid-Structure Analysis_.
Springer.
