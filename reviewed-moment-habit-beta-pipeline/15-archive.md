# Reviewed Moment + Habit Beta - Archive Pipeline

Use this only after:

- The 3-SOT artifacts exist.
- Beads were generated and audited.
- Implementation completed.
- Completion audit passed with no remaining fix beads.
- The user explicitly asks to archive or close this pipeline.

## Safety

Do not delete files. Do not run destructive cleanup commands. If archiving requires moving files, first present the exact move plan and wait for explicit user confirmation.

## Archive Mission

Create a final pipeline record that captures:

- Final spec, TDD, strategy, architecture, bootstrap, kickoff, push, and status paths.
- Final bead count and completion status.
- Final commit range or release reference if git exists.
- Validation commands run and their outcomes.
- Remaining product, policy, or infrastructure risks.
- Recommended next pipeline entry point.

## Suggested Archive Layout

If the user approves moves, archive under a new non-overwriting directory such as:

```text
reviewed-moment-habit-beta-pipeline/archive-YYYY-MM-DD/
```

Copy or move only after confirming exact paths. If any target file exists, stop and ask.

## Final Report Checklist

- [ ] No file deletion occurred.
- [ ] All source docs remain available.
- [ ] Beads are synced if `.beads/` exists.
- [ ] Git status is clean or all remaining changes are explained.
- [ ] The user knows the next recommended pipeline or implementation layer.
