---
name: configurar
description: Conecta as contas do aluno ao repositório (ElevenLabs, ChatGPT, Gemini, Colab, RunPod, Dreamina) e grava o modo de trabalho. Use na primeira vez, quando o aluno disser 'configurar', 'conectar conta' ou quando o doutor.py mostrar ❌.
---

# /configurar: conectar as contas

Objetivo: no fim, `python doutor.py --rede` sem ❌ para o que o aluno vai usar. Faça **uma conta por vez** e confirme antes
de passar para a próxima. Nunca peça chave, senha ou cookie no chat: o aluno cola no `.env` e você confere com o doutor.

## 0. Base
1. `python doutor.py`. Se faltar programa ou pacote, mostre o comando de conserto que ele imprimiu e espere o aluno rodar
   (ou rode `python doutor.py --instalar`).
2. Se não existir `.env`, copie o `.env.example` para `.env`.
3. Pergunte o plano do Claude (Pro ou Max) e grave `MODO=economico` (Pro) ou `MODO=completo` (Max) no `.env`.
   Explique em uma frase: no econômico o aluno olha as imagens e descreve; no completo o Claude confere sozinho.
4. Pergunte quais formatos ele quer fazer primeiro: isso decide se precisa de Colab, RunPod e Dreamina agora.

## 1. ElevenLabs (todo formato)
- Peça que o aluno crie a chave em elevenlabs.io > Developers > API Keys, com as permissões do `.env.example`, e cole
  na linha `ELEVENLABS_API_KEY=` do `.env` (abra o arquivo para ele: `notepad .env`).
- Confira: `python elevenlabs/eleven.py testar` (mostra o plano e os créditos, nunca a chave).

## 2. Imagens: ChatGPT e Gemini (todo formato)
- ChatGPT: `python chatgpt/chatgpt.py conta login principal`. Abre um Chrome só do repositório; o aluno entra na conta dele e
  fecha a janela. Confira: `python chatgpt/chatgpt.py contas`.
- Gemini: `python gemini/gemini.py conta login principal` e `python gemini/gemini.py contas`.
- Explique: o repositório usa a conta e o plano do aluno, pelo navegador, sem API paga. O limite é o do plano dele.

## 3. Google Colab (formatos de vídeo open source)
- Grave em `CONTA_GOOGLE` o mesmo nome usado no login do Gemini (ex.: `principal`) e em `EMAIL_GOOGLE` o e-mail dessa conta
  (o aluno digita no `.env`).
- `python -m pip install google-colab-cli`; depois, dentro de um projeto do Colab, `python ferramentas/colab_auth.py` aprova o
  login pelo Chrome da conta. (Sem projeto ainda: deixe para o /colab.)
- Formatos realista e cinematico: token do Hugging Face (leitura) em `HF_TOKEN` e licença do LTX-2.5 aceita no site.

## 4. RunPod (opcional, reserva do Colab)
- Conta em runpod.io com crédito, chave em Settings > API Keys, colada em `RUNPOD_API_KEY`.
- Confira: `python gpu/runpod_gpu.py checar` (saldo e preço das GPUs). Explique o teto `RUNPOD_MAX_HORA`.

## 5. Dreamina (formato seedance)
- Siga `seedance/LEIA-ME.md`, seção "Configurar": CLI `dreamina-canvas` (`auth login` / `auth wait`), perfil `DREAMINA_PROFILE` no `.env` e login no Chrome próprio (`python seedance/dreamina_web.py abrir`). Conferir: `python seedance/dreamina.py saldo`.

## 6. Suno (formato cantado, opcional)
- **Pelo conector MCP no Claude:** se o conector `claude_ai_suno_musica` estiver ativo na sua conta do Claude, teste a leitura de créditos com `account-usage` (sem gastar). Ele gera e baixa as músicas e puxa o tempo de cada palavra direto no chat.
- **Pelo site (`suno.com`):** não precisa de chave no `.env`. O Claude escreve o estilo, o estilo negativo e a letra com as tags; você cola no modo **Custom**, escolhe uma das 2 versões e salva o `.mp3` em `projetos/<nome>/audio/trilha/musica.mp3` (detalhes em `INTEGRACOES.md` e `receitas/cantado.md`).

## Fim
`python doutor.py --rede` e um resumo do que ficou pronto e do que ficou para depois (mais detalhes de todas as integrações em `INTEGRACOES.md`). Próximo passo: `/nova-marca` ou `/novo-video`.
