import { APIRequestContext, Page, expect, request } from "@playwright/test";

type Role = "admin" | "user" | "limited";
const creds: Record<Role, [string, string]> = {
	admin: [process.env.E2E_ADMIN_USER || "Administrator", process.env.E2E_ADMIN_PASSWORD || ""],
	user: [process.env.E2E_USER || "", process.env.E2E_PASSWORD || ""],
	limited: [process.env.E2E_LIMITED_USER || "", process.env.E2E_LIMITED_PASSWORD || ""],
};

/** Log the browser in as a role through the API. Faster and steadier than the login form. */
export async function loginAs(page: Page, role: Role) {
	const [usr, pwd] = creds[role];
	if (!usr || !pwd) throw new Error(`e2e/.env has no login for role "${role}"`);
	const res = await page.request.post("/api/method/login", { form: { usr, pwd } });
	expect(res.ok(), `login as ${role}`).toBeTruthy();
}

/** An API client for a role: create test data, or prove a rule holds when no JS runs. */
export async function api(role: Role, baseURL: string): Promise<APIRequestContext> {
	const [usr, pwd] = creds[role];
	const ctx = await request.newContext({ baseURL });
	const res = await ctx.post("/api/method/login", { form: { usr, pwd } });
	expect(res.ok(), `api login as ${role}`).toBeTruthy();
	return ctx;
}

/** Insert a document through REST. Returns the response so a test can assert a refusal too. */
export async function insertDoc(ctx: APIRequestContext, doctype: string, doc: Record<string, unknown>) {
	return ctx.post(`/api/resource/${encodeURIComponent(doctype)}`, { data: doc });
}

export async function callMethod(ctx: APIRequestContext, method: string, args: Record<string, unknown> = {}) {
	return ctx.post(`/api/method/${method}`, { data: args });
}

/** Open a form. frappe.set_route keeps this correct on v15 (/app) and v16 (/desk). */
export async function openForm(page: Page, doctype: string, name: string) {
	await page.goto("/app");
	await page.waitForFunction(() => (window as any).frappe?.set_route);
	if (await page.evaluate(() => (window as any).frappe.boot?.setup_complete == false || location.pathname.includes("setup-wizard")))
		throw new Error("The test site still shows the setup wizard. Finish it once in the browser as Administrator.");
	await page.evaluate(([dt, n]) => (window as any).frappe.set_route("Form", dt, n), [doctype, name]);
	await page.waitForFunction(
		([dt, n]) => { const f = (window as any).cur_frm; return f && f.doctype === dt && f.docname === n && !f.is_dirty(); },
		[doctype, name],
	);
}

/** Set a field the way a user does, so the form's own events fire. */
export async function setField(page: Page, fieldname: string, value: unknown) {
	await page.evaluate(([f, v]) => (window as any).cur_frm.set_value(f, v), [fieldname, value] as const);
}

export async function saveForm(page: Page) {
	await page.keyboard.press("Control+s");
	await page.waitForFunction(() => !(window as any).cur_frm.is_dirty() || document.querySelector(".msgprint, .modal.show"));
}

/** Text of the error dialog Frappe shows after frappe.throw, or null. */
export async function errorDialog(page: Page): Promise<string | null> {
	const d = page.locator(".modal.show .msgprint");
	return (await d.count()) ? d.first().innerText() : null;
}

/** A name no other test run uses. */
export const unique = (prefix: string) => `${prefix}-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`;
