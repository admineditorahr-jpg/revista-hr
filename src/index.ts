export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const pathname = url.pathname;
    if (pathname === '/' || pathname === '/index.html') {
      const htmlData = await env.ASSETS.get('index.html');
      if (htmlData) {
        return new Response(htmlData, {
          headers: { 'Content-Type': 'text/html; charset=utf-8' }
        });
      }
    }
    if (pathname.startsWith('/jpg/')) {
      const assetData = await env.ASSETS.get(pathname.substring(1));
      if (assetData) {
        return new Response(assetData, {
          headers: {
            'Content-Type': 'image/jpeg',
            'Cache-Control': 'public, max-age=86400'
          }
        });
      }
    }
    if (pathname === '/api/save' && request.method === 'POST') {
      const data = await request.json();
      const key = data.key || 'default-key';
      const value = JSON.stringify(data.value);
      await env.KV.put(key, value);
      return new Response(JSON.stringify({
        success: true,
        message: 'Dados salvos'
      }), {
        headers: { 'Content-Type': 'application/json' }
      });
    }
    if (pathname === '/api/get' && request.method === 'GET') {
      const key = new URL(request.url).searchParams.get('key') || 'default-key';
      const value = await env.KV.get(key);
      return new Response(JSON.stringify({
        key: key,
        value: value ? JSON.parse(value) : null
      }), {
        headers: { 'Content-Type': 'application/json' }
      });
    }
    if (pathname === '/api/list' && request.method === 'GET') {
      const allKeys = await env.KV.list();
      return new Response(JSON.stringify({
        keys: allKeys.keys
      }), {
        headers: { 'Content-Type': 'application/json' }
      });
    }
    if (pathname === '/api/delete' && request.method === 'DELETE') {
      const key = new URL(request.url).searchParams.get('key') || 'default-key';
      await env.KV.delete(key);
      return new Response(JSON.stringify({
        success: true,
        message: 'Deletado'
      }), {
        headers: { 'Content-Type': 'application/json' }
      });
    }
    return new Response('Not Found', { status: 404 });
  }
};
