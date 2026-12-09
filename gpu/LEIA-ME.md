# GPU remota: Colab + RunPod

O lote de vídeo (`colab/ia1_pipeline.py`, ComfyUI sem tela) roda em qualquer Linux com GPU. O `ferramentas/colab_rodar.sh`
de cada projeto escolhe onde:

```
bash ferramentas/colab_rodar.sh "falas --seed 3000" "cenas --takes 2"                  # auto: Colab; sem GPU => RunPod
bash ferramentas/colab_rodar.sh --motor colab  "cenas --takes 2"                        # só Colab
bash ferramentas/colab_rodar.sh --motor runpod "cenas --takes 2"                        # direto no RunPod
```

Tudo o mais é igual nos dois: mesmo zip, mesmos comandos, clipes baixados assim que ficam prontos, máquina desligada só
com tudo baixado, mesmo `colab-rodar.log`.

## Validado (01/12/2026, pasta teste-runpod: 1 cena Wan 2.2 HQ + 1 fala do ia7)

| Etapa | Colab (A100) | RunPod (L40S, US$ 1,09/h) |
|---|---|---|
| Setup | 5,1 min | 3,4 min |
| Cena Wan 2.2 HQ, 53 quadros | 212 s | 268 s |
| Fala com lip-sync, 2,3 s | 157 s | 109 s |
| Máquina ligada no total | ~20 min | 12,6 min = US$ 0,24 |

O `polir` precisa de `--so <clipe>` (sem isso ele não faz nada; foi o que aconteceu no teste).

## Configurar (uma vez)

1. Conta em runpod.io com crédito (US$ 25 dá para testar bastante).
2. Settings > API Keys > criar chave (permissão de leitura e escrita).
3. No `.env da raiz`, numa linha nova: `RUNPOD_API_KEY=...` (não cole a chave no chat).
4. Conferir: `python gpu/runpod_gpu.py checar` (saldo, pods ligados, preço das GPUs). A chave SSH
   (`~/.ssh/runpod_ed25519`) é criada sozinha no primeiro uso.

## Opções no `.env` (todas opcionais)

| Variável | Padrão | O que faz |
|---|---|---|
| `GPU_MOTOR` | `auto` | motor padrão quando não se passa `--motor` |
| `RUNPOD_AUTO` | ligado | `nao` = no modo auto, NÃO aluga sozinho quando o Colab falha |
| `RUNPOD_MAX_HORA` | `3.0` | não aluga GPU acima desse preço (US$/h) |
| `RUNPOD_GPUS` | L40S, A100 80GB, RTX PRO 6000, RTX 6000 Ada, A6000, A40 | ordem de preferência (ids do RunPod, separados por vírgula) |
| `RUNPOD_MAX_HORAS` | `8` | o vigia para o pod depois disso, aconteça o que acontecer |
| `RUNPOD_SEM_SINAL_MIN` | `60` | o vigia para o pod se este PC sumir por esse tempo |
| `RUNPOD_IMAGEM` | `runpod/pytorch:2.8.0-py3.11-cuda12.8.1-…` | imagem Docker do pod |
| `RUNPOD_DISCO` | `200` | GB de disco para modelos |

## Como não ficar sem GPU

- Tenta cada GPU da lista (todas com >= 40 GB) em qualquer datacenter, Secure ou Community; a 1ª livre serve.
- Se um pod não ficar acessível em 12 min, é apagado e tenta a próxima GPU.
- O pod não usa disco de rede, de propósito: disco de rede prende num datacenter só (menos GPU disponível).
  Custo disso: os modelos são baixados a cada lote (~10 min, como no Colab).

## Proteção de gasto

- No fim do lote o pod é **apagado** e o custo da sessão aparece no terminal.
- Um **vigia** dentro do pod o PARA (GPU deixa de cobrar) se este PC parar de dar sinal por 60 min ou se passar de 8 h.
  Pod parado guarda `/workspace/<projeto>` (os clipes); custa centavos/mês até ser apagado.
- O id do pod ligado fica em `<projeto>/runpod-pod.txt`.
- Achar pod esquecido: `python gpu/runpod_gpu.py listar` | apagar: `python gpu/runpod_gpu.py desligar --pod ID`.

## Diferenças do Colab (já tratadas no script)

- O pod vem sem ffmpeg/aria2/unzip/libgl1: o `roda.sh` instala antes do setup.
- A pasta do projeto fica em `/workspace/<projeto>` (sobrevive a uma parada); ComfyUI e modelos continuam em `/content`.
- Comunicação por SSH/scp (IP público do pod), não pela Colab CLI.
- Vários projetos numa máquina: `bash criativos10/supervisor.sh [--motor ...] NOME "proj:cmds" ...` (mesma regra).
  Só o ia5 (script próprio) continua só no Colab.
