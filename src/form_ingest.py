# src/form_ingest.py
"""
DOCUMENTAÇÃO:

Ingestão de respostas do Typeform para o pipeline NLP.
Substitui email_ingest_imap.py — grava no mesmo staging com o mesmo schema.

Variáveis de ambiente necessárias (.env):
    TYPEFORM_TOKEN   = Personal Access Token do Typeform
    TYPEFORM_FORM_ID = ID do formulário (aparece na URL do form)

Refs dos campos no Typeform (ajuste no .env conforme o que você configurou):
    FIELD_NOME      = ref do campo Nome      (default: "nome")
    FIELD_EMAIL     = ref do campo Email     (default: "email")
    FIELD_VOCE_E    = ref do campo Você é    (default: "voce_e")
    FIELD_ASSUNTO   = ref do campo Assunto   (default: "assunto")
    FIELD_MENSAGEM  = ref do campo Mensagem  (default: "mensagem")

Execução:
    python src/form_ingest.py
    python src/form_ingest.py --max 200
    python src/form_ingest.py --reset-cursor   # reingere tudo desde o início
"""

#--> Bibliotecas necessárias para a ingestão de respostas do Typeform e manipulação de dados.
import os                                #Interagir com o sistema operacional, como acessar variáveis de ambiente e manipular arquivos.
import uuid                              #Gerar identificadores únicos universais (UUIDs), que podem ser usados como IDs únicos para respostas ou registros.
import argparse                          #Criar interfaces de linha de comando (CLI), permitindo que o usuário forneça argumentos ao executar o script.
import requests                          #Fazer requisições HTTP, como buscar respostas do Typeform via API.
import pandas as pd                      #Para manipulação e análise de dados, especialmente para criar e salvar DataFrames em arquivos CSV.
from pathlib import Path                 #Para manipulação de caminhos de arquivos e diretórios de forma independente do sistema operacional.
from datetime import datetime, timezone  #Para trabalhar com datas e horários, incluindo fusos horários, útil para registrar quando as respostas foram submetidas.
from dotenv import load_dotenv           #Para carregar variáveis de ambiente de um arquivo .env, permitindo que o script acesse tokens e IDs de forma segura.


load_dotenv()    #Carrega variáveis de ambiente do arquivo .env para que possam ser acessadas pelo script.


#--> Configurações de diretórios e arquivos para armazenar respostas do Typeform.
STAGING     = Path("data/staging/email")
CURSOR_FILE = Path("data/staging/.typeform_cursor")   # guarda o token da última resposta processada
STAGING.mkdir(parents=True, exist_ok=True)


#--> Variáveis de ambiente para autenticação e identificação do formulário no Typeform.
TOKEN   = os.getenv("TYPEFORM_TOKEN")
FORM_ID = os.getenv("TYPEFORM_FORM_ID")


#--> Refs dos campos — devem bater com o que está configurado no painel do Typeform
FIELD_NOME     = os.getenv("FIELD_NOME",     "nome")
FIELD_EMAIL    = os.getenv("FIELD_EMAIL",    "email")
FIELD_VOCE_E   = os.getenv("FIELD_VOCE_E",   "voce_e")
FIELD_ASSUNTO  = os.getenv("FIELD_ASSUNTO",  "assunto")
FIELD_MENSAGEM = os.getenv("FIELD_MENSAGEM", "mensagem")



#--> Url base da API do Typeform, usada para construir endpoints de requisição.
BASE_URL = "https://api.typeform.com"



#--> Essa função percorre uma lista de respostas do Typeform e extrai o valor de uma resposta específica com base no "ref" do campo fornecido. 
# Ela verifica o tipo de resposta (texto, escolha, email, número, etc.) e retorna o valor correspondente.
def get_answer(answers: list, field_ref: str) -> str:
    """Extrai o valor de uma resposta pelo ref do campo."""
    for ans in answers:
        if ans.get("field", {}).get("ref") != field_ref:
            continue
        ans_type = ans.get("type", "")
        if ans_type == "text":
            return ans.get("text", "")
        elif ans_type == "choice":
            return ans.get("choice", {}).get("label", "")
        elif ans_type == "choices":
            labels = ans.get("choices", {}).get("labels", [])
            return ", ".join(labels)
        elif ans_type == "email":
            return ans.get("email", "")
        elif ans_type == "number":
            return str(ans.get("number", ""))
        else:
            return str(ans.get(ans_type, ""))
    return ""



#--> Essa função lê o arquivo de cursor (se existir) para obter o ID da última resposta processada. 
# Se o arquivo não existir ou estiver vazio, retorna None.
def load_cursor() -> str | None:
    """Carrega o response_id da última resposta processada (cursor de paginação)."""
    if CURSOR_FILE.exists():
        val = CURSOR_FILE.read_text().strip()
        return val or None
    return None



#--> Essa função salva o ID da última resposta processada em um arquivo de cursor.
def save_cursor(response_id: str):
    CURSOR_FILE.parent.mkdir(parents=True, exist_ok=True)
    CURSOR_FILE.write_text(response_id)




#--> Essa função faz uma requisição à API do Typeform para buscar respostas de um formulário específico.  
def fetch_responses(after_token: str = None, page_size: int = 100) -> dict:
    """
    Busca respostas do Typeform.
    after_token: response_id da última resposta já processada (cursor).
                 Typeform retorna apenas respostas DEPOIS desse token.
    """
    if not TOKEN:
        raise RuntimeError("Defina TYPEFORM_TOKEN no .env")
    if not FORM_ID:
        raise RuntimeError("Defina TYPEFORM_FORM_ID no .env")

    params = {
        "page_size": min(page_size, 1000),
        "sort": "submitted_at,asc",
    }
    if after_token:
        params["after"] = after_token

    resp = requests.get(
        f"{BASE_URL}/forms/{FORM_ID}/responses",
        headers={"Authorization": f"Bearer {TOKEN}"},
        params=params,
        timeout=30,
    )
    if resp.status_code == 401:
        raise RuntimeError(
            "TYPEFORM_TOKEN inválido ou expirado (401). "
            "Gere um novo token em https://admin.typeform.com/account#/section/tokens "
            "e atualize o secret TYPEFORM_TOKEN no repositório."
        )
    resp.raise_for_status()
    return resp.json()



#--> Essa função principal realiza a ingestão das respostas do Typeform. 
# Ela verifica se deve reiniciar o cursor, busca as respostas, processa cada uma delas e salva em arquivos CSV no diretório de staging. 
# Além disso, atualiza o cursor para a última resposta processada.
def ingest(max_responses: int = 100, reset_cursor: bool = False):
    after = None if reset_cursor else load_cursor()

    if reset_cursor:
        print("Cursor resetado — reingerindo todas as respostas.")
    elif after:
        print(f"Buscando respostas após o token: {after}")
    else:
        print("Primeira execução — buscando todas as respostas disponíveis.")


    #--> Busca respostas do Typeform usando a função fetch_responses, passando o token de cursor e o tamanho máximo de respostas.
    data  = fetch_responses(after_token=after, page_size=max_responses)
    items = data.get("items", [])
    total = data.get("total_items", len(items))

    if not items:
        print("Nenhuma resposta nova encontrada.")
        return

    print(f"{len(items)} resposta(s) encontrada(s) (total no form: {total})")



    #--> Processa cada resposta, extrai os campos relevantes e salva em arquivos CSV.
    ingested       = 0
    last_token     = None



    #--> Loop para processar cada resposta do Typeform.
    for item in items:
        try:
            response_id  = item.get("response_id", str(uuid.uuid4()))
            submitted_at = item.get("submitted_at", datetime.now(timezone.utc).isoformat())
            answers      = item.get("answers", [])

            nome     = get_answer(answers, FIELD_NOME)
            email    = get_answer(answers, FIELD_EMAIL)
            voce_e   = get_answer(answers, FIELD_VOCE_E)
            assunto  = get_answer(answers, FIELD_ASSUNTO)
            mensagem = get_answer(answers, FIELD_MENSAGEM)


            #--> Texto principal para o NLP — junta quem é + assunto + mensagem
            text = f"[{voce_e}] {assunto}: {mensagem}".strip() if mensagem else assunto



            #--> Cria um dicionário representando a resposta, com campos padronizados para o pipeline NLP.
            row = {
                "id":          f"form-{response_id}",                   # id único para cada resposta
                "channel":     "formulario",                            # canal de origem das respostas
                "from":        f"{nome} <{email}>" if email else nome,  # remetente do formulário
                "to":          "",                                      # campo vazio, pois não há destinatário específico
                "subject":     assunto,                                 # assunto do form vira subject
                "voce_e":      voce_e,                                  # campo extra para análise de perfil
                "text":        text,                                    # texto principal para NLP
                "received_at": submitted_at,                            # timestamp da submissão do form
                "message_id":  email,                                   # email fica em message_id
            }

 
            #--> Salva cada resposta em um arquivo CSV separado no diretório de staging, usando o response_id como parte do nome do arquivo.
            fname = STAGING / f"form-{response_id}.csv"
            pd.DataFrame([row]).to_csv(fname, index=False, encoding="utf-8")
            ingested  += 1
            last_token = response_id

        except Exception as e:
            print(f"  Erro na resposta {item.get('response_id', '?')}: {e}")
            continue


    #--> Atualiza o cursor com o ID da última resposta processada, se houver.
    if last_token:
        save_cursor(last_token)

    print(f"Ingestão concluída: {ingested} resposta(s) salvas em {STAGING}") 



#--> Ponto de entrada do script. Permite que o usuário especifique o número máximo de respostas a serem ingeridas e se deseja reiniciar o cursor.
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingere respostas do Typeform para o pipeline NLP.")
    parser.add_argument("--max",          type=int,            default=100,  help="máximo de respostas por execução (default: 100)")
    parser.add_argument("--reset-cursor", action="store_true",               help="ignora o cursor e reingere tudo desde o início")
    args = parser.parse_args()

    ingest(max_responses=args.max, reset_cursor=args.reset_cursor)
