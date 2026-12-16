
import { test, expect } from '../fixtures/test.mjs';

test('E2E-07 Filtrar eventos cerrados', async ({ page, panel }) => {

    await panel.response('/api/alerts', () =>
        panel.menu('Eventos y alertas')
    );

    const select = page.getByRole('combobox', {
        name: 'Estado',
        exact: true
    });

    await expect(select).toBeVisible();

    await select.selectOption({ label: 'Cerrado' });

    await expect(select.locator('option:checked'))
        .toHaveText('Cerrado');

    const view = page.locator('.alerts-view');

    await expect.poll(async () => {
        if (await view.getByRole('alert').count()) {
            return false;
        }

        const values = await view
            .locator('.status-pill')
            .allTextContents();

        if (values.length > 0) {
            return values.every(
                value => value.trim().toLowerCase() === 'cerrado'
            );
        }

        return await view
            .getByText('No hay eventos para estos filtros')
            .isVisible();

    }, {
        timeout: 20000
    }).toBe(true);

});
