import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
import random

np.random.seed(42)
random.seed(42)

# Very distinct salary ranges per script — no overlap
SALARY_RANGES = {
    'Provider':  (22000, 38000),   # lower income
    'Climber':   (55000, 80000),   # high income
    'Planner':   (30000, 48000),   # mid income
    'FreeAgent': (48000, 72000),   # mid-high income
    'SafetyNet': (20000, 35000),   # lower income
}

# Defining EXACT ratio ranges per script — very distinct
RATIOS = {
    'Provider':  dict(remittance=(0.30,0.40), rent=(0.00,0.05),
                      investment=(0.00,0.03), entertainment=(0.02,0.06),
                      medical=(0.00,0.02),    gold=(0.00,0.01)),

    'Climber':   dict(remittance=(0.00,0.03), rent=(0.25,0.35),
                      investment=(0.06,0.14), entertainment=(0.08,0.14),
                      medical=(0.00,0.02),    gold=(0.00,0.01)),

    'Planner':   dict(remittance=(0.00,0.04), rent=(0.05,0.12),
                      investment=(0.20,0.30), entertainment=(0.02,0.06),
                      medical=(0.00,0.02),    gold=(0.04,0.10)),

    'FreeAgent': dict(remittance=(0.00,0.02), rent=(0.08,0.15),
                      investment=(0.00,0.04), entertainment=(0.18,0.28),
                      medical=(0.00,0.02),    gold=(0.00,0.02)),

    'SafetyNet': dict(remittance=(0.00,0.03), rent=(0.05,0.12),
                      investment=(0.00,0.03), entertainment=(0.02,0.05),
                      medical=(0.20,0.32),    gold=(0.00,0.01)),
}

def generate_customer(customer_id, script):
    records = []
    lo, hi = SALARY_RANGES[script]
    salary = random.randint(lo, hi)
    r = RATIOS[script]

    for month in range(6):
        records.append({
            'customer_id': customer_id, 'month': month,
            'type': 'credit', 'category': 'salary',
            'amount': salary + random.randint(-600, 600),
            'script_label': script
        })

        for cat in ['remittance','rent','investment',
                    'entertainment','medical','gold']:
            lo_r, hi_r = r[cat]
            amount = salary * random.uniform(lo_r, hi_r)
            if amount > 100:
                records.append({
                    'customer_id': customer_id, 'month': month,
                    'type': 'debit', 'category': cat,
                    'amount': amount, 'script_label': script
                })

        # General daily spends
        for _ in range(random.randint(6, 12)):
            records.append({
                'customer_id': customer_id, 'month': month,
                'type': 'debit',
                'category': random.choice([
                    'food','shopping','transport','utilities'
                ]),
                'amount': random.randint(150, 2000),
                'script_label': script
            })

    return records

# 300 customers — 60 per script
all_records = []
scripts = ['Provider','Climber','Planner','FreeAgent','SafetyNet']
cid = 1
for script in scripts:
    for _ in range(60):
        all_records.extend(generate_customer(cid, script))
        cid += 1

df = pd.DataFrame(all_records)
df.to_csv('data/transactions.csv', index=False)
print(f"Generated {len(df)} records for {cid-1} customers")

# Feature engineering
def engineer_features(df):
    rows = []
    for c in df['customer_id'].unique():
        cdf = df[df['customer_id'] == c]
        script = cdf['script_label'].iloc[0]
        salary = cdf[cdf['category']=='salary']['amount'].mean()
        months = cdf['month'].nunique()
        denom  = salary * months + 1

        def ratio(cat):
            return cdf[cdf['category']==cat]['amount'].sum() / denom

        rows.append({
            'customer_id':         c,
            'monthly_salary':      salary,
            'remittance_ratio':    ratio('remittance'),
            'medical_ratio':       ratio('medical'),
            'rent_ratio':          ratio('rent'),
            'investment_ratio':    ratio('investment'),
            'entertainment_ratio': ratio('entertainment'),
            'gold_ratio':          ratio('gold'),
            'spend_ratio':         cdf[cdf['type']=='debit']['amount'].sum() / denom,
            'script_label':        script
        })
    return pd.DataFrame(rows)

feat_df = engineer_features(df)

le = LabelEncoder()
feat_df['label'] = le.fit_transform(feat_df['script_label'])

FEATURES = [
    'monthly_salary','remittance_ratio','medical_ratio',
    'rent_ratio','investment_ratio','entertainment_ratio',
    'gold_ratio','spend_ratio'
]
X = feat_df[FEATURES]
y = feat_df['label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = XGBClassifier(
    n_estimators=200, max_depth=4,
    learning_rate=0.1, random_state=42,
    eval_metric='mlogloss'
)
model.fit(X_train, y_train)

print("\n--- Classification Report ---")
print(classification_report(
    y_test, model.predict(X_test),
    target_names=le.classes_
))

joblib.dump({
    'model': model,
    'encoder': le,
    'features': FEATURES
}, 'model/sage_model.pkl')

print("\nModel saved. Customer ID ranges per script:")
for script in scripts:
    ids = feat_df[feat_df['script_label']==script]['customer_id'].tolist()
    print(f"  {script}: IDs {min(ids)}–{max(ids)}")