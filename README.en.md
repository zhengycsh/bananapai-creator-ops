<p align="center">
  <img src="./docs/readme-cover.png" alt="Creator Ops Hub" width="100%">
</p>

<p align="center">
  <a href="./CHANGELOG.md"><img alt="Release" src="https://img.shields.io/badge/release-v2.0.0-DC2626?style=flat-square"></a>
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-111827?style=flat-square"></a>
  <a href="https://agentskills.io"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-standard-4B5563?style=flat-square"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-374151?style=flat-square">
</p>

<p align="center">
  <a href="./README.md">中文</a> · <strong>English</strong>
</p>

> A zero-dependency operational hub for independent content creators using Agent Skills: one canonical creator persona (`profile.json`), one cross-repo data contract (`pipeline.yaml`), a six-layer funnel diagnostic dashboard with idempotent rollback-safe writes, a 10-file Skill scaffold, and pre-publish security packaging.

![6-second workflow preview](./docs/workflow_ops.gif)

## What it does

- **Single Persona Source (`skills/creator-profile/`)**: Initialize `profile.json` via 3 quick questions or reverse-engineer it from past articles, validated with `validate_profile.py`.
- **Cross-Repo Data Contract (`pipeline.yaml`)**: Verify artifact structure across discovery, long-form writing, card generation, vertical video, and analytics using `validate_contract.py`.
- **Six-Layer Funnel Review (`funnel_review.py` + `apply_delta.py`)**: Parse Chinese or English CSV exports into a pure-white HTML report with bottleneck attribution, AI-score vs. completion correlation, SHA-256 idempotent logging, and `--rollback`.
- **Skill Governance & Packaging (`new_skill.py`, `validate_skill.py`, `pack_all.py`)**: Scaffold a complete 10-file Skill repo, check YAML/manifest/secrets/broken links/README quality, and emit clean `.zip` + `.sha256` bundles.

## Install

```bash
npx skills add zhengycsh/bananapai-creator-ops
```

Or ask your agent directly:

```text
Install this skill: https://github.com/zhengycsh/bananapai-creator-ops
```

## Quick Start

```bash
python scripts/validate_profile.py assets/profile.example.json
python scripts/validate_contract.py --stage profile assets/profile.example.json
python scripts/funnel_review.py assets/sample_metrics.csv --html-out out/funnel_report.html
python scripts/apply_delta.py assets/sample_metrics.csv --store out/winning_hooks.jsonl
python scripts/new_skill.py my-new-skill --author your-handle --out-dir out/
python scripts/validate_skill.py . --check-readme
```

## Limitations

- Does not scrape logged-in platform dashboards (bring your own CSV export).
- Does not auto-publish publicly to social platforms; see [`references/draft_box_publish_contract.md`](./references/draft_box_publish_contract.md) for draft-box safety guidelines.
- Never fabricates missing analytics metrics.

## Tests & License

```bash
python -m unittest discover -s tests -v
```

MIT License. Copyright (c) 2026 zhengycsh. See [LICENSE](./LICENSE) and [ATTRIBUTION.md](./ATTRIBUTION.md).
