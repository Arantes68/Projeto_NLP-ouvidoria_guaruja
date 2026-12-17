# src/predict.py

#--> Biblioteca padrão
import joblib
import pandas as pd
from pathlib import Path

#--> Configurações de diretórios e arquivos para armazenar modelos e resultados.
SENT_MODEL = "models/sentiment.joblib"

#--> Caminhos de entrada e saída
OUT = Path("data/final_triage.csv")

#--> Função para carregar modelos de machine learning
def load_models():
    sentiment = joblib.load(SENT_MODEL)
    return sentiment

#--> Essa função principal para realizar a previsão de sentimentos em um conjunto de dados
def main(in_csv="data/unified_clean.csv", out_csv=OUT):
    #--> Lê o CSV com os textos limpos
    df = pd.read_csv(in_csv)
    #--> Carrega o modelo já treinado
    sentiment = load_models()
    #--> Garante que usa a coluna text_clean, se não tiver usa a coluna text
    df['text_clean'] = df.get('text_clean', df['text'])
    #--> Modelo chuta o sentimento de cada texto
    preds_sent = sentiment.predict(df['text_clean'].tolist())
    #--> Modelo calcula a probabilidade de cada sentimento
    probs_sent = sentiment.predict_proba(df['text_clean'].tolist())
    #--> Copia o sentimento real que você marcou para a coluna label_real
    df['label_real'] = df['label']
    #--> Apaga a coluna label original para não ficar duplicada
    df = df.drop(columns=['label'])
    #--> Cria a coluna com o que o modelo chutou
    df['sentiment_predito'] = preds_sent
    #--> Cria a coluna com as probabilidades, já sem o np.str_ feio
    df['probabilidades'] = [{str(k): round(float(v), 3) for k, v in zip(sentiment.classes_, p)} for p in probs_sent]
    #--> Salva tudo no final_triage.csv
    df.to_csv(out_csv, index=False)
    print("predictions saved to", out_csv)

if __name__ == "__main__":
    main()