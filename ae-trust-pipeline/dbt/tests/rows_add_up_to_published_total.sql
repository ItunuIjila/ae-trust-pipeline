-- Our provider rows must add up to the TOTAL row inside each file.
with parts as (
    select source_file, sum(att_type1) as att_type1, sum(att_type2) as att_type2, sum(att_other) as att_other, sum(att_booked_type1) as att_booked_type1, sum(att_booked_type2) as att_booked_type2, sum(att_booked_other) as att_booked_other, sum(over4_type1) as over4_type1, sum(over4_type2) as over4_type2, sum(over4_other) as over4_other, sum(over4_booked_type1) as over4_booked_type1, sum(over4_booked_type2) as over4_booked_type2, sum(over4_booked_other) as over4_booked_other, sum(wait_4_12h) as wait_4_12h, sum(wait_12h_plus) as wait_12h_plus, sum(adm_type1) as adm_type1, sum(adm_type2) as adm_type2, sum(adm_other) as adm_other, sum(adm_non_ae) as adm_non_ae
    from {{ ref('stg_ae_all_versions') }} where not is_total_row group by source_file
),
totals as (
    select * from {{ ref('stg_ae_all_versions') }} where is_total_row
)
select p.source_file
from parts p left join totals t using (source_file)
where t.source_file is null
   or p.att_type1 <> t.att_type1
   or p.att_type2 <> t.att_type2
   or p.att_other <> t.att_other
   or p.att_booked_type1 <> t.att_booked_type1
   or p.att_booked_type2 <> t.att_booked_type2
   or p.att_booked_other <> t.att_booked_other
   or p.over4_type1 <> t.over4_type1
   or p.over4_type2 <> t.over4_type2
   or p.over4_other <> t.over4_other
   or p.over4_booked_type1 <> t.over4_booked_type1
   or p.over4_booked_type2 <> t.over4_booked_type2
   or p.over4_booked_other <> t.over4_booked_other
   or p.wait_4_12h <> t.wait_4_12h
   or p.wait_12h_plus <> t.wait_12h_plus
   or p.adm_type1 <> t.adm_type1
   or p.adm_type2 <> t.adm_type2
   or p.adm_other <> t.adm_other
   or p.adm_non_ae <> t.adm_non_ae
