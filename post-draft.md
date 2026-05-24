# LinkedIn Post #2 — Copy Intelligence System (FINAL DRAFT)

---

## THE POST:

We built a system that gets smarter with every cold email we send.

11,000 campaign rows.
132,000 analytics snapshots.
Hundreds of value props, CTAs, and angles — all tagged to reply rates.

Most people write cold email from vibes. They read a thread, copy a template, and hope it works. We did that too for a while.

Then we started asking a different question:

What if the AI could just look at what's already working — across every campaign, every client, every persona — and write the next test based on actual data?

Here's the exact process we use. You can replicate this today with Claude Code and an Instantly or SmartLead API key:

STEP 1: PULL YOUR DATA

Connect Claude Code to Instantly (or SmartLead) via API.
Pull every campaign you've ever run.
Every email sequence. Every variant. Every reply rate.

The Instantly API gives you:
- GET /campaigns → all your campaigns
- GET /campaigns/{id} → full sequences with every variant
- GET /campaigns/analytics → sent, replies, bounces per campaign

You now have truth. Not opinions. Not "I think this angle worked." Actual performance data mapped to actual copy.

If you've sent 10,000+ emails, you're sitting on a goldmine you've never looked at.

STEP 2: MAP COPY TO RESULTS

This is where most people stop. They look at campaign-level reply rates. But that's surface-level.

What you actually want is:
- Which STEP gets the most replies? (Step 1? Follow-up 2?)
- Which VARIANT wins? (Variant A outperforms B by 3x — why?)
- Which SUBJECT LINES get opened vs ignored?
- Which FRAMEWORKS appear across your top 5 campaigns?

Have Claude parse your sequences and tag each variant with its reply rate. Group by persona if your campaign names contain that info (they should).

Now you can see patterns no human would catch across 50+ campaigns.

STEP 3: EXTRACT WINNING FRAMEWORKS

This is the money step.

Feed your top 10-20 performing sequences into Claude with this prompt:

"Analyze these cold emails sorted by reply rate. Identify 3-7 repeatable structural frameworks. For each: name it, show the pattern (opening style, value prop framing, CTA type), explain why it works, and show which segments it worked for."

What comes back will blow your mind.

When we ran this for a client with 708,000 emails across 16 campaigns, Claude identified that pain-point openers were responsible for 100% of their booked meetings. Not 80%. Not "most." All of them.

Every single meeting came from emails that led with the prospect's specific problem. The "clever" openers, the compliment openers, the trigger-based openers — 0 meetings.

That one insight reshaped their entire outbound strategy overnight.

Your frameworks get NAMED. "The Math Problem." "The Hiring Signal." "The Mutual Connection." These aren't templates — they're structures extracted from YOUR actual data showing what YOUR audience responds to.

STEP 4: GENERATE NEW VARIANTS TO TEST

Now the system creates.

For each winning framework, generate:
- 5 new Step 1 variants (same skeleton, different angles)
- 3 new follow-up variants
- 5 new subject lines following the winning pattern

The key: each variant tests ONE variable. Same framework, different hook. Same framework, different CTA. Same framework, different persona.

This way you're not testing random copy against random copy. You're testing WITHIN a proven structure. Your baseline is already a winner.

STEP 5: SEGMENT THE GAPS

The system identifies:
- Personas you haven't tested (CFO works — what about VP Finance?)
- Industries with no data (SaaS is proven — what about FinTech?)
- Frameworks you haven't tried on certain segments

Then it generates tailored variants for those gaps using your proven frameworks adapted to the new audience.

This is where 80% of companies leave money on the table. They find something that works and keep running it until it burns out. Instead: take what works and EXPAND it to adjacent segments before it decays.

THE COMPOUND EFFECT

Here's what happens when you run this monthly:

Month 1: Pull data → Extract 4 frameworks → Generate 20 variants to test
Month 2: Test results come in → New winners emerge → 6 frameworks → 30 variants
Month 3: Bigger dataset → Sharper frameworks → Better variants → Higher reply rates

Every cycle the playbook gets sharper because YOUR data gets richer. The system literally cannot get worse over time. It only compounds.

For us — running 30+ client programs with tens of millions of sends per month — this turned months of copy testing into hours.

For a single company with 5+ campaigns and 10,000+ sends? You can do this in an afternoon.

And I'm not talking about "use AI to write your emails." Everyone does that and it's mostly garbage.

I'm talking about using AI to ANALYZE what's already worked, NAME the patterns, and then generate structured tests based on proven frameworks. The AI isn't guessing. It's building on data.

---

P.S. I built a GitHub repo that does all 5 steps automatically.

You feed it your Instantly or SmartLead API key. It pulls your data, extracts your frameworks, and generates new variants to test — all in one command.

Comment "COPY" and I'll send it to you.

---

## DESIGN BRIEF

**Format:** Single image or carousel (2-3 slides max)

**Image concept — System flow diagram:**
- Background: dark (#0A0A0A)
- Accent: neon green (#39FF14)
- Flow (left to right or top to bottom):

```
[YOUR INSTANTLY/SMARTLEAD]
        ↓ API Key
[CAMPAIGN DATA: sequences + reply rates]
        ↓ Claude Analysis
[WINNING FRAMEWORKS EXTRACTED]
    ↓               ↓
[NEW VARIANTS]   [SEGMENT GAPS FILLED]
        ↓
[LAUNCH & REPEAT MONTHLY]
```

- Bottom text: "The Copy Intelligence Loop"
- Show example framework card: "The Pain-Point Opener" — 4.1% reply rate — "Lead with their problem, not your product"
- ColdIQ logo bottom-right, small

**Alt concept — Before/After split:**
- LEFT (red/gray): "How most people write cold emails" → vibes, random templates, hope
- RIGHT (green): "How we write cold emails" → data-backed frameworks, tested structures, compound playbook
- Stats in green side: "11K campaigns | 132K snapshots | Named frameworks per persona"

---

## POST METADATA

- **Hook type:** Declarative statement (Charlie Hills style)
- **Structure:** Educational walkthrough (Dan Rosenthal / Taylor Heron style)
- **Length:** ~2,100 words (longer format — justified by depth)
- **CTA:** Comment-gate ("COPY") → DM GitHub repo
- **Engagement drivers:** Actionable steps people can try today + free tool at the end
- **S-tier formula:** AI + Revenue + Comment-Gated Resource
