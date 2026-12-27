import os, json, urllib.request
url = os.environ['OLLAMA_URL'].rstrip('/')
req = urllib.request.Request(url+'/api/chat', data=json.dumps({'model':os.getenv('MODEL','gpt-oss:20b'),'messages':[{'role':'user','content':'Explain RAG in three sentences.'}],'stream':False}).encode(),headers={'Authorization':'Bearer '+os.environ['API_KEY'],'Content-Type':'application/json'})
with urllib.request.urlopen(req, timeout=600) as r:
    print(json.load(r)['message']['content'])
