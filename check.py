import re, json
text = open('backend/parser.py').read()
# not using parser.py text, but let me check cache
data = json.load(open('backend/data_cache/latest.json'))
print("Hello")
