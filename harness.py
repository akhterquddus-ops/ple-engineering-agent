# Copyright 2026 Muhammad Akhtar Quddus
# Licensed under the Apache License, Version 2.0 (see LICENSE).

"""Harness additions on top of Google's `minimal` sample (serve.py).

V1 - completion gate. A small model tends to stop early and to describe a
placeholder deliverable as complete. Before the harness accepts "done", it
checks the deliverables itself, inside the task container:

  * every output path the instruction names exists (and, if not, where a file
    with that name was written instead);
  * every file name the instruction lists is present (inside a zip, too);
  * workbooks: sheets with no data rows, placeholder cells ("TBD", "Clause",
    ...) and columns whose values are all the same number;
  * reports: files that are nearly empty.

If problems remain and enough time is left, the model gets the findings and is
asked to continue. Nothing here is specific to a task: paths and file names come
from the instruction text.

V2 - context compaction. A long task outgrows the model's context window
(64k tokens for the local Gemma). `minimal` only cuts long tool results after
an overflow error; most of the history, though, is the agent's own tool-call
arguments (whole scripts and files it wrote) and its reasoning. Once a reply's
prompt passes COMPACT_AT_TOKENS, older messages are shortened: long tool
outputs, long arguments of old tool calls (the files are still on disk) and old
reasoning text. The newest KEEP_RECENT messages stay intact.

V4 - MCP tools. Some tasks serve project applications (documents,
spreadsheets, email, CAD) as MCP servers; `minimal` cannot call them. MCPTools
connects to every server the task lists, and offers its tools to the model:
directly as functions when the set is small, otherwise through `mcp_find` /
`mcp_call` with a catalog of tool names in the system prompt. Adapted from
Google's `custom-openai` sample (google-research/ple, Apache-2.0).

V5 - sharper gate and calmer compaction. The V1 gate missed two zero scores:
near-empty .docx files (still > 2 KB on disk) and a zip whose files were stored
under full folder paths. The gate now reads .docx text, counts CSV rows and
flags zip members stored under workspace folders. Compaction now waits until
the prompt has grown COMPACT_COOLDOWN_TOKENS past the last compaction (V2
compacted up to 79 times in one task, re-reading the prompt each time).

V3 - register discipline. Graders that score a requirements register only
count a family when its governing clause is registered. When the instruction
asks for a register, the model is reminded to file one row per requirement it
applies, citing the document and clause it actually read, and the gate counts
the rows.
"""

import json
import os
import re
import shlex

# Paths in backticks: absolute ones with an extension are deliverables when
# their sentence talks about writing; bare names are expected files.
_ABS = re.compile(r"`(/[^`\s]+\.[A-Za-z0-9]{1,5})`")
_NAME = re.compile(r"`([A-Za-z0-9_\-]+\.(?:xlsx|csv|md|pdf|docx|dxf|json|ifc|txt|py|zip))`")
_WRITE_WORDS = re.compile(r"\b(write|deliver|save|produce|submit|output)", re.I)


def deliverable_paths(instruction):
  """Absolute file paths the instruction asks the agent to write."""
  paths = []
  for sentence in re.split(r"(?<=[.;:])\s+|\n", instruction):
    if _WRITE_WORDS.search(sentence):
      for p in _ABS.findall(sentence):
        if p not in paths:
          paths.append(p)
  return paths


def expected_names(instruction):
  """Bare file names (with a deliverable-like extension) the instruction mentions."""
  names = []
  for n in _NAME.findall(instruction):
    if "TEMPLATE" in n.upper() or n in names:
      continue
    names.append(n)
  return names


# Runs inside the task container (python3; openpyxl if installed).
_INSPECT = r'''
import json, os, sys, zipfile, io, glob
spec = json.loads(sys.argv[1])
PLACEHOLDERS = {"tbd", "todo", "placeholder", "clause", "xxx", "tba", "?", "...", "lorem ipsum", "n/a"}
out = []
def report_text(name, data):
    if len(data) < 600:
        out.append(f"- {name}: only {len(data)} bytes - a stub, not a report")
def workbook(name, data):
    try:
        import openpyxl
    except ImportError:
        return
    try:
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True)
    except Exception as e:
        out.append(f"- {name}: cannot be opened as a workbook ({e})"); return
    for ws in wb.worksheets:
        rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if any(c not in (None, "") for c in r)]
        if not rows:
            out.append(f"- {name} / sheet '{ws.title}': no data rows"); continue
        if "register" in ws.title.lower() and len(rows) < 10:
            out.append(f"- {name} / sheet '{ws.title}': a register with only {len(rows)} row(s); file one row per requirement you applied")
        ph = sum(1 for r in rows for c in r if isinstance(c, str) and c.strip().lower() in PLACEHOLDERS)
        if ph:
            out.append(f"- {name} / sheet '{ws.title}': {ph} placeholder cell(s) such as 'TBD' or 'Clause'")
        if len(rows) >= 4:
            ncol = max(len(r) for r in rows)
            same = 0
            for j in range(ncol):
                vals = [r[j] for r in rows if j < len(r) and isinstance(r[j], (int, float)) and not isinstance(r[j], bool)]
                if len(vals) == len(rows) and len(set(vals)) == 1 and vals[0] not in (0, 1):
                    same += 1
            if same:
                out.append(f"- {name} / sheet '{ws.title}': {same} column(s) hold the same number in every row (provisional values?)")
def docx_text(name, data):
    import re as _re
    try:
        xml = zipfile.ZipFile(io.BytesIO(data)).read("word/document.xml").decode("utf-8", "replace")
    except Exception as e:
        out.append(f"- {name}: not a valid .docx ({e})"); return
    text = " ".join(_re.findall(r"<w:t[^>]*>([^<]*)</w:t>", xml))
    if len(text) < 1500:
        out.append(f"- {name}: only {len(text)} characters of text - a stub, not a finished document")
def csv_rows(name, data):
    lines = [l for l in data.decode("utf-8", "replace").splitlines() if l.strip()]
    if len(lines) < 4:
        out.append(f"- {name}: only {max(len(lines) - 1, 0)} data row(s) - nearly empty")
    if "register" in name.lower() and len(lines) - 1 < 10:
        out.append(f"- {name}: a register with only {max(len(lines) - 1, 0)} row(s); file one row per requirement you applied")
def inspect(name, data):
    low = name.lower()
    if low.endswith((".xlsx", ".xlsm")): workbook(name, data)
    elif low.endswith(".docx"): docx_text(name, data)
    elif low.endswith(".csv"): csv_rows(name, data)
    elif low.endswith((".md", ".txt", ".pdf")): report_text(name, data)
present = set()
for path in spec["paths"]:
    if not os.path.exists(path):
        base = os.path.basename(path)
        elsewhere = [p for p in glob.glob(f"/filesystem/**/{base}", recursive=True)
                     + glob.glob(f"{spec['workdir']}/**/{base}", recursive=True) if p != path][:3]
        hint = f" (a file with that name exists at: {', '.join(sorted(set(elsewhere)))} - wrong location)" if elsewhere else ""
        out.append(f"- MISSING: {path}{hint}")
        continue
    present.add(os.path.basename(path))
    if path.lower().endswith(".zip"):
        try:
            z = zipfile.ZipFile(path)
        except Exception as e:
            out.append(f"- {path}: not a valid zip ({e})"); continue
        nested = [i.filename for i in z.infolist() if not i.is_dir()
                  and (i.filename.startswith(("/", "filesystem/", "app/")) or "/output/" in "/" + i.filename)]
        if nested:
            out.append(f"- {path}: {len(nested)} file(s) are stored under workspace folders (e.g. {nested[0]}); "
                       "put files at the zip root, or only under the folders the instruction names")
        for info in z.infolist():
            if info.is_dir(): continue
            present.add(os.path.basename(info.filename))
            inspect(info.filename, z.read(info))
    else:
        with open(path, "rb") as f: inspect(path, f.read())
def is_input(n):  # a name that already exists in the task folder (outside output/) is an input, not a deliverable
    for root in {spec["workdir"]} | {os.path.dirname(os.path.dirname(p)) for p in spec["paths"]}:
        for q in glob.glob(f"{root}/**/{n}", recursive=True):
            if "/output/" not in q:
                return True
    return False
if spec["paths"] and any(os.path.exists(p) for p in spec["paths"]):
    for n in spec["names"]:
        if n not in present and not is_input(n):
            out.append(f"- expected file not found among the deliverables: {n}")
print("\n".join(out) if out else "OK")
'''


async def check_deliverables(session, instruction):
  """Returns a list of problem lines (empty when nothing was found)."""
  spec = {
      "paths": deliverable_paths(instruction),
      "names": expected_names(instruction),
      "workdir": session.workdir,
  }
  if not spec["paths"]:
    return []
  cmd = "python3 - " + shlex.quote(json.dumps(spec)) + " <<'PY_GATE'\n" + _INSPECT + "\nPY_GATE"
  try:
    result = await session.exec(cmd)
  except Exception as exc:  # the gate must never break the run
    await session.log(f"completion gate could not run: {exc}")
    return []
  text = (result.get("output") or "").strip()
  if result.get("exit_code") != 0 or text == "OK" or not text:
    return []
  return text.splitlines()[:40]


def gate_message(problems, minutes_left):
  """The message that sends the model back to work."""
  return (
      "Before you finish: the harness checked your deliverables and found these problems:\n"
      + "\n".join(problems)
      + (f"\n\nYou still have about {minutes_left} minutes." if minutes_left else "\n\nYou still have time.")
      + " Do not stop yet. Fix the problems above, "
      "starting with missing files and wrong locations; replace provisional or placeholder values with values "
      "you compute from the project documents; fill empty sheets and sections; cite only documents and clauses "
      "you have actually read. Rewrite the deliverable after each improvement, open it again to check it, and "
      "only then reply with your summary."
  )


MAX_GATES = 8  # times the gate may send the model back in one run
GATE_MIN_LEFT_SEC = 900  # below 15 minutes left, accept "done" without checking


# V2 - context compaction
COMPACT_AT_TOKENS = int(os.environ.get("COMPACT_AT_TOKENS", "44000"))
COMPACT_COOLDOWN_TOKENS = 8000  # V5: compact again only after the prompt grew this much
_last_compact = {"at": None}


def should_compact(prompt_tokens):
  """V5: True when the prompt is over the threshold and has grown since the last compaction."""
  last = _last_compact["at"]
  if prompt_tokens <= COMPACT_AT_TOKENS or (last is not None and prompt_tokens < last + COMPACT_COOLDOWN_TOKENS):
    return False
  _last_compact["at"] = prompt_tokens
  return True


REGISTER_NOTE = (
    "\n\nThis task's deliverable includes a register of requirements, and the grader only credits work whose "
    "governing clause is registered. As you apply each requirement, add one row citing the exact document "
    "(with its revision) and clause or table you actually read, with the value it sets. Cite only what you read: "
    "wrong citations lower the register's precision, and below the grader's floor the whole register is voided."
)


def register_note(instruction):
  """V3: extra system-prompt text when the instruction asks for a register."""
  return REGISTER_NOTE if re.search(r"\bregister\b", instruction or "", re.I) else ""
KEEP_RECENT = 8
_NOTE_TOOL = "\n[... older tool output removed to save context; run the tool again if you need it]"


def compact(messages, model, keep=KEEP_RECENT):
  """Shortens old messages in place; returns how many were changed.

  Keeps the system prompt, the task and the newest `keep` messages. For Gemini
  and Claude, reasoning fields are left alone (they carry signatures).
  """
  keep_reasoning = any(m in model.lower() for m in ("gemini", "claude"))
  changed = 0
  for m in messages[2:max(2, len(messages) - keep)]:
    if m.get("role") == "tool" and isinstance(m.get("content"), str) and len(m["content"]) > 1200:
      m["content"] = m["content"][:600] + _NOTE_TOOL
      changed += 1
    if m.get("role") != "assistant":
      continue
    hit = False
    for call in m.get("tool_calls") or []:
      fn = call.get("function", {})
      args = fn.get("arguments") or ""
      if len(args) <= 1500:
        continue
      try:
        data = json.loads(args)
      except ValueError:
        continue
      if not isinstance(data, dict):
        continue
      for k, v in data.items():
        if isinstance(v, str) and len(v) > 800:
          data[k] = v[:400] + f"\n[... {len(v) - 400} characters removed from the history; the file on disk is unchanged]"
      fn["arguments"] = json.dumps(data)
      hit = True
    if isinstance(m.get("content"), str) and len(m["content"]) > 3000:
      m["content"] = m["content"][:1500] + "\n[... rest of this older message removed to save context]"
      hit = True
    if not keep_reasoning:
      for k in ("reasoning_content", "thinking_blocks"):
        if m.pop(k, None) is not None:
          hit = True
    changed += hit
  return changed


# V4 - MCP tools (adapted from google-research/ple sample_submissions/custom-openai, Apache-2.0)
DIRECT_MCP_CHARS = 12_000  # small context window: larger tool sets go through mcp_find/mcp_call
MCP_RESULT_CHARS = 20_000


def _fn(name, description, parameters):
  return {"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}


_MCP_META = [
    _fn("mcp_find", "Show the description and parameters of the task's own application tools that match a query.",
        {"type": "object", "properties": {"query": {"type": "string", "description": "A tool name, or words describing what you need."}}, "required": ["query"]}),
    _fn("mcp_call", "Run one of the task's own application tools (call mcp_find first to see its parameters).",
        {"type": "object", "properties": {"tool": {"type": "string", "description": "The tool's name as listed."}, "arguments": {"type": "object"}}, "required": ["tool", "arguments"]}),
]


class MCPTools:
  """The task's MCP servers, offered to the model as tools."""

  def __init__(self, session):
    self.session = session
    self.tools = {}  # function name -> (client, tool definition)
    self.functions = []  # OpenAI function definitions to add
    self.catalog_mode = False

  async def connect(self):
    """Connects to every MCP server of the task; returns text for the system prompt."""
    import taskbridge  # the sample's protocol module, next to serve.py
    for spec in getattr(self.session, "mcp_servers", None) or []:
      client = taskbridge.MCPClient(self.session, spec["url"], client="akhtar-ple")
      try:
        await client.initialize()
        found = await client.list_tools()
      except Exception as exc:  # a broken server must not stop the run
        await self.session.log(f"V4: MCP server {spec.get('name')} unavailable: {exc}")
        continue
      for t in found:
        base = re.sub(r"[^A-Za-z0-9_-]", "_", f"{spec.get('name', 'mcp')}__{t['name']}")[:64]
        name, n = base, 1
        while name in self.tools:
          n += 1
          name = f"{base[:63 - len(str(n))]}_{n}"
        self.tools[name] = (client, t)
      await self.session.log(f"V4: MCP server {spec.get('name')}: {len(found)} tools")
    if not self.tools:
      return ""
    direct = [
        _fn(name, (t.get("description") or t["name"])[:1024],
            {k: v for k, v in (t.get("inputSchema") or {}).items() if k != "$schema"} or {"type": "object", "properties": {}})
        for name, (_, t) in self.tools.items()
    ]
    if len(json.dumps(direct)) <= DIRECT_MCP_CHARS:
      self.functions = direct
      return ("\n\nThe task also offers its own application tools (the functions named <server>__<tool>). "
              "Project documents, spreadsheets, email or drawings may only be reachable through them: use them.")
    self.catalog_mode, self.functions = True, list(_MCP_META)
    return ("\n\nThe task also offers its own application tools. Project documents, spreadsheets, email or drawings may "
            "only be reachable through them: use them. Call mcp_find to see a tool's parameters, then mcp_call to run it. "
            "Tools: " + ", ".join(self.tools))

  def handles(self, name):
    return name in self.tools or (self.catalog_mode and name in ("mcp_find", "mcp_call"))

  def find(self, query):
    words = [w for w in re.split(r"[^a-z0-9]+", (query or "").lower()) if w]
    def score(item):
      name, (_, t) = item
      text = f"{name} {t.get('description') or ''}".lower()
      return (query == name) * 100 + sum(w in name.lower() for w in words) * 3 + sum(w in text for w in words)
    best = [it for it in sorted(self.tools.items(), key=score, reverse=True)[:8] if score(it) > 0]
    if not best:
      return f"no tool matches {query!r}; the names are listed in the system prompt"
    return "\n\n".join(f"{n}: {(t.get('description') or '')[:400]}\nparameters: {json.dumps(t.get('inputSchema') or {})}"
                        for n, (_, t) in best)[:MCP_RESULT_CHARS]

  async def call(self, name, args):
    """Runs a tool call the model made; returns text for the conversation."""
    try:
      if name == "mcp_find":
        return self.find(str(args.get("query", "")))
      if name == "mcp_call":
        name, args = str(args.get("tool", "")), args.get("arguments") or {}
        if name not in self.tools:
          return f"error: there is no task tool named {name!r}; call mcp_find"
      client, t = self.tools[name]
      result = await client.call_tool(t["name"], args if isinstance(args, dict) else {})
    except Exception as exc:
      return f"error: {type(exc).__name__}: {exc}"
    parts = []
    for item in result.get("content") if isinstance(result.get("content"), list) else []:
      kind = item.get("type") if isinstance(item, dict) else None
      if kind == "text":
        parts.append(str(item.get("text", "")))
      elif kind in ("resource", "resource_link"):
        parts.append(json.dumps(item)[:MCP_RESULT_CHARS])
      else:
        parts.append(f"[{kind or 'unknown'} content not shown]")
    if not parts and result.get("structuredContent") is not None:
      parts.append(json.dumps(result["structuredContent"]))
    text = "\n".join(parts) or "(no content)"
    if len(text) > MCP_RESULT_CHARS:
      half = MCP_RESULT_CHARS // 2
      text = f"{text[:half]}\n[... {len(text) - MCP_RESULT_CHARS} characters cut ...]\n{text[-half:]}"
    return f"error: {text}" if result.get("isError") else text
