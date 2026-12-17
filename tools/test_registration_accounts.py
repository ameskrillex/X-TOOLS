from pathlib import Path
from lupa.luajit21 import LuaRuntime

s=(Path(__file__).resolve().parents[1]/'X-TOOL.lua').read_text('utf8')
lua=LuaRuntime()
lua.compile(s)
lua.execute("""
main_window_state={};View={beginLookup=function()opened=true end}
integration={access={can=function(_,level)return level<=3 end}}
function ensure_script_access()return true end
function is_ip(v)return v~='' end
function trim(v)return v or '' end
function enqueue_query(k,v,m)table.insert(pending_queries,k..v)end
function set_status()end
function set_buffer_text()end
function clear_server_notice()end
function chat()end
pending_queries={}
auto_collect_state={[0]=false}
""" + s[s.index('build_full_collection_queue = function'):s.index('local function fill_account_summary_target')] +
s[s.index('function View.openRegistrationAccounts'):s.index('render_registration_preview_window = function()')] + """
local p={target='Player_Name',nick='Player_Name',source_query='Player_Name',reg_ip='192.0.2.1',last_ip='192.0.2.1'}
active_query={}
View.openRegistrationAccounts(p)
assert(not opened)
active_query=nil
View.openRegistrationAccounts(p)
assert(session==p and opened and session.scrollToAccounts and lookup_command=='cget')
assert(#pending_queries==2 and pending_queries[1]=='ip192.0.2.1' and pending_queries[2]=='lip192.0.2.1')
pending_queries={}
p.last_ip='192.0.2.2'
View.openRegistrationAccounts(p)
assert(#pending_queries==4)
pending_queries={}
auto_collect_state[0]=true
View.openRegistrationAccounts(p)
assert(#pending_queries==7 and session.history_auto)
""")
