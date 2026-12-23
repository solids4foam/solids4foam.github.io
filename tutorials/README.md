---
sort: 2
---

# Tutorials

## Where to start

If you already know what you want to simulate, go to
[Find a tutorial](find-a-tutorial.md), which lists cases by type of problem and helps
to choose a solver.

If you are new to solids4foam, work through these four tutorials in order. The
first three run with every supported OpenFOAM variant and a standard build of
solids4foam; the last one also needs
[PETSc](../installation/installFromSource.md#petsc).

1. **A solid:**
   [`hotSphere`](more-tutorials/solid-mechanics/thermoelasticity/hotSphere.md),
   a spherical vessel under internal pressure and heating. Its page explains the
   files of a solids4foam case one by one: the displacement and temperature
   boundary conditions, the solid model, the mechanical law and the solver
   output.
2. **A fluid:**
   [`cylinderInChannel`](more-tutorials/fluid-mechanics/cylinderInChannel.md),
   the flow past a cylinder, with vortices in its wake. It shows how a
   solids4foam fluid case differs from a standard OpenFOAM one.
3. **A fluid and a solid together:**
   [`cavityFlexibleBottom`](more-tutorials/fluid-solid-interaction/cavityFlexibleBottom.md),
   the flow over a cavity with an elastic floor, which sags by about 0.2 m before
   it settles. The `fluid` and `solid` regions each have their own files, and
   `constant/fsiProperties` couples them.
4. **The choice of coupling:**
   [`3dTube`](more-tutorials/fluid-solid-interaction/3dTube.md), a pressure pulse
   in an elastic tube. It compares the coupling methods; the choice matters here,
   as the solid is only slightly denser than the fluid.

[Running the tutorials](#running-the-tutorials-using-a-native-installation)
describes how to copy the cases and run them. For general advice on fluid-solid
interaction cases, see the
[tips in `beamInCrossFlow`](more-tutorials/fluid-solid-interaction/beamInCrossFlow.md#tips-for-fluid-solid-analyses).
To go from a CAD file to a stress result, continue with the
[workflow tutorials](workflow-tutorials/README.md).

---

## Overview

The solids4foam tutorials are organised into fluids, solids, fluid-solid
interaction and thermo-fluid-solid interaction cases, where physical phenomena
further categorise the solid tutorials:

```bash
tutorials
├── …
├── fluidSolidInteraction
│   └── …
├── fluids
│   └── …
├── solids
│   ├── beamsPlatesShells
│   ├── elastoplasticity
│   ├── fracture
│   ├── hyperelasticity
│   ├── linearElasticity
│   ├── multiMaterial
│   ├── poroelasticity
│   ├── thermoelasticity
│   └── viscoelasticity
└── thermoFluidSolidInteraction
    └── …
```

All solids4foam cases require a `physicsProperties` dictionary in the `constant`
directory, where either a `solid`, `fluid` or `fluidSolidInteraction` analysis
is specified, e.g.

```c++
//type  fluid;
type    solid;
//type  fluidSolidInteraction;
```

If a solid analysis is selected, then a `solidProperties` dictionary is required
in the constant directory; similarly, the `fluidProperties` dictionary is
required for a fluid analysis, and the `fsiProperties` dictionary for a
fluid-solid interaction analysis. These dictionaries let us specify what type of
solid, fluid or fluid-solid interaction analysis is to be performed.

### Running the Tutorials Using a Native Installation

```tip
We suggest making a backup copy of the solids4foam tutorials in case you want
to reset them. Alternatively, you can reset them with git.
```

Change the directory to the “run” directory (create the directory if needed):

```bash
> mkdir -p $FOAM_RUN && run
```

Copy the solids4foam tutorials to the run directory; note: it is assumed here
that solids4foam is installed at `$FOAM_RUN/..`:

```bash
> cp -r $FOAM_RUN/../solids4foam/tutorials .
```

All solids4foam tutorials contain `Allrun` and `Allclean` scripts. To run a
given tutorial case, navigate to its directory and execute the `Allrun` script;
for example, this can be done for the `hotSphere` tutorial with

```bash
> cd $FOAM_RUN/tutorials/solids/thermoelasticity/hotSphere
> ./Allrun
```

The tutorial results can be visualised in ParaView using one of the following
commands:

```bash
> paraFoam
> paraFoam -builtin        # OpenFOAM.com and OpenFOAM.org
> paraFoam -nativeReader   # foam-extend
> touch case.foam && paraview case.foam
```

### Running the Tutorials using a Docker Installation

If you are using the solids4foam docker image, it is not convenient to directly
open ParaView from within the image, so a workaround is to copy the tutorials to
the shared directory in the docker container `/shared`; for example, in the
OpenFOAM.com images:

```bash
> cd /shared
> cp -r /usr/lib/solids4foam/tutorials .
```

The location of solids4foam in the other images is given in the
[Docker installation guide](../installation/installWithDocker.md#using-solids4foam-within-the-container).

This `/shared` directory points directly to the `$HOME` directory on your
physical computer (or wherever you mounted it). You can now open a second
terminal (on your physical computer, NOT in the docker container) and use
ParaView installed on your _physical computer_ to view the cases in your `$HOME`
directory.

Here is an example of using ParaView on your physical computer to view cases
created in the docker container:

- In the Docker terminal

```bash
> cd /shared
> cp -r /usr/lib/solids4foam/tutorials .
> cd tutorials/solids/thermoelasticity/hotSphere
> ./Allrun
```

- In the terminal on your physical computer

```bash
> cd ~/tutorials/solids/thermoelasticity/hotSphere
> touch case.foam && paraview case.foam
> # or paraFoam
> # or paraFoam -builtin
```

---

## Tutorial Guides

A label in brackets, such as _OpenFOAM.com only_, marks a tutorial that does not
run with every supported OpenFOAM variant; one without a label runs with
OpenFOAM.com, OpenFOAM.org and foam-extend. Some tutorials also need PETSc or
other software, as their pages describe. If something is missing, the `Allrun`
script normally says so and stops.

{% include list.liquid all=true %}
