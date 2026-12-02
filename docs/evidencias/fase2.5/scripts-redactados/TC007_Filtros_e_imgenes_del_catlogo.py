# Copia redactada para auditoría; no ejecutable con datos omitidos.
import asyncio
import re
from playwright import async_api
from playwright.async_api import expect

async def run_test():
    pw = None
    browser = None
    context = None
    try:
        pw = await async_api.async_playwright().start()
        browser = await pw.chromium.launch(headless=True, args=['--window-size=1280,720', '--disable-dev-shm-usage', '--ipc=host', '--single-process'])
        context = await browser.new_context()
        context.set_default_timeout(15000)
        page = await context.new_page()
        await page.goto('http://localhost:8517')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        elem = page.get_by_role('link', name='Actividades', exact=True)
        await elem.click(timeout=10000)
        elem = page.locator('xpath=/html/body/app-root/main/ng-component/form/div[2]/select').nth(0)
        await elem.wait_for(state='visible', timeout=10000)
        await elem.select_option('')
        elem = page.get_by_role('textbox', name='Buscar')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('checkbox', name='Con cupos')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Buscar')
        await elem.click(timeout=10000)
        elem = page.get_by_role('article').filter(has_text='Manos SolidariasLimpieza del').get_by_role('link')
        await elem.click(timeout=10000)
        (await expect(page).to_have_url(re.compile('/actividades/1'), timeout=15000), 'La página corresponde al detalle de una actividad.')
        await page.get_by_role('link', name='Fuente: Open-Meteo').nth(0).scroll_into_view_if_needed()
        (await expect(page.get_by_role('link', name='Fuente: Open-Meteo').nth(0)).to_be_visible(timeout=15000), 'Se muestra la fuente de la información del tiempo.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
