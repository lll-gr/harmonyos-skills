#!/usr/bin/env python3
"""Exercise a generated offline UTG in a local Chromium browser; no devices."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--html', required=True, type=Path)
    parser.add_argument('--browser', required=True, type=Path)
    args = parser.parse_args()
    original = args.html.read_bytes()
    html = original.decode('utf-8')
    # Add a test-only self-edge to the in-memory visualization, leaving facts intact.
    html = html.replace('const REVIEW =', "GRAPH.links.push({...GRAPH.links[0], id:'visual-self-loop', source:GRAPH.nodes[1].id, target:GRAPH.nodes[1].id});\nconst REVIEW =", 1)
    probe = r"""<script>
setTimeout(() => {
  const checks = {};
  const links = [...document.querySelectorAll('path.link')];
  checks.distinctPaths = links.length > 1 && new Set(links.map(link => link.getAttribute('d'))).size === links.length;
  checks.selfLoop = links.some(link => link.getAttribute('d').includes(' C'));
  checks.logicalEntry = document.getElementById('legend-items').textContent.includes('逻辑入口');
  document.querySelector('path.link-hit').dispatchEvent(new MouseEvent('click', {bubbles:true}));
  checks.edgeDetail = document.getElementById('detail-content').style.display !== 'none';
  checks.edgeEvidence = document.getElementById('detail-content').textContent.includes('appgraph');
  const filter = document.getElementById('source-filter');
  for (const source of ['ai-source-review', 'appgraph']) {
    filter.value = source; filter.dispatchEvent(new Event('change'));
    checks[source] = [...document.querySelectorAll('g.node')].every(node =>
      (node.style.display !== 'none') === (node.__data__.provenance === source));
  }
  const result = document.createElement('pre'); result.id='utg-qa-result'; result.textContent=JSON.stringify(checks); document.body.appendChild(result);
}, 1500);
</script>"""
    html = html.replace('</body>', probe + '</body>', 1)
    with tempfile.TemporaryDirectory(prefix='d2h-offline-html-') as directory:
        folder = Path(directory).resolve()
        test_html = folder / 'utg.html'
        test_html.write_text(html, encoding='utf-8')
        result = subprocess.run([str(args.browser.resolve()), '--headless', '--disable-gpu',
            '--no-first-run', '--no-default-browser-check', '--disable-background-networking',
            '--disable-component-update', '--disable-extensions', '--proxy-server=127.0.0.1:9',
            f'--user-data-dir={folder / "profile"}', '--virtual-time-budget=2500',
            '--dump-dom', test_html.as_uri()], capture_output=True, timeout=45, check=True)
        match = re.search(r'<pre id="utg-qa-result">(.*?)</pre>', result.stdout.decode('utf-8', errors='replace'))
        if not match:
            raise AssertionError('Offline renderer or browser probe did not execute')
        checks = json.loads(match.group(1))
        if not all(checks.values()):
            raise AssertionError(checks)
    assert args.html.read_bytes() == original, 'Browser verification must not alter the input HTML'
    print(json.dumps({'status': 'passed', 'checks': checks}, ensure_ascii=False))


if __name__ == '__main__':
    main()
