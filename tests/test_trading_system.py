"""Tests for trading-system/: the central context layer above the 11 skills.

Offline, standard library only. They check structure, Markdown references,
the safe defaults, config compatibility with trader-budget, the preflight
script's refusals, and that setup.sh never overwrites existing data.
"""

import importlib.util
import json
import os
import sys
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


def load_script(name, modname):
    path = os.path.join(TS, "scripts", name)
    spec = importlib.util.spec_from_file_location(modname, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[modname] = mod
    spec.loader.exec_module(mod)
    return mod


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
            "CAPITAL_AND_GROWTH", "MARKET_AWARENESS", "METHODS_CATALOG",
            "CONFLUENCE_SCORING", "INDICATOR_TOOLKIT", "MULTI_TIMEFRAME", "FOREX_STARTER_PLAN", "DATA_FRESHNESS", "OPERATING_PARAMETERS")

    def test_docs_exist_with_front_matter_and_are_referenced(self):
        claude = read("CLAUDE.md")
        for name in self.DOCS:
            text = read("context", name + ".md")
            self.assertTrue(text.startswith("---\nname: " + name), name)
            self.assertLess(len(text), 24000, name)
            self.assertIn("context/%s.md" % name, claude, name)
        self.assertTrue(os.path.isfile(os.path.join(TS, "research", "tooling", "TOOL_SHORTLIST.md")))
        self.assertIn("research/tooling/TOOL_SHORTLIST.md", claude)
        self.assertIn("research/KNOWLEDGE_SOURCES.md", claude)
        self.assertTrue(os.path.isfile(os.path.join(TS, "research", "KNOWLEDGE_SOURCES.md")))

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

    def test_plan_requires_timeframe_alignment(self):
        wf = " ".join(read("context", "TRADE_PLAN_WORKFLOW.md").split())
        self.assertIn("alignment gate", wf)
        mtf = " ".join(read("context", "MULTI_TIMEFRAME.md").split())
        for word in ("MEASURED", "PROXY", "NOT AVAILABLE", "WAIT or NO TRADE", "not a forecast"):
            self.assertIn(word, mtf)

    def test_forex_plan_is_a_proposal_on_demo_with_manual_approval(self):
        text = " ".join(read("context", "FOREX_STARTER_PLAN.md").split())
        for phrase in ("PROPOSAL for the user to confirm", "Demo account only", "Manual approval of every order",
                       "EUR/USD only", "Never raise the risk to fit"):
            self.assertIn(phrase, text)
        profile = " ".join(read("context", "USER_PROFILE.md").split())
        self.assertIn("(partly confirmed)", profile)
        self.assertIn("reconfirm in writing before any live step", profile)
        self.assertIn("STATUS stays unconfigured", profile)
        self.assertIn("STATUS: unconfigured", read("context", "USER_PROFILE.md"))

    def test_freshness_rule_is_in_the_workflow_and_claude_md(self):
        wf = " ".join(read("context", "TRADE_PLAN_WORKFLOW.md").split())
        self.assertIn("DATA_FRESHNESS.md", wf)
        df = " ".join(read("context", "DATA_FRESHNESS.md").split())
        for phrase in ("No quote, no plan", "never a plan", "WAIT or NO TRADE"):
            self.assertIn(phrase, df)
        self.assertTrue(os.path.isfile(os.path.join(TS, "research", "tooling", "LIVE_FEEDS.md")))
        self.assertIn("Header only", read("memory", "README.md"))

    def test_tradingview_research_keeps_terms_and_gates(self):
        tv = " ".join(read("research", "tooling", "TRADINGVIEW.md").split())
        for phrase in ("not legal advice", "No webhook, no automation", "Keep raw TradingView data out of files",
                       "DELAYED", "alert-to-order bot"):
            self.assertIn(phrase, tv)
        self.assertIn("TRADINGVIEW.md", read("CLAUDE.md"))
        self.assertIn("TRADINGVIEW.md", read("context", "DATA_FRESHNESS.md"))

    def test_operating_parameters_keep_live_and_loosening_with_the_user(self):
        op = " ".join(read("context", "OPERATING_PARAMETERS.md").split())
        for phrase in ("NOT active", "Moving from demo to live money", "Loosening any limit",
                       "No scheduled task exists", "Daily profit target", "Window A", "Window B"):
            self.assertIn(phrase, op)
        self.assertIn("OPERATING_PARAMETERS.md", read("CLAUDE.md"))

    def test_broker_selection_keeps_truthful_residence_and_leverage_independence(self):
        b = " ".join(read("research", "brokers", "BROKER_SELECTION.md").split())
        for phrase in ("real country of residence", "Risk limits do not depend on the leverage",
                       "UNVERIFIED", "Case A: Germany resident", "Case B: Nigeria resident",
                       "Claude does not open accounts", "Citizenship is not residence"):
            self.assertIn(phrase, b)
        self.assertIn("BROKER_SELECTION.md", read("CLAUDE.md"))

    def test_broker_connectability_keeps_confirmation_and_unverified(self):
        b = " ".join(read("research", "brokers", "BROKER_CONNECTABILITY.md").split())
        for phrase in ("UNVERIFIED", "Manual confirmation stays on", "never set to always allow",
                       "Germany resident", "does not go live"):
            self.assertIn(phrase, b)

    def test_capital_doc_assumes_no_capital(self):
        text = read("context", "CAPITAL_AND_GROWTH.md")
        self.assertIn("Nothing here supplies", text)
        self.assertIn("not the user's", text)

    def test_awareness_routine_is_only_a_proposal(self):
        text = read("context", "MARKET_AWARENESS.md")
        self.assertIn("nothing is scheduled", text)
        self.assertIn("Until a yes, none exist", text)


class IndicatorsAndScorecard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ind = load_script("indicators.py", "ts_indicators")
        cls.sc = load_script("scorecard.py", "ts_scorecard")

    def close(self, a, b, tol=1e-9):
        self.assertIsNotNone(a)
        self.assertAlmostEqual(a, b, delta=tol)

    def test_ema_and_sma_on_a_line(self):
        xs = [float(i) for i in range(1, 11)]
        self.assertEqual(self.ind.sma(xs, 3)[2], 2.0)
        e = self.ind.ema(xs, 3)
        self.assertIsNone(e[1])
        self.close(e[2], 2.0)
        self.close(e[3], 3.0)   # alpha 0.5: 0.5*4 + 0.5*2
        self.close(e[-1], 9.0)  # a line lags by (n-1)/2 = 1

    def test_rsi_extremes_and_flat(self):
        up = [float(i) for i in range(30)]
        self.close(self.ind.rsi(up)[-1], 100.0)
        down = [30.0 - i for i in range(30)]
        self.close(self.ind.rsi(down)[-1], 0.0)
        self.close(self.ind.rsi([5.0] * 30)[-1], 50.0)
        self.assertIsNone(self.ind.rsi([1.0] * 5)[-1])

    def test_macd_of_a_constant_is_zero(self):
        line, sig, hist = self.ind.macd([10.0] * 60)
        self.close(line[-1], 0.0)
        self.close(sig[-1], 0.0)
        self.close(hist[-1], 0.0)

    def test_atr_of_constant_range(self):
        h, l, c = [11.0] * 30, [9.0] * 30, [10.0] * 30
        self.close(self.ind.atr(h, l, c)[-1], 2.0)

    def test_vwap_by_hand_and_reset(self):
        h, l, c, v = [10, 12], [8, 10], [9, 11], [100, 300]
        out = self.ind.vwap(h, l, c, v)
        self.close(out[0], 9.0)
        self.close(out[1], (9.0 * 100 + 11.0 * 300) / 400)
        reset = self.ind.vwap(h, l, c, v, ["d1", "d2"])
        self.close(reset[1], 11.0)

    def test_bollinger_of_constant_collapses(self):
        mid, up, lo = self.ind.bollinger([4.0] * 25)
        self.close(mid[-1], 4.0)
        self.close(up[-1], 4.0)
        self.close(lo[-1], 4.0)

    def test_fibonacci_levels(self):
        f = self.ind.fibonacci(100.0, 200.0, "up")
        self.close(f["retracements"][0.618], 138.2)
        self.close(f["retracements"][0.5], 150.0)
        self.close(f["extensions"][1.618], 261.8)
        d = self.ind.fibonacci(100.0, 200.0, "down")
        self.close(d["retracements"][0.618], 161.8)
        self.close(d["extensions"][1.272], 72.8)
        with self.assertRaises(ValueError):
            self.ind.fibonacci(200.0, 100.0, "up")

    def test_pivots_and_ichimoku(self):
        p = self.ind.pivots(110.0, 90.0, 100.0)
        self.close(p["P"], 100.0)
        self.close(p["R1"], 110.0)
        self.close(p["S1"], 90.0)
        h = [float(10 + i) for i in range(60)]
        l = [float(i) for i in range(60)]
        ich = self.ind.ichimoku(h, l, h)
        self.close(ich["tenkan"], (max(h[-9:]) + min(l[-9:])) / 2)
        self.assertIsNotNone(ich["senkou_b"])

    def test_volume_profile_point_of_control(self):
        h = [10.5, 10.5, 20.5]
        l = [9.5, 9.5, 19.5]
        c = [10.0, 10.0, 20.0]
        vp = self.ind.volume_profile(h, l, c, [100, 100, 10], bins=10)
        self.assertLess(vp["poc"], 12)
        self.assertLessEqual(vp["value_area_low"], vp["poc"])

    def test_pressure_resample_and_range(self):
        # a bar closing on its high with volume is buying pressure by proxy
        p = self.ind.pressure([10.0], [11.0], [9.0], [11.0], [100.0])
        self.close(p["clv_delta"], 100.0)
        self.close(p["tick_delta"], 100.0)
        q = self.ind.pressure([10.0], [11.0], [9.0], [9.0], [100.0])
        self.close(q["clv_delta"], -100.0)
        self.assertIn("proxy", p["kind"])
        bars = {"time": list("abcdefg"), "open": [1, 2, 3, 4, 5, 6, 7], "high": [2, 3, 4, 5, 6, 7, 8],
                "low": [0, 1, 2, 3, 4, 5, 6], "close": [1, 2, 3, 4, 5, 6, 7], "volume": [1] * 7}
        r = self.ind.resample(bars, 3)
        self.assertEqual(len(r["close"]), 2)  # the trailing partial group is dropped
        self.assertEqual((r["open"][0], r["high"][0], r["low"][0], r["close"][0], r["volume"][0]), (1, 4, 0, 3, 3))
        self.assertEqual((r["open"][1], r["close"][1]), (4, 6))
        self.assertIsNone(self.ind.expected_range([1.0, 1.0], 4))
        e = self.ind.expected_range([100.0, 101.0, 100.0, 101.0, 100.0], 4)
        self.assertLess(e["low"], 100.0)
        self.assertGreater(e["high"], 100.0)
        self.close(e["high"] - 100.0, 100.0 - e["low"])

    def test_fxsize_lots_refusals_and_margin(self):
        fx = load_script("fxsize.py", "ts_fxsize")
        ok = fx.size("EURUSD", "long", 500, 1.1000, 1.0975, 1 / 1.1, 1, risk_pct=0.5,
                     target=1.1050, spread_pips=0.8)
        self.assertEqual(ok["verdict"], "OK")
        self.assertEqual(ok["lots"], 0.01)
        self.close(ok["stop_pips"], 25.0, 1e-6)
        self.assertLessEqual(ok["real_risk"], ok["allowed_risk"])
        self.assertEqual(ok["reward_to_risk"], 2.0)
        self.assertLess(ok["reward_to_risk_after_spread"], 2.0)
        self.close(ok["margin_required"], 1000 / 30.0, 0.01)
        # 30 pips at 0.5% of 500: the minimum lot risks more than allowed
        no = fx.size("EURUSD", "long", 500, 1.1000, 1.0970, 1 / 1.1, 1, risk_pct=0.5)
        self.assertEqual(no["verdict"], "REFUSE")
        self.assertEqual(no["lots"], 0.0)
        # a bigger account sizes in steps, rounded down
        big = fx.size("EURUSD", "short", 10000, 1.1000, 1.1025, 1 / 1.1, 1, risk_pct=0.5)
        self.assertEqual(big["lots"], 0.22)
        self.assertLessEqual(big["real_risk"], big["allowed_risk"])
        # JPY pairs use a 0.01 pip
        jp = fx.size("USDJPY", "long", 10000, 150.00, 149.50, 1 / 150.0, 1 / 1.1 * 1.0, risk_pct=0.5)
        self.close(jp["stop_pips"], 50.0, 1e-6)
        for bad in (dict(entry=1.1, stop=1.2), dict(entry=1.1, stop=0), dict(entry=float("nan"), stop=1.0)):
            with self.assertRaises(ValueError):
                fx.size("EURUSD", "long", 500, bad["entry"], bad["stop"], 0.9, 1, risk_pct=0.5)
        with self.assertRaises(ValueError):
            fx.size("EURUSD", "long", 500, 1.1, 1.09, 0.9, 1)  # no risk given
        self.assertEqual(fx.main(["--pair", "EURUSD", "--direction", "long", "--balance", "500",
                                  "--risk-pct", "0.5", "--entry", "1.1", "--stop", "1.0970",
                                  "--quote-to-account", "0.909", "--base-to-account", "1"]), 1)

    def test_datacheck_refuses_stale_closed_wide_delayed_and_disagreeing(self):
        dc = load_script("datacheck.py", "ts_datacheck")
        T = dc.parse_time
        now = T("2026-12-23T09:31:12Z")  # a Wednesday
        base = dict(market="forex", now=now, quote_time=T("2026-12-23T09:31:07Z"), source="mt5-demo",
                    pair="EURUSD", bid=1.10012, ask=1.10022, typical_spread_pips=0.8)

        def run(**kw):
            args = dict(base)
            args.update(kw)
            return dc.check(**args)[0]
        self.assertEqual(run(), [])
        self.assertEqual(run(other_source="oanda", other_mid=1.10019), [])
        self.assertTrue(any("old" in r for r in run(quote_time=T("2026-12-23T09:30:00Z"))))
        self.assertTrue(any("future" in r for r in run(quote_time=T("2026-12-23T09:40:00Z"))))
        self.assertTrue(any("delayed" in r for r in run(delayed=True)))
        self.assertTrue(any("spread" in r for r in run(ask=1.10062)))
        self.assertTrue(any("disagree" in r for r in run(other_mid=1.1050)))
        self.assertTrue(any("typical spread" in r for r in run(typical_spread_pips=None)))
        self.assertTrue(any("closed" in r for r in run(now=T("2026-12-27T09:31:12Z"),
                                                       quote_time=T("2026-12-27T09:31:07Z"))))
        self.assertTrue(any("closed" in r for r in run(now=T("2026-12-25T22:30:12Z"),
                                                       quote_time=T("2026-12-25T22:30:07Z"))))  # Friday 17:30 ET
        self.assertFalse(dc.forex_open(T("2026-12-27T21:59:00Z")))  # Sunday 16:59 ET
        self.assertTrue(dc.forex_open(T("2026-12-27T22:01:00Z")))   # Sunday 17:01 ET
        with self.assertRaises(ValueError):
            dc.parse_time("2026-12-23T09:31:07")  # no timezone
        self.assertEqual(dc.main(["--market", "forex", "--pair", "EURUSD", "--source", "x",
                                  "--quote-time", "2026-12-23T09:31:07Z", "--now", "2026-12-23T09:31:12Z",
                                  "--bid", "1.1001", "--ask", "1.1002", "--typical-spread-pips", "0.8"]), 0)

    def test_daystate_limits(self):
        ds = load_script("daystate.py", "ts_daystate")
        T = ds.parse_time
        now = T("2026-12-23T13:00:00Z")  # Wednesday 14:00 Berlin

        def row(opened, closed, r, pnl):
            return {"opened": T(opened), "closed": T(closed) if closed else None, "r": r, "pnl": pnl}
        win = row("2026-12-23T08:30:00Z", "2026-12-23T09:30:00Z", 2.0, 5.0)
        loss = row("2026-12-23T09:40:00Z", "2026-12-23T10:30:00Z", -1.0, -2.5)
        old = row("2026-12-21T08:30:00Z", "2026-12-21T09:30:00Z", -1.0, -2.5)
        stops, info = ds.state([], now, 500)
        self.assertEqual(stops, [])
        stops, info = ds.state([old, win], now, 500)
        self.assertEqual(stops, [])  # one trade today, +2R
        self.assertEqual(info["trades_today"], 1)
        stops, _ = ds.state([win, loss], now, 500)
        self.assertTrue(any("trade cap" in s for s in stops))
        big = row("2026-12-23T08:30:00Z", "2026-12-23T09:30:00Z", 3.0, 7.5)
        stops, _ = ds.state([big], now, 500)
        self.assertTrue(any("profit target" in s for s in stops))
        l1 = row("2026-12-23T08:30:00Z", "2026-12-23T08:50:00Z", -1.0, -2.5)
        l2 = row("2026-12-23T09:00:00Z", "2026-12-23T09:20:00Z", -1.0, -2.5)
        stops, _ = ds.state([l1, l2], now, 500)
        self.assertTrue(any("in a row" in s for s in stops))
        # open risk plus a new trade must fit inside the daily loss limit
        l3 = row("2026-12-23T08:30:00Z", "2026-12-23T08:50:00Z", -1.0, -2.5)
        open1 = row("2026-12-23T09:00:00Z", None, None, None)
        stops, info = ds.state([l3, open1], now, 500, new_risk_r=1.5)
        self.assertTrue(any("worst case" in s for s in stops))
        # drawdown from peak
        dd = row("2026-12-21T08:30:00Z", "2026-12-21T09:30:00Z", -1.0, -60.0)
        stops, _ = ds.state([dd], now, 500)
        self.assertTrue(any("drawdown" in s for s in stops))
        # Berlin midnight: 23:30 UTC on the 22nd is already the 23rd in Berlin
        late = row("2026-12-22T22:30:00Z", "2026-12-22T23:30:00Z", 3.0, 7.5)
        stops, _ = ds.state([late], now, 500)
        self.assertTrue(any("profit target" in s for s in stops))
        # shipped log is header only and valid
        self.assertEqual(ds.load(ds.DEFAULT_LOG), [])
        self.assertEqual(ds.main(["--now", "2026-12-23T13:00:00Z"]), 0)
        self.assertEqual(ds.main(["--balance", "0"]), 2)

    def test_cli_rejects_bad_input(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as fh:
            fh.write("time,open,high,low,close,volume\n2026-12-22T09:30,1,0,2,1,5\n")
        try:
            self.assertEqual(self.ind.main([fh.name]), 2)
        finally:
            os.unlink(fh.name)

    def test_wilson_and_status_labels(self):
        lo, hi = self.sc.wilson(5, 10)
        self.assertLess(lo, 0.5)
        self.assertGreater(hi, 0.5)
        rows = [{"mode": "paper", "method": "vwap", "vote": "aligned", "outcome": "win", "r": 1.0}] * 3
        s = self.sc.summarize(rows)
        self.assertEqual(s[0]["status"], "too few to conclude")
        self.close(s[0]["hit_rate"], 1.0)

    def test_shipped_scorecard_is_empty_and_valid(self):
        self.assertEqual(self.sc.load(self.sc.DEFAULT), [])
        self.assertEqual(self.sc.main([]), 0)


if __name__ == "__main__":
    unittest.main()
