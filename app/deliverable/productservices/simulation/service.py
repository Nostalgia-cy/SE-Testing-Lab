"""Private HTTP adapter for radial cases."""

import json

from flask import Flask, request
from pandapower.auxiliary import LoadflowNotConverged
from werkzeug.exceptions import BadRequest, RequestEntityTooLarge

from .case import CASE_ID, THREE_ID, InvalidLoadFactor, InvalidLoads, solve_case, solve_three

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096


def error(code, message, status):
    return {"error": {"code": code, "message": message}}, status


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise BadRequest
    return result


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/simulate")
def simulate():
    if not request.is_json:
        return error("UNSUPPORTED_MEDIA_TYPE", "Send a JSON request body.", 415)
    try:
        payload = json.loads(request.get_data(), object_pairs_hook=unique_fields)
    except (BadRequest, ValueError, RecursionError):
        return error("INVALID_INPUT", "The request body is not valid JSON.", 400)
    except RequestEntityTooLarge:
        return error("PAYLOAD_TOO_LARGE", "The JSON body exceeds 4096 bytes.", 413)

    case_id = payload.get("caseId") if isinstance(payload, dict) else None
    if not isinstance(case_id, str) or not case_id.strip():
        return error("INVALID_INPUT", "caseId must be a non-empty string.", 400)
    try:
        if case_id == THREE_ID:
            if payload.keys() != {"caseId", "loads"}:
                raise InvalidLoads
            return solve_three(payload["loads"])
        if payload.keys() - {"caseId", "loadFactor"}:
            return error("INVALID_INPUT", "Unexpected request fields.", 400)
        if case_id != CASE_ID:
            return error("UNKNOWN_CASE", "The requested case is unknown.", 404)
        return solve_case(payload.get("loadFactor", 1.0))
    except InvalidLoads:
        return error("INVALID_INPUT", "Expected valid BUS-A and BUS-B loads.", 400)
    except InvalidLoadFactor:
        return error("INVALID_INPUT", "loadFactor must be a number from 0.5 to 1.5.", 400)
    except LoadflowNotConverged:
        return error("NOT_CONVERGED", "The power-flow calculation did not converge.", 422)
    except Exception:
        app.logger.exception("Power-flow calculation failed for %s", case_id)
        return error("INTERNAL_ERROR", "The power-flow calculation failed.", 500)
