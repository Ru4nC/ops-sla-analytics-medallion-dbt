select
    id_equipe,
    nome_equipe,
    upper(left(trim(regional), 1)) || lower(substring(trim(regional), 2)) as regional,
    tipo_servico,
    dt_ingestao
from {{ ref('stg_equipes') }}