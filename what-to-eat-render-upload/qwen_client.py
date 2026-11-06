"""本地网页使用的千问客户端；凭证只在后端读取。"""
import json,os,re,time,urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def key_available():
    return bool(os.environ.get('QWEN_API_KEY')) or (ROOT/'吃什么API key.txt').is_file()

def invoke(messages):
    key=os.environ.get('QWEN_API_KEY','').strip()
    if not key:
        raw=(ROOT/'吃什么API key.txt').read_text(encoding='utf-8-sig')
        found=list(dict.fromkeys(re.findall(r'sk-[A-Za-z0-9._-]+',raw)))
        if len(found)!=1:raise ValueError('API凭证无效')
        key=found[0]
    body=dict(model=os.environ.get('QWEN_MODEL','qwen3.8-flash'),messages=messages,stream=False,max_tokens=7000,enable_thinking=False,response_format={'type':'json_object'})
    base_url=os.environ.get('QWEN_BASE_URL','').strip() or ('https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1' if key.startswith('sk-sp-') else 'https://maas.qianwenaiapi.com/compatible-mode/v1')
    req=urllib.request.Request(base_url.rstrip('/')+'/chat/completions',data=json.dumps(body,ensure_ascii=False).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    started=time.monotonic()
    with urllib.request.urlopen(req,timeout=100) as response:raw=json.load(response)
    return raw,raw['choices'][0]['message']['content'],round(time.monotonic()-started,2)
