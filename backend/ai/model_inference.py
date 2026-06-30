"""Rule-based event analysis fallback (no DL model required)."""


def analyze_event(event: dict) -> dict:
    message = (event.get("message") or "").lower()
    event_type = event.get("event_type", "")
    severity_hint = event.get("severity_hint")

    predicted_type = _predict_type(message, event_type)
    sentiment = _predict_sentiment(message)
    severity = _predict_severity(message, severity_hint)
    action_required = severity in ("medium", "high")
    summary = _build_summary(predicted_type, message)
    confidence = _estimate_confidence(message, event_type)

    return {
        "predicted_type": predicted_type,
        "sentiment": sentiment,
        "severity": severity,
        "action_required": action_required,
        "summary": summary,
        "confidence": confidence,
        "source": "rule_fallback",
    }


def _predict_type(message: str, event_type: str) -> str:
    if any(kw in message for kw in ("환불", "결제", "취소", "refund")):
        return "refund"
    if any(kw in message for kw in ("지연", "대기", "늦", "delay")):
        return "delay"
    if any(kw in message for kw in ("품질", "포장", "상태", "quality")):
        return "quality"
    return event_type or "general"


def _predict_sentiment(message: str) -> str:
    if any(kw in message for kw in ("불만", "항의", "화남", "지연", "불편", "최악")):
        return "negative"
    if any(kw in message for kw in ("문의", "확인", "안내")):
        return "neutral"
    return "neutral"


def _predict_severity(message: str, severity_hint: str | None) -> str:
    if severity_hint in ("low", "medium", "high"):
        return severity_hint
    if any(kw in message for kw in ("경찰", "폭언", "위협", "사고", "응급")):
        return "high"
    if any(kw in message for kw in ("불만", "항의", "지연")):
        return "high"
    if any(kw in message for kw in ("문의", "확인")):
        return "low"
    return "medium"


def _build_summary(predicted_type: str, message: str) -> str:
    type_labels = {
        "refund": "환불",
        "delay": "지연/대기",
        "quality": "품질",
        "general": "일반",
    }
    label = type_labels.get(predicted_type, predicted_type)
    snippet = message[:40] + ("..." if len(message) > 40 else "")
    return f"{label} 관련 사건: {snippet}"


def _estimate_confidence(message: str, event_type: str) -> float:
    base = 0.75
    if event_type and event_type in message:
        base += 0.1
    if len(message) > 10:
        base += 0.05
    return min(round(base, 2), 0.95)
