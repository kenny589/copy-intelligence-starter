"""
AI-powered copy analysis engine.
Takes campaign data and extracts winning frameworks using Claude.
"""
from __future__ import annotations

import re
import anthropic


FRAMEWORK_EXTRACTION_PROMPT = """You are a cold email copy analyst. You have data from {campaign_count} email campaigns with {total_sent:,} total sends and {total_replies:,} total replies.

Your job: analyze the TOP PERFORMING campaigns and extract the repeatable frameworks that drive replies.

## Top Performing Campaigns (sorted by reply rate):

{top_campaigns}

## Your Analysis Tasks:

1. **Identify 3-7 distinct frameworks** — look for structural patterns across winning emails (opening style, value prop framing, CTA type, tone, length)
2. **Name each framework** — give it a memorable name that captures the pattern
3. **Show what makes it work** — structure, key elements, why it triggers replies
4. **Map to personas/segments** — if campaign names reveal the target audience, note which frameworks work for which segments
5. **Extract subject line patterns** — what patterns appear in high-performing subject lines
6. **Identify CTA patterns** — what types of asks get responses

## Output Format:

Write your analysis as a markdown document with this structure:

# Your Winning Copy Frameworks

## Overview
- Total campaigns analyzed: X
- Top performers (>{win_threshold}% reply rate): X
- Average reply rate of winners: X%
- Key insight: [one sentence summary of what your data shows]

## Framework 1: "[Name]" (avg X.X% reply rate)
**Used in:** [which campaigns]
**Best for:** [persona/segment if identifiable]
**Pattern:**
- Opening: [how it starts]
- Value prop: [how it positions the offer]
- CTA: [how it asks]
- Tone: [formal/casual/consultative]
- Length: [short/medium/long]

**Why it works:** [1-2 sentences]

**Example from your data:**
[paste the actual email that best represents this framework]

[Repeat for each framework]

## Subject Line Patterns
| Pattern | Example | Avg Reply Rate |
|---------|---------|---------------|
| ... | ... | ... |

## What's NOT Working
[Identify patterns in your WORST performing campaigns — what to avoid]

## Recommendations
1. [Specific recommendation based on the data]
2. [...]
3. [...]
"""


PERSONA_BREAKDOWN_PROMPT = """You are analyzing cold email campaign data to identify what works for different personas and segments.

## Campaign Data:

{campaign_data}

## Your Tasks:

1. **Parse campaign names** for persona/segment signals (job titles, industries, company sizes, verticals)
2. **Group campaigns** by detected segment
3. **Compare performance** across segments
4. **Identify gaps** — segments with no campaigns or poor performance

## Output Format:

# Copy Performance by Persona & Segment

## Detected Segments
[List all personas/segments you identified from campaign names]

## Segment Breakdown

### [Segment 1]
- Campaigns: X
- Total sent: X
- Average reply rate: X%
- Best framework: [which approach works]
- Best subject line: [pattern]
- Key insight: [what's unique about this audience]

[Repeat for each segment]

## Cross-Segment Insights
- [What works universally]
- [What only works for specific segments]
- [Biggest performance gaps between segments]

## Untapped Opportunities
- [Segments with too few campaigns]
- [Frameworks that haven't been tested on certain segments]
"""


def strip_html(text: str) -> str:
    """Remove HTML tags from email body, preserving readability."""
    if not text:
        return ""
    # Replace <br>, <br/>, </div>, </p> with newlines
    text = re.sub(r'<br\s*/?>', '\n', text)
    text = re.sub(r'</(?:div|p)>', '\n', text)
    # Remove all remaining tags
    text = re.sub(r'<[^>]+>', '', text)
    # Clean up multiple newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Decode HTML entities
    text = text.replace('&gt;', '>').replace('&lt;', '<').replace('&amp;', '&').replace('&nbsp;', ' ')
    return text.strip()


def format_campaign_for_prompt(campaign: dict) -> str:
    """Format a single campaign for the AI prompt."""
    lines = [
        f"### {campaign['name']}",
        f"Reply rate: {campaign['reply_rate']}% | Sent: {campaign['sent']:,} | Replies: {campaign['replies']}",
        "",
    ]
    for step in campaign.get("sequences", []):
        subject = step.get("subject", "(no subject)")
        body = strip_html(step.get("body", ""))
        lines.append(f"**Step {step.get('step_number', '?')} | Subject: {subject}**")
        lines.append(body[:1500])  # Truncate very long emails
        lines.append("")

    return "\n".join(lines)


def extract_frameworks(
    campaigns: list[dict],
    api_key: str,
    win_threshold: float = 2.0,
) -> tuple[str, str, str]:
    """
    Analyze campaigns and extract winning frameworks.
    Returns (frameworks_md, persona_md, recommendations_md).
    """
    client = anthropic.Anthropic(api_key=api_key)

    # Sort by reply rate, take top performers
    sorted_camps = sorted(campaigns, key=lambda c: c["reply_rate"], reverse=True)
    winners = [c for c in sorted_camps if c["reply_rate"] >= win_threshold]
    top_n = sorted_camps[:20]  # Always analyze top 20 regardless

    total_sent = sum(c["sent"] for c in campaigns)
    total_replies = sum(c["replies"] for c in campaigns)

    # Format top campaigns for prompt
    top_campaigns_text = "\n\n".join(format_campaign_for_prompt(c) for c in top_n)

    print(f"\n  Analyzing {len(top_n)} top campaigns with Claude...")
    print(f"  Winners (>{win_threshold}% reply rate): {len(winners)}")
    print(f"  Total data: {total_sent:,} sends, {total_replies:,} replies")

    # Framework extraction
    framework_prompt = FRAMEWORK_EXTRACTION_PROMPT.format(
        campaign_count=len(campaigns),
        total_sent=total_sent,
        total_replies=total_replies,
        top_campaigns=top_campaigns_text,
        win_threshold=win_threshold,
    )

    framework_response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        messages=[{"role": "user", "content": framework_prompt}],
    )
    frameworks_md = framework_response.content[0].text

    # Persona breakdown
    all_campaigns_text = "\n\n".join(
        f"- **{c['name']}** | Reply: {c['reply_rate']}% | Sent: {c['sent']:,}"
        for c in sorted_camps
    )
    persona_prompt = PERSONA_BREAKDOWN_PROMPT.format(campaign_data=all_campaigns_text)

    print("  Extracting persona/segment breakdown...")
    persona_response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=3000,
        messages=[{"role": "user", "content": persona_prompt}],
    )
    persona_md = persona_response.content[0].text

    # Recommendations
    recommendations_md = generate_recommendations(campaigns, winners, frameworks_md)

    return frameworks_md, persona_md, recommendations_md


def generate_recommendations(
    all_campaigns: list[dict],
    winners: list[dict],
    frameworks_md: str,
) -> str:
    """Generate actionable recommendations based on the analysis."""
    total_sent = sum(c["sent"] for c in all_campaigns)
    avg_reply = (sum(c["replies"] for c in all_campaigns) / total_sent * 100) if total_sent > 0 else 0
    winner_avg = (
        sum(c["reply_rate"] for c in winners) / len(winners)
        if winners else 0
    )

    lines = [
        "# Recommendations",
        "",
        "## Your Numbers",
        f"- Total campaigns analyzed: {len(all_campaigns)}",
        f"- Total emails sent: {total_sent:,}",
        f"- Overall reply rate: {avg_reply:.2f}%",
        f"- Winner avg reply rate: {winner_avg:.2f}%",
        f"- Top performer: {all_campaigns[0]['name'] if all_campaigns else 'N/A'} ({all_campaigns[0]['reply_rate'] if all_campaigns else 0}%)",
        "",
        "## Next Steps",
        "",
        "1. **Double down on winners** — take your top 2-3 frameworks and create new campaigns using the same structure for untested segments",
        "2. **Kill underperformers** — any campaign below 1% reply rate after 200+ sends is unlikely to recover. Pause and reallocate.",
        "3. **A/B test within frameworks** — don't test random copy. Test variations WITHIN your winning framework (different hooks, same structure).",
        "4. **Segment deeper** — if a framework works for one persona, test it on adjacent personas with adjusted language.",
        "5. **Track over time** — re-run this analysis monthly to see if new patterns emerge as you scale.",
        "",
        "## Quick Wins",
        "",
        "- Take your #1 performing email and rewrite it for 3 different personas",
        "- Take your best subject line pattern and apply it to your 3 worst-performing campaigns",
        "- If any campaign has >3% reply rate, immediately scale it (more leads, more sending accounts)",
    ]

    return "\n".join(lines)
