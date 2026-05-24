"""
Copy generation engine — creates new email variants based on winning frameworks.
Takes the extracted frameworks + campaign data and generates test variants.
"""
from __future__ import annotations

import anthropic
from analyzer import strip_html, format_campaign_for_prompt


VARIANT_GENERATION_PROMPT = """You are an expert cold email copywriter. You have analyzed campaign performance data and identified winning frameworks.

Your job: generate NEW email variants to test based on what's already working.

## Winning Frameworks (extracted from actual performance data):

{frameworks_summary}

## Top Performing Emails (the actual copy that's getting replies):

{top_emails}

## Your Generation Tasks:

For each winning framework identified, generate:
1. **5 new Step 1 (opener) variants** — same structural framework, different angles/hooks/personalization
2. **3 new follow-up variants** — different follow-up approaches that reference the opener's angle
3. **Subject line variants** — 5 new subject lines per framework following the winning pattern

## Rules:
- Keep the STRUCTURE of the winning framework — change the words, keep the skeleton
- Every email must be 50-120 words (the sweet spot from your data)
- Use {{firstName}}, {{companyName}}, {{title}} as merge fields
- No links, no images, no HTML — plain text only
- Each variant should test ONE different variable (hook, angle, CTA, tone)
- Label what each variant is testing so the user knows what to compare

## Output Format:

# Generated Test Variants

## Based on Framework: "[Name]"
**Original avg reply rate:** X.X%
**What made it work:** [1 sentence]

### Step 1 Variants (Openers)

**Variant A — Testing: [what's different]**
Subject: [subject line]
```
[email body]
```

**Variant B — Testing: [what's different]**
Subject: [subject line]
```
[email body]
```

[Continue for 5 variants]

### Follow-Up Variants

**Follow-up A — Testing: [what's different]**
```
[email body - no subject, same thread]
```

[Continue for 3 variants]

### Subject Line Tests
| # | Subject Line | What It Tests |
|---|-------------|--------------|
| 1 | ... | ... |
| 2 | ... | ... |
| 3 | ... | ... |
| 4 | ... | ... |
| 5 | ... | ... |

[Repeat for each winning framework]

---

## A/B Testing Plan

For each framework, recommend:
1. Which variant to test FIRST (highest expected uplift)
2. Minimum sample size needed (emails to send before judging)
3. What "winning" looks like for this test
4. What to do if none beat the control
"""


SEGMENT_VARIANT_PROMPT = """You are generating cold email variants tailored to a SPECIFIC persona/segment.

## Target Segment: {segment_name}
## What works for this segment (from data): {segment_insights}

## Winning Framework Being Adapted:
{framework_details}

## Original Top-Performing Email (for a different segment):
{original_email}

## Your Task:
Rewrite this email for the target segment. Adjust:
- Language/jargon to match their world
- Pain points to match their specific problems
- Social proof to match their peer set
- CTA to match their buying process

Generate 3 variants:
1. **Conservative** — minimal changes, just swap segment-specific language
2. **Moderate** — same structure, different angle for this persona
3. **Bold** — same framework, completely fresh take for this audience

## Output each variant with:
- Subject line
- Email body (50-120 words, plain text, merge fields)
- What's different from the original
- Why it should work for this segment
"""


def generate_variants(
    campaigns: list[dict],
    frameworks_md: str,
    api_key: str,
    win_threshold: float = 2.0,
) -> str:
    """
    Generate new email variants based on winning frameworks.
    Returns markdown with all generated variants.
    """
    client = anthropic.Anthropic(api_key=api_key)

    # Get top performers for context
    sorted_camps = sorted(campaigns, key=lambda c: c["reply_rate"], reverse=True)
    top_5 = sorted_camps[:5]
    top_emails_text = "\n\n".join(format_campaign_for_prompt(c) for c in top_5)

    print("\n  Generating new test variants based on winning frameworks...")

    prompt = VARIANT_GENERATION_PROMPT.format(
        frameworks_summary=frameworks_md[:3000],  # Truncate if needed
        top_emails=top_emails_text,
    )

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=6000,
        messages=[{"role": "user", "content": prompt}],
    )

    variants_md = response.content[0].text
    print("  Generated variants for all winning frameworks")

    return variants_md


def generate_segment_variants(
    campaigns: list[dict],
    frameworks_md: str,
    persona_md: str,
    api_key: str,
    win_threshold: float = 2.0,
) -> str:
    """
    Generate variants tailored to specific segments that are underperforming or untested.
    Returns markdown with segment-specific variants.
    """
    client = anthropic.Anthropic(api_key=api_key)

    sorted_camps = sorted(campaigns, key=lambda c: c["reply_rate"], reverse=True)
    top_email = format_campaign_for_prompt(sorted_camps[0]) if sorted_camps else ""

    print("  Generating segment-specific variants...")

    # Ask Claude to identify underperforming segments and generate for them
    prompt = f"""Based on this persona/segment analysis:

{persona_md[:2000]}

And these winning frameworks:

{frameworks_md[:2000]}

And this top-performing email:

{top_email}

Identify the 2-3 segments that either:
1. Have fewer than 3 campaigns (undertested)
2. Have reply rates below the overall average (underperforming)

For each identified segment, generate 3 email variants that apply the winning framework to that specific audience.

Format each as:
## [Segment Name] — New Variants

**Why this segment needs attention:** [1 sentence]
**Framework being adapted:** [which one]

**Variant 1 — [approach]**
Subject: [subject line]
```
[email body, 50-120 words, plain text with merge fields]
```

**Variant 2 — [approach]**
Subject: [subject line]
```
[email body]
```

**Variant 3 — [approach]**
Subject: [subject line]
```
[email body]
```

**Testing recommendation:** [what to test first, how many sends, what to measure]
"""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )

    segment_variants_md = response.content[0].text
    print("  Generated segment-specific variants")

    return segment_variants_md
