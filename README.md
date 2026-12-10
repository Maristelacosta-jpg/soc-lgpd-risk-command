# 🛡️ RBVM & LGPD Risk Command

Painel interativo desenvolvido em **Python**, **Streamlit** e **Plotly** para visualização executiva de vulnerabilidades, exposição financeira a risco, tempo de remediação e concentração operacional por dia da semana e horário.

## 🔗 Aplicação ao vivo
Acesse o dashboard em: [RBVM & LGPD Risk Command](https://soc-lgpd-risk-command-eftghgxzecbjgrephgcbje.streamlit.app/)

## ✨ Funcionalidades e Visualizações
* **Filtros dinâmicos:** segmentação por **Área / Domínio** (*Cloud & APIs*, *Dados Pessoais (LGPD)*, *Endpoints* e *IAM & Acessos*) e **Severidade** (*Baixa*, *Média*, *Alta* e *Crítica*).
* **KPIs executivos:** total de achados monitorados, exposição estimada em R$, score médio de risco e percentual de vulnerabilidades críticas.
* **Evolução mensal por área (Gráfico de Área):** acompanhamento da exposição financeira ao longo do tempo.
* **Peso por severidade (Gráfico de Rosca):** distribuição percentual do impacto por nível de severidade.
* **Dias em aberto vs. Score de risco (Gráfico de Dispersão):** relação entre tempo de exposição e criticidade dos ativos.
* **Score médio por ativo (Gráfico de Barras Horizontais):** comparação entre *Base de Clientes*, *API Pagamentos*, *Servidor Web* e *Portal Interno*.
* **Mapa de calor temporal (Heatmap):** concentração média de score por dia da semana e faixa horária (0h–23h).

## 🛠️ Tecnologias utilizadas
* **Python**
* **Streamlit**
* **Pandas & NumPy**
* **Plotly Express**
