from pathlib import Path
from lupa.luajit21 import LuaRuntime

source = Path(__file__).resolve().parents[1].joinpath("X-TOOL.lua").read_text(encoding="utf8")
lua = LuaRuntime()
def section(start, end):
    i = source.index(start)
    return source[i:source.index(end, i)]

for name, export in [('access','Access'),('preferences','Preferences')]:
    body=section('sources["'+name+'.lua"] = function()', 'return '+export+'\n')
    lua.globals()[export]=lua.execute(body.split('\n',1)[1]+'return '+export)

lua.execute("""
local now,nick,sends=0,'User',0
local api={getGameTimer=function()return now end,sampGetGamestate=function()return 3 end,
 sampGetPlayerIdByCharHandle=function()return true,1 end,sampGetPlayerNickname=function()return nick end,
 sampIsLocalPlayerSpawned=function()return true end}
local a=Access.new(api)
local function send() sends=sends+1 end
assert(a:waiting(1) and a:probeCurrentSession(send))
now=30000;assert(a:waiting(1) and a:probeCurrentSession(send))
now=60000;assert(not a:waiting(1) and not a:probeCurrentSession(send) and sends==2 and not a:canUseTools())
nick='Other';assert(a:waiting(3) and a:probeCurrentSession(send))
now=200000;assert(a:waiting(3))
now=240000;assert(not a:waiting(3))
assert(a:observe('onServerMessage',-65281,'Вы вошли как администратор уровня S3.'))
assert(a:canUseTools() and not a:waiting(3))
local p=setmetatable({data={main={}}},{__index=Preferences})
p:validate();assert(p.data.main.adminCheckMinutes==1)
p.data.main.adminCheckMinutes=80;p:validate();assert(p.data.main.adminCheckMinutes==30)
""")

lua.execute("""
local DATA={discordPendingRequests=0}
local CONST,APP,THREADS,CFG,integration={},{},{},{main={discord_enabled=true}},{featureAllowed=function()return true end}
local now,started,done,fail=0,0
local os={clock=function()return now end}
local function print()end
local function sampGetGamestate()return 3 end
local function isSafeGameRenderState()return true end
local function same(x)return x end
local trim,sanitizeWebhookUrl,stripZeroBytes,normalizeDiscordDebugText,normalizeDiscordErrorText=same,same,same,same,same
local function appendDiscordDebugLog()end
local function reportDiscordQueueError()end
local function tryUnloadAfterDiscordFlush()end
local effil=true
function APP.isDiscordWebhook()return true end
local function asyncDiscordHttpRequest(method,url,args,resolve,reject)
 started=started+1;assert(tonumber(args.data)==started and DATA.discordPendingRequests==1)
 done,fail=resolve,reject
end
""" + section('local function finishDiscordRequest()', 'local function finishDiscordSequenceWorker()') +
section('-- One HTTPS worker at a time','local function buildDiscordEmbedPayload') + """
for i=1,4 do assert(sendDiscordPayload('test',tostring(i))) end
APP.pumpDiscord();assert(started==0)
for i=1,4 do
 now=now+2;APP.pumpDiscord();assert(started==i)
 now=now+5;APP.pumpDiscord();assert(started==i)
 if i==2 then fail('test') else done(204,'','') end
 APP.pumpDiscord();assert(started==i)
end
assert(#DATA.discordQueue==0 and DATA.discordPendingRequests==0)
""")
