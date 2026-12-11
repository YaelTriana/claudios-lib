import fs from 'fs';
const DIR = process.argv[2];
const drop = new Set(['12.png', '13.png', '19.png']); // preparación de E5 y formulario de E7 (el resultado sí se conserva)
const all = JSON.parse(fs.readFileSync(`${DIR}/meta.json`, 'utf8')).filter(m => !drop.has(m.file)).map(m => m.title === 'Confirmar el reingreso' ? { ...m, notes: m.notes.slice(0, 1), caption: 'El administrador captura la fecha de reingreso del colaborador dado de baja y confirma.' } : m);

const intro = {
  E1: ['Escenario 1 — Reingreso de un empleado con cuenta de acceso previa',
    'Dado un empleado inactivo con cuenta previa, cuando el administrador confirma el reingreso, el sistema completa el reingreso laboral y mantiene la cuenta sin acceso, con la etiqueta «Pendiente» y la acción «Restablecer contraseña».'],
  E2: ['Escenario 2 — Consultar una cuenta pendiente de restablecimiento',
    'Dado un empleado reingresado con la cuenta pendiente, cuando el administrador consulta el listado o el detalle de cuentas, el sistema muestra la etiqueta «Pendiente» y la acción «Restablecer contraseña».'],
  E3: ['Escenario 3 — Intentar iniciar sesión con el restablecimiento pendiente',
    'Dado que la cuenta tiene la etiqueta «Pendiente», cuando el empleado intenta iniciar sesión, el sistema deniega el acceso y la cuenta permanece pendiente.'],
  E4: ['Escenario 4 — Restablecimiento administrativo exitoso',
    'Cuando el administrador completa el restablecimiento existente, el sistema registra la nueva contraseña, habilita el acceso, invalida la anterior y deja de mostrar «Pendiente».'],
  E5: ['Escenario 5 — Fallo durante el restablecimiento',
    'Si la operación no concluye correctamente, la cuenta permanece sin acceso, conserva la etiqueta «Pendiente» y mantiene disponible «Restablecer contraseña» para un nuevo intento.'],
  E6: ['Escenario 6 — Reingreso de un empleado sin cuenta de acceso previa',
    'Dado un empleado inactivo que nunca tuvo cuenta, el sistema completa el reingreso sin intentar reactivar ni restablecer una cuenta inexistente.'],
  E7: ['Escenario 7 — Cuenta con bloqueo previo o intentos fallidos',
    'Dado un reingreso con cuenta que tenía bloqueo o intentos fallidos, cuando el administrador restablece correctamente la contraseña, el sistema no conserva el bloqueo anterior y permite el acceso con las nuevas credenciales.'],
};

const img = (m) => `
<figure>
  <div class="t">${m.title}</div>
  <img src="${m.file}">
  <figcaption><p>${m.caption}</p><ol>${m.notes.map(n => `<li>${n}</li>`).join('')}</ol></figcaption>
</figure>`;

let body = '';
for (const key of Object.keys(intro)) {
  const items = all.filter(m => m.sc === key);
  if (!items.length) continue;
  const [h, p] = intro[key];
  body += `<section><h2>${h}</h2><p class="crit">${p}</p>`;
  items.forEach(m => { body += img(m); });
  body += '</section>';
}

const html = `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Walkthrough TICKET-110</title>
<style>
@page { size: A4; margin: 14mm 14mm; }
body { font-family:"Segoe UI",Arial,sans-serif; color:#1f2937; font-size:10.5pt; }
.cover { margin-bottom:8mm; page-break-after:always; }
.cover h1 { font-size:26pt; color:#0f3d6b; margin:0 0 6px; }
.cover .s { font-size:13pt; color:#374151; margin-bottom:14px; }
.cover table { border-collapse:collapse; font-size:10pt; margin-top:12px; }
.cover td { padding:3px 14px 3px 0; vertical-align:top; }
.cover td:first-child { color:#6b7280; white-space:nowrap; }
h2 { font-size:14pt; color:#0f3d6b; border-bottom:2px solid #0f3d6b; padding-bottom:3px; margin:0 0 6px; page-break-after:avoid; }
section { margin-bottom:6mm; }
.crit { background:#eef2f7; border-left:4px solid #0f3d6b; padding:6px 10px; margin:6px 0 10px; }
figure { margin:0 0 8px; page-break-inside:avoid; width:78%; }
.t { font-weight:600; color:#0f3d6b; margin-bottom:3px; }
img { width:100%; border:1px solid #cbd5e1; border-radius:4px; display:block; }
figcaption p { margin:4px 0 2px; }
figcaption ol { margin:0 0 0 18px; padding:0; color:#be123c; font-size:9.5pt; }
.note { font-size:9.5pt; color:#374151; }
</style></head><body>
<div class="cover">
  <h1>Walkthrough TICKET-110</h1>
  <div class="s">Reactivar la cuenta de acceso mediante el restablecimiento administrativo de contraseña</div>
  <p>Recorrido por la aplicación con capturas reales de lo que ve el usuario final. Los números rojos de cada captura se explican debajo de ella.</p>
  <table>
    <tr><td>Rama</td><td>TICKET-110-reactivar-la-cuenta-de-acceso-mediante-el-restablecimiento-administrativo-de-contrasena</td></tr>
    <tr><td>Rol del recorrido</td><td>Administrador. Los intentos de acceso se muestran desde la pantalla de inicio de sesión del colaborador.</td></tr>
    <tr><td>Entorno</td><td>Aplicación local (http://localhost:<puerto>) con una base de datos de prueba desechable, sembrada con los 4 usuarios de demostración. Las bajas y los reingresos de preparación se registraron desde la propia aplicación.</td></tr>
    <tr><td>Escenarios</td><td>1 Reingreso con cuenta previa · 2 Consulta de cuenta pendiente · 3 Intento de acceso · 4 Restablecimiento exitoso · 5 Fallo en el restablecimiento · 6 Reingreso sin cuenta · 7 Bloqueo previo</td></tr>
    <tr><td>No incluido</td><td>Roles Gerente y Supervisor como administradores del flujo; el restablecimiento por parte del propio empleado y las contraseñas temporales (fuera de alcance de la historia).</td></tr>
    <tr><td>Límites conocidos</td><td>Escenario 5: la aplicación valida la contraseña antes de enviar, por lo que no es posible provocar desde la interfaz un fallo del servidor durante el restablecimiento. Se muestra el rechazo de la contraseña y que la cuenta sigue pendiente; el fallo del servidor lo cubren las pruebas automáticas. Escenario 3: el acceso se prueba con el colaborador del Escenario 1, antes de restablecer su contraseña.</td></tr>
  </table>
  <p class="note" style="margin-top:14px">Las sesiones abiertas antes del restablecimiento caen en la siguiente revalidación de Identity (hasta ~30 min); los inicios de sesión nuevos se rechazan de inmediato.</p>
</div>
${body}
</body></html>`;
fs.writeFileSync(`${DIR}/walkthrough.html`, html);
console.log('html ok');
