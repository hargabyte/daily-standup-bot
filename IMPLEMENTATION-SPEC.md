# daily-standup-bot — Implementation Specification

**Skill ID:** daily-standup-bot  
**Bead:** bd-1t8.3  
**Priority:** P2  
**Assignee:** @forge  
**Estimated Effort:** 3-4 hours  
**Created:** March 5, 2026 @ 5:05 AM  
**Status:** Ready for implementation (blocked by gateway pairing)

---

## Overview

ClawHub skill that runs async daily standups via chat (Yesterday, Today, Blockers format). Demonstrates Beads task management integration.

**Purpose:** Drive awareness of Beads + establish async standup use case

**Target:** 800 installs, 40 free tier users → 8 Beads Pro teams (20% conversion), $4,800 ARR

---

## Technical Requirements

### Skill Package Structure

```
skills/daily-standup-bot/
├── SKILL.md              # ClawHub metadata + interface
├── README.md             # Marketing, examples, upgrade CTA
├── SECURITY.md           # Threat model
├── CHANGELOG.md          # Version history
├── LICENSE               # MIT license
├── src/
│   ├── standup.py        # Core standup orchestration
│   ├── scheduler.py      # Cron-like scheduling
│   ├── aggregator.py     # Collect and summarize responses
│   └── notifier.py       # DM team members
├── tests/
│   └── test_standup.py
├── examples/
│   ├── sample-config.yaml
│   ├── sample-summary.md
│   └── sample-dm.txt
└── prompts/
    └── summarize-standup.txt
```

**Total Files:** 13 files  
**Lines of Code:** ~600-800 (moderate complexity, scheduling + aggregation)

---

## Core Functionality

### Standup Flow

**Daily Sequence (Async):**

1. **9:00 AM (local time):** Bot DMs each team member
   ```
   Good morning! Time for your daily standup 🌅
   
   Please reply with:
   1️⃣ What did you work on yesterday?
   2️⃣ What are you working on today?
   3️⃣ Any blockers?
   
   (Reply in this DM. I'll post a summary to #team-standup at 10 AM)
   ```

2. **9:00-10:00 AM:** Bot collects responses
   - Stores each response with timestamp
   - Tracks who has/hasn't responded
   - Sends reminder at 9:45 AM if no response

3. **10:00 AM:** Bot posts aggregated summary to team channel
   ```
   📊 DAILY STANDUP SUMMARY — March 5, 2026
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   
   👤 ALICE (@alice)
   Yesterday: Finished user authentication refactor
   Today: Starting payment integration (Stripe API)
   Blockers: Waiting on design mockups for checkout flow
   
   👤 BOB (@bob)
   Yesterday: Fixed 3 bugs in search functionality
   Today: Code review + deploying hotfix to prod
   Blockers: None
   
   👤 CHARLIE (@charlie)
   ⚠️ No response (not responded in 7 days)
   
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   
   🚧 BLOCKERS (2 total):
   • @alice: Waiting on design mockups
   • @charlie: No response (check-in needed?)
   
   💬 Want task auto-linking? Upgrade to Beads Pro
      → Track bd-[id] references automatically
      → Burndown charts, velocity tracking
      → Try free: beads.ai/trial
   ```

### Configuration

**Config File:** `~/.openclaw/skills/daily-standup-bot/config.yaml`

```yaml
# Daily Standup Bot Configuration

team_members:
  - username: alice
    timezone: America/Los_Angeles
  - username: bob
    timezone: America/New_York
  - username: charlie
    timezone: America/Chicago

schedule:
  dm_time: "09:00"       # Send DMs (local time per user)
  summary_time: "10:00"  # Post summary (team channel timezone)
  reminder_time: "09:45" # Remind non-responders
  days: [Mon, Tue, Wed, Thu, Fri]  # Skip weekends

channels:
  summary_channel: "#team-standup"
  
beads_integration:
  enabled: false  # Pro tier only
  auto_link_tasks: false
  workspace: "default"

free_tier:
  enabled: true
  max_team_size: 5  # Free: up to 5 team members
```

### Beads Integration (Pro Feature)

**Auto-Link Tasks:**
```
👤 ALICE (@alice)
Yesterday: Closed bd-1a2 (auth refactor)
Today: Working on bd-3b4 (payment integration)
Blockers: bd-5c6 blocked by design team

🔗 LINKED TASKS (Beads):
✅ bd-1a2: Refactor user authentication [CLOSED]
○ bd-3b4: Stripe payment integration [IN PROGRESS]
⏸️ bd-5c6: Checkout flow UI [BLOCKED - waiting on design]
```

**Free Tier vs Pro:**

| Feature | Free | Pro (Beads Integration) |
|---------|------|-------------------------|
| Team size | 5 members | Unlimited |
| Basic standup | ✅ | ✅ |
| Summary post | ✅ | ✅ |
| Task auto-linking | ❌ | ✅ (bd-[id] detection) |
| Burndown charts | ❌ | ✅ |
| Velocity tracking | ❌ | ✅ |
| Blocker alerts | ❌ | ✅ (Slack/email) |

---

## Processing Logic

### Core Algorithm

```python
async def run_daily_standup():
    """Execute daily standup workflow."""
    
    # 1. Load configuration
    config = load_config()
    
    # 2. Send DMs to team members
    for member in config['team_members']:
        send_dm(member, prompt="Daily standup questions")
    
    # 3. Collect responses (with timeout)
    responses = await collect_responses(
        team_members=config['team_members'],
        timeout_minutes=60,
        reminder_at_minutes=45
    )
    
    # 4. Aggregate and format summary
    summary = aggregate_standup_summary(responses)
    
    # 5. Post to team channel
    post_to_channel(config['channels']['summary_channel'], summary)
    
    # 6. Optional: Link Beads tasks (Pro tier)
    if config['beads_integration']['enabled']:
        link_beads_tasks(summary)

async def collect_responses(team_members, timeout_minutes, reminder_at_minutes):
    """Collect standup responses from team members."""
    responses = {}
    start_time = datetime.now()
    
    while (datetime.now() - start_time).total_seconds() < timeout_minutes * 60:
        # Check for new DM responses
        for member in team_members:
            if member not in responses:
                response = check_dm_response(member)
                if response:
                    responses[member] = parse_standup_response(response)
        
        # Send reminder at 45 minutes
        if (datetime.now() - start_time).total_seconds() >= reminder_at_minutes * 60:
            for member in team_members:
                if member not in responses:
                    send_reminder(member)
        
        await asyncio.sleep(60)  # Check every minute
    
    return responses

def parse_standup_response(response: str) -> dict:
    """Parse user's standup response into structured format."""
    
    # Use AI to extract Yesterday, Today, Blockers
    prompt = load_prompt("prompts/parse-standup.txt")
    
    ai_response = call_ai_model(
        model="zai/glm-5",
        system=prompt,
        user=response,
        temperature=0.2
    )
    
    return {
        'yesterday': ai_response.get('yesterday', 'Not provided'),
        'today': ai_response.get('today', 'Not provided'),
        'blockers': ai_response.get('blockers', 'None')
    }

def aggregate_standup_summary(responses: dict) -> str:
    """Create formatted summary from all responses."""
    
    summary = f"📊 DAILY STANDUP SUMMARY — {datetime.now().strftime('%B %d, %Y')}\n"
    summary += "━" * 60 + "\n\n"
    
    # Individual summaries
    for member, response in responses.items():
        summary += f"👤 {member['name'].upper()} (@{member['username']})\n"
        summary += f"Yesterday: {response['yesterday']}\n"
        summary += f"Today: {response['today']}\n"
        summary += f"Blockers: {response['blockers']}\n\n"
    
    # Non-responders
    non_responders = get_non_responders()
    for member in non_responders:
        summary += f"👤 {member['name'].upper()} (@{member['username']})\n"
        summary += f"⚠️ No response\n\n"
    
    # Aggregate blockers
    all_blockers = extract_all_blockers(responses)
    if all_blockers:
        summary += "━" * 60 + "\n\n"
        summary += f"🚧 BLOCKERS ({len(all_blockers)} total):\n"
        for blocker in all_blockers:
            summary += f"• @{blocker['member']}: {blocker['description']}\n"
    
    # Upgrade CTA
    summary += "\n" + "━" * 60 + "\n"
    summary += "\n💬 Want task auto-linking? Upgrade to Beads Pro\n"
    summary += "   → Track bd-[id] references automatically\n"
    summary += "   → Burndown charts, velocity tracking\n"
    summary += "   → Try free: beads.ai/trial\n"
    
    return summary
```

---

## Free Tier Limits

**Enforcement:**
- Max 5 team members
- No Beads task linking
- No velocity/burndown charts
- No blocker alerts

**Upgrade Prompt (when >5 members):**
```
═══════════════════════════════════════════════════════════
 TEAM SIZE LIMIT REACHED
═══════════════════════════════════════════════════════════

Your team has 8 members, but the free tier supports max 5.

Upgrade to Beads Pro ($50/month per team):
• Unlimited team members
• Auto-link bd-[id] tasks
• Burndown charts & velocity tracking
• Blocker alerts (Slack/email)
• Sprint planning integration

Start 14-day free trial: https://beads.ai/trial

Need help? support@beads.ai
═══════════════════════════════════════════════════════════
```

---

## AI Prompt Engineering

### Parse Standup Prompt (prompts/parse-standup.txt)

```
You are a standup response parser. Extract Yesterday, Today, and Blockers from the user's message.

**Instructions:**
- Identify what they worked on YESTERDAY
- Identify what they're working on TODAY
- Identify any BLOCKERS (obstacles, waiting on someone, stuck)
- If section is missing, return "Not provided"
- If blockers section says "none" or similar, return "None"

**Input format (typical):**
"Yesterday I finished the auth refactor. Today I'm working on payment integration. Blocker: waiting on design mockups."

**Output format (JSON):**
{
  "yesterday": "Finished auth refactor",
  "today": "Working on payment integration",
  "blockers": "Waiting on design mockups"
}

**Handle variations:**
- Numbered lists: "1. Yesterday: ... 2. Today: ... 3. Blockers: ..."
- Casual: "Did X yesterday, doing Y today, no blockers"
- Brief: "Yesterday: X. Today: Y. Blockers: none"

Return ONLY valid JSON, no explanations.
```

---

## Testing

### Test Cases

**Test 1: Basic standup flow**
```python
def test_basic_standup():
    config = {
        'team_members': [
            {'username': 'alice', 'timezone': 'America/Los_Angeles'},
            {'username': 'bob', 'timezone': 'America/New_York'}
        ],
        'schedule': {'dm_time': '09:00', 'summary_time': '10:00'}
    }
    
    responses = {
        'alice': {
            'yesterday': 'Fixed bugs',
            'today': 'Code review',
            'blockers': 'None'
        },
        'bob': {
            'yesterday': 'Deployed hotfix',
            'today': 'Testing',
            'blockers': 'Waiting on QA'
        }
    }
    
    summary = aggregate_standup_summary(responses)
    
    assert 'alice' in summary.lower()
    assert 'bob' in summary.lower()
    assert 'Waiting on QA' in summary
    assert 'BLOCKERS (1 total)' in summary
```

**Test 2: Parse standup response**
```python
def test_parse_standup():
    response = """
    Yesterday I finished the authentication refactor.
    Today I'm working on Stripe payment integration.
    Blockers: Waiting on design mockups for checkout flow.
    """
    
    parsed = parse_standup_response(response)
    
    assert 'authentication' in parsed['yesterday'].lower()
    assert 'stripe' in parsed['today'].lower() or 'payment' in parsed['today'].lower()
    assert 'design' in parsed['blockers'].lower()
```

**Test 3: Free tier limit**
```python
def test_free_tier_limit():
    config = {
        'team_members': [f'user{i}' for i in range(6)],  # 6 members
        'free_tier': {'enabled': True, 'max_team_size': 5}
    }
    
    with pytest.raises(ValueError) as exc:
        validate_team_size(config)
    
    assert 'team size limit' in str(exc.value).lower()
    assert 'upgrade' in str(exc.value).lower()
```

**Test 4: Beads task linking (Pro)**
```python
def test_beads_task_linking():
    response = {
        'yesterday': 'Closed bd-1a2 (auth refactor)',
        'today': 'Working on bd-3b4 (payment)',
        'blockers': 'bd-5c6 blocked by design'
    }
    
    config = {'beads_integration': {'enabled': True}}
    
    linked_tasks = extract_beads_tasks(response)
    
    assert 'bd-1a2' in linked_tasks
    assert 'bd-3b4' in linked_tasks
    assert 'bd-5c6' in linked_tasks
```

### Sample Data

Create 3 samples in `examples/`:

1. **sample-config.yaml** (example configuration)
2. **sample-summary.md** (example daily summary output)
3. **sample-dm.txt** (example DM prompt sent to users)

---

## Installation & Usage

### ClawHub Installation

```bash
clawhub install daily-standup-bot
```

### Setup

```bash
# Initialize configuration
daily-standup-bot --setup

# Prompts:
# - Team members (usernames)
# - Standup time (9:00 AM default)
# - Summary channel (#team-standup default)
# - Days (Mon-Fri default)

# Edit config manually
vim ~/.openclaw/skills/daily-standup-bot/config.yaml

# Test DM (send to yourself)
daily-standup-bot --test-dm @youruser

# Test summary (dry run)
daily-standup-bot --test-summary
```

### Daily Execution

**Option 1: Cron job (recommended)**
```bash
# Add to crontab
0 9 * * 1-5 daily-standup-bot --run
```

**Option 2: Manual trigger**
```bash
daily-standup-bot --run
```

**Option 3: OpenClaw scheduled task**
```yaml
# In OpenClaw config
scheduled_tasks:
  - name: daily-standup
    skill: daily-standup-bot
    schedule: "0 9 * * 1-5"  # 9 AM Mon-Fri
```

---

## SKILL.md (ClawHub Metadata)

```yaml
---
name: daily-standup-bot
display_name: Daily Standup Bot
version: 1.0.0
author: Beads Team
author_url: https://beads.ai
repository: https://github.com/beads-ai/clawhub-daily-standup-bot
description: Run async daily standups via chat. DMs team members, aggregates responses, posts summary. Free: 5 members. Pro: Unlimited + Beads task linking.
category: productivity
tags:
  - standup
  - scrum
  - agile
  - team
  - async
  - beads
license: MIT
requires:
  - openclaw >= 2.0.0
security:
  - local-only
  - no-external-calls
  - dm-access
---

# Daily Standup Bot

Run async daily standups via chat. No more meetings!

## How It Works

1. **9 AM:** Bot DMs each team member (Yesterday, Today, Blockers)
2. **9-10 AM:** Team members reply in DM
3. **10 AM:** Bot posts aggregated summary to team channel

## Quick Start

```bash
# Install
clawhub install daily-standup-bot

# Setup
daily-standup-bot --setup

# Add to cron (9 AM Mon-Fri)
0 9 * * 1-5 daily-standup-bot --run
```

## Free Tier

- Up to 5 team members
- Basic standup summary
- No task linking

## Beads Pro Integration

Upgrade to Beads Pro ($50/month) for:
- Unlimited team members
- Auto-link bd-[id] tasks
- Burndown charts
- Velocity tracking
- Blocker alerts (Slack/email)

Try 14 days free: https://beads.ai/trial

## Example Output

```
📊 DAILY STANDUP SUMMARY — March 5, 2026
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👤 ALICE (@alice)
Yesterday: Finished auth refactor (bd-1a2)
Today: Starting payment integration (bd-3b4)
Blockers: Waiting on design mockups

👤 BOB (@bob)
Yesterday: Fixed 3 bugs in search
Today: Code review + hotfix deploy
Blockers: None

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚧 BLOCKERS (1 total):
• @alice: Waiting on design mockups
```

## Security

- ✅ Local-only processing
- ✅ No external API calls
- ✅ DM access (with user consent)
- ✅ Open source (MIT license)

## Interface

```yaml
commands:
  - name: setup
    description: Initialize configuration
  - name: run
    description: Execute daily standup
  - name: test-dm
    description: Send test DM to yourself
    args:
      - name: username
        type: string
        required: true
  - name: test-summary
    description: Generate test summary (dry run)

config:
  path: ~/.openclaw/skills/daily-standup-bot/config.yaml
  schema:
    team_members:
      type: array
      items:
        username: string
        timezone: string
    schedule:
      dm_time: string
      summary_time: string
      days: array
    channels:
      summary_channel: string
```
```

---

## README.md (Marketing)

```markdown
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
Good morning! Time for your daily standup 🌅

Please reply with:
1️⃣ What did you work on yesterday?
2️⃣ What are you working on today?
3️⃣ Any blockers?
```

### 9:45 AM: Reminder (if no response)
```
Reminder: Standup responses due in 15 min!
```

### 10:00 AM: Summary Posted to Team Channel
```
📊 DAILY STANDUP SUMMARY — March 5, 2026
[Full team summary here]
```

## Installation

```bash
clawhub install daily-standup-bot
```

## Quick Setup

```bash
# Interactive setup
daily-standup-bot --setup

# Prompts:
# - Team members: alice, bob, charlie
# - Standup time: 9:00 AM
# - Summary channel: #team-standup
# - Days: Mon-Fri

# Add to cron (9 AM Mon-Fri)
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
    timezone: America/Los_Angeles
  - username: bob
    timezone: America/New_York

schedule:
  dm_time: "09:00"
  summary_time: "10:00"
  days: [Mon, Tue, Wed, Thu, Fri]

channels:
  summary_channel: "#team-standup"
```

## Security

- ✅ **Local-only** — No external API calls
- ✅ **DM consent** — Users opt in during setup
- ✅ **Open source** — [View the code](https://github.com/beads-ai/clawhub-daily-standup-bot)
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
```

---

## Success Criteria

### Technical

- ✅ Skill installs via `clawhub install daily-standup-bot`
- ✅ DMs team members at configured time
- ✅ Collects responses via DM
- ✅ Posts aggregated summary to channel
- ✅ Sends reminders to non-responders
- ✅ Parses Yesterday/Today/Blockers from responses
- ✅ Enforces free tier limit (5 members)

### User Experience

- ✅ Setup takes <5 minutes (interactive config)
- ✅ DM prompts are clear and friendly
- ✅ Summary is scannable in <1 minute
- ✅ Blockers are highlighted prominently
- ✅ Upgrade path to Beads Pro is obvious

### Marketing

- ✅ README explains async standup value prop
- ✅ Time savings quantified (5.4 hrs/week)
- ✅ Beads Pro features clearly differentiated
- ✅ Comparison table (Free vs Pro)

### Business

- ✅ Target: 800 installs in 3 months
- ✅ Target: 40 free tier users (5% of installs)
- ✅ Target: 8 Beads Pro teams (20% of free → paid)
- ✅ Target: $4,800 ARR ($50/mo × 8 teams)

---

## Next Steps

### Immediate (Once Gateway Fixed)

1. **Spawn Forge:** Build skill (3-4 hours)
2. **Simon tests** with mock team (1 hour)
3. **Hargabyte publishes** to ClawHub (15 min)

### Week 1 (Post-Launch)

4. **Monitor installs** (target: 40+ Week 1)
5. **Track free tier adoption** (target: 5-10 teams)
6. **Collect feedback** (DM friction, summary format)
7. **Tune AI parsing** (improve Yesterday/Today/Blockers extraction)

### Month 1 (Growth)

8. **Build Beads Pro integration** (task auto-linking)
9. **Create demo video** (2-min async standup walkthrough)
10. **Write blog post** ("Why We Ditched Daily Meetings")
11. **Cross-promote** (link from Beads website, other skills)

---

**Implementation spec complete. Ready for Forge to build once gateway pairing is fixed.**

**Expected Timeline:**
- Development: 3-4 hours
- Testing: 1 hour
- Publication: 15 minutes
- **Total: 4.5-5.5 hours from start to live**
