// Extrae la tabla de "Valores instantáneos" del portal DGA (snia.mop.gob.cl/dgasat) a un CSV.
// Uso: después de resolver el captcha y pulsar "Ver Tabla", abrir la consola del navegador (F12)
// en la página de resultados, pegar este script y presionar Enter. Descarga dga_instantaneos.csv.
// Lee todas las páginas (?pag=1..N) con la misma sesión. No evita el captcha: solo copia lo que ya ves.
(async () => {
  const base = location.href.split('?')[0];
  const parse = async (p) => {
    const r = await fetch(`${base}?pag=${p}`, { credentials: 'include' });
    const html = new TextDecoder('iso-8859-1').decode(await r.arrayBuffer());
    const doc = new DOMParser().parseFromString(html, 'text/html');
    const tb = [...doc.querySelectorAll('table')].sort((a, b) => b.rows.length - a.rows.length)[0];
    const total = +((doc.body.innerText.match(/P[aá]gina\s+\d+\s+de\s+(\d+)/i) || [0, 1])[1]);
    const rows = [...tb.rows].map(tr => [...tr.cells].map(c => c.textContent.replace(/\s+/g, ' ').trim()));
    return { total, head: rows[0], data: rows.filter(c => /\d\d\/\d\d\/\d{4}/.test(c[1] || '')) };
  };
  const first = await parse(1);
  let data = first.data;
  for (let p = 2; p <= first.total; p++) { data = data.concat((await parse(p)).data); await new Promise(r => setTimeout(r, 300)); }
  const esc = v => /[",]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v;
  const csv = [first.head, ...data].map(r => r.slice(1).map(esc).join(',')).join('\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
  a.download = 'dga_instantaneos.csv'; a.click();
  console.log(`${data.length} filas de ${first.total} páginas`);
})();
