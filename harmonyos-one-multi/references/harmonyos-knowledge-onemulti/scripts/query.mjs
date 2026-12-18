#!/usr/bin/env node
/**
 * 一多知识库只读 HTTP 客户端，Node.js >= 18，无第三方依赖。
 * 直接 POST tools/call，解析 JSON/SSE 响应；不握手，不修改插件配置或本地文件。
 */
const DEFAULT_URL = 'https://connect-api.cloud.huawei.com/api/developerknowledge/mcp';

/** 校验参数后再连接服务，避免把无效输入发送到远端。 */
function parseArgs(args) {
  const [command, ...values] = args;
  if (command === 'search') {
    const query = values.shift();
    let topK = 8;
    if (values.length) {
      if (values.length !== 2 || values[0] !== '--top-k') throw new Error('search 只接受查询词和可选的 --top-k 数量');
      topK = Number(values[1]);
    }
    if (!query?.trim() || !Number.isInteger(topK) || topK < 1 || topK > 10) throw new Error('请提供查询词，top-k 必须为 1–10 的整数');
    return { name: 'searchDocuments', arguments: { SearchDocumentsReq: { query, topK } } };
  }
  if (command === 'read') {
    if (!values.length || values.length > 10 || values.some(value => !value.trim())) throw new Error('read 需要 1–10 个搜索返回的 parent 原值');
    return { name: 'getDocumentsById', arguments: { GetDocumentsByIdRequest: { names: values } } };
  }
  throw new Error('用法：node query.mjs search "查询词" [--top-k 8]，或 node query.mjs read "parent" ["parent2"]');
}

/** 从普通 JSON 或 SSE 事件中提取本次 JSON-RPC 响应，不把其他通知当结果。 */
function parseResponse(raw, id) {
  const source = raw.trim();
  let messages;
  try {
    messages = [JSON.parse(source)];
  } catch {
    messages = source.replace(/\r\n/g, '\n').split(/\n\n+/).flatMap(event => {
      const data = event.split('\n').filter(line => line.startsWith('data:')).map(line => line.slice(5).trimStart()).join('\n');
      if (!data) return [];
      try { return [JSON.parse(data)]; } catch { return []; }
    });
  }
  const message = messages.find(item => item?.id === id);
  if (!message) throw new Error('服务未返回本次请求对应的 JSON-RPC 结果');
  if (message.error) throw new Error(`JSON-RPC ${message.error.code}: ${message.error.message}`);
  if (!Object.hasOwn(message, 'result')) throw new Error('JSON-RPC 响应缺少 result');
  return message.result;
}

/** SSE 收到对应结果即结束读取，不等待服务器关闭长连接。 */
async function readSseResponse(response, id) {
  if (!response.body) throw new Error('SSE 响应缺少正文');
  const reader = response.body.getReader(), decoder = new TextDecoder();
  let pending = '';
  try {
    while (true) {
      const { done, value } = await reader.read();
      pending = (pending + decoder.decode(value, { stream: !done })).replace(/\r\n/g, '\n');
      let boundary;
      while ((boundary = pending.indexOf('\n\n')) >= 0) {
        const event = pending.slice(0, boundary);
        pending = pending.slice(boundary + 2);
        const data = event.split('\n').filter(line => line.startsWith('data:')).map(line => line.slice(5).trimStart()).join('\n');
        let message;
        try { message = JSON.parse(data); } catch { continue; }
        if (message?.id === id) return parseResponse(data, id);
      }
      if (done) return parseResponse(pending, id);
    }
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}

/** 兼容 MCP structuredContent 与 text 内嵌业务 JSON，保留所有匹配结果和正文。 */
function businessResult(result) {
  if (result?.isError) throw new Error('MCP 查询工具返回错误：' + result.content?.filter(item => item.type === 'text').map(item => item.text).join('\n'));
  let data = result?.structuredContent;
  if (!data) {
    for (const item of result?.content ?? []) {
      if (item.type !== 'text') continue;
      try { data = JSON.parse(item.text); break; } catch { /* 非业务 JSON 的提示文本不作为查询结果。 */ }
    }
  }
  if (!data || ![0, '0'].includes(data.code) || !Array.isArray(data.resultList)) throw new Error(`知识服务返回异常：${data?.message ?? '缺少 code=0 或 resultList'}`);
  return data;
}

async function main() {
  const args = process.argv.slice(2);
  if (args.length === 1 && ['--help', '-h'].includes(args[0])) {
    console.log('node query.mjs search "查询词" [--top-k 8]\nnode query.mjs read "parent" ["parent2"]\n可选环境变量：HARMONYOS_KNOWLEDGE_URL（完整 MCP 地址）；场景固定 one-multi。');
    return;
  }
  const params = parseArgs(args);
  if (typeof fetch !== 'function') throw new Error('请使用 Node.js 18 或以上版本');
  const url = new URL(process.env.HARMONYOS_KNOWLEDGE_URL || DEFAULT_URL);
  if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password) throw new Error('服务地址必须为不含账号密码的 HTTP/HTTPS URL');
  const headers = {
    'Content-Type': 'application/json',
    Accept: 'application/json, text/event-stream',
    'x-gray-flag': '1',
    sceneName: 'one-multi',
  };

  /** 单次请求最多等待30秒；不握手、不维护会话，不关闭 TLS 校验或重试其他场景。 */
  async function post(body) {
    const response = await fetch(url, { method: 'POST', headers, body: JSON.stringify(body), redirect: 'error', signal: AbortSignal.timeout(30_000) });
    if (!response.ok) throw new Error(`HTTP ${response.status}: ${(await response.text()).slice(0, 400)}`);
    if (response.headers.get('content-type')?.includes('text/event-stream')) return readSseResponse(response, body.id);
    return parseResponse(await response.text(), body.id);
  }

  const result = await post({ jsonrpc: '2.0', id: 1, method: 'tools/call', params });
  console.log(JSON.stringify(businessResult(result), null, 2));
}

main().catch(error => {
  console.error(JSON.stringify({ error: error.message, cause: error.cause?.message ?? error.cause?.code }));
  process.exitCode = 1;
});
