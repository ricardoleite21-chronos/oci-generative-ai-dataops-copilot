"""Chunking determinístico e busca vetorial esparsa TF-IDF, sem pacotes externos."""
import hashlib
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

STOP = set("a o e os as um uma de da do das dos em no na nos nas com por para ao aos se que qual quais como quando onde meu minha sua seu deve devo sobre ele ela ser esta esse essa isso ao pelo pela eu voce preciso podemos pode significa fazer procedimento ajuda".split())
ALIASES = {"atrasado": "atraso", "atrasados": "atraso", "atrasada": "atraso",
           "dependencia": "dependencias", "predecessores": "predecessor",
           "credenciais": "credencial", "expirada": "expirado",
           "rejeitado": "rejeitados", "rejeicao": "rejeicoes",
           "reprocessar": "reprocessamento", "reiniciar": "reprocessamento",
           "recuperar": "reprocessamento", "recuperacao": "reprocessamento",
           "rodando": "execucao",
           "executores": "executor", "incidentes": "incidente",
           "acessos": "acesso", "autorizacao": "autorizado",
           "concorrente": "concorrencia", "concorrentes": "concorrencia"}


def tokens(value):
    value = unicodedata.normalize("NFKD", value.lower())
    value = "".join(c for c in value if not unicodedata.combining(c))
    return [ALIASES.get(x, x) for x in re.findall(r"[a-z0-9]+", value)
            if x not in STOP and len(x) > 1]


@dataclass(frozen=True)
class Chunk:
    id: str
    source: str
    title: str
    text: str
    part: int


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


def load_chunks(root, max_words=180, overlap=25):
    if max_words <= overlap or overlap < 0:
        raise ValueError("Chunking inválido")
    results = []
    root = Path(root)
    for path in sorted(root.glob("*.md")):
        if path.is_symlink() or path.stat().st_size > 100_000:
            raise ValueError("Material não autorizado ou grande demais")
        lines = path.read_text(encoding="utf-8").strip().splitlines()
        if not lines:
            continue
        title = lines[0].lstrip("# ").strip()
        paragraphs = re.split(r"\n\s*\n", "\n".join(lines[1:]).strip())
        part = 0
        for paragraph in paragraphs:
            words = paragraph.split()
            for start in range(0, len(words), max_words - overlap):
                # range only yields positions inside nonempty words; max_words > overlap >= 0.
                section = " ".join(words[start:start + max_words])
                part += 1
                identity = hashlib.sha256(
                    f"{path.name}|{part}|{title}|{section}".encode()
                ).hexdigest()[:12]
                results.append(Chunk(f"C{identity}", path.name, title, section, part))
                if start + max_words >= len(words):
                    break
    if not results or len({item.id for item in results}) != len(results):
        raise ValueError("Corpus vazio ou IDs duplicados")
    return results


def corpus_digest(chunks):
    return hashlib.sha256("|".join(c.id for c in chunks).encode()).hexdigest()


class TfidfIndex:
    """Busca lexical vetorial: não é um modelo de embeddings neural."""
    def __init__(self, chunks):
        self.chunks = list(chunks)
        self.digest = corpus_digest(self.chunks)
        terms = [tokens(c.title) * 2 + tokens(c.text) for c in self.chunks]
        df = Counter(term for row in terms for term in set(row))
        count = len(terms)
        self.idf = {term: math.log((count + 1) / (freq + 1)) + 1
                    for term, freq in df.items()}
        self.vectors = [self.vector(row) for row in terms]

    def vector(self, terms):
        weights = {term: (1 + math.log(freq)) * self.idf[term]
                   for term, freq in Counter(terms).items() if term in self.idf}
        norm = math.sqrt(sum(weight**2 for weight in weights.values()))
        return {term: weight / norm for term, weight in weights.items()} if norm else {}

    def search(self, question, top_k=3):
        if not 1 <= top_k <= 8:
            raise ValueError("top_k deve estar entre 1 e 8")
        query = self.vector(tokens(question))
        if not query:
            return []
        hits = [Hit(chunk, sum(weight * vector.get(term, 0)
                               for term, weight in query.items()))
                for chunk, vector in zip(self.chunks, self.vectors)]
        return sorted((h for h in hits if h.score > 0),
                      key=lambda h: (-h.score, h.chunk.id))[:top_k]
