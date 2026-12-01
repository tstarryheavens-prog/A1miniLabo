// Mirror this Pages project to the EmDash Worker site so that
// a1minilabo.pages.dev serves the real site (registered with AdSense).
// Pages _redirects cannot proxy external domains, hence this Function.
const ORIGIN = "https://a1minilabo.3dprintononon.workers.dev";

export async function onRequest(context) {
  const url = new URL(context.request.url);
  const target = ORIGIN + url.pathname + url.search;
  const init = {
    method: context.request.method,
    headers: context.request.headers,
    redirect: "manual",
  };
  if (context.request.method !== "GET" && context.request.method !== "HEAD") {
    init.body = context.request.body;
  }
  return fetch(target, init);
}
