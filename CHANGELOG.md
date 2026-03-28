# Changelog

All notable changes to `daily-standup-bot` will be documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [1.0.0] - 2026-03-06

### Added

- **Async standup workflow:** DMs team members, collects responses, posts summary
- **Timezone-aware scheduling:** DMs sent in each person's local time
- **Auto-reminders:** Remind non-responders at 9:45 AM
- **Blocker aggregation:** Extract and highlight all blockers from responses
- **Free tier limits:** Up to 5 team members
- **Beads Pro integration:** Auto-link bd-[id] tasks (Pro feature)
- **Interactive setup:** Setup wizard for easy configuration
- **Cron scheduling:** Support for automated daily execution
- **Test commands:** `--test-dm` and `--test-summary` for validation
- **Response parsing:** AI-powered Yesterday/Today/Blockers extraction
- **Configuration validation:** Team size limits, required fields

### Security

- Zero external API calls (local-only processing)
- No credential storage or environment variable access
- Data stored in user home directory (~/.openclaw/skills/)
- DM access with explicit user consent
- Minimal dependencies (Python stdlib + PyYAML)
- Post-ClawHavoc hardening (threat model, verification checklist)

### Documentation

- README.md: Usage guide, examples, comparison table
- SECURITY.md: Threat model, post-ClawHavoc compliance, verification checklist
- SKILL.md: ClawHub metadata and interface specification
- CHANGELOG.md: Version history (this file)
- LICENSE: MIT license

### Testing

- Unit tests for response parsing, aggregation, scheduling
- Mock AI response parsing for testing without gateway
- Example config, summary, and DM templates

## [Unreleased]

### Planned for v1.1.0

- **Multi-platform support:** Slack, Discord, Mattermost integration
- **Customizable prompts:** Edit Yesterday/Today/Blockers questions
- **Skip functionality:** Allow team members to skip standup (vacation, sick day)
- **Weekly digest:** Send weekly summary of blockers and achievements
- **Response history:** Store and retrieve past standups

### Planned for v2.0.0 (Pro Features)

- **Beads Pro integration:** Full task auto-linking
- **Burndown charts:** Visualize sprint progress
- **Velocity tracking:** Tasks closed per person per week
- **Blocker alerts:** Slack/email when blockers mentioned
- **Team health dashboard:** Aggregate metrics across time
- **Sprint planning:** Sync with Beads sprints

---

## Version History

- **1.0.0** (2026-03-06): Initial release
