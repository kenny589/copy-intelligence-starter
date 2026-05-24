#!/usr/bin/env python3
"""
Copy Intelligence Starter Kit — Main Entry Point

Connects to your Instantly or SmartLead account, pulls campaign data,
extracts winning copy frameworks, and generates new test variants.

Usage:
    python analyze.py              # Full pipeline (analyze + generate)
    python analyze.py --analyze    # Analysis only (no variant generation)
    python analyze.py --generate   # Generate only (requires previous analysis)
"""
from __future__ import annotations

import os
import sys
import csv
import argparse
from pathlib import Path

from dotenv import load_dotenv

from platforms import InstantlyClient, SmartLeadClient
from analyzer import extract_frameworks, strip_html
from generator import generate_variants, generate_segment_variants


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Copy Intelligence Starter Kit")
    parser.add_argument("--analyze", action="store_true", help="Analysis only (no variant generation)")
    parser.add_argument("--generate", action="store_true", help="Generate only (requires previous analysis)")
    args = parser.parse_args()

    platform = os.getenv("PLATFORM", "instantly").lower()
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    min_sends = int(os.getenv("MIN_SENDS", "50"))
    win_threshold = float(os.getenv("WIN_THRESHOLD", "2.0"))

    if not anthropic_key:
        print("ERROR: ANTHROPIC_API_KEY is required in .env")
        sys.exit(1)

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    # Header
    print(f"\n{'='*60}")
    print(f"  COPY INTELLIGENCE STARTER KIT")
    print(f"  Platform: {platform.upper()}")
    print(f"  Min sends: {min_sends} | Win threshold: {win_threshold}%")
    print(f"{'='*60}\n")

    # Step 1: Pull data
    print("[1/5] Pulling campaign data...")

    if platform == "instantly":
        api_key = os.getenv("INSTANTLY_API_KEY")
        if not api_key:
            print("ERROR: INSTANTLY_API_KEY is required in .env")
            sys.exit(1)
        client = InstantlyClient(api_key)
    elif platform == "smartlead":
        api_key = os.getenv("SMARTLEAD_API_KEY")
        if not api_key:
            print("ERROR: SMARTLEAD_API_KEY is required in .env")
            sys.exit(1)
        client = SmartLeadClient(api_key)
    else:
        print(f"ERROR: Unknown platform '{platform}'. Use 'instantly' or 'smartlead'.")
        sys.exit(1)

    campaigns = client.pull_all_data(min_sends=min_sends)

    if not campaigns:
        print("\nNo campaigns found with enough data. Try lowering MIN_SENDS in .env")
        sys.exit(1)

    # Step 2: Save raw data
    print("\n[2/5] Saving raw campaign data...")
    csv_path = output_dir / "campaign_data.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "campaign_name", "platform", "status", "sent", "replies",
            "bounces", "reply_rate", "bounce_rate", "step_number",
            "subject", "body_preview",
        ])
        for camp in campaigns:
            if camp["sequences"]:
                for step in camp["sequences"]:
                    body_clean = strip_html(step.get("body", ""))
                    writer.writerow([
                        camp["name"], camp["platform"], camp["status"],
                        camp["sent"], camp["replies"], camp["bounces"],
                        camp["reply_rate"], camp["bounce_rate"],
                        step.get("step_number", ""),
                        step.get("subject", ""),
                        body_clean[:300],
                    ])
            else:
                writer.writerow([
                    camp["name"], camp["platform"], camp["status"],
                    camp["sent"], camp["replies"], camp["bounces"],
                    camp["reply_rate"], camp["bounce_rate"],
                    "", "", "",
                ])
    print(f"  Saved to {csv_path}")

    # Step 3: AI framework extraction
    print("\n[3/5] Running AI framework extraction...")
    frameworks_md, persona_md, recommendations_md = extract_frameworks(
        campaigns, anthropic_key, win_threshold
    )

    (output_dir / "winning_frameworks.md").write_text(frameworks_md, encoding="utf-8")
    (output_dir / "persona_breakdown.md").write_text(persona_md, encoding="utf-8")
    (output_dir / "recommendations.md").write_text(recommendations_md, encoding="utf-8")

    if args.analyze:
        print_summary(campaigns, win_threshold, generate=False)
        return

    # Step 4: Generate new variants based on winning frameworks
    print("\n[4/5] Generating new test variants from winning frameworks...")
    variants_md = generate_variants(campaigns, frameworks_md, anthropic_key, win_threshold)
    (output_dir / "new_variants.md").write_text(variants_md, encoding="utf-8")

    # Step 5: Generate segment-specific variants for gaps
    print("\n[5/5] Generating segment-specific variants for undertested audiences...")
    segment_variants_md = generate_segment_variants(
        campaigns, frameworks_md, persona_md, anthropic_key, win_threshold
    )
    (output_dir / "segment_variants.md").write_text(segment_variants_md, encoding="utf-8")

    print_summary(campaigns, win_threshold, generate=True)


def print_summary(campaigns: list[dict], win_threshold: float, generate: bool = True):
    """Print final summary."""
    sorted_camps = sorted(campaigns, key=lambda c: c["reply_rate"], reverse=True)
    winners = [c for c in sorted_camps if c["reply_rate"] >= win_threshold]
    total_sent = sum(c["sent"] for c in campaigns)

    print(f"\n{'='*60}")
    print(f"  ANALYSIS COMPLETE")
    print(f"{'='*60}")
    print(f"\n  Campaigns analyzed: {len(campaigns)}")
    print(f"  Total sends: {total_sent:,}")
    print(f"  Winners (>{win_threshold}%): {len(winners)}")
    if sorted_camps:
        print(f"  Best performer: {sorted_camps[0]['name'][:50]} ({sorted_camps[0]['reply_rate']}%)")
    print(f"\n  Output saved to ./output/")
    print(f"    - winning_frameworks.md   <- YOUR PLAYBOOK (what's working)")
    print(f"    - persona_breakdown.md    <- what works for who")
    print(f"    - recommendations.md      <- next steps")
    print(f"    - campaign_data.csv       <- raw data export")
    if generate:
        print(f"    - new_variants.md         <- FRESH COPY TO TEST")
        print(f"    - segment_variants.md     <- copy for undertested segments")
    print(f"\n  Next: review new_variants.md and load the best ones into your next campaign.")
    print()


if __name__ == "__main__":
    main()
