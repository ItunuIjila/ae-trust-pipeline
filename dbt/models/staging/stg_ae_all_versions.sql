-- Typed and cleaned rows for every file version. TOTAL rows are flagged, not mixed in.
{% set measures = [
  'att_type1','att_type2','att_other','att_booked_type1','att_booked_type2','att_booked_other',
  'over4_type1','over4_type2','over4_other','over4_booked_type1','over4_booked_type2','over4_booked_other',
  'wait_4_12h','wait_12h_plus','adm_type1','adm_type2','adm_other','adm_non_ae'] %}
select
    cast(period || '-01' as date) as month,
    upper(trim(org_code)) as org_code,
    trim(org_name) as org_name,
    trim(region) as region,
    upper(trim(org_code)) = 'TOTAL' or upper(trim(period_label)) = 'TOTAL' as is_total_row,
    {% for m in measures %}cast({{ m }} as bigint) as {{ m }},
    {% endfor %}
    cast(version_seq as integer) as version_seq,
    source_file, sha256, cast(added_on as date) as added_on, provenance
from {{ source('raw', 'ae_monthly') }}
