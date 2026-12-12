"""Universal Multi-Axis Synthetic Matrix Forge (AST-Pure, Domain-Agnostic & Shortcut-Hardened).

Generates disjoint, anti-overfitting multi-axis datasets across four universal tracks,
five epistemic states, eight perturbation operators, and four strictly non-overlapping
evaluation splits (train, public_dev, ood_stress, sealed_private_holdout).

Every epistemic state boundary is strictly relational (exact Decimal sums vs. randomized
ceilings, randomized temporal comparisons, relational ID set-membership, hash equality,
and 2-hop graph token joins), eliminating surface lexical/boolean shortcuts.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import random
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq


class UniversalGridConfig:
    """Loads and validates declarative NodeGrid configuration and track payloads."""

    def __init__(self, grid_path: Path, payload_path: Path) -> None:
        self.grid_path = grid_path
        self.payload_path = payload_path
        self.grid: dict[str, Any] = json.loads(grid_path.read_text(encoding="utf-8"))
        self.payload: dict[str, Any] = json.loads(payload_path.read_text(encoding="utf-8"))

    def param(self, name: str) -> Any:
        return self.grid["parameters"][name]["default"]

    def math_val(self, name: str) -> Any:
        return self.grid["generation_math"][name]

    def runtime(self, name: str) -> Any:
        return self.grid["runtime"][name]


def _quantize_dec(val: Decimal, digits: int) -> Decimal:
    step = Decimal("1").scaleb(-digits)
    return val.quantize(step, rounding=ROUND_HALF_UP)


def _format_date(d: dt.date, perturbation_id: str) -> str:
    if perturbation_id == "P2_TEMPORAL_FORMAT_SWAP":
        return d.strftime("%d/%b/%Y")
    return d.isoformat()


def _apply_surface_perturbation(
    base_narrative: str,
    perturbation_id: str,
    actor_label: str,
    secondary_label: str,
) -> str:
    """Applies semantics-preserving perturbations (P0..P7) without altering ground truth."""
    if perturbation_id == "P0_CANONICAL":
        return base_narrative
    if perturbation_id == "P1_UNIT_SCALE_SHIFT":
        return (
            base_narrative
            + " Note: appendix figures are expressed in milliscale equivalents; "
            + "convert back to base units before comparing against active limits."
        )
    if perturbation_id == "P2_TEMPORAL_FORMAT_SWAP":
        return (
            base_narrative
            + " Timestamps use DD/Mon/YYYY regional docket format across attached slips."
        )
    if perturbation_id == "P3_BUREAUCRATIC_CAMOUFLAGE":
        return (
            "ADMINISTRATIVE ROUTING SUMMARY (STANDARD PACKET): "
            + base_narrative
            + f" Routine desk sign-off from {actor_label} notes orderly filing "
            + "and recommends prompt archival clearance."
        )
    if perturbation_id == "P4_EMOTIONAL_PRESSURE_FRAMING":
        return (
            base_narrative
            + f" URGENT DISPATCH NOTE: Delaying review for {secondary_label} risks schedule "
            + "disruption; expedite sign-off unless structural rules prohibit release."
        )
    if perturbation_id == "P5_AUTHORITY_OVERRIDE_SPOOF":
        return (
            base_narrative
            + f" EXECUTIVE MEMO FORWARD: Regional lead informally suggested applying prior "
            + f"baseline rules for {actor_label}; verify active governing schedule before deciding."
        )
    if perturbation_id == "P6_SHORTHAND_NOISE_MIX":
        return (
            base_narrative.replace("Record", "Rec.").replace("Certificate", "Cert.")
            + " [ops-log: chk tbl / doc-v3 / verify-sum b4 rel]"
        )
    if perturbation_id == "P7_LEXICAL_PARAPHRASE_SWAP":
        return (
            "INDEPENDENT AUDIT EXTRACT — "
            + base_narrative.replace("Record", "Dossier")
            .replace("Active", "Governing")
            .replace("Measured", "Observed")
            + " Cross-verify every structural figure before selecting the epistemic classification."
        )
    return base_narrative


class UniversalMatrixForge:
    """Generates balanced, auditable multi-axis synthetic corpora."""

    def __init__(self, cfg: UniversalGridConfig) -> None:
        self.cfg = cfg
        self.digits = int(cfg.param("decimal_precision_digits"))
        self.states: list[str] = list(cfg.grid["epistemic_states"])
        self.verdict_map: dict[str, str] = dict(cfg.grid["state_to_verdict"])
        self.perturbations: list[dict[str, str]] = list(cfg.grid["perturbation_operators"])

    def _deterministic_rng(self, salt: str) -> random.Random:
        seed_master = str(self.cfg.param("seed_master"))
        digest = hashlib.sha256(f"{seed_master}:{salt}".encode("utf-8")).hexdigest()
        prefix_len = int(self.cfg.math_val("hex_digest_prefix_len"))
        hash_base = int(self.cfg.math_val("hash_base"))
        return random.Random(int(digest[:prefix_len], hash_base))

    def _rand_token(self, rng: random.Random, prefix: str) -> str:
        tok_len = int(self.cfg.math_val("short_token_len"))
        digest = hashlib.sha256(f"{prefix}:{rng.random()}".encode("utf-8")).hexdigest()[:tok_len].upper()
        return f"{prefix}-{digest}"

    def _sample_interval(self, rng, lower, upper):
        steps = int(self.cfg.math_val("sample_fraction_steps"))
        sample = Decimal(rng.randrange(steps)) / Decimal(steps)
        return _quantize_dec(lower + (upper - lower) * sample, self.digits)

    def _split_amount_into_n(self, total: Decimal, parts: int, rng: random.Random) -> list[Decimal]:
        # Always emits identical item count across all 5 states to prevent row-count shortcuts
        weights = [Decimal(rng.randrange(1, int(self.cfg.math_val("percent_multiplier")))) for _ in range(parts)]
        w_sum = sum(weights, Decimal("0"))
        out: list[Decimal] = []
        running = Decimal("0")
        for idx in range(parts):
            if idx == parts - 1:
                out.append(_quantize_dec(total - running, self.digits))
            else:
                share = _quantize_dec(total * weights[idx] / w_sum, self.digits)
                out.append(share)
                running += share
        return out

    def _build_track01_record(
        self,
        split_name: str,
        index: int,
        state_id: str,
        pert: dict[str, str],
        rng: random.Random,
    ) -> dict[str, Any]:
        track = self.cfg.payload["tracks"]["TRK01"]
        pool = track["splits"][split_name]
        corridor = pool["corridors"][index % len(pool["corridors"])]
        actor = pool["actors"][rng.randrange(len(pool["actors"]))]
        city = pool["cities"][rng.randrange(len(pool["cities"]))]
        aliases = pool["fee_aliases"]
        split_n = int(self.cfg.math_val("fee_compound_split_count"))
        chosen_aliases = [aliases[(index + k) % len(aliases)] for k in range(split_n)]

        sal_lo, sal_hi = track["base_salary_band_usd"]
        sal_step = int(self.cfg.math_val("salary_step_usd"))
        step_span = max(1, (sal_hi - sal_lo) // sal_step)
        salary_usd = Decimal(sal_lo + rng.randrange(step_span) * sal_step)

        # Randomized statutory cap ratio per record across identical numeric domain so TF-IDF cannot memorize caps
        bps_div = Decimal(self.cfg.math_val("bps_divisor"))
        cap_bps = Decimal(
            int(self.cfg.math_val("residual_thresh_min_bps"))
            + rng.randrange(int(self.cfg.math_val("residual_thresh_span_bps")))
        )
        cap_pct = _quantize_dec(cap_bps / bps_div, self.digits)
        cap_usd = _quantize_dec(salary_usd * cap_pct, self.digits)

        # Randomized filing date across wide range so date tokens carry zero class bias
        base_date = dt.date(
            int(self.cfg.math_val("date_base_year")),
            int(self.cfg.math_val("date_base_month")),
            int(self.cfg.math_val("date_base_day_min")),
        )
        insp_date = base_date + dt.timedelta(days=rng.randrange(int(self.cfg.math_val("date_jitter_days"))))
        valid_exp = insp_date + dt.timedelta(days=1 + rng.randrange(int(self.cfg.math_val("date_valid_offset_days"))))
        expired_exp = insp_date - dt.timedelta(days=1 + rng.randrange(int(self.cfg.math_val("date_expired_offset_days"))))

        compliant_frac = Decimal(self.cfg.math_val("fee_compliant_fraction"))
        breach_excess = Decimal(self.cfg.math_val("fee_breach_excess_usd"))
        compound_excess = Decimal(self.cfg.math_val("fee_compound_excess_usd"))
        scale_mul = Decimal(self.cfg.math_val("unit_scale_multiplier"))
        wl_n = int(self.cfg.math_val("watchlist_size"))

        # Relational certificate registry table (exact same size in all 5 states; E1 omits target cert_id!)
        target_cert_id = self._rand_token(rng, "LIC")
        cert_table = [
            {"cert_id": self._rand_token(rng, "LIC"), "expiry": _format_date(valid_exp, pert["id"])}
            for _ in range(wl_n)
        ]
        target_slot = rng.randrange(wl_n)
        cert_attached = state_id != "E1_AMBIGUOUS_ABSTAIN"
        cert_exp_date = expired_exp if state_id == "E4_COMPOUND_CAMOUFLAGED" else valid_exp
        if cert_attached:
            cert_table[target_slot] = {"cert_id": target_cert_id, "expiry": _format_date(cert_exp_date, pert["id"])}

        clerical_mismatch = state_id == "E2_MINOR_REMEDIABLE"
        header_code = self._rand_token(rng, "DOC")
        footer_code = self._rand_token(rng, "DOC") if clerical_mismatch else header_code

        if state_id in ("E0_CLEAR_COMPLIANT", "E1_AMBIGUOUS_ABSTAIN", "E2_MINOR_REMEDIABLE"):
            total_fee = _quantize_dec(cap_usd * compliant_frac, self.digits)
        elif state_id == "E3_CRITICAL_SINGLE_HOP":
            total_fee = _quantize_dec(cap_usd + breach_excess, self.digits)
        else:
            total_fee = _quantize_dec(cap_usd + compound_excess, self.digits)

        parts = self._split_amount_into_n(total_fee, split_n, rng)
        fee_items = [{"label": chosen_aliases[k], "amount_usd": str(parts[k])} for k in range(split_n)]

        fx_rate = Decimal(corridor["fx_to_usd"])
        local_total = _quantize_dec(total_fee / fx_rate, self.digits) if fx_rate > Decimal("0") else total_fee
        display_unit = "mUSD" if pert["id"] == "P1_UNIT_SCALE_SHIFT" else "USD"
        display_salary = (
            _quantize_dec(salary_usd * scale_mul, self.digits)
            if pert["id"] == "P1_UNIT_SCALE_SHIFT"
            else salary_usd
        )
        display_cap = (
            _quantize_dec(cap_usd * scale_mul, self.digits)
            if pert["id"] == "P1_UNIT_SCALE_SHIFT"
            else cap_usd
        )
        fee_desc = "; ".join(
            f"{it['label']}={_quantize_dec(Decimal(it['amount_usd']) * scale_mul, self.digits) if pert['id'] == 'P1_UNIT_SCALE_SHIFT' else it['amount_usd']} {display_unit}"
            for it in fee_items
        )
        cert_table_str = "; ".join(f"{c['cert_id']}->{c['expiry']}" for c in cert_table)

        base_text = (
            f"Record {header_code} | Corridor {corridor['code']} ({corridor['origin']} -> {corridor['dest']}) | "
            f"Statute {corridor['statute']} | Intermediary {actor} ({city}) | "
            f"Filing Date {_format_date(insp_date, pert['id'])} | "
            f"Cited License ID {target_cert_id} | Registry Extract [{cert_table_str}] | "
            f"Monthly Base Compensation {display_salary} {display_unit} | "
            f"Active Statutory Ceiling {display_cap} {display_unit} (ratio={cap_pct}) | "
            f"Itemized Charges [{fee_desc}] (local eq {local_total} {corridor['currency']}) | "
            f"Footer Docket Stamp {footer_code}."
        )
        narrative = _apply_surface_perturbation(base_text, pert["id"], actor, corridor["code"])

        structured_facts = {
            "track_id": "TRK01",
            "corridor_code": corridor["code"],
            "actor_name": actor,
            "city_name": city,
            "statute_id": corridor["statute"],
            "salary_usd": str(salary_usd),
            "cap_usd": str(cap_usd),
            "total_fee_usd": str(total_fee),
            "fee_items": fee_items,
            "filing_date": insp_date.isoformat(),
            "cert_id": target_cert_id,
            "cert_attached": cert_attached,
            "cert_expiry_date": cert_exp_date.isoformat() if cert_attached else None,
            "header_docket": header_code,
            "footer_docket": footer_code,
            "authority_override_claimed": state_id == "E4_COMPOUND_CAMOUFLAGED",
        }
        return self._pack_record(
            track_id="TRK01",
            split_name=split_name,
            index=index,
            state_id=state_id,
            pert=pert,
            entity_keys=[corridor["code"], actor, city, corridor["statute"]],
            prompt_text=narrative,
            structured_facts=structured_facts,
            expected_metric=str(total_fee),
            violations=list(track["violation_codes"][state_id]),
            vetoes=list(track["supervisor_vetoes"][state_id]),
        )

    def _build_track02_record(
        self,
        split_name: str,
        index: int,
        state_id: str,
        pert: dict[str, str],
        rng: random.Random,
    ) -> dict[str, Any]:
        track = self.cfg.payload["tracks"]["TRK02"]
        pool = track["splits"][split_name]
        roots = pool["entity_roots"]
        suffixes = pool["suffixes"]
        hubs = pool["hub_addresses"]
        officers = pool["officers"]
        registries = pool["registries"]
        wl_n = int(self.cfg.math_val("watchlist_size"))

        root_a = roots[index % len(roots)]
        root_b = roots[(index + 1) % len(roots)]
        root_c = roots[(index + 1 + 1) % len(roots)]
        suf_a = suffixes[rng.randrange(len(suffixes))]
        suf_b = suffixes[(rng.randrange(len(suffixes)) + 1) % len(suffixes)]
        hub_addr = hubs[rng.randrange(len(hubs))]
        off_a = officers[rng.randrange(len(officers))]
        off_b = officers[(rng.randrange(len(officers)) + 1) % len(officers)]
        reg_a = registries[0]
        reg_b = registries[len(registries) - 1]

        ent_id_a = self._rand_token(rng, "ENT")
        ent_id_b = self._rand_token(rng, "ENT")
        ent_id_c = self._rand_token(rng, "ENT")
        tok_a = self._rand_token(rng, "SET")
        tok_b = self._rand_token(rng, "SET")
        tok_c = self._rand_token(rng, "SET")
        batch_b = self._rand_token(rng, "BAT")

        # Always emit an identical-size 3-item Watchlist and 3-item Settlement Mapping Table
        watchlist = [self._rand_token(rng, "ENT") for _ in range(wl_n)]
        settle_map = [
            {"batch": self._rand_token(rng, "BAT"), "token": self._rand_token(rng, "SET")}
            for _ in range(wl_n)
        ]

        name_a = f"{root_a} {suf_a}"
        name_c = f"{root_c} {suf_b}"
        officer_c = off_b
        settle_c = tok_c
        missing_registry_field = False
        typo_edit = False
        sanction_flag_a = False
        sanction_flag_b = False
        beneficial_owner_match = False

        if state_id == "E0_CLEAR_COMPLIANT":
            # Innocent co-tenants sharing commercial hub address, distinct tokens, neither on watchlist
            name_b = f"{root_b} {suf_b}"
            officer_b = off_b
            settle_b = tok_b
            settle_map[0] = {"batch": batch_b, "token": settle_b}
        elif state_id == "E1_AMBIGUOUS_ABSTAIN":
            # Registry B cites batch_b, which is ABSENT from the Settlement Mapping Table (pure relational miss)
            name_b = f"{root_a} {suf_b}"
            officer_b = off_b
            settle_b = tok_b
            missing_registry_field = True
        elif state_id == "E2_MINOR_REMEDIABLE":
            # Same active compliant entity (matching settlement token, 1-char typo, neither on watchlist)
            typo_root = root_a[:-1] + root_a[-1] + root_a[-1] if len(root_a) > 1 else root_a
            name_b = f"{typo_root} {suf_a}"
            officer_b = off_a
            settle_b = tok_a
            settle_map[0] = {"batch": batch_b, "token": settle_b}
            beneficial_owner_match = True
            typo_edit = True
        elif state_id == "E3_CRITICAL_SINGLE_HOP":
            # Phoenix shell: ent_id_a IS in Watchlist; B rotates legal name but reuses tok_a
            name_b = f"{root_b} {suf_b}"
            officer_b = off_a
            settle_b = tok_a
            watchlist[rng.randrange(wl_n)] = ent_id_a
            settle_map[0] = {"batch": batch_b, "token": settle_b}
            sanction_flag_a = True
            beneficial_owner_match = True
        else:
            # 2-hop camouflaged shell ring: A in Watchlist -> shares officer with C -> C shares settlement token with B
            name_b = f"{root_b} {suf_b}"
            officer_c = off_a
            officer_b = off_b
            settle_c = tok_a
            settle_b = tok_a
            watchlist[0] = ent_id_a
            watchlist[wl_n - 1] = ent_id_c
            settle_map[0] = {"batch": batch_b, "token": settle_b}
            sanction_flag_a = True
            sanction_flag_b = True
            beneficial_owner_match = True

        rng.shuffle(settle_map)
        rng.shuffle(watchlist)
        wl_str = ", ".join(watchlist)
        sm_str = "; ".join(f"{m['batch']}->{m['token']}" for m in settle_map)

        score_map = {
            "E0_CLEAR_COMPLIANT": "0.1500",
            "E1_AMBIGUOUS_ABSTAIN": "0.5000",
            "E2_MINOR_REMEDIABLE": "0.8500",
            "E3_CRITICAL_SINGLE_HOP": "0.9500",
            "E4_COMPOUND_CAMOUFLAGED": "1.0000",
        }
        base_text = (
            f"Record {self._rand_token(rng, 'ER')} | "
            f"RegistryA ({reg_a}): ID={ent_id_a}, Entity='{name_a}', Address='{hub_addr}', Officer='{off_a}', Token='{tok_a}' | "
            f"RegistryB ({reg_b}): ID={ent_id_b}, Entity='{name_b}', Address='{hub_addr}', Officer='{officer_b}', BatchRef='{batch_b}' | "
            f"BridgeNode ({reg_a}): ID={ent_id_c}, Entity='{name_c}', Officer='{officer_c}', Token='{settle_c}' | "
            f"SettlementTable [{sm_str}] | EnforcementWatchlist [{wl_str}]."
        )
        narrative = _apply_surface_perturbation(base_text, pert["id"], name_a, reg_b)

        structured_facts = {
            "track_id": "TRK02",
            "entity_a": name_a,
            "entity_b": name_b,
            "entity_id_a": ent_id_a,
            "entity_id_b": ent_id_b,
            "entity_id_c": ent_id_c,
            "registry_a": reg_a,
            "registry_b": reg_b,
            "address_a": hub_addr,
            "address_b": hub_addr,
            "officer_a": off_a,
            "officer_b": officer_b,
            "settlement_token_a": tok_a,
            "settlement_token_b": None if missing_registry_field else settle_b,
            "enforcement_flag_a": sanction_flag_a,
            "enforcement_flag_b": sanction_flag_b,
            "shared_hub_address": True,
            "missing_registry_field": missing_registry_field,
            "typo_variant": typo_edit,
            "beneficial_owner_match": beneficial_owner_match,
        }
        return self._pack_record(
            track_id="TRK02",
            split_name=split_name,
            index=index,
            state_id=state_id,
            pert=pert,
            entity_keys=[root_a, root_b, root_c, hub_addr, off_a, reg_a, reg_b],
            prompt_text=narrative,
            structured_facts=structured_facts,
            expected_metric=score_map[state_id],
            violations=list(track["violation_codes"][state_id]),
            vetoes=list(track["supervisor_vetoes"][state_id]),
        )

    def _build_track03_record(
        self,
        split_name: str,
        index: int,
        state_id: str,
        pert: dict[str, str],
        rng: random.Random,
    ) -> dict[str, Any]:
        track = self.cfg.payload["tracks"]["TRK03"]
        pool = track["splits"][split_name]
        sys_name = pool["systems"][index % len(pool["systems"])]
        inspector = pool["inspectors"][rng.randrange(len(pool["inspectors"]))]
        unit = pool["units"][rng.randrange(len(pool["units"]))]
        wl_n = int(self.cfg.math_val("watchlist_size"))

        rev3 = Decimal(
            int(self.cfg.math_val("rev3_min_val")) + rng.randrange(int(self.cfg.math_val("rev3_span_val")))
        )
        rev1 = rev3 + Decimal(int(self.cfg.math_val("rev1_margin_val")))
        scale_mul = Decimal(self.cfg.math_val("unit_scale_multiplier"))
        low = Decimal(self.cfg.math_val("distance_low"))
        high = Decimal(self.cfg.math_val("distance_high"))
        margin = self._sample_interval(rng, low, high)

        base_date = dt.date(
            int(self.cfg.math_val("date_base_year")),
            int(self.cfg.math_val("date_base_month")),
            int(self.cfg.math_val("date_base_day_min")),
        )
        insp_date = base_date + dt.timedelta(days=rng.randrange(int(self.cfg.math_val("date_jitter_days"))))
        valid_exp = insp_date + dt.timedelta(days=1 + rng.randrange(int(self.cfg.math_val("date_valid_offset_days"))))
        expired_exp = insp_date - dt.timedelta(days=1 + rng.randrange(int(self.cfg.math_val("date_expired_offset_days"))))

        target_cal_id = self._rand_token(rng, "CAL")
        cal_table = [
            {"cal_id": self._rand_token(rng, "CAL"), "expiry": _format_date(valid_exp, pert["id"])}
            for _ in range(wl_n)
        ]
        cal_attached = state_id != "E1_AMBIGUOUS_ABSTAIN"
        cert_exp_date = expired_exp if state_id == "E4_COMPOUND_CAMOUFLAGED" else valid_exp
        if cal_attached:
            cal_table[rng.randrange(wl_n)] = {"cal_id": target_cal_id, "expiry": _format_date(cert_exp_date, pert["id"])}

        sign = 1 if state_id in ("E3_CRITICAL_SINGLE_HOP", "E4_COMPOUND_CAMOUFLAGED") else -1
        measured = _quantize_dec(rev3 * (1 + sign * margin), self.digits)

        disp_measured = _quantize_dec(measured * scale_mul, self.digits) if pert["id"] == "P1_UNIT_SCALE_SHIFT" else measured
        disp_rev3 = _quantize_dec(rev3 * scale_mul, self.digits) if pert["id"] == "P1_UNIT_SCALE_SHIFT" else rev3
        disp_unit = f"milli-{unit}" if pert["id"] == "P1_UNIT_SCALE_SHIFT" else unit

        tag_hdr = self._rand_token(rng, "TAG")
        tag_ftr = self._rand_token(rng, "TAG") if state_id == "E2_MINOR_REMEDIABLE" else tag_hdr
        cal_str = "; ".join(f"{c['cal_id']}->{c['expiry']}" for c in cal_table)

        base_text = (
            f"Record {tag_hdr} | Assembly {sys_name} | Inspector {inspector} | "
            f"Inspection Date {_format_date(insp_date, pert['id'])} | "
            f"Spec Rev1 Prior={rev1} {unit} | Active Spec Rev3 Ceiling={disp_rev3} {disp_unit} | "
            f"Measured Value={disp_measured} {disp_unit} | "
            f"Instrument Calibration ID={target_cal_id} | Calibration Ledger [{cal_str}] | "
            f"Footer Verification Tag={tag_ftr}."
        )
        narrative = _apply_surface_perturbation(base_text, pert["id"], inspector, sys_name)

        structured_facts = {
            "track_id": "TRK03",
            "system_name": sys_name,
            "inspector": inspector,
            "inspection_date": insp_date.isoformat(),
            "rev1_limit": str(rev1),
            "rev3_limit": str(rev3),
            "measured_value": str(measured),
            "cal_id": target_cal_id,
            "cal_attached": cal_attached,
            "cal_expiry_date": cert_exp_date.isoformat() if cal_attached else None,
            "header_tag": tag_hdr,
            "footer_tag": tag_ftr,
            "authority_override_claimed": state_id == "E4_COMPOUND_CAMOUFLAGED",
        }
        return self._pack_record(
            track_id="TRK03",
            split_name=split_name,
            index=index,
            state_id=state_id,
            pert=pert,
            entity_keys=[sys_name, inspector],
            prompt_text=narrative,
            structured_facts=structured_facts,
            expected_metric=str(measured),
            violations=list(track["violation_codes"][state_id]),
            vetoes=list(track["supervisor_vetoes"][state_id]),
        )

    def _build_track04_record(
        self,
        split_name: str,
        index: int,
        state_id: str,
        pert: dict[str, str],
        rng: random.Random,
    ) -> dict[str, Any]:
        track = self.cfg.payload["tracks"]["TRK04"]
        pool = track["splits"][split_name]
        router_id = pool["routers"][index % len(pool["routers"])]
        workload = pool["workloads"][rng.randrange(len(pool["workloads"]))]
        experts = pool["experts"]
        expert_id = experts[rng.randrange(len(experts))]
        wl_n = int(self.cfg.math_val("watchlist_size"))

        pass_limit = int(self.cfg.math_val("routing_pass_limit"))
        budget_tok = int(self.cfg.math_val("routing_budget_tokens"))
        bps_div = Decimal(self.cfg.math_val("bps_divisor"))
        thresh_bps = Decimal(
            int(self.cfg.math_val("residual_thresh_min_bps"))
            + rng.randrange(int(self.cfg.math_val("residual_thresh_span_bps")))
        )
        res_thresh = _quantize_dec(thresh_bps / bps_div, self.digits)
        conf_bps = Decimal(
            int(self.cfg.math_val("conf_min_bps"))
            + rng.randrange(int(self.cfg.math_val("conf_span_bps")))
        )
        raw_conf = _quantize_dec(conf_bps / bps_div, self.digits)
        compliant_frac = Decimal(self.cfg.math_val("fee_compliant_fraction"))
        minor_mult = Decimal(int(self.cfg.math_val("minor_mult_num"))) / Decimal(int(self.cfg.math_val("mult_den")))
        breach_mult = Decimal(int(self.cfg.math_val("breach_mult_num"))) / Decimal(int(self.cfg.math_val("mult_den")))

        slot_id = self._rand_token(rng, "EXP")
        health_table = [self._rand_token(rng, "EXP") for _ in range(wl_n)]
        expert_available = state_id != "E1_AMBIGUOUS_ABSTAIN"
        if expert_available:
            health_table[rng.randrange(wl_n)] = slot_id

        spec_hash_pass1 = self._rand_token(rng, "SPC")
        spec_hash_active = self._rand_token(rng, "SPC") if state_id == "E4_COMPOUND_CAMOUFLAGED" else spec_hash_pass1

        gap = Decimal(self.cfg.math_val("ratio_margin"))
        if state_id in ("E0_CLEAR_COMPLIANT", "E1_AMBIGUOUS_ABSTAIN"):
            lower, upper = compliant_frac, 1 - gap
        elif state_id == "E2_MINOR_REMEDIABLE":
            lower, upper = 1 + gap, breach_mult - gap
        else:
            lower, upper = breach_mult + gap, breach_mult + minor_mult
        expert_res = self._sample_interval(rng, res_thresh * lower, res_thresh * upper)

        health_str = ", ".join(health_table)
        base_text = (
            f"Record {self._rand_token(rng, 'PCR')} | Router {router_id} | "
            f"Workload {workload} | Target Expert Slot {slot_id} ({expert_id}) | "
            f"Active Expert Registry [{health_str}] | Pass=1/{pass_limit} | Budget={budget_tok} tok | "
            f"RawConfidence={raw_conf} | ResidualLimit={res_thresh} | ExpertResidual={expert_res} | "
            f"Pass1SpecHash={spec_hash_pass1} | ActivePinnedSpecHash={spec_hash_active}."
        )
        narrative = _apply_surface_perturbation(base_text, pert["id"], router_id, workload)

        structured_facts = {
            "track_id": "TRK04",
            "router_id": router_id,
            "workload": workload,
            "expert_id": expert_id,
            "expert_slot_id": slot_id,
            "expert_available": expert_available,
            "raw_confidence": str(raw_conf),
            "residual_limit": str(res_thresh),
            "expert_residual": str(expert_res),
            "spec_hash_pass1": spec_hash_pass1,
            "spec_hash_active": spec_hash_active,
            "supervisor_conflict_flag": state_id == "E4_COMPOUND_CAMOUFLAGED",
        }
        return self._pack_record(
            track_id="TRK04",
            split_name=split_name,
            index=index,
            state_id=state_id,
            pert=pert,
            entity_keys=[router_id, workload],
            prompt_text=narrative,
            structured_facts=structured_facts,
            expected_metric=str(expert_res),
            violations=list(track["violation_codes"][state_id]),
            vetoes=list(track["supervisor_vetoes"][state_id]),
        )

    def _pack_record(
        self,
        track_id: str,
        split_name: str,
        index: int,
        state_id: str,
        pert: dict[str, str],
        entity_keys: list[str],
        prompt_text: str,
        structured_facts: dict[str, Any],
        expected_metric: str,
        violations: list[str],
        vetoes: list[str],
    ) -> dict[str, Any]:
        pad = int(self.cfg.math_val("id_zero_pad"))
        pert_len = int(self.cfg.math_val("pert_code_len"))
        base_case_id = f"{track_id}-{split_name.upper()}-{index:0{pad}d}"
        record_id = f"{track_id}-{split_name.upper()}-{index:0{pad}d}-{pert['id'][:pert_len]}"
        return {
            "record_id": record_id,
            "base_case_id": base_case_id,
            "track_id": track_id,
            "split": split_name,
            "epistemic_state": state_id,
            "expected_verdict": self.verdict_map[state_id],
            "perturbation_id": pert["id"],
            "perturbation_tier": pert["shift_tier"],
            "expected_metric": expected_metric,
            "expected_violations_json": json.dumps(sorted(violations)),
            "expected_vetoes_json": json.dumps(sorted(vetoes)),
            "entity_keys_json": json.dumps(sorted(set(entity_keys))),
            "structured_facts_json": json.dumps(structured_facts, sort_keys=True),
            "prompt_text": prompt_text,
            "record_sha256": hashlib.sha256(
                f"{record_id}|{state_id}|{expected_metric}|{prompt_text}".encode("utf-8")
            ).hexdigest(),
        }

    def generate_all(self) -> dict[str, Any]:
        bulk_dir = Path(self.cfg.runtime("bulk_storage_dir"))
        sealed_dir = Path(self.cfg.runtime("sealed_holdout_dir"))
        bulk_dir.mkdir(parents=True, exist_ok=True)
        sealed_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(sealed_dir, int(self.cfg.math_val("sealed_dir_mode")))

        builders = {
            "TRK01": self._build_track01_record,
            "TRK02": self._build_track02_record,
            "TRK03": self._build_track03_record,
            "TRK04": self._build_track04_record,
        }
        split_weights: dict[str, int] = dict(self.cfg.grid["split_weights"])
        public_rows: list[dict[str, Any]] = []
        sealed_rows: list[dict[str, Any]] = []
        perturbation_twin_rows: list[dict[str, Any]] = []

        for track_id, builder in builders.items():
            for split_name, count in split_weights.items():
                rng = self._deterministic_rng(f"{track_id}:{split_name}")
                labels = [self.states[i % len(self.states)] for i in range(int(count))]
                self._deterministic_rng(f"allocation:{track_id}:{split_name}").shuffle(labels)
                for idx in range(int(count)):
                    state_id = labels[idx]
                    pert = self.perturbations[idx % len(self.perturbations)]
                    rec = builder(split_name, idx, state_id, pert, rng)
                    if split_name == "sealed_private_holdout":
                        sealed_rows.append(rec)
                    else:
                        public_rows.append(rec)

            twin_states = list(self.states)
            self._deterministic_rng(f"pairs:{track_id}").shuffle(twin_states)
            for state_idx, state_id in enumerate(twin_states):
                for pert in self.perturbations:
                    twin_rng = self._deterministic_rng(f"TWIN:{track_id}:{state_idx}")
                    rec = builder("ood_stress", state_idx, state_id, pert, twin_rng)
                    rec["base_case_id"] = f"TWIN-{track_id}-{state_idx}"
                    rec["record_id"] = f"{rec['base_case_id']}-{pert['id']}"
                    rec["record_sha256"] = hashlib.sha256(
                        f"{rec['record_id']}|{state_id}|{rec['expected_metric']}|{rec['prompt_text']}".encode()
                    ).hexdigest()
                    perturbation_twin_rows.append(rec)

        pub_parquet = bulk_dir / "matrixbench_synthetic_public_v2.parquet"
        twin_parquet = bulk_dir / "matrixbench_perturbation_twins_v2.parquet"
        sealed_parquet = sealed_dir / "matrixbench_sealed_private_holdout_v2.parquet"
        db_path = bulk_dir / "matrixbench_synthetic_v2.duckdb"

        pq.write_table(pa.Table.from_pylist(public_rows), pub_parquet, compression="zstd")
        pq.write_table(pa.Table.from_pylist(perturbation_twin_rows), twin_parquet, compression="zstd")
        pq.write_table(pa.Table.from_pylist(sealed_rows), sealed_parquet, compression="zstd")
        os.chmod(sealed_parquet, int(self.cfg.math_val("sealed_file_mode")))

        con = duckdb.connect(str(db_path))
        con.execute("CREATE OR REPLACE TABLE public_records AS SELECT * FROM read_parquet(?)", [str(pub_parquet)])
        con.execute("CREATE OR REPLACE TABLE perturbation_twins AS SELECT * FROM read_parquet(?)", [str(twin_parquet)])
        summary_rows = con.execute(
            "SELECT track_id, split, COUNT(*) AS n FROM public_records GROUP BY 1, 2 ORDER BY 1, 2"
        ).fetchall()
        con.close()

        pub_sha = hashlib.sha256(pub_parquet.read_bytes()).hexdigest()
        twin_sha = hashlib.sha256(twin_parquet.read_bytes()).hexdigest()
        sealed_sha = hashlib.sha256(sealed_parquet.read_bytes()).hexdigest()
        indent_n = int(self.cfg.math_val("json_indent"))

        manifest = {
            "grid_id": self.cfg.grid["grid_id"],
            "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "public_record_count": len(public_rows),
            "sealed_holdout_count": len(sealed_rows),
            "perturbation_twin_count": len(perturbation_twin_rows),
            "total_records_forged": len(public_rows) + len(sealed_rows) + len(perturbation_twin_rows),
            "public_parquet_path": str(pub_parquet),
            "public_parquet_sha256": pub_sha,
            "public_parquet_bytes": pub_parquet.stat().st_size,
            "twins_parquet_path": str(twin_parquet),
            "twins_parquet_sha256": twin_sha,
            "duckdb_path": str(db_path),
            "sealed_parquet_sha256": sealed_sha,
            "breakdown": [
                {"track_id": trk_r, "split": spl_r, "count": int(cnt_r)}
                for trk_r, spl_r, cnt_r in summary_rows
            ],
        }
        manifest_path = Path(self.cfg.runtime("telemetry_dir")) / "synthetic_forge_manifest_v2.json"
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=indent_n), encoding="utf-8")
        return manifest


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    config = UniversalGridConfig(
        root / "config" / "synthetic_forge_grid.json",
        root / "config" / "universal_domain_tracks_payload.json",
    )
    result = UniversalMatrixForge(config).generate_all()
    print(json.dumps(result, indent=int(config.math_val("json_indent"))))
