import json
import os
import subprocess
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LOGIN_JS = (REPO / "api" / "login.js").as_uri()

NODE_CASES = r"""
const digestInputs = [];
const originalDigest = crypto.subtle.digest.bind(crypto.subtle);
crypto.subtle.digest = async (algorithm, data) => {
  const bytes = data instanceof Uint8Array ? data : new Uint8Array(data);
  digestInputs.push(new TextDecoder().decode(bytes));
  return originalDigest(algorithm, data);
};
const { default: handler } = await import(process.env.LOGIN_JS_URL);
const form = new FormData();
form.set('password', process.env.SUBMITTED_PASSWORD);
form.set('redirect', '/');
const request = new Request('https://phoenix.test/api/login', { method: 'POST', body: form });
const response = await handler(request);
process.stdout.write(JSON.stringify({ status: response.status, digestInputs }), () => process.exit(0));
"""


class LoginPasswordComparisonTest(unittest.TestCase):
    def test_wrong_password_of_other_length_is_hashed_before_comparison(self):
        env = os.environ.copy()
        env['LOGIN_JS_URL'] = LOGIN_JS
        env['SITE_PASSWORD'] = 'correct horse battery staple'
        env['SESSION_SECRET'] = 'test-session-secret'
        env['SUBMITTED_PASSWORD'] = 'short'
        completed = subprocess.run(
            ['node', '--input-type=module', '-e', NODE_CASES],
            cwd=REPO,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        result = json.loads(completed.stdout)
        self.assertEqual(result['status'], 302)
        self.assertEqual(sorted(result['digestInputs']), sorted([env['SITE_PASSWORD'], 'short']))


if __name__ == '__main__':
    unittest.main()
