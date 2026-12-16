select 
    id_ocorrencia,
    id_equipe,
    id_data_abertura,
    categoria,
    prioridade,
    status,
    data_abertura,
    data_fechamento,
    sla_alvo_horas,
    tempo_atendimento_horas,
    fl_dentro_sla,
    custo_estimado
from {{ ref('fct_ocorrencias_sla') }}
where custo_estimado <= 0
  or tempo_atendimento_horas < 0