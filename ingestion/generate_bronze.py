import random
from datetime import datetime, timedelta
import duckdb
import pandas as pd

random.seed(42)

# Listas com as opções que vamos sortear
regionais = ["Norte", "Sul", "Leste", "Oeste"]
tipos_servico = ["Emergencial", "Manutenção", "Inspeção"]

# Lista vazia que vai guardar cada linha da tabela
equipes = []
ocorrencias = []
agora = datetime.now()

# Repete 25 vezes (i vai de 1 até 25)
for i in range(1,26):
    linha = {
        "id_equipe": i,
        "nome_equipe": f"EQP-{i:02d}",
        "regional": random.choice(regionais),
        "tipo_servico": random.choice(tipos_servico),
        "dt_ingestao": agora 
    }
    equipes.append(linha)

# Transforma a lista de linhas em uma tabela (DataFrame)
df_equipes = pd.DataFrame(equipes)

# Gera 5.000 ocorrências ligadas às equipes criadas
categorias = [
    "Atendimento Emergencial",
    "Manutenção Preventiva",
    "Inspeção Técnica",
    "Falha de Equipamento",
    "Vistoria",
]
sla_por_prioridade = {"Alta": 4, "Média": 12, "Baixa": 24}

for i in range(1, 5001):
    equipe = random.choice(equipes)
    prioridade = random.choice(["Alta", "Média", "Baixa"])
    sla_alvo = sla_por_prioridade[prioridade]
    status = random.choices(
        ["Concluído", "Em Atendimento", "Cancelado"],
        weights=[0.82, 0.12, 0.06],
    )[0]

    data_abertura = agora - timedelta(
        days=random.randint(1, 180),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )

    if status == "Em Atendimento":
        data_fechamento = None
    else:
        duracao_horas = random.uniform(0.5, sla_alvo * 1.6)
        data_fechamento = data_abertura + timedelta(hours=round(duracao_horas , 2))

    ocorrencias.append({
        "id_ocorrencia": 100000 + i,
        "id_equipe": equipe["id_equipe"],
        "regional": equipe["regional"],
        "categoria": random.choice(categorias),
        "prioridade": prioridade,
        "data_abertura": data_abertura,
        "data_fechamento": data_fechamento,
        "sla_alvo_horas": sla_alvo,
        "status": status,
        "custo_estimado": round(random.uniform(150.0, 2500.0), 2),
        "dt_ingestao": agora,
    })

# Transforma a lista de linhas em uma tabela (DataFrame)
df_ocorrencias = pd.DataFrame(ocorrencias)

#  Injeta sujeira proposital para a camada Silver e os testes de Data Quality tratarem
# 1) Textos bagunçados nas primeiras 100 linhas (espaços e maiúsculas/minúsculas)
sujeira_texto = [" norte ", "NORTE", " sul", "SUL ", " leste ", "OESTE"]
for idx in range(100):
    df_ocorrencias.loc[idx, "regional"] = random.choice(sujeira_texto)

# 2) 10 ocorrências com data_fechamento menor que data_abertura (linhas 100 a 109)
for idx in range(100,110):
    df_ocorrencias.loc[idx, "data_fechamento"] = (
        df_ocorrencias.loc[idx, "data_abertura"] - timedelta(hours=3)
    )

# 3) 10 ocorrências com custo_estimado inválido <= 0 (linhas 110 a 119)
for idx in range(110, 120):
    df_ocorrencias.loc[idx, "custo_estimado"] = random.choice([0.0, -50.0, -120.5])

# 4) 150 duplicatas simulando reprocessamento de carga (15 min depois)
duplicatas = df_ocorrencias.sample(n=150, random_state=42).copy()
duplicatas["dt_ingestao"] = agora + timedelta(minutes=15)
df_ocorrencias = pd.concat([df_ocorrencias, duplicatas], ignore_index=True)

# Conecta no DuckDB, cria o schema bronze e grava a tabela
con = duckdb.connect("data/ops_sla.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS bronze;")
con.execute("CREATE OR REPLACE TABLE bronze.raw_equipes AS SELECT * FROM df_equipes;")
con.execute("CREATE OR REPLACE TABLE bronze.raw_ocorrencias AS SELECT * FROM df_ocorrencias;")


# Confere no terminal quantas linhas gravou e mostra as 5 primeiras 
total_eq = con.execute("SELECT COUNT(*) FROM bronze.raw_equipes;"). fetchone()[0]
total_oc = con.execute("SELECT COUNT(*) FROM bronze.raw_ocorrencias;").fetchone()[0]
print(f"Total de equipes gravadas: {total_eq} | Total de Ocorrências: {total_oc}")
print(con.execute("SELECT * FROM bronze.raw_equipes LIMIT 5;").df())
print(con.execute("SELECT id_ocorrencia, id_equipe, regional, prioridade, status, custo_estimado FROM bronze.raw_ocorrencias LIMIT 5;").df())

con.close()