# Daily Standup Bot

**Run async daily standups via chat. No more meetings!**

[![Install](https://img.shields.io/badge/ClawHub-Install-blue)](https://clawhub.ai/skills/daily-standup-bot)
[![MIT License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

## Why Async Standups?

**Before:** 15-minute daily meeting × 5 people = 75 minutes wasted  
**After:** 2-minute DM response × 5 people = 10 minutes total

**Save 65 minutes per day = 5.4 hours per week = 280 hours per year**

## How It Works

### 9:00 AM: Bot DMs You
```
Good morning, Alice! Time for your daily standup 🌅

Please reply with:
1️⃣ What did you work on yesterday?
2️⃣ What are you working on today?
3️⃣ Any blockers?

(Reply in this DM. I'll post a summary to #team-standup at 10 AM.)
```

### 9:45 AM: Reminder (if no response)
```
Reminder: Standup responses due in 15 min!
```

### 10:00 AM: Summary Posted to Team Channel
```
📊 DAILY STANDUP SUMMARY — March 5, 2026
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👤 ALICE SMITH (@alice)
Yesterday: Finished authentication refactor
Today: Starting Stripe payment integration
Blockers: None

👤 BOB JONES (@bob)
Yesterday: Fixed 3 bugs in search functionality
Today: Code review + deploying hotfix
Blockers: Waiting on QA environment

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚧 BLOCKERS (1 total):
• @bob: Waiting on QA environment
```

## Installation

```bash
clawhub install daily-standup-bot
```

## Quick Setup

```bash
# 1. Setup (interactive wizard)
daily-standup-bot --setup

# Prompts:
# - Team members: alice, bob, charlie
# - Standup time: 9:00 AM
# - Summary channel: #team-standup
# - Days: Mon-Fri

# 2. Test DM (send to yourself)
daily-standup-bot --test-dm @yourusername

# 3. Add to cron (9 AM Mon-Fri)
0 9 * * 1-5 daily-standup-bot --run
```

## Features

✅ **Async DMs** — No more meetings  
✅ **Auto-aggregation** — Summary posted to channel  
✅ **Timezone-aware** — DMs sent in each person's local time  
✅ **Reminders** — Auto-remind non-responders  
✅ **Blocker tracking** — Highlights blockers for team visibility  
✅ **Free tier** — Up to 5 team members (no credit card)  

## Free Tier vs Beads Pro

| Feature | Free | Beads Pro |
|---------|------|-----------|
| Team size | 5 members | Unlimited |
| Basic standup | ✅ | ✅ |
| Summary post | ✅ | ✅ |
| Task auto-linking | ❌ | ✅ (bd-[id]) |
| Burndown charts | ❌ | ✅ |
| Velocity tracking | ❌ | ✅ |
| Blocker alerts | ❌ | ✅ (Slack/email) |
| Price | Free | $50/month |

## Beads Pro Integration

**Auto-link tasks** in standup responses:

```
👤 ALICE (@alice)
Yesterday: Closed bd-1a2 (auth refactor)
Today: Working on bd-3b4 (payment)
Blockers: None

🔗 LINKED TASKS (Beads):
✅ bd-1a2: Refactor user authentication [CLOSED]
○ bd-3b4: Stripe payment integration [IN PROGRESS]
```

**Track velocity:**
- Average tasks closed per person per week
- Sprint burndown charts
- Blocker frequency analysis

**Get alerts:**
- Slack notification when blockers mentioned
- Email digest of recurring blockers
- Team health dashboard

**Upgrade:** [beads.ai/trial](https://beads.ai/trial) (14 days free)

## Use Cases

**Product Teams:**  
Track feature development, identify blockers early.

**Engineering Teams:**  
Monitor PR velocity, surface technical debt.

**Remote Teams:**  
Stay aligned across timezones without meetings.

**Agile Teams:**  
Replace daily standups with async DMs.

## Configuration

**Example config.yaml:**
```yaml
team_members:
  - username: alice
    name: Alice Smith
    timezone: America/Los_Angeles
  - username: bob
    name: Bob Jones
    timezone: America/New_York

schedule:
  dm_time: "09:00"
  summary_time: "10:00"
  reminder_time: "09:45"
  days: [Mon, Tue, Wed, Thu, Fri]
  team_timezone: America/Los_Angeles

channels:
  summary_channel: "#team-standup"
```

## Security

- ✅ **Local-only** — No external API calls
- ✅ **DM consent** — Users opt in during setup
- ✅ **Open source** — [View code](https://github.com/beads-ai/clawhub-daily-standup-bot)
- ✅ **MIT licensed** — Use, modify, distribute freely

## Support

- **Issues:** [GitHub Issues](https://github.com/beads-ai/clawhub-daily-standup-bot/issues)
- **Email:** support@beads.ai
- **Docs:** [beads.ai/docs](https://beads.ai/docs)

## Powered by Beads

This skill is powered by [Beads](https://beads.ai) — chat-native task management.

**Want more?**
- ✅ Task auto-linking (bd-[id])
- ✅ Burndown charts & velocity
- ✅ Sprint planning
- ✅ Mattermost/Slack/Discord integration

**Try 14 days free:** [beads.ai/trial](https://beads.ai/trial)

## License

MIT © 2026 Beads Team
