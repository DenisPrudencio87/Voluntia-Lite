# Copia redactada de código generado; sin credenciales de ejecución.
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
        elem = page.get_by_role('article').filter(has_text='Iniciativa del ValleAuditoria25 weather02/12/2026 20:56 · LimaHuancayo5').get_by_role('link')
        await elem.click(timeout=10000)
        elem = page.get_by_role('link', name='API / Swagger')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='get /api/v1/actividades/{id}/clima', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Try it out')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='id')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('button', name='Execute')
        await elem.click(timeout=10000)
        await page.goto('http://localhost:8517/actividades/23;')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        await page.get_by_role('link', name='Fuente: Open-Meteo').nth(0).scroll_into_view_if_needed()
        (await expect(page.get_by_role('link', name='Fuente: Open-Meteo').nth(0)).to_be_visible(timeout=15000), 'El enlace a la fuente Open-Meteo está visible.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
