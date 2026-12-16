with limites as (
    select
        min(cast(data_abertura as date)) as dt_min,
        max(cast(data_abertura as date)) as dt_max
    from {{ ref('slv_ocorrencias') }}
),
datas as (
    select unnest(generate_series(dt_min, dt_max, interval 1 day))::date as data
    from limites
)
select
    cast(strftime(data, '%Y%m%d') as integer) as id_data,
    data,
    extract(year from data) as ano,
    extract(month from data) as mes,
    strftime(data, '%Y-%m') as ano_mes,
    extract(quarter from data) as trimestre,
    extract(isodow from data) as dia_semana_num,
    case when extract(isodow from data) in (6,7) then 1 else 0 end as fl_fim_de_semana
from datas