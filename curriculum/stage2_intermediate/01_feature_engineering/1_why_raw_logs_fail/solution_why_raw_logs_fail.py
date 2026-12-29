# Exercise 1 — Why Raw Logs Fail
#
# Goal: See why raw firewall/NetFlow logs cannot be fed directly to sklearn,
#       what errors you get, and why feature engineering is necessary.

import sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

# A Windows pipe cannot write "→" in its default encoding, so print UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ============================================================
# TASK 1 — Generate and display the raw log
# ============================================================
# Simulate a small raw log with all the problem columns:
# strings (IPs, protocol), timestamps, and a duration with a unit suffix.
print("=" * 60)
print("TASK 1 — Generate and display the raw log")
print("=" * 60)

# The same 2,000 connections are used in all four exercises of this lesson
np.random.seed(42)
n = 2000
timestamps = pd.date_range('2024-01-15 08:00', periods=n, freq='45min')
off_hours = (timestamps.hour < 9) | (timestamps.hour > 17) | (timestamps.dayofweek > 4)
# Some connections are hostile, and a larger share of them arrive off hours
hostile = np.random.rand(n) < np.where(off_hours, 0.35, 0.15)

def pick(values, p_normal, p_hostile):
    return np.where(hostile, np.random.choice(values, n, p=p_hostile),
                             np.random.choice(values, n, p=p_normal))

protocols = pick(['TCP', 'UDP', 'ICMP'], [0.88, 0.08, 0.04], [0.25, 0.40, 0.35])
dst_ports = pick([80, 443, 22, 3389, 8080, 53], [0.30, 0.40, 0.05, 0.03, 0.10, 0.12],
                                                [0.10, 0.15, 0.25, 0.25, 0.10, 0.15])
durations = np.random.exponential(2, n).round(2)
# Hostile traffic moves faster and sends more than it receives
bytes_sent = (60 + durations * np.random.lognormal(np.where(hostile, 8.7, 8.0), 0.8)).astype(int)
bytes_received = (bytes_sent * np.random.lognormal(np.where(hostile, -0.4, 0.4), 0.8)).astype(int)
packets = 1 + np.random.poisson(durations * np.random.lognormal(np.where(hostile, 2.8, 2.0), 0.6))
# The firewall blocks hostile traffic and gets 5% of its decisions wrong
actions = np.where(hostile ^ (np.random.rand(n) < 0.05), 'BLOCK', 'ALLOW')

src_ips = [f"192.168.{np.random.randint(0,5)}.{np.random.randint(1,254)}"
              if np.random.rand() < 0.7 else
              f"{np.random.randint(1,223)}.{np.random.randint(0,255)}.{np.random.randint(0,255)}.{np.random.randint(1,254)}"
              for _ in range(n)]
dst_ips = [f"{np.random.randint(1,223)}.{np.random.randint(0,255)}.0.{np.random.randint(1,254)}"
              for _ in range(n)]

raw_df = pd.DataFrame({
    'timestamp': timestamps.astype(str),
    'src_ip': src_ips,
    'dst_ip': dst_ips,
    'src_port': np.random.randint(1024, 65535, n),
    'dst_port': dst_ports,
    'protocol': protocols,
    'bytes_sent': bytes_sent,
    'bytes_received': bytes_received,
    'packets': packets,
    'duration_str': [f"{d}s" for d in durations],
    'action': actions
})

print("First 5 rows of the raw log:")
print(raw_df.head().to_string())
print(f"\nDtypes:\n{raw_df.dtypes}")
print("\nUsable as-is (numeric): src_port, dst_port, bytes_sent, bytes_received, packets")
print("NOT usable (strings):  timestamp, src_ip, dst_ip, protocol, duration_str, action")

# ============================================================
# TASK 2 — Try to fit a model on raw data
# ============================================================
# sklearn requires all-numeric input. Passing string columns triggers an error.
print("\n" + "=" * 60)
print("TASK 2 — Try to fit a model on raw data")
print("=" * 60)

# Binary label: 1 = the firewall blocked the connection
y = (raw_df['action'] == 'BLOCK').astype(int)

# Select columns including a string column (protocol) to trigger the error
raw_features = raw_df[['bytes_sent', 'bytes_received', 'protocol', 'packets']]

try:
    model = LogisticRegression(max_iter=200)
    model.fit(raw_features, y)
    print("Model fit succeeded (unexpected!)")
except ValueError as e:
    print(f"ValueError: {e}")
    print("Column that caused failure: protocol (a string column)")

# ============================================================
# TASK 3 — Identify all non-numeric columns
# ============================================================
# Build a transformation plan: what needs to happen to each column
# before it can be used as an ML feature.
print("\n" + "=" * 60)
print("TASK 3 — Identify all non-numeric columns")
print("=" * 60)

# Classify each column by whether it is numeric or needs transformation
numeric_cols = raw_df.select_dtypes(include=[np.number]).columns.tolist()
non_numeric_cols = raw_df.select_dtypes(exclude=[np.number]).columns.tolist()

print(f"Numeric columns ({len(numeric_cols)}):     {numeric_cols}")
print(f"Non-numeric columns ({len(non_numeric_cols)}): {non_numeric_cols}")

# A transformation plan encodes domain knowledge about how to handle each column
transformation_plan = {
    'bytes_sent':    'use directly',
    'bytes_received': 'use directly',
    'packets':       'use directly',
    'src_port':      'use directly (or drop — ephemeral ports have little signal)',
    'dst_port':      'map to port_risk_score (encode security knowledge)',
    'protocol':      'one-hot encode (TCP/UDP/ICMP)',
    'src_ip':        'extract: is_private, /24 subnet',
    'dst_ip':        'extract: is_private, known-bad list lookup',
    'timestamp':     'extract: hour_of_day, day_of_week, is_business_hours',
    'duration_str':  'parse float from string (strip "s" suffix)',
    'action':        'drop — this is the target variable, not a feature',
}

print("\nTransformation plan:")
for col, plan in transformation_plan.items():
    print(f"  {col:<15} → {plan}")

# ============================================================
# TASK 4 (BONUS) — IP address analysis
# ============================================================
# Write a function to classify IPs as private (RFC 1918) or public.
# Private ranges: 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — IP address analysis")
print("=" * 60)

def is_private_ip(ip_str):
    """Return True if IP is in an RFC 1918 private range."""
    if ip_str.startswith("10."):
        return True
    if ip_str.startswith("192.168."):
        return True
    if ip_str.startswith("172."):
        # Check 172.16.0.0 – 172.31.255.255
        second_octet = int(ip_str.split('.')[1])
        if 16 <= second_octet <= 31:
            return True
    return False

# Apply to src_ip to create a boolean feature
raw_df['src_is_private'] = raw_df['src_ip'].apply(is_private_ip)

print(f"Private source IPs: {raw_df['src_is_private'].sum()} / {len(raw_df)}")
print(f"Public source IPs:  {(~raw_df['src_is_private']).sum()} / {len(raw_df)}")
print("\nSample with new column:")
print(raw_df[['src_ip', 'src_is_private']].head(10).to_string())

print("\n--- Exercise 1 complete. Move to ../2_numeric_feature_extraction/solution_numeric_feature_extraction.py ---")
