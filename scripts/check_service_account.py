import json, os, sys
p = os.path.join(os.path.dirname(__file__), '..', 'winged-zodiac-476403-b6-81653dbf0bd3.json')
p = os.path.normpath(p)
if not os.path.exists(p):
    print('File not found:', p)
    sys.exit(2)
with open(p,'r',encoding='utf-8') as f:
    data=json.load(f)
required = ['type','project_id','private_key_id','private_key','client_email','client_id','token_uri']
missing = [k for k in required if k not in data]
print('Missing fields:', missing)
print('Type:', data.get('type'))
client_email = data.get('client_email','')
expected_domain = f"{data.get('project_id')}.iam.gserviceaccount.com"
looks_ok = client_email.endswith('@'+expected_domain) or client_email.endswith('@{}.iam.gserviceaccount.com'.format(data.get('project_id')))
print('client_email looks ok:', looks_ok)
print('client_email:', client_email)
