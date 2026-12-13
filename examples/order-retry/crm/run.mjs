import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {execFileSync} from 'node:child_process';
import pg from 'pg';

import {testFlow} from './test.mjs';
const bin=resolve(process.env.PG_BIN||'node_modules/@embedded-postgres/darwin-arm64/native/bin');
const tmp=fs.mkdtempSync('/tmp/slot-check-'),pgdata=join(tmp,'data'),log=join(tmp,'postgres.log');
const env={PATH:'/usr/bin:/bin',LC_ALL:'C',TZ:'UTC',HOME:tmp};
const run=(tool,...args)=>execFileSync(join(bin,tool),args,{env,encoding:'utf8',stdio:['ignore','pipe','pipe'],timeout:35000});
let started=false,pool;
try{
 fs.chmodSync(tmp,0o700);
 run('initdb','-D',pgdata,'--no-locale','--encoding=UTF8','--username=slot_tester','--auth-host=reject','--auth-local=trust','--no-sync');
 fs.appendFileSync(join(pgdata,'postgresql.conf'),"\nlisten_addresses=''\nunix_socket_directories='"+tmp+"'\nunix_socket_permissions=0700\ntimezone='UTC'\nstatement_timeout=12000\n");
 run('pg_ctl','-D',pgdata,'-l',log,'-w','-t','24','start');started=true;
 pool=new pg.Pool({host:tmp,database:'postgres',user:'slot_tester',port:5432,max:18,ssl:false,connectionTimeoutMillis:5000});
 const version=(await pool.query('SHOW server_version')).rows[0].server_version;
 console.log('PostgreSQL',version);
 await pool.query(fs.readFileSync('crm/schema.sql','utf8'));
 const stats=await testFlow(pool);
 const report={version,scope:'Synthetic data. Private socket only. No live CRM or messaging integration.',...stats};
 fs.writeFileSync('crm/results.json',JSON.stringify(report,null,2)+'\n');console.log(stats.checks.length,'checks passed');
} catch(e){console.error(e.message,e.stderr??'',fs.existsSync(log)?fs.readFileSync(log,'utf8').slice(-670):'');process.exitCode=1}
finally{
 if(pool)await pool.end();
 if(started)run('pg_ctl','-D',pgdata,'-m','fast','-w','stop');
 if(!fs.existsSync(join(pgdata,'postmaster.pid'))&&/^\/tmp\/slot-check-[a-zA-Z0-9]{6}$/.test(tmp))fs.rmSync(tmp,{recursive:true,force:false});
}
