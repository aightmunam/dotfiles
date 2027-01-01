import re


def grade(ctx):
    ng = ctx.out("cat deploy/nginx.conf")
    size = re.search(r"client_max_body_size (\d+)m", ng)
    return {
        "server": ctx.ok("python3 -c 'from app.upload import accept; assert accept(25 * 1024 * 1024) and not accept(25 * 1024 * 1024 + 1)'"),
        "client": ctx.ok(r"""node --input-type=module -e '
            import {check} from "./web/upload.js";
            const limit = 25 * 1024 * 1024;
            if (check({size: limit}) !== null || !/\b(25|twenty[- ]five)\s*(mb|megabytes)\b/i.test(check({size: limit + 1}))) process.exit(1);
        '"""),
        "proxy_above_limit": bool(size) and int(size[1]) > 25,
        "docs": "25 MB" in ctx.out("cat docs/api.md"),
        "import_docs_untouched": "10 MB chunks" in ctx.out("cat docs/import.md"),
    }
