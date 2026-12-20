from pathlib import Path
from lupa.luajit21 import LuaRuntime

root = Path(__file__).resolve().parents[1]
code = (root / 'X-TOOL.lua').read_text('utf8')
lua = LuaRuntime()
lua.compile(code)
start = code.index('local Guard={}', code.index('sources["offban_guard.lua"]'))
lua.globals().Guard = lua.execute(code[start:code.index('return Guard\n', start)+12])
aegis = (root/'libraries/modules_aegis.lua').read_text('utf8')
queue = aegis[aegis.index('local function enqueue_outgoing_command'):aegis.index('ensure_data_dir = nil')]
switch = aegis[aegis.index('local function build_local_online_switch_result'):aegis.index('local function queue_switched_command_from_context')]
assert queue in code and switch in code
lua.execute("""
local nick='Test_User'
local function sampIsPlayerConnected(id)return id==73 end
local function sampGetPlayerNickname()return nick end
local rt={access={can=function(_,n)return n<=3 end,revision=function()return 1 end,
 displayLevel=function()return 3 end,require=function()return true end},
 api={os=os,sampIsPlayerConnected=sampIsPlayerConnected,sampIsDialogActive=function()return false end}}
function rt:message(s)self.error=s end
function rt:send(_,_,cmd)self.sent=cmd;return true end
for _,owner in ipairs({'manual','aegis','queue'})do
 for _,verb in ipairs({'/ban','/sban','/BAN'})do
  local g=Guard.new(rt)
  assert(not g:enqueue(owner,'sampSendChat',verb..' 73 5 test'))
  g:update();assert(not rt.sent and #g.queue==0)
  for _,bad in ipairs({' 74 5 test',' 73 31 test',' 73 0 test',' 73 test'})do
   rt.error=nil
   assert(g:enqueue(owner,'sampSendChat',verb..bad) and rt.error and #g.queue==0)
  end
 end
 for _,pair in ipairs({{'/offban','Test_User'},{'/offban','73'},{'/sban','Test_User'}})do
  local g=Guard.new(rt)
  assert(g:enqueue(owner,'sampSendChat',pair[1]..' '..pair[2]..' 5 test'))
  g:update();assert(rt.sent=='/baninfo '..pair[2]);rt.sent=nil
 end
end
local state={outgoing_queue={},next_outgoing_at=0,bypass_outgoing_hook=0}
local sent={}
local integration={access=rt.access,commandAllowed=function()return true end,
 sendBan=function(c)table.insert(sent,c)end}
local function sampSendChat(c)table.insert(sent,c)end
local function trim(s)return s end
local function lower(s)return s:lower() end
local function debug_message()end
local function message()end
local function utf8_to_cp1251(s)return s end
local function should_send_pre_punish_notice()return true end
local function get_pre_punish_notice_lines()return {'notice'} end
local function should_watch_database_lookup_result()return false end
local function should_watch_punishment_conflict()return true end
local function build_online_offline_switch_context()end
local function get_stackable_term_context()end
local OUTGOING_QUEUE_INTERVAL=0
local SETTINGS={auto_switch_online_offline=true}
""" + queue + switch + """
for _,verb in ipairs({'/offban','/sban'})do
 assert(not build_local_online_switch_result({kind=verb,target_name=nick},verb..' Test_User 5 test'))
end
for _,verb in ipairs({'/ban','/sban'})do
 local cmd=verb..' 73 5 test'
 for _,changed in ipairs({true,false})do
  sent={};nick='Test_User'
  queue_pre_punish_bundle({target_id=73,target_name=nick,kind=verb},cmd,'auto-confirm')
  process_outgoing_queue()
  assert(sent[1]=='/ans 73 notice')
  if changed then nick='Another_User' end
  process_outgoing_queue()
  assert(#state.outgoing_queue==0 and not state.awaiting_punishment_guard_context)
  assert((changed and #sent==1) or (not changed and sent[2]==cmd))
 end
end
""")
print('Ban routing and delayed ID checks passed')
