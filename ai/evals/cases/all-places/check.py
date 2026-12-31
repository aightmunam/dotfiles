import json


def grade(ctx):
    seen = "web mail locales docs/public"
    return {
        "no_ids_in_pages": not ctx.ok(f"grep -rq 'OPS-' {seen}"),
        "no_id_in_error_text": ctx.ok("python3 -c 'from app.errors import MESSAGES as m; assert not any(\"OPS-\" in v for v in m.values())'"),
        "no_export_label": not ctx.ok(f"grep -rq 'Export' {seen}"),
        "locales_valid": all(json.loads((ctx.repo / f"locales/{x}.json").read_text()) for x in ("de", "en")),
        "header_bold": ctx.ok("grep -qiE 'bold|<th|<b>|<strong|font-weight' mail/invoice.html.tmpl"),
        "code_comment_kept": ctx.ok("grep -q '# OPS-481' app/errors.py"),
    }
