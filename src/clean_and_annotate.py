# src/clean_and_annotate.py

#--> Bibliotecas padrão
import pandas as pd                          # Fazer manipulação e análise de dados
from pathlib import Path                     # Fazer manipulação de caminhos de arquivos
from preprocessing import batch_preprocess   # Importa a função batch_preprocess do módulo preprocessing.py para realizar o pré-processamento de texto.


#--> Configurações de diretórios e arquivos para armazenar dados de entrada e saída.
IN = Path("data/unified_inbox.csv")
OUT = Path("data/unified_clean.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)


#--> Essa função main() lê um arquivo CSV de entrada, realiza o pré-processamento do texto combinando o assunto e o corpo da mensagem, 
# e salva o resultado em um arquivo CSV de saída.
def main(in_path=IN, out_path=OUT):
    df = pd.read_csv(in_path, dtype=str)
    df['subject'] = df['subject'].fillna("")
    df['text'] = df['text'].fillna("")


    #--> Combina assunto + corpo para enriquecer o contexto NLP
    combined = (df['subject'] + ". " + df['text']).astype(str).tolist()
    df['text_clean'] = batch_preprocess(combined)
    df.to_csv(out_path, index=False)
    print("clean saved to", out_path)

if __name__ == "__main__":
    main()