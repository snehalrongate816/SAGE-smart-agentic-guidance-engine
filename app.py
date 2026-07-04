import streamlit as st
import pandas as pd
import numpy as np
import joblib
from nudge_engine import get_nudge, SCRIPT_META

st.set_page_config(
    page_title="SAGE",
    page_icon="💡",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
.stAppDeployButton {display:none;}

.phone-wrap {
    display: flex;
    justify-content: center;
    padding: 24px 0;
}
.phone {
    width: 390px;
    background: #ffffff;
    border-radius: 44px;
    border: 10px solid #1a1a2e;
    box-shadow: 0 32px 80px rgba(0,0,0,0.5);
    overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}
.notch-bar {
    background: #1a1a2e;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.notch {
    width: 100px;
    height: 20px;
    background: #0a0a18;
    border-radius: 0 0 14px 14px;
}
.status-bar {
    background: #003087;
    padding: 6px 20px;
    display: flex;
    justify-content: space-between;
    color: white;
    font-size: 11px;
    font-weight: 600;
}
.yono-header {
    background: linear-gradient(135deg, #003087 0%, #0055cc 100%);
    padding: 18px 20px 22px;
    color: white;
}
.yono-logo {
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 2px;
    opacity: 0.9;
    margin-bottom: 2px;
}
.yono-sub {
    font-size: 12px;
    opacity: 0.65;
    margin-bottom: 14px;
}
.bal-label {
    font-size: 10px;
    opacity: 0.7;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.bal-amount {
    font-size: 32px;
    font-weight: 700;
    letter-spacing: -1px;
    margin: 2px 0;
}
.sal-tag {
    display: inline-block;
    background: rgba(255,255,255,0.18);
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 12px;
    margin-top: 6px;
}
.phone-body {
    padding: 14px;
    background: #f0f4f8;
}
.notif-banner {
    background: #1a1a2e;
    border-radius: 14px;
    padding: 12px 14px;
    margin-bottom: 12px;
    color: white;
}
.notif-app {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    color: #a0aec0;
    margin-bottom: 3px;
}
.notif-msg {
    font-size: 13px;
    color: #e2e8f0;
    line-height: 1.4;
}
.script-card {
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 12px;
    border: 1.5px solid;
}
.sc-label {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    opacity: 0.65;
    margin-bottom: 4px;
}
.sc-name {
    font-size: 22px;
    font-weight: 800;
    margin-bottom: 2px;
}
.sc-tagline {
    font-size: 13px;
    opacity: 0.75;
    margin-bottom: 10px;
}
.conf-wrap {
    background: rgba(0,0,0,0.1);
    border-radius: 6px;
    height: 5px;
    overflow: hidden;
    margin-bottom: 4px;
}
.conf-bar {
    height: 5px;
    border-radius: 6px;
}
.conf-text {
    font-size: 10px;
    opacity: 0.6;
}
.nudge-card {
    background: white;
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 12px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
}
.n-label {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #94a3b8;
    margin-bottom: 5px;
    margin-top: 12px;
}
.n-label:first-child { margin-top: 0; }
.n-text {
    font-size: 13px;
    color: #1e293b;
    line-height: 1.55;
}
.n-action {
    font-size: 13px;
    font-weight: 700;
    line-height: 1.55;
}
.n-impact {
    background: #f8fafc;
    border-radius: 8px;
    padding: 9px 11px;
    font-size: 12px;
    color: #475569;
    line-height: 1.5;
    margin-top: 5px;
}
.btn-row {
    display: flex;
    gap: 8px;
    margin-top: 4px;
    margin-bottom: 16px;
}
.btn {
    flex: 1;
    text-align: center;
    padding: 10px 6px;
    border-radius: 10px;
    font-size: 12px;
    font-weight: 600;
}
.btn-primary { color: white; }
.btn-secondary { background: #e2e8f0; color: #475569; }
</style>
""", unsafe_allow_html=True)

# ── Load model ───────────────────────────────
@st.cache_resource
def load_model():
    return joblib.load('model/sage_model.pkl')

bundle  = load_model()
model   = bundle['model']
encoder = bundle['encoder']
FEATURES= bundle['features']

# ── Load data ────────────────────────────────
@st.cache_data
def load_data():
    return pd.read_csv('data/transactions.csv')

df = load_data()

# ── Sidebar ──────────────────────────────────
with st.sidebar:
    st.markdown("## SAGE Demo")
    st.markdown("**Smart Agentic Guidance Engine**")
    st.markdown("---")
    st.markdown("Select different customer IDs to see SAGE detect different life scripts.")
    # Pick 5 IDs from each script for demo
    sample_ids = []
    for script in ['Provider','Climber','Planner','FreeAgent','SafetyNet']:
        ids = sorted(df[df['script_label']==script]['customer_id'].unique())[:5]
        sample_ids.extend(ids)

    selected_id = st.selectbox(
        "Customer ID",
        sample_ids,
        format_func=lambda x: f"ID {x} ({df[df['customer_id']==x]['script_label'].iloc[0]})"
    )
    st.markdown("---")
    st.markdown("**Life Scripts**")
    icons = {
        'Provider':  ('HOME',  '#2563eb'),
        'Climber':   ('RISE',  '#7c3aed'),
        'Planner':   ('GOAL',  '#059669'),
        'FreeAgent': ('FREE',  '#d97706'),
        'SafetyNet': ('CARE',  '#dc2626'),
    }
    for script, meta in SCRIPT_META.items():
        tag, col = icons[script]
        st.markdown(
            f"<span style='background:{col};color:white;padding:2px 7px;"
            f"border-radius:4px;font-size:11px;font-weight:700'>{tag}</span> "
            f"<b>{script}</b> — {meta['tagline']}",
            unsafe_allow_html=True
        )

# ── Features for selected customer ───────────
cdf           = df[df['customer_id'] == selected_id]
script_actual = cdf['script_label'].iloc[0]
months        = cdf['month'].nunique()

salary        = cdf[cdf['category']=='salary']['amount'].mean()
remittance    = cdf[cdf['category']=='remittance']['amount'].sum()
medical       = cdf[cdf['category']=='medical']['amount'].sum()
rent          = cdf[cdf['category']=='rent']['amount'].sum()
investment    = cdf[cdf['category']=='investment']['amount'].sum()
entertainment = cdf[cdf['category']=='entertainment']['amount'].sum()
gold          = cdf[cdf['category']=='gold']['amount'].sum()
total_debit   = cdf[cdf['type']=='debit']['amount'].sum()
denom         = salary * months + 1

X_input = pd.DataFrame([{
    'monthly_salary':      salary,
    'remittance_ratio':    remittance / denom,
    'medical_ratio':       medical / denom,
    'rent_ratio':          rent / denom,
    'investment_ratio':    investment / denom,
    'entertainment_ratio': entertainment / denom,
    'gold_ratio':          gold / denom,
    'spend_ratio':         total_debit / denom
}])[FEATURES]

pred_label  = model.predict(X_input)[0]
pred_script = encoder.inverse_transform([pred_label])[0]
confidence  = float(model.predict_proba(X_input).max() * 100)
meta        = SCRIPT_META[pred_script]

nudge = get_nudge(
    pred_script, salary,
    remittance=remittance / months,
    rent=rent / months,
    investment=investment / months,
    entertainment=entertainment / months,
    medical=medical / months,
    total_debit=total_debit / months
)

balance = max(salary - (total_debit / months / 30 * 22), 0)

# ── Pull values into plain Python strings ────
# (avoids f-string curly-brace conflicts inside HTML)
v_balance    = f"{balance:,.0f}"
v_salary     = f"{salary:,.0f}"
v_cid        = str(selected_id)
v_script     = pred_script
v_tagline    = meta['tagline']
v_conf       = f"{confidence:.0f}"
v_color      = meta['color']
v_bg         = meta['bg']
v_border     = meta['border']
v_noticed    = nudge['noticed']
v_gap        = nudge['gap']
v_action     = nudge['action']
v_impact     = nudge['impact']
v_notif_short= v_action[:72] + "..." if len(v_action) > 72 else v_action
v_btn_color  = meta['color']

# Build HTML in pieces — NO f-string substitution inside HTML tags
phone_top = """
<div class="phone-wrap"><div class="phone">
  <div class="notch-bar"><div class="notch"></div></div>
  <div class="status-bar">
    <span>9:41</span><span>State Bank of India</span><span>&#9679;&#9679;&#9679;&#9679;</span>
  </div>
  <div class="yono-header">
    <div class="yono-logo">STATE BANK OF INDIA</div>
    <div class="yono-sub">Customer #""" + v_cid + """</div>
    <div class="bal-label">AVAILABLE BALANCE</div>
    <div class="bal-amount">&#8377;""" + v_balance + """</div>
    <div class="sal-tag">Salary &#8377;""" + v_salary + """/month</div>
  </div>
  <div class="phone-body">
    <div class="notif-banner">
      <div class="notif-app">SAGE &middot; just now</div>
      <div class="notif-msg">""" + v_notif_short + """</div>
    </div>
    <div class="script-card" style="background:""" + v_bg + """;border-color:""" + v_border + """;color:""" + v_color + """">
      <div class="sc-label">Your Financial Profile</div>
      <div class="sc-name">""" + v_script + """</div>
      <div class="sc-tagline">""" + v_tagline + """</div>
      <div class="conf-wrap">
        <div class="conf-bar" style="width:""" + v_conf + """%;background:""" + v_color + """"></div>
      </div>
      <div class="conf-text">""" + v_conf + """% confidence</div>
    </div>
    <div class="nudge-card">
      <div class="n-label">What SAGE noticed</div>
      <div class="n-text">""" + v_noticed + """</div>
      <div class="n-label">The gap</div>
      <div class="n-text">""" + v_gap + """</div>
      <div class="n-label">One clear action</div>
      <div class="n-action" style="color:""" + v_color + """">""" + v_action + """</div>
      <div class="n-label">Why it matters</div>
      <div class="n-impact">""" + v_impact + """</div>
    </div>
    <div class="btn-row">
      <div class="btn btn-primary" style="background:""" + v_color + """">Take action</div>
      <div class="btn btn-secondary">Remind later</div>
      <div class="btn btn-secondary">Don't show</div>
    </div>
  </div>
</div></div>
"""

st.markdown(phone_top, unsafe_allow_html=True)

# ── Explainability panel ─────────────────────
st.markdown("---")
st.markdown("### Why SAGE detected this profile")
st.markdown("*Every signal that contributed to this classification*")

c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Monthly Salary",   f"Rs {salary:,.0f}")
    st.metric("Remittance",       f"{remittance/denom*100:.1f}% of income")
with c2:
    st.metric("Rent",             f"{rent/denom*100:.1f}% of income")
    st.metric("Medical",          f"{medical/denom*100:.1f}% of income")
with c3:
    st.metric("Investment",       f"{investment/denom*100:.1f}% of income")
    st.metric("Entertainment",    f"{entertainment/denom*100:.1f}% of income")

match = "Correct" if pred_script == script_actual else "Mismatch"
st.markdown(
    f"**Ground truth:** `{script_actual}` &nbsp;|&nbsp; "
    f"**SAGE prediction:** `{pred_script}` &nbsp;|&nbsp; "
    f"**Confidence:** `{confidence:.1f}%` &nbsp;|&nbsp; **{match}**"
)

st.markdown("### Transaction breakdown")
monthly = (
    cdf.groupby(['month','category'])['amount']
    .sum().reset_index()
    .pivot(index='month', columns='category', values='amount')
    .fillna(0)
)
st.bar_chart(monthly)