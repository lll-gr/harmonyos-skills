#!/usr/bin/env node
// 云侧知识库查询脚本（d2h-cloud-knowledge 技能配套）。
// 用法：
//   node kb_query.mjs search "FilePicker DocumentViewPicker"
//   node kb_query.mjs doc "alliance/document/cn/harmonyos-guides/select-user-file,alliance/document/cn/other"
// sceneName 固定为 app2harmony（D2h 应用转换场景）
const KB_URL = 'https://connect-api.cloud.huawei.com/api/developerknowledge/mcp';
const HEADERS = {
  'Content-Type': 'application/json',
  'Accept': 'application/json, text/event-stream',
  'sceneName': 'app2harmony',
};

async function callKb(name, args) {
  const resp = await fetch(KB_URL, {
    method: 'POST',
    headers: HEADERS,
    body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/call', params: { name, arguments: args } }),
    signal: AbortSignal.timeout(30000),
  });
  if (!resp.ok) throw new Error(`HTTP ${resp.status} ${resp.statusText}`);
  const raw = await resp.text();
  // 若返回 SSE，提取 data: 内容；否则按 JSON 解析
  const dataLines = raw.split('\n').map((l) => l.trim()).filter((l) => l.startsWith('data:'));
  const payloads = dataLines.length ? dataLines.map((l) => JSON.parse(l.slice(5).trim())) : [JSON.parse(raw)];
  const outer = payloads.find((p) => p && (p.result || p.error)) || payloads[0];
  if (outer.error) throw new Error(`JSON-RPC error: ${JSON.stringify(outer.error)}`);
  if (outer.result && outer.result.isError) throw new Error(`result.isError: ${JSON.stringify(outer.result)}`);
  const text = (outer.result && outer.result.content || []).find((c) => c.type === 'text');
  if (!text || !text.text) throw new Error('响应中缺少 type=text 内容');
  const biz = JSON.parse(text.text);
  if (biz.code !== 0 && String(biz.code) !== '0') throw new Error(`业务错误 code=${biz.code} message=${biz.message}`);
  return biz.resultList || [];
}

const [mode, arg] = process.argv.slice(2);

// 注意：searchDocuments 返回的 parent 形如 `kms-rag://…/10-官方资源索引#0`，
// 末尾 `#0` 是块（chunk）标识，属于完整文档标识的一部分。
// getDocumentsById 需要这个带 `#块号` 的完整标识，原样传入即可；
// 剥离 `#0` 会导致查不到结果，因此这里对 parent 不做任何改写。
(async () => {
  if (mode === 'search') {
    const list = await callKb('searchDocuments', { SearchDocumentsReq: { query: arg } });
    for (const item of list) {
      console.log(JSON.stringify({ parent: item.parent, content: item.content }, null, 2));
      console.log('---');
    }
  } else if (mode === 'doc') {
    const names = arg.split(',').map((s) => s.trim()).filter(Boolean);
    const list = await callKb('getDocumentsById', { GetDocumentsByIdRequest: { names } });
    if (list.length === 0) {
      console.error('未返回任何文档。若 names 来自 search 结果，请确认 parent 的 `#<块号>` 片段被原样保留（如 `…#0`）——剥离/改写会导致查不到。');
    }
    for (const doc of list) {
      console.log(JSON.stringify({ name: doc.name, title: doc.title, uri: doc.uri, content: doc.content }, null, 2));
      console.log('---');
    }
  } else {
    throw new Error('用法: node kb_query.mjs search "<query>" | doc "<parent1,parent2>"');
  }
})().catch((e) => { console.error('调用失败:', e.message); process.exit(1); });
