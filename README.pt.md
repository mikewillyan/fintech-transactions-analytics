<div align="right">
  <a href="./README.md">🇺🇸 English</a> | <strong>🇧🇷🇵🇹 Português</strong>
</div>

# Financial Transactions, Commissions & Anomaly Analytics

**Solução Ponta a Ponta de BI para Private Banking & FinTech** | `Python` • `SQL (Star Schema)` • `Power BI (.pbip / DAX / HTML Visuals / RLS)`

🔗 **[Abrir Dashboard Interativo ao Vivo no Power BI](https://app.powerbi.com/view?r=eyJrIjoiMzEzNjJjNGMtZjViMS00MzIzLWE0YjctNDFkMTcwYjJmZDcwIiwidCI6Ijc2MjEwYjRkLTA3ODUtNDE2Mi05OWQ2LTFlMWFkNjFmZGNlMCJ9)**

---

## 1. Problema de Negócio

Lideranças de Private Banking e FinTechs precisam de visibilidade contínua sobre **volume transacional, receita de comissões, horários de pico operacional e anomalias de compliance/tarifação** entre múltiplas áreas de gestão e moedas. Planilhas manuais ou extrações planas geram atrasos nos relatórios, inconsistências cambiais e falhas na detecção de perda de receita (*revenue leakage*) ou atividades suspeitas.

Este projeto entrega um fluxo analítico em nível de produção que:
1. Limpa e valida dados transacionais brutos multi-moeda (`EUR`, `USD`, `BRL`, `GBP`).
2. Modela os dados em **Star Schema** cobrindo **7 áreas de gestão**, **35 assessores**, **800 clientes** e **10 produtos financeiros**.
3. Publica um **relatório executivo interativo de 3 páginas no Power BI** (formato `.pbip` versionável no Git, com DAX, visuais HTML/CSS e RLS) sinalizando **121 anomalias financeiras e operacionais**.

---

## 2. Resumo Executivo (2025)

| Métrica | Resultado |
| :--- | :--- |
| **Transações Concluídas** | `45.115` (`91,1%` de taxa de liquidação concluída) |
| **Volume Líquido Transacionado** | `€368.243.203,65` (`€368,2M`) |
| **Receita Total de Comissões** | `€2.217.949,61` (`0,60%` de taxa efetiva) |
| **Ticket Médio** | `€8.162,32` |
| **Anomalias Sinalizadas** | `121` (`48` Estruturação, `38` Picos Fora de Horário, `35` Outliers de Comissão) |

---

## 3. Análise Passo a Passo, Achados & Ações Recomendadas

### Parte A — Receita Executiva & Concentração de Clientes

#### 1. Performance por Área de Gestão
![Receita de Comissões por Área de Gestão](./assets/charts/chart_01_area_ranking.png)
- **Achado:** *Wealth Core* (`€388k`, `17,5%`) e *Digital Private* (`€387k`, `17,4%`) lideram entre as 7 áreas de gestão, respondendo por `34,9%` da receita total de comissões.
- **Ação Recomendada:** Replicar o modelo de abordagem comercial de *Wealth Core* e *Digital Private* nas áreas de menor receita (*Corporate FX* com `€230k` e *Advisory Plus* com `€269k`).

#### 2. Margem por Produto vs. Volume Transacionado
![Receita de Comissões por Categoria de Produto](./assets/charts/chart_02_product_mix.png)
- **Achado:** *Wealth Advisory* gera `31,8%` das comissões (`€705k` a `1,22%` de taxa efetiva) com apenas `15,7%` do volume, enquanto *Crypto Custody* entrega `1,04%` (`€414k`). Produtos de alto volume (*Equity Trade* e *FX Transfer*) operam a `0,42%`.
- **Ação Recomendada:** Expandir o cross-sell de *Wealth Advisory* para contas *Corporate* e *Affluent* que hoje operam majoritariamente em *FX Transfer* e *Equity Trade*.

#### 3. Sazonalidade & Pico no 4º Trimestre
![Tendência Mensal de Receita de Comissões](./assets/charts/chart_03_monthly_trend.png)
- **Achado:** A receita de comissões atingiu o pico no Q4 (`29,2%` das comissões anuais), com Nov–Dez gerando `€449k` após a queda sazonal de Agosto (`€154k`).
- **Ação Recomendada:** Estruturar campanhas de pré-posicionamento no Q3 (Agosto) para suavizar a sazonalidade e preparar a capacidade das mesas antes dos aportes de Q4.

#### 4. Concentração de Pareto (Top 10 Clientes)
![Top 10 Clientes por Receita de Comissões](./assets/charts/chart_04_top10_clients.png)
- **Achado:** Os **Top 10 clientes geram `26,4%` da receita total de comissões**, liderados por *Marta Teixeira* (`€148,5k`), sendo `8` de `10` do segmento *Private*.
- **Ação Recomendada:** Criar monitoramento dedicado de relacionamento e alertas preventivos de churn para as Top 10 contas do segmento Private.

<details>
<summary>📷 Ver Página 1 Completa — Executive Overview</summary>

![Power BI Página 1 Executive Overview](./assets/pbi_page1_executive_overview.png)

</details>

---

### Parte B — Capacidade Operacional, Canais & Higiene de Dados

#### 5. Mix de Canais & Lacuna de Atribuição
![Volume Líquido por Canal de Execução](./assets/charts/chart_05_channel_mix.png)
- **Achado:** Canais digitais (*Web Portal* `37,2%`, *Mobile App* `26,3%`, *API* `11,6%`) concentram `75,2%` do volume (`€276,9M`), enquanto `452` ordens concluídas (`€3,9M` / `1,0%`) estão como `Unknown`.
- **Ação Recomendada:** Tornar obrigatório o preenchimento de `channel` na camada de ingestão/API gateway para eliminar os `€3,9M` sem atribuição.

#### 6. Segmentos de Clientes & Exposição Cambial
![Comissões por Segmento e Mix de Moedas](./assets/charts/chart_06_segment_currency.png)
- **Achado:** Clientes *Private* geram `54,9%` das comissões (`€10,6k` ticket médio), enquanto *Corporate* possuem ticket médio de `€19,5k` (`31,2%` das taxas). `EUR` (`54,8%`) e `USD` (`22,3%`) lideram o volume, com `BRL` (`14,9%`) e `GBP` (`8,0%`) compondo a exposição cambial.
- **Ação Recomendada:** Desenhar pacotes de tarifação e hedge cambial específicos para contas *Corporate* de alto ticket (`€19,5k`).

#### 7. Carga Horária & Janelas de Pico Operacional
![Distribuição Horária de Volume UTC](./assets/charts/chart_07_hourly_profile.png)
- **Achado:** `63,1%` do volume líquido (`€232,2M`) é executado entre `09:00–12:00` e `14:00–17:00 UTC`, com pico às `10:00 UTC` (`€45,3M`) durante a abertura do mercado europeu.
- **Ação Recomendada:** Dimensionar auto-scaling de infraestrutura e escala da mesa *Private Desk* especificamente para as janelas de `09:00–17:00 UTC`.

<details>
<summary>📷 Ver Página 2 Completa — Operational & Channel Analytics</summary>

![Power BI Página 2 Operational and Channel Analytics](./assets/pbi_page2_operational_channel.png)

</details>

---

### Parte C — Risco, Compliance & Saúde da Liquidação

#### 8. Distribuição das Regras de Anomalia
![Transações Sinalizadas por Regra de Detecção](./assets/charts/chart_08_anomaly_rules.png)
- **Achado:** `121` transações concluídas (`0,27%`) foram sinalizadas por 3 regras: **Estruturação / Smurfing** (`48` / `39,7%`), **Picos de Alto Valor Fora de Horário** (`38` / `31,4%`) e **Outliers na Taxa de Comissão** (`35` / `28,9%`).
- **Ações Recomendadas:**
  - *Estruturação:* Implementar regras de velocidade em tempo real nos canais API/Web para fracionamentos `< €10k` em até 60 minutos.
  - *Picos Fora de Horário:* Exigir aprovação MFA reforçada para transferências `>= €50k` entre `01:00–04:59 UTC`.
  - *Outliers de Comissão:* Auditar permissões de ajuste manual de tarifa para evitar perda de receita.

#### 9. Saúde da Liquidação & Ordens Não Concluídas
![Saúde da Liquidação de Transações](./assets/charts/chart_09_settlement_health.png)
- **Achado:** `8,9%` do total de ordens (`4.423` de `49.538`) não foram concluídas — `2.454` (`4,9%`) foram *Revertidas/Falhas* e `1.969` (`4,0%`) seguem *Pendentes*.
- **Ação Recomendada:** Mapear causas raiz de falhas/reversões por canal e moeda para recuperar volume represado.

#### 10. Fila Priorizada para Revisão de Compliance
![Tabela de Top Transações Sinalizadas](./assets/charts/chart_10_flagged_table.png)
- **Achado:** Os 8 alertas de maior valor (`€155,9k` a `€183,8k`) são todos *Off-Hour High-Value Spikes* em *Crypto Custody* executados via *Private Desk* entre `01:00–04:00 UTC`.
- **Ação Recomendada:** Direcionar ordens noturnas de *Crypto Custody* via *Private Desk* diretamente para fila automatizada de revisão pré-liquidação.

<details>
<summary>📷 Ver Página 3 Completa — Risk & Anomaly Monitoring</summary>

![Power BI Página 3 Risk and Anomaly Monitoring](./assets/pbi_page3_risk_anomaly.png)

</details>

---

## 4. Engenharia de Dados, SQL & Python

### Pipeline ETL & Detecção de Anomalias em Python (`python/`)
A ingestão bruta (`50.327` linhas em `data/raw/`) apresentava inconsistências multi-moeda comuns em ambientes produtivos. O pipeline em Python (`pandas`, `numpy`) realiza limpeza, governança e sinalização de risco:

| Etapa | Script | Operações & Impacto |
| :--- | :--- | :--- |
| **1. ETL & Qualidade** | [`01_etl_cleaning.py`](./python/01_etl_cleaning.py) | Remoção de `744` `transaction_id` duplicados; padronização de `currency`, `status` e `channel`; recuperação de `743` valores `amount_eur` via `amount_local * fx_rate_to_eur`; quarentena de `45` registros não positivos; exportação de `49.538` linhas limpas. |
| **2. Detecção de Anomalias** | [`02_anomaly_detection.py`](./python/02_anomaly_detection.py) | Janela móvel de 60 minutos por cliente para *Structuring / Smurfing* (`48`), regra de horário noturno de alto valor (`38`) e desvio entre taxa efetiva e taxa padrão (`35`), exportando `121` alertas para `fact_anomalies.csv`. |

### Modelagem Dimensional & Camada Analítica em SQL (`sql/`)
- **Star Schema & Índices ([`01_star_schema.sql`](./sql/01_star_schema.sql)):** Define `fact_transactions` conectada a `dim_clients`, `dim_advisors` e `dim_products`, com índices compostos em `(txn_date)`, `(client_id)`, `(advisor_id)` e `(status, txn_hour)`.
- **KPIs Analíticos ([`02_business_kpis.sql`](./sql/02_business_kpis.sql)):** Uso de **CTEs** e **Window Functions** (`LAG()` para crescimento MoM, `DENSE_RANK()` e `SUM() OVER()` para participação acumulada de Pareto).
- **Views para BI ([`03_analytical_views.sql`](./sql/03_analytical_views.sql)):** Disponibiliza `vw_executive_monthly_kpis`, `vw_area_product_performance`, `vw_pareto_top_clients` e `vw_compliance_anomaly_alerts` prontas para consumo.

---

## 5. Arquitetura & Stack Técnica

- **Dicionário de Dados:** [`docs/data_dictionary.md`](./docs/data_dictionary.md)
- **Camada SQL:** [`sql/01_star_schema.sql`](./sql/01_star_schema.sql) | [`sql/02_business_kpis.sql`](./sql/02_business_kpis.sql) | [`sql/03_analytical_views.sql`](./sql/03_analytical_views.sql)
- **Projeto Power BI (`.pbip`) & DAX:** [`powerbi/dashboard/`](./powerbi/dashboard/) | [`powerbi/dax_measures.dax`](./powerbi/dax_measures.dax) | [`powerbi/README.md`](./powerbi/README.md)

---

## 6. Como Reproduzir

```bash
pip install -r requirements.txt
python python/01_etl_cleaning.py
python python/02_anomaly_detection.py
```
