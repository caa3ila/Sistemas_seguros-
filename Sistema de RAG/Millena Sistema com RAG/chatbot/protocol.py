import random
import string
from datetime import datetime


def gerar_protocolo() -> str:
    hoje = datetime.now().strftime("%Y%m%d")
    sufixo = "".join(random.choices(string.digits, k=4))
    return f"OUV-{hoje}-{sufixo}"
