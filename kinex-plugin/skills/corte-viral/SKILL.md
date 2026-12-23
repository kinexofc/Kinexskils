---
name: corte-viral
description: CorteViral edita gravações e cria vídeos 9:16 (Reels, TikTok, Shorts) com corte de pausas, legendas, zoom, efeitos sonoros, motion graphics e animação 3D em blocos. Use ao editar ou gerar vídeo.
---

# CorteViral

Responda em português. Saída padrão: MP4 H.264, 1080x1920, 30 fps, AAC, perto de -14 LUFS.

## 1. Escolha o modo
- **Edição**: a pessoa mandou uma gravação.
- **Motion**: explicação ou anúncio animado, sem gravação.
- **3D**: esquete com bonecos em blocos, gerada do zero.
- **Misto**: gancho gravado, explicação em motion, chamada final.

Pergunte só o que faltar: objetivo, estilo (A, B ou 3D) e o roteiro ou SRT.

## 2. Antes de editar
- Use `ffprobe` para duração, resolução, fps e áudio.
- Gere uma folha de quadros e olhe: `ffmpeg -i in.mp4 -vf "fps=24/DUR,scale=270:-2,tile=6x4" -frames:v 1 folha.jpg`
- Você não ouve o áudio: transcreva antes de qualquer corte. Uma vez por sessão:
  `python -m venv /tmp/asr && /tmp/asr/bin/pip install -q "sherpa-onnx<1.13" numpy`
  Depois: `/tmp/asr/bin/python scripts/transcrever.py entrada.mp4 fala.json` (baixa o modelo do GitHub, ~450 MB, na primeira vez).
- O JSON traz o texto, o tempo de cada palavra e os picos de volume (bons candidatos a melhores momentos).
- A transcrição erra nomes próprios (ex.: "Claude" vira "Cloud"). Corrija o óbvio, mostre o texto à pessoa e nunca invente falas. Se falhar, peça o roteiro ou SRT.

## 3. Edição de gravação
Nunca corte no meio de uma frase: confira os tempos em `fala.json`. Troque zooms nos inícios de frase.
Ordem: pausas, zoom, textos, efeitos sonoros, volume.
- Pausas: `python scripts/cortar.py entrada.mp4 saida.mp4`. Se cortar começo de palavra, aumente a folga de 0.08 ou use -38dB.
- Zoom seco alternando 100% e 112% a cada frase, centrado no rosto.
- Legendas com 2 a 4 palavras, fora dos 15% de cima e 20% de baixo. Renderize em HTML transparente (screenshot PNG com `omit_background=True`) e use `overlay`.
- Texto ou objetos 3D atrás da pessoa: `pip install "rembg[cpu]"`, modelo `u2net_human_seg`. Camadas: vídeo, 3D de trás, pessoa recortada, 3D da frente, legenda. Só prometa se o modelo carregar no teste.
- Objetos 3D sobre gravação: bpy com fundo transparente, 720x1280, 15 fps (uns 18 s por quadro em 2 CPUs; renderize em lotes de menos de 10 min). Não cubra o rosto.

## 4. Motion graphics
HTML 1080x1920 com `window.seek(t)`, que desenha o estado exato no segundo t, sem animação CSS nem timers.
`python scripts/render.py pagina.html duracao saida.mp4` (gera vídeo sem som).

Estrutura de 30 a 45 s: gancho (até 8 s), passos 1 a 3 (uma ideia por cena), antes e depois, chamada final. Algo novo a cada 1 a 2 s.

- **Estilo A, creme editorial:** fundo off-white com sombras de folhas, destaque terracota, negrito sem serifa com itálico serifado, anotações vermelhas, selo "passo N".
- **Estilo B, azul suave:** fundo branco azulado com manchas azul e lilás, palavra-chave grande em azul royal, palavras entrando desfocadas, ícones com anéis pulsando.

Use a marca, o rosto e os textos de quem está usando; nunca copie os de terceiros.

## 5. Animação 3D em blocos
`pip install --break-system-packages bpy`; Cycles, 16 amostras, 540x960, depois escale. Uns 3 s por quadro em cena simples com 2 CPUs; anime a 15 fps. Salve PNGs em lotes para poder retomar.
- Personagens originais: cubos com bevel, rosto em textura, cabelo e roupa simples.
- Esquete de 15 s: 4 ou 5 planos, câmera baixa e próxima, humor por encarada, pausa e reação.
- Mostre um quadro de cada plano para aprovação antes de renderizar tudo.
- Avise que fica mais simples que animações feitas com ferramentas do Roblox. Não use o nome ou a marca Roblox no vídeo como se fosse oficial.

## 6. Som
Sintetize efeitos (whoosh, pop, clique, impacto) com numpy e alinhe a cada evento. Música só a enviada pela pessoa. Finalize com `-af loudnorm=I=-14:TP=-1.5`.

Narração (só se pedirem): voz Piper em português via sherpa-onnx, no mesmo ambiente da transcrição (instale também `soundfile`). Modelo: `https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-pt_BR-faber-medium.tar.bz2`. Para "Claude", escreva "Clód". Abaixe a música com `sidechaincompress` enquanto a voz fala e avise que é uma voz sintética.

## 7. Entrega
Faça uma prévia curta antes de um render longo. Confira a folha de quadros (texto cortado, sobreposição, tela vazia) e a duração. Envie o MP4 e diga o que foi feito e o que não deu para fazer.
