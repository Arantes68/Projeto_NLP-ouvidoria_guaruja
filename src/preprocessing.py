# src/preprocessing.py

#--> Bibliotecas padrão
import re               # Biblioteca para expressões regulares, usada para identificar padrões de texto, como URLs e endereços de email.
import unicodedata      # Biblioteca para manipulação de caracteres Unicode, usada para normalizar o texto.
from typing import List # Biblioteca para manipulação de listas e tipagem de dados.
import spacy            # Biblioteca de processamento de linguagem natural (NLP) para análise de texto, incluindo tokenização, lematização e remoção de stopwords.



#--> Carrega o modelo de linguagem em português do spaCy, desativando o parser e o NER para melhorar a performance.
nlp = spacy.load("pt_core_news_sm", disable=["parser","ner"])



#--> Expressões regulares para identificar URLs e endereços de email no texto.
URL_OR_EMAIL = re.compile(r"(https?://\S+|\S+@\S+\.\S+)")



#--> Essa Função normalie_unicode() normaliza o texto para a forma NFKC, que é uma forma de normalização de caracteres Unicode.
def normalize_unicode(text: str) -> str:
    return unicodedata.normalize("NFKC", text)



#--> Nesta parte, a função remove_noise() remove URLs, endereços de email, tags HTML, caracteres especiais e espaços extras do texto. 
# A Função clean_text() aplica a normalização Unicode, converte o texto para minúsculas e remove ruído.
def remove_noise(text: str) -> str:
    text = URL_OR_EMAIL.sub(" ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[_\-]{2,}", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()



#--> A Função preprocess_text() realiza o pré-processamento do texto, incluindo limpeza, tokenização, remoção de stopwords e lematização.
def clean_text(text: str) -> str:
    if not isinstance(text, str):
        text = str(text or "")
        text = normalize_unicode(text)
        text = text.lower()
        text = remove_noise(text)
    return text



#--> A Função preprocess_text() realiza o pré-processamento do texto, incluindo limpeza, tokenização, remoção de stopwords e lematização. 
#O batch_preprocess() aplica o preprocessamento a uma lista de textos.
def preprocess_text(text: str, remove_stopwords: bool = True, lemmatize: bool = True) -> str:
    text = clean_text(text)
    doc = nlp(text)
    tokens = []
    for tok in doc:
        if tok.is_punct or tok.is_space:
            continue
        if remove_stopwords and tok.is_stop:
            continue
        if lemmatize:
            lemma = tok.lemma_.strip()
            if lemma:
                tokens.append(lemma)
        else:
            tokens.append(tok.text)
    return " ".join(tokens)




#--> Função batch_preprocess() aplica o preprocessamento a uma lista de textos, retornando uma lista de textos pré-processados.
def batch_preprocess(texts: List[str], **kwargs) -> List[str]:
    return [preprocess_text(t, **kwargs) for t in texts]



#--> Nesta parte, o bloco if __name__ == "__main__": permite que o módulo seja executado como um script independente para testar a função preprocess_text() com um exemplo de texto.
if __name__ == "__main__":
    print(preprocess_text("Olá, favor enviar o contrato para fulano@example.com. Prazo 10/03/2026"))