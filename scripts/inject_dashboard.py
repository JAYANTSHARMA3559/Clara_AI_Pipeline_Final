import json

account_id = 'BES-006'
acc_dir = f'outputs/accounts/{account_id}'

try:
    with open(f'{acc_dir}/v1/memo.json', 'r') as f: v1 = json.load(f)
    with open(f'{acc_dir}/v2/memo.json', 'r') as f: v2 = json.load(f)
    with open(f'{acc_dir}/v2/agent_spec.json', 'r') as f: spec = json.load(f)
    with open(f'{acc_dir}/v2/system_prompt.txt', 'r') as f: prompt = f.read()
    with open(f'{acc_dir}/changes.md', 'r') as f: changelog = f.read()
except Exception as e:
    print("Error reading outputs:", e)
    exit(1)

escaped_prompt = prompt.replace('`', '\\`')
escaped_changelog = changelog.replace('`', '\\`')

js_str = f'''
    "{account_id}": {{
      name: "Ben's Electric Solutions", industry: "Electrical", color: "#d97706", bg: "#fef3c7",
      v1: {json.dumps(v1)},
      v2: {json.dumps(v2)},
      spec: {json.dumps(spec)},
      prompt: `{escaped_prompt}`,
      changelog: `{escaped_changelog}`
    }},
'''

html_path = 'dashboard/index.html'
with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

# Make sure we don't insert it twice
if account_id not in html:
    html = html.replace('const ACCOUNT_DATA = {', 'const ACCOUNT_DATA = {' + js_str)
    
    # Also update the dashboard counts
    html = html.replace('5 demo calls', '6 demo calls')
    html = html.replace('5 onboarding updates', '6 onboarding updates')

    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Dashboard updated successfully!")
else:
    print("Dashboard already contains this account.")
