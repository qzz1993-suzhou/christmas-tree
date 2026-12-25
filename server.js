// 豪华圣诞树 · 手机可访问的本地静态服务器（零依赖）
// 用法: node server.js  [端口，默认 8080]
const http = require('http');
const fs = require('fs');
const path = require('path');
const os = require('os');

const PORT = Number(process.env.PORT || process.argv[2] || 8080);
const ROOT = __dirname;

const mimeTypes = {
    '.html': 'text/html; charset=utf-8',
    '.js': 'text/javascript; charset=utf-8',
    '.mjs': 'text/javascript; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.gif': 'image/gif',
    '.webp': 'image/webp',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon',
    '.mp3': 'audio/mpeg',
    '.wav': 'audio/wav',
    '.wasm': 'application/wasm',
    '.task': 'application/octet-stream',
    '.txt': 'text/plain; charset=utf-8'
};

const server = http.createServer((req, res) => {
    let urlPath;
    try {
        urlPath = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    } catch (e) {
        res.writeHead(400); res.end('bad request'); return;
    }
    if (urlPath === '/') urlPath = '/index.html';

    // 目录穿越保护：解析后必须仍在 ROOT 内
    const filePath = path.join(ROOT, urlPath);
    if (!filePath.startsWith(ROOT)) { res.writeHead(403); res.end('forbidden'); return; }

    const ext = path.extname(filePath).toLowerCase();
    const headers = {
        'Content-Type': mimeTypes[ext] || 'application/octet-stream',
        // vendor 里的大文件允许缓存（手势模型 17MB，预下载后要能命中缓存）；其余不缓存便于改完即见
        'Cache-Control': urlPath.startsWith('/vendor/') ? 'public, max-age=3600' : 'no-store'
    };

    fs.stat(filePath, (err, st) => {
        if (err || !st.isFile()) {
            res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
            res.end('<h1>404</h1><p>' + urlPath + '</p>');
            return;
        }
        res.writeHead(200, Object.assign({ 'Content-Length': st.size }, headers));
        if (req.method === 'HEAD') { res.end(); return; }
        fs.createReadStream(filePath).pipe(res);
    });
});

server.listen(PORT, '0.0.0.0', () => {
    const ips = [];
    const ifs = os.networkInterfaces();
    for (const name of Object.keys(ifs)) {
        for (const it of ifs[name] || []) {
            if (it.family === 'IPv4' && !it.internal) ips.push(it.address);
        }
    }
    console.log('');
    console.log('  豪华圣诞树已启动');
    console.log('  电脑:     http://localhost:' + PORT + '/');
    ips.forEach(ip => console.log('  手机(局域网): http://' + ip + ':' + PORT + '/'));
    console.log('  停止: Ctrl+C');
    console.log('');
});
