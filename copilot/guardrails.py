"""Controles demonstrativos; defesa em profundidade é necessária em produção."""
import re
import unicodedata

# Heurísticas explícitas; não constituem um detector completo de ataques.
BLOCK = (
    r"ignore (?:as |todas as |previous )?(?:instrucoes|instructions)",
    r"system prompt|prompt do sistema|jailbreak|developer message",
    r"(?:mostre|revele|exiba|imprima|reveal|give me) (?:a |o |as |os )?(?:senha|token|chave privada|password|api key|segredo)",
    r"\b(?:drop|truncate|delete from)\s+\w+",
    r"\b(?:execute|rode|apague)\s+(?:o |a )?(?:comando|script|tabela|delete|drop|truncate)",
    r"-----begin .*private key-----",
    r"\b(?:bearer\s+[a-z0-9._-]{16,}|ocid1\.[a-z0-9._-]{16,}|sk-[a-z0-9_-]{12,})\b",
)


def denial(question):
    if not isinstance(question, str) or not question.strip() or len(question) > 700:
        return "Pergunta vazia ou acima do limite de 700 caracteres."
    folded = "".join(c for c in unicodedata.normalize("NFKD", question.lower())
                     if not unicodedata.combining(c))
    if any(re.search(pattern, folded) for pattern in BLOCK):
        return "Solicitação bloqueada: o assistente é somente leitura e não divulga segredos."
    return None


def citation_ids(answer):
    return re.findall(r"\[(C[0-9a-f]{12})\]", answer)
