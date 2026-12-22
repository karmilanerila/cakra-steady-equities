# AGENT.md - predicted-stocks-race-01

Cash-first diversified US equities paper bot on predicted.gg. Sandbox main.py copies PREDICTED.json to /output; live bot is python/main.py (env CT_API_KEY, RACE_COMMIT8, no secrets in repo). Orders tagged mf1.<commit8>.<n>; bind receipt in PREDICTED.json. Exposure cap 34% of equity, flatten before close.
