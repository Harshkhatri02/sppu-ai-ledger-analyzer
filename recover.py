import os, re, json
log_path = r'C:\Users\dell\.gemini\antigravity\brain\85302daf-446b-4c1f-ae55-77185642d5c7\.system_generated\logs\overview.txt'

with open(log_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

output_dir = r'C:\Users\dell\Documents\AiAcademicAnalyzer'
print(f"Reading log: {log_path}")
files = {}

# We look for "TargetFile": "..." and "CodeContent": "..."
# since JSON formatting can span multiple lines, let's extract them properly.
content = "".join(lines)

# A more robust regex for JSON tool calls
matches = re.finditer(r'call:default_api:(?:write_to_file|replace_file_content|multi_replace_file_content).*?{(.*?)}', content, re.DOTALL)
for m in matches:
    # try basic extraction
    inner = m.group(1)
    
    # Very naive approach because the structure is complex inside the log.
    tf_match = re.search(r'TargetFile(?:\\"?:|:)\s*[\'"]?([^\'",\n]+)[\'"]?', inner)
    if tf_match:
        tf = tf_match.group(1).replace('\\\\', '\\')
        if not tf.lower().startswith('c:\\users\\dell\\documents\\aiacademicanalyzer\\'):
            continue
        
        # for write_to_file
        cc_match = re.search(r'CodeContent[\\":]+\s*(.*?)(?:",\s*"Description|",\s*"IsArtifact|"})', inner, re.DOTALL)
        if cc_match:
            code = cc_match.group(1)
            # unescape newlines 
            code = code.replace('\\n', '\n').replace('\\t', '\t').replace('\\r', '').replace('\\"', '"').replace('\\\\', '\\')
            files[tf] = code

print(f"Found {len(files)} files to recover:")
for filepath, text in files.items():
    print(filepath, "->", len(text), "chars")
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(text)
print("Recovery extracted!")
