"""Single source of truth for human adjudication of Fede B-2026 candidates."""
SCHEMA = "fede-b2026-review-console/v3"

FIELDS = [
    "daily_bias", "trade_direction", "day_conditions_good", "htf_clarity",
    "external_liquidity_side", "external_liquidity_level", "internal_or_external",
    "poi_type", "liquidity_context_confirmed",
    "opportunity_model", "manipulation_opportunity_present",
    "manipulation_sweep_confirmed", "manipulation_poi_reaction_confirmed",
    "continuation_opportunity_present", "opening_expansion_confirmed",
    "continuation_pullback_to_poi_confirmed", "pullback_opportunity_present",
    "pullback_meaningful_zone_confirmed", "pullback_model_confirmation",
    "single_clear_fvg_on_path", "ifvg_body_close_confirmed",
    "ifvg_timeframe_minutes_verified", "clear_liquidity_target",
    "target_type_verified", "entry_trigger", "entry_timestamp_verified",
    "stop_reference", "break_even_rule", "take_profit_rule", "risk_percent",
    "no_trade_reason", "source_video_timestamp", "reviewer_confidence",
    "reviewer_notes", "review_status",
]

GROUPS = [
    ("Contexto diario y dirección", [
        "daily_bias", "trade_direction", "day_conditions_good", "htf_clarity",
    ]),
    ("Liquidez y POI", [
        "external_liquidity_side", "external_liquidity_level", "internal_or_external",
        "poi_type", "liquidity_context_confirmed",
    ]),
    ("Prioridad y secuencia de modelos", [
        "opportunity_model", "manipulation_opportunity_present",
        "manipulation_sweep_confirmed", "manipulation_poi_reaction_confirmed",
        "continuation_opportunity_present", "opening_expansion_confirmed",
        "continuation_pullback_to_poi_confirmed", "pullback_opportunity_present",
        "pullback_meaningful_zone_confirmed", "pullback_model_confirmation",
    ]),
    ("IFVG y objetivo", [
        "single_clear_fvg_on_path", "ifvg_body_close_confirmed",
        "ifvg_timeframe_minutes_verified", "clear_liquidity_target", "target_type_verified",
    ]),
    ("Entrada, gestión y riesgo", [
        "entry_trigger", "entry_timestamp_verified", "stop_reference",
        "break_even_rule", "take_profit_rule", "risk_percent", "no_trade_reason",
    ]),
    ("Fuente y adjudicación", [
        "source_video_timestamp", "reviewer_confidence", "reviewer_notes", "review_status",
    ]),
]

# This field records the historical Day-28 body-close variant only; it is not a source-confirmed 2026 IFVG rule.
LABELS = {
    "daily_bias": "Daily Bias verificado",
    "trade_direction": "Dirección del candidato",
    "day_conditions_good": "¿Condiciones generales del día favorables?",
    "htf_clarity": "Claridad del contexto HTF",
    "external_liquidity_side": "Lado de liquidez externa",
    "external_liquidity_level": "Nivel de liquidez observado y evidencia",
    "internal_or_external": "Liquidez interna o externa",
    "poi_type": "Tipo de POI",
    "liquidity_context_confirmed": "¿Contexto de liquidez confirmado?",
    "opportunity_model": "Modelo elegido según prioridad 2026",
    "manipulation_opportunity_present": "¿Existe oportunidad de manipulación?",
    "manipulation_sweep_confirmed": "¿Sweep de manipulación confirmado?",
    "manipulation_poi_reaction_confirmed": "¿Reacción en POI de manipulación confirmada?",
    "continuation_opportunity_present": "¿Existe oportunidad de continuación?",
    "opening_expansion_confirmed": "¿Expansión de apertura confirmada?",
    "continuation_pullback_to_poi_confirmed": "¿Retroceso de continuación al POI confirmado?",
    "pullback_opportunity_present": "¿Existe oportunidad de retroceso?",
    "pullback_meaningful_zone_confirmed": "¿Zona significativa de retroceso confirmada?",
    "pullback_model_confirmation": "¿Confirmación del tercer modelo documentada?",
    "single_clear_fvg_on_path": "¿Un único FVG visualmente claro en el recorrido?",
    "ifvg_body_close_confirmed": "Variante historica Day 28: IFVG cruzado con cierre corporal?",
    "ifvg_timeframe_minutes_verified": "Temporalidad IFVG verificada (minutos)",
    "clear_liquidity_target": "¿Objetivo de liquidez claro y confirmado?",
    "target_type_verified": "Tipo de objetivo verificado",
    "entry_trigger": "Disparador exacto de entrada",
    "entry_timestamp_verified": "¿Timestamp de entrada verificado?",
    "stop_reference": "Referencia estructural del stop",
    "break_even_rule": "Regla de break-even",
    "take_profit_rule": "Regla de take-profit",
    "risk_percent": "Riesgo de la operación (%)",
    "no_trade_reason": "Motivo de no operar",
    "source_video_timestamp": "Timestamp de la fuente primaria de Fede",
    "reviewer_confidence": "Confianza del revisor",
    "reviewer_notes": "Notas y evidencia visual",
    "review_status": "Estado de adjudicación",
}

YES_NO_UNCLEAR = ["yes", "no", "unclear"]
CHOICES = {
    "daily_bias": ["bullish", "bearish", "neutral", "unclear"],
    "trade_direction": ["long", "short", "unclear"],
    "day_conditions_good": YES_NO_UNCLEAR,
    "htf_clarity": ["clear", "mixed", "unclear"],
    "external_liquidity_side": ["buy_side", "sell_side", "both", "none", "unclear"],
    "internal_or_external": ["internal", "external", "both", "not_applicable", "unclear"],
    "poi_type": ["FVG", "IFVG", "order_block", "breaker", "other", "none", "unclear"],
    "liquidity_context_confirmed": YES_NO_UNCLEAR,
    "opportunity_model": ["manipulation", "continuation", "pullback", "no_trade", "unclear"],
    "manipulation_opportunity_present": YES_NO_UNCLEAR,
    "manipulation_sweep_confirmed": YES_NO_UNCLEAR,
    "manipulation_poi_reaction_confirmed": YES_NO_UNCLEAR,
    "continuation_opportunity_present": YES_NO_UNCLEAR,
    "opening_expansion_confirmed": YES_NO_UNCLEAR,
    "continuation_pullback_to_poi_confirmed": YES_NO_UNCLEAR,
    "pullback_opportunity_present": YES_NO_UNCLEAR,
    "pullback_meaningful_zone_confirmed": YES_NO_UNCLEAR,
    "pullback_model_confirmation": YES_NO_UNCLEAR,
    "single_clear_fvg_on_path": YES_NO_UNCLEAR,
    "ifvg_body_close_confirmed": YES_NO_UNCLEAR,
    "ifvg_timeframe_minutes_verified": ["1", "5", "15", "60", "other", "unclear"],
    "clear_liquidity_target": YES_NO_UNCLEAR,
    "target_type_verified": [
        "PDH", "PDL", "PWH", "PWL", "Asia_High", "Asia_Low",
        "London_High", "London_Low", "Session_Pivot", "Other", "Unclear",
    ],
    "entry_timestamp_verified": ["yes", "no", "unclear", "not_applicable"],
    "risk_percent": ["0.5", "0.6", "0.7"],
    "reviewer_confidence": ["high", "medium", "low", "unclear"],
    "review_status": ["pending", "adjudicated_valid", "adjudicated_invalid", "needs_source", "inconclusive"],
}

TEXTAREA_FIELDS = {
    "external_liquidity_level", "entry_trigger", "stop_reference",
    "break_even_rule", "take_profit_rule", "no_trade_reason",
    "source_video_timestamp", "reviewer_notes",
}

# For a final valid candidate, all shared evidence must be explicitly recorded.
VALID_COMMON_REQUIRED = (
    "daily_bias", "trade_direction", "day_conditions_good", "htf_clarity",
    "external_liquidity_side", "external_liquidity_level", "internal_or_external",
    "poi_type", "liquidity_context_confirmed", "single_clear_fvg_on_path",
    "ifvg_body_close_confirmed", "ifvg_timeframe_minutes_verified",
    "clear_liquidity_target", "target_type_verified", "entry_trigger",
    "entry_timestamp_verified", "stop_reference", "break_even_rule",
    "take_profit_rule", "risk_percent",
)

MODEL_REQUIREMENTS = {
    "manipulation": {
        "manipulation_opportunity_present": "yes",
        "manipulation_sweep_confirmed": "yes",
        "manipulation_poi_reaction_confirmed": "yes",
    },
    "continuation": {
        "manipulation_opportunity_present": "no",
        "continuation_opportunity_present": "yes",
        "opening_expansion_confirmed": "yes",
        "continuation_pullback_to_poi_confirmed": "yes",
    },
    "pullback": {
        "manipulation_opportunity_present": "no",
        "continuation_opportunity_present": "no",
        "pullback_opportunity_present": "yes",
        "pullback_meaningful_zone_confirmed": "yes",
        "pullback_model_confirmation": "yes",
    },
}

FINAL_STATUSES = {"adjudicated_valid", "adjudicated_invalid"}
ENUMS = {field: set(values) for field, values in CHOICES.items()}
