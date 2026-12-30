import sys, asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def check():
    params=StdioServerParameters(command=sys.executable,args=["-m","key.mcp_server"])
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as client:
            await client.initialize()
            names={t.name for t in (await client.list_tools()).tools}
            assert names=={"get_plan","waste_leaders"}
            for name in sorted(names):
                result=await client.call_tool(name,{})
                assert not result.isError
                print(name, result.content[0].text)
if __name__=="__main__":
    asyncio.run(check())
