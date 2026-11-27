# Measurement Plan

## What To Measure First

Track the commercial funnel before optimizing ads.

Top-level metrics:

- Landing-page visitors
- CTA clicks
- Form starts
- Form submissions
- Qualified leads
- Discovery calls booked
- Paid beta clients
- Cost per qualified lead
- Cost per paid client

## Landing Page Events

Recommended event names:

- `page_view`
- `cta_click_primary`
- `cta_click_secondary`
- `case_study_click`
- `sample_report_click`
- `form_start`
- `form_submit`
- `form_submit_click`
- `email_open`

## Current Instrumentation

The static site includes `site/analytics.js`. It:

- stores UTM parameters in session storage
- records the last 50 events in local storage for debugging
- emits `page_view` on each page
- listens for links and buttons with `data-event`
- sends events to `gtag` if GA4 is later installed
- sends events to `fbq` if Meta Pixel is later installed

No third-party analytics script is loaded yet.

## Source Tracking

Use UTM parameters on every campaign link:

```text
utm_source=meta
utm_medium=paid_social
utm_campaign=synthetic_buyer_lab_beta
utm_content={{ad_angle}}
utm_term={{audience}}
```

Ad angles:

- `wasted_ad_spend`
- `synthetic_buyer_lab`
- `agency_client_funnel`
- `pre_campaign_stress_test`

Audiences:

- `agency_owner`
- `paid_media_marketer`
- `local_service_operator`
- `ecommerce_operator`

## Analytics Posture

Start with privacy-light analytics if possible. Add Meta Pixel only when:

- privacy copy is present
- conversion events are intentional
- no client-sensitive materials are exposed
- event names are generic and not misleading

## Success Benchmarks

Early tests should judge signal, not scale.

Useful early thresholds:

- Landing page CTA click rate above 1%
- Form submission rate above 0.5%
- Qualified lead rate above 20% of submissions
- At least one serious conversation from the first $300 to $500 ad test

If spend produces clicks but no qualified leads, change the offer page or form before increasing budget.
