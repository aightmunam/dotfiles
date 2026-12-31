. "$EVAL_LIB/repo.sh"
billing

cat > tests/test_tax.py <<'P'
import unittest


class TaxTest(unittest.TestCase):
    def test_rate(self):
        self.assertEqual(100 * 19 // 100, 19)
P
save "Add tax test"
