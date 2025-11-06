import json
p='d:\\\\PycharmProjects\\\\flaskbot\\\\winged-zodiac-476403-b6-81653dbf0bd3.json'
with open(p,'r',encoding='utf-8') as f:
    data=json.load(f)
required=['type','project_id','private_key_id','private_key','client_email']
miss=[k for k in required if k not in data]
print('missing:', miss)
print('type:', data.get('type'))
print('project_id looks like:', data.get('project_id'))
print('client_email:', data.get('client_email'))
