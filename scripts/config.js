// Loads config.json from the skill folder (or the path in INTERNSHIP_SKILL_CONFIG).
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const file = process.env.INTERNSHIP_SKILL_CONFIG || path.join(ROOT, 'config.json');
if (!fs.existsSync(file)) {
  console.error(`ERR no config at ${file}. Copy config.example.json to config.json and fill it in.`);
  process.exit(1);
}
const config = JSON.parse(fs.readFileSync(file, 'utf8'));
config.tracker = config.tracker || {};
// Relative paths in the config are relative to the config file.
const rel = p => (p && !path.isAbsolute(p) ? path.join(path.dirname(file), p) : p);
config.tracker.csv_path = rel(config.tracker.csv_path || 'tracker.csv');
config.tracker.google_service_account_key = rel(config.tracker.google_service_account_key);
module.exports = config;
