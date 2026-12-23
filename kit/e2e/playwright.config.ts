import { defineConfig } from "@playwright/test";
import "dotenv/config";

export default defineConfig({
	testDir: "./tests",
	timeout: 60_000,
	retries: 0,
	workers: 1, // Frappe documents lock; run in order
	reporter: [["list"], ["html", { open: "never" }]],
	use: {
		baseURL: process.env.E2E_BASE_URL || "http://localhost:8000",
		screenshot: "only-on-failure",
		trace: "retain-on-failure",
		viewport: { width: 1440, height: 900 },
	},
});
