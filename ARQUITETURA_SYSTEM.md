# 📚 Arquitetura do Sistema (Stack Custo Zero)

Para rodar sem pagar mensalidades de APIs externas, o sistema funciona em modo Híbrido (Local + Free Tiers):

## Frontend Web
- **Next.js ou Vue/Nuxt** — para painel de presets, editor cena a cena e preview visual.

## Backend & Fila Assíncrona
- **Python (FastAPI)** ou **Node.js + Redis/BullMQ** (ou fila simples em SQLite/Celery)
- Para enfileirar renderizações sem travar a interface.
- **Worker backend** via REST API (ex.: MoneyPrinterTurbo).

## Cérebro de Roteiro (LLM Gratuito)
- **Local: Ollama** — rodando na sua máquina (ex.: modelos qwen ou maritaca para português natural).
- **Nuvem Free Tier:** 
  - **Groq API** (tier gratuito ultrarrápido sem cartão).
  - **Google AI Studio** (Gemini Free Tier).
  - **OpenRouter** (modelos :free).
- **Fallback automático** — roteador com lista de provedores gratuitos (ex.: lista em `mnfst/awesome-free-llm-apis`).

## Geração de Imagens (Gratuito)
- **Nuvem sem chave/grátis:** 
  - **Pollinations.ai** — `image.pollinations.ai/prompt/...` gera imagens via URL/API gratuita, inclusive com seed fixo para consistência.
- **Local (se tiver GPU):** 
  - **ComfyUI** com API ativada (`--listen`).

## Narração / Vozes (Gratuito)
- **edge-tts** — vozes neurais da Microsoft em PT-BR como Antonio e Francisca, 100% grátis, sem API key e já cospe os tempos das palavras/frases.
- **Kokoro-82M** — modelo leve open-weight que roda até em CPU rápida.

## Legendas & Sincronia
- **faster-whisper** ou **whisper.cpp** — alinhamento palavra por palavra para gerar .vtt/.srt compatível com o áudio MP3.

## Montagem de Vídeo
- **FFmpeg + MoviePy** (Python) ou **Remotion** (React para animações complexas tipo mapas e gráficos).
- Efeitos visuais via FFmpeg: zoom suave alternado (zoom in na cena ímpar, zoom out na cena par), transição xfade de 0.3s e vinheta escura nas bordas.

# 2. Detalhamento dos Módulos

## Módulo A: "Bíblia do Canal" (Identidade Persistente)

Antes de gerar qualquer vídeo, o usuário cria um **Perfil de Canal** salvo no banco de dados (JSON). Todo prompt enviado às IAs herda esse contexto automaticamente:

- **System Prompt de Estilo:** Regras de escrita (ex.: "Frases curtas, tom investigativo, sem clichês de IA como 'mergulhe nessa jornada'").
- **Prefixo/Sufixo Visual Fixo:** Ex.: `"1920s vintage charcoal and sepia illustration, dramatic noir lighting, grain texture, 16:9"` + Seed numérico fixo para manter o traço idêntico em todos os vídeos do canal.
- **Configuração de Áudio:** Voz padrão, velocidade (+5%), tom (-2Hz) e trilha de fundo fixa em -22dB.
- **Identidade de Legenda:** Fonte, cor de destaque da palavra ativa, posição na tela (`margin_v` fora da área dos botões do Shorts/TikTok).

## Módulo B: Os Presets de Formato (O Coração da Retenção)

Em vez de um campo "digite seu tema", o sistema oferece presets estruturados que forçam o LLM a devolver um JSON rigoroso por blocos de tempo:

### Preset 1: Mini-Documentário Histórico / Geopolítico (Estilo Kingsmap)
- **Duração-alvo:** 12 a 20 minutos (foco em mid-rolls do AdSense).
- **Estrutura de Blocos:**
  - **Gancho Paradoxal (0:00–0:45):** Começa no ápice ou numa anomalia geográfica ("Em 1730, esse país não existia — eram 300 pedaços desconectados").
  - **Contexto Visual (0:45–3:00):** O cenário inicial e os atores principais.
  - **3 a 4 Pontos de Virada (3:00–16:00):** Cada bloco com conflito, causa e consequência.
  - **Preço e Legado (16:00–19:00):** O impacto atual + lista de fontes citadas na descrição.
- **Regra Visual do Preset:** Alterna mapas estilizados/gravuras antigas com zoom lento (Ken Burns 1.0 → 1.12) e sobreposição de datas/nomes na tela.

### Preset 2: Storytelling / Suspense Noir em Episódios
- **Duração-alvo:** 60–90s (Shorts/Reels/TikTok) ou 8–12 min (YouTube longo).
- **Estrutura de Blocos:**
  - **Cena In Media Res (0:00–0:08):** Ação ou diálogo seco no meio da tensão.
  - **Pista & Atmosfera (0:08–0:35):** Construção do mistério com descrições sensoriais.
  - **Reviravolta / Cliffhanger (0:35–0:60):** Revelação parcial que puxa para o próximo episódio ou comentário.
- **Regra Visual do Preset:** Personagens recorrentes com prompt anchor fixo, paleta monocromática com uma cor de acento (ex.: vermelho ou âmbar), cortes a cada 3–4 segundos.

### Preset 3: Curiosidades & "Por Que Ninguém Fala Disso" (Listicle Dinâmico)
- **Duração-alvo:** 45–60s (vertical) ou 8–10 min (horizontal).
- **Estrutura de Blocos:**
  - **Promessa Direta (0:00–0:04):** Sem "Olá pessoal". Vai direto ao fato mais bizarro.
  - **Escalada (Item 3 → Item 1):** Do mais leve ao mais chocante, com mini-ganchos entre cada item ("Mas o pior aconteceu 10 anos depois...").
  - **Loop Infinito (Final):** A última frase conecta gramaticalmente com a primeira do vídeo (aumenta retenção acima de 100% em Shorts).

### Preset 4: Explicador Visual / Educação Rápida
- **Duração-alvo:** 3 a 8 minutos.
- **Estrutura de Blocos:**
  - **Problema Real (0:00–0:20):** Uma dúvida prática ou erro comum.
  - **Analogia Visual (0:20–1:30):** Explica o conceito complexo com uma metáfora concreta.
  - **Passo a Passo / Comparação (1:30–5:00):** Divisão em etapas numeradas com ícones/diagramas limpos.

## Módulo C: Editor Storyboard (Controle Granular)

O LLM gera um array JSON de cenas. Na tela web, cada cena aparece como um card horizontal onde o usuário pode editar antes de renderizar:

- **Texto da narração** (editável manualmente).
- **Prompt da imagem** + botão "Regenerar só esta cena" (troca apenas o seed daquela cena).
- **Upload próprio** (permite subir uma foto/mapa real no lugar da imagem de IA).
- **Duração calculada automaticamente** pelo tamanho exato do áudio MP3 gerado para aquela frase.

## Módulo D: Motor de Montagem & Multi-Formato

### Sincronia Exata
O sistema gera o áudio por cena (não um áudio único gigante). Se a cena 4 tem 6,4 segundos de fala, o vídeo da cena 4 terá exatamente 6,4 segundos — zero dessincronia entre voz e imagem.

### Efeitos Visuais via FFmpeg
- Zoom suave alternado (zoom in na cena ímpar, zoom out na cena par).
- Transição xfade de 0.3s.
- Vinheta escura nas bordas para dar acabamento cinematográfico.

### Exportação Dupla
Um clique gera:
1. **1920x1080** (YouTube).
2. **Corte inteligente 1080x1920** (Shorts/Reels/TikTok) reposicionando a legenda para o centro.

# 3. Repositórios do GitHub para Usar como Base ou Módulo

Em vez de programar tudo do zero, você pode clonar ou extrair trechos destes projetos open-source ativos:

| Repositório | O que aproveitar no seu projeto | Licença / Stack |
|-------------|---------------------------------|-----------------|
| **harry0703/MoneyPrinterTurbo** | Pipeline completo pronto (Tema → Roteiro → TTS → Legenda sincronizada → FFmpeg). Ótimo para estudar ou usar como worker backend via REST API; suporta Ollama local. | MIT (Python / FastAPI / Streamlit) |
| **FujiwaraChoki/MoneyPrinterV2** | Tem módulo pronto de agendamento e publicação automática (YouTube/X) e integração com modelos gratuitos (gpt4free / TTS local). | AGPL-3.0 (Python) |
| **Cstrp/vml (Video Maker Library)** | Arquitetura limpa em TypeScript/Nuxt usando Kokoro TTS + Whisper.cpp + FFmpeg + Pexels com API REST pronta para automação. | MIT (TypeScript / Nuxt) |
| **rany2/edge-tts** | Biblioteca Python essencial: usa as vozes neurais do Microsoft Edge gratuitamente, sem chave de API, e já gera o arquivo .vtt/.srt sincronizado junto com o MP3. | GPL-3.0 (Python) |
| **kokoro / nazdridoy/kokoro-tts** | Modelo TTS aberto de 82M parâmetros extremamente rápido e leve; permite misturar vozes (voice blending) para criar uma voz exclusiva do canal. | Apache-2.0 (Python / ONNX) |
| **pollinations/pollinations** | API gratuita compatível com OpenAI para gerar imagens, textos e áudio sem custo inicial — ideal para plugar no gerador de cenas do MVP. | MIT (JS / Python) |
| **mnfst/awesome-free-llm-apis** | Lista atualizada de provedores de LLM com tier gratuito (Groq, Gemini, OpenRouter, Cloudflare Workers AI) para você criar um roteador com fallback automático quando um limite diário acabar. | Lista curada |
EOF