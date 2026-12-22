-- D-503 was delivered at 20:15 UTC on 3 Nov. Which day is that for a store in Pune?
SELECT '2026-11-03T20:15:00Z'::timestamptz AT TIME ZONE 'UTC' AS utc_time,
       '2026-11-03T20:15:00Z'::timestamptz AT TIME ZONE 'Asia/Kolkata' AS pune_time;
