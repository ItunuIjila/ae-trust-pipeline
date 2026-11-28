select month, org_code, count(*) as copies
from {{ ref('stg_ae') }}
group by month, org_code
having count(*) > 1
