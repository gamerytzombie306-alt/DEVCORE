# Retention Diagnostics

## Funnel query shape
```sql
WITH steps AS (
  SELECT player_id,
         MIN(CASE WHEN event = 'join' THEN ts END) AS t_join,
         MIN(CASE WHEN event = 'tutorial_complete' THEN ts END) AS t_tut,
         MIN(CASE WHEN event = 'first_win' THEN ts END) AS t_win,
         MIN(CASE WHEN event = 'first_upgrade' THEN ts END) AS t_up
  FROM events
  WHERE ts >= :start AND ts < :end
  GROUP BY player_id
)
SELECT COUNT(*) AS joiners,
       COUNT(t_tut) AS tut,
       COUNT(t_win) AS win,
       COUNT(t_up)  AS upgrade,
       AVG(EXTRACT(EPOCH FROM (t_win - t_join))) AS avg_seconds_to_win
FROM steps;
```

## Cohort retention
```sql
SELECT DATE_TRUNC('day', first_seen) AS cohort,
       COUNT(DISTINCT player_id) AS size,
       COUNT(DISTINCT CASE WHEN day_offset = 1 THEN player_id END)::float
         / COUNT(DISTINCT player_id) AS d1,
       COUNT(DISTINCT CASE WHEN day_offset = 7 THEN player_id END)::float
         / COUNT(DISTINCT player_id) AS d7
FROM player_days
GROUP BY 1 ORDER BY 1;
```

## Reading the curve
| Shape | Meaning | First move |
| --- | --- | --- |
| Steep drop day 0-1 | onboarding/hook failure | fix first 60 s |
| Flat then cliff at day 7 | content/progression wall | add goals before the wall |
| Sawtooth with no floor | no return loop | add one habit loop |
| Healthy floor then decay | normal | focus on content cadence |

## Segment before concluding
Split by: platform, device class, acquisition source, first-session length,
tutorial completed, region. A total-line improvement can hide a segment regression.

## Sample-size sanity
For a base D1 of 30% and a 3-point lift, you need roughly 2,000+ installs per arm
at 80% power. Below that, report direction only, not significance.

## Instrumentation minimum
```
session_start(ts, source, platform, device_class, app_version)
tutorial_step(step_id, ts)
first_win(ts)
upgrade(id, cost, level, ts)
purchase_attempt(sku, price, result, ts)
session_end(ts, duration, reason)
```
Every event carries a stable `player_id` and `event_version`.
