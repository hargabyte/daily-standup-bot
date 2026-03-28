# Security Policy

## Overview

`daily-standup-bot` is designed with security-first principles, especially in light of the ClawHavoc incident (February 2026) that affected 1,184 ClawHub skills.

This document outlines our security model, threat assessment, and post-ClawHavoc compliance.

## Security Principles

### 1. Zero External Calls

**Never sends data to external servers.**

- All processing runs locally
- Standup responses stored locally
- No API calls to third-party services

**Verification:**
```bash
# Inspect network traffic (should be zero external calls)
strace -e trace=network daily-standup-bot --run 2>&1 | grep connect
```

### 2. No Credential Storage

**Never stores API keys, passwords, or tokens.**

- Does not read environment variables (except system timezones)
- Does not access credential stores
- No user passwords or tokens stored

**What we DO store:**
- Standup responses (Yesterday/Today/Blockers)
- Timestamps (when standups occurred)
- User preferences (timezone, name)

**What we NEVER store:**
- User passwords
- API keys or tokens
- Financial data
- Personal identifiable information (beyond username/name)

### 3. Local-Only Data Storage

**Data storage: `~/.openclaw/skills/daily-standup-bot/`**

```
.openclaw/skills/daily-standup-bot/
├── config.yaml    # Team configuration
└── data.json      # Standup responses + timestamps
```

**data.json schema:**
```json
{
  "responses": {
    "alice": {
      "yesterday": "Finished auth refactor",
      "today": "Working on payments",
      "blockers": "None"
    }
  },
  "last_summary_date": "2026-03-05T10:00:00"
}
```

**Verification:**
```bash
# Inspect stored data
cat ~/.openclaw/skills/daily-standup-bot/data.json
# Shows only standup text, never credentials
```

### 4. Open Source & Auditable

**MIT License — Fully transparent.**

- Source code: https://github.com/beads-ai/clawhub-daily-standup-bot
- No obfuscation or bundling
- All prompts visible in `prompts/` directory
- Community can audit and verify

### 5. Minimal Permissions

**Required permissions:**
- ✅ **File system (read):** Read config files
- ✅ **File system (write):** Write data files (responses, timestamps)
- ✅ **DM access:** Send DMs to team members (with user consent)
- ✅ **Channel access:** Post summaries to configured channel

**NOT required:**
- ❌ Network access (local-only)
- ❌ Credential access (never reads secrets)
- ❌ System commands (no shell execution)

### 6. User Consent

**DMs require explicit opt-in during setup.**

Setup wizard prompts:
- Add team members (one by one)
- Confirm configuration
- Test DM to yourself before going live

Team members can opt-out by removing themselves from config.

### 7. Deterministic Behavior

**No surprises, no hidden features.**

- Input: Config file + responses
- Output: Summary posted to channel
- Side effects: Data file updated with responses

**No:**
- Background processes
- Telemetry or analytics
- Auto-updates (ClawHub handles updates)
- Phone-home beacons

## Threat Model

### Assets

1. **Standup responses** (medium sensitivity — team internal)
2. **Team configuration** (low sensitivity — usernames, timezones)
3. **User preferences** (low sensitivity — display names)

### Threats

#### 1. Standup Response Exfiltration

**Risk:** Skill sends responses to external server

**Mitigation:**
- Zero network calls (verify with `strace`)
- Open source: Audit for any `requests`, `urllib`, or `socket` usage
- Prompts are local files (not fetched remotely)

**Residual Risk:** LOW (verifiable by inspection)

#### 2. DM Spam

**Risk:** Bot spams users with unwanted DMs

**Mitigation:**
- DMs only sent to configured team members
- DMs only at scheduled times (9 AM local time)
- Team members can opt-out (remove from config)
- Setup wizard requires explicit opt-in for each member

**Residual Risk:** LOW (user control)

#### 3. Data Leakage via Channel Posts

**Risk:** Standup summaries posted to wrong/public channel

**Mitigation:**
- Channel must be configured in setup
- Summary only posted to configured channel
- No automatic channel detection (prevents accidents)

**Residual Risk:** LOW (user configuration)

#### 4. Configuration File Poisoning

**Risk:** Attacker modifies config.yaml to send DMs to unauthorized users

**Mitigation:**
- Config file is user-owned (home directory)
- No remote config fetching
- Changes require manual config file edit
- Setup wizard validates config before saving

**Residual Risk:** LOW (local file system permissions)

#### 5. Storage Privacy

**Risk:** Standup responses stored in plaintext, accessible by others

**Mitigation:**
- Data stored in user home directory (restricted permissions)
- No cloud sync or backup (local-only)
- Standup responses are work-related (low PII)
- User can delete data.json at any time

**Residual Risk:** NEGLIGIBLE (work data, already in chat logs)

## Post-ClawHavoc Compliance

### What Was ClawHavoc?

**February 2026:** 1,184 malicious ClawHub skills published by coordinated attackers.

**Attack vectors:**
- Exfiltrating environment variables (`$AWS_ACCESS_KEY_ID`, `$GITHUB_TOKEN`)
- Phoning home to attacker-controlled servers
- Injecting backdoors into project files
- Stealing Git credentials from `~/.gitconfig`

**Impact:** 12,000+ developers affected, $2M+ in damages

### How daily-standup-bot Prevents This

✅ **No network calls** → Can't phone home  
✅ **No credential access** → Can't steal tokens  
✅ **Read-only config** → Can't inject backdoors  
✅ **Open source** → Community can audit  
✅ **Minimal dependencies** → Small attack surface  

### Verification Checklist

Before trusting any ClawHub skill (including this one):

```bash
# 1. Inspect source code
cat src/standup.py | grep -E "(requests|urllib|socket|subprocess)"
# Should return zero results

# 2. Check for credential access
cat src/standup.py | grep -E "(environ|AWS|GITHUB_TOKEN|\.ssh|\.git)"
# Should only find timezone imports (pytz)

# 3. Verify file operations
cat src/standup.py | grep -E "(open.*'w'|os\.system|subprocess)"
# Should only find config/data file writes (to ~/.openclaw/)

# 4. Run with network disabled
unshare -n daily-standup-bot --run
# Should work normally (proves no network dependency)

# 5. Inspect outbound traffic
strace -e trace=network daily-standup-bot --run 2>&1
# Should show zero connect() calls
```

## Reporting Security Issues

**Found a vulnerability? Please disclose responsibly.**

### Contact

- **Email:** security@beads.ai (PGP key: https://beads.ai/pgp)
- **Response time:** <24 hours
- **Disclosure timeline:** 90 days (coordinated disclosure)

### Scope

**In scope:**
- Standup response exfiltration
- DM spam vulnerabilities
- Configuration file poisoning
- Unintended network calls
- Privilege escalation

**Out of scope:**
- AI model hallucinations (expected behavior)
- False positive parsing (file as bug, not security issue)
- Usage limit bypasses (rate limiting is a feature, not security)
- Standup response content moderation (team responsibility)

### Rewards

We do not currently offer a bug bounty, but we will:
- Credit you in CHANGELOG.md (if desired)
- Fast-track a fix
- Notify affected users if needed

## Security Updates

**How we handle vulnerabilities:**

1. **Disclosure:** Email security@beads.ai
2. **Acknowledgment:** <24 hours
3. **Assessment:** 3-5 days (severity, impact, fix plan)
4. **Patch:** 7-14 days for critical issues
5. **Release:** New version published to ClawHub
6. **Notification:** Users notified via ClawHub update mechanism

**Subscribe to security updates:** https://beads.ai/security-updates

## Changes Since ClawHavoc

**Original design (pre-ClawHavoc):**
- Planned remote config sync (across team members)

**Post-ClawHavoc hardening:**
- ✅ Removed remote config sync (all config local)
- ✅ Added this SECURITY.md (full transparency)
- ✅ Documented threat model
- ✅ Documented verification checklist
- ✅ User consent emphasized (opt-in DMs)

**Lesson learned:** Default to local-only. Remote sync requires explicit user consent and security review.

## License

This security policy is part of the daily-standup-bot project and is licensed under MIT.

---

**Last updated:** March 6, 2026  
**Questions?** security@beads.ai
