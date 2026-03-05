"""
inject_bes006.py — injects Ben's Electric Solutions data into dashboard/index.html
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
acc_dir = os.path.join(BASE, 'outputs', 'accounts', 'BES-006')

with open(os.path.join(acc_dir, 'v1', 'account_memo.json'), 'r', encoding='utf-8') as f:
    v1 = json.load(f)

with open(os.path.join(acc_dir, 'v2', 'account_memo.json'), 'r', encoding='utf-8') as f:
    v2 = json.load(f)

with open(os.path.join(acc_dir, 'v2', 'agent_spec.json'), 'r', encoding='utf-8') as f:
    spec = json.load(f)

with open(os.path.join(acc_dir, 'v2', 'system_prompt.txt'), 'r', encoding='utf-8') as f:
    prompt = f.read()

with open(os.path.join(acc_dir, 'changes.md'), 'r', encoding='utf-8') as f:
    changelog = f.read()

# Escape backticks for JS template literals
def esc(s):
    return s.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')

js_block = (
    '\n    "BES-006": {\n'
    '      name: "Ben\'s Electric Solutions", industry: "Electrical", color: "#d97706", bg: "#fef3c7",\n'
    '      v1: ' + json.dumps(v1) + ',\n'
    '      v2: ' + json.dumps(v2) + ',\n'
    '      spec: ' + json.dumps(spec) + ',\n'
    '      prompt: `' + esc(prompt) + '`,\n'
    '      changelog: `' + esc(changelog) + '`\n'
    '    },\n'
)

html_path = os.path.join(BASE, 'dashboard', 'index.html')
with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

MARKER = 'const ACCOUNT_DATA = {'

if '"BES-006"' in html:
    print("BES-006 already in dashboard — skipping.")
else:
    html = html.replace(MARKER, MARKER + js_block, 1)
    # Update counts
    html = html.replace('6 demo calls', '6 demo calls')  # no-op guard
    html = html.replace('5 demo calls', '6 demo calls')
    html = html.replace('5 onboarding updates', '6 onboarding updates')
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Dashboard updated with BES-006 successfully!")
