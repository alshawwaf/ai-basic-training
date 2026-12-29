# Exercise 2 — Numeric Feature Extraction
#
# Goal: Derive meaningful numeric features from raw log fields.
#       bytes_per_second, packet_rate, bytes_ratio, port_risk_score,
#       and timestamp-based features.

import numpy as np
import pandas as pd

# ── Rebuild the raw log (self-contained) ──────────────────────────────────────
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

# ============================================================
# TASK 1 — Parse duration and compute bytes_per_second
# ============================================================
# duration_str has a "s" suffix (e.g. "2.34s") that must be stripped
# before converting to float. Then derive bytes_per_second.
print("=" * 60)
print("TASK 1 — Parse duration and compute bytes_per_second")
print("=" * 60)

# Strip the "s" suffix and convert to float
raw_df['duration'] = raw_df['duration_str'].str.rstrip('s').astype(float)

# Derive bytes_per_second; use np.where to avoid division-by-zero
raw_df['bytes_per_second'] = np.where(
    raw_df['duration'] > 0,
    raw_df['bytes_sent'] / raw_df['duration'],
    0
)

print("Sample of duration (raw -> parsed):")
for _, row in raw_df[['duration_str', 'duration']].head(3).iterrows():
    print(f"  raw: '{row['duration_str']}'  ->  float: {row['duration']}")

print(f"\nbytes_per_second stats:")
bps = raw_df['bytes_per_second']
print(f"  mean:  {bps.mean():.1f}")
print(f"  max:   {bps.max():.1f}")
print(f"  min:   {bps.min():.1f}")

# ============================================================
# TASK 2 — Derive packet_rate and bytes_ratio
# ============================================================
# packet_rate = packets / duration  (packets per second)
# bytes_ratio = bytes_sent / (bytes_received + 1)  (upload-to-download ratio)
# Add 1 to denominator to avoid division by zero.
print("\n" + "=" * 60)
print("TASK 2 — Derive packet_rate and bytes_ratio")
print("=" * 60)

raw_df['packet_rate'] = np.where(
    raw_df['duration'] > 0,
    raw_df['packets'] / raw_df['duration'],
    0
)
raw_df['bytes_ratio'] = raw_df['bytes_sent'] / (raw_df['bytes_received'] + 1)

print("packet_rate stats:")
pr = raw_df['packet_rate']
print(f"  mean: {pr.mean():.2f} packets/sec")
print(f"  max:  {pr.max():.2f}  <- suspicious if very high (SYN flood indicator)")
print(f"  min:  {pr.min():.2f}")

print("\nbytes_ratio stats (sent / received):")
br = raw_df['bytes_ratio']
print(f"  mean: {br.mean():.2f}")
print(f"  max:  {br.max():.2f}  <- sent much more than received (potential upload/exfil)")
print(f"  min:  {br.min():.4f}")

# ============================================================
# TASK 3 — Create port_risk_score
# ============================================================
# Map each destination port to a risk score based on security knowledge.
# This embeds domain expertise: the model doesn't need to learn from
# scratch that port 3389 (RDP) is riskier than port 443 (HTTPS).
print("\n" + "=" * 60)
print("TASK 3 — Create port_risk_score")
print("=" * 60)

port_risk_map = {
    80: 1,      # HTTP — standard
    443: 1,     # HTTPS — standard
    53: 2,      # DNS — watch for DNS tunnelling
    8080: 2,    # alternate HTTP, proxies and admin panels
    22: 3,      # SSH — legitimate but targeted
    21: 4,      # FTP — credentials sent in clear text
    3389: 5,    # RDP — frequently exploited
}

def port_to_risk(port):
    """Map a port number to a security risk score."""
    if port in port_risk_map:
        return port_risk_map[port]
    elif port < 1024:
        return 3   # other well-known ports — potentially dangerous
    else:
        return 1   # registered or ephemeral ports, low score by default

raw_df['port_risk_score'] = raw_df['dst_port'].apply(port_to_risk)

print("Port risk score distribution:")
risk_counts = raw_df['port_risk_score'].value_counts().sort_index()
risk_labels = {1: 'standard HTTP/HTTPS', 2: 'DNS and 8080', 3: 'SSH/well-known',
               4: 'FTP', 5: 'RDP'}
for score, count in risk_counts.items():
    label = risk_labels.get(score, 'other')
    print(f"  port_risk_score={score} ({label}): {count} connections")

# ============================================================
# TASK 4 (BONUS) — Extract timestamp features
# ============================================================
# Timestamps carry time-of-day and day-of-week patterns.
# Attacks often happen at night or on weekends when fewer analysts watch.
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Extract timestamp features")
print("=" * 60)

timestamp = pd.to_datetime(raw_df['timestamp'])
raw_df['hour_of_day']       = timestamp.dt.hour
raw_df['day_of_week']       = timestamp.dt.dayofweek   # 0=Mon, 6=Sun
raw_df['is_business_hours'] = (
    (raw_df['hour_of_day'] >= 9) &
    (raw_df['hour_of_day'] <= 17) &
    (raw_df['day_of_week'] < 5)    # Monday-Friday
).astype(int)

# Compare bytes_per_second during business hours vs off-hours
biz = raw_df[raw_df['is_business_hours'] == 1]['bytes_per_second']
off = raw_df[raw_df['is_business_hours'] == 0]['bytes_per_second']

print(f"Business hours connections: {len(biz)}")
print(f"Off-hours connections:      {len(off)}")
print(f"\nMean bytes_per_second:")
print(f"  Business hours: {biz.mean():.1f}")
print(f"  Off-hours:      {off.mean():.1f}")
print(f"\nSample of timestamp features:")
print(raw_df[['timestamp', 'hour_of_day', 'day_of_week', 'is_business_hours']].head(5).to_string())

# Which columns move with the label? Raw fields first, then derived ones
is_block = (raw_df['action'] == 'BLOCK').astype(int)
print("\nCorrelation with BLOCK:")
for col in ['bytes_sent', 'bytes_received', 'packets', 'dst_port']:
    print(f"  raw     {col:<18} {raw_df[col].corr(is_block):.2f}")
for col in ['bytes_per_second', 'packet_rate', 'bytes_ratio', 'port_risk_score']:
    print(f"  derived {col:<18} {raw_df[col].corr(is_block):.2f}")

print("\n--- Exercise 2 complete. Move to ../3_categorical_encoding/solution_categorical_encoding.py ---")
