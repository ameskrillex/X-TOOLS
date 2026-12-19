from pathlib import Path
from lupa.luajit21 import LuaRuntime

code = (Path(__file__).resolve().parents[1] / "X-TOOL.lua").read_text("utf8")
lua = LuaRuntime()
lua.compile(code)

def module(name):
    start = code.index('    sources["' + name + '"] = function()\n')
    start = code.index('\n', start) + 1
    return code[start:code.index('\n    end\n    sources[', start)]

lua.globals().Keys = lua.execute(module('keybinds.lua'))
lua.globals().air = lua.compile(module('modules/airbreak.lua'))
lua.execute("""
package.loaded.imgui={}
local disk={}
local storage={}
function storage:path(_,name) return name end
function storage:loadIni(default,path) return disk[path] or default end
function storage:saveIni(data,path) disk[path]=data;return true end
local function login()
    integration={storage=storage,service=function()return {}end,keys=Keys.new({},storage)}
    air()
    return integration.keys
end
local keys=login()
assert(keys.data.airbreak.key==50 and keys.data.airbreak.ctrl)
for _,choice in ipairs({{key=188},{key=77},{key=188,alt=true},{key=65,second=66},{key=0}})do
    assert(keys:commit('airbreak',choice,false))
    integration.onDisconnect()
    keys=login()
    local b=keys.data.airbreak
    assert(b.key==choice.key and b.second==(choice.second or 0) and b.alt==(choice.alt or false) and not b.ctrl,
        ('saved %d, loaded %d'):format(choice.key,b.key))
end
""")
