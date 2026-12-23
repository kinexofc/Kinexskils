// Conector MCP sem login, somente leitura.
import corteViral from "../kinex-plugin/skills/corte-viral/SKILL.md";
import cortar from "../kinex-plugin/skills/corte-viral/scripts/cortar.py";
import render from "../kinex-plugin/skills/corte-viral/scripts/render.py";
import transcrever from "../kinex-plugin/skills/corte-viral/scripts/transcrever.py";

// Para adicionar uma skill: importe os arquivos acima e coloque na lista.
const anexo = (caminho, codigo) => `\n\n## Arquivo ${caminho}\n\nSalve antes de usar.\n\n\`\`\`python\n${codigo}\n\`\`\`\n`;

const arquivos = [
  corteViral +
    anexo("scripts/cortar.py", cortar) +
    anexo("scripts/render.py", render) +
    anexo("scripts/transcrever.py", transcrever),
];

const skills = arquivos.map((texto) => ({
  nome: texto.match(/^name:\s*(.+)$/m)[1].trim(),
  descricao: texto.match(/^description:\s*(.+)$/m)[1].trim(),
  texto,
}));

const leitura = { readOnlyHint: true, destructiveHint: false, openWorldHint: false };

const tools = [
  {
    name: "listar_skills",
    title: "Listar skills",
    description: "Lista as skills do Kinex com o nome e quando usar cada uma.",
    inputSchema: { type: "object", properties: {} },
    annotations: leitura,
  },
  {
    name: "pegar_skill",
    title: "Pegar skill",
    description: "Retorna o conteúdo completo de uma skill pelo nome.",
    inputSchema: {
      type: "object",
      properties: { nome: { type: "string", description: "Nome da skill" } },
      required: ["nome"],
    },
    annotations: leitura,
  },
];

const texto = (t, erro = false) => ({ content: [{ type: "text", text: t }], isError: erro });

function chamar(nome, args = {}) {
  if (nome === "listar_skills") {
    return texto(skills.map((s) => `- ${s.nome}: ${s.descricao}`).join("\n"));
  }
  if (nome === "pegar_skill") {
    const s = skills.find((s) => s.nome === args.nome);
    return s ? texto(s.texto) : texto("Skill não encontrada.", true);
  }
  return texto("Ferramenta desconhecida.", true);
}

export default {
  async fetch(request) {
    if (new URL(request.url).pathname !== "/mcp") return new Response("Kinex Skills: use /mcp", { status: 404 });
    if (request.method !== "POST") return new Response(null, { status: 405, headers: { Allow: "POST" } });

    let msg;
    try {
      msg = await request.json();
    } catch {
      return Response.json({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "JSON inválido" } }, { status: 400 });
    }
    if (msg?.id === undefined) return new Response(null, { status: 202 });

    const responder = (result) => Response.json({ jsonrpc: "2.0", id: msg.id, result });

    switch (msg.method) {
      case "initialize":
        return responder({
          protocolVersion: msg.params?.protocolVersion ?? "2025-06-18",
          capabilities: { tools: {} },
          serverInfo: { name: "kinex-skills", version: "0.1.0" },
        });
      case "ping":
        return responder({});
      case "tools/list":
        return responder({ tools });
      case "tools/call":
        return responder(chamar(msg.params?.name, msg.params?.arguments));
      default:
        return Response.json({ jsonrpc: "2.0", id: msg.id, error: { code: -32601, message: "Método não suportado" } });
    }
  },
};
