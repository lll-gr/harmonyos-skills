"""Independent, read-only source coverage checks for architecture planning.

Literal Gradle declarations are facts about source text, not an evaluated Gradle
model. UI and import records are review candidates, never inferred business pages.
No Gradle process, network service or external parser is required.
"""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path, PurePosixPath
import json
import re
import xml.etree.ElementTree as ET
import zipfile

CODE_SUFFIXES = {".kt", ".java", ".aidl", ".proto", ".c", ".cpp", ".cc", ".h", ".hpp", ".sq", ".sql"}
IDENTIFIER = re.compile(r"[A-Za-z_$][\w$]*")
ANDROID = "{http://schemas.android.com/apk/res/android}"
TOOLS = "{http://schemas.android.com/tools}"


def parser_stamp():
    """Invalidate cached facts when this local parser file changes, without hashes."""
    stat = Path(__file__).stat()
    return {"size": stat.st_size, "mtimeNs": stat.st_mtime_ns}


def tokens(source):
    """Small lexer: strings remain tokens; comments never become declarations."""
    result, pos, line = [], 0, 1
    while pos < len(source):
        start, start_line = pos, line
        if source[pos].isspace():
            pos += 1
            line += source[start] == "\n"
            continue
        if source.startswith("//", pos):
            pos = source.find("\n", pos)
            if pos < 0:
                break
            continue
        if source.startswith("/*", pos):
            depth, pos = 1, pos + 2
            while pos < len(source) and depth:
                if source.startswith("/*", pos):
                    depth, pos = depth + 1, pos + 2
                elif source.startswith("*/", pos):
                    depth, pos = depth - 1, pos + 2
                else:
                    line += source[pos] == "\n"
                    pos += 1
            continue
        if source[pos] in "\"'":
            quote = source[pos] * (3 if source.startswith(source[pos] * 3, pos) else 1)
            pos += len(quote)
            while pos < len(source) and not source.startswith(quote, pos):
                if source[pos] == "\\":
                    pos += 2
                else:
                    pos += 1
            pos = min(pos + len(quote), len(source))
            value = source[start + len(quote):pos - len(quote)]
            result.append(("string", value, start_line, start))
            line += source[start:pos].count("\n")
        else:
            match = IDENTIFIER.match(source, pos)
            if match:
                pos += len(match[0])
                result.append(("id", match[0], start_line, start))
            else:
                pos += 1
                result.append(("punct", source[start], start_line, start))
    return result


def calls(ts, name):
    for index, token in enumerate(ts):
        if token[:2] != ("id", name) or index + 1 == len(ts):
            continue
        end = index + 1
        if ts[end][1] == "(":
            depth, end = 1, end + 1
            while end < len(ts) and depth:
                if ts[end][0] == "punct":
                    depth += (ts[end][1] == "(") - (ts[end][1] == ")")
                end += 1
            yield index, end, ts[index + 2:end - 1]
        else:  # Groovy include ':app', ':lib'
            while end < len(ts) and ts[end][2] == token[2]:
                end += 1
            yield index, end, ts[index + 1:end]


def literal(argument):
    return argument[1] if argument[0] == "string" and "$" not in argument[1] else None


def is_under(file, scope):
    # Inputs are repository-relative POSIX paths. Avoid constructing Path objects
    # for every file/scope pair in the coverage and cross-import checks.
    return scope in ("", ".") or file == scope or file.startswith(scope.rstrip("/") + "/")


def main_source(path):
    parts = PurePosixPath(path).parts
    return any(parts[i] == "src" and not re.fullmatch(r"(?i)(?:debug|test.*|androidTest.*|.*(?:UnitTest|AndroidTest))", parts[i + 1])
               for i in range(len(parts) - 1))


def inspect_elf(header):
    if len(header) < 20 or header[:4] != b"\x7fELF":
        return {"format": "not-ELF-or-truncated", "abi": "unknown"}
    machine = int.from_bytes(header[18:20], "little" if header[5] == 1 else "big")
    return {"format": "ELF", "bits": {1: 32, 2: 64}.get(header[4]), "machine": machine,
            "abi": {3: "x86", 40: "arm-32-bit-family", 62: "x86_64", 183: "arm64-v8a"}.get(machine, "unknown")}


def inspect_technology(root, ordinary, read=None, token_for=None):
    libraries, units, jni, native_builds, processes = [], {}, [], [], []
    frameworks = {name: {"status": "no-source-evidence", "evidence": []} for name in ("reactNative", "flutter")}
    archives, diagnostics = [], []

    def evidence(file, signal, line=1):
        return {"file": file, "line": line, "signal": signal}

    def framework(name, file, signal, line=1):
        frameworks[name]["status"] = "evidence-found"
        frameworks[name]["evidence"].append(evidence(file, signal, line))

    for file in sorted(ordinary):
        path = root / file
        name = PurePosixPath(file).name
        if file.endswith(".so"):
            with path.open("rb") as handle:
                header = handle.read(64)
            lib = {"path": file, "elf": inspect_elf(header)}
            libraries.append(lib)
            units["library:" + file] = {"id": "library:" + file, "kind": "shared-library", "file": file}
            if name == "libflutter.so":
                framework("flutter", file, "bundled Flutter runtime binary")
            if name in ("libreactnative.so", "libreactnativejni.so", "libhermes.so"):
                framework("reactNative", file, "React Native/runtime binary footprint; runtime use still requires review")
        if file.endswith((".aar", ".apk", ".aab", ".jar")):
            try:
                with zipfile.ZipFile(path) as archive:
                    entries = sorted(item for item in archive.namelist() if item.endswith(".so"))
                    archives.append({"path": file, "nativeEntries": entries})
                    for entry in entries:
                        with archive.open(entry) as handle:
                            header = handle.read(64)
                        ident = file + "!" + entry
                        libraries.append({"path": ident, "elf": inspect_elf(header)})
                        units["library:" + ident] = {"id": "library:" + ident, "kind": "archive-shared-library", "file": file, "entry": entry}
                        if PurePosixPath(entry).name == "libflutter.so":
                            framework("flutter", file, "bundled archive contains " + entry)
                        if PurePosixPath(entry).name in ("libreactnative.so", "libreactnativejni.so", "libhermes.so"):
                            framework("reactNative", file, "bundled archive runtime footprint: " + entry)
            except (zipfile.BadZipFile, OSError, RuntimeError) as exc:
                diagnostics.append({"kind": "archive-unreadable", "file": file, "message": str(exc)})
        text_input = file.endswith((".kt", ".java", ".gradle", ".gradle.kts", ".js", ".jsx", ".ts", ".tsx", ".dart")) or name in ("package.json", "pubspec.yaml", "CMakeLists.txt", "Android.mk", "Application.mk", ".flutter-plugins-dependencies")
        if not text_input:
            continue
        source = read(file) if read else path.read_text(encoding="utf-8-sig", errors="replace")
        if name == "package.json":
            try:
                package = json.loads(source)
                if any("react-native" in package.get(key, {}) for key in ("dependencies", "devDependencies", "peerDependencies")):
                    framework("reactNative", file, "package manifest declares react-native; verify the Android app consumes this package")
            except ValueError:
                diagnostics.append({"kind": "package-json-unreadable", "file": file, "message": "Cannot parse package manifest"})
        if name == "pubspec.yaml" and re.search(r"(?m)^\s*flutter\s*:\s*\n\s+sdk\s*:\s*flutter\b", source):
            framework("flutter", file, "pubspec declares the Flutter SDK")
        ts = token_for(file) if token_for else tokens(source)
        code = " ".join(t[1] for t in ts if t[0] != "string")
        if file.endswith((".java", ".kt")):
            if re.search(r"\bcom\s*\.\s*facebook\s*\.\s*react\b", code):
                framework("reactNative", file, "Android source imports/references React Native classes")
            if re.search(r"\bio\s*\.\s*flutter\b", code):
                framework("flutter", file, "Android source imports/references Flutter classes")
            native_tokens = [t for i, t in enumerate(ts) if (file.endswith(".java") and t[:2] == ("id", "native")) or
                             (t[:2] == ("id", "external") and i + 1 < len(ts) and ts[i + 1][1] == "fun")]
            loads = []
            for method in ("loadLibrary", "load"):
                for i, end, args in calls(ts, method):
                    if i >= 2 and ts[i - 2][1] in ("System", "Runtime"):
                        loads.append({"library": literal(args[0]) if args else None, "method": method,
                                      "evidence": evidence(file, "JNI library loader", ts[i][2])})
            if native_tokens or loads:
                jni.append({"file": file, "declarationLines": sorted({t[2] for t in native_tokens}), "loads": loads})
                units["jni:" + file] = {"id": "jni:" + file, "kind": "jni-boundary", "file": file}
            process_api = re.search(r"\bRuntime\s*\.\s*getRuntime\s*\(\s*\)\s*\.\s*exec\s*\(|\bProcessBuilder\s*\(", code)
            binary_hints = sorted({t[1] for t in ts if t[0] == "string" and re.search(r"\.(?:so|exe)$", t[1])})
            if process_api and (binary_hints or any(t[:2] == ("id", "nativeLibraryDir") for t in ts)):
                process_line = next(t[2] for t in ts if t[0] == "id" and t[1] in ("exec", "ProcessBuilder"))
                processes.append({"file": file, "binaryHints": binary_hints, "mode": "process-execution",
                                  "evidence": evidence(file, "Native binary is launched as a process, not established as JNI", process_line)})
                units["process:" + file] = {"id": "process:" + file, "kind": "native-process-boundary", "file": file}
        if name in ("CMakeLists.txt", "Android.mk", "Application.mk") or (file.endswith((".gradle", ".gradle.kts")) and any(t[1] in ("externalNativeBuild", "ndkBuild", "cmake") for t in ts if t[0] == "id")):
            native_builds.append(evidence(file, "native build configuration"))
            units["native-build:" + file] = {"id": "native-build:" + file, "kind": "native-build", "file": file}
        if file.endswith((".gradle", ".gradle.kts")):
            strings = [t[1] for call in ("id", "apply", "includeBuild", "implementation", "api", "classpath", "runtimeOnly")
                       for _, _, args in calls(ts, call) for t in args if t[0] == "string"]
            if any("react-native" in s or "com.facebook.react" in s for s in strings):
                framework("reactNative", file, "Gradle declares a React Native plugin/runtime integration")
            if any("flutter.gradle" in s or "include_flutter" in s or "dev.flutter" in s for s in strings):
                framework("flutter", file, "Gradle declares a Flutter integration")
    return {"nativeLibraries": libraries, "nativeBuildFiles": native_builds, "jniBoundaries": jni, "nativeProcessBoundaries": processes,
            "nativeUnits": [units[k] for k in sorted(units)], "bundledArchives": archives, **frameworks,
            "hybridSourceFiles": [file for file in sorted(ordinary) if file.endswith((".js", ".jsx", ".ts", ".tsx", ".dart"))
                                  and not file.endswith((".gradle.kts", ".d.ts"))],
            "diagnostics": diagnostics, "runtimeVerified": False,
            "limits": ["Only repository files and bundled archives are inspected; downloaded Maven/Gradle dependencies may contain additional native code.",
                       "Framework evidence indicates a repository dependency/integration/footprint, not verified runtime use.",
                       "ELF ABI describes the Android binary; it does not establish HarmonyOS binary compatibility."]}


def build_baseline(root, files):
    ordinary = {f["path"]: f for f in files if f.get("kind") != "symlink"}
    diagnostics, modules, dependencies, surfaces = [], {}, [], []
    settings = next((p for p in ("settings.gradle.kts", "settings.gradle") if p in ordinary), None)

    text_cache, token_cache = {}, {}

    def ref(file, line=1):
        return {"file": file, "line": line}

    def read(file):
        if file not in text_cache:
            text_cache[file] = (root / file).read_text(encoding="utf-8-sig", errors="replace")
        return text_cache[file]

    def lex(file):
        if file not in token_cache:
            token_cache[file] = tokens(read(file))
        return token_cache[file]

    if settings:
        ts = lex(settings)
        for index, end, args in calls(ts, "include"):
            ids = [literal(t) for t in args if t[0] == "string"]
            if not ids or any(t[0] == "id" for t in args):
                diagnostics.append({"kind": "dynamic-settings", "evidence": ref(settings, ts[index][2]),
                                    "message": "include expression needs an evaluated model or manual source resolution"})
            for ident in ids:
                if ident and re.fullmatch(r":[\w:-]+", ident):
                    modules[ident] = {"id": ident, "path": ident[1:].replace(":", "/"), "kind": "project", "evidence": ref(settings, ts[index][2])}
        for index, end, args in calls(ts, "project"):
            if len(args) != 1 or not literal(args[0]):
                continue
            suffix = [t[1] for t in ts[end:end + 5]]
            if suffix == [".", "projectDir", "=", "file", "("]:
                location = ts[end + 5] if end + 5 < len(ts) else None
                ident = literal(args[0])
                if ident in modules and location and literal(location):
                    modules[ident]["path"] = literal(location).replace("\\", "/")
        for index, end, args in calls(ts, "includeBuild"):
            if args and literal(args[0]):
                location = literal(args[0]).replace("\\", "/")
                ident = ":" + PurePosixPath(location).name
                if ident in modules:
                    diagnostics.append({"kind": "included-build-id-collision", "evidence": ref(settings, ts[index][2]), "message": location})
                else:
                    modules[ident] = {"id": ident, "path": location, "kind": "included-build", "evidence": ref(settings, ts[index][2])}
            else:
                diagnostics.append({"kind": "dynamic-included-build", "evidence": ref(settings, ts[index][2]), "message": "includeBuild path is not literal"})
    else:
        modules[":app"] = {"id": ":app", "path": ".", "kind": "project", "evidence": None}
        diagnostics.append({"kind": "missing-settings", "message": "module boundaries require manual resolution"})

    def camel(value):
        value = re.sub(r"[-_](\w)", lambda match: match[1].upper(), value)
        return value[:1].lower() + value[1:]

    aliases = defaultdict(list)
    for ident in modules:
        aliases[".".join(camel(part) for part in ident[1:].split(":"))].append(ident)
    source_records = []
    source_tokens = {}
    production_files = [file for file in ordinary if PurePosixPath(file).suffix in CODE_SUFFIXES and main_source(file)]
    for ident, mod in sorted(modules.items()):
        if mod["kind"] == "included-build":
            continue
        build = next((f"{mod['path']}/{name}".removeprefix("./") for name in ("build.gradle.kts", "build.gradle")
                      if f"{mod['path']}/{name}".removeprefix("./") in ordinary), None)
        if not build:
            diagnostics.append({"kind": "missing-module-build", "module": ident, "message": mod["path"]})
            continue
        mod["buildFile"] = build
        build_text, ts = read(build), lex(build)
        for index, token in enumerate(ts):
            if token[0] != "id" or not re.fullmatch(r"(?i)(?:\w*implementation|\w*api|\w*compileonly|\w*runtimeonly|compile)", token[1]):
                continue
            invocation = next(calls(ts[index:], token[1]), None)
            if not invocation:
                continue
            args, targets = invocation[2], []
            for _, _, pargs in calls(args, "project"):
                literals = [literal(t) for t in pargs if t[0] == "string"]
                target = next((v for v in literals if v and v.startswith(":")), None)
                if target:
                    targets.append(target)
                else:
                    diagnostics.append({"kind": "dynamic-project-dependency", "evidence": ref(build, token[2]), "message": token[1]})
            for offset, part in enumerate(args):
                if part[:2] == ("id", "projects") and offset + 2 < len(args) and args[offset + 1][1] == ".":
                    end, names = offset + 2, []
                    while end < len(args) and args[end][0] == "id":
                        names.append(args[end][1])
                        if end + 1 >= len(args) or args[end + 1][1] != ".":
                            break
                        end += 2
                    matches = aliases.get(".".join(names), [])
                    if len(matches) == 1:
                        targets.append(matches[0])
                    else:
                        diagnostics.append({"kind": "unresolved-project-accessor", "evidence": ref(build, token[2]), "message": ".".join(names)})
            conf = token[1]
            scope = "test" if "test" in conf.lower() else "debug" if conf.lower().startswith("debug") else "main"
            for target in sorted(set(targets)):
                dependencies.append({"from": ident, "to": target, "configuration": conf, "scope": scope, "evidence": ref(build, token[2])})
        namespace = re.search(r'\bnamespace\s*(?:=\s*)?["\']([^"\']+)', build_text)
        mod["namespace"] = namespace[1] if namespace else ""
        for file in production_files:
            if is_under(file, mod["path"]):
                source_records.append({"file": file, "moduleId": ident})

    class_files = defaultdict(list)
    for record in source_records:
        file = record["file"]
        if not file.endswith((".kt", ".java")):
            continue
        source = read(file)
        ts = lex(file)
        source_tokens[file] = ts
        # Only declaration tokens contribute classes; comments/string markers do not.
        package = re.search(r"(?m)^\s*package\s+([\w.]+)", source)
        if package:
            for i, token in enumerate(ts[:-1]):
                if token[1] in ("class", "object", "interface") and ts[i + 1][0] == "id":
                    class_files[package[1] + "." + ts[i + 1][1]].append(file)
                    if token[1] == "class":
                        header = ts[i + 2:i + 120]
                        # Explicit superclass syntax is review evidence. A class
                        # merely named FooFragment is not enough to create a page.
                        nesting = 0
                        for offset, item in enumerate(header[:-1]):
                            if item[0] == "punct" and item[1] in ("(", "<"):
                                nesting += 1
                            elif item[0] == "punct" and item[1] in (")", ">"):
                                nesting = max(0, nesting - 1)
                            if nesting:
                                continue
                            if item[:2] in (("punct", "{"), ("punct", "=")):
                                break
                            if item[0] == "id" and item[1] in ("class", "object", "interface", "fun", "val", "var", "package", "import"):
                                # A Kotlin declaration can end without a body;
                                # do not borrow the next declaration's superclass.
                                break
                            if item[1] in (":", "extends") and header[offset + 1][0] == "id":
                                base = header[offset + 1][1]
                                end = offset + 2
                                while end + 1 < len(header) and header[end][1] == "." and header[end + 1][0] == "id":
                                    base = header[end + 1][1]
                                    end += 2
                                if base.endswith("Fragment") or base.endswith("FragmentCompat"):
                                    name = ts[i + 1][1]
                                    surfaces.append({"id": "fragment:" + file + ":" + name,
                                                     "kind": "fragment-candidate", "name": name,
                                                     "moduleId": record["moduleId"], "sourceFiles": [file],
                                                     "evidence": ref(file, token[2])})
                                break
        for i, token in enumerate(ts[:-1]):
            if token[:2] == ("id", "fun") and ts[i + 1][0] == "id" and re.search(r"(?:Screen|Page)$", ts[i + 1][1]):
                preceding = [t[1] for t in ts[max(0, i - 12):i]]
                if "Composable" in preceding and "Preview" not in preceding:
                    name = ts[i + 1][1]
                    surfaces.append({"id": "compose:" + file + ":" + name, "kind": "compose-candidate", "name": name,
                                     "moduleId": record["moduleId"], "sourceFiles": [file], "evidence": ref(file, token[2])})
        for i, end, args in calls(ts, "composable"):
            if i + 1 >= len(ts) or ts[i + 1][1] != "(":
                continue
            name = "".join(('"' + t[1] + '"') if t[0] == "string" else t[1] for t in args)
            surfaces.append({"id": "route:" + file + ":" + name, "kind": "navigation-candidate", "name": name,
                             "moduleId": record["moduleId"], "sourceFiles": [file], "evidence": ref(file, ts[i][2])})
    for file in sorted(ordinary):
        if "/res/navigation/" in file and file.endswith(".xml") and main_source(file):
            owner = next((m for m in sorted(modules.values(), key=lambda m: -len(m["path"])) if is_under(file, m["path"])), None)
            if owner:
                try:
                    navigation = ET.fromstring(read(file))
                    for element in navigation.iter():
                        if element.tag in ("fragment", "dialog", "activity") and element.get(ANDROID + "name"):
                            name = element.get(ANDROID + "name")
                            if name.startswith("."):
                                name = owner.get("namespace", "") + name
                            elif "." not in name and owner.get("namespace"):
                                name = owner["namespace"] + "." + name
                            surfaces.append({"id": "xml-navigation:" + file + ":" + name,
                                             "kind": "xml-navigation-candidate", "name": name,
                                             "moduleId": owner["id"], "sourceFiles": sorted(set(class_files.get(name, []))),
                                             "evidence": ref(file)})
                except ET.ParseError as exc:
                    diagnostics.append({"kind": "navigation-xml-parse", "evidence": ref(file), "message": str(exc)})
        if not file.endswith("AndroidManifest.xml") or not main_source(file):
            continue
        owner = next((m for m in sorted(modules.values(), key=lambda m: -len(m["path"])) if is_under(file, m["path"])), None)
        if not owner or owner["kind"] == "included-build":
            continue
        try:
            manifest = ET.fromstring(read(file))
        except ET.ParseError as exc:
            diagnostics.append({"kind": "manifest-parse", "evidence": ref(file), "message": str(exc)})
            continue
        for element in manifest.iter():
            if element.tag not in ("activity", "activity-alias", "service", "receiver", "provider") or element.get(TOOLS + "node") in ("remove", "removeAll"):
                continue
            name = element.get(ANDROID + "name", "")
            namespace = manifest.get("package") or owner["namespace"]
            qualified = namespace + name if name.startswith(".") else namespace + "." + name if "." not in name else name
            locations = sorted(set(class_files.get(qualified, [])))
            surfaces.append({"id": "manifest:" + file + ":" + element.tag + ":" + name,
                             "kind": "manifest-" + element.tag, "name": qualified, "moduleId": owner["id"], "sourceFiles": locations,
                             "exported": element.get(ANDROID + "exported"), "enabled": element.get(ANDROID + "enabled"),
                             "actions": sorted({e.get(ANDROID + "name", "") for e in element.iter("action")}),
                             "evidence": ref(file)})
    import_candidates = []
    for file, ts in source_tokens.items():
        for i, token in enumerate(ts):
            if token[:2] != ("id", "import"):
                continue
            parts, end = [], i + 1
            while end < len(ts) and ts[end][2] == token[2] and (ts[end][0] == "id" or ts[end][1] in (".", "*")):
                if ts[end][1] == "as":
                    break
                parts.append(ts[end][1])
                end += 1
            qualified = "".join(parts)
            if qualified in class_files:
                import_candidates.append({"fromFile": file, "toFiles": sorted(set(class_files[qualified])),
                                          "symbol": qualified, "evidence": ref(file, token[2])})
    unique_surfaces = {s["id"]: s for s in surfaces}
    for link in (f for f in files if f.get("kind") == "symlink"):
        if main_source(link["path"]) or PurePosixPath(link["path"]).name in ("settings.gradle", "settings.gradle.kts", "build.gradle", "build.gradle.kts"):
            diagnostics.append({"kind": "source-link-unresolved", "message": "Linked source/build inputs require explicit physical source resolution", "link": link})
    return {"kind": "architecture-source-baseline", "parserStamp": parser_stamp(), "mode": "source-declarations-not-evaluated-build",
            "modules": sorted(modules.values(), key=lambda m: m["id"]),
            "dependencies": sorted(dependencies, key=lambda d: (d["from"], d["to"], d["configuration"])),
            "codeFiles": sorted(source_records, key=lambda r: r["file"]),
            "surfaceCandidates": [unique_surfaces[k] for k in sorted(unique_surfaces)], "diagnostics": diagnostics,
            "importCandidates": import_candidates,
            "technology": inspect_technology(root, ordinary, read, lambda file: token_cache[file] if file in token_cache else tokens(read(file))),
            "sourceSnapshot": {"androidRoot": root.as_posix(), "files": files},
            "links": [f for f in files if f.get("kind") == "symlink"]}


def audit_plan(plan, baseline, inventory_files=None):
    findings = []

    def finding(code, message, severity="error", **details):
        findings.append({"code": code, "severity": severity, "message": message, **details})

    modules = {m["id"]: m for m in plan.get("sourceModules", [])}
    targets = {m["id"]: m for m in plan.get("modules", [])}
    evidence_files = set()
    if inventory_files is not None:
        known_files = {f["path"] for f in inventory_files if f.get("kind") != "symlink"}

        def check_evidence(value):
            if isinstance(value, list):
                for child in value:
                    check_evidence(child)
            elif isinstance(value, dict):
                if isinstance(value.get("file"), str):
                    evidence_files.add(value["file"])
                    if value["file"] not in known_files:
                        finding("source-evidence-missing", "Evidence file is absent from the source inventory", file=value["file"])
                for child in value.values():
                    check_evidence(child)
        check_evidence(plan)
    excluded = {m["source"] for m in plan.get("excludedModules", [])}
    for mod in baseline["modules"]:
        if mod["id"] not in modules:
            finding("source-module-missing", "Declared module absent from plan", module=mod)
        elif PurePosixPath(modules[mod["id"]]["path"]) != PurePosixPath(mod["path"]):
            finding("source-module-path", "Plan path disagrees with settings declaration", module=mod)
    planned_dependencies = {(d["from"], d["to"]): d for d in plan.get("sourceDependencies", [])}
    for dep in baseline["dependencies"]:
        if dep["scope"] != "test" and (dep["from"], dep["to"]) not in planned_dependencies:
            finding("source-dependency-missing", "Non-test project dependency absent from plan", dependency=dep)
    mappings = plan.get("mappings", [])

    @lru_cache(maxsize=None)
    def owners(file, sid=None):
        return frozenset(m["target"] for m in mappings if (sid is None or m["source"] == sid)
                         and any(is_under(file, path) for path in m["sourcePaths"]))

    exclusions = plan.get("sourceExclusions", [])
    for entry in exclusions:
        if not entry.get("reason", "").strip() or entry.get("source") not in modules:
            finding("source-exclusion-invalid", "Source exclusion requires a known module and reason", exclusion=entry)
        elif not entry.get("sourcePaths") or any(not is_under(p, modules[entry["source"]]["path"]) for p in entry["sourcePaths"]):
            finding("source-exclusion-scope", "Source exclusions must stay within the named source module", exclusion=entry)
    for record in baseline["codeFiles"]:
        if record["moduleId"] in excluded:
            continue
        owned = owners(record["file"], record["moduleId"])
        omitted = any(e.get("source") == record["moduleId"] and e.get("reason", "").strip()
                      and any(is_under(record["file"], p) for p in e.get("sourcePaths", [])) for e in exclusions)
        if not owned and not omitted:
            finding("source-scope-unmapped", "Production source file has no target ownership", **record)
        elif len(owned) > 1:
            finding("source-scope-overlap", "Source file belongs to multiple target modules; split by symbol or choose one owner",
                    targets=sorted(owned), **record)
    # Imports are review candidates, not proof of reachability. A broad exclusion
    # must still explain references from retained code (e.g. main/test diagnostics).
    incoming = defaultdict(list)
    for candidate in baseline.get("importCandidates", []):
        if not owners(candidate["fromFile"]):
            continue
        for index, exclusion in enumerate(exclusions):
            if any(is_under(file, scope) for file in candidate["toFiles"] for scope in exclusion.get("sourcePaths", [])):
                incoming[index].append(candidate)
    for index, references in incoming.items():
        exclusion = exclusions[index]
        review = exclusion.get("referenceReview", {})
        valid = review.get("strategy") in ("replace", "unreachable") and bool(review.get("reason", "").strip())
        valid = valid and bool(review.get("evidence")) and any(
            ref.get("file") in {r["fromFile"] for r in references} for ref in review.get("evidence", []) if isinstance(ref, dict))
        if review.get("strategy") == "replace":
            valid = valid and review.get("target") in targets
        finding("excluded-source-reference-reviewed" if valid else "excluded-source-referenced",
                "Retained production code imports excluded source; verify caller guards or assign replacement ownership",
                "warning" if valid else "error", sourcePaths=exclusion.get("sourcePaths"),
                sourceImportCount=len(references), examples=references[:4])
    source_pages = {p["id"]: p for p in plan.get("sourcePages", [])}
    code_files = {r["file"] for r in baseline["codeFiles"]}
    reviewed_page_refs = []
    for target in targets.values():
        for page in target.get("pages", []):
            for pid in page.get("sourcePageIds", []):
                source_page = source_pages.get(pid, {})
                for ref in source_page.get("evidence", []):
                    reviewed_page_refs.append(ref)
                    if ref["file"] in code_files and target["id"] not in owners(ref["file"], source_page.get("moduleId")):
                        finding("page-source-scope", "Page evidence lies outside its target module source mapping",
                                pageId=pid, target=target["id"], file=ref["file"])
    for page in plan.get("excludedPages", []):
        reviewed_page_refs.extend(source_pages.get(page["source"], {}).get("evidence", []))
        disposition = page.get("disposition")
        if disposition not in ("embedded", "platform-adapter", "out-of-scope", "deferred"):
            finding("excluded-page-disposition", "An exclusion reason alone does not describe how behavior is retained", pageId=page["source"])
        elif disposition == "deferred":
            finding("deferred-page", "Deferred architecture responsibility is not ready for handoff", pageId=page["source"])
        elif disposition != "out-of-scope" and page.get("target") not in targets:
            finding("excluded-page-target", "Retained behavior needs a concrete target owner", pageId=page["source"])
    decisions = {d.get("surfaceId"): d for d in plan.get("surfaceDecisions", [])}
    if len(decisions) != len(plan.get("surfaceDecisions", [])):
        finding("surface-decision-duplicate", "Multiple decisions refer to the same source surface")
    surface_ids = {s["id"] for s in baseline["surfaceCandidates"]}
    for sid, decision in decisions.items():
        if sid not in surface_ids or not decision.get("reason", "").strip():
            finding("surface-decision-invalid", "Surface decision needs a current candidate id and reason", surfaceId=sid)
        elif decision.get("disposition") not in ("embedded", "platform-adapter", "out-of-scope", "deferred"):
            finding("surface-disposition-invalid", "Unknown surface disposition", surfaceId=sid)
        elif decision["disposition"] == "deferred":
            finding("deferred-surface", "Surface ownership is deferred", surfaceId=sid)
        elif decision["disposition"] != "out-of-scope" and decision.get("target") not in targets:
            finding("surface-target-invalid", "Retained surface needs a target module", surfaceId=sid)
        if decision.get("pageId") and not any(p["id"] == decision["pageId"] for m in targets.values()
                                              if m["id"] == decision.get("target") for p in m.get("pages", [])):
            finding("surface-page-invalid", "Surface page must belong to its target module", surfaceId=sid)
    candidate_files = lambda s: set(s["sourceFiles"]) | {s["evidence"]["file"]}
    candidates_per_file = defaultdict(int)
    for surface in baseline["surfaceCandidates"]:
        for file in candidate_files(surface):
            candidates_per_file[file] += 1

    def page_evidence_covers(surface):
        for ref in reviewed_page_refs:
            if ref["file"] not in candidate_files(surface):
                continue
            if "line" in ref:
                if surface["evidence"]["file"] == ref["file"] and ref["line"] <= surface["evidence"]["line"] <= ref.get("endLine", ref["line"]):
                    return True
            elif candidates_per_file[ref["file"]] == 1:
                return True
        return False

    pending = []
    for surface in baseline["surfaceCandidates"]:
        if surface["moduleId"] in excluded or surface["id"] in decisions:
            continue
        if page_evidence_covers(surface):
            continue
        pending.append(surface)
        finding("surface-unreviewed", "Source entry or navigation candidate has no explicit disposition", surface=surface)
    for diagnostic in baseline["diagnostics"]:
        finding("source-analysis-incomplete", "Static declaration analysis has unresolved input", diagnostic=diagnostic)
    technology = baseline.get("technology", {})
    native_decisions = {d.get("unitId"): d for d in plan.get("nativeDecisions", [])}
    for unit in technology.get("nativeUnits", []):
        decision = native_decisions.get(unit["id"], {})
        if decision.get("strategy") not in ("rebuild", "replace", "retain-interface", "out-of-scope") or not decision.get("reason", "").strip():
            finding("native-unit-unplanned", "Native binary/JNI/build unit needs an architecture owner and migration strategy", unit=unit)
        elif decision["strategy"] != "out-of-scope" and decision.get("target") not in targets:
            finding("native-owner-invalid", "Native unit needs a concrete target module", unit=unit)
    stack_decisions = {d.get("stack"): d for d in plan.get("stackDecisions", [])}
    for stack in ("reactNative", "flutter"):
        if technology.get(stack, {}).get("status") == "evidence-found":
            decision = stack_decisions.get(stack, {})
            if decision.get("strategy") not in ("native-rewrite", "retain-runtime", "out-of-scope") or not decision.get("reason", "").strip():
                finding("hybrid-stack-unplanned", "Hybrid-stack evidence requires an explicit architecture decision", stack=stack, evidence=technology[stack]["evidence"])
            elif decision["strategy"] != "out-of-scope" and decision.get("target") not in targets:
                finding("hybrid-owner-invalid", "Hybrid stack needs a concrete target owner", stack=stack)
    for diagnostic in technology.get("diagnostics", []):
        finding("technology-analysis-incomplete", "Technology scan could not inspect an input", diagnostic=diagnostic)
    for dep in baseline["dependencies"]:
        if dep["scope"] == "debug" and dep["to"] in excluded:
            finding("debug-dependency-excluded", "A debug-only dependency is explicitly excluded; verify selected product/variant scope", "warning", dependency=dep)
    split_imports = {}
    for candidate in baseline.get("importCandidates", []):
        source_owners = owners(candidate["fromFile"])
        destination_owners = set().union(*(owners(f) for f in candidate["toFiles"]))
        if len(source_owners) != 1 or len(destination_owners) != 1:
            continue
        frm, to = next(iter(source_owners)), next(iter(destination_owners))
        if frm == to or frm not in targets or to not in targets or to in targets[frm].get("dependencies", []):
            continue
        key = frm, to
        group = split_imports.setdefault(key, {"from": frm, "to": to, "sourceImportCount": 0, "examples": []})
        group["sourceImportCount"] += 1
        if len(group["examples"]) < 4:
            group["examples"].append(candidate)
    boundary_decisions = {(d.get("from"), d.get("to")): d for d in plan.get("boundaryDecisions", [])}
    if len(boundary_decisions) != len(plan.get("boundaryDecisions", [])):
        finding("boundary-decision-duplicate", "Multiple decisions refer to the same source import boundary")
    for group in split_imports.values():
        decision = boundary_decisions.get((group["from"], group["to"]), {})
        if decision.get("strategy") not in ("dependency-inversion", "shared-contract", "route", "api-reexport", "native-rewrite", "out-of-scope") or not decision.get("reason", "").strip():
            finding("split-boundary-unreviewed", "Source import candidate needs an explicit architecture disposition; candidate is not proof of a runtime dependency", **group)
        else:
            finding("split-import-review", "Source import boundary has an architecture decision; verify it during implementation", "warning", **group)
        if decision.get("contractOwner") and decision["contractOwner"] not in targets:
            finding("boundary-contract-owner", "Shared/inverted contract needs a known module owner", **group)
        if decision.get("strategy") in ("shared-contract", "dependency-inversion"):
            owner = decision.get("contractOwner")
            if owner not in targets or not decision.get("contract", "").strip():
                finding("boundary-contract-missing", "Name the contract responsibility and its owner; a strategy label alone is insufficient", **group)
            elif any(mid != owner and owner not in targets[mid].get("dependencies", []) for mid in (group["from"], group["to"])):
                finding("boundary-contract-dependency", "Both participants need an explicit dependency on the shared/inverted contract owner", **group)
    counts = {"declaredModules": len(baseline["modules"]), "projectDependencies": len(baseline["dependencies"]),
              "nonTestDependencies": sum(d["scope"] != "test" for d in baseline["dependencies"]),
              "testDependencies": sum(d["scope"] == "test" for d in baseline["dependencies"]),
              "productionCodeFiles": sum(r["moduleId"] not in excluded for r in baseline["codeFiles"]),
              "surfaceCandidates": len(baseline["surfaceCandidates"]), "unreviewedSurfaces": len(pending),
              "checkedEvidenceFiles": len(evidence_files), "splitImportReviewPairs": len(split_imports),
              "nativeLibraries": len(technology.get("nativeLibraries", [])), "nativeUnits": len(technology.get("nativeUnits", [])),
              "errors": sum(f["severity"] == "error" for f in findings), "warnings": sum(f["severity"] == "warning" for f in findings)}
    return {"kind": "architecture-source-audit", "version": 1, "passed": not counts["errors"], "counts": counts, "findings": findings,
            "technology": technology,
            "limits": ["Source declarations are not an evaluated Gradle model or merged manifest.",
                       "Compose/navigation candidates require semantic review; candidate count is not page count.",
                       "Coverage does not prove business equivalence, runtime reachability or an optimal module design."]}


def audit_markdown(audit):
    lines = ["# 架构规划独立源码核查", "", "结论：" + ("未发现结构覆盖缺口，仍需语义复核" if audit["passed"] else "存在缺口，不应直接交接"), "",
             "```json", json.dumps(audit["counts"], ensure_ascii=False, indent=2), "```", ""]
    for item in audit["findings"]:
        lines += ["- **%s / %s**：%s" % (item["severity"], item["code"], item["message"]),
                  "  " + json.dumps({k: v for k, v in item.items() if k not in ("severity", "code", "message")}, ensure_ascii=False)]
    lines += ["", "技术栈与 Native 核查（静态证据）：", "", "```json", json.dumps(audit.get("technology", {}), ensure_ascii=False, indent=2), "```", ""]
    lines += ["", "检查边界：", ""] + ["- " + limit for limit in audit["limits"]] + [""]
    return "\n".join(lines)
