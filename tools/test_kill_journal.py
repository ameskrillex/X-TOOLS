from pathlib import Path
from lupa.luajit21 import LuaRuntime

source = (Path(__file__).resolve().parents[1] / 'X-TOOL.lua').read_bytes()
lua = LuaRuntime(encoding=None)
start = source.index(b'\n', source.index(b'sources["kill_journal.lua"]'))
lua.globals()[b'J'] = lua.execute(source[start:source.index(b'return J\n', start)+8])
lua.execute(br'''
local data=''
J.store={writeSnapshot=function(_,p,t)data=t end,read=function()return data end,append=function(_,p,t)data=data..t end}
local function hit(a,b,t)
 return J:record(math.floor(t/1000),('00:00:%02d'):format(math.floor(t/1000)),string.char(64+a),a,string.char(64+b),b,t)
end
J:start(1)
hit(1,2,1000);hit(3,4,2000);assert(not hit(2,1,4000))
assert(J.rows[1].paired and J.rows[3].paired and not J:page('rk'))
hit(2,3,5000);assert(J.flags.b.death=='00:00:01')
J:start(1,true);assert(#J.rows==4 and J.flags.b.death=='00:00:01')
J:start(2)
hit(3,2,1000);hit(1,2,7000);hit(2,1,7100)
assert(J.flags.b.death=='00:00:01' and J.rows[3].paired and J:page('rk'):find('00:00:01'))
J:start(3);hit(1,2,1000);hit(2,1,4001);assert(J.flags.b and not J.rows[2].paired)
J:start(4);hit(1,2,1000);hit(2,3,1100);assert(J.flags.b)
J:start(5);hit(1,2,1000);J:record(2,'00:00:02','Other',2,'A',1,2000);assert(not J.flags.other)
for i=1,20 do hit(4,5,3000+i) end
assert(J:page('2') and not J:page('3') and not J:page('bad'))
J:start(6)
local _,empty=J:history('A',1)
assert(#empty==0)
hit(1,2,1000)
local _,one=J:history('a',1)
assert(#one==1 and one[1]:find('B[2]',1,true))
hit(3,1,2000);hit(3,4,4000);hit(1,4,9000)
local header,rows=J:history('A',1)
assert(#rows==3 and rows[2]:find('C[3]',1,true))
assert(rows[3]:find('00:00:09') and rows[3]:find('00:00:02'))
assert(header:find('2 |') and header:find('1 |'))
J:stop();assert(not J:page('') and not J.active)
''')
