select
    id_ocorrencia,
    id_equipe,
    cast(strftime(cast(data_abertura as date), '%Y%m%d') as integer) as id_data_abertura,
    categoria,
    prioridade,
    status,
    data_abertura,
    data_fechamento,
    sla_alvo_horas,
    tempo_atendimento_horas,
    fl_dentro_sla,
    custo_estimado
from {{ ref('slv_ocorrencias') }}
where fl_data_invalida = 0
  and fl_custo_invalido = 0