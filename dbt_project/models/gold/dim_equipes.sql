select
    id_equipe,
    nome_equipe,
    regional,
    tipo_servico
from {{ ref('slv_equipes') }}