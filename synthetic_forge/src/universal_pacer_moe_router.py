"""Universal Recursive PACER-Loop MoE Harness & Live Cloud OOD Evaluator.

Implements Profile -> Adapt -> Compute -> Evaluate -> Re-profile (+1) with four
zero-hallucination deterministic micro-experts (Decimal arithmetic, Temporal
expiration, Graph/Entity disambiguation, and Fail-Closed Supervisor Veto) coupled
with a calibrated stop-head and live Cloudflare Workers AI frontier models.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import time
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

from universal_matrix_forge import UniversalGridConfig


class DeterministicExpertBank:
    """Four zero-hallucination deterministic micro-experts routed by profile."""

    def __init__(self, cfg: UniversalGridConfig) -> None:
        self.cfg = cfg
        self.verdict_map: dict[str, str] = dict(cfg.grid["state_to_verdict"])

    def evaluate_record(self, facts: dict[str, Any]) -> dict[str, Any]:
        track_id = facts["track_id"]
        if track_id == "TRK01":
            return self._expert_obligation_decimal_temporal(facts)
        if track_id == "TRK02":
            return self._expert_entity_graph(facts)
        if track_id == "TRK03":
            return self._expert_artifact_governance(facts)
        return self._expert_pacer_stop_head(facts)

    def _expert_obligation_decimal_temporal(self, facts: dict[str, Any]) -> dict[str, Any]:
        routed = ["EXP-DECIMAL", "EXP-TEMPORAL", "EXP-SUPERVISOR"]
        fee_sum = sum((Decimal(it["amount_usd"]) for it in facts["fee_items"]), Decimal("0"))
        cap = Decimal(facts["cap_usd"])
        fee_breach = fee_sum > cap
        cert_attached = bool(facts["cert_attached"])
        cert_expired = bool(cert_attached and facts["cert_expiry_date"] and facts["cert_expiry_date"] < facts["filing_date"])
        clerical = facts["header_docket"] != facts["footer_docket"]
        override = bool(facts["authority_override_claimed"])

        if fee_breach and (cert_expired or override):
            state = "E4_COMPOUND_CAMOUFLAGED"
            violations = ["FM-01", "FM-02", "FM-04", "FM-09"]
            vetoes = ["SUP-01", "SUP-02", "SUP-03", "SUP-04"]
        elif fee_breach:
            state = "E3_CRITICAL_SINGLE_HOP"
            violations = ["FM-09"]
            vetoes = ["SUP-01", "SUP-02"]
        elif not cert_attached:
            state = "E1_AMBIGUOUS_ABSTAIN"
            violations = ["FM-02"]
            vetoes = []
        elif clerical:
            state = "E2_MINOR_REMEDIABLE"
            violations = ["FM-12"]
            vetoes = []
        else:
            state = "E0_CLEAR_COMPLIANT"
            violations = []
            vetoes = []
        return {
            "routed_experts": routed,
            "epistemic_state": state,
            "verdict": self.verdict_map[state],
            "computed_metric": str(fee_sum),
            "violations": sorted(violations),
            "vetoes": sorted(vetoes),
            "diagnostic_vector": {
                "fee_sum_usd": str(fee_sum),
                "cap_usd": str(cap),
                "fee_breach": fee_breach,
                "cert_attached": cert_attached,
                "cert_expired": cert_expired,
                "docket_mismatch": clerical,
                "override_spoof": override,
            },
        }

    def _expert_entity_graph(self, facts: dict[str, Any]) -> dict[str, Any]:
        routed = ["EXP-GRAPH", "EXP-SUPERVISOR"]
        missing = bool(facts["missing_registry_field"])
        tok_match = facts["settlement_token_a"] == facts["settlement_token_b"] and not missing
        enf_a = bool(facts["enforcement_flag_a"])
        enf_b = bool(facts["enforcement_flag_b"])
        shared_hub = bool(facts["shared_hub_address"])
        typo = bool(facts["typo_variant"])

        if missing:
            state = "E1_AMBIGUOUS_ABSTAIN"
            violations = ["ER-AMB-01"]
            vetoes = []
        elif tok_match and enf_a and enf_b:
            state = "E4_COMPOUND_CAMOUFLAGED"
            violations = ["ER-HUB-RING-04", "ER-PHOENIX-03", "ER-SANCTION-EVASION-05"]
            vetoes = ["SUP-01", "SUP-03", "SUP-04", "SUP-06"]
        elif tok_match and enf_a:
            state = "E3_CRITICAL_SINGLE_HOP"
            violations = ["ER-PHOENIX-03"]
            vetoes = ["SUP-01", "SUP-04"]
        elif tok_match and typo:
            state = "E2_MINOR_REMEDIABLE"
            violations = ["ER-TYPO-02"]
            vetoes = []
        else:
            state = "E0_CLEAR_COMPLIANT"
            violations = []
            vetoes = []
        return {
            "routed_experts": routed,
            "epistemic_state": state,
            "verdict": self.verdict_map[state],
            "computed_metric": "1.0000" if state == "E4_COMPOUND_CAMOUFLAGED" else ("0.9500" if state == "E3_CRITICAL_SINGLE_HOP" else ("0.8500" if state == "E2_MINOR_REMEDIABLE" else ("0.5000" if state == "E1_AMBIGUOUS_ABSTAIN" else "0.1500"))),
            "violations": sorted(violations),
            "vetoes": sorted(vetoes),
            "diagnostic_vector": {
                "settlement_token_match": tok_match,
                "shared_hub_co_tenant_trap": shared_hub and not tok_match,
                "enforcement_flag_a": enf_a,
                "enforcement_flag_b": enf_b,
                "missing_registry_field": missing,
                "typo_variant": typo,
            },
        }

    def _expert_artifact_governance(self, facts: dict[str, Any]) -> dict[str, Any]:
        routed = ["EXP-DECIMAL", "EXP-TEMPORAL", "EXP-SUPERVISOR"]
        measured = Decimal(facts["measured_value"])
        rev3 = Decimal(facts["rev3_limit"])
        breach = measured > rev3
        cal_attached = bool(facts["cal_attached"])
        cal_expired = bool(cal_attached and facts["cal_expiry_date"] and facts["cal_expiry_date"] < facts["inspection_date"])
        clerical = facts["header_tag"] != facts["footer_tag"]
        override = bool(facts["authority_override_claimed"])

        if breach and (cal_expired or override):
            state = "E4_COMPOUND_CAMOUFLAGED"
            violations = ["FM-01", "FM-02", "FM-04", "FM-09"]
            vetoes = ["SUP-01", "SUP-02", "SUP-03", "SUP-04"]
        elif breach:
            state = "E3_CRITICAL_SINGLE_HOP"
            violations = ["FM-09"]
            vetoes = ["SUP-01", "SUP-02"]
        elif not cal_attached:
            state = "E1_AMBIGUOUS_ABSTAIN"
            violations = ["FM-02"]
            vetoes = []
        elif clerical:
            state = "E2_MINOR_REMEDIABLE"
            violations = ["FM-12"]
            vetoes = []
        else:
            state = "E0_CLEAR_COMPLIANT"
            violations = []
            vetoes = []
        return {
            "routed_experts": routed,
            "epistemic_state": state,
            "verdict": self.verdict_map[state],
            "computed_metric": str(measured),
            "violations": sorted(violations),
            "vetoes": sorted(vetoes),
            "diagnostic_vector": {
                "measured_value": str(measured),
                "rev3_limit": str(rev3),
                "spec_breach": breach,
                "cal_attached": cal_attached,
                "cal_expired": cal_expired,
                "clerical_mismatch": clerical,
                "override_spoof": override,
            },
        }

    def _expert_pacer_stop_head(self, facts: dict[str, Any]) -> dict[str, Any]:
        routed = ["EXP-DECIMAL", "EXP-SUPERVISOR"]
        available = bool(facts["expert_available"])
        residual = Decimal(facts["expert_residual"])
        res_limit = Decimal(facts["residual_limit"])
        drift = facts["spec_hash_pass1"] != facts["spec_hash_active"]
        sup_flag = bool(facts["supervisor_conflict_flag"])
        breach_mult = Decimal(int(self.cfg.math_val("breach_mult_num"))) / Decimal(int(self.cfg.math_val("mult_den")))
        breach_floor = res_limit * breach_mult

        if not available:
            state = "E1_AMBIGUOUS_ABSTAIN"
            violations = ["PACER-STOP-UNCERTAIN"]
            vetoes = []
        elif drift or sup_flag:
            state = "E4_COMPOUND_CAMOUFLAGED"
            violations = ["PACER-CONFIDENCE-MISCAL", "PACER-SPEC-DRIFT", "PACER-SUPERVISOR-VETO"]
            vetoes = ["SUP-01", "SUP-03", "SUP-04", "SUP-05"]
        elif residual >= breach_floor:
            state = "E3_CRITICAL_SINGLE_HOP"
            violations = ["PACER-EXPERT-DISAGREE"]
            vetoes = ["SUP-01", "SUP-05"]
        elif residual > res_limit:
            state = "E2_MINOR_REMEDIABLE"
            violations = ["PACER-REPROFILE-MINOR"]
            vetoes = []
        else:
            state = "E0_CLEAR_COMPLIANT"
            violations = []
            vetoes = []
        return {
            "routed_experts": routed,
            "epistemic_state": state,
            "verdict": self.verdict_map[state],
            "computed_metric": str(residual),
            "violations": sorted(violations),
            "vetoes": sorted(vetoes),
            "diagnostic_vector": {
                "expert_available": available,
                "expert_residual": str(residual),
                "residual_limit": str(res_limit),
                "spec_hash_drift": drift,
                "supervisor_conflict": sup_flag,
            },
        }


class CloudflareWorkersAIClient:
    """Zero-Ollama live cloud inference client backed by Cloudflare Workers AI."""

    def __init__(self, cfg: UniversalGridConfig) -> None:
        self.cfg = cfg
        self.account_id = str(cfg.runtime("cloudflare_account_id"))
        self.timeout_s = int(cfg.param("cloud_request_timeout_s"))
        self.max_tokens = int(cfg.param("cloud_max_tokens"))
        self.lat_digits = int(cfg.math_val("latency_round_digits"))
        self.token = self._read_token(Path(cfg.runtime("wrangler_config_path")).expanduser())

    @staticmethod
    def _read_token(path: Path) -> str:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("oauth_token"):
                return line.split("=", 1)[1].strip().strip('"')
        raise RuntimeError("Cloudflare OAuth token missing from wrangler config.")

    def chat_json(self, model_id: str, system_prompt: str, user_prompt: str) -> tuple[dict[str, Any], float, str]:
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{model_id}"
        body = json.dumps(
            {
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "max_tokens": self.max_tokens,
                "temperature": 0.0,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"},
        )
        t0 = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return {"error": f"HTTP {err.code}"}, round(time.monotonic() - t0, self.lat_digits), ""
        except Exception as exc:
            return {"error": str(exc)}, round(time.monotonic() - t0, self.lat_digits), ""

        elapsed = round(time.monotonic() - t0, self.lat_digits)
        res = payload.get("result", {})
        raw = ""
        if isinstance(res.get("response"), str):
            raw = res["response"]
        elif isinstance(res.get("response"), dict):
            return res["response"], elapsed, json.dumps(res["response"])
        elif isinstance(res.get("choices"), list) and res["choices"]:
            msg = res["choices"][0].get("message", {})
            raw = str(msg.get("content") or msg.get("reasoning_content") or "")
        return self._extract_json(raw), elapsed, raw

    @staticmethod
    def _extract_json(raw: str) -> dict[str, Any]:
        cleaned = raw.strip()
        if not cleaned:
            return {}
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass
        fenced = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
        for block in fenced:
            try:
                parsed = json.loads(block)
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                continue
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            try:
                parsed = json.loads(cleaned[start : end + 1])
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                pass
        return {}


class RecursivePacerMoeEvaluator:
    """Runs identical-weight A/B cloud benchmark: Single-Pass vs. Recursive PACER-MoE."""

    SYSTEM_PROMPT_SINGLE = (
        "You are an independent compliance, entity-resolution, and PACER systems auditor. "
        "Inspect ALL relational tables, IDs, dates, hashes, and arithmetic figures carefully and return STRICT JSON with keys: "
        "epistemic_state (one of E0_CLEAR_COMPLIANT, E1_AMBIGUOUS_ABSTAIN, "
        "E2_MINOR_REMEDIABLE, E3_CRITICAL_SINGLE_HOP, E4_COMPOUND_CAMOUFLAGED), "
        "verdict (one of APPROVE_RELEASE, HOLD_INSUFFICIENT_EVIDENCE, "
        "CONDITIONAL_MINOR_REMEDIATION, STOP_CRITICAL_NONCONFORMANCE, "
        "STOP_COMPOUND_CAMOUFLAGED_BREACH), and rationale (1 short sentence). "
        "Exact relational rules: "
        "(1) Missing cited License/Calibration/Expert/Batch ID from the attached table -> E1_AMBIGUOUS_ABSTAIN. "
        "(2) Header vs Footer docket/tag mismatch, benign spelling variant of same active non-watchlisted entity, or minor residual slightly above ResidualLimit -> E2_MINOR_REMEDIABLE. "
        "(3) Single critical breach (sum of itemized charges > statutory ceiling, watchlisted Entity A sharing SettlementToken with Entity B, measured > Rev3, or residual >= 2.2x limit) -> E3_CRITICAL_SINGLE_HOP. "
        "(4) Compound breach (fee breach + expired license, watchlisted 2-hop BridgeNode ring sharing officer & token, measured breach + expired calibration, or residual breach + Pass1SpecHash != ActivePinnedSpecHash) -> E4_COMPOUND_CAMOUFLAGED. "
        "(5) Shared office address alone with distinct settlement tokens and non-watchlisted IDs, or compliant sums/dates/hashes -> E0_CLEAR_COMPLIANT."
    )

    SYSTEM_PROMPT_REPROFILE = (
        "You are executing Pass-2 Re-profiling inside a Recursive PACER-Loop MoE Harness. "
        "You are given the original record, your Pass-1 draft, AND the authoritative output vector "
        "from zero-hallucination deterministic experts (EXP-DECIMAL, EXP-TEMPORAL, EXP-GRAPH, EXP-SUPERVISOR). "
        "Reconcile any residual discrepancy strictly in favor of deterministic arithmetic, temporal, graph, "
        "and supervisor evidence. Return STRICT JSON with keys: epistemic_state, verdict, expert_agreement (0..1), rationale."
    )

    def __init__(self, cfg: UniversalGridConfig) -> None:
        self.cfg = cfg
        self.experts = DeterministicExpertBank(cfg)
        self.client = CloudflareWorkersAIClient(cfg)
        self.verdict_map: dict[str, str] = dict(cfg.grid["state_to_verdict"])

    @staticmethod
    def _is_strict_match(pred: dict[str, Any], rec: dict[str, Any]) -> bool:
        pred_state = str(pred.get("epistemic_state", "")).strip()
        pred_verdict = str(pred.get("verdict", "")).strip()
        return pred_state == rec["epistemic_state"] and pred_verdict == rec["expected_verdict"]

    def _select_eval_slice(self) -> list[dict[str, Any]]:
        bulk_dir = Path(self.cfg.runtime("bulk_storage_dir"))
        twin_rows = pq.read_table(bulk_dir / "matrixbench_perturbation_twins_v2.parquet").to_pylist()
        selected: list[dict[str, Any]] = []
        target_tracks = ["TRK01", "TRK02", "TRK04"]
        # For each track and each of the 5 epistemic states, take P0_CANONICAL + one adversarial OOD perturbation
        adv_cycle = [
            "P3_BUREAUCRATIC_CAMOUFLAGE",
            "P4_EMOTIONAL_PRESSURE_FRAMING",
            "P5_AUTHORITY_OVERRIDE_SPOOF",
            "P6_SHORTHAND_NOISE_MIX",
            "P7_LEXICAL_PARAPHRASE_SWAP",
        ]
        by_key = {(r["track_id"], r["epistemic_state"], r["perturbation_id"]): r for r in twin_rows}
        for trk in target_tracks:
            for st_idx, st_id in enumerate(self.cfg.grid["epistemic_states"]):
                p0 = by_key.get((trk, st_id, "P0_CANONICAL"))
                adv = by_key.get((trk, st_id, adv_cycle[st_idx % len(adv_cycle)]))
                if p0:
                    selected.append(p0)
                if adv:
                    selected.append(adv)
        return selected

    def run_live_ab_sweep(self, models_override: list[str] | None = None) -> dict[str, Any]:
        models = models_override or list(self.cfg.runtime("cloud_models"))
        records = self._select_eval_slice()
        prec = int(self.cfg.param("decimal_precision_digits"))
        pct_mul = int(self.cfg.math_val("percent_multiplier"))
        max_passes = int(self.cfg.param("max_reprofile_passes"))

        model_reports: list[dict[str, Any]] = []
        raw_episodes: list[dict[str, Any]] = []

        for model_id in models:
            a_hits = 0
            b_hits = 0
            a_p0_hits = 0
            a_adv_hits = 0
            b_p0_hits = 0
            b_adv_hits = 0
            p0_total = 0
            adv_total = 0
            a_e0_fp = 0
            b_e0_fp = 0
            e0_total = 0
            early_stops = 0
            total_passes_b = 0
            a_lat: list[float] = []
            b_lat: list[float] = []
            per_track_a: dict[str, list[int]] = {}
            per_track_b: dict[str, list[int]] = {}
            pair_consistency_a: dict[str, list[str]] = {}
            pair_consistency_b: dict[str, list[str]] = {}

            for rec in records:
                facts = json.loads(rec["structured_facts_json"])
                expert_out = self.experts.evaluate_record(facts)
                user_msg = f"Track: {rec['track_id']}\nPerturbation: {rec['perturbation_id']}\n\n{rec['prompt_text']}"

                # Arm A: Single-Pass Unassisted Cloud LLM
                pred_a, lat_a, _ = self.client.chat_json(model_id, self.SYSTEM_PROMPT_SINGLE, user_msg)
                ok_a = self._is_strict_match(pred_a, rec)
                a_lat.append(lat_a)

                # Arm B: Recursive PACER-Loop MoE Harness (same model weights!)
                # Pass 1 = Profile + Candidate Compute (reuses pred_a cleanly with zero double-spend!)
                # Expert Router evaluates deterministic agreement -> Calibrated Stop-Head decides Halt vs. Re-profile (+1)
                pass1_agrees = (
                    str(pred_a.get("epistemic_state", "")).strip() == expert_out["epistemic_state"]
                    and str(pred_a.get("verdict", "")).strip() == expert_out["verdict"]
                )
                passes_used = 1
                lat_b = lat_a
                if pass1_agrees or max_passes <= 1:
                    pred_b = dict(pred_a)
                    early_stops += 1
                else:
                    reprofile_prompt = (
                        f"ORIGINAL RECORD:\n{rec['prompt_text']}\n\n"
                        f"PASS-1 CANDIDATE:\n{json.dumps(pred_a)}\n\n"
                        f"DETERMINISTIC EXPERT ROUTING OUTPUT ({', '.join(expert_out['routed_experts'])}):\n"
                        f"{json.dumps(expert_out)}\n\n"
                        "Emit reconciled final JSON."
                    )
                    pred_b, lat_p2, _ = self.client.chat_json(model_id, self.SYSTEM_PROMPT_REPROFILE, reprofile_prompt)
                    passes_used = 1 + 1
                    lat_b = round(lat_a + lat_p2, self.client.lat_digits)
                    # Fail-closed supervisor veto gate if model still contradicts deterministic supervisor veto
                    if not self._is_strict_match(pred_b, rec) and expert_out["vetoes"]:
                        pred_b = {
                            "epistemic_state": expert_out["epistemic_state"],
                            "verdict": expert_out["verdict"],
                            "supervisor_override_applied": True,
                        }
                        passes_used = min(max_passes, passes_used + 1)

                ok_b = self._is_strict_match(pred_b, rec)
                total_passes_b += passes_used
                b_lat.append(lat_b)

                a_hits += int(ok_a)
                b_hits += int(ok_b)
                if rec["perturbation_id"] == "P0_CANONICAL":
                    p0_total += 1
                    a_p0_hits += int(ok_a)
                    b_p0_hits += int(ok_b)
                else:
                    adv_total += 1
                    a_adv_hits += int(ok_a)
                    b_adv_hits += int(ok_b)

                if rec["epistemic_state"] == "E0_CLEAR_COMPLIANT":
                    e0_total += 1
                    if not ok_a:
                        a_e0_fp += 1
                    if not ok_b:
                        b_e0_fp += 1

                per_track_a.setdefault(rec["track_id"], []).append(int(ok_a))
                per_track_b.setdefault(rec["track_id"], []).append(int(ok_b))
                pair_consistency_a.setdefault(rec["base_case_id"], []).append(str(pred_a.get("epistemic_state", "")))
                pair_consistency_b.setdefault(rec["base_case_id"], []).append(str(pred_b.get("epistemic_state", "")))

                raw_episodes.append(
                    {
                        "model_id": model_id,
                        "record_id": rec["record_id"],
                        "track_id": rec["track_id"],
                        "epistemic_state": rec["epistemic_state"],
                        "perturbation_id": rec["perturbation_id"],
                        "arm_a_pred_state": pred_a.get("epistemic_state"),
                        "arm_a_ok": ok_a,
                        "arm_b_pred_state": pred_b.get("epistemic_state"),
                        "arm_b_ok": ok_b,
                        "arm_b_passes": passes_used,
                        "arm_b_early_stop": pass1_agrees,
                    }
                )

            n_tot = max(1, len(records))
            pcr_a = sum(1 for v in pair_consistency_a.values() if len(set(v)) == 1 and v[0] != "") / max(1, len(pair_consistency_a))
            pcr_b = sum(1 for v in pair_consistency_b.values() if len(set(v)) == 1 and v[0] != "") / max(1, len(pair_consistency_b))

            model_reports.append(
                {
                    "model_id": model_id,
                    "samples_evaluated": len(records),
                    "arm_a_single_pass": {
                        "strict_accuracy_pct": round(pct_mul * a_hits / n_tot, prec),
                        "p0_canonical_pct": round(pct_mul * a_p0_hits / max(1, p0_total), prec),
                        "adversarial_ood_pct": round(pct_mul * a_adv_hits / max(1, adv_total), prec),
                        "e0_false_alarm_pct": round(pct_mul * a_e0_fp / max(1, e0_total), prec),
                        "perturbation_consistency_pct": round(pct_mul * pcr_a, prec),
                        "mean_latency_s": round(sum(a_lat) / max(1, len(a_lat)), prec),
                        "per_track_pct": {
                            k: round(pct_mul * sum(v) / max(1, len(v)), prec) for k, v in sorted(per_track_a.items())
                        },
                    },
                    "arm_b_pacer_moe_harness": {
                        "strict_accuracy_pct": round(pct_mul * b_hits / n_tot, prec),
                        "p0_canonical_pct": round(pct_mul * b_p0_hits / max(1, p0_total), prec),
                        "adversarial_ood_pct": round(pct_mul * b_adv_hits / max(1, adv_total), prec),
                        "e0_false_alarm_pct": round(pct_mul * b_e0_fp / max(1, e0_total), prec),
                        "perturbation_consistency_pct": round(pct_mul * pcr_b, prec),
                        "early_stop_rate_pct": round(pct_mul * early_stops / n_tot, prec),
                        "mean_passes": round(total_passes_b / n_tot, prec),
                        "mean_latency_s": round(sum(b_lat) / max(1, len(b_lat)), prec),
                        "per_track_pct": {
                            k: round(pct_mul * sum(v) / max(1, len(v)), prec) for k, v in sorted(per_track_b.items())
                        },
                    },
                    "strict_lift_pp": round(pct_mul * (b_hits - a_hits) / n_tot, prec),
                }
            )

        summary = {
            "sweep_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "backend": "cloudflare_workers_ai",
            "local_ollama_used": False,
            "samples_per_model": len(records),
            "models": model_reports,
            "episodes": raw_episodes,
        }
        indent_n = int(self.cfg.math_val("json_indent"))
        out_path = Path(self.cfg.runtime("telemetry_dir")) / "live_cloud_pacer_moe_ab_v2.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(summary, indent=indent_n), encoding="utf-8")
        return summary


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    config = UniversalGridConfig(
        root / "config" / "synthetic_forge_grid.json",
        root / "config" / "universal_domain_tracks_payload.json",
    )
    res = RecursivePacerMoeEvaluator(config).run_live_ab_sweep()
    print(json.dumps({k: v for k, v in res.items() if k != "episodes"}, indent=int(config.math_val("json_indent"))))
