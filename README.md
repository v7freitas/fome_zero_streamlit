# Fome Zero - Dashboard Estratégico de Restaurantes

Dashboard interativo para analisar a operação global do marketplace **Fome Zero**. O projeto transforma dados de restaurantes da base Zomato em indicadores e visualizações que apoiam decisões estratégicas sobre expansão geográfica, posicionamento de preço, experiência do cliente e oferta gastronômica.

## Acesse o dashboard

O aplicativo está disponível em: [Fome Zero App](https://fomezeroapp-jktkuxz9pw8vlyakjbq4hv.streamlit.app/)

## Objetivo de negócio

O Fome Zero conecta clientes e restaurantes. Para apoiar a liderança na compreensão do negócio, este projeto organiza os dados disponíveis em uma visão analítica acessível, respondendo perguntas como:

- Onde estão concentrados os restaurantes, cidades e países da plataforma?
- Quais mercados combinam escala, avaliações e diversidade de culinárias?
- Como preço médio, nota, volume de votos, delivery e reservas variam entre países e cidades?
- Quais culinárias e restaurantes se destacam por popularidade, avaliação e custo-benefício?

O foco não é apenas apresentar números: é permitir que decisões de priorização comercial, expansão de cobertura, parcerias e posicionamento de produto sejam tomadas com base em evidências.

## Funcionalidades

- Visão global com KPIs de restaurantes, países, cidades, avaliações e culinárias.
- Filtro por país e exportação dos dados tratados em CSV.
- Mapa geográfico hierárquico: começa por país e detalha cidades, localidades e restaurantes conforme o zoom.
- Análises por país: presença, preço médio para duas pessoas, variedade gastronômica, avaliações, delivery e reservas.
- Análises por cidade: melhores avaliações, concentração de restaurantes, delivery, reservas e diversidade de culinárias.
- Análises por culinária: popularidade, custo-benefício e restaurantes de destaque.

## Ferramentas utilizadas

| Ferramenta | Uso no projeto |
| --- | --- |
| Python | Linguagem principal para tratamento, análise e construção da aplicação. |
| Pandas | Limpeza, transformação, agregações e cálculo dos indicadores. |
| NumPy | Apoio a operações numéricas. |
| Streamlit | Interface web interativa e organização das páginas do dashboard. |
| Plotly | Gráficos interativos para análises por país, cidade e culinária. |
| Folium + Streamlit-Folium | Mapa interativo e visualização geográfica dos restaurantes. |
| Branca | Componente JavaScript personalizado para as camadas hierárquicas do mapa. |
| Pillow | Carregamento e exibição da identidade visual da aplicação. |
| Jupyter Notebook | Exploração e prototipagem da análise (`visao-negocio.ipynb`). |

## Tratamento dos dados

A preparação da base inclui:

1. Remoção de restaurantes duplicados pelo identificador único.
2. Exclusão de registros sem informações essenciais para análise.
3. Remoção de coluna sem utilidade analítica para o dashboard.
4. Tradução de códigos de países e cores para valores compreensíveis.
5. Classificação de faixa de preço.
6. Padronização do custo médio para duas pessoas em dólar.
7. Seleção da primeira culinária informada para criar uma categoria principal por restaurante.

## Estrutura do projeto

```text
.
├── dataset/
│   └── zomato.csv                 # Base de dados utilizada
├── pages/
│   ├── 1_visao_paises.py          # Análises por país
│   ├── 2_visao_cidades.py         # Análises por cidade
│   └── 3_visao_culinarias.py      # Análises por culinária
├── Home.py                         # Página principal e mapa global
├── visao-negocio.ipynb            # Exploração inicial dos dados
├── requirements.txt                # Dependências do projeto
└── PA_Python.pdf                  # Contexto e requisitos do desafio
```

## Como executar

Pré-requisito: Python 3.10 ou superior.

```bash
git clone <url-do-repositorio>
cd zomato_dataset
python -m venv .venv
```

Ative o ambiente virtual:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

Instale as dependências e inicie a aplicação:

```bash
pip install -r requirements.txt
streamlit run Home.py
```

O Streamlit abrirá o dashboard no navegador, normalmente em `http://localhost:8501`.

## Fonte dos dados

O desafio utiliza a base pública **Zomato Restaurants**, indicada no documento do projeto e disponibilizada no Kaggle. O arquivo usado pela aplicação deve permanecer em `dataset/zomato.csv`.

## Próximos passos sugeridos

- Adicionar testes para as regras de limpeza e agregação.
- Centralizar funções repetidas em um módulo comum.
- Incluir filtros de faixa de preço e indicadores comparativos de período, quando houver dados temporais.
- Publicar o dashboard em um ambiente compartilhado para acompanhamento recorrente pelos decisores.
