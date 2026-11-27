# First Send Priority — 2026-05-31

Use this to decide the first cold outreach order after 2 warm referral asks.

## Recommended Cold Order

| Rank | Prospect | Score | Why It Is First-Batch Worthy | Route | Best Proof Link |
|---:|---|---:|---|---|---|
| 1 | Clickalu | 10 | Exact category fit: landing-page CRO for brands spending on ads, explicitly built around testing and wasted post-click spend. | `hello@clickalu.com` | `https://momus.studio/sample-report.html` |
| 2 | Major Clicks | 10 | Paid growth agency that sells strategy, creative, landing pages, CRO, ad-to-page match, and A/B testing as one system. | `hello@majorclicks.com` or site apply flow | `https://momus.studio/case-study.html` |
| 3 | AVT Social | 9 | Full-funnel performance agency for coaches/consultants with paid ads, landing pages, offer positioning, conversion optimization, and A/B testing. | `hello@avtsocial.com` | `https://momus.studio/case-study.html` |

## Why This Order

### 1. Clickalu

Best first cold send because their public positioning already says the pain Momus solves: wasted paid clicks after the click. They sell landing-page CRO, testing, and paid-traffic conversion, so the Momus beta can be framed as an outside audience read before the next CRO sprint.

Use Message 2 from `first_five_send_sheet_2026-05-28.md`.

### 2. Major Clicks

Strong agency/repeat potential. Their offer combines media buying, creative, landing pages, CRO, ad-to-page message match, and A/B testing. Momus can be positioned as a pre-mortem layer before they choose the next page or test recommendation.

Use Message 1 from `first_five_send_sheet_2026-05-28.md`.

### 3. AVT Social

Strong fit for the broader context-only pre-mortem angle. They explicitly work on full-funnel campaigns, sales funnel design, offer positioning, landing pages, conversion optimization, and campaign execution. If they reply, ask whether there is one webinar/VSL/offer funnel worth pressure-testing.

Use Message 4 from `first_five_send_sheet_2026-05-28.md`.

## Send Block

Do not send all three if energy is low. The highest-probability block is:

1. Warm referral ask
2. Warm referral ask
3. Clickalu

If momentum is good, add:

4. Major Clicks
5. AVT Social

## Tracker Commands After Sending

```bash
python3 commercial/outreach/track_outreach.py mark Clickalu --status contacted --last-touch 2026-05-31 --next-step "Follow up 2026-06-02" --note "Sent Message 2, proof link sample report."
python3 commercial/outreach/track_outreach.py mark "Major Clicks" --status contacted --last-touch 2026-05-31 --next-step "Follow up 2026-06-02" --note "Sent Message 1, proof link case study."
python3 commercial/outreach/track_outreach.py mark "AVT Social" --status contacted --last-touch 2026-05-31 --next-step "Follow up 2026-06-02" --note "Sent Message 4, proof link case study."
python3 commercial/outreach/track_outreach.py update-dashboard --date 2026-05-31 --notes "First sends updated"
```

## Source Notes

- Clickalu: `https://www.clickalu.com/`
- Major Clicks: `https://www.majorclicks.com/`
- AVT Social: `https://www.avtsocial.com/`
