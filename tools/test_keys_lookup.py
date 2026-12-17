from pathlib import Path
from lupa.luajit21 import LuaRuntime
s=Path(__file__).resolve().parents[1].joinpath('X-TOOL.lua').read_text('utf8')
l=LuaRuntime()
l.compile(s)
def section(a,b):
 i=s.index(a)
 return s[i:s.index(b,i)]
def module(name):
 return l.execute(section('sources["'+name+'.lua"] = function()', '\n    end\n    sources[').split('\n',1)[1])
l.globals().Patch=module('function_key_patch')
l.globals().Prefs=module('preferences')
assert module('setup_questions').byId.blockF7.key=='blockF7'
l.execute("""
local p=setmetatable({data={main={blockF1F4=true}}},{__index=Prefs})
p:validate()
assert(p.data.main.blockF1 and p.data.main.blockF4 and p.data.main.blockF5 and p.data.main.blockF7)
p.data.main.blockF4=false;p:validate();assert(not p.data.main.blockF4 and p.data.main.blockF1)
for _,v in ipairs({{0x31DF13,0x713F2,0x797E,0x71369,0x59},{0xCC4D0,0x752E2,0x79A4,0x75259,0xD9}})do
 local mem={[0]=0x5A4D,[60]=128,[128]=0x4550,[168]=v[1],[v[3]]=115,[v[4]]=116}
 for i,b in ipairs({232,v[5],96,255,255})do mem[v[2]+i-1]=b end
 local obj=Patch.new({sampGetBase=function()return 10 end,readMemory=function(a)return mem[a-10]end,
 writeMemory=function(a,_,b)mem[a-10]=b end},error)
 for mask=0,7 do
  local a,b,c=mask%2==1,mask%4>=2,mask>=4
  obj:update(a,b,c)
  assert(mem[v[2]]==(a and 144 or 232) and mem[v[3]]==(b and 0 or 115) and mem[v[4]]==(c and 0 or 116))
 end
 obj:stop();assert(mem[v[2]]==232 and mem[v[3]]==115 and mem[v[4]]==116)
end
Runtime={};View={moneyOpen={[0]=false}};integration={canServerCommand=function()return true end}
ip_preview_window_state={[0]=true};standalone_ip=true
""" + section('function integration.closeCard(parent)','function View.drawMoney()')+section('function Runtime:closeOnEscape','function Runtime:nativeCallback')+"""
local chatOpen=false
local rt=setmetatable({modules={lookup={bridge=integration}},api={sampIsChatInputActive=function()return chatOpen end,
 sampIsDialogActive=function()return false end},call=function(_,m,f,...)return f(...)end},{__index=Runtime})
View.moneyOpen[0]=true;View.focusedCard=View.moneyOpen
assert(rt:closeOnEscape(256,27) and not View.moneyOpen[0])
assert(rt:closeOnEscape(256,27) and ip_preview_window_state[0])
assert(rt:closeOnEscape(257,27))
chatOpen=true;assert(not rt:closeOnEscape(256,27));chatOpen=false
assert(rt:closeOnEscape(256,27) and not ip_preview_window_state[0])
assert(rt:closeOnEscape(257,27) and not rt:closeOnEscape(256,27))
""")
l.execute(r"""
local sent={}
local nick='Test_Player'
local function same(s)return s end
local trim,cp1251_to_utf8,utf8_to_cp1251,strip_color_tags=same,same,same,same
utf8_to_cp1251=function(s)
    if s:sub(1,3)=='/a ' then return s end
    return (s:gsub('[\208\209][\128-\191]','x'))
end
local function sampIsPlayerConnected(id)return id==275 end
local function sampGetPlayerNickname()return nick end
local function sampGetMaxPlayerId()return 300 end
local function syncAccess()end
local function wait()end
local function getGameTimer()return 12 end
local lua_thread={create=function(f)f()end}
local function sampSendDialogResponse()return true end
local function sampSendChat(c)sent[#sent+1]=c end
""" + section('function View.trackMoney(command)','function View.beginCard(')+r"""
local d={title=nick,button1='Закрыть',button2='',id=0,text='Наличные деньги: 62976960 $\nОсн. банковский счёт: 145033 $\nВременный З/П счёт: 0 $\nНа всех доп. банк. счетах: 28658332 $\nНет бизнеса\nНет АЗС'}
View.adminMoney('275')
assert(sent[1]=='/money 275')
nick='Other';View.receiveMoney(d);assert(#sent==1)
nick=d.title;View.receiveMoney(d)
assert(sent[2]:find('/a [X-T] Test_Player[275]',1,true) and sent[2]:find('62 976 960',1,true))
assert(sent[2]=='/a [X-T] Test_Player[275] | Наличные: 62 976 960 $ | Банк: 145 033 $',sent[2])
assert(#sent==3 and sent[3]=='/a [X-T] З/П: 0 $ | Доп. счета: 28 658 332 $ | Бизнес: нет | АЗС: нет',sent[3])
assert(not View.moneyOpen[0])
local n=#sent;View.receiveMoney(d);assert(#sent==n)
View.trackMoney('/money 275');View.receiveMoney(d);assert(View.moneyOpen[0] and #sent==n)
""")
