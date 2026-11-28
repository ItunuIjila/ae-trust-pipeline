select month, org_code from {{ ref('stg_ae') }}
where over4_type1 > att_type1 or over4_type2 > att_type2 or over4_other > att_other
   or over4_booked_type1 > att_booked_type1 or over4_booked_type2 > att_booked_type2
   or over4_booked_other > att_booked_other
