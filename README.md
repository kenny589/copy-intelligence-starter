# Copy Intelligence Starter Kit

**Turn your cold email history into a self-improving playbook — then generate new copy from it.**

This tool connects to your Instantly or SmartLead account, pulls your campaign data, uses AI to extract the winning frameworks that are already working for you, and then generates new email variants to test based on those patterns.

Stop guessing what works. Let the data tell you. Then let AI write the next test.

---

## What It Does

### Phase 1: Extract (what's already working)
1. **Pulls your campaign data** — connects via API key, extracts all email sequences + reply/open/bounce stats
2. **Maps copy to results** — links each email variant to its actual performance
3. **Extracts winning patterns** — Claude analyzes your top-performing emails and identifies the frameworks, angles, CTAs, and structures that drive replies
4. **Segments by persona & industry** — shows what works for which audience

### Phase 2: Generate (what to test next)
5. **Creates new variants** — for each winning framework, generates 5 new openers + 3 follow-ups + 5 subject lines to A/B test
6. **Fills segment gaps** — identifies personas/industries you haven't tested and generates tailored copy for them
7. **Builds a testing plan** — tells you which variant to test first, how many sends to judge it, and what "winning" looks like

---

## Quick Start

```bash
# Clone the repo
git clone https://github.com/coldiq/copy-intelligence-starter.git
cd copy-intelligence-starter

# Install dependencies
pip install -r requirements.txt

# Set your API keys
cp .env.example .env
# Edit .env with your Instantly/SmartLead key + Anthropic key

# Run the full pipeline (analyze + generate new copy)
python analyze.py

# Or just analyze (no variant generation)
python analyze.py --analyze
```

---

## Setup

### 1. Get Your API Keys

**Instantly:**
- Settings → Integrations → API → Copy your API key

**SmartLead:**
- Settings → General Settings → API → Copy your API key

**Anthropic (for AI analysis + generation):**
- https://console.anthropic.com → Create a key
- Cost: ~$0.50-2.00 per full run depending on campaign volume

### 2. Configure `.env`

```bash
# Choose your platform (instantly or smartlead)
PLATFORM=instantly

# Your sending platform API key
INSTANTLY_API_KEY=your_key_here
SMARTLEAD_API_KEY=your_key_here

# Anthropic API key (for AI analysis + copy generation)
ANTHROPIC_API_KEY=your_key_here

# Optional: minimum emails sent to consider a campaign (default: 50)
MIN_SENDS=50

# Optional: minimum reply rate to flag as "winning" (default: 2.0)
WIN_THRESHOLD=2.0
```

### 3. Run

```bash
python analyze.py
```

---

## Output Files

Everything goes to the `output/` folder:

| File | What It Is |
|------|-----------|
| `winning_frameworks.md` | Your named, reusable frameworks extracted from actual data |
| `persona_breakdown.md` | What works for which audience segment |
| `recommendations.md` | AI-generated next steps based on your numbers |
| `new_variants.md` | Fresh email copy to test — 5 openers + 3 follow-ups per framework |
| `segment_variants.md` | Copy tailored to undertested/underperforming segments |
| `campaign_data.csv` | Raw data export (campaign name, copy, stats) |

---

## How Each Step Works

### Step 1: Data Pull
Connects to Instantly/SmartLead and pulls:
- All campaigns (active, paused, completed)
- Full email sequences (every step, every A/B variant)
- Performance metrics (sent, opened, replied, bounced)

### Step 2: Performance Scoring
Each campaign gets scored:
- **Reply rate** — replies / emails sent
- **Bounce rate** — quality signal
- **Sequence depth** — which step gets the most replies

### Step 3: Framework Extraction
Claude reads your top-performing sequences and identifies:
- **Opening patterns** — what hooks get replies (pain-point? question? data?)
- **Value prop framing** — how winners position the offer
- **CTA styles** — what asks drive action (soft? direct? choice?)
- **Structural patterns** — length, tone, personalization depth
- **Subject line patterns** — what gets opened

Each pattern becomes a named framework: "The Math Problem", "The Hiring Signal", "The Mutual Connection", etc.

### Step 4: Variant Generation
For each winning framework, Claude generates:
- 5 new Step 1 variants (same structure, different angles)
- 3 new follow-up variants
- 5 subject line variants
- Labels on what each variant is TESTING (so you know what to compare)

### Step 5: Segment Gap Filling
Identifies audiences that are:
- Undertested (fewer than 3 campaigns)
- Underperforming (below average reply rate)

Then generates tailored variants for those gaps using your proven frameworks.

---

## Example Output

### From `winning_frameworks.md`:
```markdown
## Framework 1: "The Pain-Point Opener" (avg 4.1% reply rate)
**Used in:** 5 campaigns (SaaS CFOs, FinTech Controllers, PE Portfolio)
**Pattern:**
- Opening: Lead with their specific pain (not generic)
- Value prop: Position as the fix, not the product
- CTA: "Worth a look?" (soft, non-committal)
- Tone: Consultative, peer-to-peer
- Length: 45-70 words

**Why it works:** Starts with THEIR problem, not your solution.
100% of booked meetings came from pain-point openers.
```

### From `new_variants.md`:
```markdown
## Based on Framework: "The Pain-Point Opener"
**Original avg reply rate:** 4.1%

**Variant A — Testing: specificity of pain point**
Subject: quick question about {{companyName}}'s reporting
---
{{firstName}},

Noticed {{companyName}} is still running month-end close manually across 12 entities.

That usually means your team burns the first week of every month reconciling instead of analyzing.

We fixed that for [similar company] in 3 weeks. Worth a look?
---

**Variant B — Testing: social proof in opener**
Subject: how [competitor] cut their close by 60%
---
...
```

---

## Tips for Best Results

1. **More data = better insights.** 10+ campaigns with 100+ sends each gives meaningful patterns.
2. **Name your campaigns well.** Include persona/segment in the name (e.g., "SaaS CFO - Pain Point Angle") — the AI uses this to segment.
3. **Run monthly.** Your playbook should evolve. Re-run after each campaign cycle.
4. **Test one variable at a time.** The generated variants label what they're testing — honor that.
5. **Feed winners back in.** After testing, your new winners become input for the next run.

---

## The Compound Effect

```
Run 1: Pull data → Extract 4 frameworks → Generate 20 variants
Run 2: Test variants → New winners emerge → Extract 6 frameworks → Generate 30 variants
Run 3: Bigger dataset → Sharper frameworks → Better variants → Higher reply rates
```

Every cycle, the system gets smarter because YOUR data gets richer.

---

## Requirements

- Python 3.9+
- Anthropic API key (~$0.50-2.00 per run)
- Instantly OR SmartLead API key
- At least 5 campaigns with 50+ sends each

---

## Privacy

- Your data stays on your machine
- API calls go only to your platform + Anthropic
- Nothing is stored externally
- No telemetry, no tracking

---

## Built By

[ColdIQ](https://coldiq.com) — GTM engineering agency sending tens of millions of cold emails per month.

This is a simplified version of our internal system that processes 11,000+ campaign rows and 132,000+ analytics snapshots across 30+ clients. The full system auto-dispatches new campaigns every 2 hours based on what's winning.

---

## License

MIT
