select 
    cast(id_equipe as integer) as id_equipe,
    trim(nome_equipe) as nome_equipe,
    trim(regional) as regional,
    trim(tipo_servico) as tipo_servico,
    cast(dt_ingestao as timestamp) as dt_ingestao
from {{ source('bronze', 'raw_equipes') }}