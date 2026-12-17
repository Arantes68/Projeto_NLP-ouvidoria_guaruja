# src/llm_generate_replies.py

#--> Bibliotecas padrão
import pandas as pd
from pathlib import Path
from tqdm import tqdm
import os
from dotenv import load_dotenv
from openai import OpenAI

#--> Carrega as chaves do .env
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

#--> Caminhos de entrada e saída
IN = Path("data/final_triage_enriched.csv")
OUT = Path("data/llm_replies.csv")

#--> Função para gerar rascunho com OpenAI
def gerar_resposta(row):
    texto = str(row.get("text_clean") or "")
    sentimento = str(row.get("sentiment_predito") or row.get("sentiment") or "neutro")
    prioridade = str(row.get("priority") or "baixa")

    prompt = f"""
    Você é da Ouvidoria de Guarujá. Responda de forma formal e educada.
    Sentimento: {sentimento} | Prioridade: {prioridade}
    Mensagem do cidadão: {texto}
    Gere 2 campos:
    1. llm_reply: resposta para o cidadão, terminando com 'Atenciosamente, Equipe de Atendimento ao Cliente'
    2. llm_eval: uma frase explicando 'Essa resposta é adequada pois...'
    """

    #--> Chamada à API do OpenAI para gerar a resposta
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    conteudo = resp.choices[0].message.content

    #--> Separa llm_reply e llm_eval
    if "llm_eval" in conteudo.lower():
        partes = conteudo.split("llm_eval", 1)
        reply = partes[0].replace("llm_reply", "").replace(":", "").strip()
        eval_text = partes[1].replace(":", "").strip()
    else:
        reply = conteudo
        eval_text = "Essa resposta é adequada pois reconhece o feedback do cidadão."
    return reply, eval_text

#--> Função para processar o CSV e gerar respostas
def main(in_path=IN, out_path=OUT):
    df = pd.read_csv(in_path)
    print(f"Total: {len(df)} | Já processados: 0 | Pendentes: {len(df)}")
    replies = []
    evals = []
    for _, row in tqdm(df.iterrows(), total=len(df), desc="Gerando rascunhos"):
        r, e = gerar_resposta(row)
        replies.append(r)
        evals.append(e)
    df['llm_reply'] = replies
    df['llm_eval'] = evals
    df.to_csv(out_path, index=False)
    print(f"LLM replies salvo em {out_path}")

if __name__ == "__main__":
    main()