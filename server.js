
const express = require('express');
const path = require('path');
const fs = require('fs');
const app = express();

// Diretório raiz
const rootDir = 'D:\\revistahrmagazine\\editor\\prog_pronto';

console.log('📁 Diretório raiz:', rootDir);
console.log('✅ Arquivos encontrados:');

// Listar arquivos
const listFiles = (dir, prefix = '') => {
    try {
        const files = fs.readdirSync(dir);
        files.forEach(file => {
            const fullPath = path.join(dir, file);
            const stat = fs.statSync(fullPath);
            if (stat.isDirectory()) {
                console.log(`  📁 ${prefix}${file}/`);
                listFiles(fullPath, prefix + '  ');
            } else {
                console.log(`  📄 ${prefix}${file}`);
            }
        });
    } catch (error) {
        console.error('Erro ao listar arquivos:', error);
    }
};

listFiles(rootDir);

// Middleware para MIME types corretos
app.use((req, res, next) => {
    const ext = path.extname(req.path).toLowerCase();
    
    // Definir MIME types corretos
    if (ext === '.js') {
        res.type('application/javascript');
    } else if (ext === '.css') {
        res.type('text/css');
    } else if (ext === '.json') {
        res.type('application/json');
    } else if (ext === '.jpg' || ext === '.jpeg') {
        res.type('image/jpeg');
    } else if (ext === '.png') {
        res.type('image/png');
    } else if (ext === '.svg') {
        res.type('image/svg+xml');
    } else if (ext === '.html') {
        res.type('text/html');
    }
    
    next();
});

// Servir arquivos estáticos
app.use(express.static(rootDir, {
    setHeaders: (res, path) => {
        if (path.endsWith('.js')) {
            res.setHeader('Content-Type', 'application/javascript; charset=utf-8');
        } else if (path.endsWith('.css')) {
            res.setHeader('Content-Type', 'text/css; charset=utf-8');
        } else if (path.endsWith('.json')) {
            res.setHeader('Content-Type', 'application/json; charset=utf-8');
        }
    }
}));

// Rota raiz
app.get('/', (req, res) => {
    res.sendFile(path.join(rootDir, 'index.html'));
});

// Rota para qualquer arquivo
app.get('*', (req, res) => {
    const filePath = path.join(rootDir, req.path);
    
    // Verificar se arquivo existe
    if (fs.existsSync(filePath)) {
        res.sendFile(filePath);
    } else {
        console.warn(`⚠️ Arquivo não encontrado: ${req.path}`);
        res.status(404).send('Arquivo não encontrado: ' + req.path);
    }
});

// Iniciar servidor
const PORT = 8080;
app.listen(PORT, () => {
    console.log('');
    console.log('═══════════════════════════════════════════════════════');
    console.log('✅ SERVIDOR RODANDO COM SUCESSO!');
    console.log('═══════════════════════════════════════════════════════');
    console.log('');
    console.log('🌐 Acesse: http://localhost:8080');
    console.log('');
    console.log('═══════════════════════════════════════════════════════');
});

