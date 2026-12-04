# Furniture Design Skills

**Workflow snapshot** 2026-10-10 UTC+8 (`62a261d`). **Engineering check** 2026-12-03 (Los Angeles), covering CPU regression tests for input views and geometric constraints. Run `make verify` at the repository root. A dated live evaluation of the image model used for input views is pending.

A five-skill workflow connecting furniture references, construction drawings, Blender geometry, upholstery checks and project handoff. Shared records keep design inputs and model outputs traceable.

[中文](README.md) · **English**

Maintained and refined by Yilun Ye through practical project work. Existing source notices and licenses remain attached to the relevant material; see [NOTICE](NOTICE.md).

## What it covers

- Prepare aligned views, dimensions, sections and explicit design assumptions.
- Construct geometry from points and sections, preserving an editable Blender file.
- Inspect cloth boundaries, UV correspondence and distortion.
- Track references, model versions and review evidence together.

## Workflow

References → Input drawings → Blender construction → Upholstery review → Handoff

## Get started

Install the dependencies below, then copy the skill folders. Back up existing skills with matching names, and keep suite members as siblings.

```bash
git clone https://github.com/ElliottYip/furniture-design-skills.git
cd furniture-design-skills
mkdir -p ~/.codex/skills
cp -R skills/* ~/.codex/skills/
```

Start a new session and try:

```text
Use $design-upholstered-furniture to reconstruct this chair from reference images and known dimensions. Prepare aligned views and record uncertainties, then deliver an editable Blender model, matched-view comparisons and dimension checks.
```

## Requirements

Install all five skills together. Modeling requires Blender and its Python environment; input-only checks use Python 3.10+. Reconstruction usually needs host image tools or valid engineering drawings. Some checks use NumPy.

[Configuration and checks](docs/USAGE.md)

## Included skills

- [design-upholstered-furniture](skills/design-upholstered-furniture/SKILL.md)
- [ideate-upholstered-furniture](skills/ideate-upholstered-furniture/SKILL.md)
- [develop-furniture-geometry](skills/develop-furniture-geometry/SKILL.md)
- [engineer-upholstery-patterns](skills/engineer-upholstery-patterns/SKILL.md)
- [manage-furniture-dossier](skills/manage-furniture-dossier/SKILL.md)

examples/ contains editable task briefs; docs/ records setup, validation and snapshot provenance.

## Current version

The coordinator is 2.2.0-imagen-input, using five linked skills and drawing-driven Blender construction. The 2026-07-27 monolithic backup is not included as an active entry point.

[Packaging notes](CHANGELOG.md) · [Verification](docs/VERIFICATION.md)

## Scope

Geometric similarity, dimension checks and cloth previews do not establish structural safety or manufacturing readiness. Unresolved details remain design assumptions; production patterns need separate validation.
