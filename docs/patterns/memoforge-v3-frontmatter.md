# Pattern: MemoForge v3 — Frontmatter de Memoria

Frontmatter canonico de cada `memory/*.md` na v3. Substitui o `type:` solto por
categoria tipada, status de ciclo de vida e provenance. Markdown + git continua
canonico (ADR-013).

## Campos

```yaml
---
name: <slug-kebab>          # id estavel do registro
category: DECISAO           # DECISAO | PREMISSA | FATO | PENDENCIA | APRENDIZADO
tier: HOT                   # HOT (sempre carregado) | WARM (sob demanda) | COLD (arquivo)
status: ATIVO               # ATIVO | SUPERSEDIDO | RESOLVIDO
domain: memoria             # workstream (4-12 no total): memoria, billing, infra...
created: 2026-06-18
updated: 2026-06-18
review_by: 2026-09-18        # opcional; PREMISSA expira nesta data
supersedes: []              # [slug,...] registros que ESTE substitui
replacement:                # slug que substituiu ESTE (preenchido ao superseder)
source:                     # MF3-2: caminho/URL da fonte
source_hash:                # MF3-2: sha256 da fonte (use tools/drift_check.py)
tags: []
---
```

## Categorias (a natureza do conhecimento, nao o assunto)

| Categoria | Use para | Confianca |
|---|---|---|
| `DECISAO` | escolha feita + racional | estavel ate superseder |
| `PREMISSA` | hipotese em uso | expira (`review_by`) |
| `FATO` | info confirmada/verificavel | re-checavel via `source` |
| `PENDENCIA` | questao em aberto | fecha via `status: RESOLVIDO` |
| `APRENDIZADO` | padrao/licao internalizada | estavel |

## Migracao do `type:` antigo (nao e 1:1 — exige julgamento)

| `type:` v2 | Categoria v3 sugerida |
|---|---|
| `user` | `FATO` (fatos sobre o usuario) |
| `feedback` | `APRENDIZADO` (guia de como trabalhar) |
| `project` | `DECISAO` (metas/escolhas) ou `PENDENCIA` (itens abertos) |
| `reference` | `FATO` + `source` (ponteiro p/ recurso) |

## Regras (append-only)

1. **Nunca edite o significado** de um registro `ATIVO` — voce **supersede**.
2. **Superseder:** crie novo arquivo com `supersedes: [<antigo>]`; no antigo,
   set `status: SUPERSEDIDO`, `tier: COLD`, `replacement: <novo>`. Nada e apagado.
3. **PENDENCIA** fecha com `status: RESOLVIDO` + nota de resolucao (nao supersede).
4. `update` so muda routing (tier/tags/datas). Significado mudou -> supersede.
5. Democao para `COLD` substitui delete: registro velho sai do contexto, fica no historico.
