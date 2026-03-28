"""
Tests for daily-standup-bot skill.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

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
    format_summary_header,
    format_member_section,
    format_non_responder_section,
    format_blockers_section
)


def test_parse_standup_response():
    """Test parsing standup responses."""
    
    # Test case 1: Numbered list
    response1 = """
    1. Yesterday: Finished auth refactor
    2. Today: Working on payment integration
    3. Blockers: Waiting on design mockups
    """
    
    parsed1 = parse_standup_response(response1)
    
    assert 'auth' in parsed1['yesterday'].lower()
    assert 'payment' in parsed1['today'].lower()
    assert 'design' in parsed1['blockers'].lower()
    
    # Test case 2: Casual format
    response2 = "Yesterday I fixed bugs. Today I'm doing code review. No blockers."
    
    parsed2 = parse_standup_response(response2)
    
    assert 'bugs' in parsed2['yesterday'].lower()
    assert 'review' in parsed2['today'].lower()
    assert parsed2['blockers'].lower() in ['none', 'not provided']
    
    print("✓ Parse standup response")


def test_extract_blockers():
    """Test blocker extraction."""
    responses = {
        'alice': {'yesterday': 'X', 'today': 'Y', 'blockers': 'Waiting on design'},
        'bob': {'yesterday': 'X', 'today': 'Y', 'blockers': 'None'},
        'charlie': {'yesterday': 'X', 'today': 'Y', 'blockers': 'Blocked by API limits'}
    }
    
    blockers = extract_all_blockers(responses)
    
    assert len(blockers) == 2
    assert blockers[0]['member'] == 'alice'
    assert 'design' in blockers[0]['description'].lower()
    assert blockers[1]['member'] == 'charlie'
    
    print("✓ Extract blockers")


def test_extract_beads_tasks():
    """Test Beads task extraction."""
    responses = {
        'alice': {
            'yesterday': 'Closed bd-1a2 (auth refactor)',
            'today': 'Working on bd-3b4 (payment)',
            'blockers': 'None'
        },
        'bob': {
            'yesterday': 'Fixed bd-5c6',
            'today': 'Code review',
            'blockers': 'bd-7d8 blocked by QA'
        }
    }
    
    tasks = extract_beads_tasks(responses)
    
    assert 'bd-1a2' in tasks
    assert 'bd-3b4' in tasks
    assert 'bd-5c6' in tasks
    assert 'bd-7d8' in tasks
    
    assert tasks['bd-1a2']['status'] == 'closed'
    assert tasks['bd-3b4']['status'] == 'in progress'
    
    print("✓ Extract Beads tasks")


def test_get_non_responders():
    """Test non-responder identification."""
    team_members = [
        {'username': 'alice', 'name': 'Alice'},
        {'username': 'bob', 'name': 'Bob'},
        {'username': 'charlie', 'name': 'Charlie'}
    ]
    
    responders = ['alice', 'bob']
    
    non_responders = get_non_responders(team_members, responders)
    
    assert len(non_responders) == 1
    assert non_responders[0]['username'] == 'charlie'
    
    print("✓ Get non-responders")


def test_validate_team_size():
    """Test team size validation."""
    config = {
        'team_members': [{'username': f'user{i}'} for i in range(8)],
        'free_tier': {
            'enabled': True,
            'max_team_size': 5
        }
    }
    
    errors = validate_team_size(config)
    
    assert len(errors) > 0
    assert 'team size' in errors[0].lower()
    assert 'upgrade' in errors[0].lower()
    
    print("✓ Validate team size")


def test_format_summary_header():
    """Test summary header formatting."""
    header = format_summary_header()
    
    assert 'DAILY STANDUP SUMMARY' in header
    assert '━' in header
    
    print("✓ Format summary header")


def test_format_member_section():
    """Test member section formatting."""
    response = {
        'yesterday': 'Finished auth',
        'today': 'Working on payments',
        'blockers': 'None'
    }
    
    section = format_member_section('alice', response, 'Alice')
    
    assert 'ALICE' in section
    assert '@alice' in section
    assert 'Finished auth' in section
    assert 'Working on payments' in section
    
    print("✓ Format member section")


def test_format_blockers_section():
    """Test blockers section formatting."""
    blockers = [
        {'member': 'alice', 'description': 'Waiting on design'},
        {'member': 'bob', 'description': 'Blocked by API limits'}
    ]
    
    section = format_blockers_section(blockers)
    
    assert 'BLOCKERS (2 total)' in section
    assert '@alice' in section
    assert '@bob' in section
    
    print("✓ Format blockers section")


def test_aggregate_summary():
    """Test complete summary aggregation."""
    responses = {
        'alice': {
            'yesterday': 'Finished auth',
            'today': 'Working on payments',
            'blockers': 'None'
        }
    }
    
    non_responders = [
        {'username': 'bob', 'name': 'Bob'}
    ]
    
    config = {
        'beads_integration': {'enabled': False},
        'channels': {'summary_channel': '#team-standup'}
    }
    
    summary = aggregate_standup_summary(responses, non_responders, config)
    
    assert 'DAILY STANDUP SUMMARY' in summary
    assert 'ALICE' in summary
    assert 'BOB' in summary
    assert 'No response' in summary
    assert 'Upgrade to Beads Pro' in summary
    
    print("✓ Aggregate summary")


def test_scheduler_timezones():
    """Test scheduler timezone handling."""
    config = {
        'team_members': [
            {'username': 'alice', 'timezone': 'America/Los_Angeles'}
        ],
        'schedule': {
            'dm_time': '09:00',
            'summary_time': '10:00',
            'days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
            'team_timezone': 'America/Los_Angeles'
        },
        'channels': {'summary_channel': '#team-standup'}
    }
    
    scheduler = StandupScheduler(config)
    
    # Should have parsed times correctly
    assert scheduler.dm_time.hour == 9
    assert scheduler.dm_time.minute == 0
    
    # Should normalize days
    assert 0 in scheduler.active_days  # Monday
    
    print("✓ Scheduler timezones")


if __name__ == '__main__':
    print("Running daily-standup-bot tests...")
    print()
    
    test_parse_standup_response()
    test_extract_blockers()
    test_extract_beads_tasks()
    test_get_non_responders()
    test_validate_team_size()
    test_format_summary_header()
    test_format_member_section()
    test_format_blockers_section()
    test_aggregate_summary()
    test_scheduler_timezones()
    
    print()
    print("✅ All tests passed!")
