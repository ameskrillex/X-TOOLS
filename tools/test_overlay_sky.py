from pathlib import Path
from lupa.luajit21 import LuaRuntime

root = Path(__file__).resolve().parents[1]
code = (root/'X-TOOL.lua').read_text(encoding='utf8')
lua = LuaRuntime()
lua.compile(code)
start = code.index('local function release_request_overlay_fonts()')
overlay = code[start:code.index('local function message(text, force)',start)]
assert overlay in (root/'libraries/modules_aegis.lua').read_text(encoding='utf8')
assert 'safe_draw_pending_request_overlay' not in code
lua.execute("""
local integration,SETTINGS={}, {show_request_overlay=true,enabled=true}
local state={pending_request={admin_name='Admin_Name'},request_queue={}}
local REQUEST_OVERLAY_SUBTITLE='pending'
local function trim(s)return s end
local function utf8_to_cp1251(s)return s end
local function isGamePaused()return false end
local isPauseMenuActive=isGamePaused
local function getScreenResolution()return 1920,1080 end
local draws,created,released=0,0,0
local function renderCreateFont()created=created+1;return created end
local function renderReleaseFont()released=released+1 end
local function renderGetFontDrawTextLength()return 100 end
local function renderFontDrawText()
    draws=draws+1
    integration.onD3DPresent()
end
local function sampAddChatMessage()end
local function print()end
""" + overlay + """
integration.onD3DPresent()
assert(draws==12 and created==2)
integration.onD3DDeviceLost()
integration.onD3DPresent()
assert(released==2 and draws==12)
integration.onD3DDeviceReset()
integration.onD3DPresent()
assert(draws==24 and created==4)
renderFontDrawText=function()error('device unavailable')end
integration.onD3DPresent()
assert(request_overlay_fault and state.pending_request and released==4)
integration.onD3DPresent()
assert(created==4)
""")
start=code.index('-- One-way calls into the native renderer.')
sky=code[start:code.index('\nreturn M',start)]
lua.execute("""
local real=require('ffi')
local calls,pin,install=0,true,1
local lib={bs_abi=function()return real.sizeof('XTSkyFrame')end,
 bs_error=function()return 0 end,bs_init=function()return 1 end,
 bs_install=function()return install end,bs_mode=function()return 3 end,
 bs_close=function()calls=calls+1 end,bs_diagnostic=function()return 'busy' end}
local mock=setmetatable({abi=function()return true end,load=function()return lib end,
 cast=function(_,x)return x end,C={GetModuleHandleExA=function(flags,address)
 assert(flags==5 and address==lib.bs_install);return pin and 1 or 0 end}},{__index=real})
local function require()return mock end
""" + sky + """
local sky=M.new(1,'test')
sky:close();sky:close();sky=nil
collectgarbage();collectgarbage();assert(calls==1)
M.new(1,'test');collectgarbage();collectgarbage();assert(calls==2)
install=0;assert(not pcall(M.new,1,'test'));assert(calls==3)
pin=false;assert(not pcall(M.new,1,'test'));assert(calls==3)
local h=real.new('void*[1]')
assert(real.C.GetModuleHandleExA(5,real.cast('const char*',real.C.GetModuleHandleExA),h)~=0)
""")
print('Overlay and sky lifecycle checks passed')

