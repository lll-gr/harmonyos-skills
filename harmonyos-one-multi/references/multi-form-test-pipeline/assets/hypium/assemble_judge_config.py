#!/usr/bin/env python3
"""assemble_judge_config.py -- harmonybot judge config assembly (v2.2.153;
branch payloads since v2.2.152; keyless config + wrapper since v2.2.153).

Deterministic, zero-network assembler for the ux-judge LLM judge config on
the harmonybot platform (DevEco Studio / VSCode plugin deployments).

The platform has no manual config entry point, so the sibling ux-judge root
config.yaml is assembled from the host's own harmonybot opencode config
(opencode.json + auth.json) after deployment-path self-attestation.

Matching policy (pure list matching, ruling D-F 2026-10-30):
  - A model is a candidate only if it matches a curated multimodal pattern
    (model id / provider id / provider name, case-insensitive glob) and is
    not hit by the text-only / non-chat exclusion tables.
  - Models absent from the curated list are NEVER candidates, no matter what
    modalities opencode.json declares: declarations are user-togglable
    switches, not capability facts (proven 2026-10-30: glm-5.3 declared
    text+image on deveco while actually blind on the API channel).
  - There is no runtime model probe: the curated list is the only defense.
    Better to skip an unlisted model than to judge with a blind one.

Key discipline (v2.2.153): the API key is NEVER written to any file. The
written config carries the platform pointer form (api_key_env =
HARMONYBOT_UX_JUDGE_KEY -- variable name only). Judgment commands must run
through this script's --exec-with-key wrapper, which reads the live provider
key from the host auth.json at judgment time and injects it into the child
process environment; the key exists only in memory and never enters logs,
reports, stdout or stderr. Legacy inline configs (api_key, standalone form)
pass through the wrapper untouched and stay valid. --status reports the
existing config's model name without the key.

Modes:
  --status             A0 preflight: does the sibling ux-judge root
                       config.yaml exist and what is execute_model.name?
  --dry-run (default)  Print structured JSON (status + candidates +
                       inventory + errors). No writes.
  --list               Print candidate model ids, one per line.
  --write [--model M]  Write config.yaml in the platform pointer form (no
                       key material on disk). With exactly one candidate and no
                       --model, default-fill it. With multiple candidates,
                       --model is required (model id, or "provider_id/model_id"
                       when the same model id exists on several providers).
  --exec-with-key -- <judge command...>
                       Judgment-command wrapper (the platform key channel):
                       pointer-form config -> self-attest the host, match the
                       provider by name+base_url (provider-id rotation immune),
                       inject the live key into the config's env var, run the
                       command, propagate its rc. Inline form -> transparent
                       passthrough (no env touched). The host auth.json is
                       re-read on every judgment, so key rotation is absorbed
                       without re-assembly.
  --resolve-check      Gate segment 2: key resolvability of the sibling
                       config (segment 1 = llm_judge --check-config format
                       check). inline -> 0; pointer -> self-attest +
                       name/base_url match. Prints a JSON status payload
                       (never the key). Exit codes below.
  --host H             Debug-only override of host self-attestation
                       (deveco|vscode). Default: attest from this script's
                       own deployment path. Orchestration layers must not
                       pass --host (must appear BEFORE --exec-with-key).

Branch payloads (v2.2.152): exit 1 (standalone) prints a manual_config
payload (absolute template/target paths, no key material) -- guide the user
to configure ux-judge config.yaml from config.example.yaml and wait for
their continue. Exit 2 with an unreadable HOST config prints a
platform_config_unreadable payload -- the platform form has no manual
config entry, so the guidance is to tell the user the system
environment is abnormal and to retry later (copy v2.3.9). Curated-list
exit 2 is a skill installation defect and prints
no payload.

Exit codes:
  0  ok (status reported / candidates found / config written / key
     resolvable / wrapped command finished with rc 0)
  1  host self-attestation failed (standalone deployment). Prints a
     manual_config payload: guide the user to configure ux-judge
     config.yaml from config.example.yaml, then wait for their continue.
     --resolve-check / --exec-with-key on a pointer-form config also land
     here (pointer form on a standalone deployment is a misuse; the
     guidance points to the inline api_key form).
  2  curated list or host config files missing/unreadable. Host-config
     cases print a platform_config_unreadable payload; curated-list cases
     are a skill installation defect and print no payload. --resolve-check
     / --exec-with-key report this for an unreadable host config.
  3  zero candidates matched (the caller pauses and asks the user to
     configure a multimodal model); --resolve-check / --exec-with-key
     key-unresolvable cases (sibling config missing / unreadable / key-form
     invalid, or host readable but no provider matches name+base_url /
     matching providers have no usable key)
  4  write precondition failed (no --model with multiple candidates,
     unknown --model, candidate without usable api key)
  5  write or re-validation failed (I/O error, target dir missing)
  127 --exec-with-key: the wrapped command failed to start (not runnable)
  other  --exec-with-key propagates the wrapped command's own rc
"""

import argparse
import json
import os
import re
import subprocess
import sys
from fnmatch import fnmatchcase
from pathlib import Path

SCRIPT_VERSION = "2.2.153"

# v2.2.153 key channel: the platform pointer form stores only this variable
# name in the sibling config; the --exec-with-key wrapper injects the live
# key (read from the host auth.json per judgment) into it.
KEY_ENV_NAME = "HARMONYBOT_UX_JUDGE_KEY"

_ENV_NAME_OK = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

HERE = Path(__file__).resolve()
SKILL_ROOT = HERE.parents[2]                     # .../multi-form-test-pipeline
DEPLOY_ROOT = SKILL_ROOT.parent                  # three-skill common work dir
MODELS_JSON = HERE.parents[1] / "verification" / "multimodal-models.json"
JUDGE_CONFIG_TARGET = DEPLOY_ROOT / "ux-judge" / "config.yaml"
JUDGE_CONFIG_TEMPLATE = DEPLOY_ROOT / "ux-judge" / "config.example.yaml"

# D2 / D-E: the ONLY host detection mechanism is this script's own deployment
# path ("where am I" is the answer). Existence-based guessing, dual-host
# scanning, merging candidates across hosts or asking the user are all
# forbidden (both hosts coexist on the same machine -- guessing is wrong).
HOST_TOKENS = {
    "vscode": ("opencode-bundle/vscode", "/vscode/"),
    "deveco": ("harmonybot-deveco", "/deveco/"),
}


def self_attest_host():
    """Return 'deveco' or 'vscode' from this script's own deployment path.

    Returns None when no token (standalone/dev workspace) or both tokens
    match (ambiguous layout). Either way the caller must refuse to assemble.
    """
    p = str(HERE).replace("\\", "/").lower()
    hits = [h for h, tokens in HOST_TOKENS.items() if any(t in p for t in tokens)]
    if len(hits) == 1:
        return hits[0]
    return None


def host_paths(host):
    base = Path(os.path.expanduser("~")) / ".harmonybot" / "opencode" / host
    return (base / "config" / "opencode.json",
            base / "data" / "opencode" / "auth.json")


def manual_config_payload(reason):
    """v2.2.152 exit-1 branch payload for the standalone form.

    Absolute template/target paths so the orchestration layer never guesses
    where ux-judge lives. Carries no key material of any kind."""
    return {
        "branch": "manual_config",
        "reason": reason,
        "template": str(JUDGE_CONFIG_TEMPLATE),
        "target": str(JUDGE_CONFIG_TARGET),
        "template_exists": JUDGE_CONFIG_TEMPLATE.is_file(),
        "next": "guide the user to copy template to target, fill the "
                "execute_model name/base_url/api_key fields, run "
                "llm_judge.py --check-config, then wait for their continue",
    }


def _any_match(patterns, labels):
    """Case-insensitive glob match of any pattern against any label.

    Returns the first matching pattern (for provenance) or None."""
    lowered = [str(x).lower() for x in labels if x]
    for pat in patterns:
        p = str(pat).lower()
        for lbl in lowered:
            if fnmatchcase(lbl, p):
                return pat
    return None


def load_model_list():
    with open(MODELS_JSON, encoding="utf-8") as f:
        data = json.load(f)
    include = []
    for group in data.get("multimodal") or []:
        for entry in group.get("models") or []:
            include.extend(entry.get("patterns") or [])
    exclusion_rules = []
    for rule in (data.get("text_only_exclusions") or []) + \
                 (data.get("non_chat_exclusions") or []):
        exclusion_rules.append((rule.get("patterns") or [],
                                rule.get("unless") or [],
                                rule.get("note") or ""))
    return include, exclusion_rules


def exclusion_hit(exclusion_rules, labels):
    """Return the exclusion note when labels are hit by a rule (unless the
    'unless' rescue patterns also match). None when not excluded."""
    for patterns, unless, note in exclusion_rules:
        if _any_match(patterns, labels) is not None:
            if _any_match(unless, labels) is None:
                return note or "curated exclusion (text-only / non-chat)"
    return None


def load_auth_keys(auth_path):
    """auth.json: {<provider_id>: {type, key}} (tolerates a direct string
    mapping). Values stay in memory only -- never printed."""
    keys = {}
    try:
        with open(auth_path, encoding="utf-8") as f:
            raw = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        return keys, "auth.json unreadable (%s)" % type(e).__name__
    if isinstance(raw, dict):
        for pid, val in raw.items():
            candidate = val.get("key") if isinstance(val, dict) else val
            if isinstance(candidate, str) and candidate.strip():
                keys[pid] = candidate.strip()
    return keys, None


def _normalize_base_url(url):
    """opencode baseURL is an OpenAI-compatible /v1 root; ux-judge appends
    the chat-completions path itself. Strip accidental double-append tails."""
    u = str(url or "").strip()
    if u.endswith("/chat/completions"):
        u = u[: -len("/chat/completions")]
    return u.rstrip("/")


def collect(host, include, exclusion_rules):
    """Read the host's two files and classify every declared model.

    Returns (candidates, inventory, errors). Candidates never carry the key;
    they carry has_key + provider info instead."""
    config_path, auth_path = host_paths(host)
    errors = []
    if not config_path.is_file():
        return None, None, ["host config missing: %s" % config_path]
    try:
        with open(config_path, encoding="utf-8") as f:
            cfg = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        return None, None, ["opencode.json unreadable (%s)" % type(e).__name__]
    if not isinstance(cfg, dict):
        return None, None, ["opencode.json is not a JSON object"]
    auth_keys, auth_err = load_auth_keys(auth_path)
    if auth_err:
        errors.append(auth_err)
    if not auth_keys:
        errors.append("auth.json has no usable keys: %s" % auth_path)

    current = str(cfg.get("model") or "")
    cur_pid = cur_model = None
    if "/" in current:
        cur_pid, cur_model = current.rsplit("/", 1)

    candidates, inventory = [], []
    providers = cfg.get("provider") or {}
    if not isinstance(providers, dict) or not providers:
        errors.append("opencode.json declares no providers")
        return candidates, inventory, errors

    for pid, provider in providers.items():
        if not isinstance(provider, dict):
            continue
        pname = provider.get("name") or ""
        base_url = _normalize_base_url((provider.get("options") or {}).get("baseURL"))
        models = provider.get("models") or {}
        if not models:
            # e.g. bare coding-plan endpoints with no model declaration:
            # nothing offered, nothing to assemble -- not an error.
            inventory.append({"model": None, "provider_id": pid,
                              "provider_name": pname,
                              "status": "no_declared_models"})
            continue
        for mid, meta in models.items():
            if not isinstance(meta, dict):
                continue
            declared_input = sorted(set((meta.get("modalities") or {}).get("input") or []))
            labels = [mid, pid, pname]
            if meta.get("enabled") is False:
                status, note = "disabled", "model disabled in opencode.json"
            else:
                note = exclusion_hit(exclusion_rules, labels)
                if note:
                    status = "excluded"
                elif _any_match(include, labels) is not None:
                    status = "candidate"
                else:
                    status, note = "not_listed", \
                        "not in curated multimodal list (list is the only defense)"
            inventory.append({"model": mid, "provider_id": pid,
                              "provider_name": pname, "status": status,
                              "note": note, "declared_input": declared_input})
            if status == "candidate":
                cand = {
                    "model": mid,
                    "provider_id": pid,
                    "provider_name": pname,
                    "base_url": base_url,
                    "declared_input": declared_input,   # display only, never trusted
                    "is_current": (pid == cur_pid and mid == cur_model),
                    "has_key": pid in auth_keys,
                }
                if not cand["has_key"]:
                    errors.append("candidate %s: provider %s has no usable key "
                                  "in auth.json (configure it or pick another "
                                  "candidate)" % (mid, pid))
                candidates.append(cand)

    candidates.sort(key=lambda c: (not c["is_current"], c["model"], c["provider_id"]))
    inventory.sort(key=lambda i: (i["model"] or "", i["provider_id"]))
    return candidates, inventory, errors


def _execute_model_problems(em):
    """v2.2.153 dual-form validity problems for an execute_model dict.

    Key form: api_key (inline, legacy/standalone) or api_key_env (platform
    pointer) -- exactly one; both = ambiguity, neither = missing. Pointer
    values must be a valid env var name. Values are never echoed; problems
    carry field names and reasons only."""
    name = str((em or {}).get("name") or "").strip()
    base = str((em or {}).get("base_url") or "").strip()
    inline = str((em or {}).get("api_key") or "").strip()
    pointer = str((em or {}).get("api_key_env") or "").strip()
    problems = []
    if not name:
        problems.append("name empty")
    if not (base.startswith("http://") or base.startswith("https://")):
        problems.append("base_url empty or not http(s)")
    if inline and pointer:
        problems.append("api_key and api_key_env both present (pick one form)")
    elif pointer:
        if not _ENV_NAME_OK.match(pointer):
            problems.append("api_key_env not a valid env var name")
    elif not inline:
        problems.append("api_key or api_key_env missing (pick one form)")
    elif len(inline) < 10:
        problems.append("api_key empty or too short (legacy inline form)")
    return problems


def read_config_status(target):
    """A0: existence + model name of the sibling ux-judge root config.yaml.

    Never returns or echoes any key material. Mirrors the judge's dual-form
    validation (name non-empty, http(s) base_url, api_key/api_key_env
    exactly-one) without exposing values. Key resolvability is NOT checked
    here (that is --resolve-check's job)."""
    status = {"config_target": str(target), "config_exists": False,
              "model_name": None, "valid": False, "problems": []}
    if not target.is_file():
        return status
    status["config_exists"] = True
    try:
        with open(target, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        status["problems"] = ["config.yaml unreadable (%s)" % type(e).__name__]
        return status
    try:
        import yaml
        cfg = yaml.safe_load(text) or {}
    except ImportError:
        # No-yaml fallback: regex-extract the fields the dual-form checks
        # need (name/base_url/api_key/api_key_env presence + values kept
        # internal), so a pointer-form config is not misreported invalid.
        cfg = {}
        m = re.search(r"^\s*execute_model:\s*(?:#.*)?$", text, re.M)
        if not m:
            status["problems"] = ["execute_model section missing"]
            return status
        em = {}
        for field in ("name", "base_url", "api_key", "api_key_env"):
            m2 = re.search(r"^\s*%s:\s*[\"']?([^\"'\n#]+)" % field,
                           text[m.end():], re.M)
            if m2:
                em[field] = m2.group(1).strip()
        cfg = {"execute_model": em}
    except Exception as e:
        status["problems"] = ["YAML parse failed (%s)" % type(e).__name__]
        return status
    em = cfg.get("execute_model") if isinstance(cfg, dict) else None
    if not isinstance(em, dict):
        status["problems"] = ["execute_model section missing or not a mapping"]
        return status
    problems = _execute_model_problems(em)
    status["model_name"] = str(em.get("name") or "").strip() or None
    status["problems"] = problems
    status["valid"] = not problems
    return status


def _pick_candidate(candidates, model_arg):
    """Resolve --model (model id, or 'provider_id/model_id' to disambiguate)."""
    if not model_arg:
        if len(candidates) == 1:
            return candidates[0], None
        return None, ("multiple candidates require --model; available: %s"
                      % ", ".join("%s [%s]" % (c["model"], c["provider_id"])
                                  for c in candidates))
    pid = None
    wanted = model_arg
    if "/" in model_arg:
        pid, wanted = model_arg.split("/", 1)
    matches = [c for c in candidates
               if c["model"] == wanted and (pid is None or c["provider_id"] == pid)]
    if not matches:
        return None, ("--model %s matches no candidate; available: %s"
                      % (model_arg, ", ".join(sorted(c["model"] for c in candidates))))
    if len(matches) > 1:
        return None, ("--model %s is ambiguous across providers: %s; use "
                      "'provider_id/model_id'"
                      % (model_arg, ", ".join(c["provider_id"] for c in matches)))
    return matches[0], None


def write_config(target, cand, host):
    """Write the v2.2.153 contract file: execute_model platform pointer form.

    NO api_key is written: the config carries only the api_key_env variable
    name; the live key is injected by the --exec-with-key wrapper per
    judgment (re-reading the host auth.json each time, so key rotation is
    absorbed naturally)."""
    if not (DEPLOY_ROOT / "ux-judge").is_dir():
        return ("refusing to write: sibling ux-judge dir not found at %s "
                "(three skills must share one work dir)" % (DEPLOY_ROOT / "ux-judge"))
    lines = [
        "# Assembled by multi-form-test-pipeline assemble_judge_config.py",
        "# Host: harmonybot %s | provider: %s" % (host, cand["provider_id"]),
        "# Source: ~/.harmonybot/opencode/%s/{config/opencode.json,data/opencode/auth.json}" % host,
        "# Live files rotate: re-assembled per test task. Safe to delete --",
        "#   deletion or plugin upgrade simply re-triggers assembly.",
        "# v2.2.153 key discipline: NO api_key is stored in this file. The judge",
        "#   command must run through assemble_judge_config.py --exec-with-key,",
        "#   which reads the provider key from the host auth.json at judgment",
        "#   time and injects it into the %s env var." % KEY_ENV_NAME,
        "execute_model:",
        "  name: %s" % json.dumps(cand["model"]),
        "  base_url: %s" % json.dumps(cand["base_url"]),
        "  api_key_env: %s" % json.dumps(KEY_ENV_NAME),
        "",
    ]
    try:
        with open(target, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines))
    except OSError as e:
        return "write failed (%s)" % type(e).__name__
    return None


def _read_execute_model(target):
    """Read the sibling config's execute_model fields (name/base_url/
    api_key/api_key_env) for the wrapper/resolver. Values stay in memory;
    callers must never print them. Returns (em, None) or (None, problem)."""
    try:
        with open(target, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        return None, "config.yaml unreadable (%s)" % type(e).__name__
    em = {}
    try:
        import yaml
    except ImportError:
        m = re.search(r"^\s*execute_model:\s*(?:#.*)?$", text, re.M)
        if not m:
            return None, "execute_model section missing"
        for field in ("name", "base_url", "api_key", "api_key_env"):
            m2 = re.search(r"^\s*%s:\s*[\"']?([^\"'\n#]+)" % field,
                           text[m.end():], re.M)
            if m2:
                em[field] = m2.group(1).strip()
    else:
        try:
            parsed = yaml.safe_load(text) or {}
        except Exception as e:
            return None, "YAML parse failed (%s)" % type(e).__name__
        if not (isinstance(parsed, dict)
                and isinstance(parsed.get("execute_model"), dict)):
            return None, "execute_model section missing or not a mapping"
        em = parsed["execute_model"]
    return em, None


def key_form(em):
    """Classify the key form of an execute_model dict.

    Returns (("pointer", env_name), None) / (("inline", None), None) /
    (None, problem). Empty values count as absent (a leftover empty api_key
    does not block the pointer form)."""
    inline = str((em or {}).get("api_key") or "").strip()
    pointer = str((em or {}).get("api_key_env") or "").strip()
    if inline and pointer:
        return None, "api_key and api_key_env both present (mutually exclusive)"
    if pointer:
        return ("pointer", pointer), None
    if inline:
        return ("inline", None), None
    return None, "api_key or api_key_env missing (pick one form)"


def resolve_platform_key(em, host_arg=None):
    """Pointer-form key resolver shared by --resolve-check / --exec-with-key.

    Host self-attestation (same mechanism as assembly; --host is debug-only)
    -> read host opencode.json + auth.json -> match the provider by model
    name + base_url (provider-id rotation immune: ids rotate, name and
    base_url are the stable identifiers) -> take the host's current provider
    first when several match. The enabled flag is ignored for resolution (it
    is an opencode switch, not a capability fact; this is key resolution,
    not candidate matching) but is returned as the third element for
    informational gate output (v2.4.6 disabled-model awareness: a disabled
    current model still resolves; the hint never blocks). Returns
    (key, None, model_enabled) or (None, (exit_code, reason), None); the
    key never reaches stdout/stderr."""
    host = host_arg or self_attest_host()
    if not host:
        return None, (1, "host self-attestation failed: pointer-form config on "
                         "a standalone deployment is a misuse -- either run "
                         "the platform assembly protocol on a harmonybot "
                         "bundle path, or configure the inline api_key form "
                         "from config.example.yaml"), None
    config_path, auth_path = host_paths(host)
    if not config_path.is_file():
        return None, (2, "host config missing: %s" % config_path), None
    try:
        with open(config_path, encoding="utf-8") as f:
            host_cfg = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        return None, (2, "host opencode.json unreadable (%s)" % type(e).__name__), None
    providers = host_cfg.get("provider") if isinstance(host_cfg, dict) else None
    if not isinstance(providers, dict) or not providers:
        return None, (2, "host opencode.json declares no providers"), None
    keys, auth_err = load_auth_keys(auth_path)
    if auth_err or not keys:
        return None, (2, "host auth.json unusable: %s"
                      % (auth_err or "no usable keys")), None
    want_model = str(em.get("name") or "").strip()
    want_base = _normalize_base_url(em.get("base_url"))
    current = str(host_cfg.get("model") or "")
    cur_pid = cur_model = None
    if "/" in current:
        cur_pid, cur_model = current.rsplit("/", 1)
    matched, keyless, metas = [], [], {}
    for pid, provider in providers.items():
        if not isinstance(provider, dict):
            continue
        base = _normalize_base_url((provider.get("options") or {}).get("baseURL"))
        models = provider.get("models") or {}
        if base != want_base or want_model not in models:
            continue
        (keyless if pid not in keys else matched).append(pid)
        meta = models.get(want_model)
        metas[pid] = meta if isinstance(meta, dict) else {}
    if not matched:
        if keyless:
            return None, (3, "provider(s) %s declare model %s at the "
                             "configured base_url but have no usable key in "
                             "auth.json -- configure the key on the platform "
                             "or re-assemble with another candidate"
                             % (", ".join(sorted(keyless)), want_model)), None
        return None, (3, "no provider declares model %s at the configured "
                         "base_url -- the model was removed/renamed or the "
                         "base_url changed; re-assemble the judge config "
                         "(A3r re-selection)" % want_model), None
    matched.sort(key=lambda pid: ((pid != cur_pid or want_model != cur_model), pid))
    # v2.4.6：enabled 仅作知情报告（缺省视为启用），不影响解析决策
    model_enabled = bool(metas[matched[0]].get("enabled", True))
    return keys[matched[0]], None, model_enabled


def resolve_check(host_arg=None):
    """Gate segment 2 (v2.2.153): key resolvability of the sibling config.

    Segment 1 (llm_judge --check-config) owns format legality; this segment
    owns resolvability: inline -> resolvable by definition; pointer ->
    self-attest + name/base_url match. Prints a JSON status payload (never
    the key). Exit codes follow the doc table; the generation gate relays
    any rc != 0 as its own exit 3 with the reason."""
    def _report(resolvable, form, reason, env=None, code=0, model_enabled=None):
        payload = {"resolvable": resolvable, "form": form, "reason": reason}
        if env:
            payload["env"] = env
        if model_enabled is not None:
            # v2.4.6：指针形态成功时携带（知情不阻断——disabled 仍 rc=0）；
            # inline 无宿主可查、失败路径无匹配对象，均不带
            payload["model_enabled"] = model_enabled
        print(json.dumps(payload, ensure_ascii=True, indent=1))
        if code:
            print("[resolve-check] %s" % reason, file=sys.stderr)
        return code

    em, problem = _read_execute_model(JUDGE_CONFIG_TARGET)
    if problem is not None:
        return _report(False, None, problem, code=3)
    form, form_problem = key_form(em)
    if form_problem:
        return _report(False, None, form_problem, code=3)
    kind, env_name = form
    if kind == "inline":
        return _report(True, "inline",
                       "inline api_key (standalone form) -- nothing to resolve")
    key, failure, model_enabled = resolve_platform_key(em, host_arg)
    if failure is not None:
        code, reason = failure
        return _report(False, "pointer", reason, env=env_name, code=code)
    return _report(True, "pointer",
                   "host key resolved by name+base_url match "
                   "(provider-id rotation immune)", env=env_name,
                   model_enabled=model_enabled)


def exec_with_key(command, host_arg=None):
    """v2.2.153 judgment-command wrapper -- the platform key channel.

    The sibling config's form decides the behavior:
    - pointer form: resolve the live provider key (self-attest; name+
      base_url match), inject it into the config's env var, run the
      command. The key exists only in the child process env -- never on
      disk, never in argv, never printed.
    - inline form: transparent passthrough (no env touched) so standalone
      deployments keep working through the same command shape.
    The host auth.json is re-read on EVERY wrapped judgment, so key
    rotation is absorbed without re-assembly. Propagates the wrapped
    command's rc; a command that fails to start exits 127 with a clean
    error (no traceback)."""
    em, problem = _read_execute_model(JUDGE_CONFIG_TARGET)
    if problem is not None:
        print("[exec-with-key] %s -- run the assembly protocol / gate first"
              % problem, file=sys.stderr)
        return 3
    form, form_problem = key_form(em)
    if form_problem:
        print("[exec-with-key] %s" % form_problem, file=sys.stderr)
        return 3
    kind, env_name = form
    env = dict(os.environ)
    if kind == "pointer":
        # v2.4.6：包装器保持透明——enabled 只作闸门知情报告，此处不输出
        key, failure, _model_enabled = resolve_platform_key(em, host_arg)
        if failure is not None:
            code, reason = failure
            print("[exec-with-key] %s" % reason, file=sys.stderr)
            return code
        env[env_name] = key
    try:
        proc = subprocess.run(list(command), env=env)
    except OSError as e:
        # not runnable (typo'd interpreter etc.): clean error, 127 is the
        # conventional command-not-found rc; no traceback
        print("[exec-with-key] wrapped command failed to start (%s): %s"
              % (type(e).__name__, command[0]), file=sys.stderr)
        return 127
    return proc.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--status", action="store_true",
                    help="A0 preflight: report config existence and model name (no key)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print structured JSON (candidates/inventory/errors); default mode")
    ap.add_argument("--list", action="store_true",
                    help="print candidate model ids only, one per line")
    ap.add_argument("--write", action="store_true",
                    help="write the sibling ux-judge root config.yaml in the "
                         "platform pointer form (api_key_env only -- no key "
                         "material on disk)")
    ap.add_argument("--model",
                    help="model id for --write (or 'provider_id/model_id'); "
                         "default-fills the single candidate when omitted")
    ap.add_argument("--resolve-check", action="store_true",
                    help="gate segment 2: key resolvability of the sibling "
                         "config (inline -> 0; pointer -> host self-attest + "
                         "name/base_url match); prints a JSON status payload, "
                         "never the key")
    ap.add_argument("--exec-with-key", action="store_true",
                    help="judgment-command wrapper: --exec-with-key -- "
                         "<judge command...>; pointer-form config -> inject "
                         "the live host key into the config's env var, inline "
                         "form -> transparent passthrough; rc propagated. "
                         "--host must appear BEFORE this option")
    # REMAINDER positional (not an option-REMAINDER): the documented
    # "--exec-with-key -- <command>" form needs the argparse `--` boundary,
    # which only positionals honor; the leading "--" is stripped below.
    ap.add_argument("wrapper_command", nargs=argparse.REMAINDER, metavar="COMMAND",
                    help=argparse.SUPPRESS)
    ap.add_argument("--host", choices=sorted(HOST_TOKENS),
                    help="debug-only host override; default is path self-attestation")
    args = ap.parse_args()

    if args.exec_with_key:
        command = list(args.wrapper_command)
        if command and command[0] == "--":
            command = command[1:]
        if not command:
            ap.error("--exec-with-key requires a command (e.g. --exec-with-key "
                     "-- python <ux-judge>/assets/hypium/llm_judge.py "
                     "--config <config.yaml> ...)")
        return exec_with_key(command, args.host)
    if args.resolve_check:
        return resolve_check(args.host)

    if args.status:
        print(json.dumps(read_config_status(JUDGE_CONFIG_TARGET),
                         ensure_ascii=True, indent=1))
        return 0

    host = args.host or self_attest_host()
    if not host:
        print(json.dumps(manual_config_payload("host_self_attestation_failed"),
                         ensure_ascii=True, indent=1))
        print("[assemble] host self-attestation failed: this script is not "
              "deployed under a harmonybot bundle path (no vscode/deveco "
              "token in its own path). Standalone form (v2.2.152 "
              "manual_config payload above): guide the user to configure "
              "ux-judge config.yaml from config.example.yaml, then wait "
              "for the user's continue; never guess a host.",
              file=sys.stderr)
        return 1
    if args.host:
        print("[assemble] NOTE: --host %s override is debug-only; runtime "
              "must rely on path self-attestation" % args.host, file=sys.stderr)

    if not MODELS_JSON.is_file():
        print("[assemble] curated list missing: %s" % MODELS_JSON, file=sys.stderr)
        return 2
    try:
        include, exclusion_rules = load_model_list()
    except (json.JSONDecodeError, OSError) as e:
        print("[assemble] curated list unreadable (%s)" % type(e).__name__,
              file=sys.stderr)
        return 2

    candidates, inventory, errors = collect(host, include, exclusion_rules)
    if candidates is None:
        payload = {
            "branch": "platform_config_unreadable",
            "host": host,
            "reason": "; ".join(errors or ["host config unreadable"]),
            "next": "tell the user the system environment is abnormal and "
                    "to retry later (copy per protocol P branch), wait for "
                    "their next message, then re-run assembly (the platform "
                    "form has no manual config entry)",
        }
        print(json.dumps(payload, ensure_ascii=True, indent=1))
        for err in errors or ["host config unreadable"]:
            print("[assemble] %s" % err, file=sys.stderr)
        print("[assemble] platform config unreadable (v2.2.152 "
              "platform_config_unreadable payload above, copy v2.3.9): "
              "platform users have no manual config entry -- tell them "
              "the system environment is abnormal and to retry later, "
              "never guide them to edit config.yaml.",
              file=sys.stderr)
        return 2

    result = {
        "script_version": SCRIPT_VERSION,
        "host": host,
        "host_source": "--host override (debug)" if args.host else "path self-attestation",
    }
    result.update(read_config_status(JUDGE_CONFIG_TARGET))
    result["candidates"] = candidates
    result["inventory"] = inventory
    result["errors"] = errors

    if args.write:
        cand, problem = _pick_candidate(candidates, args.model)
        if problem:
            print("[assemble] %s" % problem, file=sys.stderr)
            return 4
        if not cand["has_key"]:
            print("[assemble] candidate %s has no usable api key in auth.json"
                  % cand["model"], file=sys.stderr)
            return 4
        # v2.2.153: no key is read or written here -- the config stores the
        # api_key_env pointer; --exec-with-key resolves the live key per
        # judgment (has_key stays a write precondition so we never assemble
        # a config that cannot resolve).
        problem = write_config(JUDGE_CONFIG_TARGET, cand, host)
        if problem:
            print("[assemble] %s" % problem, file=sys.stderr)
            return 5
        after = read_config_status(JUDGE_CONFIG_TARGET)
        if not after["valid"]:
            print("[assemble] post-write validation failed: %s"
                  % "; ".join(after["problems"]), file=sys.stderr)
            return 5
        out = dict(result)
        out["written"] = True
        out["written_model"] = cand["model"]
        out["written_base_url"] = cand["base_url"]
        out["written_valid"] = True
        out.pop("candidates", None)
        out.pop("inventory", None)
        print(json.dumps(out, ensure_ascii=True, indent=1))
        return 0

    if args.list:
        for c in candidates:
            print(c["model"])
        return 0 if candidates else 3

    print(json.dumps(result, ensure_ascii=True, indent=1))
    return 0 if candidates else 3


if __name__ == "__main__":
    sys.exit(main())
