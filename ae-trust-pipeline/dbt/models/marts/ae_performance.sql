-- The reporting table: latest version of each month, with the four-hour percentage.
select
    *,
    round(100.0 * (attendances - over_4h) / nullif(attendances, 0), 1) as pct_within_4h,
    round(100.0 * (type1_attendances - type1_over_4h) / nullif(type1_attendances, 0), 1)
        as type1_pct_within_4h
from {{ ref('ae_versions') }}
qualify version_seq = max(version_seq) over (partition by month)
