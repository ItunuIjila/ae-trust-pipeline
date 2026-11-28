with months as (select distinct month from {{ ref('stg_ae') }}),
expected as (
    select unnest(generate_series(min(month), max(month), interval 1 month))::date as month
    from months
)
select e.month from expected e left join months m using (month) where m.month is null
