# Reference methodology and migration

Studied SDD-lab at d478dea4131029d751167d77788aa06d628a5e7e.
The reference mission, roadmap, stack, release-readiness requirements/plan/
validation and feature-spec skill/command were read locally from a shallow clone.

Adopted direction before implementation, small demonstrable milestones,
roadmap-driven selection, requirement/approach/validation separation and a reusable
feature-spec workflow. The reference's Next.js/SQLite architecture, fixed feature
counts, date-based IDs and mandatory grouped-question ritual were not adopted.
Resume Assistant retains Python, filesystem persistence, established privacy and
historical compatibility contracts, targeted questions and stable semantic IDs.
The new standard puts ordered tasks in spec.md rather than requiring plan.md.

Source documents are available at the pinned
[reference tree](https://github.com/AlaaBadawii/SDD-lab/tree/d478dea4131029d751167d77788aa06d628a5e7e/specs)
and [reference skill](https://github.com/AlaaBadawii/SDD-lab/blob/d478dea4131029d751167d77788aa06d628a5e7e/.opencode/skills/feature-spec/SKILL.md).

## Migration accounting

The original baseline-and-master-validation record stays in its stable directory
because it is linked historical evidence. Its engineering purpose is indexed
under specs/engineering/verification-baseline.md.
The evidence-selection investigation, spec, plan, tasks and verification stay in
place. New requirements and validation documents establish the current entry
without deleting approved records. The prior roadmap remains in engineering/
roadmap-history.md; its old address forwards to specs/roadmap.md.

The subsystem guides remain detailed mechanics references. Their older statements
about Phase 4 approval/PDF readiness/provider scope are historical and superseded
by scoped dated decisions and current retrospective requirements. No old guide
alone authorizes a change. docs/PROJECT_STATUS.md remains the historical decision
ledger and gains a pointer to the feature index, which owns current navigation.

The current foundation inherits the local push-skill commit awaiting review.
It must be reviewed and published under its own exact-commit authority together
with any approved dependent documentation history. No inference of integration
or final acceptance follows from documentation migration.
