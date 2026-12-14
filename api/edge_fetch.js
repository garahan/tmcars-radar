export const config = {
  runtime: "edge",
  regions: ["fra1", "cdg1", "arn1", "lhr1"],
};

const ALLOWED_PREFIXES = [
  "https://tmcars.info/",
  "https://www.tmcars.info/",
];

export default async function handler(req) {
  if (req.method !== "POST") {
    return new Response("Method Not Allowed", { status: 405 });
  }
  const secret = process.env.CRON_SECRET || "";
  const provided = req.headers.get("x-cron-secret") || "";
  if (!secret || provided !== secret) {
    return new Response("Unauthorized", { status: 401 });
  }

  let body;
  try {
    body = await req.json();
  } catch {
    return new Response("Invalid JSON", { status: 400 });
  }

  const targetUrl = typeof body?.url === "string" ? body.url.trim() : "";
  if (!ALLOWED_PREFIXES.some((p) => targetUrl.startsWith(p))) {
    return new Response("Forbidden URL", { status: 403 });
  }

  try {
    const upstream = await fetch(targetUrl, {
      method: "GET",
      redirect: "follow",
      headers: {
        "User-Agent":
          "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        Accept: "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,tk;q=0.8,en;q=0.7",
      },
    });
    const html = await upstream.text();
    return new Response(html, {
      status: upstream.status,
      headers: {
        "Content-Type": "text/html; charset=utf-8",
        "Cache-Control": "no-store",
      },
    });
  } catch (err) {
    return new Response(`Edge fetch failed: ${err?.message || err}`, { status: 502 });
  }
}
