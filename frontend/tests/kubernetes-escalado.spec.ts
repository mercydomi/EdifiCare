import { test, expect } from '@playwright/test'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { execFile } from 'node:child_process'
import { promisify } from 'node:util'

const ejecutar=promisify(execFile)
const clave=readFileSync(resolve(process.cwd(),'../.env.demo'),'utf8')
  .split(/\r?\n/).find(l=>l.startsWith('DEMO_ADMIN_PASSWORD='))?.split('=').slice(1).join('=')

test('lecturas autenticadas durante el escalado de Finance',async ({page})=>{
  if(!clave)throw new Error('Falta la contraseña local de demostración.')
  await page.goto('/login')
  await page.locator('#correo').fill('admin@example.com')
  const campo=page.locator('#password')
  try { await campo.fill(clave);await page.getByRole('button',{name:'Ingresar'}).click() }
  finally { if(await campo.count())await campo.fill('').catch(()=>{}) }
  await expect(page).toHaveURL(/\/admin$/)
  const solicitud=page.waitForRequest(r=>r.url().includes('/finance/api/periodos/')&&Boolean(r.headers().authorization))
  await page.goto('/admin/gastos')
  const autorizacion=(await solicitud).headers().authorization
  const prueba=async()=>page.evaluate(async (header)=>{
    try { const r=await fetch('/finance/api/periodos/',{headers:{Authorization:header},cache:'no-store'}); return r.status }
    catch { return 0 }
  },autorizacion)
  expect(await prueba()).toBe(200)
  const args=['--context','edificare','-n','edificare']
  const actual=await ejecutar('kubectl.exe',[...args,'get','deployment','finance','-o','jsonpath={.spec.replicas}'])
  expect(actual.stdout.trim()).toBe('1')
  let terminado=false
  const escalar=(async()=>{
    await ejecutar('kubectl.exe',[...args,'scale','deployment/finance','--replicas=2'])
    await ejecutar('kubectl.exe',[...args,'rollout','status','deployment/finance','--timeout=120s'])
  })().finally(()=>{terminado=true})
  const estados:number[]=[]
  const inicio=Date.now()
  do {
    estados.push(await prueba())
    await page.waitForTimeout(200)
  } while((!terminado || Date.now()-inicio<10_000) && Date.now()-inicio<130_000)
  await escalar
  const exitos=estados.filter(x=>x===200).length
  const fallos=estados.length-exitos
  console.log(`Lecturas durante escalado: ${exitos} HTTP 200, ${fallos} fallidas; réplicas finales: 2`)
  expect(exitos).toBeGreaterThan(0)
  expect(fallos).toBe(0)
})
