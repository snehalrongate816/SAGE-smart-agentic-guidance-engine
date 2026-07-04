SCRIPT_META = {
    'Provider': {
        'emoji': '🏠',
        'tagline': 'First earner supporting family',
        'color': '#2563eb',
        'bg': '#eff6ff',
        'border': '#93c5fd',
    },
    'Climber': {
        'emoji': '🚀',
        'tagline': 'Metro migrant building a career',
        'color': '#7c3aed',
        'bg': '#f5f3ff',
        'border': '#c4b5fd',
    },
    'Planner': {
        'emoji': '🎯',
        'tagline': 'Goal-oriented, future-focused',
        'color': '#059669',
        'bg': '#ecfdf5',
        'border': '#6ee7b7',
    },
    'FreeAgent': {
        'emoji': '⚡',
        'tagline': 'Independent, high discretionary freedom',
        'color': '#d97706',
        'bg': '#fffbeb',
        'border': '#fcd34d',
    },
    'SafetyNet': {
        'emoji': '🛡️',
        'tagline': 'Supporting family health needs',
        'color': '#dc2626',
        'bg': '#fef2f2',
        'border': '#fca5a5',
    }
}

NUDGES = {
    'Provider': {
        'noticed': "₹{remittance:,.0f} sent home this month — {remittance_pct:.0f}% of your salary. That's a real commitment most financial advice completely ignores.",
        'gap': "After family support and expenses, your personal savings rate is {savings_rate:.0f}%. Building even a small personal buffer protects both you and your family.",
        'action': "A ₹500/month recurring deposit creates an emergency buffer in 12 months without touching what you send home.",
        'impact': "At this rate, in 1 year you'll have ₹6,000+ as a personal safety net — separate from family responsibilities."
    },
    'Climber': {
        'noticed': "Your rent of ₹{rent:,.0f} is {rent_pct:.0f}% of your salary — typical for metro living, but it's compressing your savings window.",
        'gap': "Income is strong but spending is rising at the same pace. Your savings rate is {savings_rate:.0f}% — the gap between you and financial security is widening, not closing.",
        'action': "Auto-transfer 8% of salary to savings the moment it's credited — before spending starts. This one habit changes everything.",
        'impact': "8% of your salary invested monthly for 5 years grows to ₹{five_year:,.0f} at 7% returns."
    },
    'Planner': {
        'noticed': "You're already investing ₹{investment:,.0f}/month — {investment_pct:.0f}% of income. That's ahead of 80% of people your age.",
        'gap': "Strong investment habit, but your liquid emergency fund may not cover a sudden expense. Investments take time to liquidate.",
        'action': "Before increasing SIP amount, ensure 2 months of expenses (₹{emergency_target:,.0f}) sit in a liquid savings account.",
        'impact': "An emergency fund means you never have to break an investment at the wrong time — protecting years of compounding."
    },
    'FreeAgent': {
        'noticed': "₹{entertainment:,.0f} spent on lifestyle this month. You have the most financial freedom of any profile — no dependents, flexible income.",
        'gap': "Freedom is an asset only if it's invested. Your savings rate of {savings_rate:.0f}% means you're delaying wealth by years, not months.",
        'action': "Start a SIP of ₹1,000/month today. At 25, this single habit puts you 7 years ahead of peers who start at 32.",
        'impact': "₹1,000/month from age 25 to 60 at 12% CAGR = ₹{sip_value:,.0f}. Starting at 32 gives you half that."
    },
    'SafetyNet': {
        'noticed': "₹{medical:,.0f} in medical/care expenses this month — {medical_pct:.0f}% of income. You're carrying a financial responsibility most systems don't account for.",
        'gap': "Without a dedicated buffer, one large unexpected expense disrupts everything — your care responsibilities and your own stability.",
        'action': "A dedicated emergency fund of ₹15,000–₹20,000 is the single highest-impact financial step for your situation right now.",
        'impact': "This buffer means a health emergency doesn't become a financial crisis. It protects the people depending on you."
    }
}

def get_nudge(script, salary, remittance=0, rent=0,
              investment=0, entertainment=0, medical=0,
              total_debit=0):
    meta = SCRIPT_META.get(script, {})
    template = NUDGES.get(script, {})

    savings_rate = max(0, (salary - total_debit) / salary * 100) if salary else 0
    emergency_target = salary * 2
    five_year = salary * 0.08 * 12 * 5 * 1.07
    sip_value = 1000 * ((1.01**420 - 1) / 0.01)

    def fmt(text):
        return text.format(
            remittance=remittance,
            remittance_pct=remittance/salary*100 if salary else 0,
            rent=rent,
            rent_pct=rent/salary*100 if salary else 0,
            investment=investment,
            investment_pct=investment/salary*100 if salary else 0,
            entertainment=entertainment,
            medical=medical,
            medical_pct=medical/salary*100 if salary else 0,
            savings_rate=savings_rate,
            emergency_target=emergency_target,
            five_year=five_year,
            sip_value=sip_value
        )

    return {
        'meta': meta,
        'noticed': fmt(template.get('noticed', '')),
        'gap':     fmt(template.get('gap', '')),
        'action':  fmt(template.get('action', '')),
        'impact':  fmt(template.get('impact', ''))
    }