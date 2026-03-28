#!/usr/bin/env python3
"""
Scheduler for daily standup bot.

Handles timezones, scheduling logic, and determining when to send DMs/post summaries.
"""

import pytz
from datetime import datetime, time, timedelta
from typing import List, Dict, Optional


class StandupScheduler:
    """Manages daily standup scheduling."""
    
    def __init__(self, config: Dict):
        """
        Initialize scheduler from config.
        
        Args:
            config: Loaded config.yaml dict
        """
        self.team_members = config.get('team_members', [])
        self.schedule = config.get('schedule', {})
        self.channels = config.get('channels', {})
        
        # Parse schedule times
        self.dm_time = self._parse_time(self.schedule.get('dm_time', '09:00'))
        self.summary_time = self._parse_time(self.schedule.get('summary_time', '10:00'))
        self.reminder_time = self._parse_time(self.schedule.get('reminder_time', '09:45'))
        
        # Parse active days
        self.active_days = self.schedule.get('days', ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'])
        self.active_days = self._normalize_days(self.active_days)
        
        # Get team timezone for summary posting
        team_timezone = self.schedule.get('team_timezone', 'America/Los_Angeles')
        self.team_tz = pytz.timezone(team_timezone)
    
    def _parse_time(self, time_str: str) -> time:
        """
        Parse time string (e.g., "09:00") to time object.
        
        Args:
            time_str: Time in HH:MM format
            
        Returns:
            time object
        """
        hour, minute = map(int, time_str.split(':'))
        return time(hour=hour, minute=minute)
    
    def _normalize_days(self, days: List[str]) -> List[int]:
        """
        Normalize day names to ISO weekday numbers (0=Monday, 6=Sunday).
        
        Args:
            days: List of day names (Mon, Tue, etc.)
            
        Returns:
            List of weekday numbers
        """
        day_map = {
            'mon': 0, 'tue': 1, 'wed': 2, 'thu': 3, 'fri': 4, 'sat': 5, 'sun': 6,
            'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3, 'friday': 4,
            'saturday': 5, 'sunday': 6
        }
        
        normalized = []
        for day in days:
            day_lower = day.lower()
            if day_lower in day_map:
                normalized.append(day_map[day_lower])
        
        return sorted(normalized)
    
    def is_active_day(self, dt: Optional[datetime] = None) -> bool:
        """
        Check if current day is an active standup day.
        
        Args:
            dt: Datetime to check (default: now)
            
        Returns:
            True if today is an active standup day
        """
        if dt is None:
            dt = datetime.now(self.team_tz)
        
        return dt.weekday() in self.active_days
    
    def get_dm_time_for_member(self, member: Dict, dt: Optional[datetime] = None) -> datetime:
        """
        Get DM time for a specific team member (in their timezone).
        
        Args:
            member: Member dict with 'username' and 'timezone'
            dt: Datetime to calculate for (default: today)
            
        Returns:
            datetime object for when to DM this member
        """
        if dt is None:
            dt = datetime.now(self.team_tz)
        
        # Get member's timezone
        member_tz_str = member.get('timezone', 'America/Los_Angeles')
        member_tz = pytz.timezone(member_tz_str)
        
        # Create datetime in member's timezone at DM time
        member_time = member_tz.localize(
            datetime.combine(dt.date(), self.dm_time)
        )
        
        return member_time
    
    def get_summary_time(self, dt: Optional[datetime] = None) -> datetime:
        """
        Get summary posting time (in team timezone).
        
        Args:
            dt: Datetime to calculate for (default: today)
            
        Returns:
            datetime object for when to post summary
        """
        if dt is None:
            dt = datetime.now(self.team_tz)
        
        # Create datetime in team's timezone at summary time
        summary_dt = self.team_tz.localize(
            datetime.combine(dt.date(), self.summary_time)
        )
        
        return summary_dt
    
    def get_reminder_time(self, dt: Optional[datetime] = None) -> datetime:
        """
        Get reminder time for non-responders.
        
        Args:
            dt: Datetime to calculate for (default: today)
            
        Returns:
            datetime object for when to send reminders
        """
        if dt is None:
            dt = datetime.now(self.team_tz)
        
        # Create datetime in team's timezone at reminder time
        reminder_dt = self.team_tz.localize(
            datetime.combine(dt.date(), self.reminder_time)
        )
        
        return reminder_dt
    
    def get_time_until_dm(self, member: Dict, dt: Optional[datetime] = None) -> timedelta:
        """
        Get time until next DM for a member.
        
        Args:
            member: Member dict
            dt: Current datetime (default: now)
            
        Returns:
            timedelta until next DM
        """
        if dt is None:
            dt = datetime.now(self.team_tz)
        
        dm_time = self.get_dm_time_for_member(member, dt)
        
        if dm_time <= dt:
            # DM time already passed today, schedule for tomorrow
            dm_time += timedelta(days=1)
        
        return dm_time - dt
    
    def get_time_until_summary(self, dt: Optional[datetime] = None) -> timedelta:
        """
        Get time until next summary post.
        
        Args:
            dt: Current datetime (default: now)
            
        Returns:
            timedelta until next summary
        """
        if dt is None:
            dt = datetime.now(self.team_tz)
        
        summary_time = self.get_summary_time(dt)
        
        if summary_time <= dt:
            # Summary time already passed today, schedule for tomorrow
            summary_time += timedelta(days=1)
        
        return summary_time - dt
    
    def should_send_dm_now(self, member: Dict, dt: Optional[datetime] = None) -> bool:
        """
        Check if it's time to DM a member.
        
        Args:
            member: Member dict
            dt: Current datetime (default: now)
            
        Returns:
            True if DM should be sent now
        """
        if dt is None:
            dt = datetime.now(self.team_tz)
        
        # Check if today is an active day
        if not self.is_active_day(dt):
            return False
        
        # Get DM time for this member
        dm_time = self.get_dm_time_for_member(member, dt)
        
        # Check if we're within 1 minute of DM time
        return abs((dt - dm_time).total_seconds()) < 60
    
    def should_post_summary_now(self, dt: Optional[datetime] = None) -> bool:
        """
        Check if it's time to post summary.
        
        Args:
            dt: Current datetime (default: now)
            
        Returns:
            True if summary should be posted now
        """
        if dt is None:
            dt = datetime.now(self.team_tz)
        
        # Check if today is an active day
        if not self.is_active_day(dt):
            return False
        
        # Get summary time
        summary_time = self.get_summary_time(dt)
        
        # Check if we're within 1 minute of summary time
        return abs((dt - summary_time).total_seconds()) < 60
    
    def should_send_reminder_now(self, dt: Optional[datetime] = None) -> bool:
        """
        Check if it's time to send reminders.
        
        Args:
            dt: Current datetime (default: now)
            
        Returns:
            True if reminders should be sent now
        """
        if dt is None:
            dt = datetime.now(self.team_tz)
        
        # Check if today is an active day
        if not self.is_active_day(dt):
            return False
        
        # Get reminder time
        reminder_time = self.get_reminder_time(dt)
        
        # Check if we're within 1 minute of reminder time
        return abs((dt - reminder_time).total_seconds()) < 60


def validate_config(config: Dict) -> List[str]:
    """
    Validate configuration and return list of errors.
    
    Args:
        config: Config dict
        
    Returns:
        List of error messages (empty if valid)
    """
    errors = []
    
    # Check team_members
    if 'team_members' not in config:
        errors.append("Missing 'team_members' in config")
    elif not isinstance(config['team_members'], list):
        errors.append("'team_members' must be a list")
    elif len(config['team_members']) == 0:
        errors.append("'team_members' cannot be empty")
    
    # Check schedule
    if 'schedule' not in config:
        errors.append("Missing 'schedule' in config")
    else:
        schedule = config['schedule']
        
        if 'dm_time' not in schedule:
            errors.append("Missing 'dm_time' in schedule")
        
        if 'summary_time' not in schedule:
            errors.append("Missing 'summary_time' in schedule")
        
        if 'days' not in schedule:
            errors.append("Missing 'days' in schedule")
    
    # Check channels
    if 'channels' not in config:
        errors.append("Missing 'channels' in config")
    elif 'summary_channel' not in config['channels']:
        errors.append("Missing 'summary_channel' in channels")
    
    # Check free tier limits
    if config.get('free_tier', {}).get('enabled', False):
        max_team_size = config['free_tier'].get('max_team_size', 5)
        team_size = len(config.get('team_members', []))
        
        if team_size > max_team_size:
            errors.append(
                f"Team size ({team_size}) exceeds free tier limit ({max_team_size}). "
                f"Upgrade to Beads Pro: https://beads.ai/trial"
            )
    
    return errors
