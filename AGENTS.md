# Repository Instructions

- Write human-readable material in British English. Use the `en-GB` locale and
  `Europe/London` time zone; preserve exact code, schema fields, URLs and
  official titles where changing them would be incorrect.
- Treat Markdown and files under `source/` as authored source of truth.
- Do not edit `generated/` or release evidence by hand.
- Preserve unrelated work and use feature branches and pull requests.
- Keep CI disabled until the bootstrap and domain profile are reviewed.
- Read `okf.semantic.json` and `okf.publication.json` before admitting source
  material or enabling any build, CI or publication command.
- Keep documentation and `CHANGELOG.md` in lockstep with controlled changes.
- Use OKF core 0.3 and the version-specific pins in the central standards
  register: https://github.com/chris-page-gov/okf-explorer/blob/main/docs/okf-standards.md
  and https://raw.githubusercontent.com/chris-page-gov/okf-explorer/main/registry/okf-standards.json.
- Check the public bundle catalogue linked by that register. Require a separate
  source-linked complex-question walkthrough and Explorer/AI access evidence
  for each actual bundle before its release.
- Before costly release validation, compare real producer output and pinned
  producer schemas with the exact release consumer's required fields and
  bindings. Review and adopt the Explorer's read-only compatibility harness
  (scripts/check_release_evidence_compatibility.py) with a producer-specific
  profile. Its result is not release readiness; keep this repository's own
  release verifier authoritative. Bootstrap guidance alone does not install,
  run or adopt the harness in this or any existing producer.
- Never create remotes, push, publish, or spend money implicitly.

## Tracking and handover

Start at [Resume producer work](docs/resume-work.md). Keep a starting page
within 600 words and 24 KiB and a complete reading route within 1,500 words
and 48 KiB. Preserve existing links, frozen evidence and earlier decisions.
Follow the [producer migration guide](https://github.com/chris-page-gov/okf-explorer/blob/main/docs/producer-tracking.md).
Run `uv run --locked --script scripts/check_producer_tracking.py` when a tracking page,
linked detail, reviewed archive or tracking manifest changes.
