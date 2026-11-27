# 🏭 Monitoramento de Moldagem & Eficiência Térmica (End-to-End: Python + Power BI)

<img width="1750" height="982" alt="Dashboard OEE" src="https://github.com/user-attachments/assets/76ffdcfc-b964-44ce-aad6-a7ed00b76a97" />

## 📌 Visão Geral do Projeto
Este projeto dá sequência ao meu portfólio de dados industriais (complementando o repositório [`pcp-carteira-pedidos`](https://github.com/fndhenrique/pcp-carteira-pedidos)), avançando do planejamento comercial para o **Chão de Fábrica e Eficiência Operacional** de uma fundição. O objetivo foi desenvolver um motor de simulação em Python respeitando restrições físicas de fusão e construir um painel executivo no Power BI para monitorar volume vazado, **Rendimento Metálico** e **Custo Térmico de Retorno (Galhada)**.

---

## ⚙️ Engenharia de Dados & Simulação Industrial (Python)
Para simular a operação de julho/2026 (23 dias úteis) sem expor dados confidenciais, o script `scripts/gerador_moldagem.py` estrutura um catálogo técnico relacional e aplica restrições reais de processo:

* **Catálogo Parametrizado & LGPD (`Faker`):** 
  * Geração de 150 SKUs (`ITM-0001` a `ITM-0150`) e 30 clientes anonimizados (`pt_BR`) distribuídos entre 4 ligas metálicas (*Ferro Fundido Nodular, Ferro Fundido Cinzento, Aço Carbono e Alumínio*).
  * Uso de **distribuição triangular** (`random.triangular(8.0, 30.0, 12.0)`) para calibrar o peso bruto das caixas entre 8 kg e 30 kg com concentração modal em 12 kg, emplacamento de 1 a 4 peças/placa e rendimento unitário entre **40% e 70%**.
* **Teoria das Restrições (Gargalo do Forno):** 
  * Dimensionado para um forno de 1.000 kg operando em ciclos de 50 minutos (capacidade máxima de 12 toneladas em 10 horas), o algoritmo limita o metal líquido entre **9,5 e 10,5 toneladas por turno** nas linhas **FBO 1** e **FBO 2**.
  * O peso alvo do turno é dividido via cortes aleatórios entre um mix de 8 a 20 SKUs, fazendo com que a `QUANTIDADE CAIXAS MOLDADAS` seja consequência direta da capacidade térmica do forno.
* **Rastreabilidade Operacional & Balanço de Massa:**
  * Mapeamento fixo de 4 moldadores por equipamento e turno (`FBO 1` e `FBO 2`, Turnos `1` e `2`) e embaralhamento de um pool sequencial de Ordens de Produção (`OP` a partir de `284000`).
  * Cálculo vetorizado das 19 colunas finais (`Base_Moldagem_Julho2026.xlsx`), isolando o **Peso Exclusivo de Galhada** (canais de alimentação que retornam para refusão) em relação ao **Peso Cheio** vazado.

---

## 📊 Dashboard Executivo & UI/UX (Power BI)
O relatório (`dashboard/Dashboard OEE.pbix`) foi projetado com paleta clara de alto contraste para leitura rápida da supervisão e engenharia de processos:

### 🎯 KPIs Principais & Acompanhamento Diário
* **Rendimento Metálico Global (56,41%):** Indicador ponderado com formatação condicional atrelada à meta de engenharia de **55,00%**.
* **Balanço de Massa (kg):** Comparativo entre **Total de Metal Vazado (455,04 Mil kg)**, **Total Peça Boa (256,68 Mil kg)** e **Total Galhada (198,35 Mil kg)**.
* **Custo Térmico de Retorno (R$ 7,09 Mil):** Conversão do volume de sucata interna refundida em impacto financeiro de energia/gás.
* **Produção Mensal & Tendência:** Tabela analítica dia a dia integrada ao gráfico de área para rastrear desvios diários de aproveitamento.

### 🔍 Camadas de Diagnóstico Interativo

#### 1. Pop-up Modal por Cliente & Top 5 Ofensores (UI/UX Avançado)
Para preservar o respiro visual da tela principal, implementei uma **janela modal interativa** via *Bookmarks* (com preservação de filtro) e *Painel de Seleção*. Ao filtrar um cliente no gráfico **Relação Peça x Galhada por Cliente** e acionar o botão de detalhamento, o modal exibe os dias produzidos, a proporção peça/galhada e uma lista rolável (construída com *Cartão Novo* e *Múltiplos Pequenos*) isolando o **Top 5 itens ofensores de sucata** daquele cliente.

<img width="1726" height="980" alt="pop-up" src="https://github.com/user-attachments/assets/ae038964-238e-4472-9cf7-f1826ede7b8b" />


#### 2. Matriz de Rendimento Metálico por Produto & Liga
Gráfico de dispersão cruzando o **Peso Unitário da Peça (Eixo X)** com o **Rendimento Metálico (Eixo Y)** segmentado por material. A linha de corte em **55,00%** permite à Engenharia de Processos identificar imediatamente os moldes que consomem capacidade de forno em excesso.

<img width="1051" height="415" alt="Matriz de rendimento metálico" src="https://github.com/user-attachments/assets/6c3b685e-1656-4fc2-b93a-450b31274f16" />

---

## 🛠️ Tecnologias Utilizadas
* **Linguagem:** Python 3.x
* **Bibliotecas:** `pandas`, `numpy`, `faker`, `openpyxl`, `random`, `datetime`
* **BI & Modelagem:** Power BI Desktop, medidas DAX dinâmicas, Formatação Condicional e Navegação por Indicadores (*Bookmarks*).
