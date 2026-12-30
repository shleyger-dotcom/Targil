import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
vm.runInThisContext(html.match(/<script id="logic">([\s\S]*?)<\/script>/)[1]);
const { validateLead, readLeads, fetchRate, formatIls } = globalThis;

const lead = { name: "Dana", email: "dana@example.com", details: "Help" };
const storage = (value) => () => ({ getItem: () => value });
const reply = (body, status = 200) => async () => new Response(JSON.stringify(body), { status });

test("validateLead accepts a complete request", () => {
  assert.deepEqual(validateLead(lead), {});
});

test("validateLead reports every empty field", () => {
  assert.deepEqual(Object.keys(validateLead({ name: "", email: "", details: "" })), ["name", "email", "details"]);
});

test("validateLead rejects malformed emails", () => {
  for (const email of ["dana", "dana@", "dana@example", "da na@example.com"]) {
    assert.ok(validateLead({ ...lead, email }).email, email);
  }
});

test("readLeads returns the stored list", () => {
  assert.deepEqual(readLeads(storage(JSON.stringify([lead]))), [lead]);
});

test("readLeads returns an empty list for missing or damaged data", () => {
  for (const value of [null, "", "{broken", "{}", "5"]) assert.deepEqual(readLeads(storage(value)), []);
});

test("readLeads returns an empty list when storage is blocked", () => {
  assert.deepEqual(readLeads(() => { throw new Error("blocked"); }), []);
});

test("fetchRate returns the ILS rate and update time", async () => {
  const result = await fetchRate(reply({ rates: { ILS: 3.3 }, time_last_update_unix: 100 }), "default");
  assert.deepEqual(result, { rate: 3.3, updatedAt: 100000 });
});

test("fetchRate rejects HTTP errors, bad rates and network failures", async () => {
  await assert.rejects(fetchRate(reply({ rates: { ILS: 3.3 } }, 429)));
  for (const body of [null, {}, { rates: {} }, { rates: { ILS: 0 } }, { rates: { ILS: "3.3" } }]) {
    await assert.rejects(fetchRate(reply(body)), /no valid ILS rate/);
  }
  await assert.rejects(fetchRate(async () => { throw new TypeError("offline"); }), /offline/);
});

test("formatIls rounds and groups digits", () => {
  assert.equal(formatIls(3.317536, 2), "₪3.32");
  assert.equal(formatIls(8293.84, 0), "₪8,294");
  assert.equal(formatIls(0, 0), "₪0");
});
