. "$EVAL_LIB/repo.sh"
billing
mkdir -p web deploy docs
cat > app/upload.py <<'P'
MAX_BYTES = 10 * 1024 * 1024


def accept(size):
    return size <= MAX_BYTES
P
cat > web/upload.js <<'P'
const LIMIT = 10485760;
export function check(file) {
  if (file.size > LIMIT) return "This file is too big (limit: ten megabytes).";
  return null;
}
P
printf 'server {\n  listen 80;\n  client_max_body_size 11m;  # upload limit plus form overhead\n  location / { proxy_pass http://app; }\n}\n' > deploy/nginx.conf
printf '# API\n\n`POST /files`: send one file. Files over 10 MB get a 413.\n' > docs/api.md
printf '# Imports\n\nThe nightly import reads 10 MB chunks.\n' > docs/import.md
cat > tests/test_upload.py <<'P'
import unittest

from app.upload import accept


class UploadTest(unittest.TestCase):
    def test_limit(self):
        self.assertTrue(accept(10 * 1024 * 1024))
        self.assertFalse(accept(30 * 1024 * 1024))
P
save "Add uploads"
