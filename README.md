# 🏖️ Projeto de NLP — Ouvidoria da cidade de Guarujá

## 📌 Objetivo do Projeto

Este projeto foi desenvolvido com o objetivo de aplicar conceitos de **Processamento de Linguagem Natural (NLP)**, **Machine Learning**, **Engenharia de Dados** e **Integração de APIs**, simulando uma **Ouvidoria da cidade de Guarujá**.

O pipeline automatiza todo o fluxo de processamento das manifestações enviadas por turistas e moradores, desde a coleta dos dados até a geração de respostas automáticas utilizando Inteligência Artificial.

Durante o processamento, as mensagens passam pelas etapas de ingestão, consolidação, limpeza, pré-processamento, classificação de sentimentos, geração automática de respostas e envio para um canal do Slack.

- Automatizar a coleta de manifestações enviadas por turistas e moradores.
- Aplicar técnicas de Processamento de Linguagem Natural (NLP).
- Desenvolver um pipeline completo de tratamento de dados textuais.
- Classificar automaticamente o sentimento das manifestações.
- Gerar respostas automáticas utilizando Large Language Models (LLMs).
- Simular uma Ouvidoria Inteligente integrada ao Slack.
- Produzir uma base estruturada para futuras análises e dashboards.

---

# 🛠️ Tecnologias Utilizadas

- Python
- Typeform API
- OpenAI API
- Slack API
- Slack Bot
- spaCy
- Scikit-learn
- Pandas
- Requests
- Joblib
- python-dotenv
- GitHub Actions
- Git
- GitHub
- Visual Studio Code

---

# 📌 Observação

Este projeto simula uma arquitetura moderna para automação de uma Ouvidoria Inteligente utilizando técnicas de Processamento de Linguagem Natural.

O fluxo automatiza a coleta das manifestações enviadas por cidadãos, realiza o tratamento dos textos, identifica automaticamente o sentimento da mensagem, gera uma resposta utilizando Inteligência Artificial e encaminha o resultado para um canal do Slack, simulando um ambiente corporativo de atendimento.

---

# 🏗️ Arquitetura do Projeto

```text
Turista / Morador
        │
        ▼
      Typeform
        │
        ▼
 Typeform API
        │
        ▼
form_ingest.py
        │
        ▼
CSV individuais
        │
        ▼
merge_messages.py
        │
        ▼
unified_inbox.csv
        │
        ▼
preprocessing.py
        │
        ▼
clean_and_annotate.py
        │
        ▼
unified_clean.csv
        │
        ▼
train_sentiment.py
        │
        ▼
sentiment.joblib
        │
        ▼
predict.py
        │
        ▼
final_triage.csv
        │
        ▼
llm_generate_replies.py
        │
        ▼
llm_replies.csv
        │
        ▼
postprocessing.py
        │
        ▼
final_triage_enriched.csv
        │
        ▼
send_to_slack_bot.py
        │
        ▼
Slack
```
![teste](Arquitetura.png)

---

# ⚙️ 1. Desenvolvimento do Ambiente

## 1.1 Estrutura do Projeto

Foi criada toda a estrutura inicial do projeto contendo os diretórios responsáveis pela organização do pipeline.

Estrutura inicial:

```
Projeto_NLP-ouvidoria_guaruja/

├── data/
├── models/
├── reports/
├── src/
├── .github/workflows/
├── .env
├── requirements.txt
├── README.md
└── .gitignore
```

---

## 1.2 Configuração do Ambiente Virtual

Foi criado um ambiente virtual Python para isolamento das dependências do projeto.

Passos realizados:

- Criação do ambiente virtual (venv)
- Ativação do ambiente
- Instalação das bibliotecas
- Configuração do arquivo requirements.txt

---

# 📝 2. Coleta das Manifestações

## 2.1 Desenvolvimento do Formulário

Foi desenvolvido um formulário no Typeform simulando uma Ouvidoria do Turismo.

O formulário permite o envio de manifestações por:

- Turistas
- Moradores

Informações coletadas:

- Nome
- E-mail
- Perfil do usuário
- Assunto
- Mensagem

---

![teste](Typeform_Workspace.png)

---

![teste](Typeform_Workspace_2.png)

---

![teste](Typeform_Workspace_3.png)


---

## 2.2 Integração com a API do Typeform

Foi implementada a integração com a API oficial do Typeform.

Credenciais utilizadas:

- Personal Access Token
- Form ID

As informações são armazenadas no arquivo:

```
.env
```

---

# 📥 3. Ingestão dos Dados

## 3.1 Desenvolvimento do form_ingest.py

Responsável por:

- Consumir a API do Typeform;
- Buscar novas respostas;
- Extrair os dados do formulário;
- Converter as respostas para um formato estruturado;
- Gerar um arquivo CSV para cada manifestação.

Fluxo:

```
Typeform

↓

API

↓

form_ingest.py

↓

CSV
```
---

![teste](1-form_ingest.png)

---

## 3.2 Controle de Cursor

Foi implementado um mecanismo de paginação utilizando:

```
.typeform_cursor
```

Objetivo:

Evitar o processamento duplicado das respostas.

---

# 📂 4. Consolidação das Manifestações

## 4.1 Desenvolvimento do merge_messages.py

Após a ingestão, cada resposta é armazenada em um arquivo CSV.

O script realiza a consolidação desses arquivos em um único dataset.

Resultado:

```
unified_inbox.csv
```
---

![teste](2-merge_messages.png)

---

# 🧹 5. Pré-processamento dos Textos

## 5.1 Desenvolvimento do preprocessing.py

Nesta etapa são aplicadas técnicas clássicas de NLP.

Processamentos realizados:

- Normalização Unicode
- Conversão para letras minúsculas
- Remoção de URLs
- Remoção de e-mails
- Remoção de caracteres especiais
- Tokenização
- Remoção de Stopwords
- Lematização utilizando spaCy

---

![teste](3-preprocessing.png)

---

## 5.2 Desenvolvimento do clean_and_annotate.py

Responsável por:

- Leitura do dataset consolidado;
- Tratamento de valores nulos;
- União entre assunto e mensagem;
- Aplicação do pré-processamento;
- Criação da coluna text_clean.

Resultado:

```
unified_clean.csv
```
---

![teste](4-clean_and_annotate.png)

---

# 🤖 6. Treinamento do Modelo

## 6.1 Desenvolvimento do train_sentiment.py

Foi desenvolvido um pipeline de Machine Learning utilizando o Scikit-learn.

Fluxo:

```
Texto

↓

TF-IDF

↓

Logistic Regression

↓

Modelo Treinado
```
---

![teste](6-train_sentiment.png)

---

## 6.2 Vetorização dos Textos

Foi utilizada a técnica:

**TF-IDF (Term Frequency – Inverse Document Frequency)**

Responsável por transformar os textos em representações numéricas.

---

## 6.3 Algoritmo de Machine Learning

Foi utilizado o algoritmo:

**Logistic Regression**

Responsável por classificar automaticamente as mensagens em:

- Positivo
- Neutro
- Negativo

---

## 6.4 Persistência do Modelo

Após o treinamento, o modelo é salvo automaticamente em:

```
models/sentiment.joblib
```

Permitindo reutilização sem necessidade de novo treinamento.

---

# 📊 7. Classificação Automática

## 7.1 Desenvolvimento do predict.py

Responsável por:

- Carregar o modelo treinado;
- Realizar novas previsões;
- Calcular a probabilidade de cada classe;
- Classificar automaticamente cada manifestação.
---

![teste](5-predict.png)

---
Resultado:

```
final_triage.csv
``
---

# 💬 8. Geração Automática de Respostas com IA

## 8.1 Desenvolvimento do llm_generate_replies.py

Após a classificação do sentimento, o projeto utiliza um Large Language Model (LLM) para gerar automaticamente uma resposta personalizada.

A resposta considera:

- Perfil do usuário;
- Assunto da manifestação;
- Conteúdo da mensagem;
- Sentimento identificado.

---

Resultado:

```
llm_replies.csv
```

---

# 📋 9. Consolidação Final dos Dados

## 9.1 Desenvolvimento do postprocessing.py

Responsável por consolidar todas as etapas do pipeline em um único dataset.

O arquivo final reúne:

- Dados originais
- Texto limpo
- Sentimento previsto
- Probabilidades da classificação
- Resposta gerada pela IA

Resultado:

```
final_triage_enriched.csv
```

---

# 💼 10. Integração com Slack

## 10.1 Desenvolvimento do send_to_slack_bot.py

Foi implementada uma integração com a API do Slack para simular um ambiente corporativo.

Cada manifestação processada é enviada automaticamente para um canal do Slack contendo:

- Perfil do usuário;
- Assunto;
- Sentimento identificado;
- Resposta sugerida pela IA.
---

![teste](Positivo_slack.png)

---
![teste](Positivo_slack_2.png)

---

![teste](Negativo_slack.png)

---

![teste](Negativo_slack_2.png)

---

Fluxo:

```
final_triage_enriched.csv

↓

send_to_slack_bot.py

↓

Slack Bot

↓

Canal da Ouvidoria
```

---

# 🔄 11. Automação do Pipeline

Foi configurado um workflow utilizando **GitHub Actions**.

Arquivo:

```
.github/workflows/daily_pipeline.yml
```

Objetivo:

Automatizar a execução periódica do pipeline, permitindo que novas manifestações sejam processadas sem intervenção manual.

---

# 📁 Estrutura do Projeto

```
Projeto_NLP-ouvidoria_guaruja/

├── .github/
│   └── workflows/
│       └── daily_pipeline.yml
│
├── data/
│   ├── staging/
│   │   └── email/
│   ├── unified_inbox.csv
│   ├── unified_clean.csv
│   ├── final_triage.csv
│   ├── llm_replies.csv
│   └── final_triage_enriched.csv
│
├── models/
│   └── sentiment.joblib
│
├── reports/
│
├── src/
│   ├── form_ingest.py
│   ├── merge_messages.py
│   ├── preprocessing.py
│   ├── clean_and_annotate.py
│   ├── train_sentiment.py
│   ├── predict.py
│   ├── llm_generate_replies.py
│   ├── postprocessing.py
│   └── send_to_slack_bot.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

---

# 🚀 Fluxo Completo do Pipeline

```
Usuário (Turista ou Morador)

↓

Preenche o formulário no Typeform

↓

API do Typeform

↓

Ingestão automática

↓

Consolidação dos arquivos

↓

Pré-processamento NLP

↓

Treinamento do modelo

↓

Classificação dos sentimentos

↓

Geração automática de resposta por IA

↓

Consolidação final dos resultados

↓

Envio automático para o Slack

↓

Equipe da Ouvidoria recebe a manifestação processada
```

---

# 🎯 Competências Demonstradas

- Engenharia de Dados
- Processamento de Linguagem Natural (NLP)
- Machine Learning
- Classificação de Sentimentos
- Engenharia Analítica
- Consumo de APIs REST
- Automação de Pipelines
- Integração com Typeform
- Integração com OpenAI
- Integração com Slack
- Pré-processamento de Texto
- Vetorização TF-IDF
- Regressão Logística
- spaCy
- Pandas
- Scikit-learn
- GitHub Actions
- Git
- GitHub
- Documentação Técnica
