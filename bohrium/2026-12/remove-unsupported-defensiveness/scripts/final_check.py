"""Check the actual case result and optional reviewed evidence without changing them."""

import argparse
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
from zipfile import BadZipFile, ZipFile
import zlib


TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: type(v) is bool,
    "integer": lambda v: type(v) is int or (type(v) is float and v.is_integer())
    or (isinstance(v, Decimal) and v.is_finite() and v == v.to_integral_value()),
    "number": lambda v: type(v) in (int, float, Decimal),
    "null": lambda v: v is None,
}


def invalid_constant(value):
    raise ValueError(f"Not a JSON constant: {value}")


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Repeated JSON key: {key}")
        result[key] = value
    return result


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"),
                          parse_constant=invalid_constant, parse_float=Decimal,
                          object_pairs_hook=no_duplicate_keys)
    except InvalidOperation as exc:
        raise ValueError("A JSON number exceeds the decimal exponent range") from exc


def same(a, b):
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return a == b


def shape(contract):
    if isinstance(contract, dict):
        if any(key in contract for key in ("properties", "$schema", "$ref", "required", "allOf", "anyOf", "oneOf")):
            return contract
        if isinstance(contract.get("fields"), list):
            contract = contract["fields"]
        elif contract and all(isinstance(v, str) and v in TYPES for v in contract.values()):
            return {"required": list(contract), "properties": {k:{"type":v} for k,v in contract.items()}}
        else:
            return None
    if isinstance(contract, list) and contract:
        if all(isinstance(k, str) and re.fullmatch(r"[\w.-]+", k) for k in contract):
            return {"required": contract}
        if all(isinstance(row, dict) and isinstance(row.get("name"), str) for row in contract):
            return {"properties": {row["name"]:{"type":row["type"]} for row in contract
                                   if isinstance(row.get("type"), str) and row["type"] in TYPES},
                    "required": [row["name"] for row in contract if row.get("required") is True]}
    return None


def key_path(at, key):
    return at + "[" + json.dumps(key, ensure_ascii=False) + "]"


def check_schema(value, schema, at, errors, manual):
    if schema is False:
        errors.append(f"{at}: a false schema rejects this value")
        return
    if schema is True:
        return
    if not isinstance(schema, dict):
        manual.append(f"{at}: review an unrecognized schema node")
        return
    ignored = set(schema) & {
        "$ref", "$dynamicRef", "patternProperties", "propertyNames", "not", "if", "then", "else",
        "contains", "prefixItems", "dependentRequired", "dependentSchemas", "dependencies",
        "unevaluatedProperties", "unevaluatedItems", "multipleOf", "format",
    }
    if ignored:
        manual.append(f"{at}: review unsupported schema rules {', '.join(sorted(ignored))}")
    types = schema.get("type")
    if isinstance(types, str):
        types = [types]
    if isinstance(types, list) and types and all(isinstance(t, str) and t in TYPES for t in types):
        if not any(TYPES[t](value) for t in types):
            errors.append(f"{at}: expected {' or '.join(types)}")
            return
    if isinstance(schema.get("enum"), list) and not any(same(value, item) for item in schema["enum"]):
        errors.append(f"{at}: outside the allowed values")
    if "const" in schema and not same(value, schema["const"]):
        errors.append(f"{at}: does not match the required constant")
    for keyword in ("allOf", "anyOf", "oneOf"):
        branches = schema.get(keyword)
        if isinstance(branches, list):
            outcomes = []
            for branch in branches:
                branch_errors, branch_manual = [], []
                check_schema(value, branch, at, branch_errors, branch_manual)
                if keyword == "allOf":
                    errors.extend(branch_errors)
                manual.extend(branch_manual)
                outcomes.append((branch_errors, branch_manual))
            if keyword == "anyOf" and not any(not problems for problems, _ in outcomes):
                errors.append(f"{at}: no anyOf branch passed")
            if keyword == "oneOf":
                definite = sum(not problems and not unresolved for problems, unresolved in outcomes)
                possible = sum(not problems for problems, _ in outcomes)
                if definite > 1 or possible == 0:
                    errors.append(f"{at}: oneOf cannot have exactly one matching branch")
                elif definite != 1 or possible != 1:
                    manual.append(f"{at}: verify exact oneOf branch count manually")
    if isinstance(value, dict):
        properties = schema.get("properties", {})
        if not isinstance(properties, dict):
            properties = {}
        for key in schema.get("required", []) if isinstance(schema.get("required"), list) else []:
            if isinstance(key, str) and key not in value:
                errors.append(f"{key_path(at, key)}: required field missing")
        for key, item in value.items():
            if key in properties:
                check_schema(item, properties[key], key_path(at, key), errors, manual)
            elif "additionalProperties" in schema and "patternProperties" not in schema:
                check_schema(item, schema["additionalProperties"], key_path(at, key), errors, manual)
    elif isinstance(value, list):
        if "items" in schema and "prefixItems" not in schema and isinstance(schema["items"], (dict, bool)):
            for index, item in enumerate(value):
                check_schema(item, schema["items"], f"{at}[{index}]", errors, manual)
        if schema.get("uniqueItems") is True:
            identities = set()
            for item in value:
                ident = equality_key(item)
                if ident in identities:
                    errors.append(f"{at}: duplicate array item")
                    break
                identities.add(ident)
        check_bounds(len(value), schema, "minItems", "maxItems", at, errors)
    elif isinstance(value, str):
        check_bounds(len(value), schema, "minLength", "maxLength", at, errors)
        if isinstance(schema.get("pattern"), str):
            try:
                if not re.search(schema["pattern"], value):
                    errors.append(f"{at}: string fails the contract pattern")
            except re.error:
                manual.append(f"{at}: pattern needs a compatible regular expression engine")
    elif TYPES["number"](value):
        check_bounds(value, schema, "minimum", "maximum", at, errors)
        for keyword, fails in (("exclusiveMinimum", lambda limit: value <= limit),
                               ("exclusiveMaximum", lambda limit: value >= limit)):
            if TYPES["number"](schema.get(keyword)) and fails(schema[keyword]):
                errors.append(f"{at}: fails {keyword}")


def equality_key(value):
    if isinstance(value, dict):
        return "object", tuple((k, equality_key(v)) for k, v in sorted(value.items()))
    if isinstance(value, list):
        return "array", tuple(map(equality_key, value))
    if TYPES["number"](value):
        return "number", value
    return type(value).__name__, value


def check_bounds(value, schema, lo, hi, at, errors):
    if TYPES["number"](schema.get(lo)) and value < schema[lo]:
        errors.append(f"{at}: below {lo}")
    if TYPES["number"](schema.get(hi)) and value > schema[hi]:
        errors.append(f"{at}: above {hi}")


def safe_path(root, value):
    source = Path(value)
    if source.is_absolute() or source.drive:
        raise ValueError("expected a relative path")
    path = (root / source).resolve()
    if not path.is_relative_to(root) or path == root:
        raise ValueError("path escapes its declared root")
    return path


def text_at(path, selector):
    data = path.read_text(encoding="utf-8-sig")
    if "line_start" in selector or "line_end" in selector:
        first, last = selector.get("line_start"), selector.get("line_end")
        lines = data.splitlines()
        if type(first) is not int or type(last) is not int or not 1 <= first <= last <= len(lines):
            raise ValueError("line locator is outside the actual source")
        return "\n".join(lines[first-1:last])
    return data


def check_pdf(path):
    size = path.stat().st_size
    with path.open("rb") as stream:
        if not stream.read(8).startswith(b"%PDF-"):
            raise ValueError("missing PDF header")
        stream.seek(max(0, size - 4096))
        tail = stream.read()
        offsets = re.findall(rb"startxref\s+(\d+)\s+%%EOF", tail)
        if not offsets or int(offsets[-1]) >= size:
            raise ValueError("missing or invalid PDF cross-reference offset")
        stream.seek(int(offsets[-1]))
        target = stream.read(4096).lstrip()
        table = re.match(rb"xref\s+\d+\s+\d+\b", target)
        xref_object = re.match(rb"\d+\s+\d+\s+obj\b", target)
        xref_type = re.search(rb"/Type\s*/XRef\b", target.split(b"stream", 1)[0])
        if not table and not (xref_object and xref_type):
            raise ValueError("PDF cross-reference offset does not point to an xref table or stream")


def check_png(path):
    size = path.stat().st_size
    with path.open("rb") as stream:
        if stream.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError("missing PNG signature")
        first = True
        image_data = False
        while stream.tell() < size:
            header = stream.read(8)
            if len(header) != 8:
                raise ValueError("truncated PNG chunk header")
            length, tag = struct.unpack(">I4s", header)
            if length + 4 > size - stream.tell():
                raise ValueError("truncated PNG chunk payload")
            if first and (tag != b"IHDR" or length != 13):
                raise ValueError("missing or invalid PNG IHDR")
            if tag == b"IHDR" and not first:
                raise ValueError("PNG repeats the IHDR")
            prefix = b""
            if first:
                prefix = stream.read(13)
                if len(prefix) != 13:
                    raise ValueError("truncated PNG IHDR")
                if min(struct.unpack(">II", prefix[:8])) == 0:
                    raise ValueError("PNG has a zero dimension")
            crc = zlib.crc32(prefix, zlib.crc32(tag))
            remaining = length - len(prefix)
            while remaining:
                data = stream.read(min(65536, remaining))
                if not data:
                    raise ValueError("truncated PNG chunk payload")
                crc = zlib.crc32(data, crc)
                remaining -= len(data)
            raw_crc = stream.read(4)
            if len(raw_crc) != 4:
                raise ValueError("missing PNG chunk CRC")
            if crc != struct.unpack(">I", raw_crc)[0]:
                raise ValueError("PNG chunk failed its CRC")
            first = False
            if tag == b"IDAT" and length:
                image_data = True
            if tag == b"IEND":
                if length or not image_data:
                    raise ValueError("PNG is missing image data or has an invalid IEND")
                return
        raise ValueError("PNG is missing IEND")


def artifact(path, item):
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError("required file is missing or empty")
    mode = item.get("format")
    if mode == "json":
        load_json(path)
    elif mode == "pdf":
        check_pdf(path)
    elif mode == "png":
        check_png(path)
    elif mode in ("zip", "pptx", "docx", "xlsx"):
        office_parts = {"pptx":"ppt/presentation.xml", "docx":"word/document.xml", "xlsx":"xl/workbook.xml"}
        try:
            with ZipFile(path) as archive:
                names = set(archive.namelist())
                if not names or archive.testzip() is not None:
                    raise ValueError("ZIP has no members or a failed CRC")
                if mode in office_parts and not {"[Content_Types].xml", office_parts[mode]} <= names:
                    raise ValueError(f"{mode} is missing its required native parts")
        except (BadZipFile, RuntimeError) as exc:
            raise ValueError("ZIP could not be read and verified") from exc
    elif mode in (None, "text"):
        if mode == "text":
            with path.open(encoding="utf-8-sig") as stream:
                while stream.read(65536):
                    pass
    else:
        raise ValueError(f"unsupported artifact format {mode!r}")
    if item.get("sha256"):
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != item["sha256"].lower():
            raise ValueError("SHA-256 does not match the expected version")


def verify_plan(plan, src, out, errors):
    passed = 0
    for kind, check in (("artifacts", artifact), ("anchors", check_anchor)):
        items = plan.get(kind, [])
        if not isinstance(items, list):
            errors.append(f"checks.{kind}: expected a list")
            continue
        for i, item in enumerate(items, 1):
            label = f"checks.{kind}[{i}]"
            try:
                if not isinstance(item, dict):
                    raise ValueError("expected an object")
                domain = item.get("root", "output" if kind == "artifacts" else "input")
                if domain not in ("input", "output"):
                    raise ValueError("root must be input or output")
                check(safe_path(src if domain == "input" else out, item["path"]), item)
                passed += 1
            except (OSError, ValueError, KeyError, TypeError) as exc:
                errors.append(f"{label}: {exc}")
    return passed


def check_anchor(path, item):
    quote = " ".join(item["quote"].split())
    if not quote or quote not in " ".join(text_at(path, item).split()):
        raise ValueError("quoted text does not match the declared source span")


def audit(case, result, checks, src, out):
    errors, manual = [], []
    if not isinstance(case, dict) or not isinstance(result, dict):
        return {"status":"fail", "errors":["case and result must be JSON objects"],
                "manual_checks":manual, "verified_artifacts_or_anchors":0}
    if "case_id" not in case:
        manual.append("Read the case identifier from the actual task if the manifest does not declare it.")
    elif "case_id" not in result or not same(case["case_id"], result["case_id"]):
        errors.append("result.case_id does not match the original manifest")
    schema = shape(case.get("output_contract"))
    if schema is None:
        manual.append("Review the original output contract to establish its required fields.")
    else:
        check_schema(result, schema, "result", errors, manual)
    passed = verify_plan(checks, src, out, errors) if checks is not None else 0
    return {"status":"fail" if errors else "review" if manual else "pass",
            "errors":list(dict.fromkeys(errors)),"manual_checks":list(dict.fromkeys(manual)),
            "verified_artifacts_or_anchors":passed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, type=Path)
    parser.add_argument("--result", required=True, type=Path)
    parser.add_argument("--input-root", type=Path)
    parser.add_argument("--output-root", type=Path)
    parser.add_argument("--checks", type=Path)
    args = parser.parse_args()
    src = (args.input_root or args.case.parent).resolve()
    out = (args.output_root or args.result.parent).resolve()
    try:
        report = audit(load_json(args.case), load_json(args.result), load_json(args.checks) if args.checks else None, src, out)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        report = {"status":"fail", "errors":[str(exc)], "manual_checks":[], "verified_artifacts_or_anchors":0}
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 2 if report["status"] == "fail" else 0


if __name__ == "__main__":
    raise SystemExit(main())
