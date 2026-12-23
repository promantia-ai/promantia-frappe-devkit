# CLAUDE.md

@AGENTS.md

## Claude Code only
- Commands are skills: `/pm-setup`, `/pm-req`, `/pm-rca`, `/pm-plan`, `/pm-plan-review`, `/pm-grill`, `/pm-dev`, `/pm-review`, `/pm-pr`, `/pm-fast`, `/pm-resume`, `/pm-hotfix`, `/pm-release`, `/pm-seed`, `/pm-audit`, `/pm-audit-fix`, `/pm-auto`, `/pm-adopt`, `/pm-spec`, `/pm-update`.
- Hooks in `.claude/settings.json` block destructive bench commands, every site but the development site, and code edits before the plan is approved. A block message tells you the next step; follow it.
- Models: requirement, cause, solution design, plan and every review on **opus** (agents `pm-analyst`, `pm-reviewer`); development on **sonnet** (`pm-developer`). A typed `/pm-*` command sets its model for that turn only, and not in plan mode or auto mode. When this session runs on another model than the stage needs, do the stage in its agent. Reviews always run in a new `pm-reviewer`.
