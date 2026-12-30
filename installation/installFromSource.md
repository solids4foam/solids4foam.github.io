---
sort: 1
---

# Installing solids4foam from Source

---

## Quickstart

Source a [supported version of OpenFOAM](#supported-versions-of-openfoamfoam),
then download, build and test solids4foam-v2.4:

```bash
git clone --branch v2.4 https://github.com/solids4foam/solids4foam.git
cd solids4foam && S4F_UNITY_BUILD=1 ./Allwmake -j && cd tutorials && ./Alltest
```

The `-j` flag instructs `Allwmake` to use all available cores.

```note
`S4F_UNITY_BUILD=1` enables a Unity build, which groups source files into
 generated compilation units. This reduces repeated parsing of OpenFOAM headers
 and can shorten clean build times, while producing the same library. Unset the
 variable to use a conventional build. Unity builds are best for from-scratch
 builds, such as in continuous integration, container images, or after a
 `wclean`. They are less suitable for day-to-day library development because
 changing one source rebuilds its entire bucket. For details, see
 [`src/solids4FoamModels/README.md`](https://github.com/solids4foam/solids4foam/blob/development/src/solids4FoamModels/README.md).
```

Similarly, the latest  the `development` branch can be downloaded and compiled
 with

```bash
git clone --branch development https://github.com/solids4foam/solids4foam.git
cd solids4foam && S4F_UNITY_BUILD=1 ./Allwmake -j && cd tutorials && ./Alltest
```

---

## Detailed Installation Guide

---

### Supported Versions of OpenFOAM/foam

solids4foam requires a working version of OpenFOAM or foam-extend. Currently,
the following OpenFOAM versions are supported:

| solids4foam version | OpenFOAM/foam version            |
| ------------------- | -------------------------------- |
| solids4foam-v2.4    | foam-extend-4.1                  |
|                     | OpenFOAM-v2312 -> OpenFOAM-v2606 |
|                     | OpenFOAM-9                       |
| -------             | --------                         |
| solids4foam-v2.3    | foam-extend-4.1                  |
|                     | OpenFOAM-v2312 -> OpenFOAM-v2512 |
|                     | OpenFOAM-9                       |
| -------             | --------                         |
| solids4foam-v2.2    | foam-extend-4.1                  |
|                     | OpenFOAM-v2012 -> OpenFOAM-v2412 |
|                     | OpenFOAM-9                       |
| -------             | --------                         |
| solids4foam-v2.1    | foam-extend-4.1                  |
|                     | OpenFOAM-v2012 -> OpenFOAM-v2312 |
|                     | OpenFOAM-9                       |
| -------             | --------                         |
| solids4foam-v2.0    | foam-extend-4.1                  |
|                     | OpenFOAM-v2012                   |
|                     | OpenFOAM-9                       |
| -------             | --------                         |
| solids4foam-v1.\*   | foam-extend-4.0                  |
|                     | foam-extend-4.1                  |
|                     | OpenFOAM-v1812                   |
|                     | OpenFOAM-v1912                   |
|                     | OpenFOAM-7                       |
| -------             | --------                         |
|                     |                                  |
| -------             | --------                         |
| development         | foam-extend-4.1                  |
|                     | OpenFOAM-v2312 -> OpenFOAM-v2606 |
|                     | OpenFOAM-9                       |

For foam-extend-4.1, see [below](#foam-extend-41-revisions) which revisions are
supported.

solids4foam is primarily developed using the OpenFOAM.com variant of OpenFOAM
 (i.e., OpenFOAM-v2512); consequently, this is the recommended variant for using
 solids4foam.

#### foam-extend-4.1 revisions

The foam-extend-4.1 sources changed after the release, but the version number
did not. solids4foam supports two revisions:

| foam-extend-4.1 revision                  | Git reference                      |
| ----------------------------------------- | ---------------------------------- |
| `v4.1` release (October 2019)             | tag `v4.1` (`76ec96ae2dcb`)        |
| Latest `master` (July 2021)               | `70b064d0f`                        |

The automatic tests of solids4foam and its Docker images use the `v4.1` release.
The latest `master` is tested by hand only.

Both revisions need changes to a few foam-extend files, and these are not the same
for each solids4foam version: see the next section.

To see which revision you have, run `git rev-parse HEAD` in the foam-extend
directory. For a source tree without git, source foam-extend and run:

```bash
grep -c "meshObjectBase::allDelete" $FOAM_SRC/foam/meshes/polyMesh/polyMesh.C
```

It prints `0` for the release, and `1` for the latest `master` and the other
revisions since 20 March 2020.

### Optional fixes for the OpenFOAM installation

The solids4foam `Allwmake` script can optionally ask you to fix files in the main
 OpenFOAM/foam installation; by default, these checks are **not** performed. To
 enable these checks, set the `S4F_NO_FILE_FIXES` environmental variable to `0`
 before running the Allwmake script when [building solids4foam](#building-solids4foam),
 e.g.

```bash
export S4F_NO_FILE_FIXES=0 && ./Allwmake -j
```

To make these fixes, follow the instructions from the `Allwmake` script when
[building solids4foam](#building-solids4foam).

The fixes depend on the solids4foam version, so read the page of the version that
you build:

- [Optional fixes for solids4foam-v2.4](https://github.com/solids4foam/solids4foam/blob/v2.4/optionalFixes/README.md)
- [Optional fixes for the `development` branch](https://github.com/solids4foam/solids4foam/blob/development/optionalFixes/README.md)

For foam-extend-4.1, the main difference is the `meshObjectBase.H` fix:

- **solids4foam-v2.4** asks for it with both foam-extend-4.1 revisions.
- **The `development` branch**, from which v3.0 will be released, asks for it with
  the `v4.1` release of foam-extend only. Without the fix, cases in which the mesh
  topology changes, such as the `crackingBeams` tutorial, can stop with a
  segmentation fault there. Do not use the fix with the latest `master` of
  foam-extend-4.1: if you made it for solids4foam-v2.4, restore the original file
  and rebuild foam-extend.

With the latest `master` of foam-extend-4.1 and without this fix, the
`solids4Foam` solver of `development` ends normally, but some utilities of
foam-extend itself, such as `sample`, end with a segmentation fault after they print `End` and write
their results. A tutorial that uses them, such as `pressurisedCylinder`, then
reports an error. If the log of the utility contains `End`, its results are
complete and the error can be ignored.

---

### Dependencies

```tip
These dependencies are optional. You can skip them if you want to get up and
 running quickly.
```

Beyond a working version of OpenFOAM or foam-extend, solids4foam does not have
any **mandatory** dependencies; however, several **optional** dependencies are
required to use the complete set of functionalities:

| Dependency | Functionality Provided                                           |
| ---------- | ---------------------------------------------------------------- |
| Eigen      | Block-coupled cell-centred and vertex-centred solid models       |
|            | linear solvers.                                                  |
| PETSc      | Jacobian-free Newton-Krylov physics models.                      |
| gfortran   | Abaqus UMAT mechanical law interface.                            |
| cfmesh     | Some tutorials use cfmesh for creating the meshes.               |
| gnuplot    | Some tutorials use Gnuplot to generate graphs after running the  |
|            | solver.                                                          |

#### Eigen

Before building solids4foam, the `EIGEN_DIR` environment variable can be set to
the local Eigen installation location. If `EIGEN_DIR` is not set, then
solids4foam will download a local copy of Eigen.

If you would **not** like solids4foam to use Eigen (e.g. due to version
conflicts when using preCICE), set the `S4F_NO_USE_EIGEN` environment variable,
e.g. add the following to your bashrc

```bash
export S4F_NO_USE_EIGEN=1
```

#### PETSc

The binaries for PETSc can be installed on Ubuntu with

```bash
sudo apt install petsc-dev
```

Or, on macOS with

```bash
brew install petsc
```

Alternatively, and more generally, PETSc can be installed following the
instructions at [https://petsc.org/release/](https://petsc.org/release/).

Once PETSC has been installed, the `PETSC_DIR` environment variable should be
set to the installation location; this allows solids4foam to use it. If the
`PETSC_DIR` environment variable is not set, then solids4foam will not use PETSc
and functionalities that require PETSc will be disabled. For example, on Ubuntu
you can do this with:

```bash
export PETSC_DIR=/lib/petsc
```

Or, if using homebrew, on macOS (you may need to update the version number)

```bash
export PETSC_DIR=/opt/homebrew/Cellar/petsc/3.17.2
```

```tip
Add the export PETSC_DIR statement to your ~/.bashrc file to set this variable
 for new terminal sessions automatically.
```

solids4foam requires PETSc 3.15 or newer. To use the complete PETSc-supported
functionality, PETSc should also be configured with MUMPS and HYPRE. When
building PETSc from source, configure it with `--download-mumps` and
`--download-hypre` (and their dependencies).

````warning
Some package-managed PETSc installations do not include MUMPS and HYPRE. If
 you choose to use such an installation, set `S4F_ALLOW_INCOMPLETE_PETSC=1`
 when building solids4foam:

```bash
S4F_ALLOW_INCOMPLETE_PETSC=1 ./Allwmake -j
```

This allows solids4foam to compile, but some PETSc tutorials and solver
 configurations may fail. Configure PETSc with MUMPS and HYPRE for complete
 functionality.
````

#### gfortran

gfortran can be installed on Ubuntu with:

```bash
sudo apt-get install gfortran
```

Or, on macOS with

```bash
brew install gcc
```

```warning
If the GCC compilers were used to compile OpenFOAM or foam-extend, then a
 compatible version of gfortran should be installed. For example, gfortran-7
 should be used with gcc-7.
```

solids4foam will use gfortran if the `gfortran` executable is found in the
`$PATH`; if not, solids4foam will disable functionalities that require gfortran.

#### cfmesh

A small number of tutorials require the `cartesianMesh` utility from cfmesh. If
the `cartesianMesh` executable is not found within the `$PATH` then the `Allrun`
script within these tutorials will exit.

```tip
- **foam-extend**: cfmesh is included in foam-extend.
- **OpenFOAM.com (OpenCFD/ESI version)**: cfmesh is provided as an optional
   submodule: see [https://develop.openfoam.com/Community/integration-cfmesh](https://develop.openfoam.com/Community/integration-cfmesh).
- **OpenFOAM.org (Foundation version)**: the free version of cfmesh is currently
   not compatible with OpenFOAM.org.
```

```note
Some cfMesh source builds on macOS may fail with `fatal error: 'omp.h' file not
 found`. Apple Clang does not include OpenMP by default, so cfMesh can expose an
 incomplete OpenMP configuration not detected while building OpenFOAM.

If OpenMP is not required, build cfMesh without it; this is sufficient for the
 solids4foam tutorials that require the `cartesianMesh` utility:

~~~bash
wmake -no-openmp libso meshLibrary && \\
wmake -no-openmp -all executables && \\
wmake -no-openmp -all utilities
~~~

Alternatively, configure the compiler to find both `omp.h` and a matching
 OpenMP runtime library. Homebrew `libomp` is one possible option.
```

#### gnuplot

gnuplot can be installed on Ubuntu with:

```bash
sudo apt-get install gnuplot
```

Or, on macOS with

```bash
brew install gnuplot
```

---

### Downloading the solids4foam Source Code

The solids4foam directory can be downloaded to any reasonable location on your
computer; we suggest placing it in `$FOAM_RUN/..`.

#### Archive file

solids4foam-v2.4 can be downloaded as an archive file:

- [solids4foam-v2.4.zip](https://github.com/solids4foam/solids4foam/archive/refs/tags/v2.4.zip):
  extracted with `unzip v2.4.zip`
- [solids4foam-v2.4.tar.gz](https://github.com/solids4foam/solids4foam/archive/refs/tags/v2.4.tar.gz):
  extracted with `tar xzf v2.4.tar.gz`

#### Git repository: v2.4

`solids4foam-v2.4` can be downloaded using

```bash
git clone --branch v2.4 https://github.com/solids4foam/solids4foam.git
```

#### Git repository: latest development branch

The latest nightly build development branch can be downloaded with

```bash
git clone --branch development git@github.com:solids4foam/solids4foam.git
```

---

### Building solids4foam

Before building solids4foam, a compatible version of OpenFOAM or foam-extend
should be sourced: see the [table above](#supported-versions-of-openfoamfoam). To
build solids4foam, enter the solids4foam directory and execute the included
Allwmake script, e.g.

```bash
cd solids4foam
./Allwmake -j 2>&1 | tee log.Allwmake
```

Depending on your hardware, you can expect this build to last about 5 minutes.

If solids4foam is built successfully, you will be presented with the following
message:

```bash
There were no build errors: enjoy solids4foam!
To test the installation, run:
    > cd tutorials && ./Alltest
```

If the build encounters errors, you will receive the following message:

```bash
** BUILD ERROR **"
There were build errors in the following logs:
<LIST OF COMPILATION ERRORS>

Please examine these logs for additional details
```

You can examine the source of the errors in the `log.Allwmake` file within the
solids4foam parent directory. Additionally, please search
[https://www.cfd-online.com/Forums/openfoam-cc-toolkits-fluid-structure-interaction/](https://www.cfd-online.com/Forums/openfoam-cc-toolkits-fluid-structure-interaction/)
for similar errors. If you cannot find a resolution, please create a new thread
at
[https://www.cfd-online.com/Forums/openfoam-cc-toolkits-fluid-structure-interaction/](https://www.cfd-online.com/Forums/openfoam-cc-toolkits-fluid-structure-interaction/).
Alternatively, if you believe you have encountered a bug, please create a new
issue at
[https://github.com/solids4foam/solids4foam/issues](https://github.com/solids4foam/solids4foam/issues).

---

### Testing the Installation

As instructed, after a successful build, you can test the tutorials using the
following commands, executed from the solids4foam parent directory.

```bash
cd tutorials && ./Alltest
```

If the tests pass, you will receive the message:

```bash
All tests passed: enjoy solids4foam.
```

This means your solids4foam installation is working as expected.

If any of the tests fail, you will receive the message:

```bash
The solids4Foam solver failed in the following cases:
<LIST OF FAILING TUTORIALS>
```

or if the errors do not come from the solids4foam calls but elsewhere

```bash
The following commands failed:
<LIST OF FAILING COMMANDS AND TUTORIALS>
```

You can expect these _smoke-test_ tests to last a few minutes.
These _smoke tests_ just check that all cases can be solved for one time-step
 or iteration without an error; however, the values of the results are not
 checked. Since version `v2.3`, solids4foam contains an additional `Alltest-regression`
 script which performs basic regression testing; that is, it compares the
 predictions for a number of tutorials against stored reference values. These
 regression tests can be formed with

```bash
cd tutorials && ./Alltest-regression
```

---

## What Next?

Please see the [tutorial guide](../tutorials/README.md).
