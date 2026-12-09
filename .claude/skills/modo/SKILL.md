---
name: modo
description: Troca o modo de trabalho entre econômico (plano Pro) e completo (plano Max). Use quando o aluno mudar de plano ou pedir para economizar limite.
---

# /modo

1. Leia o `MODO` atual no `.env` e diga em uma linha o que muda:
   - **economico** (Pro): o Claude não abre imagens nem vídeos (o aluno olha a folha de revisão e descreve), lê arquivos por
     trecho e entrega os comandos longos para o aluno rodar.
   - **completo** (Max): o Claude confere folhas de imagens e de quadros sozinho, roda comandos longos em segundo plano e
     encadeia etapas, parando só nas aprovações ⏸.
2. Troque a linha `MODO=` no `.env` e confirme.
3. Projetos em andamento: o `projeto.json` guarda o modo da criação; pergunte se é para trocar nele também.
