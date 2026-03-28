#!/usr/bin/env python3
"""
Notifier for daily standup bot.

Handles DMs to team members and channel posts.
"""

from typing import Dict, List, Optional


class StandupNotifier:
    """Manages standup notifications."""
    
    def __init__(self, config: Dict):
        """
        Initialize notifier from config.
        
        Args:
            config: Loaded config.yaml dict
        """
        self.channels = config.get('channels', {})
        self.summary_channel = self.channels.get('summary_channel', '#team-standup')
        self.team_members = config.get('team_members', [])
    
    def send_dm_prompt(self, member: Dict, dm_time: Optional[str] = None) -> str:
        """
        Generate DM prompt for a team member.
        
        Args:
            member: Member dict
            dm_time: DM time (for message)
            
        Returns:
            DM message string
        """
        username = member.get('name', member.get('username', ''))
        
        if dm_time:
            time_msg = f"Time for your daily standup ({dm_time}) 🌅"
        else:
            time_msg = "Time for your daily standup 🌅"
        
        prompt = f"""Good morning, {username}! {time_msg}

Please reply with:
1️⃣ What did you work on yesterday?
2️⃣ What are you working on today?
3️⃣ Any blockers?

(Reply in this DM. I'll post a summary to {self.summary_channel} at the scheduled time.)

Tips:
• Be concise (1-2 sentences per section)
• Mention specific tasks if relevant
• Flag blockers early so the team can help
"""
        
        return prompt
    
    def send_reminder(self, member: Dict) -> str:
        """
        Generate reminder DM for non-responder.
        
        Args:
            member: Member dict
            
        Returns:
        """
        username = member.get('name', member.get('username', ''))
        
        reminder = f"""Hi {username}, reminder 🕐

Your daily standup response is due soon!

Please reply with:
1️⃣ What did you work on yesterday?
2️⃣ What are you working on today?
3️⃣ Any blockers?

(Reply in this DM. Thanks!)
"""
        
        return reminder
    
    def post_summary(self, summary: str, channel: Optional[str] = None) -> str:
        """
        Post summary to channel (returns formatted message).
        
        Args:
            summary: Summary text
            channel: Channel name (default from config)
            
        Returns:
            Formatted message
        """
        target_channel = channel or self.summary_channel
        
        # Add channel header
        message = f"""Posting to: {target_channel}

{summary}
"""
        
        return message
    
    def send_test_dm(self, username: str) -> str:
        """
        Generate test DM message.
        
        Args:
            username: Username to test
            
        Returns:
            Test DM message
        """
        return f"""🧪 TEST DM — Daily Standup Bot

This is a test message for @{username}.

Your daily standup bot is configured and working!

When standups start, you'll receive DMs like:

Good morning! Time for your daily standup 🌅

Please reply with:
1️⃣ What did you work on yesterday?
2️⃣ What are you working on today?
3️⃣ Any blockers?

---

Configuration:
• Summary channel: {self.summary_channel}
• Team members: {len(self.team_members)}

All set! 🚀
"""


def format_summary_header(date: Optional[str] = None) -> str:
    """
    Format summary header.
    
    Args:
        date: Date string (default: today)
        
    Returns:
        Formatted header
    """
    from datetime import datetime
    
    if date is None:
        date = datetime.now().strftime('%B %d, %Y')
    
    return f"📊 DAILY STANDUP SUMMARY — {date}\n{'━' * 60}\n"


def format_member_section(
    username: str,
    response: Dict[str, str],
    name: Optional[str] = None
) -> str:
    """
    Format individual member section.
    
    Args:
        username: Username
        response: Parsed response dict
        name: Display name (optional)
        
    Returns:
        Formatted section
    """
    display_name = (name or username).upper()
    
    section = f"""👤 {display_name} (@{username})
Yesterday: {response['yesterday']}
Today: {response['today']}
Blockers: {response['blockers']}
"""
    
    return section


def format_non_responder_section(member: Dict, days_since_response: int = 0) -> str:
    """
    Format non-responder section.
    
    Args:
        member: Member dict
        days_since_response: Days since last response
        
    Returns:
        Formatted section
    """
    username = member.get('username', 'Unknown')
    name = member.get('name', username)
    display_name = name.upper()
    
    section = f"""👤 {display_name} (@{username})"""
    
    if days_since_response > 0:
        section += f"\n⚠️ No response ({days_since_response} days)"
    else:
        section += "\n⚠️ No response"
    
    section += "\n"
    
    return section


def format_blockers_section(blockers: List[Dict]) -> str:
    """
    Format blockers section.
    
    Args:
        blockers: List of blocker dicts
        
    Returns:
        Formatted section
    """
    if not blockers:
        return ""
    
    section = f"\n{'━' * 60}\n\n"
    section += f"🚧 BLOCKERS ({len(blockers)} total):\n"
    
    for blocker in blockers:
        section += f"• @{blocker['member']}: {blocker['description']}\n"
    
    section += "\n"
    
    return section


def format_upgrade_cta(pro_enabled: bool = False) -> str:
    """
    Format upgrade CTA footer.
    
    Args:
        pro_enabled: Whether Pro features are enabled
        
    Returns:
        Formatted CTA
    """
    if pro_enabled:
        # Pro user, show linked tasks CTA
        return """
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💬 Powered by Beads Pro

🔗 Tasks linked automatically
📊 Burndown charts & velocity
🚧 Blocker alerts (Slack/email)

Need help? support@beads.ai
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    else:
        # Free tier, show upgrade CTA
        return """
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💬 Want task auto-linking? Upgrade to Beads Pro
   → Track bd-[id] references automatically
   → Burndown charts, velocity tracking
   → Try free: beads.ai/trial

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""


def show_team_size_limit(max_team_size: int, current_team_size: int) -> str:
    """
    Show team size limit error message.
    
    Args:
        max_team_size: Free tier limit
        current_team_size: Current team size
        
    Returns:
        Error message
    """
    return f"""
═══════════════════════════════════════════════════════════
 TEAM SIZE LIMIT REACHED
═══════════════════════════════════════════════════════════

Your team has {current_team_size} members, but free tier supports max {max_team_size}.

Upgrade to Beads Pro ($50/month per team):
• Unlimited team members
• Auto-link bd-[id] tasks
• Burndown charts & velocity tracking
• Blocker alerts (Slack/email)
• Sprint planning integration

Start 14-day free trial: https://beads.ai/trial

Need help? support@beads.ai
═══════════════════════════════════════════════════════════
"""


def validate_dm_permissions(username: str) -> bool:
    """
    Validate that bot has permission to DM user.
    
    Note: This is a placeholder. In production, this would check
    OpenClaw or platform permissions.
    
    Args:
        username: Username to check
        
    Returns:
        True if DM permission is granted
    """
    # TODO: Implement platform-specific permission checks
    # For now, assume permission is granted
    return True


def validate_channel_access(channel: str) -> bool:
    """
    Validate that bot has permission to post to channel.
    
    Note: This is a placeholder. In production, this would check
    OpenClaw or platform permissions.
    
    Args:
        channel: Channel name to check
        
    Returns:
        True if channel access is granted
    """
    # TODO: Implement platform-specific permission checks
    # For now, assume access is granted
    return True
