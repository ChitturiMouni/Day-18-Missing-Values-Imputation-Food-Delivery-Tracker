# Trade-offs Report
- Forward fill uses the prior value but may propagate stale measurements.
- Backward fill handles leading gaps but uses future observations.
- Synthetic data is reproducible but does not capture every real-world pattern.
- Standard deviation describes spread; it does not prove imputation quality.
- CSV is easy to inspect but may be slower/larger than columnar formats.
