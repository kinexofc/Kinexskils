# Kinexskils

Skills do Kinex para o Claude.

## Como instalar

No Claude: Plugins → Add → Add marketplace → `kinexofc/Kinexskils`, depois instale o `kinex-plugin`.

## Adicionar uma skill

Crie `kinex-plugin/skills/nome-da-skill/SKILL.md`.

## Conector (MCP)

`src/index.js` é um servidor MCP somente leitura e sem login, feito para o Cloudflare Workers. O endereço do conector termina em `/mcp`.

Cada skill nova também precisa ser importada em `src/index.js`.
