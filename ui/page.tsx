// Copy to app/page.tsx or src/app/page.tsx in a fresh Next.js App Router project.
export const dynamic = 'force-dynamic'
type Brief = {
  plan: {cutoff:string;target:string;forecast:number;bake:number;carry:number;
         excess_proxy:number;last7_waste:Record<string,number>;winner:string;test:Record<string,number>}
  audit:{rows:number;units:number;cents:number}
  explanation:{answer:string;source:string}
}
export default async function Page() {
  let data:Brief
  try {
    const res=await fetch('http://127.0.0.1:8001/brief',{cache:'no-store',signal:AbortSignal.timeout(3000)})
    if(!res.ok) throw new Error('Snapshot unavailable')
    data=await res.json()
  } catch {
    return <main role="alert">No verified plan available. Use the manual count sheet.</main>
  }
  const {plan:p,audit:a,explanation:e}=data
  return <main style={{maxWidth:740,margin:"5vh auto",padding:24,lineHeight:1.6,fontFamily:"system-ui"}}>
    <small>RETAILIQ / SIMULATION / STORE A / {p.target}</small>
    <h1 style={{fontSize:38,fontWeight:700}}>Review {p.bake/6} trays of croissants</h1>
    <p>{p.forecast} projected sales · {p.carry} carried over · {p.bake} to bake</p>
    <p>Expected surplus at the point forecast: {p.excess_proxy}. Manager approval required.</p>
    <h2>Unsold units · Last seven days</h2>
    <ul>{Object.entries(p.last7_waste).map(([k,v])=><li key={k}>{k} · {v}</li>)}</ul>
    <h2>Evidence</h2><p>{e.answer} ({e.source})</p>
    <p>Source through {p.cutoff}. {p.winner} test MAE {p.test[p.winner]} units.</p>
    <p>Full history across both stores · {a.rows} rows · {a.units} units · CAD {(a.cents/100).toFixed(2)}</p>
  </main>
}
