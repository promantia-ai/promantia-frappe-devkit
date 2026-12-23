// Puts the TEST site into a known state. Safe to run again: a record that exists is left alone.
// Usage: cd e2e && npm run seed            (needs Node 18.14+, no dependencies beyond dotenv)
import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const envFile = path.join(here, "..", ".env");
if (existsSync(envFile))
	for (const line of readFileSync(envFile, "utf8").split("\n")) {
		const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/);
		if (m && !(m[1] in process.env)) process.env[m[1]] = m[2].replace(/^["']|["']$/g, "");
	}

const base = (process.env.E2E_BASE_URL || "http://localhost:8000").replace(/\/$/, "");
const host = new URL(base).hostname;
const local = host === "localhost" || host === "127.0.0.1" || host.endsWith(".localhost") || host.endsWith(".test");
if (!local && process.env.E2E_ALLOW_REMOTE_SEED !== host) {
	console.error(`seed: ${host} is not a local test host. Seeding writes data. To seed a remote TEST site, set E2E_ALLOW_REMOTE_SEED=${host}. Never seed production.`);
	process.exit(2);
}

const file = process.argv[2] || path.join(here, "seed.json");
if (!existsSync(file)) { console.error(`seed: ${file} not found. Copy seed.example.json to seed.json, or run pm-seed.`); process.exit(2); }
// ${NAME} in the file is replaced from the environment, so no password is stored in git.
const raw = readFileSync(file, "utf8").replace(/\$\{([A-Z0-9_]+)\}/g, (_, k) => {
	if (!process.env[k]) { console.error(`seed: ${k} is not set in e2e/.env`); process.exit(2); }
	return JSON.stringify(process.env[k]).slice(1, -1);
});
const seed = JSON.parse(raw);

let headers = { "Content-Type": "application/json", Accept: "application/json" };
if (process.env.E2E_ADMIN_API_KEY) {
	headers.Authorization = `token ${process.env.E2E_ADMIN_API_KEY}:${process.env.E2E_ADMIN_API_SECRET}`;
} else {
	const res = await fetch(`${base}/api/method/login`, { method: "POST", headers, body: JSON.stringify({ usr: process.env.E2E_ADMIN_USER || "Administrator", pwd: process.env.E2E_ADMIN_PASSWORD }) });
	if (!res.ok) { console.error(`seed: admin login failed (${res.status}). Check E2E_ADMIN_USER / E2E_ADMIN_PASSWORD in e2e/.env.`); process.exit(1); }
	headers.Cookie = res.headers.getSetCookie().map((c) => c.split(";")[0]).join("; ");
}

const api = async (method, url, body) => {
	const res = await fetch(base + url, { method, headers, body: body ? JSON.stringify(body) : undefined });
	const text = await res.text();
	let json; try { json = JSON.parse(text); } catch { json = {}; }
	return { ok: res.ok, status: res.status, json, text };
};

let created = 0, existed = 0, failed = 0;
for (const rec of seed.records || []) {
	const { doctype, match, doc } = rec;
	const label = `${doctype} ${JSON.stringify(match)}`;
	const filters = encodeURIComponent(JSON.stringify(Object.entries(match).map(([k, v]) => [k, "=", v])));
	const found = await api("GET", `/api/resource/${encodeURIComponent(doctype)}?filters=${filters}&limit_page_length=1`);
	if (!found.ok) { failed++; console.error(`  FAILED  ${label}: lookup ${found.status} ${found.text.slice(0, 200)}`); continue; }
	if (found.json.data?.length) { existed++; console.log(`  exists  ${label}`); continue; }
	const made = await api("POST", `/api/resource/${encodeURIComponent(doctype)}`, { ...match, ...doc });
	if (made.ok) { created++; console.log(`  created ${label}`); }
	else { failed++; console.error(`  FAILED  ${label}: ${made.status} ${(made.json.exception || made.json._server_messages || made.text).toString().slice(0, 300)}`); }
}
console.log(`seed: ${created} created, ${existed} already there, ${failed} failed on ${base}`);
process.exit(failed ? 1 : 0);
