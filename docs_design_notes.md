# Design Notes
Generate reproducible synthetic records using a configured seed; validate required columns, non-empty data and unique order IDs; impute only configured numeric measurements; apply ffill then bfill; report missing counts, standard deviations and runtime. For real data, sort by event timestamp and consider group-wise filling.
