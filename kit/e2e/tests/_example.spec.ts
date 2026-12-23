// Pattern for a ticket's spec. Copy to <ticket>.spec.ts; one test per test-plan row. This file is skipped.
import { expect, test } from "@playwright/test";
import { api, errorDialog, insertDoc, loginAs, openForm, saveForm, setField, unique } from "../helpers/frappe";

test.describe.skip("TICKET-000 example", () => {
	test("T-1: rule blocks the save in the form", async ({ page, baseURL }) => {
		const admin = await api("admin", baseURL!);
		const created = await insertDoc(admin, "ToDo", { description: unique("e2e") });
		const name = (await created.json()).data.name;

		await loginAs(page, "user");
		await openForm(page, "ToDo", name);
		await setField(page, "description", "");
		await saveForm(page);
		expect(await errorDialog(page)).not.toBeNull();
	});

	test("T-2: same rule holds through the API (no JS)", async ({ baseURL }) => {
		const user = await api("user", baseURL!);
		const res = await insertDoc(user, "ToDo", { description: "" });
		expect(res.status()).toBe(417);
	});

	test("T-3: a user without the role is refused by the server", async ({ baseURL }) => {
		const limited = await api("limited", baseURL!);
		const res = await insertDoc(limited, "ToDo", { description: unique("e2e") });
		expect(res.status()).toBe(403);
	});
});
