"""
Gera um dataset sintético de atendimentos com a mesma estrutura e os mesmos
defeitos propositais do case original. Nenhum dado real é usado aqui: tudo é
inventado a partir de proporções calibradas, só para o notebook ser reproduzível
sem expor a base do processo seletivo.

Uso:
    python gerar_dataset_sintetico.py
    -> escreve atendimentos.csv na pasta atual
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 15000

canais = rng.choice(['Chat', 'Telefone', 'App'], N, p=[0.422, 0.328, 0.250])

# mix de complexidade por canal: Chat recebe a carteira fácil, Telefone a difícil
mix = {'Chat': [0.748, 0.203, 0.049],
       'Telefone': [0.300, 0.252, 0.448],
       'App': [0.470, 0.300, 0.230]}
comp = np.array([rng.choice(['Baixa', 'Média', 'Alta'], p=mix[c]) for c in canais])

# FCR declarado: dentro de cada estrato, o Telefone resolve mais que o Chat
fcr_p = {('Chat', 'Baixa'): 0.848, ('Chat', 'Média'): 0.703, ('Chat', 'Alta'): 0.548,
         ('Telefone', 'Baixa'): 0.914, ('Telefone', 'Média'): 0.810, ('Telefone', 'Alta'): 0.646,
         ('App', 'Baixa'): 0.86, ('App', 'Média'): 0.74, ('App', 'Alta'): 0.60}
fcr = np.array([rng.random() < fcr_p[(c, k)] for c, k in zip(canais, comp)])

# reabertura em 7 dias: no Chat fica ~20% em qualquer complexidade (plana);
# nos outros canais cresce com a dificuldade do caso
reab_p = {('Chat', 'Baixa'): 0.206, ('Chat', 'Média'): 0.193, ('Chat', 'Alta'): 0.224,
          ('Telefone', 'Baixa'): 0.067, ('Telefone', 'Média'): 0.092, ('Telefone', 'Alta'): 0.125,
          ('App', 'Baixa'): 0.125, ('App', 'Média'): 0.141, ('App', 'Alta'): 0.158}
reab = np.array([rng.random() < reab_p[(c, k)] for c, k in zip(canais, comp)])

# duração em minutos, lognormal por complexidade
dur_base = {'Baixa': 13.8, 'Média': 36.4, 'Alta': 84.0}
dur = np.array([rng.lognormal(np.log(dur_base[k]) - 0.3, 0.7) for k in comp])

ini = pd.Timestamp('2026-03-01')
ab = ini + pd.to_timedelta(rng.integers(0, 90 * 24 * 60, N), unit='m')
fe = ab + pd.to_timedelta(dur, unit='m')

# CSAT com ausência não aleatória: quem teve desfecho ruim responde menos
base_csat = np.where(fcr, 4.3, 2.6) - np.where(reab, 1.3, 0)
csat = np.clip(np.round(rng.normal(base_csat, 0.8)), 1, 5)
p_nulo = np.where(fcr, 0.146, 0.483)
csat = np.where(rng.random(N) < p_nulo, np.nan, csat)

df = pd.DataFrame({
    'id_atendimento': [f'AT{100000 + i}' for i in range(N)],
    'canal': canais,
    'data_hora_abertura': ab.strftime('%Y-%m-%d %H:%M:%S'),
    'data_hora_fechamento': fe.strftime('%Y-%m-%d %H:%M:%S'),
    'complexidade': comp,
    'resolvido_primeiro_contato': np.where(fcr, 'Sim', 'Não'),
    'csat': csat,
    'id_cliente': [f'CLI{rng.integers(1, 8000):05d}' for _ in range(N)],
    'id_atendente': [f'{c[:3].upper()}{rng.integers(1, 46):03d}' for c in canais],
    'reaberto_em_7dias': np.where(reab, 'Sim', 'Não'),
})

# defeitos propositais, para a etapa de limpeza do notebook ter o que tratar:
# 1) 150 ids duplicados (gravação dupla: fechamento alguns minutos depois)
dup_idx = rng.choice(N, 150, replace=False)
dups = df.loc[dup_idx].copy()
fe2 = pd.to_datetime(dups['data_hora_fechamento']) + pd.to_timedelta(rng.integers(1, 5, 150), unit='m')
dups['data_hora_fechamento'] = fe2.dt.strftime('%Y-%m-%d %H:%M:%S')
flip = rng.choice([True, False], 150, p=[0.4, 0.6])
dups.loc[flip, 'csat'] = np.clip(np.round(rng.normal(3, 1, flip.sum())), 1, 5)

# 2) 294 durações negativas (abertura e fechamento trocados na mesma data)
neg_idx = rng.choice(df.index.difference(dup_idx), 294, replace=False)
tmp = df.loc[neg_idx, 'data_hora_abertura'].copy()
df.loc[neg_idx, 'data_hora_abertura'] = df.loc[neg_idx, 'data_hora_fechamento'].values
df.loc[neg_idx, 'data_hora_fechamento'] = tmp.values

# 3) 39 durações acima de 24h (erro de +1 dia no fechamento)
big_idx = rng.choice(df.index.difference(dup_idx).difference(neg_idx), 39, replace=False)
fe3 = pd.to_datetime(df.loc[big_idx, 'data_hora_fechamento']) + pd.Timedelta(days=1)
df.loc[big_idx, 'data_hora_fechamento'] = fe3.dt.strftime('%Y-%m-%d %H:%M:%S')

final = (pd.concat([df, dups], ignore_index=True)
           .sample(frac=1, random_state=7)
           .reset_index(drop=True))
final.to_csv('atendimentos.csv', index=False)
print(f'atendimentos.csv gerado: {len(final)} linhas, {final["id_atendimento"].duplicated().sum()} duplicados injetados')
