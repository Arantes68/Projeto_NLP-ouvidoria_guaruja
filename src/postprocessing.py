# src/postprocessing.py

#--> Bibliotecas padrão
import pandas as pd
from pathlib import Path


#--> Caminhos de entrada e saída dos arquivos CSV
IN = Path("data/final_triage.csv")
OUT = Path("data/final_triage_enriched.csv")


#--> Palavras que indicam urgência na Ouvidoria de Guarujá
URGENT_WORDS = ["esgoto", "vazamento", "falta de água", "falta de agua", "segurança", "assalto", "roubo", "procon", "advogado", "processo", "ação judicial"]
MEDIUM_WORDS = ["praia suja", "lixo", "buraco", "iluminação", "iluminacao", "sujeira", "atendimento péssimo", "não resolveu", "nao resolveu"]



#--> Função para determinar prioridade e alertas com base no sentimento e no texto
def determine_priority(row):
    #--> No seu projeto a coluna é sentiment_predito, não sentiment
    sentiment = str(row.get("sentiment_predito") or "neutro").lower()
    #--> No seu projeto a coluna é text_clean, não text
    text = str(row.get("text_clean") or "").lower()

    if any(w in text for w in URGENT_WORDS):
        return "alta", "urgencia_ou_risco_legal"
    if sentiment == "negativo":
        if any(w in text for w in MEDIUM_WORDS):
            return "media", "reclamacao_infraestrutura"
        return "media", "insatisfeito"
    if sentiment == "neutro":
        return "baixa", ""
    #--> positivo
    return "baixa", "elogio"



#--> Função principal para enriquecer o CSV com prioridades, alertas e snippets
def main(in_path=IN, out_path=OUT):
    df = pd.read_csv(in_path)
    priorities = []
    alerts = []
    explain = []
    for _, row in df.iterrows():
        p, alert = determine_priority(row)
        priorities.append(p)
        alerts.append(alert)
        txt = str(row.get("text_clean") or "")
        explain.append(txt[:120])
    df['priority'] = priorities
    df['alert'] = alerts
    df['explain_snippet'] = explain
    df.to_csv(out_path, index=False)
    print("enriched saved to", out_path)


#--> Bloco para execução direta do script
if __name__ == "__main__":
    main()