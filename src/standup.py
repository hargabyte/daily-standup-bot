#!/usr/bin/env python3
"""
daily-standup-bot — Run async daily standups via chat

Daily standup workflow:
1. DM team members at scheduled time
2. Collect responses via DM
3. Aggregate and post summary to channel
4. Link Beads tasks (Pro tier)
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Import local modules
from scheduler import StandupScheduler, validate_config
from aggregator import (
    parse_standup_response,
    aggregate_standup_summary,
    extract_all_blockers,
    extract_beads_tasks,
    get_non_responders,
    validate_team_size
)
from notifier import (
    StandupNotifier,
    send_dm_prompt,
    send_reminder,
    post_summary,
    show_team_size_limit
)


# Configuration paths
CONFIG_PATH = Path.home() / '.openclaw' / 'skills' / 'daily-standup-bot' / 'config.yaml'
DATA_PATH = Path.home() / '.openclaw' / 'skills' / 'daily-standup-bot' / 'data.json'


def load_config(config_path: Optional[Path] = None) -> Dict:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to config file (default: CONFIG_PATH)
        
    Returns:
        Config dict
    """
    if config_path is None:
        config_path = CONFIG_PATH
    
    if not config_path.exists():
        print(f"Error: Config not found at {config_path}")
        print("Run 'daily-standup-bot --setup' to initialize.")
        sys.exit(1)
    
    try:
        import yaml
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except ImportError:
        print("Error: PyYAML required. Install with: pip install pyyaml")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading config: {e}")
        sys.exit(1)


def save_config(config: Dict, config_path: Optional[Path] = None):
    """
    Save configuration to YAML file.
    
    Args:
        config: Config dict
        config_path: Path to save config
    """
    if config_path is None:
        config_path = CONFIG_PATH
    
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        import yaml
        with open(config_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False)
    except Exception as e:
        print(f"Error saving config: {e}")
        sys.exit(1)


def load_data() -> Dict:
    """Load persistent data (responses, timestamps)."""
    if not DATA_PATH.exists():
        return {
            'responses': {},
            'last_summary_date': None
        }
    
    try:
        with open(DATA_PATH, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading data: {e}")
        return {'responses': {}, 'last_summary_date': None}


def save_data(data: Dict):
    """Save persistent data."""
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(DATA_PATH, 'w') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error saving data: {e}")


def setup_config():
    """Interactive setup wizard."""
    print("🚀 Daily Standup Bot Setup")
    print("=" * 60)
    print()
    
    config = {}
    
    # Team members
    print("Add team members (one per line, empty line to finish):")
    team_members = []
    while True:
        username = input("  Username: ").strip()
        if not username:
            break
        
        timezone = input("  Timezone (e.g., America/Los_Angeles): ").strip() or "America/Los_Angeles"
        name = input("  Display name (optional): ").strip() or username.capitalize()
        
        team_members.append({
            'username': username,
            'name': name,
            'timezone': timezone
        })
    
    config['team_members'] = team_members
    print()
    
    # Schedule
    print("Configure schedule:")
    dm_time = input("  DM time (default 09:00): ").strip() or "09:00"
    summary_time = input("  Summary time (default 10:00): ").strip() or "10:00"
    days = input("  Days (Mon-Fri, press Enter for default): ").strip() or "Mon, Tue, Wed, Thu, Fri"
    
    config['schedule'] = {
        'dm_time': dm_time,
        'summary_time': summary_time,
        'days': [d.strip() for d in days.split(',')]
    }
    print()
    
    # Channels
    summary_channel = input("Summary channel (default #team-standup): ").strip() or "#team-standup"
    config['channels'] = {'summary_channel': summary_channel}
    print()
    
    # Free tier (always enabled initially)
    config['free_tier'] = {
        'enabled': True,
        'max_team_size': 5
    }
    
    # Beads integration (disabled initially)
    config['beads_integration'] = {
        'enabled': False,
        'auto_link_tasks': False
    }
    
    # Save config
    save_config(config)
    
    print()
    print("✅ Configuration saved!")
    print(f"   Location: {CONFIG_PATH}")
    print()
    print("Next steps:")
    print("  1. Edit config manually if needed:")
    print(f"     vim {CONFIG_PATH}")
    print("  2. Test DM to yourself:")
    print("     daily-standup-bot --test-dm @youruser")
    print("  3. Add to cron (9 AM Mon-Fri):")
    print("     0 9 * * 1-5 daily-standup-bot --run")
    print()


def run_standup():
    """Execute daily standup workflow."""
    # Load config
    config = load_config()
    
    # Validate config
    errors = validate_config(config) + validate_team_size(config)
    if errors:
        for error in errors:
            print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
    
    # Initialize scheduler and notifier
    scheduler = StandupScheduler(config)
    notifier = StandupNotifier(config)
    
    # Check if today is an active day
    if not scheduler.is_active_day():
        print("Today is not a standup day (weekend or configured off-days).")
        return
    
    # Get team members
    team_members = config['team_members']
    
    # Load data
    data = load_data()
    
    # Check if we should send DMs or post summary
    now = datetime.now()
    
    # Check if it's DM time
    for member in team_members:
        if scheduler.should_send_dm_now(member):
            # Send DM
            prompt = notifier.send_dm_prompt(member)
            print(f"[DM] Sending to @{member['username']}:")
            print(prompt)
            print()
    
    # Check if it's reminder time
    if scheduler.should_send_reminder_now():
        # Get responders
        responders = list(data.get('responses', {}).keys())
        non_responders = get_non_responders(team_members, responders)
        
        for member in non_responders:
            reminder = notifier.send_reminder(member)
            print(f"[REMINDER] Sending to @{member['username']}:")
            print(reminder)
            print()
    
    # Check if it's summary time
    if scheduler.should_post_summary_now():
        # Load responses
        responses = data.get('responses', {})
        
        if not responses:
            print("No responses collected today. Skipping summary.")
            return
        
        # Get non-responders
        responders = list(responses.keys())
        non_responders = get_non_responders(team_members, responders)
        
        # Generate summary
        summary = aggregate_standup_summary(responses, non_responders, config)
        
        # Post summary
        print(f"[SUMMARY] Posting to {notifier.summary_channel}:")
        print(summary)
        print()
        
        # Clear today's responses
        data['responses'] = {}
        data['last_summary_date'] = now.isoformat()
        save_data(data)
    
    else:
        print("Not time for DMs or summary yet. Check config times.")


def collect_response(username: str, response: str):
    """
    Collect and parse a standup response from a user.
    
    Args:
        username: Username who responded
        response: Their response message
    """
    # Load data
    data = load_data()
    
    # Parse response
    parsed = parse_standup_response(response)
    
    # Store response
    data['responses'][username] = parsed
    
    # Save data
    save_data(data)
    
    print(f"✅ Response collected from @{username}")
    print(f"   Yesterday: {parsed['yesterday']}")
    print(f"   Today: {parsed['today']}")
    print(f"   Blockers: {parsed['blockers']}")


def test_dm(username: str):
    """Send test DM to a user."""
    config = load_config()
    notifier = StandupNotifier(config)
    
    # Create mock member dict
    member = {'username': username, 'name': username.capitalize()}
    
    # Generate test DM
    test_message = notifier.send_test_dm(username)
    
    print(f"[TEST DM] to @{username}:")
    print(test_message)


def test_summary():
    """Generate test summary with mock data."""
    config = load_config()
    
    # Create mock responses
    mock_responses = {
        'alice': {
            'yesterday': 'Finished authentication refactor',
            'today': 'Working on payment integration',
            'blockers': 'None'
        },
        'bob': {
            'yesterday': 'Fixed 3 bugs in search',
            'today': 'Code review + hotfix deploy',
            'blockers': 'Waiting on QA'
        }
    }
    
    # Mock non-responders
    mock_non_responders = [
        {'username': 'charlie', 'name': 'Charlie'}
    ]
    
    # Generate summary
    summary = aggregate_standup_summary(mock_responses, mock_non_responders, config)
    
    print("[TEST SUMMARY]:")
    print(summary)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Run async daily standups via chat'
    )
    
    parser.add_argument('--setup', action='store_true', help='Interactive setup')
    parser.add_argument('--run', action='store_true', help='Execute daily standup')
    parser.add_argument('--test-dm', type=str, help='Send test DM to @username')
    parser.add_argument('--test-summary', action='store_true', help='Generate test summary')
    parser.add_argument('--collect', nargs=2, metavar=('USERNAME', 'RESPONSE'),
                       help='Collect response from user')
    
    args = parser.parse_args()
    
    if args.setup:
        setup_config()
    elif args.run:
        run_standup()
    elif args.test_dm:
        test_dm(args.test_dm)
    elif args.test_summary:
        test_summary()
    elif args.collect:
        collect_response(args.collect[0], args.collect[1])
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
