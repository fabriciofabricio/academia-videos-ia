# Som no ElevenLabs (vozes, falas, efeitos e música)

Todo o áudio falado, efeitos sonoros e trilha instrumental passa por `elevenlabs/eleven.py`.
Você precisa apenas de uma conta no ElevenLabs com chave de API no `.env` (`ELEVENLABS_API_KEY=...`). Nunca cole a chave no chat.

## 1. Configurar a chave (uma vez)
1. Em `elevenlabs.io > Developers > API Keys`, crie uma chave com estas permissões:
   - `Text to Speech`
   - `Voices` (`write`)
   - `Sound Effects`
   - `Music`
   - `Speech to Text`
   - `User` (`read`)
2. Cole na linha `ELEVENLABS_API_KEY=` do `.env` na raiz do repositório.
3. Confira sem gastar créditos:
   ```
   python elevenlabs/eleven.py testar
   ```

## 2. Fluxo passo a passo (Trilha 3)
1. **Criar voz do zero (Voice Design, `eleven_ttv_v3`)** — não use vozes prontas da biblioteca:
   ```
   python elevenlabs/eleven.py desenhar NOME PAPEL "descrição em inglês: idade, timbre, sotaque brasileiro, ritmo"
   ```
   O script gera 3 prévias em `projetos/NOME/audio/vozes/PAPEL_N.mp3` e mede **ruído** e **banda**. Só aprove prévia marcada como `LIMPA` (ruído ≤ −70 dB e banda ≥ 12,5 kHz).
2. **Travar a voz do filme:**
   ```
   python elevenlabs/eleven.py salvar NOME PAPEL N
   ```
   Esta voz é a definitiva do filme do começo ao fim.
3. **Gravar falas no `eleven_v4` (com marcações de emoção):**
   ```
   python elevenlabs/eleven.py falas NOME
   ```
   Salva cada fala em `projetos/NOME/audio/falas/ID.wav` (48 kHz mono, −16 LUFS) e o tempo por palavra em `audio/palavras.json`.
4. **Conferir pronúncia no Scribe (`Speech to Text`):**
   ```
   python elevenlabs/eleven.py conferir NOME
   ```
   Qualquer palavra trocada ou comida aparece como `CONFERIR`. Ajuste a grafia fonética em `projeto.json > pronuncia` e rode `--so f07 --refazer`.
5. **Colar áudio único (só nos formatos Colab com lip-sync: `realista` e `ps2`):**
   ```
   python elevenlabs/eleven.py colar NOME --pausa 0.2 --ritmo 1.1
   ```
6. **Efeitos sonoros e trilha instrumental (etapa 10):**
   ```
   python elevenlabs/eleven.py efeito NOME batida_porta 1.5 "three soft knocks on a wooden office door"
   python elevenlabs/eleven.py musica NOME ato1 40 "warm playful pixar score; pizzicato strings; light percussion"
   ```
   Rode `python elevenlabs/eleven.py ajuda` para ver todas as opções.
