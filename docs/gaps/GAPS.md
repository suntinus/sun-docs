# SUN — GAPs

> Tracking publico e sanitizado (ADR-009). IDs internos e metricas no repo `sun` privado.

## MemoForge v3 — Memoria Append-Only

Origem: ADR-013. Conceitos adaptados de KB Factory (Apache-2.0). Canonico permanece Markdown + git (SQLite binario rejeitado).

DAG: **MF3-1** primeiro (habilita os demais); **MF3-2** e **MF3-3** em paralelo depois.

### MF3-1 — Supersede append-only
- **Status:** Aberto - **Prioridade:** Alta
- **Problema:** `replace`/`merge` do MemoForge e a regra "deletar memorias erradas" apagam conteudo superado, sem historico.
- **Proposta:** frontmatter `status: ATIVO|SUPERSEDIDO|RESOLVIDO`, `supersedes:`/`replacement:`; nunca deletar — demover para tier `COLD`. Aposentar `replace`/`merge` destrutivo para memoria canonica.
- **Aceite:** nenhum registro perdido; historico de crenca reconstruivel por links.

### MF3-2 — Provenance + drift-check
- **Status:** Aberto - **Prioridade:** Alta - **Bloqueado por:** MF3-1
- **Problema:** registros nao apontam para fonte hasheada; `merge` nao detecta divergencia -> "drift doc" recorrente.
- **Proposta:** frontmatter `source:` + `source_hash:`; script `drift-check` no sync semanal re-hasheia e sinaliza divergencia.
- **Aceite:** divergencia fonte<->registro detectada automaticamente.

### MF3-3 — Registros tipados (5 categorias)
- **Status:** Aberto - **Prioridade:** Media - **Bloqueado por:** MF3-1
- **Problema:** `type: user|feedback|project|reference` solto; merge agrupa por heading; sem raciocinio de confianca.
- **Proposta:** migrar para `DECISAO/PREMISSA/FATO/PENDENCIA/APRENDIZADO` (premissa expira; fato e re-checavel).
- **Aceite:** todo registro novo tipado; mapa de migracao dos existentes.
