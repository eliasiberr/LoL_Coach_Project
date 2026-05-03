# Archive Prompt: Close Planmaxer Iteration 1

Use this only after the current handoff, pre-prep, and holistic-pass work for this iteration is complete.

Before running any move operations, confirm that the user asked to archive the current planmaxer iteration. Do not delete files. This archive operation moves current working artifacts from `planmaxer/active/` into `planmaxer/archived/iteration-NNN/` and recreates empty active work folders for the next run.

## Task

Archive the current `planmaxer/active/` artifacts and prepare for the next `/planmaxer` run.

## Steps

1. Read the current iteration number:

```bash
cat planmaxer/.iteration
```

If the file does not exist, treat the current iteration as `0`.

2. Create the archive directory:

```text
planmaxer/archived/iteration-{NNN}/
```

Where `{NNN}` is the current iteration number zero-padded to three digits.

3. Move current active artifacts into the archive directory:

```text
planmaxer/active/handoffs/        -> planmaxer/archived/iteration-{NNN}/handoffs/
planmaxer/active/prepreps/        -> planmaxer/archived/iteration-{NNN}/prepreps/
planmaxer/active/reviews/         -> planmaxer/archived/iteration-{NNN}/reviews/
planmaxer/active/holistic-pass.md -> planmaxer/archived/iteration-{NNN}/holistic-pass.md
planmaxer/active/archive.md       -> planmaxer/archived/iteration-{NNN}/archive.md
```

4. Recreate empty active directories:

```text
planmaxer/active/handoffs/
planmaxer/active/prepreps/
planmaxer/active/reviews/
```

5. Increment the iteration counter:

```text
planmaxer/.iteration = current_iteration + 1
```

6. Report:

- Current iteration archived.
- Number of handoffs archived.
- Number of pre-preps archived.
- Number of reviews archived.
- New iteration number.
- Reminder: run `/planmaxer` again to generate fresh artifacts for the next iteration.

## Safety Notes

- Do not delete files.
- Do not run `rm`, `git reset --hard`, `git clean`, or any destructive cleanup command.
- If a target archive directory already exists and contains files, stop and ask the user how to proceed.
- If any move would overwrite an existing file, stop and ask the user how to proceed.

