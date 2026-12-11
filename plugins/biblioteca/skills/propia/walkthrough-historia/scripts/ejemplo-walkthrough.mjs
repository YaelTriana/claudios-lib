// Walkthrough TICKET-110 (tooling local, fuera del repo). Uso: node gi480.mjs <dirSalida>
// Credenciales de las cuentas sembradas por variables de entorno (APP_ADMIN_EMAIL, APP_PASS, APP_STAFF_EMAIL, APP_STAFF_PASS).
import { chromium } from '@playwright/test';
import fs from 'fs';
const BASE = 'http://localhost:<puerto>';
const OUT = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });
const NEW_PASS = 'Walkthrough#2026Aa';
const d = (n) => { const x = new Date(); x.setDate(x.getDate() + n); return x.toISOString().slice(0, 10); };
const BAJA = d(-2), REINGRESO = d(-1);
let n = 0;
const meta = [];

async function annotate(page, items) {
  await page.evaluate((items) => {
    document.querySelectorAll('.__ann').forEach(e => e.remove());
    items.forEach((it, i) => {
      const el = document.querySelector('[data-ann="' + it.id + '"]');
      if (!el) return;
      const r = el.getBoundingClientRect();
      const box = document.createElement('div');
      box.className = '__ann';
      box.style.cssText = `position:fixed;left:${r.left - 4}px;top:${r.top - 4}px;width:${r.width + 8}px;height:${r.height + 8}px;border:3px solid #e11d48;border-radius:6px;z-index:2147483646;pointer-events:none;`;
      const b = document.createElement('div');
      b.className = '__ann';
      b.textContent = String(i + 1);
      b.style.cssText = `position:fixed;left:${Math.max(r.left - 16, 2)}px;top:${Math.max(r.top - 16, 2)}px;width:26px;height:26px;border-radius:50%;background:#e11d48;color:#fff;font:bold 15px Arial;display:flex;align-items:center;justify-content:center;z-index:2147483647;pointer-events:none;`;
      document.body.append(box, b);
    });
  }, items);
}

// items: [{ loc: Locator, note: string }]
async function shot(page, sc, title, caption, items = []) {
  n++;
  await page.waitForTimeout(600);
  const marked = [];
  for (let i = 0; i < items.length; i++) {
    const id = `__a${i}`;
    const loc = items[i].loc.first();
    if (await loc.count()) { await loc.evaluate((e, id) => { e.setAttribute('data-ann', id); }, id); marked.push({ id, note: items[i].note }); }
  }
  if (marked.length) await page.locator('[data-ann="' + marked[0].id + '"]').scrollIntoViewIfNeeded().catch(() => {});
  await page.waitForTimeout(300);
  await annotate(page, marked);
  const file = `${String(n).padStart(2, '0')}.png`;
  await page.screenshot({ path: `${OUT}/${file}` });
  meta.push({ sc, file, title, caption, notes: marked.map(m => m.note) });
  await page.evaluate(() => document.querySelectorAll('.__ann').forEach(e => e.remove()));
}

const alertsOf = async (page) => (await page.locator('.alert, .text-danger, .validation-summary-errors').allInnerTexts()).join(' | ').replace(/\s+/g, ' ').trim();

async function fillLogin(page, email, pass) {
  await page.goto(`${BASE}/Account/Login`);
  await page.fill('#Email', email);
  await page.fill('#Password', pass);
}
async function loginAttempt(browser, email, pass, afterFill) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();
  await fillLogin(page, email, pass);
  await page.click('button[type=submit]');
  await page.waitForLoadState('networkidle');
  return { ctx, page };
}

async function terminate(page, rowText, date) {
  await page.goto(`${BASE}/Staff/StaffIndex`);
  await page.locator('tr[data-staff-row]', { hasText: rowText }).locator('a[title="Dar de baja"]').click();
  await page.fill('[name=TerminationDate]', date);
  await page.locator('#btnOpenConfirmTerminateStaff').click();
  await page.locator('#btnConfirmTerminateStaff').click();
  await page.waitForLoadState('networkidle');
}

async function rehire(page, sc, rowText, date, resultCaption) {
  await page.goto(`${BASE}/Staff/StaffIndex`);
  await page.locator('tr[data-staff-row]', { hasText: rowText }).locator('a[title="Reingresar"]').click();
  await page.fill('[name=RehireDate]', date);
  for (const s of ['BranchId', 'DepartmentId', 'ManagementId', 'PositionId', 'WorkShiftId']) {
    if (!(await page.locator(`select[name=${s}]`).inputValue())) await page.selectOption(`select[name=${s}]`, { index: 1 });
  }
  for (const f of ['DailySalary', 'GrossWeeklySalary', 'NetWeeklySalary']) {
    if (!(await page.locator(`[name=${f}]`).inputValue())) await page.fill(`[name=${f}]`, f === 'DailySalary' ? '500' : '3500');
  }
  await shot(page, sc, 'Confirmar el reingreso', 'El administrador captura la fecha de reingreso del colaborador dado de baja y continúa.',
    [{ loc: page.locator('[name=RehireDate]'), note: 'Fecha de reingreso (posterior a la baja).' },
     { loc: page.locator('#btnOpenConfirmRehireStaff'), note: 'Continuar abre la confirmación; al confirmar se registra el reingreso.' }]);
  await page.locator('#btnOpenConfirmRehireStaff').click();
  await page.locator('#btnConfirmRehireStaff').click();
  await page.waitForLoadState('networkidle');
  await shot(page, sc, 'Resultado del reingreso', resultCaption,
    [{ loc: page.locator('.alert').first(), note: 'Mensaje que ve el administrador: el reingreso laboral se completa.' }]);
}

const rowOf = (page, text) => page.locator('tbody tr', { hasText: text }).first();
async function accountsRow(page, sc, title, caption, rowText, extra) {
  await page.goto(`${BASE}/Account/AccountIndex`);
  const row = rowOf(page, rowText);
  const items = [{ loc: row.locator('td').nth(2).locator('.badge'), note: 'Acceso al sistema.' }];
  await shot(page, sc, title, caption, [...extra(row)]);
}

async function resetPassword(page, rowText, pwd) {
  await page.goto(`${BASE}/Account/AccountIndex`);
  await rowOf(page, rowText).getByRole('link', { name: /Restablecer contraseña/ }).click();
  await page.waitForLoadState('networkidle');
  await page.fill('[name=NewPassword]', pwd);
  await page.fill('[name=ConfirmPassword]', pwd);
}

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
const page = await ctx.newPage();
page.setDefaultTimeout(15000);

// ---------- Preparación (sin capturas): sesión admin, alta sin cuenta, bloqueo previo y bajas efectivas ----------
await fillLogin(page, process.env.APP_ADMIN_EMAIL, process.env.APP_PASS);
await page.click('button[type=submit]');
await page.waitForLoadState('networkidle');

await page.goto(`${BASE}/Staff/StaffIndex`);
await page.getByRole('link', { name: /Registrar empleado/ }).click();
await page.fill('[name=Names]', 'NOMBRE');
await page.fill('[name=LastName]', 'APELLIDO4'); await page.fill('[name=LastName2]', 'PRUEBA');
await page.fill('[name=DateOfBirth]', '1990-05-05'); await page.fill('[name=HireDate]', '2026-01-15');
await page.fill('[name=EmployeeNumber]', '9480002');
for (const s of ['NationalityId', 'GenderId', 'CivilStatusId', 'BranchId', 'DepartmentId', 'ManagementId', 'AreaId', 'PositionId', 'EmployeeTypeId', 'WorkShiftId', 'CityId', 'RelationshipId']) {
  await page.waitForTimeout(400);
  if ((await page.locator(`select[name=${s}]`).evaluate(e => e.options.length)) > 1) await page.selectOption(`select[name=${s}]`, { index: 1 });
}
await page.fill('[name=AddressLine1]', 'Calle Prueba 1'); await page.fill('[name=ZipCode]', '22000');
await page.fill('[name=ContactName]', 'Contacto Prueba'); await page.fill('[name=ContactPhone]', '6641234567');
await page.fill('[name=RFC]', 'QAGB800101AB2'); await page.fill('[name=CURP]', 'QAGB800101HDFRRL02'); await page.fill('[name=NSS]', '70000048002');
await page.fill('[name=PersonalEmail]', 'usuario.prueba@example.com'); await page.fill('[name=PhoneNumber]', '6641234567');
await page.fill('[name=DailySalary]', '500'); await page.fill('[name=GrossWeeklySalary]', '3500'); await page.fill('[name=NetWeeklySalary]', '3000');
await page.locator('form button[type=submit]').last().click();
await page.waitForLoadState('networkidle');

// Escenario 7 (preparación): 5 intentos fallidos sobre la cuenta del supervisor -> bloqueo
for (let i = 0; i < 5; i++) {
  const a = await loginAttempt(browser, 'supervisor@example.com', 'Incorrecta#999');
  if (i === 4) {
    await shot(a.page, 'E7', 'Cuenta bloqueada por intentos fallidos', 'Antes del reingreso, la cuenta del colaborador acumuló intentos fallidos y quedó bloqueada.',
      [{ loc: a.page.locator('.alert, .text-danger, .validation-summary-errors'), note: 'El sistema informa que el usuario está bloqueado.' }]);
  }
  await a.ctx.close();
}

for (const t of ['APELLIDO1', 'APELLIDO2', 'APELLIDO3', 'APELLIDO4']) await terminate(page, t, BAJA);

// ---------- Escenario 1: reingreso con cuenta previa ----------
await rehire(page, 'E1', 'APELLIDO1', REINGRESO,
  'El reingreso laboral se completa. La cuenta de acceso del colaborador no se reactiva: queda pendiente de restablecimiento.');

// ---------- Escenario 2: consultar la cuenta pendiente ----------
await page.goto(`${BASE}/Account/AccountIndex`);
{
  const row = rowOf(page, 'APELLIDO1');
  await shot(page, 'E2', 'Listado de cuentas', 'En el listado, la cuenta del colaborador reingresado se identifica como pendiente y ofrece la acción para recuperar el acceso.',
    [{ loc: row.locator('td').nth(2).locator('.badge'), note: 'Acceso al sistema: «No».' },
     { loc: row.locator('.badge', { hasText: 'Pendiente' }), note: 'Etiqueta «Pendiente» (distinta de «Inactiva» y «Bloqueada»).' },
     { loc: row.getByRole('link', { name: /Restablecer contraseña/ }), note: 'Acción «Restablecer contraseña».' }]);
  await row.getByRole('link', { name: /Detalles/ }).click();
  await page.waitForLoadState('networkidle');
  await shot(page, 'E2', 'Detalle de la cuenta', 'El detalle de la cuenta muestra la misma etiqueta y la acción; no ofrece «Activar cuenta».',
    [{ loc: page.locator('.badge', { hasText: 'Pendiente' }), note: 'Etiqueta «Pendiente».' },
     { loc: page.getByRole('link', { name: /Restablecer contraseña/ }), note: 'Acción «Restablecer contraseña».' }]);
}

// ---------- Escenario 3: intento de inicio de sesión con el restablecimiento pendiente ----------
{
  const a = await loginAttempt(browser, process.env.APP_STAFF_EMAIL, process.env.APP_STAFF_PASS);
  await shot(a.page, 'E3', 'Intento de acceso', 'El colaborador intenta iniciar sesión con su contraseña anterior y el sistema deniega el acceso.',
    [{ loc: a.page.locator('.alert, .text-danger, .validation-summary-errors'), note: 'Acceso denegado: la cuenta está pendiente de restablecimiento.' }]);
  await a.ctx.close();
}

// ---------- Escenario 4: restablecimiento administrativo exitoso ----------
await resetPassword(page, 'APELLIDO1', NEW_PASS);
await shot(page, 'E4', 'Restablecer contraseña', 'El administrador captura la nueva contraseña desde la funcionalidad existente de restablecimiento.',
  [{ loc: page.locator('[name=NewPassword]'), note: 'Nueva contraseña.' },
   { loc: page.locator('[name=ConfirmPassword]'), note: 'Confirmación.' },
   { loc: page.locator('#btnOpenResetPasswordConfirm'), note: 'Continuar abre la confirmación.' }]);
await page.locator('#btnOpenResetPasswordConfirm').click();
await page.locator('#confirmResetPasswordModal').waitFor({ state: 'visible' });
await page.locator('#confirmResetPasswordModal button[type=submit]').last().click();
await page.waitForLoadState('networkidle');
await shot(page, 'E4', 'Resultado del restablecimiento', 'La nueva contraseña queda registrada.',
  [{ loc: page.locator('.alert').first(), note: 'Mensaje de confirmación.' }]);
await page.goto(`${BASE}/Account/AccountIndex`);
{
  const row = rowOf(page, 'APELLIDO1');
  await shot(page, 'E4', 'Cuenta habilitada', 'La etiqueta «Pendiente» deja de mostrarse y la cuenta queda activa.',
    [{ loc: row.locator('td').nth(2).locator('.badge'), note: 'Acceso al sistema: «Sí».' },
     { loc: row.locator('td').nth(3).locator('.badge'), note: 'Estado de cuenta: «Activa», sin «Pendiente».' }]);
}
{
  const a = await loginAttempt(browser, process.env.APP_STAFF_EMAIL, process.env.APP_STAFF_PASS);
  await shot(a.page, 'E4', 'Contraseña anterior', 'La contraseña anterior deja de ser válida.',
    [{ loc: a.page.locator('.alert, .text-danger, .validation-summary-errors'), note: 'Acceso denegado con la contraseña anterior.' }]);
  await a.ctx.close();
  const b = await loginAttempt(browser, process.env.APP_STAFF_EMAIL, NEW_PASS);
  await shot(b.page, 'E4', 'Acceso con la nueva contraseña', 'El colaborador inicia sesión con las nuevas credenciales.',
    [{ loc: b.page.locator('h1, h2, h3').first(), note: 'Sesión iniciada: la cuenta quedó disponible.' }]);
  await b.ctx.close();
}

// ---------- Escenario 5: fallo durante el restablecimiento (colaboradora APELLIDO3) ----------
await rehire(page, 'E5', 'APELLIDO3', REINGRESO, 'El reingreso se completa y la cuenta queda pendiente (preparación del escenario).');
await resetPassword(page, 'APELLIDO3', 'corta');
await page.locator('#btnOpenResetPasswordConfirm').click();
await page.waitForTimeout(500);
await shot(page, 'E5', 'Contraseña no válida', 'La contraseña no cumple la política: el sistema no pide confirmación ni cambia nada.',
  [{ loc: page.locator('[data-valmsg-for=NewPassword]'), note: 'Error de validación sobre la nueva contraseña.' },
   { loc: page.locator('#btnOpenResetPasswordConfirm'), note: 'La operación no avanza.' }]);
await page.goto(`${BASE}/Account/AccountIndex`);
{
  const row = rowOf(page, 'APELLIDO3');
  await shot(page, 'E5', 'La cuenta sigue pendiente', 'Tras el intento, la cuenta mantiene la etiqueta y la acción para un nuevo intento.',
    [{ loc: row.locator('.badge', { hasText: 'Pendiente' }), note: 'La etiqueta «Pendiente» se conserva.' },
     { loc: row.getByRole('link', { name: /Restablecer contraseña/ }), note: 'La acción sigue disponible.' }]);
}

// ---------- Escenario 6: reingreso sin cuenta previa ----------
await rehire(page, 'E6', 'APELLIDO4', REINGRESO, 'El reingreso se completa aunque el colaborador nunca tuvo cuenta de acceso.');
await page.goto(`${BASE}/Account/AccountIndex`);
{
  const row = rowOf(page, 'APELLIDO4');
  await shot(page, 'E6', 'Sin cuenta', 'El sistema no crea ni reactiva ninguna cuenta: el colaborador sigue sin cuenta.',
    [{ loc: row.locator('.badge', { hasText: 'Sin cuenta' }), note: 'Sigue «Sin cuenta»; no aparece «Pendiente».' },
     { loc: row.getByRole('link', { name: /Crear cuenta/ }), note: 'La creación de cuenta sigue siendo una acción manual.' }]);
}

// ---------- Escenario 7: cuenta con bloqueo previo (supervisor) ----------
await rehire(page, 'E7', 'APELLIDO2', REINGRESO, 'El reingreso se completa y la cuenta bloqueada queda pendiente de restablecimiento.');
await resetPassword(page, 'APELLIDO2', NEW_PASS);
await page.locator('#btnOpenResetPasswordConfirm').click();
await page.locator('#confirmResetPasswordModal').waitFor({ state: 'visible' });
await page.locator('#confirmResetPasswordModal button[type=submit]').last().click();
await page.waitForLoadState('networkidle');
await page.goto(`${BASE}/Account/AccountIndex`);
{
  const row = rowOf(page, 'APELLIDO2');
  await shot(page, 'E7', 'Sin bloqueo anterior', 'Tras el restablecimiento, la cuenta no conserva el bloqueo previo.',
    [{ loc: row.locator('td').nth(3).locator('.badge'), note: 'Estado «Activa»: ni «Pendiente» ni «Bloqueada».' }]);
}
{
  const a = await loginAttempt(browser, 'supervisor@example.com', NEW_PASS);
  await shot(a.page, 'E7', 'Acceso con las nuevas credenciales', 'El colaborador entra con la nueva contraseña.',
    [{ loc: a.page.locator('h1, h2, h3').first(), note: 'Sesión iniciada.' }]);
  await a.ctx.close();
}

fs.writeFileSync(`${OUT}/meta.json`, JSON.stringify(meta, null, 1));
await browser.close();
console.log('OK', n, 'capturas');
