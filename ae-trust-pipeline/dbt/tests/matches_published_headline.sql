-- Compare our England figures with the headline NHS England reported.
-- A warning, not an error: a genuine revision can move these.
{{ config(severity='warn') }}
select h.month, h.pct_within_4h as published, p.pct_within_4h as ours
from {{ ref('published_headlines') }} h
left join {{ ref('ae_performance') }} p on p.month = h.month and p.org_code = 'ENGLAND'
where p.month is null
   or p.attendances <> h.attendances
   or abs(p.pct_within_4h - h.pct_within_4h) > 0.05
   or abs(p.type1_pct_within_4h - h.type1_pct_within_4h) > 0.05
