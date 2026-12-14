// Application tracker. Columns: Company, Role, Location, Date Applied, Status, Last Update,
// Next Step, Applied Via, Notes.
//
//   node scripts/tracker.js list            print "Company | Role" for every logged application
//   node scripts/tracker.js add row.json    log one application (row.json = array of the 9 values)
//
// Uses a Google Sheet when tracker.google_sheet_id is set in config.json, otherwise a local CSV.
// "add" refuses a row whose company + role is already logged, so nothing is recorded twice.
const fs = require('fs');
const config = require('./config.js');

const HEADER = ['Company', 'Role', 'Location', 'Date Applied', 'Status', 'Last Update', 'Next Step', 'Applied Via', 'Notes'];
const t = config.tracker;

// ---------- CSV backend ----------
const csvCell = v => (/[",\r\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v);
const csvLine = row => row.map(v => csvCell(String(v ?? ''))).join(',');
function parseCsv(text) {
  const rows = [];
  let row = [], cell = '', quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"' && text[i + 1] === '"') { cell += '"'; i++; }
      else if (ch === '"') quoted = false;
      else cell += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ',') { row.push(cell); cell = ''; }
    else if (ch === '\n') { row.push(cell); rows.push(row); row = []; cell = ''; }
    else if (ch !== '\r') cell += ch;
  }
  if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
  return rows;
}
const csv = {
  async rows() {
    if (!fs.existsSync(t.csv_path)) return [];
    return parseCsv(fs.readFileSync(t.csv_path, 'utf8')).slice(1);
  },
  async add(row) {
    const existing = await this.rows();
    // Newest first, like the sheet backend.
    fs.writeFileSync(t.csv_path, [HEADER, row, ...existing].map(csvLine).join('\n') + '\n');
  },
};

// ---------- Google Sheets backend ----------
function sheetsClient(readonly) {
  let google;
  try { ({ google } = require('googleapis')); }
  catch { console.error('ERR the Google Sheet tracker needs googleapis: run "npm install" in the skill folder.'); process.exit(1); }
  const scope = 'https://www.googleapis.com/auth/spreadsheets' + (readonly ? '.readonly' : '');
  const auth = new google.auth.GoogleAuth({ keyFile: t.google_service_account_key, scopes: [scope] });
  return google.sheets({ version: 'v4', auth });
}
const tab = () => t.google_sheet_tab || 'Main';
const sheet = {
  async rows() {
    const s = sheetsClient(true);
    const r = await s.spreadsheets.values.get({ spreadsheetId: t.google_sheet_id, range: `${tab()}!A2:I` });
    return r.data.values || [];
  },
  async add(row) {
    const s = sheetsClient(false);
    const id = t.google_sheet_id;
    const meta = await s.spreadsheets.get({ spreadsheetId: id, fields: 'sheets.properties' });
    const found = meta.data.sheets.find(x => x.properties.title === tab());
    if (!found) throw new Error(`no tab named "${tab()}" in the sheet`);
    // Insert an empty row 2 (newest first), confirm it is empty, then write.
    await s.spreadsheets.batchUpdate({ spreadsheetId: id, requestBody: { requests: [
      { insertDimension: { range: { sheetId: found.properties.sheetId, dimension: 'ROWS', startIndex: 1, endIndex: 2 }, inheritFromBefore: false } },
    ] } });
    const check = (await s.spreadsheets.values.get({ spreadsheetId: id, range: `${tab()}!A2:B2` })).data.values;
    if (check && check.length) throw new Error('row 2 is not empty after the insert; nothing written');
    await s.spreadsheets.values.update({ spreadsheetId: id, range: `${tab()}!A2:I2`, valueInputOption: 'USER_ENTERED', requestBody: { values: [row] } });
  },
};

const backend = t.google_sheet_id ? sheet : csv;
// Company and role names come from web pages. A cell that starts with = + - @ (or a tab or
// carriage return) would run as a formula in a spreadsheet, so store it as text instead.
const safeCell = v => { const s = String(v ?? ''); return /^[=+\-@\t\r]/.test(s) ? "'" + s : s; };
const norm = v => String(v || '').replace(/^'/, '').trim().toLowerCase();
const same = (a, b) => norm(a) === norm(b);

(async () => {
  const [cmd, arg] = process.argv.slice(2);
  if (cmd === 'list') {
    const rows = await backend.rows();
    for (const r of rows) console.log(`${r[0] || ''} | ${r[1] || ''} | ${r[3] || ''} | ${r[4] || ''}`);
    console.log(`${rows.length} application(s) logged`);
  } else if (cmd === 'add' && arg) {
    const input = JSON.parse(fs.readFileSync(arg, 'utf8'));
    if (!Array.isArray(input) || input.length !== HEADER.length) throw new Error(`row.json must be an array of ${HEADER.length} values: ${HEADER.join(', ')}`);
    const row = input.map(safeCell);
    const rows = await backend.rows();
    if (rows.some(r => same(r[0], row[0]) && same(r[1], row[1]))) { console.log('already logged:', row[0], '|', row[1]); return; }
    await backend.add(row);
    console.log('logged:', row[0], '|', row[1]);
  } else {
    console.error('usage: node scripts/tracker.js list | add row.json');
    process.exit(1);
  }
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
