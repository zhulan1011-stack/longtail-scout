"""Web analyzer QA: run the page's pure JS under Node (no browser needed).

Covers parity with agent.py on the tri-state authority/honeypot logic,
dashboard failure rows, and icon fallback escaping. Skipped only if
Node is unavailable; CI images ship Node for the sloplint step.
"""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

NODE_CHECKS = r"""
const assert = require("assert");
const m = require(process.argv[2]);
// authorityLive must mirror agent.py: empty/unknown is UNKNOWN, not PASS/FAIL
assert.strictEqual(m.authorityLive(""), null);
assert.strictEqual(m.authorityLive("unknown"), null);
assert.strictEqual(m.authorityLive("n/a"), null);
assert.strictEqual(m.authorityLive(null), null);
assert.strictEqual(m.authorityLive("no"), false);
assert.strictEqual(m.authorityLive("yes"), true);
assert.strictEqual(m.authorityLive("SomeAuthorityAddress111111111111111"), true);
assert.strictEqual(m.yesNo("unknown"), null);
// parseMints dedupe/invalid/overflow
const parsed = m.parseMints(
  "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263\nbad!\n" +
  "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263");
assert.strictEqual(parsed.mints.length, 1);
assert.strictEqual(parsed.invalid.length, 1);
// failure row must span exactly the 5 table columns
const dash = m.renderDashboard([], [{mint: "X".repeat(32), error: "token not found"}], {});
assert.ok(dash.includes('colspan="5"'), dash);
assert.ok(!dash.includes('<span class="rank">'), dash);
// icon fallback cannot break out of the onerror attribute via symbol
const icon = m.tokenIcon({symbol: "'-alert(1)-'", icon: "https://example.com/x.png"});
assert.ok(!icon.includes("alert(1)"), icon);
// buildMemo: honeypot unknown is an explicit UNKNOWN check, authority
// empty string is UNKNOWN +10, never PASS
const memo = m.buildMemo("DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263", {
  market: {data: {attributes: {name: "T", symbol: "T", price_usd: "1",
    fdv_usd: 1000000, market_cap_usd: 900000, volume_usd: {h24: 1000},
    total_reserve_in_usd: 100000}},
    included: [{type: "pool", attributes: {reserve_in_usd: 100000}}]},
  info: {data: {attributes: {gt_score: 80, mint_authority: "",
    freeze_authority: "unknown", is_honeypot: "unknown",
    developer_holding_percentage: 0,
    holders: {count: 10, distribution_percentage: {top_10: 20}}}}},
  holders: null, trending: null}, {holders: "403", trending: "down"});
const byName = Object.fromEntries(memo.checks.map(c => [c.name, c]));
assert.strictEqual(byName["Mint authority"].verdict, "UNKNOWN");
assert.strictEqual(byName["Freeze authority"].verdict, "UNKNOWN");
assert.strictEqual(byName["Honeypot flag"].verdict, "UNKNOWN");
assert.strictEqual(byName["Honeypot flag"].points, 0);
assert.ok(memo.unverified.some(u => u.includes("Honeypot")));
assert.ok(byName["Top-10 holder concentration"].source.includes("distribution_percentage"));
// samples carry the explicit honeypot UNKNOWN and clear authority wording
for (const s of m.SAMPLES) {
  assert.ok(s.checks.some(c => c.name === "Honeypot flag" && c.verdict === "UNKNOWN"), s.symbol);
  assert.ok(!JSON.stringify(s).includes('API reports'), s.symbol);
}
const html = m.renderMemo(m.SAMPLES[2], {});
assert.ok(html.includes("Structural checks") && html.includes("UNKNOWN"));
assert.ok(html.includes("Could not verify"));
console.log("web checks ok");
"""


class TestWebAnalyzer(unittest.TestCase):
    def test_web_pure_js(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node not available")
        page = (ROOT / "web" / "index.html").read_text()
        script = re.search(r"<script>(.*)</script>", page, re.S).group(1)
        with tempfile.TemporaryDirectory() as td:
            mod = Path(td) / "analyzer.js"
            mod.write_text(script)
            checks = Path(td) / "checks.js"
            checks.write_text(NODE_CHECKS)
            proc = subprocess.run([node, str(checks), str(mod)],
                                  capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("web checks ok", proc.stdout)

    def test_responsive_css_guards(self):
        page = (ROOT / "web" / "index.html").read_text()
        # 390px: table compacts instead of forcing sideways scroll,
        # touch targets reach 44px, nav CTA yields to the brand.
        for needle in ("@media(max-width:520px)", "header.nav .btn{display:none}",
                       ".token-name{display:none}", "min-height:44px",
                       "overflow-x:clip", "@media(max-width:1100px)"):
            self.assertIn(needle, page)


if __name__ == "__main__":
    unittest.main()
