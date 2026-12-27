import {createServer} from "node:http";
import service from "../worker/index.js";
const opt=flag=>{const i=process.argv.indexOf(flag);return i<0?undefined:process.argv[i+1]};
createServer(async (req,res)=>{
 const url = new URL(req.url,'http://localhost');
 const options={method:req.method,headers:req.headers};
 if (req.method!=='HEAD' && req.method!=='GET') Object.assign(options,{body:req,duplex:'half'});
 const r=await service.fetch(new Request(url, options));
 res.writeHead(r.status,Object.fromEntries(r.headers));
 res.end(Buffer.from(await r.arrayBuffer()));
}).listen(Number(opt('--port')||process.env.PORT||3000),opt('--host')||'127.0.0.1');
