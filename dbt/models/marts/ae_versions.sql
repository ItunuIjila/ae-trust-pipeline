-- National and per-provider totals for every version, so changes can be seen.
select
    month, version_seq, source_file, added_on, provenance,
    case when grouping(org_code) = 1 then 'ENGLAND' else org_code end as org_code,
    sum(att_type1 + att_type2 + att_other
        + att_booked_type1 + att_booked_type2 + att_booked_other) as attendances,
    sum(over4_type1 + over4_type2 + over4_other
        + over4_booked_type1 + over4_booked_type2 + over4_booked_other) as over_4h,
    sum(att_type1 + att_booked_type1) as type1_attendances,
    sum(over4_type1 + over4_booked_type1) as type1_over_4h,
    sum(wait_12h_plus) as waited_12h_plus
from {{ ref('stg_ae_all_versions') }}
where not is_total_row
group by grouping sets (
    (month, version_seq, source_file, added_on, provenance, org_code),
    (month, version_seq, source_file, added_on, provenance)
)
