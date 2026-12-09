-- One row per hitter per pair of consecutive seasons.
-- Features come only from season t, so nothing from the target season leaks in.
WITH league AS (
    SELECT season, SUM(isolated_power * pa) / SUM(pa) AS lg_iso
    FROM batters
    GROUP BY season
)
SELECT
    now.player_id,
    now.season,
    now.player_age       AS age,
    now.pa,
    now.isolated_power   AS iso,
    now.avg_swing_speed  AS bat_speed,
    league.lg_iso,
    nxt.pa               AS next_pa,
    nxt.isolated_power   AS next_iso
FROM batters AS now
JOIN batters AS nxt
  ON nxt.player_id = now.player_id AND nxt.season = now.season + 1
JOIN league
  ON league.season = now.season
WHERE now.avg_swing_speed IS NOT NULL
ORDER BY now.season, now.player_id;
