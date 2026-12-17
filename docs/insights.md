# US Airline Flight Performance — Business Insights

## 1. Executive Summary

This analysis evaluates US airline flight performance during 2023 using a validated dataset containing 6,846,916 flight records. The analysis was performed using Python, DuckDB, Pandas and Plotly following an end-to-end ETL process.

The objective is to identify operational performance patterns, major delay contributors and opportunities for improving airline reliability.

## 2. Overall Performance Indicators

| KPI | Result |
|---|---:|
| Total flight records | 6,846,916 |
| Completed flights | 6,743,373 |
| On-time flights | 5,356,674 |
| Delayed flights | 1,386,699 |
| Cancelled flights | 86,991 |
| Diverted flights | 16,552 |
| On-time rate | 79.44% |
| Delay rate | 20.56% |
| Cancellation rate | 1.27% |
| Diversion rate | 0.24% |
| Average arrival delay | 6.63 minutes |
| Median arrival delay | -6 minutes |

On-time and delay rates are calculated using completed flights. Cancellation and diversion rates are calculated using total flight records.

## 3. Key Business Findings

### 3.1 Airline Performance

Republic Airways achieved the highest on-time performance at 86.93%, followed by Endeavor Air at 86.08% and SkyWest Airlines at 83.74%.

However, Republic Airways also recorded a cancellation rate of 2.76%. This highlights the importance of evaluating multiple performance indicators when comparing airlines.

### 3.2 Major Delay Contributors

| Delay cause | Reported minutes | Contribution |
|---|---:|---:|
| Late aircraft | 38,310,004 | 40.03% |
| Carrier | 34,862,074 | 36.43% |
| National Airspace System | 17,310,028 | 18.09% |
| Weather | 5,009,341 | 5.23% |
| Security | 206,677 | 0.22% |
| Total | 95,698,124 | 100% |

Late aircraft and carrier-related delays account for 76.46% of reported delay-cause minutes.

These results identify aircraft scheduling, turnaround operations and carrier-related processes as priority areas for further investigation.

### 3.3 Weather and Flight Performance

| Metric | Normal weather | Bad weather |
|---|---:|---:|
| Delay rate | 19.45% | 30.67% |
| Cancellation rate | 0.99% | 3.71% |
| Average arrival delay | 5.34 min | 18.34 min |

Adverse weather conditions are associated with an increase of 11.22 percentage points in the flight delay rate.

However, this relationship does not establish causation because weather observations are recorded at daily airport level rather than individual flight level.

### 3.4 Delay Buildup Throughout the Day

| Period | Delay rate | Avg. departure delay | Avg. arrival delay |
|---|---:|---:|---:|
| Morning | 14.01% | 6.44 min | 0.58 min |
| Afternoon | 23.57% | 14.21 min | 9.25 min |
| Evening | 28.45% | 19.67 min | 13.86 min |
| Night | 9.92% | 5.93 min | -1.28 min |

Delay rates increase substantially from morning to evening. This pattern is consistent with operational disruptions accumulating throughout the day.

Night flights show lower delay rates but also represent a smaller flight population.

### 3.5 Aircraft Age and Flight Delays

Alaska Airlines recorded a delay rate of 21.08% for aircraft aged 0–5 years and 16.56% for aircraft aged 21 years and above.

In contrast, Allegiant Air recorded delay rates of 23.50% and 28.41% for the same respective age categories.

These contrasting patterns indicate that aircraft age alone is not a reliable explanation for flight delays. Other operational factors require investigation.

## 4. Additional Analytical Observations

### 4.1 Airport Performance

Stockton Airport recorded a delay rate of 47.84%, based on 533 completed flights.

Among the displayed airports meeting the minimum threshold of 1,000 completed flights, Rafael Hernández Airport (BQN) recorded a delay rate of 33.47%, followed by Mercedita Airport (PSE) at 33.05%.

Minimum flight-count thresholds are used to reduce misleading rankings caused by low flight volumes.

### 4.2 Route Performance

The dataset contains 6,596 distinct directional routes.

Several routes recorded a 100% delay rate but contained only one to five completed flights. Such routes should not be treated as representative of consistently poor performance.

A minimum threshold of 500 completed flights is applied in the route ranking visualisation.

### 4.3 Monthly Performance

Among the January–October results available in the exported report, July recorded the highest delay rate at 28.56%, followed by June at 27.06%.

October recorded the lowest delay rate among these displayed months at 15.60%.

These findings indicate elevated delays during the observed summer months.

### 4.4 Weekday Performance

Sunday recorded the highest delay rate at 22.60%, followed by Friday at 22.49%.

Tuesday recorded the lowest delay rate at 17.50%.

These patterns can support operational resource planning and scheduling decisions.

## 5. Business Recommendations

### Recommendation 1 — Improve Aircraft Turnaround and Scheduling

Prioritise investigation of late aircraft and carrier-related delays, which collectively account for 76.46% of reported delay-cause minutes.

Review turnaround times, aircraft rotations, maintenance coordination and scheduling buffers to identify opportunities for reducing operational disruptions.

### Recommendation 2 — Strengthen Weather Preparedness

Use weather forecasts and historical airport performance to support proactive operational planning.

Consider additional scheduling flexibility, contingency resources and passenger communication during anticipated adverse weather conditions.

### Recommendation 3 — Optimise Resource Allocation

Allocate operational resources based on high-risk departure periods, seasonal trends and airport or route performance.

Give particular attention to evening operations and high-volume routes with consistently elevated delay rates.

Monitor both delay percentages and absolute delayed-flight counts when prioritising improvements.

## 6. Data and Analytical Limitations

- The dataset covers 2023 and may not represent current airline performance.
- The January 2024-labelled dataset was excluded because it duplicated January 2023 records.
- Exact departure timestamps are unavailable. Departure-period categories are used instead of hourly analysis.
- A unique flight identifier is unavailable, limiting duplicate identification and individual flight tracking.
- Aircraft information is unavailable for cancelled and diverted flights.
- Weather observations are recorded at daily airport level.
- Bad-weather classification uses project-defined thresholds.
- Weather measurement units require source verification.
- Extreme delay values were retained and flagged because they may represent genuine disruptions.
- Delay-cause percentages represent shares of reported delay minutes, not percentages of delayed flights.
- Observed associations do not establish causal relationships.
- The exported analytical text report displays only the first ten rows of each result. Complete rankings should be obtained from the analytical notebook or DuckDB queries.
- Dashboard record previews and downloads are currently limited to 1,000 matching records.

## 7. Conclusion

The airline ETL and analysis project demonstrates how raw operational data can be transformed into reliable analytical datasets and meaningful business insights.

The results highlight late aircraft arrivals, carrier-related delays, adverse weather and evening operations as important areas for further operational investigation.

The reusable analytical modules, interactive visualisations and Streamlit dashboard provide a foundation for data-driven airline performance monitoring and decision-making.