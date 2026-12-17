-- Oracle Database 23ai+; executar somente em schema de laboratório.
-- O uso de VECTOR(*, FLOAT32) permite modelos com dimensões diferentes,
-- mas cada namespace deve usar uma única versão de modelo e corpus.
CREATE TABLE lab_rag_vectors (
    namespace VARCHAR2(64 CHAR) NOT NULL,
    chunk_id VARCHAR2(13 CHAR) NOT NULL,
    embedding VECTOR(*, FLOAT32) NOT NULL,
    CONSTRAINT lab_rag_vectors_pk PRIMARY KEY (namespace, chunk_id)
);

-- Busca exata por distância cosseno: o adaptador faz bind de array('f', ...).
-- SELECT chunk_id, VECTOR_DISTANCE(embedding, :embedding, COSINE) AS distance
-- FROM lab_rag_vectors WHERE namespace = :ns
-- ORDER BY distance, chunk_id FETCH FIRST 3 ROWS ONLY;
-- Índices ANN são uma extensão de performance que requerem avaliação de
-- dimensão, homogeneidade, versão e recall; não criados automaticamente.
