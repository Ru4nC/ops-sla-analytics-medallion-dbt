with source as (
    select
        id_ocorrencia,
        id_equipe,
        upper(left(trim(regional), 1)) || lower(substring(trim(regional), 2)) as regional,
        categoria,
        prioridade,
        data_abertura,
        data_fechamento,
        sla_alvo_horas,
        status,
        custo_estimado,
        dt_ingestao,
        case
            when data_fechamento is not null and data_fechamento < data_abertura then 1 
            else 0 
        end as fl_data_invalida,
        case
            when custo_estimado <= 0 or custo_estimado is null then 1
            else 0
        end as fl_custo_invalido,
        case
            when data_fechamento >= data_abertura then 
                round(epoch(data_fechamento - data_abertura) / 3600, 2)
            else null
        end as tempo_atendimento_horas,
        row_number() over (partition by id_ocorrencia order by dt_ingestao desc) as rn
    from {{ ref('stg_ocorrencias') }}
)
select 
        id_ocorrencia,
        id_equipe,
        regional,
        categoria,
        prioridade,
        data_abertura,
        data_fechamento,
        sla_alvo_horas,
        status,
        custo_estimado,
        dt_ingestao,
        fl_data_invalida,
        fl_custo_invalido,
        tempo_atendimento_horas,
        case
            when status = 'Concluído' and fl_data_invalida = 0 
                and tempo_atendimento_horas <= sla_alvo_horas then 1
            when status = 'Concluído' and fl_data_invalida = 0  
                and tempo_atendimento_horas > sla_alvo_horas then 0
            else null 
        end as fl_dentro_sla 
    from source
    where rn = 1