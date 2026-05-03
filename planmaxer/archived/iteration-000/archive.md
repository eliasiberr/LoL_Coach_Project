# Archive Prompt: Complete Current Planmaxer Iteration

Run this prompt only after the current handoff, pre-prep, and holistic integration cycle is complete.

Important: this project forbids file deletion without explicit permission. This archive step moves Planmaxer working artifacts into an archive directory and recreates empty active subdirectories. Do not run it unless the user confirms they want the current active Planmaxer artifacts archived.

## Task

Archive the current Planmaxer iteration while preserving all artifacts.

## Procedure

1. Read `planmaxer/.iteration`. If it does not exist, treat the current iteration as `0`.
2. Let `NNN` be the current iteration number zero-padded to three digits.
3. Create `planmaxer/archived/iteration-NNN/` and its subdirectories.
4. Move, do not delete, these active artifacts into the archive directory:
   - `planmaxer/active/handoffs/` -> `planmaxer/archived/iteration-NNN/handoffs/`
   - `planmaxer/active/prepreps/` -> `planmaxer/archived/iteration-NNN/prepreps/`
   - `planmaxer/active/reviews/` -> `planmaxer/archived/iteration-NNN/reviews/`
   - `planmaxer/active/holistic-pass.md` -> `planmaxer/archived/iteration-NNN/holistic-pass.md`
   - `planmaxer/active/archive.md` -> `planmaxer/archived/iteration-NNN/archive.md`
5. Recreate empty active subdirectories:
   - `planmaxer/active/handoffs/`
   - `planmaxer/active/prepreps/`
   - `planmaxer/active/reviews/`
6. Increment `planmaxer/.iteration` by 1.
7. Report:
   - Number of handoffs archived.
   - Number of prepreps archived.
   - Number of reviews archived.
   - New iteration number.
   - Reminder to run Planmaxer again to generate fresh artifacts.

## Safety Rules

- Do not use `rm`, `git reset --hard`, `git clean`, or any destructive cleanup command.
- Do not delete `.DS_Store` or any other file as part of archiving.
- If any move would overwrite an existing archive artifact, stop and ask the user what to do.
