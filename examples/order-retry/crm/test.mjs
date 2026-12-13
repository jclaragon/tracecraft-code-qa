import assert from 'node:assert/strict';
export async function testFlow(pool){
 const checks=[],query=(s,a)=>pool.query(s,a).then(r=>r.rows);
 const check=(name,actual,expected)=>{assert.deepEqual(actual,expected);checks.push(name)};
 const seed=()=>query("INSERT INTO delivery(ref,parent) VALUES ('customer:8',NULL),('order:1','customer:8'),('order:2','customer:8') ON CONFLICT DO NOTHING");
 const claim=()=>query(`WITH ready AS (
 SELECT d.ref FROM delivery d WHERE (d.status='queued' OR (d.status='working' AND d.expires<now()))
 AND (parent IS NULL OR EXISTS (SELECT 1 FROM delivery p WHERE p.ref=d.parent AND p.status='sent'))
 ORDER BY d.ref LIMIT 1 FOR UPDATE OF d SKIP LOCKED)
 UPDATE delivery d SET status='working',expires=now()+interval '1 minute',attempt=attempt+1,issue=NULL
 FROM ready WHERE ready.ref=d.ref RETURNING d.ref,d.attempt`).then(rows=>rows[0]);
 const finish=(job,error=null)=>query(`UPDATE delivery SET status=CASE WHEN $3::text IS NULL THEN 'sent' ELSE 'review' END,
 issue=$3, expires=NULL WHERE ref=$1 AND attempt=$2 AND status='working' RETURNING ref`,[job.ref,job.attempt,error]);
 const crm=new Map();let inserts=0;
 function writeOnce(id){if(!crm.has(id))crm.set(id,++inserts)}
 await seed();await seed();
 check('Duplicate backfill suppressed',(await query('SELECT count(*)::int AS n FROM delivery'))[0].n,3);
 const customer=await claim();
 check('Customer first',customer.ref,'customer:8');
 check('Orders wait while customer in flight',await claim(),undefined);
 writeOnce(customer.ref);await finish(customer);
 const jobs=(await Promise.all(Array.from({length:8},claim))).filter(Boolean).sort((a,b)=>a.ref.localeCompare(b.ref));
 check('Eight workers claim two distinct orders',jobs.map(j=>j.ref),['order:1','order:2']);
 const [lost,failed]=jobs;
 writeOnce(lost.ref);
 await finish(failed,'CRM unavailable before write');
 check('Operator sees one recoverable failure',await query('SELECT * FROM exceptions'),[{ref:'order:2',attempt:1,issue:'CRM unavailable before write'}]);
 await query("UPDATE delivery SET expires=now()-interval '1 second' WHERE ref=$1",[lost.ref]);
 const retry=await claim();
 check('Expired lease recovered',retry,{ref:'order:1',attempt:2});
 check('Late original worker ignored',await finish(lost,'late response'),[]);
 writeOnce(retry.ref);await finish(retry);
 check('Lost confirmation did not duplicate order',inserts,2);
 const operatorRetry=()=>query("UPDATE delivery SET status='queued',issue=NULL WHERE ref=$1 AND status='review' RETURNING ref",[failed.ref]);
 check('Two retry clicks schedule only one attempt',(await Promise.all([operatorRetry(),operatorRetry()])).flat().length,1);
 const last=await claim();writeOnce(last.ref);await finish(last);
 await seed();
 check('Backfill after restart has no work',await claim(),undefined);
 check('All rows sent',(await query("SELECT count(*)::int n FROM delivery WHERE status='sent'"))[0].n,3);
 check('One simulated CRM record per external ID',inserts,3);
 return {checks,assumptions:'CRM simulated with unique external IDs. No real customer data or external calls. Simulated crash by expiring a worker lease.',rows:3,workers:8}
}
