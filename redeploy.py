#!/usr/bin/env python3
"""SRE Daily Study を Cloudflare Workers へ再デプロイする。

quizzes.js などに新しい日を追加したら実行する。
Cloudflare コネクタ (OAuth) 経由で Worker 'sre-study' を更新する。
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

ACCOUNT_ID = "702f7824f1af00ba961786e5efea7501"
HERE = Path(__file__).parent

WORKER_TEMPLATE = """
const FILES = {
  "/index.html": { ct: "text/html;charset=utf-8", b64: "%s" },
  "/quizzes.js": { ct: "application/javascript;charset=utf-8", b64: "%s" },
  "/README.md": { ct: "text/markdown;charset=utf-8", b64: "%s" },
  "/CURRICULUM.md": { ct: "text/markdown;charset=utf-8", b64: "%s" }
};
const cache = {};
function body(path) {
  if (!cache[path]) {
    const bin = atob(FILES[path].b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    cache[path] = new TextDecoder().decode(bytes);
  }
  return cache[path];
}
export default {
  async fetch(request) {
    const url = new URL(request.url);
    const p = url.pathname === "/" ? "/index.html" : url.pathname;
    const f = FILES[p];
    if (!f) return new Response("Not Found", { status: 404 });
    return new Response(body(p), { headers: { "content-type": f.ct, "cache-control": "no-cache" } });
  }
};
"""


def b64(name: str) -> str:
    return base64.b64encode((HERE / name).read_bytes()).decode()


def main() -> int:
    worker = WORKER_TEMPLATE % (
        b64("index.html"),
        b64("quizzes.js"),
        b64("README.md"),
        b64("CURRICULUM.md"),
    )
    code = (
        """
async () => {
  const workerCode = WORKER;
  const metadata = { main_module: "worker.js", compatibility_date: "2026-12-01" };
  const form = new FormData();
  form.append("metadata", new Blob([JSON.stringify(metadata)], { type: "application/json" }));
  form.append("worker.js", new Blob([workerCode], { type: "application/javascript+module" }), "worker.js");
  const put = await cloudflare.request({ method: "PUT", path: `/accounts/${accountId}/workers/scripts/sre-study`, body: form });
  return { deployed: !!put.success };
}
""".replace("WORKER", json.dumps(worker))
    )
    args = {"account_id": ACCOUNT_ID, "code": code}
    proc = subprocess.run(
        ["/opt/hatch/bin/cloudflare", "execute", "--arguments-json", json.dumps(args)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    print(proc.stdout[-500:])
    if proc.returncode != 0:
        print(proc.stderr[-500:], file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
