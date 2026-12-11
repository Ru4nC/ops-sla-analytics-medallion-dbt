select 
    cast(id_ocorrencia as integer) as id_ocorrencia,
    cast(id_equipe as integer) as id_equipe,
    trim(regional) as regional,
    trim(categorias) as categorias,
    trim(prioridade) as prioridade,
    cast(data_abertura as timestamp) as data_abertura,
    cast(data_fechamento as timestamp) as data_fechamento,
    cast(sla_alvo_horas as integer) as sla_alvo_horas,
    trim(status) as status,
    cast(custo_estimado as double) as custo_estimado
    cast(dt_ingestao as timestamp) as dt_ingestao
from {{ source('bronze', 'raw_ocorrencias') }}