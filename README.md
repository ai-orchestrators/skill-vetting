# skill-vetting

An intake gate for external agent skills. Before you install a skill you found on GitHub or pulled with `npx skills`, run it through this gate: it **scans for malicious content first**, then **scores the skill against your own setup**, then tells you whether and where to install it.

A downloaded skill is untrusted code that runs inside your agent. This skill treats it that way.

## What it does

1. **Security scan (blocking)** — hunts for prompt injection, data exfiltration, trojans, secret harvesting, config tampering, hidden text, and auto-run payloads. Any credible red flag → quarantine and stop.
2. **Overlap audit** — checks the skill isn't a duplicate of something you already run.
3. **Weighted scoring** — a 13-criteria model (out of 100) across three gates: should it exist, is it fit for purpose, and is it worth the added complexity. Hard gates stop a flashy-but-redundant skill from passing.
4. **Verdict** — adopt / pilot / merge / bin, with a clear reason.
5. **Guided install** — asks where it should go (global vs a single project), then installs it.

## First run

The first time you use it, it runs a short onboarding (4 questions) to learn your work, your current stack, where you install skills, and what outcomes you care about. It saves that profile to `~/.config/skill-vetting/profile.md` and uses it to judge fit on every later run. Fit can't be judged without knowing your setup.

## Install

```bash
npx skills add ai-orchestrators/skill-vetting
```

Or copy the folder into your skills directory (e.g. `~/.claude/skills/skill-vetting/`).

## Files

- `SKILL.md` — the gate flow
- `reference.md` — full rubric, weights, formulas, security checklist
- `scripts/scan.py` — security smoke detector
- `scripts/score.py` — deterministic weighted scorer

## Licence

MIT.
