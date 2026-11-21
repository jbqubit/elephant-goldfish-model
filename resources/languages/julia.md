# Julia Language Profile

The [preflight](../preflight.md) sends every EGM skill here when the
repository contains Julia code. Follow [Preflight](#preflight) first. The
shared sections apply to every skill; the last section adds notes for each
skill. Where this profile and a skill disagree about Julia specifics, follow
this profile.

## Recognize

*   **Source**: files ending in `.jl`. A `.jl` file whose first line is
    `### A Pluto.jl notebook ###` is a notebook; treat it as an example, not as
    package source.
*   **Project file**: `JuliaProject.toml`, or `Project.toml` when no
    `JuliaProject.toml` is beside it (Julia prefers `JuliaProject.toml`).
    Other tools also use the name `Project.toml`, so treat one as Julia's only
    if it has a `uuid`, a `[deps]` table whose values are UUIDs, or
    `julia = ...` under `[compat]`. Its `name` is the package name.
*   **Lockfiles and metadata**: `Manifest.toml`, `JuliaManifest.toml`,
    `Manifest-v*.toml`, and `Artifacts.toml`. Treat them as configuration,
    never as source or interface.

## Preflight

[EatMe.jl](https://github.com/brittonlab/EatMe.jl) loads a Julia package and
writes two files beside its project file: `EatMe.jl.md`, the map (public
interface, methods added to other packages' functions, invariants, side
effects, and tests), and `EatMe.jl.index.md` (internal types and every
internal method, by file). Each description is labeled by its source. EGM
relies on them as the map of each Julia package; the text rules in the rest
of this profile are for checking them and for working without them.

1.  **Find the packages.** Each Julia project file (see
    [Recognize](#recognize)) with both a `name` and a `uuid` is a package.
    Environments such as `docs/`, `test/`, and `benchmark/` have no `uuid`;
    skip them.
2.  **Find EatMe.** Use the folder named by the `EATME_JL` environment
    variable. If it is unset or has no `scripts/eatme`, explain that it must
    point to an EatMe checkout (for example `export EATME_JL=/path/to/EatMe.jl`).
    If the user supplies a path, use it for the session. Otherwise continue with
    the text rules below and say the package map was built without EatMe.
3.  **Establish readiness.** Resolve the output map and its matching index once
    per package. Default to `EatMe.jl.md`; apply any user- or repository-requested
    artifact prefix to both files and their `.status.json` companion. Run
    `$EATME_JL/scripts/eatme check <package> --json --output <map>`, passing every
    applicable literal package-relative exclusion as `--exclude <path>`.
    **Read only `status-for-egm`.** All other status-file fields are private to EatMe.

    | Token | Meaning and required action |
    | --- | --- |
    | `eatme-state-ready` | EatMe has established source freshness, artifact integrity, and compliance with its declared coverage and claim-review policy. Use the map and index within their declared scope without further EatMe verification. This does not certify package correctness, passing tests, or scientific validity. |
    | `eatme-state-partial` | Do not consume the outputs. Ask EatMe to complete its work, then check again. |
    | `eatme-state-stale` | Do not consume the outputs. Ask EatMe to refresh them, then check again. |
    | `eatme-state-invalid` | Do not consume the outputs. Ask EatMe to repair or regenerate them, then check again. |
    | `eatme-state-unknown` | Do not consume the outputs. Ask EatMe to establish readiness, then check again. |

    Only `eatme-state-ready` permits consumption. Do not infer readiness from
    Markdown or EatMe's internal metadata. Hand non-ready work to EatMe's
    `$EATME_JL/prompts/run.md` procedure with the chosen output and exclusions;
    the consumer does not inspect internal completion bookkeeping. Check again
    after EatMe finishes. Do not fall back to a partial or stale map.
    Ask before loading a package unless already authorized. Before sending source
    excerpts, identify the configured endpoint and fallback and obtain authorization
    for each destination unless already given. Static scan exclusions do not
    constrain code executed by a loaded package. Resolve glob exclusions to literal
    paths without inspecting excluded contents.
4.  **Read ready outputs.** Search the selected map by heading (`## ` for sections,
    `` ### `name` `` for a public name) before reading the package's source, and
    look up relevant files in its matching index. Preserve the map's claim attribution
    and declared scope. EGM verifies additional claims it introduces rather than
    repeating EatMe's readiness checks. Both files are generated output: never
    treat them as source, and do not edit them.
5.  **For helpers.** List this profile and each package's selected map and index
    paths in the preflight's Helpers step.

## Layout

| Path | Role |
| --- | --- |
| `src/<Name>.jl` | Entry point. Defines `module <Name>`, its `include`s, and its `export` and `public` names. `<Name>` comes from the project file, not from the folder name `src`. |
| `src/**/*.jl` | Files `include`d into a module. A folder is not a module. |
| `ext/` | Package extensions. `[weakdeps]` lists the optional packages; `[extensions]` maps each extension to the packages that load it. |
| `test/` | Tests (see [Tests](#tests)). |
| `docs/make.jl`, `docs/src/` | Documenter build script and documentation pages. |
| `benchmark/` | Benchmarks. |
| `lib/<Sub>/Project.toml` | A subpackage in a monorepo, with its own entry point and tests. |

## Tests

*   Tests live in `test/` (singular). `test/runtests.jl` is the entry point and
    `include`s the other test files; `@testset` blocks group the tests.
*   Test-only dependencies are listed under `[extras]` and `[targets]` in the
    project file, in `test/Project.toml`, or in both; read both.
*   Command, run from the folder of the nearest project file:
    `julia --project=. -e 'using Pkg; Pkg.test()'`. Coverage:
    `Pkg.test(coverage=true)`.
*   Record the command; do not run it unless the user asks. `Pkg.test()`
    writes a `Manifest.toml` into a project that lacks one.
*   Treat `test/` as a test-only directory, like `tests/` in other languages.
    This rule applies to Julia projects only.

## Dependencies

*   The project file lists direct dependencies under `[deps]`, optional ones
    under `[weakdeps]` (loaded through `[extensions]`), and test-only ones as
    described in [Tests](#tests). Reading these needs no Julia.
*   The full resolved list, including indirect dependencies, comes from
    `Pkg.status(mode = Pkg.PKGMODE_MANIFEST)` or `Pkg.dependencies()` run in a
    temporary environment; `EatMe.jl.md` lists it under Dependencies.
    Resolving the project's own environment writes a `Manifest.toml`. The resolved list
    contains neither optional nor test-only dependencies.

## Definitions and Search

*   **Definitions**: `module`, `function`, `macro`, `struct`,
    `mutable struct`, `abstract type`, `primitive type`, `const`, `@enum`,
    `@kwdef struct`, and one-line methods such as `area(c::Circle) = pi * c.r^2`.
*   **Functions are method tables.** One function can have methods in many
    files and modules. To find all of `f`, search for `function f(`, for lines
    starting with `f(` that contain ` = `, and for qualified definitions such
    as `function Base.f(` and `Base.f(`. Check every method's argument types
    before saying a method exists or is missing.
*   **Counting methods**: text search finds where methods are defined, not
    how many exist. A definition with optional positional arguments, such as
    `f(x, tol=1e-8)`, creates one method per number of arguments; keyword
    arguments add a hidden entry point; and every `struct` gets default
    constructors. Do not state a method count from text search alone; read
    the signatures, or take the count from `EatMe.jl.md`.
*   **Imports**: `using M`, `using M: a, b`, `import M: f` (needed to add
    methods to `f` without qualifying it), and `include("path.jl")`, which
    pastes a file into the current module.
*   **Splitting long files**: split at top-level `function`, `macro`,
    `struct`, `abstract type`, and `module` lines, and keep each docstring
    with the definition below it.

## Interface

*   **Public names** are those listed in `export` or, from Julia 1.11, in
    `public` inside the module that owns them, usually in `src/<Name>.jl`.
    Before calling a name in an `include`d file public, check the owning
    module's `export` and `public` lines.
*   **Re-exports**: a module can export a function it imported from a
    dependency, such as `CommonSolve.solve`. The name is part of the
    interface, but the contract lists only the methods this package adds and
    names the package that owns the function.
*   **Methods added to other modules' functions** (for example
    `Base.show(io::IO, x::T)` or `Base.getindex`) are part of the contract.
    List them by function and argument types. This includes methods added to
    another module's internal functions, such as
    `Base.replace_in_print_matrix`; mark those as extending an internal API,
    because the owning module can change it without notice. Text search
    cannot tell whether such a function is public; `EatMe.jl.md` marks it.
    Adding methods to another
    module's function for another module's types is type piracy; report it.
*   **Abstract types** often define informal interfaces (subtypes must
    implement certain functions). Record such a rule as an invariant only when
    the code or a docstring states it.
*   **Breaking changes**: removing or renaming an exported or public name,
    removing a method, or narrowing argument types breaks users. Under
    semantic versioning that needs a new major version, or a new minor
    version before 1.0.

## Documentation as Evidence

Docstrings (string literals directly above a definition, or `@doc`),
Documenter pages under `docs/src/`, and `README.md` describe intent. Use them
as evidence, but the code wins when they disagree; report the disagreement
instead of repeating the claim. `jldoctest` blocks are examples that
Documenter runs.

## Environment Safety

*   Do not create or edit `Project.toml`, `JuliaProject.toml`, or any
    manifest anywhere in the source tree.
*   Do not run `Pkg` commands that change an environment (`add`, `rm`,
    `update`, `develop`, `compat`, `instantiate`, `resolve`) in the project's
    environment.
*   For experiments, use a temporary environment outside the tree:
    `Pkg.activate(; temp=true)` or `julia --project=$(mktemp -d)`.

## Verification Tools

Prefer what ships with Julia:

| Purpose | Built-in tool |
| --- | --- |
| Unit tests | `Test`, run with `Pkg.test()` |
| Coverage | `Pkg.test(coverage=true)` or `julia --code-coverage` |
| Build | `Pkg.precompile()` |
| Performance | `@time`, `@allocated`, and the `Profile` standard library (`@profile`, `Profile.Allocs`) |
| Type stability | `@code_warntype` from `InteractiveUtils` |
| Logging | `Logging` (`@info`, `@debug`) |

Name a third-party tool (for example Aqua.jl, JET.jl, BenchmarkTools.jl, or
Documenter.jl) only when the project already depends on it, as shown by its
project file, `test/Project.toml`, or `docs/Project.toml`.

## Skill Notes

### egm-bootstrap

*   Count `.jl` as a source extension and keep Julia project files with the
    other manifests.
*   **One contract per package.** A Julia package is one component, because
    a folder is not a module. Leave the package's `src/` subfolders, `test/`,
    and `ext/` out of the documentation plan, and write a single
    `target_filename` in the package folder with the Component Package
    template. When the repository holds several packages, the root blueprint
    links to each package's contract.
*   **Build it from `EatMe.jl.md`.** Overview: from its Overview. Interface:
    each public name with a one-line description and a `[file:symbol]`
    citation taken from its location, each package extension with the
    packages that load it, and a link to `EatMe.jl.md` for methods and
    signatures. Invariants and Side Effects: items labeled *doc*, *doc\**,
    *owner*, *comment*, *test*, or *reflection*, plus *inferred* items with their
    attribution preserved. Verify any additional claims EGM introduces. Verification: the [Tests](#tests) command
    from the package's project file.
*   Without `EatMe.jl.md`, build the same contract from the text rules: read
    `src/<Name>.jl` first, then the files it `include`s, and decide which
    names are public from its `export` and `public` lines. Say in the
    contract that it was built without EatMe.
*   Treat `docs/` and `benchmark/` as tooling, not components, unless the user
    asks to include them.

### egm-brainstorm

Add these Julia questions to the lenses:

*   **Migration & Backward Compatibility**: Does the change remove or rename
    an exported or public name, or change method signatures? Which `[compat]`
    bounds and version bump does it need?
*   **Cost, Quota & Token Economics**: Is the new code type-stable? What does
    it allocate? Does it add load or compile latency?
*   **Long-Term Tech Debt & Maintenance**: Does it risk type piracy or method
    ambiguities? Should an optional dependency be a package extension?
*   **UX & Developer Ergonomics**: Does the API extend existing generic
    functions where users expect it, instead of adding new names?
*   **Observability & SRE Debuggability**: Does it log through `Logging`?

### egm-draft

*   Describe the Technical Plan in terms of modules, types, generic functions,
    and methods with their argument types.
*   List target files with the `include` line that adds each new file to its
    module, and the test file that `test/runtests.jl` must `include`.
*   Write the Verification Plan with the [built-in tools](#verification-tools)
    and the [test command](#tests); state performance requirements in terms
    of `@time` or `@allocated` measurements.

### egm-review and egm-review-loop

Reviewers apply the [Interface](#interface) and
[Definitions and Search](#definitions-and-search) rules. In particular, flag
changes to exported or public names without a version plan, methods added to
other modules' functions for types the package does not own, and claims of
type stability or performance without a measurement plan.

### egm-resolve

Before accepting or rejecting a finding that says the document contradicts
the code, search for every method of the function involved as described in
[Definitions and Search](#definitions-and-search).

### egm-drift-report

*   Locate every method of each documented function, including qualified
    definitions such as `Base.f`.
*   For the Incomplete Models check, compare documented fields with each
    `struct` definition.
*   Report documented exports that the module no longer exports or defines.
*   Report methods added to other modules' functions, internal ones
    included, that the documentation omits.
*   Use an `eatme-state-ready` map (see [Preflight](#preflight)) to confirm
    exports and the methods added to other modules' functions.
