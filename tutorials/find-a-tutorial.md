---
sort: 1
---

# Find a tutorial

Find the kind of problem that you want to solve, run the tutorial, then adapt it
to your own. If solids4foam is new to you, begin with
[Where to start](README.md#where-to-start).

- **Runs with:** "all" means OpenFOAM.com, OpenFOAM.org and foam-extend. PETSc is
  given where the default run needs it.
- **Time:** the default `./Allrun` on one core of an Apple M1 Ultra, unless another
  machine is given. A time with an asterisk is from the page of the tutorial, which
  does not name the machine. No entry means that no time is recorded.

---

## Solids

| I want to simulate | Tutorial | Solid model | Runs with | Time |
| --- | --- | --- | --- | --- |
| Small deformation, with an exact solution to compare | [`plateHole`](more-tutorials/solid-mechanics/linearElasticity/plateHole.md) | Small strain, segregated | all | 1 s |
| Bending of a slender part | [`cantilever2d`](more-tutorials/solid-mechanics/linearElasticity/cantilever2d.md) | Small strain, Newton-Krylov | all, PETSc | 1 s |
| Rubber-like material, large strain | [`cooksMembrane`](more-tutorials/solid-mechanics/hyperelasticity/cooksMembrane.md) | Total Lagrangian, segregated | all | a few s* |
| Large vibration | [`cantileverVibration`](more-tutorials/solid-mechanics/hyperelasticity/cantileverVibration.md) | Total Lagrangian, Newton-Krylov | all, PETSc | |
| Metal plasticity | [`neckingBar`](more-tutorials/solid-mechanics/elastoplasticity/neckingBar.md) | Updated Lagrangian | all | |
| Impact | [`impactBar`](more-tutorials/solid-mechanics/elastoplasticity/impactBar.md) | Updated Lagrangian | not OpenFOAM.org | |
| Ductile damage | [`notchedBarLemaitre`](more-tutorials/solid-mechanics/fracture/notchedBarLemaitre.md) | Updated Lagrangian | all | 15 min* |
| Crack growth, phase field | [`flatNotchedBarPhaseField`](more-tutorials/solid-mechanics/fracture/flatNotchedBarPhaseField.md) | Updated Lagrangian | all | 30 min* |
| Crack growth, cohesive zone | [`crackingPlateHole`](more-tutorials/solid-mechanics/fracture/crackingPlateHole.md) | Small strain | foam-extend | |
| Contact with a rigid tool | [`rigidCylinderContactBrick`](more-tutorials/solid-mechanics/linearElasticity/rigidCylinderContactBrick.md) | Small strain | all | |
| Contact with friction | [`slidingFrictionBall`](more-tutorials/solid-mechanics/linearElasticity/slidingFrictionBall.md) | Small strain | not OpenFOAM.org | |
| Contact at large strain | [`twistingHemisphere`](more-tutorials/solid-mechanics/hyperelasticity/twistingHemisphere.md) | Updated Lagrangian | foam-extend | 8 min* |
| Several materials in one part | [`layeredPipe`](more-tutorials/solid-mechanics/multiMaterial/layeredPipe.md) | Small strain | all | 1 s |
| Thermal stress | [`hotSphere`](more-tutorials/solid-mechanics/thermoelasticity/hotSphere.md) | Thermal, small strain | all | 1 min |
| Stress relaxation | [`viscoTube`](more-tutorials/solid-mechanics/viscoelasticity/viscoTube.md) | Small strain | all | 1 s |
| Soil with pore water | [`stripFooting`](more-tutorials/solid-mechanics/poroelasticity/stripFooting.md) | Poroelastic, small strain | all | 1.5 min |
| Thin plates | [`squarePlate`](more-tutorials/solid-mechanics/beamsPlatesShells/squarePlate.md) | Kirchhoff plate | OpenFOAM.com | |
| Arteries | [`ratCarotid`](more-tutorials/solid-mechanics/hyperelasticity/ratCarotid.md) | Total Lagrangian, with pressure | all, PETSc | 20 s |
| Contracting heart muscle | [`LandEtAl2015/problem3`](more-tutorials/solid-mechanics/hyperelasticity/LandEtAl2015Problem3.md) | Total Lagrangian | OpenFOAM.com, PETSc | |

For slender beams and cables, see
[beamFoam](../sister-repositories/beamFoam/README.md).

---

## Fluid-solid interaction

| I want to simulate | Tutorial | Coupling | Runs with | Time |
| --- | --- | --- | --- | --- |
| A simple first case | [`cavityFlexibleBottom`](more-tutorials/fluid-solid-interaction/cavityFlexibleBottom.md) | Aitken | all | 30 s |
| Pressure waves in a soft tube | [`3dTube`](more-tutorials/fluid-solid-interaction/3dTube.md) | Robin-Neumann | all, PETSc | |
| Flow-induced vibration, with published results | [`TurekHron2006`](more-tutorials/fluid-solid-interaction/TurekHron2006.md) | IQN-ILS | OpenFOAM.com, PETSc (short runs only with OpenFOAM.org) | 2.2 h |
| A very thin, flexible membrane | [`mokLidDrivenCavity`](more-tutorials/fluid-solid-interaction/mokLidDrivenCavity.md) | Quasi-monolithic | not foam-extend, PETSc | 1.5 min* |
| A free surface hitting a flexible wall | [`flexibleDamBreak`](more-tutorials/fluid-solid-interaction/flexibleDamBreak.md) | Aitken | all | |
| Blood flow in an artery | [`cerebralAneurysm`](more-tutorials/fluid-solid-interaction/cerebralAneurysm.md) | Robin-Neumann | not foam-extend, PETSc | 1.8 h on 8 cores |
| Arteries that are already under pressure | [`pulmonaryArteries`](more-tutorials/fluid-solid-interaction/pulmonaryArteries.md) | Robin-Neumann | not foam-extend, PETSc | 10 h on 16 cores (AMD EPYC 9684X) |
| Wind on a membrane roof | [`membraneRoof`](more-tutorials/fluid-solid-interaction/membraneRoof.md) | IQN-ILS | OpenFOAM.com, PETSc | |
| A solid that moves through a fixed fluid mesh | [`immersedHronTurekFsi2`](more-tutorials/fluid-mechanics/immersedBoundary/immersedHronTurekFsi2.md) | IQN-ILS, immersed boundary | OpenFOAM.com, PETSc | |
| Fluid loads on a solid, when its motion does not change the flow | [`oneWayCavity`](more-tutorials/fluid-solid-interaction/oneWayCavity.md) | One-way | all | |

---

## Heat transfer between a fluid and a solid

| I want to simulate | Tutorial | Solid model | Runs with |
| --- | --- | --- | --- |
| Temperature only | [`thermalCavity`](more-tutorials/thermo-fluid-solid-interaction/thermalCavity.md) | Heat equation | all |
| Temperature and thermal stress | [`hotTJunction`](more-tutorials/thermo-fluid-solid-interaction/hotTJunction.md) | Thermal, small strain | not OpenFOAM.org |

---

## Fluids

| I want to simulate | Tutorial | Fluid model | Runs with | Time |
| --- | --- | --- | --- | --- |
| Flow past an obstacle | [`cylinderInChannel`](more-tutorials/fluid-mechanics/cylinderInChannel.md) | `pimpleFluid` | all | |
| Flow with an exact solution to compare | [`kovasznayFlow`](more-tutorials/fluid-mechanics/kovasznayFlow.md) | `newtonIcoFluid` | OpenFOAM.com, PETSc | |
| A moving body in a fixed mesh | [`heartValveInDuct`](more-tutorials/fluid-mechanics/immersedBoundary/heartValveInDuct.md) | `pimpleFluid`, immersed boundary | OpenFOAM.com | |
| An artery outlet joined to a circulation model | [`pipeWindkessel`](more-tutorials/fluid-mechanics/circulationModels/pipeWindkessel.md) | `pimpleFluid` | OpenFOAM.com | 1 min* |

---

## Choose a solid model

First decide how much the solid deforms. Set `solidModel` in
`constant/solidProperties`:

| The solid | `solidModel` |
| --- | --- |
| Deforms and rotates very little, such as most metal parts in service | `linearGeometryTotalDisplacement` |
| Deforms or rotates a lot, such as rubber and soft tissue | `nonLinearGeometryTotalLagrangianTotalDisplacement` |
| Is a metal at large plastic strain | `nonLinearGeometryUpdatedLagrangian`, as in the tutorials above |

Then choose how to solve it, with `solutionAlgorithm`:

- **`implicitSegregated`** needs no extra library and little memory. It is slow for
  slender parts in bending.
- **`PETScSNES`**, a Newton-Krylov solver, needs PETSc. In `cantilever2d` it takes
  1 s, and the segregated solver 123 s. For compact parts and transient cases, the
  segregated solver can be as fast.

For nearly incompressible materials, `solvePressure yes` also solves for the
pressure: run `./Allrun petscSnesPressure` in the hyperelastic `cooksMembrane`.
[Solid models](../documentation/solid-models/README.md) describes all the models.

---

## Choose a fluid-solid coupling

What matters most is how strongly the fluid resists the motion of the solid (the
added mass). Set `fluidSolidInterface` in `constant/fsiProperties`; the Robin-Neumann
coupling also needs the `elasticWallPressure` and `elasticWallVelocity` conditions
on the fluid interface, as in
[`3dTube`](more-tutorials/fluid-solid-interaction/3dTube.md):

| The solid | Coupling to try | Needs |
| --- | --- | --- |
| Moves so little that the flow does not change | `oneWayCoupling` | |
| Is heavy or stiff compared with the fluid | `Aitken` or `IQNILS` | |
| Is about as dense as the fluid, or lighter, or encloses it, such as an artery | Robin-Neumann: `fixedRelaxation`, with special conditions on the fluid interface | |
| Is as above, or very thin and flexible | `NewtonQuasiMonolithic` | OpenFOAM.com, PETSc with hypre |

[`womersleyTube`](more-tutorials/fluid-solid-interaction/womersleyTube.md), a pulse
in an elastic tube, runs with three of them: about 4 min with `IQNILS`, 2 min with
Robin-Neumann and 1 min with `NewtonQuasiMonolithic`\*.

See [coupling schemes](../documentation/fluid-solid-interfaces/README.md) for all the
schemes, and the
[quasi-monolithic guide](../documentation/fluid-solid-interfaces/quasi-monolithic-fsi.md)
to set up that coupling.

---

These are selected cases: the [tutorials page](README.md#tutorial-guides) lists all of
them.
