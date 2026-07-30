"""
Segment-level business recommendation engine for ShopSmart Analytics (Phase 12).

`SEGMENT_PLAYBOOK` is a rules-based, consulting-style playbook (marketing
strategy, email campaign angle, coupon logic, retention action, cross-sell
and upsell ideas, executive recommendation) for every RFM segment. It runs
with zero external dependencies and is what both the notebooks and the
Streamlit app use by default — templated, not free-generated, so
recommendations stay auditable and reproducible at scale.

`generate_ai_recommendation` is an optional add-on that calls the Anthropic
API to generate a fresh, free-text recommendation for a segment (a live
"AI-powered" demo feature in the Streamlit app). It requires an
ANTHROPIC_API_KEY environment variable and safely falls back to the
rules-based playbook if the key is missing or the call fails.
"""
from __future__ import annotations

import os
from typing import Dict

import pandas as pd

SEGMENT_PLAYBOOK: Dict[str, Dict[str, str]] = {
    "Champions": {
        "marketing_strategy": "Reward and retain, don't discount. Position as a VIP/insider tier.",
        "email_campaign": "Early access to new arrivals + a personal thank-you note referencing their order history.",
        "coupon_recommendation": "Avoid blanket % discounts — offer exclusive perks instead (free shipping, early access).",
        "retention_strategy": "Enroll in a formal loyalty/VIP program; ask for reviews/referrals.",
        "cross_sell": "Recommend complementary items from categories they haven't purchased yet.",
        "upsell": "Introduce premium/bundle SKUs — this segment has demonstrated willingness to spend.",
        "business_recommendation": "Protect this segment's experience above all else; a service failure here has the highest revenue-at-risk of any segment.",
    },
    "Loyal Customers": {
        "marketing_strategy": "Deepen engagement to convert into Champions.",
        "email_campaign": "Loyalty-points progress updates and personalized product recommendations.",
        "coupon_recommendation": "Modest loyalty-tier discount (5-10%) tied to a specific next purchase, not sitewide.",
        "retention_strategy": "Milestone recognition (e.g. '2 years with ShopSmart') and light-touch check-ins.",
        "cross_sell": "Category-adjacent recommendations based on past purchases.",
        "upsell": "Bundle offers at a moderate price step-up.",
        "business_recommendation": "Track month-over-month movement into/out of this segment as a leading retention health metric.",
    },
    "Potential Loyalists": {
        "marketing_strategy": "Build habit through a second and third purchase.",
        "email_campaign": "Onboarding-style series introducing best-sellers and how-to-use content.",
        "coupon_recommendation": "Time-boxed 10-15% discount to prompt the next order within 30 days.",
        "retention_strategy": "Post-purchase satisfaction check-in; ask what else they're looking for.",
        "cross_sell": "Starter-bundle suggestions that pair with their first purchase.",
        "upsell": "Not yet — focus on frequency before basket size.",
        "business_recommendation": "This segment is the highest-leverage conversion funnel: moving them to Loyal is cheaper than acquiring a new customer.",
    },
    "New Customers": {
        "marketing_strategy": "Welcome and educate; earn the second purchase.",
        "email_campaign": "Welcome series: brand story, how to use/care for products, social proof.",
        "coupon_recommendation": "Small welcome-back incentive (free shipping or 10%) valid for 14-21 days.",
        "retention_strategy": "Proactive customer service touch after first delivery to catch early issues.",
        "cross_sell": "Show what similar new customers bought as a second purchase.",
        "upsell": "None yet — too early in the relationship.",
        "business_recommendation": "Measure and optimize the first-to-second-purchase conversion rate specifically for this cohort.",
    },
    "Promising": {
        "marketing_strategy": "Nurture with low-pressure, value-driven content.",
        "email_campaign": "Curated 'popular picks' emails, no hard sell.",
        "coupon_recommendation": "Light discount only if engagement (opens/clicks) shows interest.",
        "retention_strategy": "Monitor for 60-90 days before investing further spend.",
        "cross_sell": "Low-cost, low-risk items to encourage a second touch.",
        "upsell": "None — establish trust first.",
        "business_recommendation": "Low-cost nurture track; do not over-invest until behavior signals justify it.",
    },
    "Need Attention": {
        "marketing_strategy": "Re-engage before further slippage into At Risk.",
        "email_campaign": "'We miss you' style message with a reminder of past favorites.",
        "coupon_recommendation": "Moderate discount (10-15%) with a clear expiry to create urgency.",
        "retention_strategy": "Short survey to understand what changed.",
        "cross_sell": "Remind of items frequently bought alongside their past purchases.",
        "upsell": "Not recommended until re-engagement succeeds.",
        "business_recommendation": "Time-sensitive: this segment is one lapse away from At Risk — prioritize outreach speed over offer size.",
    },
    "At Risk": {
        "marketing_strategy": "Active win-back before the relationship goes cold.",
        "email_campaign": "Personalized win-back email referencing their specific past purchases.",
        "coupon_recommendation": "Meaningful incentive (15-20%) or free shipping, time-limited.",
        "retention_strategy": "Direct outreach (email or, for high-CLV accounts, a phone/account-manager touch).",
        "cross_sell": "Skip — focus entirely on reactivation, not basket expansion.",
        "upsell": "Not appropriate at this stage.",
        "business_recommendation": "Prioritize by CLV — high-CLV At Risk customers should be escalated to a human outreach channel.",
    },
    "Cannot Lose Them": {
        "marketing_strategy": "Highest-priority, white-glove win-back — these were among the best customers.",
        "email_campaign": "Executive/founder-level personalized message, not an automated template.",
        "coupon_recommendation": "Strongest incentive tier available (20%+), justified by historical CLV.",
        "retention_strategy": "Direct human outreach; understand root cause (price, competitor, service issue) before re-offering.",
        "cross_sell": "Skip until the relationship is reactivated.",
        "upsell": "Not appropriate at this stage.",
        "business_recommendation": "This is the single highest-ROI retention list in the business — a small win-back rate here protects disproportionate revenue.",
    },
    "Hibernating": {
        "marketing_strategy": "Low-cost automated reactivation only.",
        "email_campaign": "Infrequent, low-cost 'what's new' emails.",
        "coupon_recommendation": "Only as part of a broad low-cost campaign, not individualized spend.",
        "retention_strategy": "Deprioritize; do not allocate outreach budget beyond automated email.",
        "cross_sell": "None.",
        "upsell": "None.",
        "business_recommendation": "Acceptable to exclude from paid marketing spend; monitor only for organic re-engagement.",
    },
    "Lost Customers": {
        "marketing_strategy": "Minimal-cost, infrequent reactivation attempts only.",
        "email_campaign": "Quarterly 'we've changed' or major-sale announcements only.",
        "coupon_recommendation": "Only within mass sitewide sales — no dedicated spend.",
        "retention_strategy": "None — consider list hygiene / suppression to protect email deliverability.",
        "cross_sell": "None.",
        "upsell": "None.",
        "business_recommendation": "Exclude from CAC-bearing campaigns; reactivation cost typically exceeds expected return here.",
    },
    "Other": {
        "marketing_strategy": "Manually review — behavior doesn't cleanly match a defined pattern.",
        "email_campaign": "Default to general newsletter cadence pending manual segmentation.",
        "coupon_recommendation": "None until reviewed.",
        "retention_strategy": "Flag for manual analyst review.",
        "cross_sell": "None until reviewed.",
        "upsell": "None until reviewed.",
        "business_recommendation": "Small population expected; audit manually rather than automating.",
    },
}

_DEFAULT_PLAYBOOK = SEGMENT_PLAYBOOK["Other"]


def get_recommendation(segment: str) -> Dict[str, str]:
    """Return the rules-based recommendation playbook for a segment.

    Args:
        segment: RFM segment name (e.g. "Champions").

    Returns:
        Dict with marketing_strategy, email_campaign, coupon_recommendation,
        retention_strategy, cross_sell, upsell, business_recommendation.
    """
    return SEGMENT_PLAYBOOK.get(segment, _DEFAULT_PLAYBOOK)


def build_recommendation_table(segments) -> pd.DataFrame:
    """Build a DataFrame of recommendations for every segment present in the data.

    Args:
        segments: iterable of segment names (e.g. rfm["Segment"].unique()).

    Returns:
        DataFrame with one row per segment and one column per playbook field.
    """
    rows = [{"Segment": seg, **get_recommendation(seg)} for seg in segments]
    return pd.DataFrame(rows)


def generate_ai_recommendation(segment: str, segment_stats: dict) -> str:
    """Optionally generate a fresh, free-text recommendation via Claude.

    Requires the ANTHROPIC_API_KEY environment variable. Falls back to the
    rules-based playbook (formatted as text) if the key is not set or the
    API call fails, so the app never breaks without an API key.

    Args:
        segment: RFM segment name.
        segment_stats: dict of summary stats for the segment (size, avg
            recency/frequency/monetary, revenue share) to ground the output.

    Returns:
        A short AI-generated (or fallback) recommendation string.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return " ".join(get_recommendation(segment).values())

    try:
        import anthropic  # optional dependency, only needed for this feature

        client = anthropic.Anthropic(api_key=api_key)
        prompt = (
            f"You are a senior CRM/lifecycle marketing consultant. In 4-5 sentences, "
            f"give a specific, actionable recommendation for the retail customer segment "
            f"'{segment}' with these stats: {segment_stats}. Cover marketing angle, "
            f"one campaign idea, and one retention action. Be concrete, not generic."
        )
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in response.content if block.type == "text")
    except Exception:
        return " ".join(get_recommendation(segment).values())
