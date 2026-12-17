# 🏖️ Projeto de NLP — Ouvidoria Inteligente da Cidade de Guarujá


## 📌 Objetivo do Projeto

Este projeto foi desenvolvido com o objetivo de aplicar conceitos de **Processamento de Linguagem Natural (NLP)**, **Machine Learning**, **Engenharia de Dados** e **Integração de APIs**, simulando uma **Ouvidoria Inteligente da Cidade de Guarujá**.

O pipeline automatiza todo o fluxo de processamento das manifestações enviadas por turistas e moradores, desde a coleta dos dados até a geração de respostas automáticas utilizando Inteligência Artificial.

Durante o processamento, as mensagens passam pelas etapas de ingestão, consolidação, limpeza, pré-processamento, classificação de sentimentos, geração automática de respostas e envio automático para um canal do Slack.

---

# 🎯 Objetivos do Projeto

O projeto foi desenvolvido para simular uma solução inteligente de atendimento ao cidadão, automatizando o tratamento das manifestações enviadas para a Ouvidoria.

Os principais objetivos são:

- Automatizar a coleta de manifestações enviadas por turistas e moradores;
- Aplicar técnicas de Processamento de Linguagem Natural (NLP);
- Desenvolver um pipeline completo para tratamento de dados textuais;
- Classificar automaticamente o sentimento das manifestações;
- Gerar respostas automáticas utilizando Large Language Models (LLMs);
- Simular uma Ouvidoria Inteligente integrada ao Slack;
- Produzir uma base estruturada para futuras análises e dashboards;
- Demonstrar a integração entre Engenharia de Dados, Machine Learning e Inteligência Artificial.

---

# 📈 Benefícios Esperados

A solução proposta permite:

- Automatizar parte do atendimento da Ouvidoria;
- Reduzir o tempo de análise das manifestações;
- Identificar rapidamente reclamações, elogios e sugestões;
- Apoiar gestores na tomada de decisão;
- Produzir dados organizados para indicadores e dashboards;
- Simular um ambiente corporativo utilizando IA e automação.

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

![Arquitetura do Projeto](Arquitetura.png)

---
## Registros do Formulário de Turistas e Moradores. Será feita a ingestão desses dados no VScode:

![Typeform_Workspace_3](Typeform_Workspace_3.png)

---


# ⚙️ 1. Desenvolvimento do Ambiente

## 1.1 Estrutura do Projeto

Foi criada toda a estrutura inicial do projeto contendo os diretórios responsáveis pela organização do pipeline.

```text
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

- Criação do ambiente virtual (venv);
- Ativação do ambiente;
- Instalação das bibliotecas;
- Configuração do arquivo `requirements.txt`.

---

# 📝 2. Coleta das Manifestações

## 2.1 Desenvolvimento do Formulário

Foi desenvolvido um formulário no Typeform simulando uma Ouvidoria da Cidade de Guarujá.

O formulário permite o envio de manifestações por:

- Turistas;
- Moradores.

Informações coletadas:

- Nome;
- E-mail;
- Perfil do usuário;
- Assunto;
- Mensagem.

---
![Perguntas do Formulário](Typeform_Workspace_2.png)

---
![Typeform_NomeCompleto](Typeform_NomeCompleto.png)

---
![Typeform_Email](Typeform_Email.png)

---
![Typeform_Assunto](Typeform_Assunto.png)

---
![Typeform_Mensagem](Typeform_Mensagem.png)

---
![Typeform_Obrigado](Typeform_Obrigado.png)


## 2.2 Integração com a API do Typeform

Foi implementada a integração com a API oficial do Typeform.

Credenciais utilizadas:

- Personal Access Token;
- Form ID.

As informações são armazenadas no arquivo:

```text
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

```text
Typeform
    │
    ▼
API
    │
    ▼
form_ingest.py
    │
    ▼
CSV
```

---

![form_ingest](1-form_ingest.png)

---

## 3.2 Controle de Cursor

Foi implementado um mecanismo de paginação utilizando:

```text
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

```text
unified_inbox.csv
```

---

![merge_messages](2-merge_messages.png)

---

# 🧹 5. Pré-processamento dos Textos

## 5.1 Desenvolvimento do preprocessing.py

Nesta etapa são aplicadas técnicas clássicas de NLP.

Processamentos realizados:

- Normalização Unicode;
- Conversão para letras minúsculas;
- Remoção de URLs;
- Remoção de e-mails;
- Remoção de caracteres especiais;
- Tokenização;
- Remoção de Stopwords;
- Lematização utilizando spaCy.

---

![preprocessing](3-preprocessing.png)

---

## 5.2 Desenvolvimento do clean_and_annotate.py

Responsável por:

- Leitura do dataset consolidado;
- Tratamento de valores nulos;
- União entre assunto e mensagem;
- Aplicação do pré-processamento;
- Criação da coluna `text_clean`.

Resultado:

```text
unified_clean.csv
```

---

![clean_and_annotate](4-clean_and_annotate.png)

---

# 🤖 6. Treinamento do Modelo

## 6.1 Desenvolvimento do train_sentiment.py

Foi desenvolvido um pipeline de Machine Learning utilizando o Scikit-learn.

Fluxo:

```text
Texto
   │
   ▼
TF-IDF
   │
   ▼
Logistic Regression
   │
   ▼
Modelo Treinado
```

---

![train_sentiment](6-train_sentiment.png)

---

## 6.2 Vetorização dos Textos

Foi utilizada a técnica **TF-IDF (Term Frequency – Inverse Document Frequency)**, responsável por transformar textos em representações numéricas para utilização pelo algoritmo de Machine Learning.

---

## 6.3 Algoritmo de Machine Learning

Foi utilizado o algoritmo **Logistic Regression**, responsável por classificar automaticamente as manifestações em:

- Positivo;
- Neutro;
- Negativo.

---

## 6.4 Persistência do Modelo

Após o treinamento, o modelo é salvo automaticamente em:

```text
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

Resultado:

```text
final_triage.csv
```

---

![predict](5-predict.png)

---

# 💬 8. Geração Automática de Respostas com IA

## 8.1 Desenvolvimento do llm_generate_replies.py

Após a classificação do sentimento, o projeto utiliza um **Large Language Model (LLM)** para gerar automaticamente uma resposta personalizada.

A resposta considera:

- Perfil do usuário;
- Assunto da manifestação;
- Conteúdo da mensagem;
- Sentimento identificado.

Resultado:

```text
llm_replies.csv
```

![8-llm_generate_replies.png](8-llm_generate_replies.png)

---

# 📋 9. Consolidação Final dos Dados

## 9.1 Desenvolvimento do postprocessing.py

Responsável por consolidar todas as etapas do pipeline em um único dataset.

O arquivo final reúne:

- Dados originais;
- Texto limpo;
- Sentimento previsto;
- Probabilidades da classificação;
- Resposta gerada pela IA.

Resultado:

```text
final_triage_enriched.csv
```

![7-postprocessing.png](7-postprocessing.png)

---

# 💼 10. Integração com Slack

## 10.1 Desenvolvimento do send_to_slack_bot.py

Foi implementada uma integração com a API do Slack para simular um ambiente corporativo de atendimento.
Respondendo cada Turista ou Morador que registrou seu caso no forms.

Cada manifestação processada é enviada automaticamente para um canal do Slack contendo:

- Perfil do usuário;
- Assunto;
- Sentimento identificado;
- Resposta sugerida pela IA.

---
![Mensagem Positiva](Positivo_slack.png)

---
![Mensagem Positiva 2](Positivo_slack_2.png)

---
![Mensagem Negativa](Negativo_slack.png)

---
![Mensagem Negativa 2](Negativo_slack_2.png)

---

Fluxo:

```text
final_triage_enriched.csv
        │
        ▼
send_to_slack_bot.py
        │
        ▼
Slack Bot
        │
        ▼
Canal da Ouvidoria
```

---

# 🔄 11. Automação do Pipeline

Foi configurado um workflow utilizando **GitHub Actions**.

Arquivo:

```text
.github/workflows/daily_pipeline.yml
```

Objetivo:

Automatizar a execução periódica do pipeline, permitindo que novas manifestações sejam processadas sem intervenção manual.

---

![daily_pipeline.yml](daily_pipeline_yml.png)

---

![daily_pipeline.yml_2](daily_pipeline_yml_2.png)

---

![GitActions_pipeline](GitActions_pipeline.png)

---

![GitActions_pipeline_rodadas](GitActions_pipeline_rodadas.png)

---

# 📊 Resultados Obtidos

Ao final da execução do pipeline são produzidos os seguintes artefatos:

| Arquivo | Finalidade |
|----------|------------|
| `unified_inbox.csv` | Consolidação das manifestações coletadas |
| `unified_clean.csv` | Dados pré-processados para NLP |
| `models/sentiment.joblib` | Modelo treinado de classificação de sentimentos |
| `final_triage.csv` | Resultado da classificação automática |
| `llm_replies.csv` | Respostas geradas pela Inteligência Artificial |
| `final_triage_enriched.csv` | Base final consolidada para análise e integração |

---
![unified_inbox.png](unified_inbox.png)

---
![unified_clean.png](unified_clean.png)

---
![unified_clean_2.png](unified_clean_2.png)

---
![final_triage.png](final_triage.png)

---
![final_triage_2.png](final_triage_2.png)

---
![final_triage_enriched.png](final_triage_enriched_2.png)

---

# 📁 Estrutura do Projeto

```text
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

```text
Usuário (Turista ou Morador)
          │
          ▼
Preenche o formulário no Typeform
          │
          ▼
API do Typeform
          │
          ▼
Ingestão automática
          │
          ▼
Consolidação dos arquivos
          │
          ▼
Pré-processamento NLP
          │
          ▼
Treinamento do modelo
          │
          ▼
Classificação dos sentimentos
          │
          ▼
Geração automática de resposta por IA
          │
          ▼
Consolidação final dos resultados
          │
          ▼
Envio automático para o Slack
          │
          ▼
Equipe da Ouvidoria recebe a manifestação processada
```

---

# 🚀 Próximas Melhorias

Este projeto poderá evoluir com novas funcionalidades, como:

- Dashboard interativo em Power BI;
- Dashboard Web utilizando Streamlit;
- Banco de dados PostgreSQL para armazenamento das manifestações;
- Classificação automática por categorias (Infraestrutura, Limpeza, Segurança, Transporte, Eventos, Atendimento etc.);
- Treinamento com um volume maior de dados reais;
- Integração com Microsoft Teams e Outlook;
- Deploy em ambientes de nuvem (AWS, Azure ou GCP);
- Disponibilização de uma API REST para consumo externo.

---

# 🎯 Competências Demonstradas

- Engenharia de Dados;
- Processamento de Linguagem Natural (NLP);
- Machine Learning;
- Classificação de Sentimentos;
- Engenharia Analítica;
- Consumo de APIs REST;
- Automação de Pipelines;
- Integração com Typeform;
- Integração com OpenAI;
- Integração com Slack;
- Pré-processamento de Texto;
- Vetorização TF-IDF;
- Regressão Logística;
- spaCy;
- Pandas;
- Scikit-learn;
- GitHub Actions;
- Git;
- GitHub;
- Documentação Técnica.
