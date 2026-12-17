#!/usr/bin/env python3
"""
Lê data/llm_replies.csv e envia cada linha ao Slack como mensagem estruturada.
Adaptado para Ouvidoria de Guarujá.

Colunas do seu projeto:
  text_clean, sentiment_predito, priority, alert, explain_snippet,
  llm_reply, llm_eval

Uso:
  #--> Só testa, não envia nada de verdade
  python src/send_to_slack_bot.py data/llm_replies.csv --limit 5 --dry
  #--> Envia de verdade para o Slack
  python src/send_to_slack_bot.py data/llm_replies.csv --limit 5
"""

#--> Bibliotecas padrão: sistema, tempo e argumentos do terminal
import os
import time
import argparse
from pathlib import Path

#--> Biblioteca para ler o CSV
import pandas as pd


#--> Biblioteca oficial do Slack para mandar mensagem
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError


#--> Biblioteca para tentar de novo se o Slack falhar (ex: internet caiu)
from tenacity import retry, wait_exponential, stop_after_attempt



#--> Tenta carregar as chaves do arquivo .env (SLACK_BOT_TOKEN, SLACK_CHANNEL_ID)
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass



#--> Pega o token do bot e o canal do Slack lá do .env
SLACK_TOKEN = os.environ.get("SLACK_BOT_TOKEN")
SLACK_CHANNEL = os.environ.get("SLACK_CHANNEL_ID")



#--> Se não tiver token ou canal, para tudo e avisa o usuário
if not SLACK_TOKEN or not SLACK_CHANNEL:
    raise RuntimeError("Defina SLACK_BOT_TOKEN e SLACK_CHANNEL_ID no ambiente ou .env")



#--> Cria o cliente que vai falar com o Slack
client = WebClient(token=SLACK_TOKEN)



#--> Emojis por alerta para facilitar a triagem visual no Slack
#--> Aqui estão os alertas do SEU projeto, não os do professor
_ALERT_EMOJI = {
    "urgencia_ou_risco_legal": ":scales:",      #--> Ex: procon, processo, esgoto, segurança
    "reclamacao_infraestrutura": ":construction:", #--> Ex: buraco, lixo, iluminação
    "insatisfeito": ":anger:",                  #--> Reclamação normal
    "elogio": ":heart:",                        #--> Feedback positivo
}


#--> Emoji por prioridade: alta = vermelho, media = amarelo, baixa = verde
_PRIORITY_EMOJI = {
    "alta": ":red_circle:",
    "media": ":yellow_circle:",
    "baixa": ":large_green_circle:",
}


#--> Emoji por sentimento: negativo, neutro, positivo
_SENT_EMOJI = {
    "negativo": ":red_circle:",
    "neutro": ":yellow_circle:",
    "positivo": ":large_green_circle:",
}


#--> Caminho padrão do CSV que o pipeline gera
DEFAULT_CSV = Path(__file__).parent.parent / "data" / "llm_replies.csv"



#--> Função ajudante: pega um valor da linha do CSV com segurança
#--> Se a coluna não existir ou estiver vazia / nan, devolve "-"
def _get(row, col, default="-"):
    val = row.get(col, default)
    if val is None or str(val).strip() == "" or str(val).lower() == "nan":
        return default
    return val



#--> Função que manda a mensagem pro Slack
#--> @retry = se falhar, tenta de novo até 5 vezes, esperando cada vez mais tempo
@retry(wait=wait_exponential(multiplier=1, min=2, max=60), stop=stop_after_attempt(5))
def _post(channel: str, blocks: list, fallback: str):
    try:
        #--> chat_postMessage é a função do Slack que envia a mensagem
        return client.chat_postMessage(channel=channel, blocks=blocks, text=fallback)
    except SlackApiError as e:
        #--> Se o Slack devolver erro (ex: canal não existe), mostra o erro
        print(f"[SlackApiError] {e.response['error']}  status={getattr(e.response, 'status_code', '?')}")
        raise


#--> Função que monta o visual da mensagem no Slack (os blocos)
def build_blocks(row) -> list:
    #--> No seu projeto não tem id/from/to/subject, então usa o que tem
    email_id = _get(row, "id", _get(row, "message_id", "-"))
    #--> text_clean é o texto limpo da mensagem do cidadão
    body = _get(row, "text_clean", _get(row, "text", ""))
    #--> alert e priority vieram do postprocessing.py
    alert = _get(row, "alert", "")
    priority = _get(row, "priority", "baixa")
    #--> No seu projeto a coluna é sentiment_predito, não sentiment
    sentiment = _get(row, "sentiment_predito", _get(row, "sentiment", "neutro"))
    #--> No seu projeto é llm_reply e llm_eval, não reply_body / reply_explain
    r_body = _get(row, "llm_reply", "(sem resposta)")
    r_explain = _get(row, "llm_eval", "")


    #--> Pega o emoji certo para cada campo, se não achar usa o padrão
    alert_emoji = _ALERT_EMOJI.get(str(alert).lower(), ":email:")
    priority_emoji = _PRIORITY_EMOJI.get(str(priority).lower(), ":white_circle:")
    sent_emoji = _SENT_EMOJI.get(str(sentiment).lower(), ":white_circle:")


    #--> Deixa o nome do alerta bonito: "urgencia_ou_risco_legal" vira "Urgencia ou risco legal"
    alert_label = str(alert).replace("_", " ").capitalize() if alert != "-" else "Sem alerta"


    #--> Linha do cabeçalho: alerta + prioridade + sentimento + id
    header_text = (
        f"{alert_emoji} *{alert_label}*  {priority_emoji} Prioridade: *{str(priority).capitalize()}*  {sent_emoji} *{str(sentiment).capitalize()}*\n"
        f":id: `{email_id}`"
    )


    #--> Corta o texto para não ficar gigante no Slack
    body_preview = str(body)[:800] + ("…" if len(str(body)) > 800 else "")
    reply_preview = str(r_body)[:1200] + ("…" if len(str(r_body)) > 1200 else "")


    #--> Monta os blocos na ordem que vão aparecer no Slack
    blocks = [
        #--> 1. Título grande
        {"type": "header", "text": {"type": "plain_text", "text": f"{alert_emoji} Triagem Ouvidoria Guarujá — Prioridade {str(priority).capitalize()}"}},
        #--> 2. Cabeçalho com alerta, prioridade e sentimento
        {"type": "section", "text": {"type": "mrkdwn", "text": header_text}},
        #--> 3. Linha divisória
        {"type": "divider"},
        #--> 4. Mensagem original do cidadão
        {"type": "section", "text": {"type": "mrkdwn", "text": f"*Mensagem original:*\n{body_preview}"}},
        #--> 5. Outra divisória
        {"type": "divider"},
        #--> 6. Resposta sugerida pela OpenAI
        {"type": "section", "text": {"type": "mrkdwn", "text": f":robot_face: *Resposta sugerida*\n{reply_preview}"}},
    ]


    #--> 7. Se tiver explicação da IA (llm_eval), mostra como "Raciocínio"
    if r_explain != "-":
        blocks.append({
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": f":bulb: *Raciocínio:* {str(r_explain)[:300]}"}]
        })

    return blocks


#--> Função que envia o lote todo, linha por linha
def send_batch(df: pd.DataFrame, channel: str, limit=None, dry=False, delay=0.8) -> int:
    sent = 0
    #--> Passa por cada linha do CSV
    for _, row in df.iterrows():
        #--> Se já mandou o limite (ex: --limit 5), para
        if limit and sent >= limit:
            break

        #--> Monta os blocos dessa linha
        blocks = build_blocks(row)
        #--> Texto simples caso o Slack não mostre os blocos
        fallback = f"[{_get(row,'alert','')}|{_get(row,'priority','')}] {_get(row,'text_clean','')[:80]}"

        #--> Modo --dry: só mostra no terminal, não envia de verdade
        if dry:
            print(f"[dry] {fallback}")
            sent += 1
            continue

        #--> Modo normal: tenta enviar
        try:
            resp = _post(channel, blocks, fallback)
            print(f"sent  id={_get(row,'id')}  ts={resp['ts']}")
            sent += 1
            #--> Espera um pouco para não sobrecarregar o Slack
            time.sleep(delay)
        except Exception as e:
            print(f"failed  id={_get(row,'id')}  err={e}")

    return sent


#--> Função principal: lê os argumentos do terminal e começa o envio
def main():
    #--> Configura os argumentos que o usuário pode passar no terminal
    parser = argparse.ArgumentParser(description="Envia llm_replies.csv ao Slack - Ouvidoria Guarujá")
    #--> Primeiro argumento: qual CSV usar (se não passar, usa o padrão)
    parser.add_argument("csv", nargs="?", default=str(DEFAULT_CSV), help=f"CSV (default: {DEFAULT_CSV})")
    #--> --limit: quantos enviar no máximo
    parser.add_argument("--limit", type=int, default=None, help="Máximo a enviar")
    #--> --dry: só simula, não envia
    parser.add_argument("--dry", action="store_true", help="Simula sem enviar ao Slack")
    #--> --delay: segundos de espera entre uma mensagem e outra
    parser.add_argument("--delay", type=float, default=0.8, help="Segundos entre mensagens")
    args = parser.parse_args()


    #--> Verifica se o CSV existe
    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV não encontrado: {csv_path}")


    #--> Lê o CSV, tudo como texto, e troca vazio por ""
    df = pd.read_csv(csv_path, dtype=str).fillna("")
    print(f"Carregados {len(df)} registros de {csv_path}")


    #--> Chama a função que envia o lote
    n = send_batch(df, SLACK_CHANNEL, limit=args.limit, dry=args.dry, delay=args.delay)
    print(f"Concluído — mensagens enviadas: {n}")


#--> Só roda o main() se o arquivo for executado direto, não se for importado
if __name__ == "__main__":
    main()