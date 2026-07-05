from functools import lru_cache
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM

MODELO_CLASSIFICACAO = "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"   
MODELO_RESUMO = "csebuetnlp/mT5_multilingual_XLSum"                
MODELO_GERACAO = "pierreguillou/gpt2-small-portuguese"              

CATEGORIAS = ["reclamação", "sugestão", "elogio", "denúncia", "dúvida"]


@lru_cache(maxsize=1)
def _get_classificador():
    return pipeline("zero-shot-classification", model=MODELO_CLASSIFICACAO)


@lru_cache(maxsize=1)
def _get_tokenizer_resumo():
    return AutoTokenizer.from_pretrained(MODELO_RESUMO)


@lru_cache(maxsize=1)
def _get_modelo_resumo():
    return AutoModelForSeq2SeqLM.from_pretrained(MODELO_RESUMO)


@lru_cache(maxsize=1)
def _get_gerador():
    return pipeline("text-generation", model=MODELO_GERACAO)


def classificar_manifestacao(texto: str) -> str:
    resultado = _get_classificador()(texto, candidate_labels=CATEGORIAS, hypothesis_template="Este texto é uma {}.")
    return resultado["labels"][0]


def resumir_texto(texto: str, max_length: int = 60, min_length: int = 15) -> str:

    if len(texto.split()) < 20:
        return texto.strip()

    tokenizer = _get_tokenizer_resumo()
    modelo = _get_modelo_resumo()

    entradas = tokenizer(texto, return_tensors="pt", truncation=True, max_length=512)
    saida = modelo.generate(
        **entradas,
        max_length=max_length,
        min_length=min_length,
        num_beams=4,
        no_repeat_ngram_size=3,
    )
    return tokenizer.decode(saida[0], skip_special_tokens=True).strip()


def gerar_resposta(prompt: str, max_new_tokens: int = 40) -> str:

    saida = _get_gerador()(
        prompt,
        max_new_tokens=max_new_tokens,
        num_return_sequences=1,
        do_sample=True,
        top_p=0.9,
        temperature=0.8,
        pad_token_id=50256,
    )
    texto_gerado = saida[0]["generated_text"]
    return texto_gerado[len(prompt):].strip().split("\n")[0]