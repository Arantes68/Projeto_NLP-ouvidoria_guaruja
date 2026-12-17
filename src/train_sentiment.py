# src/train_sentiment.py

# --- Bibliotecas padrão ---
import argparse                                                    #Criar interfaces de linha de comando para scripts Python, permitindo a passagem de argumentos e opções.
import os                                                          #Gerenciar operações do sistema operacional, como manipulação de arquivos e diretórios.
import joblib                                                      #Salvar e carregar objetos Python, como modelos de machine learning, de forma eficiente.
import pandas as pd                                                #Manipular e analisar dados em estruturas de dados como DataFrames.
from sklearn.model_selection import train_test_split               #Dividir conjuntos de dados em subconjuntos de treinamento e teste para avaliação de modelos de machine learning.
from sklearn.pipeline import Pipeline                              #Criar pipelines de processamento de dados e modelos de machine learning, permitindo encadear várias etapas em um fluxo de trabalho.
from sklearn.feature_extraction.text import TfidfVectorizer        #Extrair recursos de texto usando a técnica TF-IDF (Term Frequency-Inverse Document Frequency), que representa a importância de palavras em documentos.
from sklearn.linear_model import LogisticRegression                #Treinar modelos de regressão logística para classificação de dados, incluindo tarefas de classificação binária e multiclasse.
from sklearn.metrics import classification_report, accuracy_score  #Avaliar o desempenho de modelos de machine learning, fornecendo métricas como precisão, recall, F1-score e acurácia.


#São definidas listas de palavras-chave negativas e positivas para inferir o sentimento de um texto com base em seu conteúdo. 
# A função _infer_label() verifica se alguma das palavras-chave está presente no assunto do texto e retorna o rótulo correspondente: 'negativo', 'positivo' ou 'neutro'.
_NEGATIVE_KEYWORDS = ['reclamação', 'defeito', 'incorreto', 'problema', 'cancelamento', 'promoção não aplicada', 'ruim', 'insatisfeito', 'devolução', 'atraso', 'cobrança indevida', 'erro', 'demora', 'atendimento ruim', 'demora', 'prejudicar', 'infelizmente', 'complicado']
_POSITIVE_KEYWORDS = ['parabenizo', 'positiva', 'agradável', 'gostei', 'elogio', 'satisfação', 'correto', 'resolvido', 'promoção aplicada', 'bom', 'satisfeito', 'muito bom', 'ótimo', 'excelente', 'atendimento rápido', 'legal', 'resolvido rapidamente']



#São definidas funções para carregar dados de um arquivo CSV, inferir rótulos de sentimento com base em palavras-chave, treinar um modelo de classificação de sentimentos usando regressão logística e salvar o modelo treinado em um arquivo.
def _infer_label(subject: str) -> str:
    s = str(subject).lower()
    if any(k in s for k in _NEGATIVE_KEYWORDS):
        return 'negativo'
    if any(k in s for k in _POSITIVE_KEYWORDS):
        return 'positivo'
    return 'neutro'

#Essa função carrega um arquivo CSV contendo dados de texto e rótulos de sentimento. 
#Se a coluna 'label' não estiver presente, ela verifica se existe uma coluna 'sentiment' e a renomeia para 'label'.
def load_data(path: str):
    df = pd.read_csv(path)
    if 'label' not in df.columns and 'sentiment' in df.columns:
        df = df.rename(columns={'sentiment': 'label'})
    if 'label' not in df.columns:
        print("[INFO] Coluna 'label' não encontrada. Inferindo a partir de text_clean...")
        df['label'] = df['text_clean'].apply(_infer_label)
        df.to_csv(path, index=False)
        print(f"[INFO] CSV atualizado com coluna 'label' salvo em {path}")
        print(df['label'].value_counts().to_string())
    return df


#Essa função principal do script realiza o treinamento de um modelo de classificação de sentimentos. Ela carrega os dados, divide-os em conjuntos de treinamento e teste,
#cria um pipeline que inclui a vetorização TF-IDF e a regressão logística, treina o modelo, avalia seu desempenho e salva o modelo treinado em um arquivo especificado.
def main(data_path, out_model):
    df = load_data(data_path)
    df['text_clean'] = df.get('text_clean', df['text'])
    X = df['text_clean'].astype(str).tolist()
    y = df['label'].astype(str).tolist()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4, stratify=y, random_state=42)


#Rodar o pipeline de pré-processamento e treinamento do modelo de classificação de sentimentos. 
#O pipeline consiste em duas etapas: a vetorização TF-IDF dos textos e a aplicação da regressão logística para classificação. 
#Após o treinamento, o modelo é avaliado usando métricas de acurácia e relatório de classificação, e finalmente salvo em um arquivo especificado.
    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1,2), max_df=0.9, min_df=2)),
        ("clf", LogisticRegression(max_iter=1000, class_weight='balanced'))
    ])
    pipe.fit(X_train, y_train)
    preds = pipe.predict(X_test)
    print("Accuracy:", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds, digits=4))
    os.makedirs(os.path.dirname(out_model), exist_ok=True)
    joblib.dump(pipe, out_model)
    print(f"Modelo salvo em {out_model}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, help="CSV com colunas text,label")
    parser.add_argument("--out", default="models/sentiment.joblib", help="path para salvar modelo")
    args = parser.parse_args()
    main(args.data, args.out)