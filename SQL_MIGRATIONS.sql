-- ================================================================
-- SQL_MIGRATIONS.sql — Dignidade em Ação R02
-- Rodar no Supabase SQL Editor antes do deploy.
-- ================================================================

-- ----------------------------------------------------------------
-- TAREFA 1: novas colunas na tabela doacoes
-- ----------------------------------------------------------------
ALTER TABLE doacoes ADD COLUMN IF NOT EXISTS valor NUMERIC;
ALTER TABLE doacoes ADD COLUMN IF NOT EXISTS url_comprovante TEXT;


-- ----------------------------------------------------------------
-- TAREFA 2 (referência): agrupamento financeiro mensal/anual
-- Usado apenas como referência; a agregação é feita em Python.
-- ----------------------------------------------------------------

-- Por mês
-- SELECT
--   TO_CHAR(created_at, 'MM/YYYY') AS mes_ano,
--   DATE_PART('year', created_at)  AS ano,
--   COUNT(*)                        AS quantidade,
--   SUM(valor)                      AS total
-- FROM doacoes
-- WHERE tipo_doacao = 'Apoio financeiro'
--   AND valor IS NOT NULL
-- GROUP BY mes_ano, ano
-- ORDER BY ano DESC, mes_ano DESC;

-- Por ano
-- SELECT
--   DATE_PART('year', created_at) AS ano,
--   COUNT(*)                       AS quantidade,
--   SUM(valor)                     AS total
-- FROM doacoes
-- WHERE tipo_doacao = 'Apoio financeiro'
--   AND valor IS NOT NULL
-- GROUP BY ano
-- ORDER BY ano DESC;


-- ----------------------------------------------------------------
-- TAREFA 3 (referência): quantitativo de voluntários e doações por período
-- Usado apenas como referência; a agregação é feita em Python.
-- ----------------------------------------------------------------

-- Voluntários por mês
-- SELECT
--   TO_CHAR(created_at, 'MM/YYYY') AS mes_ano,
--   DATE_PART('year', created_at)  AS ano,
--   COUNT(*)                        AS quantidade
-- FROM voluntarios
-- GROUP BY mes_ano, ano
-- ORDER BY ano DESC, mes_ano DESC;

-- Doações por mês
-- SELECT
--   TO_CHAR(created_at, 'MM/YYYY') AS mes_ano,
--   DATE_PART('year', created_at)  AS ano,
--   COUNT(*)                        AS quantidade
-- FROM doacoes
-- GROUP BY mes_ano, ano
-- ORDER BY ano DESC, mes_ano DESC;
