# Promantia Frappe Dev Kit

A set of commands for the AI tool that you already use: Claude Code, Codex or Antigravity. The commands take a Frappe or ERPNext ticket from the request to the pull request. A small script checks that no step was left out.

**In this guide**

[Why](#why-we-built-it) · [The whole way](#the-whole-way-in-one-picture) · [Quick start](#quick-start) · [Which command do I need?](#which-command-do-i-need) · [One ticket, six steps](#one-ticket-six-steps) · [Other situations](#other-situations) · [What runs underneath](#what-runs-underneath-a-command) · [Skills in each command](#which-command-uses-which-skill) · [What is checked, and where](#what-is-checked-and-where) · [What the kit cannot do](#what-the-kit-cannot-do) · [Questions and problems](#questions-and-problems)

All details, options and settings are in the [reference](docs/REFERENCE.md).

## Why we built it

A shop plans its sales on a calendar. In the system, one sale period is called an **Occasion**.

![A wooden calendar for December. The Christmas block lies on 18 to 26 December. The Winter Sale block lies on top of it. The numbers 20 to 26 are red.](docs/images/example-overlap.png)

Christmas runs from 18 to 26 December. Now somebody adds a Winter Sale from the 20th. For seven days, two sales run at the same time. An order comes in on the 22nd. Which sale does it belong to? Nobody can say.

So the client asks for one rule: **two sales must never share a day.**

A developer asks an AI tool for help and gets a check for the form. It works when the developer tries it. It goes to the client. Then two problems appear:

1. **Imports.** The next sales arrive in a file. An import does not open the form, so the check never runs.
2. **Old records.** Two old sales already share a day. If the rule checks them too, they cannot be saved any more, not even to correct a spelling mistake.

![A file with four sales lies behind the calendar. The Winter Sale from the file lies on the Christmas block, and the numbers 20 to 26 are red.](docs/images/example-import.jpg)

The rule must be on the server, where both ways meet:

![Above: with a check in the form, a sale typed by hand is refused, but an imported sale is saved. Below: with a rule on the server, both are refused when the days are taken and accepted when they are free.](docs/images/form-or-import.png)

The code did what the developer asked for. But two questions came too late. Before the code, a question costs one sentence. After the delivery, it costs a repair.

The kit puts these questions at the start. We use this example in the whole guide.

## The whole way, in one picture

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart TD
    subgraph once ["Once for each app"]
        direction LR
        I["install.sh<br/>adds the kit"] --> S["/pm-setup<br/>you answer questions"] --> G["Save the kit in git<br/>the team gets it"]
    end
    subgraph ticket ["For every ticket"]
        direction LR
        R["/pm-req<br/>the brief"] --> Y1["Yes 1"] --> P["The plan"] --> Y2["Yes 2"] --> D["Code, tests,<br/>review"] --> Y3["Yes 3"] --> Q["Pull<br/>request"] --> M["A person<br/>merges"]
    end
    subgraph release ["When tickets are finished"]
        direction LR
        L["/pm-release<br/>document and checks"] --> W["A person<br/>deploys"]
    end
    once --> ticket --> release
    classDef person fill:#171717,color:#ffffff,stroke:#171717
    class Y1,Y2,Y3,M,W person
```

At the dark boxes, a person decides. The rest of this guide follows this order: first install and set up, then one ticket from start to end, then every other situation.

**Words that you will read often:**

| Word | What it means here |
|---|---|
| Command | A line that starts with `/pm-`. You type it in the AI tool, not in the normal terminal |
| Ticket | One request or one bug, with a number. Often from Redmine |
| Brief | One page: what the client wants, and how we know that it works |
| Branch | A separate line of the code for one ticket. The shared code does not change yet |
| Pull request | The question "may this branch go into the shared code?" A person answers it on GitHub |
| Patch | A small script that corrects old records one time, when a new version is installed |
| Development site | The site on your computer where you try your changes. The tests run there, too. Nobody works on it |
| Custom app | An app that your team wrote. Never `frappe` or `erpnext` |

## Quick start

You need `git` and Python 3.9 or newer, a Frappe app in its own git repository, and one AI tool. The kit supports Frappe and ERPNext 15 and 16. For the full flow you also need `bench`, `gh`, `pre-commit`, `semgrep` and Node 22 or newer (Frappe 16 needs Node 24). `/pm-setup` finds what is missing and installs most of it after your yes.

**Before you start, on Ubuntu:** type this line once. It needs your password, so the AI cannot do it for you.

```bash
sudo apt install pipx gh
```

Then type `gh auth login` to connect your GitHub account.

<details>
<summary>Do you want to install the other tools yourself?</summary>

These lines do it. Use `pipx`, not `pip`: newer versions of Ubuntu refuse `pip` with the message "externally-managed-environment".

```bash
pipx ensurepath
pipx install pre-commit
pipx install semgrep
pipx install ruff
pipx install pip-audit
```

Then close the terminal and open a new one, so that it finds the tools.

</details>

### 1. Install the kit in your app

```bash
git clone https://github.com/rajit-promantia/promantia-frappe-devkit.git ~/promantia-frappe-devkit
~/promantia-frappe-devkit/install.sh ~/frappe-bench/apps/<your-app>
```

The first line gets the kit, once on your computer. The second line installs the kit in your custom app. Use the folder of the app, not the folder `frappe-bench`: the kit must be in the same git repository as your code. Never install it in `frappe` or `erpnext`.

More than one custom app in the project? See [several custom apps](#several-custom-apps-in-one-project).

This adds files to your app. It does not change your app code. If a file such as `AGENTS.md` or `CLAUDE.md` is already there, the installer keeps it. Read the lines that start with `action`: they say what you must add by hand.

![A map of the files that the kit adds: the commands, the checker, the documents and the browser tests.](docs/images/folder-map.png)

### 2. Set it up

Open your AI tool in the folder of the app. For Claude Code:

```bash
cd ~/frappe-bench/apps/<your-app>
claude
```

Then type:

```text
/pm-setup
```

It asks for the name of your **development site** and for the Redmine address. One site is enough: the changes, the tests and the browser checks all run there. You do not give a test site or a production site.

- **Every other site is refused.** In Claude Code, the kit stops each `bench --site` command that names another site. So it does not need to know the name of your production site.
- **Tests write to this site.** They create records and delete them again, and a few can stay. Do not give a site that a client works on.
- **Do you want the tests on a site of their own?** This is optional. Write its name as `test_site` in `.devkit/config.json`.

It also names the tools that are missing on your computer and asks if it may install them: `pre-commit`, `semgrep`, `ruff`, `pip-audit`, the commit checks and the browser tests. It does not change Node or `bench`, because your other projects use them too.

Then it reads your app and writes the first project documents. At the end, it lists what is still missing.

Read these documents. Correct what is wrong, because the AI uses them for every ticket.

> **How to type a command.** In Claude Code and Antigravity: `/pm-req 4521`. In Codex: `$pm-req 4521`. This guide always uses `/`.

### 3. Prepare tickets and tests

**Redmine.** Save your own API key outside the repository. Never paste it in the chat. You find the key in Redmine under **My account**, **API access key**, **Show**. Type these lines in the normal terminal:

1. Create the folder:

   ```bash
   mkdir -p ~/.config/pmkit
   ```

2. Create the file, and let only yourself read it:

   ```bash
   touch ~/.config/pmkit/redmine_api_key
   chmod 600 ~/.config/pmkit/redmine_api_key
   ```

3. Add the key:

   ```bash
   nano ~/.config/pmkit/redmine_api_key
   ```

   Paste the key with Ctrl+Shift+V. Save with Ctrl+O, then Enter. Close with Ctrl+X.

You do not use Redmine? Then you can give a document or pasted text to `/pm-req`, as in step 1 of the ticket below.

**Browser tests.** Type this line in the app folder. Then fill in the test logins in `e2e/.env`. Use your development site only.

```bash
cp e2e/.env.example e2e/.env
```

Did you say no when `/pm-setup` asked to install the tools? Then also type `cd e2e && npm install && npx playwright install chromium`.

### 4. Save the kit in git

Go back to the app folder.

```bash
git checkout -b feature/<ticket>-add-dev-kit
git add -A
git commit -m "chore: add Promantia Frappe dev kit"
```

The kit's own files need no approved plan. If an app file is in the same commit, the kit refuses it: commit only the kit files here. Open a pull request and merge it.

After the merge, your colleagues get the kit with `git pull`. Each of them types `pre-commit install` once in the folder of the app. Without it, no commit is checked on their computer. Everybody saves their own Redmine key and test logins, as in step 3.

On GitHub, make **pmkit gate** a required check on GitHub for `develop`, `preprod` and `master`.

### 5. Start the first ticket

```text
/pm-req 4521
```

`4521` is the ticket number. You type only this command. After your yes to the brief, and again after your yes to the plan, the kit goes on by itself.

## Which command do I need?

![A choice picture. Change the app: a new request, a bug or a change in several custom apps with pm-req, a very small change with pm-fast, broken production with pm-hotfix. Go on with a ticket: pm-resume, pm-auto. Deliver: pm-release. Know or repair an app that exists: pm-audit, pm-spec, pm-audit-fix. Prepare an app: pm-setup, pm-seed, pm-adopt.](docs/images/which-command.png)

| Your situation | Type this | Details |
|---|---|---|
| The kit is new in this app | `/pm-setup` | [Quick start](#2-set-it-up) |
| A new request from a client | `/pm-req 4521` | [Six steps](#one-ticket-six-steps) |
| A very small change, such as the text of a message | `/pm-fast 4530` | [Small change](#a-small-change) |
| Something does not work, and you do not know why | `/pm-req 4540`; `/pm-rca` starts after your yes | [Bug](#a-bug) |
| One change needs two or more of your custom apps | `/pm-req 4551` in the app that changes most | [Several apps](#several-custom-apps-in-one-project) |
| Production is broken, and it cannot wait | `/pm-hotfix 1.4.3 "<what is broken>"` | [Hotfix](#production-is-broken) |
| You want to deliver finished tickets | `/pm-release preprod` | [Release](#a-release) |
| You must work on an app that you did not write | `/pm-audit quick` | [Unknown app](#an-app-you-did-not-write) |
| Nobody knows exactly what the app does | `/pm-spec` | [Unknown app](#an-app-you-did-not-write) |
| Old code has many problems | `/pm-audit-fix` | [Clean up](#clean-up-existing-code) |
| Tests need the same data on every computer | `/pm-seed` | [Test data](#test-data) |
| The app was built by hand until now | `/pm-adopt` | [Hand-built app](#prepare-a-hand-built-app) |
| The AI should do the steps one after another | `/pm-auto 4521` | [Automatic run](#let-the-ai-go-through-the-steps) |
| You continue tomorrow, or take over from a colleague | `/pm-resume` | [Continue](#continue-tomorrow-or-take-over) |
| You review the pull request of a colleague | `/pm-review 87` | [Review](#review-the-work-of-a-colleague) |
| The kit has a new version | `/pm-update` | [Questions](#questions-and-problems) |

**Small change or normal ticket?** Use this diagram. If you are not sure, take the normal way.

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart TD
    B["Is production broken now?"]
    B -- yes --> H(["/pm-hotfix"])
    B -- no --> C["Is it a bug with an unknown cause?"]
    C -- yes --> R(["/pm-req, finds the cause first"])
    C -- no --> D["More than 3 code files? Or fields, patches, fixtures, hooks.py, permissions, stock, money, integrations?"]
    D -- yes --> Q(["/pm-req"])
    D -- no --> F(["/pm-fast"])
```

## One ticket, six steps

![Six steps. 1 pm-req: you type it. Yes 1: the brief is right. 2 pm-plan starts by itself. Yes 2: the plan is right; a big change has one more yes before it, for the solution. 3 pm-grill, optional: only when you type it. 4 pm-dev and 5 pm-review start by themselves. 6 pm-pr starts by itself. Yes 3: before the push; a note in Redmine has its own yes. A reviewer merges.](docs/images/six-steps.png)

**You type one command and say yes three times:** for the brief, for the plan, and for the push. Between these, the next step starts by itself.

One command can do more than one step. You do not type a command for every step:

| You do | The kit then does, by itself | It stops and shows you |
|---|---|---|
| Type `/pm-req 4521` | Reads the ticket, compares it with your app, writes the brief | The brief |
| **Yes 1** | For a bug: finds the cause. Then the solution, the plan, the estimate and a check by a second AI | The solution and the plan |
| **Yes 2** | Writes the code, runs the tests, corrects what fails, writes the report, reviews the code, writes the text of the pull request | The text |
| **Yes 3** | Pushes and opens the pull request | The link. A person merges |

**A big change has one more yes.** When the change touches the database structure, old records, stock, accounting or permissions, the kit shows you the solution first. After your yes, it writes the plan. So you do not read a full plan that is built on the wrong solution.

- To stop after a step, say "only this step".
- To write the code yourself, answer the plan with "approved, I will code it". Later type `/pm-dev manual`.
- You can still type every command, for example to repeat a step.

All documents of a ticket are in one folder, for example `docs/work/4521/`. They go into git with the code, so the reviewer can read them.

The short examples below show what you *can* see. Your text will be different, because it comes from your ticket and your app.

### Step 1: understand the request

**You type** one of these:

```text
/pm-req 4521
/pm-req https://redmine.example.com/issues/4521
/pm-req 4521 ~/Downloads/request.docx
/pm-req 4521 "Paste the text of the ticket, the mail or the chat here"
```

| You give | What the kit does |
|---|---|
| A Redmine number or link | Reads the description, all notes and the attachments. It needs the Redmine address and your key, see [Prepare tickets and tests](#3-prepare-tickets-and-tests) |
| A document | Reads Word, PDF or text |
| Pasted text | Saves it word for word with the ticket. You need no Redmine key. Pasted text has no attachments: give them as files |

The number is always needed, because the branch and the folder of the ticket use it. You can also give a number **and** paste more text, for example an answer of the client that is not in Redmine yet.

**What happens.** The AI makes a branch for the ticket. It reads the request and compares it with your app: how does it work today, which records exist, can ERPNext already do this? It writes no code.

**You get** `01-requirement.md`, the brief. For our example:

> **AC-1** Christmas is planned from 18 to 26 December. When a user saves a Winter Sale from 20 December, it is refused. The message names Christmas.
>
> **AC-2** The same happens when the Winter Sale comes from a file.
>
> **Open question, blocking:** some old Occasions already share days. May users still correct them?

`AC` means *acceptance criterion*: a sentence that can be tested.

**You decide:** is this what the client wants? Send open questions to the client. The kit does not post anything in Redmine at this step. When the brief is right, say so and give your name. **Your yes starts step 2.**

### Step 2: plan the solution

**It starts by itself** after your yes to the brief. To repeat it, type `/pm-plan`.

**What happens.** The AI compares at least two solutions. It writes the design and the test cases. For a big change, it stops here and asks if the solution is right. Then it writes the steps and an estimate. Then a second AI, that did not write the plan, compares the plan with the request and with the real code. This is `/pm-plan-review`. In Claude Code it starts by itself. In a tool that cannot start a second AI, open a new session and type it.

**You get** four documents:

| File | What is in it | In our example |
|---|---|---|
| `02-solution.md` | The solutions, the choice and the reason | The rule goes on the server, not in the form, because an import does not use the form |
| `03-plan.md` | Small steps, each with its files and its test | Step 1: the rule. Step 2: old Occasions. Step 3: a setting to switch the rule off |
| `03b-plan-review.md` | What the second AI found | "No test for a sale that starts on the last day of another sale" |
| `03c-estimate.md` | Hours for each part, also as `.csv` for Excel | |

**You decide:** is this the right solution? The developer who works on the ticket approves the plan. Your name is saved. **Your yes starts the code, the tests and the review**, so read the plan carefully. If somebody changes the brief, the solution or the plan later, the approval is not valid any more.

The hours are the working time of the kit. They are not the hours of a developer. Do not use them as a price for the client.

### Step 3 (optional): check that you understand it

This step runs only when you type it, before you say yes to the code or later. Use it when somebody else wrote the plan, when you are new in the project, or when the change touches stock, accounting or permissions.

**You type:**

```text
/pm-grill
```

**What happens.** The AI asks you 8 questions about this ticket, one at a time. For example:

> An import contains a Winter Sale from 20 December. Which part of the code refuses it, and when does it run?

Answer in your own words. Simple English is fine. If an answer is wrong, you get an explanation and another question.

**You get** `04-understanding.md` with your answers. To pass, 6 of 8 answers must be right. The four most important topics must all be right: the business, the order in which the code runs, the old records, and what happens when something fails.

**Why?** You will explain this change to the client, and you may repair it next year. The result is saved for the reviewer. It blocks nothing: the code can start as soon as the plan is approved.

### Step 4: build and test it

**It starts by itself** after your yes to the plan. You type a command only in these cases:

```text
/pm-dev ai
/pm-dev manual
/pm-dev verify
```

| Command | Use it when |
|---|---|
| `/pm-dev ai` | You want the AI to write the code again, or after `/pm-grill` |
| `/pm-dev manual` | You wrote the code yourself. The AI compares it with the plan and tests it |
| `/pm-dev verify` | You changed something after the tests, and want to run them again |

**What happens.** The AI follows the plan step by step. For each step with a unit test, it writes the test first. Then it builds, migrates and runs the tests on your **development site**, and tries the change in a real browser. For our example it also saves an Occasion without the form, and an Occasion that existed before the change.

**You get** the code, a browser test in `e2e/tests/4521.spec.ts`, and `06-test-report.md`. The report also says what was *not* tested.

**You decide** only when the AI stops and asks. It stops when the plan is wrong, or when the same step fails twice.

### Step 5: review the code

**It starts by itself** when the tests pass. To repeat it, type `/pm-review`.

**What happens.** An AI that did not write the code reads the change. It looks for mistakes, missing permission checks, slow queries, version problems and old records that can fail.

**You get** `07-review.md`. Each finding says what breaks and for whom. The verdict is one of these:

- **Approved**, sometimes with comments: go on.
- **Blocked:** the AI corrects the findings, tests and asks for a new review. After 3 tries it stops and asks you.

**You decide** about findings where both answers can be right.

### Step 6: open the pull request

**The text is written by itself** when the review is approved. Then it stops. To repeat it, type `/pm-pr`.

**What happens.** The AI fills in the pull request template of your repository. It also writes a note for the client in plain words: what changes on the screen, and how to test it.

**You get** `08-client-note.md`, a line in `CHANGELOG.md` and, after your yes, the pull request on GitHub.

**The result can also go to Redmine.** When the ticket came from Redmine, you see a short note too, `09-redmine-note.md`: what changed, how many tests passed, what was not tested, and how to check it. The kit posts it on the ticket only when you say yes to it. This is a separate question, because your client can perhaps read the ticket. Your Redmine key must be allowed to add notes.

**You decide:** read the title, the target branch and the text. Nothing is pushed before you say yes. **A person does the review on GitHub and the merge.** The kit never merges.

### When you have to go back

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    P["/pm-plan"] --> D["/pm-dev"]
    P -. "optional" .-> G["/pm-grill"] -.-> D
    D --> R["/pm-review"] --> Q["/pm-pr"]
    G -- "the plan is unclear" --> P
    D -- "the plan is wrong" --> P
    R -- "blocked" --> D
    Q -- "code changed after the review" --> D
```

This is normal. Type `/pm-resume` at any time to see where you are.

## Other situations

### A small change

**When:** at most 3 code files, and you know exactly what to do. Our example: the message says "overlaps", and the client wants "is already planned for these days".

```text
/pm-fast 4530 "Change the message: say 'is already planned for these days', not 'overlaps'"
```

**What happens:** you get a short brief and a short plan together. A second AI checks them. There is one approval. Your yes starts the code, the tests and the review. It stops again before the push.

**You get:** `01-requirement.md`, `03-plan.md`, the plan review and the estimate. After that, the same test report, review and pull request as for a normal ticket.

**You decide:** is the change right, and is it true that no old record is affected?

**Do not use it** for a bug with an unknown cause, or for a change to fields, patches, fixtures, `hooks.py`, permissions, stock, accounting, tax, payments or integrations. The label of a field is part of the DocType file, so it does not fit either. If the change grows too big, the kit stops it, and the ticket moves to the normal way.

### A bug

**When:** something is wrong and you do not know the cause. For example: the sales report counts the orders of 22 December twice.

```text
/pm-req 4540
```

**What happens:** `/pm-req` collects the facts. After your yes, `/pm-rca` starts by itself. It repeats the problem on the development site, follows it through the code, and finds the change that caused it. It repairs nothing.

**You get** `05-rca.md`: the cause, since when, how many records are already wrong, two or three ways to repair it, and why no test found it.

The plan starts by itself after it, as in step 2.

**You decide** when you see the plan: is the explanation right, and is this the repair that you want?

**Do not use it** when you already know the cause and the repair is very small. Then use `/pm-fast`. If the problem cannot be repeated, the command says so and stops. That is a useful result too: collect more facts first.

### Production is broken

**When:** users cannot work, or the system saves wrong stock, tax or accounting data, or there is a security hole, and it cannot wait for the next release.

```text
/pm-hotfix 1.4.3 "Users cannot save an Occasion. An error appears"
```

`1.4.3` is the new version number: the last version plus one at the end. You can give a Redmine number in place of the text.

**What happens:** the branch starts from `master`, not from `develop`. The cause is still found before the repair. The plan, the tests and the review stay, but in the short form when the change is small enough.

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    M["master"] --> H["hotfix/1.4.3-..."]
    H --> PR["Pull request<br/>to master"]
    PR --> T["A person merges,<br/>tags and deploys"]
    T --> A["Pull request<br/>master to preprod"]
    T --> B["Pull request<br/>master to develop"]
```

**You get:** a pull request to `master`, and the instructions for the tag. After the merge, two more pull requests bring the repair back to `preprod` and `develop`. Without them, the next release brings the bug back.

**The technical lead confirms** that it is really a hotfix. **You approve the plan.** If the system is saving wrong data at this moment, first switch the customisation off with its setting. The switches are listed in `docs/context/CUSTOMISATIONS.md`.

**Do not use it** when the bug can wait for the next release. Then it is a normal [bug](#a-bug).

### Several custom apps in one project

**When:** one client has two or more custom apps in the same bench. Our example: `client_sales` holds the sales, and `client_shipping` plans the parcels. Both are custom apps, not Frappe or ERPNext.

**Install the kit in all of them with one command:**

```bash
cd ~/frappe-bench/apps
~/promantia-frappe-devkit/install.sh client_sales client_shipping
```

Then type `/pm-setup` once in each app. All apps are equal: each one has its own rules, tickets and `docs/PRODUCT.md`. An app that comes later: run `install.sh` for that app. The kit finds the others, because they are in the same bench.

**Optional: one description for all apps.** If one app is clearly the centre of the project, add `--main client_sales`. Then `docs/PRODUCT.md` is kept only there, and the other apps point to it. Nothing else changes. To undo it, delete the line `main_app` in `.devkit/config.json` of the other apps, and write their own `docs/PRODUCT.md`.

**A ticket in one app** works as always. Open that app and type `/pm-req`.

![One plan lists both apps in merge order, and one yes counts for both. Then client_sales and client_shipping each get their own branch, tests and review. One last yes pushes both. The pull request of client_sales is merged first, the one of client_shipping second.](docs/images/several-apps.png)

**A ticket that changes two apps.** Example: "No parcels may leave on the last day of a sale." The sale needs a new field in `client_sales`, and `client_shipping` must read it.

1. Open the app that changes most, here `client_sales`. In Claude Code, also give it the other app: `/add-dir ../client_shipping`. Claude asks if you trust this folder, and then if you want to add it: answer yes to both. Then type `/pm-req 4551`. The list of commands now also shows the ones of the other app, for example `/client_shipping:pm-req`. Take the short name, `/pm-req`.
2. You get **one** brief and **one** plan. The plan has a table with the apps, in the order in which they must be merged.
3. Your yes to the plan counts for both apps. The kit copies the approved plan into the other app.
4. Each app gets its own branch, tests and code review. The kit goes from one app to the next.
5. When all apps are ready, it asks you once: may I push both? Then it opens one pull request per app. Each one says which must be merged first.

**You decide:** is the merge order right, and does each app still work while the next one is not merged yet?

**Good to know:**
- If the plan changes, you approve it again in the app where you started. Until then, no app accepts code for this ticket.
- `docs/context/PROJECT-HOOKS.md` shows where two apps change the same thing, for example both check a Sales Order when it is submitted. The plan reads it.
- GitHub cannot check the merge order. The person who merges must follow it.

### A release

**When:** finished tickets go from `develop` to `preprod`, or from `preprod` to `master`.

```text
/pm-release preprod
/pm-release production 1.5.0
```

**What happens:** the AI collects all tickets since the last release, the patches, the changed fields, and every step that was skipped. It runs the checks on the whole app. It writes a plan for going back if something fails.

**You get** a document such as `docs/releases/1.5.0.md` with a checklist, and a pull request after your yes.

**The release owner decides** when to deploy, ticks the checklist, and does the work: backup, test migration, deployment and tag. The kit never deploys.

**Do not use it** for one urgent repair; use `/pm-hotfix`. It also stops when a ticket is not finished. The checks compare with the last release, so the repository needs a version tag, for example `v1.4.0`.

### An app you did not write

There are two commands. They answer two different questions.

**What can go wrong?**

```text
/pm-audit quick
/pm-audit deep
```

Use it before the first change to an app that you do not know. `quick` reads the app in about one hour. `deep` starts many agents. It needs one more skill (install the kit with `--all-skills`), and it asks you before it starts.

**You get** a list of risks in `docs/audit/<date>-audit.md`: how serious each one is, where it is, and what to repair first. The project documents are filled in too. **You decide** what to repair, and when. It changes no code.

**What does the app do today?**

```text
/pm-spec
/pm-spec occasions
/pm-spec review occasions
```

The first line lists the parts of the app. The second writes down one part, here everything about Occasions. The third goes through the result with a person.

**You get** `docs/spec/occasions.md`, with one entry for each feature: who uses it, the rules, the messages and the settings. **The consultant decides** for each feature: *Correct*, *Wrong* or *Not used*. Code can show what the app does. It cannot show if the client wanted it.

**Do not use** `/pm-spec` to find bugs; use `/pm-audit`. After you have a spec, every ticket that changes this code must also say what changed in the spec.

### Clean up existing code

**When:** the app works, but it has many known problems, and you want to repair them in small, safe tasks.

**At the end you have four things:**

1. The confirmed bugs are repaired.
2. The code is cleaned up: unused code and duplicates are gone.
3. **A test suite for the whole app**, with unit tests and browser tests. It must pass two times in a row.
4. **A complete `docs/PRODUCT.md`**: what the app is for, who uses it, the main flows, the rules that must never break, and the most important customisations.

It also makes `docs/context/SITE-CUSTOMISATIONS.md`: a list of everything that was changed on the site itself, such as extra fields, scripts, workflows and print formats. Letter heads, email templates, workspaces, translations and naming rules are in it too. The list has three parts: **only on the site**, **in an app but different on the site** (somebody changed it after the export, or the site was not migrated), and the same in both. It is read from your development site, so use a recent copy of production.

```text
/pm-audit-fix
/pm-audit-fix run
/pm-audit-fix status
```

| You type | What it does |
|---|---|
| `/pm-audit-fix` | Runs the scanners. Reads the app with our coding standards: 22 areas, for example security, queries, permissions and tests. Runs the tests that exist. Writes the findings, the tasks and the hours. A second AI checks them. It repairs nothing |
| `/pm-audit-fix run` | After your approval: repairs the next task, up to an open pull request |
| `/pm-audit-fix status` | Shows which tasks are finished, and which wait for a person |

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    A["/pm-audit-fix<br/>finds and plans"] --> L["You approve<br/>the list"]
    L --> R["/pm-audit-fix run<br/>one pull request"]
    R --> M["A person<br/>merges"]
    M -- "next task" --> R
    M -- "all done" --> C["All tests twice,<br/>final scan"]
    classDef person fill:#171717,color:#ffffff,stroke:#171717
    class L,M person
```

**You get** a folder `docs/audit/<date>/` with the findings (`FINDINGS.md`), the tasks (`PLAN.md`) and the hours (`ESTIMATE.md`). Then you get one pull request for each task. In the picture, a person decides at the dark boxes.

`SUITE.md` shows the tests before and after. `docs/TESTING.md` shows which flow has which test, and what is not tested. Vue pages are not part of the browser tests.

**You answer questions:** the AI can read in the code *what* the app does, but not if the client wanted it. Rules that nobody confirmed are marked "(from the code)" in `PRODUCT.md`.

**You decide once:** which tasks, in which order. After this yes, the AI works on the tasks marked "unattended" up to an open pull request, without a new approval for each one. It may only change the files on the list. Changes to fields, patches, fixtures and `hooks.py` always need a person. **A person merges** each pull request.

**You already have an open audit?** Type `/pm-audit-fix` again after you updated the kit. It does not start a second plan. It adds what is new to the open one, keeps the finished tasks, and asks for your yes again.

**Do not use it** when you only want to know the risks; use `/pm-audit`. Do not use it for new features. If the audit finds an open security hole, tell the technical lead before you push the documents.

### Test data

**When:** a test passes on your computer and fails on another one, because the data is different.

```text
/pm-seed
/pm-seed run
```

**What happens:** the first command designs the data: test users for each role, customers, items and settings. For our example, also the setting that switches the rule on. The second command loads it into your development site. You can run it again: records that exist stay as they are.

**You get** `e2e/seed/seed.json`. Passwords are not in this file. They stay in `e2e/.env` on your computer.

**You decide** which roles and special cases the tests need.

**When to run it:** at any time, also before your first ticket. The test data needs no approved plan. The browser tests of a ticket do. **Do not use it** for a production site, or to create invoices and orders. Each test creates its own.

### Prepare a hand-built app

**When:** the app was built without the kit. The rules are in the heads of the developers, and there are few tests.

```text
/pm-adopt
/pm-adopt stage 1
```

**What happens:** the first command measures how ready the app is and makes a plan. Then you work through four stages, in this order:

1. **Knowledge:** the AI asks you about the business rules and writes them down.
2. **Tests:** tests show what the app does today, before anybody changes it.
3. **Protection:** checks on GitHub, and settings to switch customisations off.
4. **Automatic runs:** three normal tickets first, then `/pm-auto`.

**You get** `docs/adoption/PLAN.md` and a level from 0 to 4. The work itself is done in normal tickets.

**The technical lead decides** the order, and which parts the AI must not change yet, for example the tax calculation.

**Do not use it** to clean up code. It makes the app known and tested. It does not make old code good.

### Let the AI go through the steps

**When:** you have done a few tickets by hand with the kit, and the project documents are good.

```text
/pm-auto 4521
```

**What is different from `/pm-req`?** You approve the brief and the plan together, so there is one stop less. It also keeps a log, and it can prepare tickets while you are away.

**What happens:** the AI does the same steps, one after another, without the optional `/pm-grill`. It stops where a person must decide (the dark boxes).

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    A["Brief, plan,<br/>plan review"] --> S1["Stop 1<br/>Brief and plan<br/>approved"]
    S1 --> B["Code, tests,<br/>code review"]
    B --> S2["Stop 2<br/>You say yes"]
    S2 --> P["Pull<br/>request"]
    classDef person fill:#171717,color:#ffffff,stroke:#171717
    class S1,S2 person
```

It tries each of the work steps at most 3 times. It also stops when it needs something that the plan does not contain.

**You get** the same documents, and `AUTO-LOG.md` with everything it did.

| You type | What it does |
|---|---|
| `/pm-auto 4521` | Runs the ticket up to the next stop |
| `/pm-auto` | Continues the current ticket |
| `/pm-auto 4521 --prepare` | Writes only the brief and the plan, while you are away. It passes no step |
| `/pm-auto queue` | The same for all waiting Redmine tickets. First set `redmine_ai_query` in `.devkit/config.json` |

A small ticket can run with only one stop. This is the *unattended* mode: you approve the brief, the plan and the opening of the pull request together. The merge is still done by a person.

**Do not use it** for your first tickets, or when the request is not clear.

### Continue tomorrow, or take over

**When:** you open a new session, change to another AI tool, or take over from a colleague.

```text
/pm-resume
/pm-resume 4521
```

Use the first line on the branch of the ticket.

**What happens:** each command that works on a ticket writes a short note when it stops, `HANDOFF.md`. `/pm-resume` reads it, compares it with the real code, tells you in five lines where the ticket is, and goes on with the next step.

**You decide** what to do if the note and the code are different.

**Good to know:** if you take over a ticket, `/pm-grill` is a quick way to see if you understand the plan. It is optional. **Do not use it** to start a new ticket.

### Review the work of a colleague

```text
/pm-review 87
```

`87` is the number of the pull request. You can also give a branch name. The AI reads the change and shows you the findings. It writes comments on GitHub only when you ask for it. **You decide** which findings are right, and you give the approval on GitHub yourself.

## What runs underneath a command

You type one command. Four things then work together:

| Part | What it is | Where it is |
|---|---|---|
| **The command** | A text file with the steps, called a skill. `/pm-plan` is the file `pm-plan/SKILL.md` | `.agents/skills/` |
| **Knowledge** | Other skills that the command loads, such as our coding standards | `.agents/skills/` |
| **A helper agent** | A separate AI session with a fixed job and model. The one who checks never sees how the work was written | `.claude/agents/` (Claude Code) |
| **The checker** | A script, not an AI. It says if a step is done, and which step comes next | `.devkit/bin/pmkit` |

```mermaid
%%{init: {"theme": "neutral"}}%%
flowchart LR
    Y(["You type /pm-req,<br/>or you say yes"]) --> C["Command<br/>its SKILL.md"]
    C --> K["Loads the skills<br/>it needs"]
    K --> A["Your session, or a<br/>helper agent, does the work"]
    A --> D["Writes one document<br/>in docs/work/"]
    D --> P{"Script:<br/>is the step done?"}
    P -->|"yes: next step"| C
    P -->|"a person must decide"| Y
```

### What each skill does

A skill is a text file with knowledge for the AI. You do not type its name: the `/pm-` command loads it.

| Skill | What it gives the AI | Do I install it? |
|---|---|---|
| `promantia-frappe-standards` | Our coding rules, each with a number such as SQL-02, and a scanner that finds breaks of the rules | No, it comes with the kit |
| `frappe-code-review` | A check list for a review: is it correct, safe and fast | No, it comes with the kit |
| `frappe-app-dev` | How to change, run and test a Frappe app | No, it comes with the kit |
| `technical-writing` | How to write short, clear English in a pull request or a note | No, it comes with the kit |
| `resolve-backport-conflicts` | How to solve a merge conflict when a fix goes back into an older branch | No, it comes with the kit |
| `deep-app-audit` | A long audit of a whole app | Only for `/pm-audit deep`: run `install.sh` with `--all-skills` |
| superpowers | How to find the cause of a bug, how to write the test first, and a check list for plans | Optional |
| ponytail | One question for a review: is every changed line needed? | Optional |

### Which command uses which skill

| Command | Skills that it loads | Helper agent | Optional, if you installed it |
|---|---|---|---|
| `/pm-req` | none, it reads the request, your code and `docs/` | `pm-analyst` | |
| `/pm-rca` | `frappe-app-dev`, `promantia-frappe-standards` | `pm-analyst` | superpowers: `systematic-debugging` |
| `/pm-plan` | `promantia-frappe-standards` | `pm-analyst` | |
| `/pm-plan-review` | `promantia-frappe-standards`, `frappe-code-review` | `pm-reviewer`, always a new one | superpowers: `writing-plans`, only its check list |
| `/pm-grill` | none, it reads the documents of the ticket | your own session | |
| `/pm-dev` | `frappe-app-dev`, `promantia-frappe-standards` | `pm-developer` | superpowers: `test-driven-development` |
| `/pm-review` | `promantia-frappe-standards` and its scanner, `frappe-code-review` | `pm-reviewer`, always a new one | ponytail: `ponytail-review` |
| `/pm-pr` | `technical-writing` | your own session | |
| `/pm-fast`, `/pm-auto` | the same skills as the steps that they go through | the same agents | the same |
| `/pm-hotfix` | the same. When the way back to develop has a conflict, you type `/resolve-backport-conflicts <pull request>` | the same agents | the same |
| `/pm-audit` | `promantia-frappe-standards` with its scanner, `frappe-code-review`. `deep` also needs `deep-app-audit` (install with `--all-skills`) | `pm-analyst` | |
| `/pm-audit-fix` | `promantia-frappe-standards` (the text, the checklist and the scanner) and `frappe-code-review`, then the same skills as a ticket for each task | all three agents | the same |
| `/pm-spec` | none, it reads the code | a `pm-reviewer` does the second reading | |
| `/pm-adopt` | the skills of `/pm-audit`, because it runs `/pm-setup`, `/pm-audit` and `/pm-seed` | your own session | |
| `/pm-release` | the scanner of `promantia-frappe-standards` | your own session | |
| `/pm-setup`, `/pm-seed`, `/pm-resume`, `/pm-update` | none, they use the script and your project files | your own session | |

**When does a helper agent work?** A review always gets a new `pm-reviewer`, so that nobody checks their own work. For the other steps, a command that you type runs in your own session. The kit gives the step to the helper agent when your session uses another model than the step needs, and always in `/pm-auto`.

The agents `pm-analyst` and `pm-reviewer` use the model **opus**. `pm-developer` uses **sonnet**. Agents and models work like this in Claude Code only. In Codex and Antigravity, you choose the model yourself.

### Where the skills come from

- **Ours.** The installer copies the `/pm-` commands from this repository, and eight skills from `frappe-promantia-skills`: `promantia-frappe-standards`, `frappe-code-review`, `frappe-app-dev`, `technical-writing`, `resolve-backport-conflicts`, `fix-issue`, `ship-it` and `code-style`. No `/pm-` command names the last three. You can ask for them yourself.
- **Optional, from others.** [superpowers](https://github.com/obra/superpowers) and [ponytail](https://github.com/DietrichGebert/ponytail) are not part of the kit, and the installer does not install them. The kit works without them. If you have them, the commands in the table use them, but only for that one part: the steps and rules of the kit win. `/pm-setup` tells you which ones it found. To install them, type these lines in Claude Code:

  ```
  /plugin install superpowers@claude-plugins-official
  /plugin marketplace add DietrichGebert/ponytail
  /plugin install ponytail@ponytail
  ```

- **No command uses these.** `diagram-design` is for diagrams in client documents; ask for it by name. For a website or portal page, take one design skill, Hallmark or taste, not both. Graphify is not used: the kit makes its own map of your app in `docs/context/`.

More detail is in [docs/REFERENCE.md](docs/REFERENCE.md#skills-installed-from-frappe-promantia-skills).

## What is checked, and where

A script checks the steps. This is not the opinion of an AI. The script looks for the approval, and when the approval is not there, the answer is no. Only one check here is done by an AI: at the commit, Claude reads the change.

![Four places. Edit: is the plan approved, only your development site. Commit: the same approval, not on develop, lint, semgrep, Claude reads the change. Pull request: every step passed, no code change after the review, documents up to date. Release: lint on all files, new semgrep findings, security problems in dependencies.](docs/images/where-checked.png)

- **Edit.** Only Claude Code has this check. In the other tools, the first hard check is the commit.
- **Commit.** Each developer runs `pre-commit install` once in each clone. If your team does not use `pre-commit`, run `install.sh` once in each clone; then there is no lint, semgrep or Claude check at the commit. Without either of them, nothing is checked on this computer. If Claude or `semgrep` is not installed, that part prints `NOT REVIEWED` or `NOT RUN`, and the commit goes on.
- **Pull request.** Make **pmkit gate** a required check on GitHub. Pull requests that change only documents, kit files or files in `e2e/` do not need a ticket record.
- **Release.** `/pm-release` runs the same checks and puts the result in the release document.

**A step can be skipped, but not in secret.** The technical lead can tell the AI tool to skip a step, with a name and a reason. Both are printed in the pull request.

## What the kit cannot do

- **It is a record, not a lock.** Somebody can edit the files or let an AI answer the questions. The script saves a name. It cannot know if this person really said yes. So keep the human review and the branch protection on GitHub.
- **It does not know your client.** It finds questions. A person must answer them.
- **The AI can be wrong,** in the plan, in the code and in the review. A second AI finds many mistakes, not all.
- **It sees only the site that you give it.** Fields, scripts and workflows that exist only on a site are in the list `docs/context/SITE-CUSTOMISATIONS.md`. It is read from your development site. A change that somebody made only in production is missing, until you use a new copy.
- **Browser tests** cover normal ERPNext screens. Vue pages are not covered yet.
- **It cannot enforce a merge order.** When a ticket changes several apps, each pull request says which one comes first. A person must follow it.
- **It does not merge or deploy.** People do this. It writes a note in Redmine only after your yes to this note.
- **It does not work the same in every tool.** The check on edit and the choice of the AI model work only in Claude Code.

## Questions and problems

**Is this slower?**
At the start, yes. You spend time on questions before the code, and less on repairs after it. For a very small change, use `/pm-fast`.

**The commit is refused: "Plan approval comes first".**
A step is missing. Type `/pm-resume`. It names the next command.

**"No direct commits on 'develop'".**
Make a branch with the ticket number, for example `feature/4521-no-overlap` or `bugfix/4540-double-orders`. `/pm-req` does this for you.

**"The requirement, solution or plan changed after the approval".**
Somebody edited these documents. Type `/pm-plan-review`, then ask for the approval again.

**"Code changed after 'reviewed' passed".**
The review is for older code. Type `/pm-dev verify`, then `/pm-review`.

**The Claude review blocks my commit, and I think it is wrong.**
Read the finding first. Then you, not the AI, can skip it one time: `SKIP=claude-review git commit -m "..."`. This check sends the staged change to Claude with your own login.

**"pmkit gate" is red on the pull request that adds the kit.**
The pull request also changes an app file, and app code needs a ticket. Move that change to its own ticket.

**The release check says "no v\* tag found".**
It compares with the last release. Create a tag for the version that is in production now, for example `v1.4.0`.

**The installer says "could not clone".**
The skills repository cannot be reached, for example because you have no network. Get a copy, and run `install.sh` again with `--skills-dir <path to the copy>`. Until then, the commands work without our coding standards and without the check list for reviews.

**My colleagues do not see the commands.**
Look at the output of the installer. If a `.gitignore` rule hides the files, it prints an `action` line with the solution.

**How do I update the kit?**
Start Claude Code in the folder of your app and type:

```text
/pm-update
```

It shows what is new and asks for your yes. Then it updates the kit on its own branch, and asks again before it opens the pull request. Your documents and settings stay. After the merge, close Claude Code and start it again. Only one developer does this. The others type `git pull` in the app. With several custom apps, do it once in each app.

**The command `/pm-update` is not there?** Then your kit is older than version 1.17.0. Update it by hand this one time: commit your own work, then type this in the terminal, in any folder:

```bash
git -C ~/promantia-frappe-devkit pull
~/promantia-frappe-devkit/install.sh ~/frappe-bench/apps/<your-app>
```

It replaces the files of the kit, and keeps your documents and settings. Read the lines marked `action`: if your `AGENTS.md` has the old flow, copy the section "How work moves" from the new one. Without it, the AI does not start the next step by itself. Do not use `--force`, unless you want to replace them with empty ones.

**Can I work without an AI tool?**
You can write the code yourself: use `/pm-dev manual`. The other steps need one.

**Where is the rest?**
Options, settings, models, estimates, Obsidian and the script for CI are in the [reference](docs/REFERENCE.md).
