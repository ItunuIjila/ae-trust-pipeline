select month from {{ ref('stg_ae') }}
group by month
having count(*) filter (where org_code = 'RWA') <> 1
