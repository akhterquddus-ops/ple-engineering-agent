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
def inspect(name, data):
    low = name.lower()
    if low.endswith((".xlsx", ".xlsm")): workbook(name, data)
    elif low.endswith((".md", ".txt", ".docx", ".pdf")): report_text(name, data)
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
