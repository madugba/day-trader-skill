"""Tests for trading-system/: the central context layer above the 11 skills.

Offline, standard library only. They check structure, Markdown references,
the safe defaults, config compatibility with trader-budget, the preflight
script's refusals, and that setup.sh never overwrites existing data.
"""

import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from _load import ROOT

TS = os.path.join(ROOT, "trading-system")

CONTEXT = ["README", "TRADING_IDENTITY", "TRADING_PHILOSOPHY", "MARKET_STRUCTURE", "STRATEGIES",
           "TECHNICAL_ANALYSIS", "RISK_MANAGEMENT", "PSYCHOLOGY", "TRADING_RULES", "TRADE_VALIDATION",
           "KNOWLEDGE_BASE", "SKILL_COORDINATION", "DAILY_WORKFLOW", "USER_PROFILE"]
MEMORY = ["README", "trading_journal", "lessons_learned", "performance", "market_observations",
          "strategy_experiments", "decision_history"]
SKILLS = ["trader-scanner", "trader-news", "trader-entry", "trader-exit", "trader-timemachine",
          "trader-risk", "trader-budget", "trader-broker", "trader-alerts", "trader-analyst",
          "trader-pelosi"]


def read(*parts):
    with open(os.path.join(TS, *parts), encoding="utf-8") as fh:
        return fh.read()


def load_preflight():
    path = os.path.join(TS, "scripts", "preflight.py")
    spec = importlib.util.spec_from_file_location("preflight", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def text_files():
    for base, dirs, files in os.walk(TS):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".claude")]
        for f in files:
            if f.endswith((".md", ".py", ".json", ".sh", ".gitignore")) or f == ".gitignore":
                yield os.path.join(base, f)


def good_config():
    return {
        "budget": 5000, "cash_buffer_pct": 10, "max_position_pct": 50, "max_order_usd": 2500,
        "min_order_usd": 5, "max_loss_per_trade_usd": 25, "max_daily_loss_usd": 50,
        "max_trades_per_day": 2, "max_orders_per_day": 6, "min_reward_risk": 1.5, "require_stop": True,
        "no_entries_before": "09:45", "no_entries_after": "15:30", "flat_by": "15:55",
        "fractional": False, "broker": "alpaca", "paper": True, "blocked": [], "allow_options": False,
        "allow_margin": False, "allow_short": False, "pdt_guard": False,
        "sec_user_agent": "Test Person test@invalid.test",
    }


class Structure(unittest.TestCase):
    def test_required_files_exist(self):
        for name in CONTEXT:
            self.assertTrue(os.path.isfile(os.path.join(TS, "context", name + ".md")), name)
        for name in MEMORY:
            self.assertTrue(os.path.isfile(os.path.join(TS, "memory", name + ".md")), name)
        for path in ("CLAUDE.md", "README.md", ".gitignore", "research/README.md",
                     "research/strategies", "research/market-regimes", "research/indicators",
                     "research/backtesting", "config/trader.config.template.json",
                     "scripts/preflight.py", "scripts/setup.sh", "trader/.gitkeep"):
            self.assertTrue(os.path.exists(os.path.join(TS, path)), path)

    def test_documents_have_front_matter(self):
        for name in CONTEXT:
            text = read("context", name + ".md")
            self.assertTrue(text.startswith("---\nname: "), name)
            self.assertRegex(text.split("---", 2)[1], r"description: .{10,}", name)

    def test_no_em_dashes_anywhere(self):
        for path in text_files():
            with open(path, encoding="utf-8") as fh:
                self.assertNotIn("\u2014", fh.read(), os.path.relpath(path, ROOT))

    def test_documents_stay_a_readable_size(self):
        for name in CONTEXT:
            self.assertLess(len(read("context", name + ".md")), 24000, name)
        self.assertLess(len(read("CLAUDE.md").splitlines()), 120)  # concise enough to be the main file

    def test_no_secrets_or_personal_data(self):
        for path in text_files():
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotRegex(text, r"(?i)(api[_-]?key|secret)\s*[:=]\s*['\"][A-Za-z0-9]{12,}", path)
            self.assertNotRegex(text, r"[\w.+-]+@(gmail|fuxam|outlook|yahoo)\.", path)


class References(unittest.TestCase):
    TOKEN = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)*[\w.-]+\.(?:md|json|py|sh))(?![\w-])")
    GENERATED = ("trader/", ".claude/", "tests/")

    def resolvable(self, token, here):
        if token.startswith(self.GENERATED):
            return True
        bases = [os.path.dirname(here), TS, os.path.join(TS, "context"), os.path.join(TS, "memory"),
                 os.path.join(TS, "research"), ROOT]
        if any(os.path.exists(os.path.join(b, token)) for b in bases):
            return True
        # a bare skill script or config name such as alerts.py or config.example.json
        base = os.path.basename(token)
        for s in SKILLS:
            if os.path.exists(os.path.join(ROOT, s, base)):
                return True
        # files the tools create at run time, or named only as examples
        return base in {"config.json", "plan.json", "entry.json", "orders.json", "watchlist.json",
                        "prices.json", "portfolio.json", "alerts.json", "universe.txt", "SKILL.md",
                        "broker.json", "risk.json", "timemachine.json", "metrics.json",
                        "claude_desktop_config.json", "settings.json", "news.json", "pelosi.json"}

    def test_every_markdown_reference_resolves(self):
        missing = []
        for path in text_files():
            if not path.endswith(".md"):
                continue
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            text = re.sub(r"https?://\S+", "", text)
            for tok in set(self.TOKEN.findall(text)):
                if not self.resolvable(tok, path):
                    missing.append("%s -> %s" % (os.path.relpath(path, ROOT), tok))
        self.assertEqual(missing, [])

    def test_claude_md_references_every_context_and_memory_document(self):
        text = read("CLAUDE.md")
        for name in CONTEXT:
            if name != "README":
                self.assertIn("context/%s.md" % name, text, name)
        self.assertIn("context/README.md", text)
        for name in ("lessons_learned", "performance", "trading_journal", "decision_history", "strategy_experiments"):
            self.assertIn("memory/%s.md" % name, text, name)
        self.assertIn("memory/README.md", text)

    def test_claude_md_has_an_explicit_loading_protocol(self):
        text = read("CLAUDE.md")
        self.assertIn("Context loading protocol", text)
        self.assertIn("Read tool", text)
        self.assertIn("scripts/preflight.py", text)

    def test_skill_coordination_covers_every_skill(self):
        text = read("context", "SKILL_COORDINATION.md")
        for s in SKILLS:
            self.assertIn("/" + s, text, s)

    def test_validation_pipeline_has_all_fourteen_stages(self):
        text = read("context", "TRADE_VALIDATION.md")
        for stage in ("MARKET ENVIRONMENT", "MARKET SCANNING", "NEWS AND CATALYST ANALYSIS", "SETUP IDENTIFICATION",
                      "ENTRY VALIDATION", "EXIT AND STOP PLANNING", "HISTORICAL SIMULATION", "POSITION SIZING",
                      "RISK VALIDATION", "HUMAN APPROVAL", "ORDER EXECUTION", "TRADE MONITORING",
                      "POST-TRADE ANALYSIS", "KNOWLEDGE UPDATE"):
            self.assertIn(stage, text, stage)

    def test_skill_commands_in_docs_exist_in_the_tools(self):
        # every `scripts` subcommand named for the skills must be a real one: spot check the ones the docs rely on
        expect = {"trader-broker/ticket.py": ["show", "approve", "result", "fill", "flatten", "log"],
                  "trader-entry/entry.py": ["check", "watch", "watchlist"],
                  "trader-scanner/scan.py": ["universe", "daily", "orb"],
                  "trader-alerts/alerts.py": ["clock", "add", "check", "quote", "list", "reset"],
                  "trader-timemachine/timemachine.py": ["run", "chart"],
                  "trader-exit/exit.py": ["plan", "show"]}
        for rel, cmds in expect.items():
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                src = fh.read()
            for c in cmds:
                self.assertRegex(src, r"add_parser\(\s*[\"']%s[\"']" % c, "%s %s" % (rel, c))


class SafetyConsistency(unittest.TestCase):
    def test_rules_file_has_twelve_numbered_rules(self):
        text = read("context", "TRADING_RULES.md")
        body = text.split("## The twelve rules", 1)[1].split("## Risk block authority", 1)[0]
        self.assertEqual(len(re.findall(r"(?m)^\d+\. \*\*", body)), 12)

    def test_human_approval_is_mandatory_everywhere_it_matters(self):
        for rel in ("CLAUDE.md", "context/TRADING_RULES.md", "context/TRADE_VALIDATION.md"):
            low = " ".join(read(*rel.split("/")).lower().split())
            self.assertIn("explicit", low, rel)
            self.assertIn("approval", low, rel)
        profile = " ".join(read("context", "USER_PROFILE.md").split())
        self.assertIn("Manual approval for every order is always required", profile)
        self.assertNotIn("manual_approval: no", profile.lower())

    def test_paper_default_and_hard_defaults_are_stated(self):
        rules = read("context", "TRADING_RULES.md")
        for line in ("| Paper trading | on |", "| Live trading | off |", "| Options | off |",
                     "| Short selling | off |", "| Automatic order execution | off, never from a scheduled or background task |"):
            self.assertIn(line, rules, line)
        self.assertIn("Paper trading is the default", read("CLAUDE.md"))

    def test_risk_block_is_final_in_the_documents(self):
        self.assertIn("BLOCK is final", read("CLAUDE.md"))
        self.assertIn("BLOCK is final", read("context", "TRADING_RULES.md"))
        self.assertIn("not a guaranteed", read("context", "RISK_MANAGEMENT.md"))
        self.assertIn("Planned loss", read("context", "RISK_MANAGEMENT.md"))
        self.assertIn("Actual realized loss", read("context", "RISK_MANAGEMENT.md"))

    def test_no_document_tells_claude_to_set_a_broker_tool_to_always_allow(self):
        for path in text_files():
            if not path.endswith(".md"):
                continue
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    if re.search(r"(?i)always allow", line):
                        self.assertRegex(line, r"(?i)never|not|no ", "%s: %s" % (path, line.strip()))

    def test_shipped_profile_is_unconfigured_with_every_authorization_no(self):
        pf = load_preflight()
        status, flags = pf.profile_flags(os.path.join(TS, "context", "USER_PROFILE.md"))
        self.assertEqual(status, "unconfigured")
        for k in ("LIVE_TRADING_AUTHORIZED", "OPTIONS_AUTHORIZED", "MARGIN_AUTHORIZED",
                  "SHORT_SELLING_AUTHORIZED", "AUTOMATIC_EXECUTION_AUTHORIZED"):
            self.assertEqual(flags.get(k), "no", k)

    def test_strategies_make_no_performance_claims(self):
        text = read("context", "STRATEGIES.md")
        self.assertIn("UNVALIDATED", text)
        self.assertNotRegex(text, r"(?i)win rate of \d|\d+(\.\d+)?\s?% win|returns? of \d|profit factor of \d")
        for name in ("performance", "trading_journal"):
            self.assertIn("EMPTY" if name == "trading_journal" else "NO DATA", read("memory", name + ".md"))

    def test_memory_journal_ships_without_trades(self):
        self.assertIn("(none yet)", read("memory", "trading_journal.md"))
        self.assertNotRegex(read("memory", "performance.md"), r"\|\s*-?\d+(\.\d+)?\s*%?\s*\|\s*[1-9]\d*\s*\|")


class ConfigCompatibility(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(TS, "config", "trader.config.template.json")) as fh:
            self.template = json.load(fh)
        with open(os.path.join(ROOT, "trader-budget", "config.example.json")) as fh:
            self.example = json.load(fh)

    def test_template_has_every_key_the_pack_example_has(self):
        self.assertEqual(sorted(set(self.example) - set(self.template)), [])

    def test_template_adds_no_unknown_keys(self):
        extra = set(self.template) - set(self.example) - {"_README"}
        self.assertEqual(sorted(extra), [])

    def test_template_safe_switches(self):
        t = self.template
        self.assertIs(t["paper"], True)
        self.assertIs(t["require_stop"], True)
        for k in ("allow_options", "allow_margin", "allow_short"):
            self.assertIs(t[k], False, k)

    def test_template_personal_values_are_placeholders(self):
        for k in ("budget", "max_loss_per_trade_usd", "max_daily_loss_usd", "max_trades_per_day"):
            self.assertRegex(str(self.template[k]), r"<<SET", k)

    def test_example_config_keys_match_preflight_required_keys(self):
        pf = load_preflight()
        required = set(pf.POSITIVE_NUMBERS + pf.POSITIVE_INTS + pf.NONNEG_NUMBERS + pf.BOOLS + pf.TIMES + pf.REQUIRED_OTHER)
        self.assertEqual(sorted(required - set(self.example)), [])


class Preflight(unittest.TestCase):
    def setUp(self):
        self.pf = load_preflight()

    def run_check(self, cfg, status="configured", flags=None):
        return self.pf.check(cfg, status, flags or {})

    def test_good_config_passes(self):
        errors, warnings, info = self.run_check(good_config())
        self.assertEqual(errors, [])
        self.assertTrue(any("PAPER" in i for i in info))

    def test_shipped_template_fails(self):
        with open(os.path.join(TS, "config", "trader.config.template.json")) as fh:
            errors, _, _ = self.run_check(json.load(fh), status="unconfigured")
        self.assertTrue(any("placeholder" in e for e in errors))
        self.assertTrue(any("STATUS" in e for e in errors))

    def test_underscore_documentation_keys_are_ignored(self):
        cfg = good_config()
        cfg["_README"] = "replace every <<SET: x>> with a value"
        self.assertEqual(self.run_check(cfg)[0], [])

    def test_null_zero_and_missing_limits_fail(self):
        for k in ("budget", "max_loss_per_trade_usd", "max_daily_loss_usd", "max_trades_per_day", "min_reward_risk"):
            for bad in (None, 0):
                cfg = good_config()
                cfg[k] = bad
                errors, _, _ = self.run_check(cfg)
                self.assertTrue(errors, "%s=%r" % (k, bad))
            cfg = good_config()
            del cfg[k]
            errors, _, _ = self.run_check(cfg)
            self.assertTrue(any(k in e for e in errors), "missing " + k)

    def test_null_time_fails(self):
        for k in ("no_entries_before", "no_entries_after", "flat_by"):
            cfg = good_config()
            cfg[k] = None
            self.assertTrue(self.run_check(cfg)[0], k)

    def test_time_order_is_checked(self):
        cfg = good_config()
        cfg["flat_by"] = "15:00"
        self.assertTrue(any("flat_by" in e for e in self.run_check(cfg)[0]))

    def test_unsafe_switches_need_authorization(self):
        for key, val, flag in (("paper", False, "LIVE_TRADING_AUTHORIZED"), ("allow_options", True, "OPTIONS_AUTHORIZED"),
                               ("allow_margin", True, "MARGIN_AUTHORIZED"), ("allow_short", True, "SHORT_SELLING_AUTHORIZED")):
            cfg = good_config()
            cfg[key] = val
            self.assertTrue(self.run_check(cfg)[0], key)
            self.assertTrue(self.run_check(cfg, flags={flag: "no"})[0], key)
            errors, warnings, _ = self.run_check(cfg, flags={flag: "yes"})
            self.assertEqual(errors, [], key)
            self.assertTrue(warnings, key)

    def test_require_stop_must_stay_true(self):
        cfg = good_config()
        cfg["require_stop"] = False
        self.assertTrue(self.run_check(cfg)[0])

    def test_unconfigured_profile_fails_even_with_a_good_config(self):
        errors, _, _ = self.run_check(good_config(), status="unconfigured")
        self.assertTrue(any("STATUS" in e for e in errors))

    def test_loss_relationships(self):
        cfg = good_config()
        cfg["max_loss_per_trade_usd"] = 100
        self.assertTrue(any("daily" in e for e in self.run_check(cfg)[0]))
        cfg = good_config()
        cfg["budget"] = 10
        cfg["max_daily_loss_usd"] = 50
        self.assertTrue(self.run_check(cfg)[0])

    def test_booleans_must_be_booleans(self):
        cfg = good_config()
        cfg["pdt_guard"] = "false"
        self.assertTrue(self.run_check(cfg)[0])

    def test_cli_exit_codes(self):
        d = tempfile.mkdtemp()
        try:
            cfgp = os.path.join(d, "config.json")
            prof = os.path.join(d, "profile.md")
            with open(prof, "w") as fh:
                fh.write("STATUS: configured\n")
            script = os.path.join(TS, "scripts", "preflight.py")
            r = subprocess.run(["python3", script, "--config", cfgp, "--profile", prof], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("does not exist", r.stdout)
            with open(cfgp, "w") as fh:
                json.dump(good_config(), fh)
            r = subprocess.run(["python3", script, "--config", cfgp, "--profile", prof, "--json"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertTrue(json.loads(r.stdout)["ready"])
            with open(cfgp, "w") as fh:
                fh.write("null")
            r = subprocess.run(["python3", script, "--config", cfgp, "--profile", prof], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout)
        finally:
            shutil.rmtree(d)


@unittest.skipUnless(shutil.which("bash"), "bash is needed for setup.sh")
class Setup(unittest.TestCase):
    def test_setup_links_skills_and_never_overwrites(self):
        d = tempfile.mkdtemp()
        try:
            repo = os.path.join(d, "repo")
            os.makedirs(repo)
            shutil.copytree(TS, os.path.join(repo, "trading-system"), ignore=shutil.ignore_patterns("__pycache__", ".claude"))
            for s in SKILLS:
                os.makedirs(os.path.join(repo, s))
                with open(os.path.join(repo, s, "SKILL.md"), "w") as fh:
                    fh.write("---\nname: %s\n---\n" % s)
            ts = os.path.join(repo, "trading-system")
            script = os.path.join(ts, "scripts", "setup.sh")
            r = subprocess.run(["bash", script], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            for s in SKILLS:
                self.assertTrue(os.path.isfile(os.path.join(ts, ".claude", "skills", s, "SKILL.md")), s)
            cfg = os.path.join(ts, "trader", "config.json")
            self.assertTrue(os.path.isfile(cfg))
            self.assertTrue(os.path.isdir(os.path.join(ts, "trader", "state")))
            with open(cfg) as fh:
                self.assertIn("<<SET", fh.read())
            # the user's own config and data are never overwritten
            with open(cfg, "w") as fh:
                fh.write('{"mine": true}')
            with open(os.path.join(ts, "trader", "orders.json"), "w") as fh:
                fh.write("[]")
            r = subprocess.run(["bash", script], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            with open(cfg) as fh:
                self.assertEqual(fh.read(), '{"mine": true}')
            with open(os.path.join(ts, "trader", "orders.json")) as fh:
                self.assertEqual(fh.read(), "[]")
            self.assertIn("kept   trader/config.json", r.stdout)
        finally:
            shutil.rmtree(d)

    def test_setup_script_never_deletes_or_calls_a_broker(self):
        src = read("scripts", "setup.sh")
        code = "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))
        self.assertNotRegex(code, r"\brm\b|\bunlink\b|curl|wget|ALPACA|place_stock_order")


class KnowledgeLayer(unittest.TestCase):
    DOCS = ("NYSE_DESK_PERSONA", "ORDER_FLOW_AND_ORDER_TYPES", "MARKET_PLAYBOOKS",
            "FUNDAMENTALS_NEWS_MACRO", "ANALYSIS_ANY_DATA", "TRADE_PLAN_WORKFLOW",
            "CAPITAL_AND_GROWTH", "MARKET_AWARENESS")

    def test_docs_exist_with_front_matter_and_are_referenced(self):
        claude = read("CLAUDE.md")
        for name in self.DOCS:
            text = read("context", name + ".md")
            self.assertTrue(text.startswith("---\nname: " + name), name)
            self.assertLess(len(text), 24000, name)
            self.assertIn("context/%s.md" % name, claude, name)
        self.assertTrue(os.path.isfile(os.path.join(TS, "research", "tooling", "TOOL_SHORTLIST.md")))
        self.assertIn("research/tooling/TOOL_SHORTLIST.md", claude)

    def test_playbooks_cover_each_market(self):
        text = read("context", "MARKET_PLAYBOOKS.md")
        for word in ("US equities", "Forex", "Crypto", "Futures", "Options"):
            self.assertIn(word, text)

    def test_ownership_keeps_the_approval_gates(self):
        text = " ".join(read("context", "TRADE_PLAN_WORKFLOW.md").split())
        self.assertIn("without the user's yes", text)
        self.assertIn("never from a scheduled task", text)
        self.assertIn("paper unless the user has enabled live", text)
        self.assertIn("does not invent dollar size", text)

    def test_capital_doc_assumes_no_capital(self):
        text = read("context", "CAPITAL_AND_GROWTH.md")
        self.assertIn("Nothing here supplies", text)
        self.assertIn("not the user's", text)

    def test_awareness_routine_is_only_a_proposal(self):
        text = read("context", "MARKET_AWARENESS.md")
        self.assertIn("nothing is scheduled", text)
        self.assertIn("Until a yes, none exist", text)


if __name__ == "__main__":
    unittest.main()
