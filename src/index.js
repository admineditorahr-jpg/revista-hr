export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const pathname = url.pathname;

    // Servir index.html na raiz
    if (pathname === '/' || pathname === '/index.html') {
      const htmlData = await env.ASSETS.get('index.html');
      if (htmlData) {
        return new Response(htmlData, {
          headers: { 'Content-Type': 'text/html; charset=utf-8' }
        });
      }
    }

    // Servir jpg/
    const assetData = await env.ASSETS.get(pathname.substring(1));
    if (assetData) {
      return new Response(assetData, {
        headers: {
          'Content-Type': 'image/jpeg',
          'Cache-Control': 'public, max-age=86400'
        }
      });
    }

    return new Response('Not Found', { status: 404 });
  }
};
