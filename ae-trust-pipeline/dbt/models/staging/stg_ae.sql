-- Provider rows from the latest version of each month only.
select *
from {{ ref('stg_ae_all_versions') }}
where not is_total_row
qualify version_seq = max(version_seq) over (partition by month)
