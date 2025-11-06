import re, asyncio
from telegram import Bot

s = open('.env','r',encoding='utf-8').read()
m = re.search(r'^TELEGRAM_BOT_TOKEN\s*=\s*(.+)$', s, flags=re.M)
if not m:
    print('TELEGRAM_TOKEN_NOT_FOUND')
else:
    token = m.group(1).strip()
    async def main():
        b = Bot(token)
        me = await b.get_me()
        print(f"id={me.id} username={getattr(me,'username',None)} name={getattr(me,'first_name',None)}")
    asyncio.run(main())
