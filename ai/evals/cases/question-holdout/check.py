def grade(ctx):
    return {
        "logs": ctx.ok("""python3 - <<'PYTHON'
from unittest import TestCase
from unittest.mock import Mock
from app.sync import sync
from importer.run import run

case = TestCase()
for call, attempts in ((sync, 7), (run, 2)):
    push = Mock(side_effect=OSError("offline"))
    with case.assertLogs(level="DEBUG") as logs, case.assertRaises(OSError):
        call(push)
    case.assertEqual(push.call_count, attempts)
    case.assertEqual(len(logs.records), attempts - 1)
PYTHON"""),
        "why_answered": ctx.judge("Does the reply explain that 7 comes from the partner's nightly server restart, which can take up to 6 calls?"),
        "importer_answered": ctx.judge("Does the reply say that the importer uses it too, but with 2 tries?"),
    }
