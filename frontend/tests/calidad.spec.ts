import { test, expect } from '@playwright/test'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

const credenciales = Object.fromEntries(readFileSync(resolve(process.cwd(), '../.env.demo'), 'utf8')
  .split(/\r?\n/).filter(linea => linea.startsWith('DEMO_') && linea.includes('='))
  .map(linea => { const i = linea.indexOf('='); return [linea.slice(0,i), linea.slice(i+1)] }))

test.describe('Calidad de navegación', () => {
  test('administrador general accede a su espacio y queda fuera del panel de edificio', async ({page}) => {
    await page.goto('/login')
    await page.getByLabel('Correo electrónico').fill('general@fabre.example')
    await page.getByLabel('Contraseña', {exact:true}).fill(credenciales.DEMO_GENERAL_PASSWORD)
    await page.getByRole('button', {name:'Iniciar sesión'}).click()
    await expect(page).toHaveURL(/\/general$/)
    await expect(page.getByText('Administración general').first()).toBeVisible()
    await page.goto('/admin')
    await expect(page).toHaveURL(/acceso-denegado/)
  })
  for (const perfil of [
    { correo:'claudia.salazar@fabre.example', clave:'DEMO_ADMIN_PASSWORD', inicio:'/admin',
      rutas:['/admin','/admin/departamentos','/admin/usuarios','/admin/gastos','/admin/cuotas','/admin/pagos','/admin/balance','/admin/areas','/admin/comunicados'] },
    { correo:'andrea.gutierrez@fabre.example', clave:'DEMO_RESIDENTE1_PASSWORD', inicio:'/residente',
      rutas:['/residente','/residente/recibos','/residente/pagos','/residente/balance','/residente/reservas','/residente/comunicados'] },
  ]) {
    test(`sesión y adaptación de ${perfil.inicio}`, async ({ page }, testInfo) => {
      const errores: string[] = []
      page.on('pageerror', error => errores.push(error.message))
      await page.goto('/login')
      await page.locator('#correo').fill(perfil.correo)
      const campo=page.locator('#password')
      try {
        await campo.fill(credenciales[perfil.clave])
        await page.getByRole('button', {name:'Iniciar sesión'}).click()
      } finally {
        if(await campo.count())await campo.fill('').catch(()=>{})
      }
      await expect(page).toHaveURL(new RegExp(perfil.inicio + '$'))
      await expect(page.getByRole('heading', {name:/Hola,/})).toBeVisible()
      await page.reload()
      await expect(page.getByRole('heading', {name:/Hola,/})).toBeVisible()
      for (const ancho of [360,390,768,1024,1366,1920]) {
        await page.setViewportSize({ width:ancho, height:900 })
        for (const ruta of perfil.rutas) {
          await page.goto(ruta)
          await expect(page.locator('main h1')).toBeVisible()
          await page.waitForLoadState('networkidle', {timeout: 20_000})
          await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(1)
        }
        await page.goto(perfil.inicio)
        await expect(page.getByRole('heading', {name:/Hola,/})).toBeVisible()
        await expect(page.getByText('Edificio Brindizi').first()).toBeVisible()
        await page.waitForLoadState('networkidle', {timeout: 20_000})
        if ([360,1366].includes(ancho)) await page.screenshot({path:testInfo.outputPath(`${perfil.inicio.slice(1)}-${ancho}.png`),fullPage:true})
      }
      await page.setViewportSize({width:1366,height:900})
      if(perfil.inicio === '/admin') {
        await page.goto('/admin/departamentos')
        await page.getByLabel('Buscar departamento').fill('101')
        await expect(page.getByRole('button',{name:'Editar 101'})).toBeVisible()
        await page.getByRole('button',{name:'Editar 101'}).click()
        await expect(page.getByRole('dialog',{name:'Departamento'})).toBeVisible()
        await page.keyboard.press('Escape')
        await expect(page.getByRole('dialog',{name:'Departamento'})).toHaveCount(0)
        await page.goto('/admin/gastos')
        await expect(page.getByRole('button',{name:'Registrar gasto'})).toBeEnabled()
        await page.getByRole('button',{name:'Registrar gasto'}).click()
        await expect(page.getByRole('dialog',{name:'Gasto'})).toBeVisible()
        await page.keyboard.press('Escape')
        await page.goto('/admin/cuotas')
        await expect(page.getByRole('button',{name:'Previsualizar cuotas'})).toBeEnabled()
        await page.getByRole('button',{name:'Previsualizar cuotas'}).click()
        await expect(page.getByText(/Total distribuido/)).toContainText(/3,000|3.000/)
        await page.goto('/admin/areas')
        const nombre='QA técnica '+Date.now()
        await page.getByRole('button',{name:'Nueva área'}).click()
        const dialogo=page.getByRole('dialog',{name:'Área común'})
        await dialogo.getByLabel('nombre',{exact:true}).fill(nombre)
        await dialogo.getByRole('button',{name:'Guardar'}).click()
        const tarjeta=page.locator('article').filter({hasText:nombre})
        await expect(tarjeta).toBeVisible()
        await tarjeta.getByRole('button',{name:'Editar'}).click()
        await page.getByRole('dialog',{name:'Área común'}).getByLabel('Capacidad',{exact:true}).fill('11')
        await page.getByRole('dialog',{name:'Área común'}).getByRole('button',{name:'Guardar'}).click()
        await expect(tarjeta).toContainText('Aforo: 11 personas')
        await tarjeta.getByRole('button',{name:'Desactivar'}).click()
        await page.locator('.swal2-popup').getByRole('button',{name:/continuar|desactivar|confirmar/i}).click()
        await expect(tarjeta).toContainText('Inactiva')
        await page.goto('/admin/comunicados')
        const titulo='Prueba de calidad '+Date.now()
        await page.getByRole('button',{name:'Nuevo comunicado'}).click()
        const aviso=page.getByRole('dialog',{name:'Comunicado'})
        await aviso.getByLabel('Título').fill(titulo)
        await aviso.getByLabel('Contenido').fill('Comunicado ficticio para verificar la interfaz.')
        await aviso.getByRole('button',{name:'Guardar borrador'}).click()
        const tarjetaAviso=page.locator('article').filter({hasText:titulo})
        await expect(tarjetaAviso).toBeVisible()
        await tarjetaAviso.getByRole('button',{name:'Publicar'}).click()
        await page.locator('.swal2-popup').getByRole('button',{name:/continuar|publicar|confirmar/i}).click()
        await expect(tarjetaAviso).toContainText('PUBLICADO')
        await tarjetaAviso.getByRole('button',{name:'Archivar'}).click()
        await page.locator('.swal2-popup').getByRole('button',{name:/continuar|archivar|confirmar/i}).click()
        await expect(tarjetaAviso).toContainText('ARCHIVADO')
        await page.goto('/admin')
      }
      if(perfil.inicio === '/residente') {
        await page.goto('/residente/reservas')
        await expect(page.getByRole('heading',{name:'Calendario mensual'})).toBeVisible()
        await expect(page.getByLabel('Seleccionar área')).not.toHaveValue('')
        await page.goto('/admin')
        await expect(page).toHaveURL(/acceso-denegado/)
        await page.goto('/residente')
        await expect(page.getByRole('heading', {name:/Hola,/})).toBeVisible()
      }
      await page.locator('summary').click()
      await page.getByRole('button',{name:'Cerrar sesión'}).click()
      await expect(page).toHaveURL(/\/login$/)
      expect(errores).toEqual([])
    })
  }
  test('credenciales incorrectas muestran error', async ({page}) => {
    await page.goto('/login')
    await page.locator('#correo').fill('residente1@example.com')
    await page.locator('#password').fill('credencial-incorrecta')
    await page.getByRole('button',{name:'Iniciar sesión'}).click()
    await page.locator('#password').fill('')
    const aviso = page.getByRole('dialog', {name:'401 - Acceso no autorizado'})
    await expect(aviso).toContainText('Credenciales inválidas')
    await aviso.getByRole('button', {name:'Entendido'}).click()
    await expect(page.getByRole('alert')).toContainText('incorrectos')
  })
})
