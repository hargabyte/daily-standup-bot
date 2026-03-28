#!/usr/bin/env python3
"""
Aggregator for daily standup bot.

Parses standup responses and generates formatted summaries.
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Optional


def load_prompt(filename: str) -> str:
    """
    Load AI prompt from file.
    
    Args:
        filename: Prompt filename
        
    Returns:
        Prompt text
    """
    from pathlib import Path
    prompt_path = Path(__file__).parent.parent / 'prompts' / filename
    return prompt_path.read_text()


def call_ai_model(system: str, user: str, model: str = "zai/glm-5", temperature: float = 0.2) -> str:
    """
    Call AI model for parsing standup response.
    
    Note: This is a placeholder. In production, this would integrate with
    OpenClaw's AI runtime.
    
    For now, returns mock parsed JSON for testing.
    
    Args:
        system: System prompt
        user: User message (standup response)
        model: AI model to use
        temperature: Temperature for generation
        
    Returns:
        JSON string with parsed response
    """
    # TODO: Integrate with OpenClaw AI runtime once gateway is fixed
    
    # Mock parsing with regex for testing
    return _mock_parse_response(user)


def _mock_parse_response(response: str) -> str:
    """
    Mock response parser for testing (before AI integration).
    
    Args:
        response: User's standup response
        
    Returns:
        JSON string with parsed fields
    """
    # Lowercase for easier matching
    response_lower = response.lower()
    
    # Remove numbered list prefixes for easier parsing
    response_clean = re.sub(r'\d+\.\s+', '', response_lower)
    
    # Extract yesterday (handle "Yesterday:" format)
    yesterday_match = re.search(
        r'(?:yesterday|yest)[\s:]+(.+?)(?:today|blockers|$)',
        response_clean,
        re.IGNORECASE | re.MULTILINE
    )
    yesterday = yesterday_match.group(1).strip() if yesterday_match else "Not provided"
    
    # Extract today (handle "Today:" format)
    today_match = re.search(
        r'(?:today|tod)[\s:]+(.+?)(?:blockers|yesterday|$)',
        response_clean,
        re.IGNORECASE | re.MULTILINE
    )
    today = today_match.group(1).strip() if today_match else "Not provided"
    
    # Extract blockers (handle "Blockers:" format)
    blockers_match = re.search(
        r'(?:blockers?|blocks?|blocked)[\s:]+(.+)',
        response_clean,
        re.IGNORECASE | re.MULTILINE
    )
    blockers = blockers_match.group(1).strip() if blockers_match else "None"
    
    # Check for "none", "no blockers", etc.
    if re.search(r'\b(none|no blockers|no blocks|nothing)\b', blockers, re.IGNORECASE):
        blockers = "None"
    
    # Clean up
    yesterday = yesterday[:200] if yesterday != "Not provided" else "Not provided"
    today = today[:200] if today != "Not provided" else "Not provided"
    blockers = blockers[:200] if blockers != "None" else "None"
    
    # Capitalize first letter
    yesterday = yesterday[0].upper() + yesterday[1:] if len(yesterday) > 1 else yesterday
    today = today[0].upper() + today[1:] if len(today) > 1 else today
    blockers = blockers[0].upper() + blockers[1:] if len(blockers) > 1 else blockers
    
    return json.dumps({
        'yesterday': yesterday,
        'today': today,
        'blockers': blockers
    })


def parse_standup_response(response: str) -> Dict[str, str]:
    """
    Parse user's standup response into structured format.
    
    Args:
        response: User's standup message
        
    Returns:
        dict with 'yesterday', 'today', 'blockers'
    """
    prompt = load_prompt('parse-standup.txt')
    
    # Call AI (or mock for now)
    ai_response_text = call_ai_model(
        system=prompt,
        user=response,
        temperature=0.2
    )
    
    # Parse JSON response
    try:
        parsed = json.loads(ai_response_text)
    except json.JSONDecodeError:
        # Fallback to mock parsing
        parsed = json.loads(_mock_parse_response(response))
    
    return {
        'yesterday': parsed.get('yesterday', 'Not provided'),
        'today': parsed.get('today', 'Not provided'),
        'blockers': parsed.get('blockers', 'None')
    }


def aggregate_standup_summary(
    responses: Dict[str, Dict[str, str]],
    non_responders: List[Dict],
    config: Dict
) -> str:
    """
    Create formatted summary from all responses.
    
    Args:
        responses: Dict mapping usernames to parsed responses
        non_responders: List of members who didn't respond
        config: Config dict (for Pro features)
        
    Returns:
        Formatted summary string
    """
    summary = []
    
    # Header
    today = datetime.now().strftime('%B %d, %Y')
    summary.append(f"📊 DAILY STANDUP SUMMARY — {today}")
    summary.append("━" * 60)
    summary.append("")
    
    # Individual summaries
    for username, response in responses.items():
        # Capitalize username
        username_display = username.upper()
        
        summary.append(f"👤 {username_display} (@{username})")
        summary.append(f"Yesterday: {response['yesterday']}")
        summary.append(f"Today: {response['today']}")
        summary.append(f"Blockers: {response['blockers']}")
        summary.append("")
    
    # Non-responders
    if non_responders:
        for member in non_responders:
            username = member.get('username', 'Unknown')
            name = member.get('name', username)
            name_display = name.upper()
            
            summary.append(f"👤 {name_display} (@{username})")
            summary.append("⚠️ No response")
            summary.append("")
    
    # Extract all blockers
    all_blockers = extract_all_blockers(responses)
    
    if all_blockers:
        summary.append("━" * 60)
        summary.append("")
        summary.append(f"🚧 BLOCKERS ({len(all_blockers)} total):")
        
        for blocker in all_blockers:
            summary.append(f"• @{blocker['member']}: {blocker['description']}")
        
        summary.append("")
    
    # Beads Pro integration (upgrade CTA)
    if config.get('beads_integration', {}).get('enabled', False):
        # Auto-link tasks in responses
        linked_tasks = extract_beads_tasks(responses)
        
        if linked_tasks:
            summary.append("━" * 60)
            summary.append("")
            summary.append("🔗 LINKED TASKS (Beads):")
            
            for task_id, task_info in linked_tasks.items():
                status_icon = "✅" if task_info['status'] == 'closed' else "○"
                summary.append(f"{status_icon} {task_id}: {task_info['description']} [{task_info['status'].upper()}]")
            
            summary.append("")
    
    # Footer with upgrade CTA
    summary.append("━" * 60)
    summary.append("")
    summary.append("💬 Want task auto-linking? Upgrade to Beads Pro")
    summary.append("   → Track bd-[id] references automatically")
    summary.append("   → Burndown charts, velocity tracking")
    summary.append("   → Try free: beads.ai/trial")
    summary.append("")
    summary.append("━" * 60)
    
    return '\n'.join(summary)


def extract_all_blockers(responses: Dict[str, Dict[str, str]]) -> List[Dict]:
    """
    Extract all blockers from responses.
    
    Args:
        responses: Dict mapping usernames to parsed responses
        
    Returns:
        List of blocker dicts with 'member' and 'description'
    """
    blockers = []
    
    for username, response in responses.items():
        blocker_text = response.get('blockers', '').strip()
        
        # Skip if no blockers
        if not blocker_text or blocker_text.lower() in ['none', 'not provided']:
            continue
        
        blockers.append({
            'member': username,
            'description': blocker_text
        })
    
    return blockers


def extract_beads_tasks(responses: Dict[str, Dict[str, str]]) -> Dict[str, Dict]:
    """
    Extract Beads task IDs from responses.
    
    Args:
        responses: Dict mapping usernames to parsed responses
        
    Returns:
        Dict mapping task IDs to task info
    """
    tasks = {}
    
    # Regex for Beads task IDs: bd-[id] or beads:[id]
    task_pattern = re.compile(r'(?:bd-|beads:)([\w-]+)', re.IGNORECASE)
    
    for username, response in responses.items():
        for field in ['yesterday', 'today', 'blockers']:
            text = response.get(field, '')
            
            matches = task_pattern.findall(text)
            
            for task_id in matches:
                full_id = f"bd-{task_id}"
                
                # Extract context around task ID
                words = text.split()
                context_words = []
                for word in words:
                    if full_id.lower() in word.lower() or task_id.lower() in word.lower():
                        context_words.append(word)
                
                description = ' '.join(context_words) if context_words else task_id
                
                # Determine status (rough heuristic)
                if any(keyword in text.lower() for keyword in ['closed', 'done', 'finished']):
                    status = 'closed'
                elif any(keyword in text.lower() for keyword in ['blocked', 'waiting']):
                    status = 'blocked'
                else:
                    status = 'in progress'
                
                tasks[full_id] = {
                    'description': description[:100],
                    'status': status,
                    'member': username
                }
    
    return tasks


def get_non_responders(
    team_members: List[Dict],
    responders: List[str]
) -> List[Dict]:
    """
    Get list of team members who haven't responded.
    
    Args:
        team_members: List of all team member dicts
        responders: List of usernames who responded
        
    Returns:
        List of non-responder dicts
    """
    non_responders = []
    
    for member in team_members:
        username = member.get('username')
        
        if username not in responders:
            non_responders.append(member)
    
    return non_responders


def validate_team_size(config: Dict) -> List[str]:
    """
    Validate team size against free tier limits.
    
    Args:
        config: Config dict
        
    Returns:
        List of error messages (empty if valid)
    """
    errors = []
    
    free_tier = config.get('free_tier', {})
    
    if free_tier.get('enabled', False):
        max_team_size = free_tier.get('max_team_size', 5)
        team_members = config.get('team_members', [])
        
        if len(team_members) > max_team_size:
            errors.append(
                f"Team size ({len(team_members)}) exceeds free tier limit ({max_team_size}). "
                f"Upgrade to Beads Pro ($50/month) for unlimited team members. "
                f"Start 14-day free trial: https://beads.ai/trial"
            )
    
    return errors
