"""Selected standalone excerpt from FARO CP068; synthetic inputs only."""
from hashlib import sha256
import json
import re

_MAX_SOURCE = 16_000

_REQUIRED = {"id", "supplier", "unit_price_cents", "shipping_cents",
             "warranty_months", "delivery_days", "source_id", "note"}

class ComparisonRejected(ValueError):
    pass

def _no_duplicates(pairs):
    doc = {}
    for key, value in pairs:
        if key in doc:
            raise ComparisonRejected("Duplicate JSON member")
        doc[key] = value
    return doc

def _parse_json(data: bytes, limit: int) -> dict:
    if not isinstance(data, bytes) or not 0 < len(data) <= limit:
        raise ComparisonRejected("Invalid or oversized input")
    try:
        obj = json.loads(data.decode("utf-8", errors="strict"),
                         object_pairs_hook=_no_duplicates,
                         parse_constant=lambda _: (_ for _ in ()).throw(
                             ComparisonRejected("Invalid JSON number")))
    except (ValueError, UnicodeError, TypeError) as exc:
        raise ComparisonRejected("Malformed JSON") from exc
    if type(obj) is not dict:
        raise ComparisonRejected("JSON object required")
    return obj

def _cents(n) -> int:
    if type(n) is not int or not 0 <= n <= 10_000_000:
        raise ComparisonRejected("Invalid non-negative integer cost")
    return n

def audit_offers(source: bytes) -> dict:
    """Independent arithmetic + criteria; source data is UNTRUSTED."""
    doc = _parse_json(source, _MAX_SOURCE)
    if set(doc) != {"case_id", "brief", "requirements", "offers", "disclaimer"}:
        raise ComparisonRejected("Unknown input fields")
    if not isinstance(doc["case_id"], str) or not re.fullmatch(
            r"[a-z0-9_]{4,64}", doc["case_id"]):
        raise ComparisonRejected("Bad case ID")
    if (not isinstance(doc["brief"], str) or
        not 20 <= len(doc["brief"]) <= 400 or
        not isinstance(doc["disclaimer"], str) or
        not 10 <= len(doc["disclaimer"]) <= 240):
        raise ComparisonRejected("Invalid case description")
    req = doc["requirements"]
    if type(req) is not dict or set(req) != {
            "units","budget_cents","min_warranty_months","max_delivery_days"}:
        raise ComparisonRejected("Invalid requirements")
    units=req["units"]
    budget=_cents(req["budget_cents"])
    if type(units) is not int or not 1 <= units <= 200:
        raise ComparisonRejected("Invalid unit count")
    warranty=req["min_warranty_months"]
    delivery=req["max_delivery_days"]
    if (type(warranty) is not int or not 1 <= warranty <= 120 or
        type(delivery) is not int or not 1 <= delivery <= 120):
        raise ComparisonRejected("Invalid criteria")
    offers=doc["offers"]
    if type(offers) is not list or not 2 <= len(offers) <= 12:
        raise ComparisonRejected("Expected 2-12 documented offers")
    seen_id,seen_source=set(),set()
    scores=[]
    for offer in offers:
        if type(offer) is not dict or set(offer)!=_REQUIRED:
            raise ComparisonRejected("Unknown offer fields")
        oid,src=offer["id"],offer["source_id"]
        if (type(oid) is not str or not re.fullmatch(r"OF-[A-Z0-9]{1,8}",oid) or
            oid in seen_id or type(src) is not str or
            not re.fullmatch(r"DOC-[A-Z0-9]{1,8}",src) or src in seen_source):
            raise ComparisonRejected("Duplicate or invalid evidence ID")
        seen_id.add(oid);seen_source.add(src)
        if (type(offer["supplier"]) is not str or
            not 3 <= len(offer["supplier"]) <= 120 or
            type(offer["note"]) is not str or
            not 5 <= len(offer["note"]) <= 500):
            raise ComparisonRejected("Invalid supplier/note")
        price=_cents(offer["unit_price_cents"])
        shipping=_cents(offer["shipping_cents"])
        w=offer["warranty_months"]; days=offer["delivery_days"]
        if (type(w) is not int or not 0 <= w <= 120 or
            type(days) is not int or not 1 <= days <= 120):
            raise ComparisonRejected("Invalid offer conditions")
        total=units*price+shipping
        causes=[]
        if total>budget:causes.append("budget")
        if w<warranty:causes.append("warranty")
        if days>delivery:causes.append("delivery")
        scores.append({
            "id":oid,"supplier":offer["supplier"],"source_id":src,
            "total_cents":total,"warranty_months":w,
            "delivery_days":days,"eligible":not causes,"reasons":causes,
        })
    eligible=sorted((o for o in scores if o["eligible"]),
                    key=lambda x:(x["total_cents"],x["delivery_days"],
                                  -x["warranty_months"],x["id"]))
    if len(eligible)<2:
        raise ComparisonRejected("Need at least two eligible offers to compare")
    return {
        "case_id":doc["case_id"],
        "source_sha256":sha256(source).hexdigest(),
        "requirements":req,
        "offers":sorted(scores,key=lambda x:x["id"]),
        "winner_id":eligible[0]["id"],
        "alternative_id":eligible[1]["id"],
        "winner_source":eligible[0]["source_id"],
        "alternative_source":eligible[1]["source_id"],
        "disclaimer":doc["disclaimer"],
    }
