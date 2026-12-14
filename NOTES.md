## CSV vs Parquet Performance Comparison

### Extraction Results

| Dataset | Records | CSV (MiB) | Parquet (MiB) | CSV Read (s) | Parquet Read (s) | Parquet Write (s) |
|---|---:|---:|---:|---:|---:|---:|
| Airports | 364 | 0.03 | 0.02 | 0.01 | 0.39 | 0.68 |
| Weather | 132860 | 7.07 | 1.10 | 0.07 | 0.01 | 0.05 |
| Cancelled and Diverted | 104488 | 17.83 | 0.86 | 0.18 | 0.05 | 0.10 |
| US Flights 2023 | 6743404 | 1098.56 | 68.92 | 9.98 | 0.69 | 6.10 |

### Key Observations

- The main flight dataset achieved a 93.7% reduction
  in file size.
- Parquet reading was approximately 14.46 times as
  fast as CSV reading for the main flight dataset.
- Parquet provides efficient compression and columnar
  storage.
- CSV reading was faster for the small airport dataset.
- All four Parquet record counts matched their
  corresponding CSV record counts.
- Original CSV files were preserved without modification.
- The incorrectly labelled January 2024 dataset was
  excluded to prevent duplicate ingestion.

### Benchmark Limitations

- Measurements were collected from a single execution
  on a local machine with approximately 16 GiB RAM.
- Reading times may vary depending on disk performance,
  memory, caching and library initialization overhead.
- File sizes and execution times are rounded.
- Row count validation does not establish complete
  value-level equivalence.