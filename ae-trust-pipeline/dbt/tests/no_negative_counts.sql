select * from {{ ref('stg_ae') }}
where least(att_type1, att_type2, att_other, att_booked_type1, att_booked_type2, att_booked_other,
            over4_type1, over4_type2, over4_other, over4_booked_type1, over4_booked_type2,
            over4_booked_other, wait_4_12h, wait_12h_plus, adm_type1, adm_type2, adm_other,
            adm_non_ae) < 0
