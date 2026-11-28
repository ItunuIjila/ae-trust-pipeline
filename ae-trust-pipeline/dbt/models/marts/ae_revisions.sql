-- Figures that changed between one version of a month and the next.
with compared as (
    select *,
        lag(attendances) over w as previous_attendances,
        lag(over_4h) over w as previous_over_4h,
        lag(source_file) over w as previous_file
    from {{ ref('ae_versions') }}
    window w as (partition by month, org_code order by version_seq)
)
select month, org_code, previous_file, source_file, added_on,
       previous_attendances, attendances, previous_over_4h, over_4h
from compared
where previous_file is not null
  and (attendances <> previous_attendances or over_4h <> previous_over_4h)
