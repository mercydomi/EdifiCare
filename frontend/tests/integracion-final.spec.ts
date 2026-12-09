import { test, expect, type Page } from '@playwright/test'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

const credenciales = Object.fromEntries(readFileSync(resolve(process.cwd(), '../.env.demo'), 'utf8')
  .split(/\r?\n/).filter(l => l.startsWith('DEMO_') && l.includes('='))
  .map(l => { const i=l.indexOf('='); return [l.slice(0,i),l.slice(i+1)] }))

async function login(page:Page, rol:'admin'|'residente') {
  await page.goto('/login')
  await page.getByLabel('Correo electrónico').fill(rol==='admin'?'claudia.salazar@fabre.example':'andrea.gutierrez@fabre.example')
  const clave=page.locator('#password')
  for(let intento=0;intento<4;intento++) {
    let estado=0, espera=0
    try {
      await clave.fill(credenciales[rol==='admin'?'DEMO_ADMIN_PASSWORD':'DEMO_RESIDENTE1_PASSWORD'])
      const [respuesta]=await Promise.all([page.waitForResponse(r=>r.url().includes('/api/session/login/')),page.getByRole('button',{name:'Iniciar sesión'}).click()])
      estado=respuesta.status(); espera=Number(respuesta.headers()['retry-after']||'60')
    } finally { if (await clave.isVisible().catch(()=>false)) await clave.fill('').catch(()=>{}) }
    if(estado!==429) break
    await page.getByRole('button',{name:'Entendido'}).click()
    await page.waitForTimeout(Math.min(60,espera+1)*1000)
  }
  await expect(page).toHaveURL(new RegExp('/'+rol+'$'))
}
async function logout(page:Page) {
  await page.locator('summary').click()
  await page.getByRole('button',{name:'Cerrar sesión'}).click()
  await expect(page).toHaveURL(/\/login$/)
}

test('flujo financiero aislado en navegador', async ({page}) => {
  const anio=3000+Math.floor(Math.random()*6000)
  const etiqueta=`11/${anio}`
  const codigo=`QA-${Date.now()}`
  await login(page,'admin')
  await page.goto('/admin/gastos')
  await page.getByRole('button',{name:'Nuevo periodo'}).click()
  const periodo=page.getByRole('dialog',{name:'Nuevo periodo'})
  await periodo.getByLabel('Año').fill(String(anio))
  await periodo.getByLabel('Mes').fill('11')
  await periodo.getByLabel('Vencimiento').fill(`${anio}-11-30`)
  await periodo.getByRole('button',{name:'Crear',exact:true}).click()
  await expect(periodo).toHaveCount(0)
  await expect(page.getByLabel('Periodo').locator('option:checked')).toContainText(etiqueta)
  for (const categoria of ['AGUA','LUZ','VIGILANCIA']) {
    await page.getByRole('button',{name:'Registrar gasto'}).click()
    const dialogo=page.getByRole('dialog',{name:'Gasto'})
    await dialogo.getByLabel('Categoría').selectOption(categoria)
    await dialogo.getByLabel('Descripción').fill(`Prueba aislada ${categoria} ${anio}`)
    await dialogo.getByLabel('Monto (S/)').fill('1000')
    await dialogo.getByLabel('Fecha del gasto').fill(`${anio}-11-01`)
    await dialogo.getByRole('button',{name:'Guardar'}).click()
    await expect(dialogo).toHaveCount(0)
  }
  await page.goto('/admin/cuotas')
  await page.getByLabel('Periodo').selectOption({label:`${etiqueta} · BORRADOR`})
  await page.getByRole('button',{name:'Previsualizar cuotas'}).click()
  await expect(page.getByText(/Total distribuido/)).toContainText('3,000.00')
  const filas = page.locator('tbody tr')
  await expect(filas).toHaveCount(16)
  const reparto = await filas.evaluateAll(rows => rows.map(row => {
    const c = Array.from(row.querySelectorAll('td'), cell => cell.textContent?.trim() || '')
    return {numero:c[0], coeficiente:Number(c[1].replace('%','')), centavos:Math.round(Number(c[2].replace(/[^\d.]/g,''))*100)}
  }))
  expect(reparto.reduce((total, x) => total + x.centavos, 0)).toBe(300000)
  expect(reparto.reduce((total, x) => total + Math.round(x.coeficiente * 10000), 0)).toBe(1000000)
  for (const x of reparto) expect(Math.abs(x.centavos - 300000 * x.coeficiente / 100)).toBeLessThan(1)
  const monto101 = reparto.find(x => x.numero === '101')!.centavos
  await page.getByRole('button',{name:'Generar cuotas mensuales'}).click()
  await page.locator('.swal2-popup').getByRole('button',{name:/continuar|generar|confirmar/i}).click()
  await expect(page.locator('tbody tr')).toHaveCount(16)
  await page.goto('/admin/pagos')
  await page.getByLabel('Periodo').selectOption({label:`${etiqueta} · GENERADO`})
  await page.getByRole('button',{name:'Registrar pago'}).click()
  const pago=page.getByRole('dialog',{name:'Registrar pago'})
  await expect(pago.getByLabel('Recibo').locator('option')).toHaveCount(17)
  const opcion101=pago.getByLabel('Recibo').locator('option').filter({hasText:'Dpto. 101 ·'})
  await pago.getByLabel('Recibo').selectOption((await opcion101.getAttribute('value'))!)
  await pago.getByLabel('Monto (S/)').fill((monto101 / 100).toFixed(2))
  await pago.getByLabel('Fecha de pago').fill('2026-12-01')
  await pago.getByLabel('Código de operación').fill(codigo)
  await pago.getByRole('button',{name:'Guardar'}).click()
  await expect(pago).toHaveCount(0)
  const fila=page.locator('tbody tr').filter({hasText:codigo})
  await expect(fila).toContainText('Por validar')
  await fila.getByRole('button',{name:'Validar'}).click()
  await page.locator('.swal2-popup').getByRole('button',{name:/continuar|validar|confirmar/i}).click()
  await expect(fila).toContainText('Validado')
  await page.goto('/admin/balance')
  await page.getByLabel('Periodo').selectOption({label:`${etiqueta} · GENERADO`})
  const formato = (centavos:number) => (centavos / 100).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})
  for(const [nombre,valor] of [['Ingresos recaudados',formato(monto101)],['Cuentas pendientes',formato(300000-monto101)],['Saldo de caja del periodo',formato(monto101)]])
    await expect(page.locator('div').filter({has:page.getByText(nombre,{exact:true})}).filter({hasText:valor}).first()).toBeVisible()
  await expect(page.locator('tbody tr').filter({hasText:'101'}).filter({hasText:'Pagada'})).toHaveCount(1)
  await logout(page)
  await login(page,'residente')
  await page.goto('/residente/recibos')
  const recibo=page.locator('article').filter({hasText:`Periodo ${etiqueta}`})
  await expect(recibo).toContainText('Pagada')
  await expect(recibo).toContainText('Saldo pendiente: S/ 0.00')
})

test('reserva confirmada y bloqueo de horario en calendario', async ({page}) => {
  const motivo=`Reserva QA ${Date.now()}`
  await login(page,'residente')
  await page.goto('/residente/reservas')
  await expect(page.getByLabel('Seleccionar área')).not.toHaveValue('')
  await page.getByRole('button',{name:'Mes siguiente'}).click()
  const dia=page.locator('button[aria-label*="reservas confirmadas"]').first()
  const fecha=(await dia.getAttribute('aria-label'))!.slice(0,10)
  await dia.click()
  const horario=page.getByRole('button',{name:/Disponible/}).first()
  const texto=(await horario.textContent())!.split(' · ')[0]
  await horario.click()
  const solicitud=page.getByRole('dialog',{name:'Solicitar reserva'})
  await solicitud.getByLabel('Motivo').fill(motivo)
  await solicitud.getByRole('button',{name:'Solicitar',exact:true}).click()
  await expect(solicitud).toHaveCount(0)
  await expect(page.locator('article').filter({hasText:motivo})).toContainText('Pendiente')
  await logout(page)
  await login(page,'admin')
  await page.goto('/admin/areas')
  const tarjeta=page.locator('article').filter({hasText:motivo})
  await expect(tarjeta).toBeVisible()
  await tarjeta.getByRole('button',{name:'Confirmar',exact:true}).click()
  await page.locator('.swal2-popup').getByRole('button',{name:/continuar|confirmar/i}).click()
  await expect(tarjeta).toContainText('Confirmada')
  await logout(page)
  await login(page,'residente')
  await page.goto('/residente/reservas')
  await page.getByRole('button',{name:'Mes siguiente'}).click()
  await expect(page.locator(`button[aria-label^="${fecha}, "]`)).not.toHaveAttribute('aria-label',`${fecha}, 0 reservas confirmadas`)
  await page.locator(`button[aria-label^="${fecha}, "]`).click()
  await expect(page.getByRole('button',{name:new RegExp(texto+'.*Reservado')})).toBeDisabled()
})

test('renovaciones simultáneas y cierre de sesión entre pestañas', async ({page,context}) => {
  await login(page,'admin')
  const otra=await context.newPage()
  await otra.goto('/admin')
  await expect(otra.getByRole('heading',{name:/Hola,/})).toBeVisible()
  await Promise.all([page.reload(),otra.reload()])
  await expect(page.getByRole('heading',{name:/Hola,/})).toBeVisible()
  await expect(otra.getByRole('heading',{name:/Hola,/})).toBeVisible()
  await logout(page)
  await expect(otra).toHaveURL(/\/login/)
})

test('recupera una solicitud que recibe 401 y mantiene la navegación', async ({page}) => {
  await login(page,'admin')
  let interceptada = false
  await page.route('**/finance/api/periodos/**', async route => {
    if (!interceptada) {
      interceptada = true
      await route.fulfill({status:401, contentType:'application/json', body:'{"detail":"token expired"}'})
    } else await route.continue()
  })
  const renovacion = page.waitForResponse(r => r.url().includes('/api/session/refresh/') && r.request().method() === 'POST')
  await page.goto('/admin/gastos')
  expect((await renovacion).status()).toBe(200)
  await expect(page.getByRole('heading',{name:'Gastos'})).toBeVisible()
  await page.goto('/admin/balance')
  await expect(page.getByRole('heading',{name:/Balance/})).toBeVisible()
  await page.reload()
  await expect(page.getByRole('heading',{name:/Balance/})).toBeVisible()
})
