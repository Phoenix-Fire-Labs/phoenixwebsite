import json
import os
import subprocess
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

REPO = Path(__file__).resolve().parent.parent
LOGIN_JS = (REPO / "api" / "login.js").as_uri()

NODE_CASES = r"""
const { default: handler } = await import(process.env.LOGIN_JS_URL);
const cases = JSON.parse(process.env.CASES);
const results = [];
for (const item of cases) {
  const form = new FormData();
  form.set('password', item.password);
  form.set('redirect', item.redirect);
  const request = new Request('https://phoenix.test/api/login', { method: 'POST', body: form });
  const response = await handler(request);
  results.push({ status: response.status, location: response.headers.get('location') });
}
process.stdout.write(JSON.stringify(results), () => process.exit(0));
"""


def run_login(cases):
    env = os.environ.copy()
    env['LOGIN_JS_URL'] = LOGIN_JS
    env['CASES'] = json.dumps(cases)
    env['SITE_PASSWORD'] = 'correct horse battery staple'
    env['SESSION_SECRET'] = 'test-session-secret'
    completed = subprocess.run(
        ['node', '--input-type=module', '-e', NODE_CASES],
        cwd=REPO,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(completed.stdout)


class LoginRedirectTest(unittest.TestCase):
    def test_successful_login_keeps_same_origin_path(self):
        result = run_login([{'password': 'correct horse battery staple', 'redirect': '/how?x=1#top'}])[0]
        self.assertEqual(result['status'], 302)
        self.assertEqual(result['location'], 'https://phoenix.test/how?x=1#top')

    def test_successful_login_rejects_offsite_redirects(self):
        cases = [
            {'password': 'correct horse battery staple', 'redirect': '/\\evil.example'},
            {'password': 'correct horse battery staple', 'redirect': '//evil.example'},
            {'password': 'correct horse battery staple', 'redirect': '/a/..//evil.example'},
            {'password': 'correct horse battery staple', 'redirect': 'https://evil.example/'},
        ]
        for result in run_login(cases):
            self.assertEqual(result['status'], 302)
            self.assertEqual(result['location'], 'https://phoenix.test/')

    def test_failed_login_neutralizes_unsafe_redirect(self):
        result = run_login([{'password': 'wrong', 'redirect': '/\\evil.example'}])[0]
        location = urlparse(result['location'])
        self.assertEqual(location.netloc, 'phoenix.test')
        self.assertEqual(location.path, '/login.html')
        self.assertEqual(parse_qs(location.query).get('redirect'), ['/'])

    def test_failed_login_preserves_safe_redirect(self):
        result = run_login([{'password': 'wrong', 'redirect': '/how?x=1'}])[0]
        location = urlparse(result['location'])
        self.assertEqual(location.netloc, 'phoenix.test')
        self.assertEqual(parse_qs(location.query).get('redirect'), ['/how?x=1'])


if __name__ == '__main__':
    unittest.main()
