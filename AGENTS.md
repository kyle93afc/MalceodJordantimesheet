# Agent instructions

Applies to this repository and its `timesheetorg/` Git submodule. `CLAUDE.md` imports this file; keep shared agent instructions here.

## Working here

- Application code belongs in `timesheetorg/`. When committing, commit submodule changes before updating the parent repository's submodule pointer.
- Run the tests with `python -m pytest tests -q` in `timesheetorg/` and in the repo root. Report results, artifact paths, and any unverified behavior.

## Design

- Keep purpose, architecture, design, and implementation simple. Let layout and controls explain the task; cut taglines, helper text, and secondary labels.
- Improve the experience for users, developers, and agents together. Preserve working behavior and verify the affected user flows.

## Testing

- Never write unit tests after you write code.
- Highly prefer E2E tests as the sole testing mechanism. Use them to verify complex features work. At the end of E2E tests, produce a verifiable and repeatable artifact.
- If you must test a system in isolation, first write down all the ways it could fail, then write the code.

## References

- For setup, running, or builds, read [README.md](README.md).
- For E2E commands and artifacts, read [the verification instructions](timesheetorg/README.md#review-uncertain-time).
- For version changes or releases, read [RELEASE_INSTRUCTIONS.md](RELEASE_INSTRUCTIONS.md) and [the release workflow](.github/workflows/release.yml).
