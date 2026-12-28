# Data Pilot

Painel de vendas interativo em Python com **Streamlit**, **Plotly** e um agente de IA conectado ao **OpenRouter** (sem framework de agentes). Você pergunta em português, o modelo escolhe qual função Python chamar, e o código devolve os números exatos.

> **Regra de ouro:** o Python calcula, a IA só explica. Assim, até um modelo gratuito responde com precisão e sem inventar valores.

## Origem dos Dados

A base `data/sales.csv` é um dataset fictício de vendas de e-commerce ao longo de 2025, contendo propositalmente:
- formatos mistos de data (`YYYY-MM-DD` e `DD/MM/YYYY`);
- variações de escrita no status (`Concluído`, `concluido`, `CONCLUÍDO`, etc.);
- registros duplicados.

O script `src/data_prep.py` trata esses problemas, cria a coluna `revenue` e salva `data/sales_clean.csv` usando `;` como separador e `,` como decimal.

## Estrutura do Projeto

```text
data-pilot/
├── app.py                 # Interface Streamlit (Painel + Chat)
├── data/
│   ├── sales.csv          # Base bruta
│   └── sales_clean.csv    # Base limpa (gerada pelo data_prep.py)
├── src/
│   ├── data_prep.py       # Limpeza e padronização dos dados
│   ├── metrics.py         # Funções determinísticas de métricas
│   ├── tools.py           # Schemas JSON e executor de ferramentas
│   └── agent.py           # Integração com OpenRouter (function calling)
├── .env.example           # Modelo de variáveis de ambiente
├── .gitignore             # Protege o .env e caches
├── requirements.txt       # Dependências do projeto
└── README.md
```

## Como Instalar e Rodar

1. Clone o repositório e entre na pasta:
   ```bash
   git clone https://github.com/SEU-USUARIO/data-pilot.git
   cd data-pilot
   ```

2. Crie e ative um ambiente virtual e instale as dependências:
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/macOS
   source .venv/bin/activate

   pip install -r requirements.txt
   ```

3. Configure as variáveis de ambiente:
   - Copie `.env.example` para `.env`:
     ```bash
     cp .env.example .env
     ```
   - Preencha `OPENROUTER_API_KEY` com sua chave do [OpenRouter](https://openrouter.ai/).
   - O modelo padrão é `openrouter/free` (gratuito e sujeito a limites de velocidade/uso).

4. Execute a limpeza dos dados (opcional, pois o app também gera se não existir):
   ```bash
   python src/data_prep.py
   ```

5. Inicie o painel com **Streamlit**:
   ```bash
   streamlit run app.py
   ```

## Ferramentas Disponíveis para a IA

| Ferramenta | Descrição | Parâmetros |
|---|---|---|
| `receita_total` | Receita total de pedidos concluídos | `categoria` (opcional) |
| `total_pedidos` | Quantidade de pedidos concluídos | `categoria` (opcional) |
| `ticket_medio` | Receita / pedidos concluídos | `categoria` (opcional) |
| `clientes_unicos` | Clientes distintos com pedido concluído | `categoria` (opcional) |
| `taxa_cancelamento` | Percentual de pedidos cancelados | `categoria` (opcional) |
| `receita_media_por_cliente` | **[Melhoria]** Receita média por cliente único | `categoria` (opcional) |
| `top_cidades` | **[Melhoria]** Ranking das cidades com maior receita | `limite` (padrão 5), `categoria` (opcional) |
| `receita_por_periodo` | **[Melhoria]** Receita, pedidos e ticket médio entre duas datas | `data_inicio`, `data_fim`, `categoria` (opcional) |

## Melhorias Implementadas

Além do escopo base, este projeto inclui:
- **Nova métrica:** `receita_media_por_cliente` exibida em card no painel e disponível no chat.
- **Novo gráfico:** Top 5 cidades que mais vendem (barras horizontais no Plotly).
- **Nova intenção com parâmetros:** `receita_por_periodo`, permitindo consultas por intervalo de datas diretamente no chat.

## Evidências de Funcionamento

### Painel de Vendas
![Painel de Vendas](docs/painel.png)

### Conversa com os Dados (números validados pelo Python)
![Conversa com os Dados](docs/chat.png)
