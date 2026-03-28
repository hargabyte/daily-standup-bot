# daily-standup-bot

**Async daily standups via chat — No more meetings!**

## Metadata

- **Name:** daily-standup-bot
- **Version:** 1.0.0
- **Author:** Beads Team
- **License:** MIT
- **Category:** Productivity
- **Tags:** standup, scrum, agile, team, async, beads
- **OpenClaw Version:** ≥2.0.0

## Description

Run async daily standups via chat. Bot DMs each team member at scheduled time, collects responses (Yesterday/Today/Blockers), and posts aggregated summary to team channel.

**Workflow:**
1. **9:00 AM:** Bot DMs team members
2. **9:00-10:00 AM:** Team members reply in DM
3. **10:00 AM:** Bot posts summary to team channel

## Features

✅ **Async DMs** — No more meetings, respond when convenient  
✅ **Timezone-aware** — DMs sent in each person's local time  
✅ **Auto-aggregation** — Summary posted to channel automatically  
✅ **Reminders** — Auto-remind non-responders (9:45 AM)  
✅ **Blocker tracking** — Highlights blockers for team visibility  
✅ **Free tier** — Up to 5 team members  
✅ **Beads Pro integration** — Auto-link bd-[id] tasks

## Interface

### Commands

```bash
# Setup (interactive wizard)
daily-standup-bot --setup

# Run daily standup
daily-standup-bot --run

# Test DM (send to yourself)
daily-standup-bot --test-dm @username

# Generate test summary (dry run)
daily-standup-bot --test-summary

# Collect response (for platform integration)
daily-standup-bot --collect @username "Yesterday I fixed bugs..."
```

### Configuration

**File:** `~/.openclaw/skills/daily-standup-bot/config.yaml`

```yaml
team_members:
  - username: alice
    name: Alice Smith
    timezone: America/Los_Angeles

schedule:
  dm_time: "09:00"
  summary_time: "10:00"
  reminder_time: "09:45"
  days: [Mon, Tue, Wed, Thu, Fri]
  team_timezone: America/Los_Angeles

channels:
  summary_channel: "#team-standup"

free_tier:
  enabled: true
  max_team_size: 5
```

## Installation

```bash
clawhub install daily-standup-bot
```

## Quick Start

```bash
# 1. Setup
daily-standup-bot --setup

# 2. Test DM
daily-standup-bot --test-dm @yourusername

# 3. Add to cron (9 AM Mon-Fri)
0 9 * * 1-5 daily-standup-bot --run
```

## Free Tier Limits

- **5 team members max**
- **Basic standup** (Yesterday/Today/Blockers)
- **Summary post** to channel
- **No task linking** (Beads Pro feature)

## Upgrade to Beads Pro

Want more?

- ✅ **Unlimited team members**
- ✅ **Auto-link bd-[id] tasks**
- ✅ **Burndown charts**
- ✅ **Velocity tracking**
- ✅ **Blocker alerts** (Slack/email)

**Start 14-day free trial:** https://beads.ai/trial

## Permissions

- **File System:** Read config, write data (responses, timestamps)
- **DM Access:** Send DMs to team members (with user consent)
- **Channel Access:** Post to summary channel
- **Network:** None (local-only processing)

## Security

✅ **Local-only processing** (no external API calls)  
✅ **User consent** (DMs sent with opt-in during setup)  
✅ **Open source** (fully auditable, MIT license)  
✅ **Minimal permissions** (read config, write data, DM access)

## Support

- **Documentation:** https://beads.ai/docs/daily-standup-bot
- **Issues:** https://github.com/beads-ai/clawhub-daily-standup-bot/issues
- **Email:** support@beads.ai

## Links

- **Website:** https://beads.ai
- **GitHub:** https://github.com/beads-ai/clawhub-daily-standup-bot
- **Beads Pro:** https://beads.ai/pricing
