#!/usr/bin/env node
/**
 * Syncs the modular Karpathy LLM Wiki (.agents/AGENTS.md, wiki/*.md) to the
 * canonical Gemini Notebook (77885330-843f-4314-924f-f7d95e52dc63) via
 * @arlinamid/notebooklm-mcp (JSON-RPC 2.0 over stdio).
 *
 * CRITICAL RULE: Always invoke `add_source` with `type: 'text'`.
 * Omitting `type` causes notebooklm-mcp to tokenize Markdown by whitespace
 * and submit every word as an individual web URL.
 *
 * Usage:
 *   node scripts/sync-wiki-to-notebook.mjs
 *   node scripts/sync-wiki-to-notebook.mjs --if-changed
 *   node scripts/sync-wiki-to-notebook.mjs --dry-run
 *   node scripts/sync-wiki-to-notebook.mjs --ask="¿Cuál es el siguiente paso?"
 */

import crypto from 'crypto';
import fs from 'fs';
import path from 'path';
import { spawn } from 'child_process';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');
const WIKI_DIR = path.join(ROOT_DIR, 'wiki');
const STATE_FILE = path.join(ROOT_DIR, '.git', 'mach-playbook-wiki-sync-state.json');

const NOTEBOOK_UUID = '77885330-843f-4314-924f-f7d95e52dc63';
const NOTEBOOK_ID = 'mach-playbook-arquitectura-com';
const MASTER_SOURCE_TITLE = 'MACH-PLAYBOOK-LLM-WIKI-KARPATHY-MASTER.md';

const args = process.argv.slice(2);
const ifChangedOnly = args.includes('--if-changed');
const dryRun = args.includes('--dry-run');
const askArg = args.find((a) => a.startsWith('--ask='));
const askQuestionText = askArg ? askArg.slice('--ask='.length) : null;

function collectWikiFiles() {
  const ordered = [];

  const agentsPath = path.join(ROOT_DIR, '.agents', 'AGENTS.md');
  if (fs.existsSync(agentsPath)) {
    ordered.push({ rel: '.agents/AGENTS.md', full: agentsPath });
  }

  const priorityWiki = ['SCHEMA.md', 'index.md'];
  for (const pw of priorityWiki) {
    const full = path.join(WIKI_DIR, pw);
    if (fs.existsSync(full)) ordered.push({ rel: `wiki/${pw}`, full });
  }

  if (fs.existsSync(WIKI_DIR)) {
    const excluded = new Set(['SCHEMA.md', 'index.md', 'log.md']);
    const otherWiki = fs
      .readdirSync(WIKI_DIR)
      .filter((f) => f.endsWith('.md') && !excluded.has(f))
      .sort();
    for (const f of otherWiki) {
      ordered.push({ rel: `wiki/${f}`, full: path.join(WIKI_DIR, f) });
    }
  }

  return ordered;
}

function buildMasterWikiBundle() {
  const files = collectWikiFiles();
  const chunks = [];

  for (const file of files) {
    const body = fs.readFileSync(file.full, 'utf8').trim();
    chunks.push(
      `\n\n================================================================================\n# FILE: ${file.rel}\n================================================================================\n\n${body}`
    );
  }

  const logPath = path.join(WIKI_DIR, 'log.md');
  if (fs.existsSync(logPath)) {
    const logLines = fs.readFileSync(logPath, 'utf8').split(/\r?\n/).slice(0, 120).join('\n');
    chunks.push(
      `\n\n================================================================================\n# FILE: wiki/log.md (RECENT SESSIONS)\n================================================================================\n\n${logLines}`
    );
  }

  const rawBody = chunks.join('\n');
  const sha256 = crypto.createHash('sha256').update(rawBody, 'utf8').digest('hex');

  const header = [
    `# ${MASTER_SOURCE_TITLE} — Compendio Maestro de la LLM Wiki (MACH Playbook)`,
    `- **Notebook ID:** \`${NOTEBOOK_UUID}\``,
    `- **Arquitectura:** Karpathy 3-Layer LLM Wiki (\`wiki/sources/\`, \`wiki/*.md\`, \`wiki/SCHEMA.md\`)`,
    `- **Archivos Compilados:** ${files.length + 1}`,
    `- **SHA-256:** \`${sha256}\``,
    `- **Fecha de Compilación:** ${new Date().toISOString()}`,
  ].join('\n');

  return {
    content: `${header}\n${rawBody}\n`,
    sha256,
    fileCount: files.length + 1,
  };
}

function hasGitWikiChanges(currentSha256) {
  try {
    if (fs.existsSync(STATE_FILE)) {
      const saved = JSON.parse(fs.readFileSync(STATE_FILE, 'utf8'));
      if (saved.sha256 === currentSha256) {
        return false;
      }
    }
  } catch {
    // Ignore corrupt state file
  }
  return true;
}

class McpStdioClient {
  constructor() {
    this.proc = null;
    this.buffer = '';
    this.pending = new Map();
    this.nextId = 1;
  }

  async start() {
    const isWin = process.platform === 'win32';
    const cmd = isWin ? 'npx.cmd' : 'npx';
    this.proc = spawn(cmd, ['-y', '-p', '@arlinamid/notebooklm-mcp@latest', 'notebooklm-mcp'], {
      stdio: ['pipe', 'pipe', 'pipe'],
      shell: isWin,
    });

    this.proc.stdout.on('data', (chunk) => {
      this.buffer += chunk.toString('utf8');
      let idx;
      while ((idx = this.buffer.indexOf('\n')) !== -1) {
        const line = this.buffer.slice(0, idx).trim();
        this.buffer = this.buffer.slice(idx + 1);
        if (!line.startsWith('{')) continue;
        try {
          const msg = JSON.parse(line);
          if (msg.id && this.pending.has(msg.id)) {
            const { resolve, reject } = this.pending.get(msg.id);
            this.pending.delete(msg.id);
            if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
            else resolve(msg.result);
          }
        } catch {
          // Ignore non-JSON lines
        }
      }
    });

    await this.request('initialize', {
      protocolVersion: '2024-11-05',
      capabilities: {},
      clientInfo: { name: 'mach-playbook-wiki-sync', version: '1.0.0' },
    });
    this.notify('notifications/initialized', {});
  }

  request(method, params, timeoutMs = 180000) {
    const id = this.nextId++;
    const payload = JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n';
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`MCP timeout (${timeoutMs}ms) on ${method}`));
      }, timeoutMs);
      this.pending.set(id, {
        resolve: (val) => {
          clearTimeout(timer);
          resolve(val);
        },
        reject: (err) => {
          clearTimeout(timer);
          reject(err);
        },
      });
      this.proc.stdin.write(payload);
    });
  }

  notify(method, params) {
    this.proc.stdin.write(JSON.stringify({ jsonrpc: '2.0', method, params }) + '\n');
  }

  async callTool(name, argsObj, timeoutMs = 180000) {
    const res = await this.request('tools/call', { name, arguments: argsObj }, timeoutMs);
    if (res?.structuredContent) return res.structuredContent;
    const text = res?.content?.[0]?.text;
    if (text) {
      try {
        return JSON.parse(text);
      } catch {
        return { raw: text };
      }
    }
    return res;
  }

  close() {
    if (this.proc) {
      try {
        this.proc.stdin.end();
        this.proc.kill('SIGTERM');
      } catch {
        // Ignore
      }
    }
  }
}

async function main() {
  const bundle = buildMasterWikiBundle();
  console.log(
    `📚 Compiled ${bundle.fileCount} Wiki files (${bundle.content.length} chars, SHA-256: ${bundle.sha256.slice(0, 12)}...)`
  );

  if (ifChangedOnly && !hasGitWikiChanges(bundle.sha256) && !askQuestionText) {
    console.log('✅ Wiki bundle SHA-256 matches last synced state. Skipping upload.');
    process.exit(0);
  }

  if (dryRun) {
    console.log('✅ Dry-run mode complete.');
    process.exit(0);
  }

  const client = new McpStdioClient();
  let sessionId;
  try {
    await client.start();
    const health = await client.callTool('get_health', {});
    if (!health?.data?.authenticated) {
      throw new Error('notebooklm-mcp is not authenticated. Run setup_auth first.');
    }

    if (!ifChangedOnly || hasGitWikiChanges(bundle.sha256)) {
      console.log('🔍 Checking existing Wiki sources in Gemini Notebook...');
      const sourcesRes = await client.callTool('list_sources', { notebook_id: NOTEBOOK_ID });
      sessionId = sourcesRes?.data?.session_id || sessionId;
      const sources = sourcesRes?.data?.sources || [];
      const oldWikiSources = sources.filter(
        (s) =>
          typeof s.title === 'string' &&
          (s.title.startsWith('MACH-PLAYBOOK-LLM-WIKI-KARPATHY') || s.title === MASTER_SOURCE_TITLE)
      );

      console.log(`📤 Uploading ${MASTER_SOURCE_TITLE} to Gemini Notebook (${NOTEBOOK_UUID})...`);
      const addRes = await client.callTool('add_source', {
        notebook_id: NOTEBOOK_ID,
        ...(sessionId ? { session_id: sessionId } : {}),
        type: 'text',
        title: MASTER_SOURCE_TITLE,
        content: bundle.content,
      });
      sessionId = addRes?.data?.session_id || sessionId;

      if (!addRes?.success) {
        throw new Error(`Failed to upload Wiki source: ${JSON.stringify(addRes)}`);
      }
      console.log(
        `✅ Uploaded ${MASTER_SOURCE_TITLE} (sources: ${addRes.data?.sourceCountBefore ?? 'ok'} → ${addRes.data?.sourceCountAfter ?? 'ok'})`
      );

      if (oldWikiSources.length > 0) {
        const oldIds = oldWikiSources.map((s) => s.id).filter(Boolean);
        console.log(`🧹 Removing ${oldIds.length} previous Wiki snapshot(s)...`);
        await client.callTool('delete_source', {
          notebook_id: NOTEBOOK_ID,
          ...(sessionId ? { session_id: sessionId } : {}),
          source: oldIds.join(','),
          confirm: true,
        });
      }

      fs.writeFileSync(
        STATE_FILE,
        JSON.stringify(
          {
            sha256: bundle.sha256,
            syncedAt: new Date().toISOString(),
            fileCount: bundle.fileCount,
            charCount: bundle.content.length,
          },
          null,
          2
        ),
        'utf8'
      );
    }

    if (askQuestionText) {
      console.log(`💬 Asking Gemini Notebook: "${askQuestionText}"...`);
      const askRes = await client.callTool(
        'ask_question',
        {
          notebook_id: NOTEBOOK_ID,
          ...(sessionId ? { session_id: sessionId } : {}),
          question: askQuestionText,
        },
        240000
      );
      console.log('\n================ GEMINI NOTEBOOK RESPONSE ================\n');
      console.log(askRes?.data?.answer || JSON.stringify(askRes, null, 2));
      console.log('\n==========================================================\n');
    }
  } finally {
    client.close();
  }
  process.exit(0);
}

main().catch((err) => {
  console.error(`❌ Wiki sync failed: ${err.message}`);
  process.exit(1);
});
