"""Explicit local AppGraph CLI -> UTG integration; never clones or updates repositories."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--appgraph-repo', required=True, type=Path)
    args = parser.parse_args()
    repo = args.appgraph_repo.resolve()
    cli = repo / 'dist/appgraph/cli.js'
    fixture = repo / '__tests__/appgraph/interaction-fixtures'
    if not cli.is_file() or not fixture.is_dir():
        raise RuntimeError('explicit AppGraph checkout must be built and contain the alignment fixture')
    commit = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
    generate = Path(__file__).resolve().parents[1] / 'scripts/generate.py'
    with tempfile.TemporaryDirectory(prefix='d2h-produced-fixture-') as temporary:
        folder = Path(temporary)
        source = folder / 'interaction-fixtures'
        shutil.copytree(fixture, source, ignore=shutil.ignore_patterns('.codegraph*', '.migration', '.appgraph', 'build'))
        source_files = [p for p in source.rglob('*') if p.is_file()]
        source_before = {str(p.relative_to(source)): sha(p) for p in source_files}
        graph_file = folder / 'app-graph.json'
        workspace = folder / 'utg'
        build = ['node', str(cli), 'build', str(source), '--platform', 'android', '--out', str(graph_file)]
        subprocess.run(build, cwd=repo, check=True, capture_output=True)
        graph_before = sha(graph_file)
        graph = json.loads(graph_file.read_text(encoding='utf-8'))
        interaction = graph['interactionGraph']
        assert len(interaction['surfaces']) == 4, 'coarse/fine Activity and Compose identities must align'
        navigation = [t for t in interaction['transitions'] if t['operation'] == 'navigate' and t['resolution'] == 'resolved']
        assert len(navigation) == 2, 'two controls must retain two transitions without duplicate trace edges'
        assert len({t['actionRef'] for t in navigation}) == 2
        assert any(t['operation'] == 'back' and t['target']['kind'] == 'back' for t in interaction['transitions'])
        assert any(t['operation'] == 'navhost-start' for t in interaction['transitions'])
        command = [sys.executable, str(generate), '--project-root', str(source), '--appgraph', str(graph_file), '--workspace', str(workspace)]
        subprocess.run(command, check=True, capture_output=True)
        outputs = {p.name: sha(p) for p in workspace.iterdir() if p.is_file()}
        subprocess.run(command + ['--force'], check=True, capture_output=True)
        assert outputs == {p.name: sha(p) for p in workspace.iterdir() if p.is_file()}, 'derived outputs must be byte deterministic'
        assert sha(graph_file) == graph_before, 'UTG must not modify AppGraph input'
        assert source_before == {str(p.relative_to(source)): sha(p) for p in source_files}, 'source files must remain unchanged'
        utg = json.loads((workspace / 'utg.json').read_text(encoding='utf-8'))
        plan = json.loads((workspace / 'page.json').read_text(encoding='utf-8'))
        assert utg['graph']['root'] == 'utg:entry-root'
        assert len(utg['nodes']) == 5 and len(utg['links']) == 5
        assert all(link.get('id') and link['status'] == 'static-only' for link in utg['links'])
        assert plan['summary']['capture_planned'] == 0, 'missing arrival/selectors cannot become executable'
        capture = generate.parents[2] / 'd2h-utg-ai-generate/scripts/capture_from_page_json.ts'
        dry_run = subprocess.run(['node', str(capture), '--page-json', str(workspace / 'page.json'),
                                  '--output-workspace', str(folder / 'captures'), '--dry-run'],
                                 check=True, capture_output=True, text=True)
        assert not (folder / 'captures').exists(), 'dry-run must not create runtime artifacts'
        preview = json.loads(dry_run.stdout)
        assert preview['selected_count'] == 0 and preview['nodes'] == [], 'capture CLI must agree on the non-executable plan'
        assert 'boundary_transitions' in (workspace / 'utg.html').read_text(encoding='utf-8')
        subprocess.run(build, cwd=repo, check=True, capture_output=True)
        assert sha(graph_file) == graph_before, 'AppGraph repeated analysis must be deterministic'
        # Coordinate-only edits must not change the interaction identity sets.
        main_source = source / 'app/src/main/java/fixture/alignment/MainActivity.kt'
        main_source.write_text('\n\n' + main_source.read_text(encoding='utf-8'), encoding='utf-8')
        subprocess.run(build, cwd=repo, check=True, capture_output=True)
        moved = json.loads(graph_file.read_text(encoding='utf-8'))['interactionGraph']
        for collection in ('surfaces', 'controlBindings', 'entries', 'transitions'):
            assert {o['id'] for o in interaction[collection]} == {o['id'] for o in moved[collection]}, json.dumps({
                'collection': collection, 'before': interaction[collection], 'after': moved[collection],
                'original_screens': [(n['id'], n.get('attrs')) for n in graph['nodes'] if n['kind'] == 'Screen'],
                'changed_screens': [(n['id'], n.get('attrs')) for n in json.loads(graph_file.read_text(encoding='utf-8'))['nodes'] if n['kind'] == 'Screen'],
            })

        # Prove AST branch facts survive rule execution, lifting and the UTG consumer.
        guarded_source = main_source.read_text(encoding='utf-8').replace(
            'onClick = { nav.navigate("details") }', 'onClick = { if (allowed) nav.navigate("details") }', 1)
        main_source.write_text(guarded_source, encoding='utf-8')
        subprocess.run(build, cwd=repo, check=True, capture_output=True)
        guarded_graph = json.loads(graph_file.read_text(encoding='utf-8'))['interactionGraph']
        guarded_navigation = [t for t in guarded_graph['transitions']
                              if t['operation'] == 'navigate' and t['resolution'] == 'resolved']
        assert len(guarded_navigation) == 2, 'guard reconciliation cannot duplicate or erase navigation facts'
        assert any(t['conditions'] and t['conditions'][0]['expression'] == 'allowed' for t in guarded_navigation)
        guarded_workspace = folder / 'utg-guarded'
        guarded_command = [sys.executable, str(generate), '--project-root', str(source), '--appgraph', str(graph_file), '--workspace', str(guarded_workspace)]
        subprocess.run(guarded_command, check=True, capture_output=True)
        guarded_utg = json.loads((guarded_workspace / 'utg.json').read_text(encoding='utf-8'))
        assert any(link.get('guard', {}).get('text') == '(allowed)' for link in guarded_utg['links'] if link.get('guard'))

        # Source-derived overlay facts must become actual interaction and UTG edges.
        overlay_source = guarded_source.replace('import androidx.compose.material3.Button',
            'import androidx.compose.material3.Button\nimport androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.ModalBottomSheet')
        overlay_source = overlay_source.replace('@Composable fun HomePage(nav: NavController) {',
            '@Composable fun HomePage(nav: NavController) {\n'
            '  Button(onClick = { if (allowed) uiState = uiState.copy(showDialog = true) }) {}\n'
            '  Button(onClick = { uiState = uiState.copy(showSheet = true) }) {}\n'
            '  if (uiState.showDialog) ConfirmDialog()\n'
            '  if (uiState.showSheet) DetailsBottomSheet()')
        overlay_source += '\n@Composable fun ConfirmDialog() { AlertDialog(onDismissRequest = {}, confirmButton = {}) }\n'
        overlay_source += '@Composable fun DetailsBottomSheet() { ModalBottomSheet(onDismissRequest = {}) {} }\n'
        main_source.write_text(overlay_source, encoding='utf-8')
        subprocess.run(build, cwd=repo, check=True, capture_output=True)
        overlay_graph = json.loads(graph_file.read_text(encoding='utf-8'))['interactionGraph']
        shown = [t for t in overlay_graph['transitions'] if t['operation'] == 'show' and t['resolution'] == 'resolved']
        overlay_kinds = {surface['id']: surface['kind'] for surface in overlay_graph['surfaces']}
        assert {'dialog', 'bottom-sheet'} <= {overlay_kinds[t['target']['surfaceId']] for t in shown}
        assert any(t['conditions'] and t['conditions'][0]['expression'] == 'allowed' for t in shown)
        overlay_workspace = folder / 'utg-overlays'
        subprocess.run([sys.executable, str(generate), '--project-root', str(source), '--appgraph', str(graph_file),
                        '--workspace', str(overlay_workspace)], check=True, capture_output=True)
        overlay_utg = json.loads((overlay_workspace / 'utg.json').read_text(encoding='utf-8'))
        assert {t['id'] for t in shown} <= {link['id'] for link in overlay_utg['links']}
        main_source.write_text('\n\n' + overlay_source, encoding='utf-8')
        subprocess.run(build, cwd=repo, check=True, capture_output=True)
        moved_overlays = json.loads(graph_file.read_text(encoding='utf-8'))['interactionGraph']
        for collection in ('surfaces', 'controlBindings', 'entries', 'transitions'):
            assert {fact['id'] for fact in overlay_graph[collection]} == {fact['id'] for fact in moved_overlays[collection]}, collection + ' overlay coordinate stability'
        print(json.dumps({'status': 'passed', 'appgraph_commit': commit, 'appgraph_input_sha256': graph_before,
                          'surfaces': 4, 'parallel_navigation': 2, 'utg_nodes': 5, 'utg_edges': 5,
                          'deterministic': True, 'readonly': True, 'coordinate_stability': True, 'guarded_navigation': True, 'overlay_projection': True}))


if __name__ == '__main__':
    main()
