import {test,expect} from '../fixtures/test.mjs';
test('E2E-01 Sesión persistente',async({page,panel},testInfo)=>{await page.reload(); await expect(panel.nav).toBeVisible(); await expect(page.getByRole('heading',{name:'Resumen general'})).toBeVisible();});
