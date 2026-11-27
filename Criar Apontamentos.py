import pandas as pd
import numpy as np
import random
from faker import Faker
from datetime import date, timedelta

def simular_producao_moldagem(caminho_saida):
    fake = Faker('pt_BR')
    Faker.seed(42)
    random.seed(42)

    # Catálogo de produtos (com distribuição triangular)
    qtd_itens_catalogo = 150
    materiais = ['FERRO FUNDIDO NODULAR', 'FERRO FUNDIDO CINZENTO', 'AÇO CARBONO', 'ALUMÍNIO']
    clientes_catalogo = [fake.company() for _ in range(30)]

    catalogo = []
    for i in range(1, qtd_itens_catalogo + 1):
        codigo_item = f"ITM-{i:04d}"
        descricao = f"PEÇA {fake.word().upper()} {fake.bothify(text='??-###').upper()}"
        cliente = random.choice(clientes_catalogo)
        material = random.choice(materiais)
        
        # Distribuição triangular com pico em 12kg para fechar a média matemática
        peso_galhada_cheio = round(random.triangular(8.0, 30.0, 12.0), 2)
        
        emplacamento = random.randint(1, 4)
        
        rendimento_simulado = random.uniform(0.40, 0.70)
        peso_todas_pecas = peso_galhada_cheio * rendimento_simulado
        
        peso_peca = round(peso_todas_pecas / emplacamento, 2)
        rendimento = round((peso_peca * emplacamento) / peso_galhada_cheio, 4)

        catalogo.append({
            'CÓDIGO ITEM': codigo_item,
            'DESCRIÇÃO': descricao,
            'CLIENTE': cliente,
            'MATERIAL': material,
            'PESO GALHADA': peso_galhada_cheio, 
            'PESO PEÇA': peso_peca,
            'EMPLACAMENTO': emplacamento,
            'RENDIMENTO': rendimento
        })
    
    df_catalogo = pd.DataFrame(catalogo)

    # Configurações da simulação
    data_inicio = date(2026, 7, 1)
    data_fim = date(2026, 7, 31)
    dias_julho = [data_inicio + timedelta(days=x) for x in range((data_fim - data_inicio).days + 1)]
    dias_uteis = [d for d in dias_julho if d.weekday() < 5] 

    # Dicionário de moldadores fixos
    mapa_moldadores = {
        ('FBO 1', 1): 'Alecsander',
        ('FBO 1', 2): 'Felipe',
        ('FBO 2', 1): 'Aldo',
        ('FBO 2', 2): 'Gabriel'
    }
    maquinas = ['FBO 1', 'FBO 2']
    
    op_atual = 284000
    pool_ops = list(range(op_atual, op_atual + 5000))
    random.shuffle(pool_ops) 

    apontamentos = []

    # Motor de simulação diária (Limitado à Capacidade Térmica)
    for dia in dias_uteis:
        for turno in [1, 2]:
            qtd_mix = random.randint(8, 20)
            itens_turno = df_catalogo.sample(qtd_mix).to_dict('records')
            
            # O Forno de 1000kg em 10 horas (ciclo 50min) vaza no máximo 12 toneladas
            # Meta de vazamento do turno entre 9.5 e 10.5 toneladas
            peso_alvo_turno = random.uniform(9500, 10500)
            
            # Peso alvo cortado em partes aleatórias para distribuir entre o mix de SKUs
            cortes = sorted([random.uniform(0, peso_alvo_turno) for _ in range(qtd_mix - 1)])
            distribuicao_peso = [a - b for a, b in zip(cortes + [peso_alvo_turno], [0] + cortes)]

            for idx, item in enumerate(itens_turno):
                peso_destinado = distribuicao_peso[idx]
                caixas_item = int(peso_destinado / item['PESO GALHADA'])
                if caixas_item == 0:
                    continue

                maquina_sorteada = random.choice(maquinas)
                moldador = mapa_moldadores[(maquina_sorteada, turno)]
                op_sorteada = pool_ops.pop(0)

                apontamentos.append({
                    'DATA': dia.strftime("%d/%m/%Y"),
                    'MOLDADOR': moldador,
                    'MÁQUINA': maquina_sorteada,
                    'TURNO': turno,
                    'OP': op_sorteada,
                    'CÓDIGO ITEM': item['CÓDIGO ITEM'],
                    'CLIENTE': item['CLIENTE'],
                    'DESCRIÇÃO': item['DESCRIÇÃO'],
                    'QUANTIDADE CAIXAS MOLDADAS': caixas_item,
                    'PESO PEÇA': item['PESO PEÇA'],
                    'PESO GALHADA': item['PESO GALHADA'],
                    'EMPLACAMENTO': item['EMPLACAMENTO'],
                    'MATERIAL': item['MATERIAL'],
                    'RENDIMENTO': item['RENDIMENTO']
                })

    df_producao = pd.DataFrame(apontamentos)
    df_producao['TOTAL PEÇAS PRODUZIDAS'] = df_producao['EMPLACAMENTO'] * df_producao['QUANTIDADE CAIXAS MOLDADAS']
    df_producao['TOTAL PESO PEÇA'] = df_producao['PESO PEÇA'] * df_producao['TOTAL PEÇAS PRODUZIDAS']
    df_producao['TOTAL PESO GALHADA'] = df_producao['PESO GALHADA'] * df_producao['QUANTIDADE CAIXAS MOLDADAS']
    df_producao['PESO EXCLUSIVO GALHADA'] = round(df_producao['PESO GALHADA'] - (df_producao['EMPLACAMENTO'] * df_producao['PESO PEÇA']), 2)
    df_producao['TOTAL GALHADA EXCLUSIVA'] = round(df_producao['PESO EXCLUSIVO GALHADA'] * df_producao['QUANTIDADE CAIXAS MOLDADAS'], 2)

    colunas_ordem = [
        'DATA', 'MOLDADOR', 'MÁQUINA', 'TURNO', 'OP', 'CÓDIGO ITEM', 'CLIENTE', 
        'DESCRIÇÃO', 'QUANTIDADE CAIXAS MOLDADAS', 'PESO PEÇA', 'PESO GALHADA', 
        'PESO EXCLUSIVO GALHADA', 'EMPLACAMENTO', 'MATERIAL', 'RENDIMENTO', 
        'TOTAL PEÇAS PRODUZIDAS', 'TOTAL PESO PEÇA', 'TOTAL PESO GALHADA', 
        'TOTAL GALHADA EXCLUSIVA'
    ]
    df_producao = df_producao[colunas_ordem]

    df_producao.to_excel(caminho_saida, index=False)

# Caminho
arquivo_saida = r'C:\Users\shenr\Downloads\dados\Excel\Base_Moldagem_Julho2026.xlsx'
simular_producao_moldagem(arquivo_saida)
print('OK!')