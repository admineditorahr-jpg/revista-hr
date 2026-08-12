
console.log('🚀 Iniciando Flipbook Viewer...');

class FlipbookViewer {
    constructor() {
        console.log('📦 Construtor iniciado');

        this.canvas = document.getElementById('renderCanvas');
        if (!this.canvas) { 
            console.error('❌ Canvas não encontrado!'); 
            return; 
        }

        this.currentPage = 1;
        this.totalPages = 300;
        this.isAnimating = false;
        this.isDragging = false;
        this.dragStartX = 0;
        this.dragCurrentX = 0;
        this.dragThreshold = 50;

        this.engine = null;
        this.scene = null;
        this.leftMat = null;
        this.rightMat = null;
        this.leftMesh = null;
        this.rightMesh = null;

        this.init();
    }

    async init() {
        try {
            console.log('🔧 Inicializando Babylon.js...');

            this.engine = new BABYLON.Engine(this.canvas, true, {
                preserveDrawingBuffer: true,
                stencil: true,
                antialias: true
            });
            console.log('✅ Engine criado');

            this.scene = new BABYLON.Scene(this.engine);
            this.scene.clearColor = new BABYLON.Color3(0.95, 0.95, 0.95);
            console.log('✅ Scene criada');

            this.camera = new BABYLON.UniversalCamera('camera', new BABYLON.Vector3(0, 0, 2.5));
            this.camera.setTarget(BABYLON.Vector3.Zero());
            console.log('✅ Câmera criada');

            const light1 = new BABYLON.HemisphericLight('light1', new BABYLON.Vector3(0, 1, 0), this.scene);
            light1.intensity = 0.9;

            const light2 = new BABYLON.PointLight('light2', new BABYLON.Vector3(5, 10, 5), this.scene);
            light2.intensity = 0.7;
            console.log('✅ Iluminação criada');

            // PASSO 1 - Criar materiais PRIMEIRO
            this.leftMat = new BABYLON.StandardMaterial('leftMat', this.scene);
            this.leftMat.emissiveColor = new BABYLON.Color3(1, 1, 1);
            this.leftMat.backFaceCulling = false;

            this.rightMat = new BABYLON.StandardMaterial('rightMat', this.scene);
            this.rightMat.emissiveColor = new BABYLON.Color3(1, 1, 1);
            this.rightMat.backFaceCulling = false;
            console.log('✅ Materiais criados');

            // PASSO 2 - Criar meshes
            this.leftMesh = BABYLON.MeshBuilder.CreatePlane('leftPage', { width: 1.4, height: 2 }, this.scene);
            this.leftMesh.position.x = -0.7;
            this.leftMesh.rotation.y = 0.1;
            this.leftMesh.material = this.leftMat;

            this.rightMesh = BABYLON.MeshBuilder.CreatePlane('rightPage', { width: 1.4, height: 2 }, this.scene);
            this.rightMesh.position.x = 0.7;
            this.rightMesh.rotation.y = -0.1;
            this.rightMesh.material = this.rightMat;
            console.log('✅ Meshes criados');

            // PASSO 3 - Carregar imagens
            await this.loadImages(1, 2);
            console.log('✅ Imagens carregadas');

            this.setupControls();
            console.log('✅ Controles configurados');

            this.startRenderLoop();
            console.log('✅ Render loop iniciado');

            this.updateUI();
            this.updateStatus('Arraste para virar a página');

            window.dispatchEvent(new CustomEvent('flipbookReady', { detail: { totalPages: this.totalPages } }));

            console.log('✅✅✅ FLIPBOOK PRONTO!');

        } catch (error) {
            console.error('❌ ERRO CRÍTICO:', error);
            this.updateStatus('Erro: ' + error.message);
        }
    }

    async loadImages(leftNum, rightNum) {
        try {
            console.log('📸 Carregando página esquerda: p' + String(leftNum).padStart(4, '0'));
            const leftTex = await this.loadTexture(leftNum);
            if (leftTex) {
                this.leftMat.emissiveTexture = leftTex;
                console.log('✅ Textura esquerda aplicada!');
            } else {
                console.warn('⚠️ Textura esquerda não carregada');
            }

            console.log('📸 Carregando página direita: p' + String(rightNum).padStart(4, '0'));
            const rightTex = await this.loadTexture(rightNum);
            if (rightTex) {
                this.rightMat.emissiveTexture = rightTex;
                console.log('✅ Textura direita aplicada!');
            } else {
                console.warn('⚠️ Textura direita não carregada');
            }
        } catch (error) {
            console.error('❌ Erro ao carregar imagens:', error);
        }
    }

    loadTexture(pageNum) {
        return new Promise((resolve) => {
            const padded = String(pageNum).padStart(4, '0');
            const path = './jpg/p' + padded + '.jpg';
            console.log('⏳ Carregando: ' + path);

            const texture = new BABYLON.DynamicTexture('tex_' + padded, 2048, this.scene);
            const img = new Image();

            img.onload = () => {
                try {
                    const ctx = texture.getContext();
                    ctx.drawImage(img, 0, 0, 2048, 2048);
                    texture.update();
                    console.log('✅ Imagem p' + padded + ' carregada!');
                    resolve(texture);
                } catch (e) {
                    console.error('❌ Erro ao aplicar textura:', e);
                    resolve(null);
                }
            };

            img.onerror = () => {
                console.warn('⚠️ Imagem não encontrada: ' + path);
                resolve(null);
            };

            img.src = path;
        });
    }

    setupControls() {
        // Mouse
        this.canvas.addEventListener('mousedown', (e) => {
            this.isDragging = true;
            this.dragStartX = e.clientX;
            this.dragCurrentX = e.clientX;
        });

        this.canvas.addEventListener('mousemove', (e) => {
            if (!this.isDragging) return;
            this.dragCurrentX = e.clientX;
            const delta = this.dragCurrentX - this.dragStartX;
            const progress = Math.max(-1, Math.min(1, delta / 200));
            this.leftMesh.rotation.y = 0.1 + (progress * 0.3);
            this.rightMesh.rotation.y = -0.1 - (progress * 0.3);
        });

        this.canvas.addEventListener('mouseup', () => {
            if (!this.isDragging) return;
            this.isDragging = false;
            const delta = this.dragCurrentX - this.dragStartX;
            if (Math.abs(delta) > this.dragThreshold) {
                if (delta < 0) this.nextPage();
                else this.previousPage();
            } else {
                this.resetRotation();
            }
        });

        this.canvas.addEventListener('mouseleave', () => {
            if (this.isDragging) {
                this.isDragging = false;
                this.resetRotation();
            }
        });

        // Touch
        this.canvas.addEventListener('touchstart', (e) => {
            this.isDragging = true;
            this.dragStartX = e.touches[0].clientX;
            this.dragCurrentX = e.touches[0].clientX;
        });

        this.canvas.addEventListener('touchmove', (e) => {
            if (!this.isDragging) return;
            this.dragCurrentX = e.touches[0].clientX;
            const delta = this.dragCurrentX - this.dragStartX;
            const progress = Math.max(-1, Math.min(1, delta / 200));
            this.leftMesh.rotation.y = 0.1 + (progress * 0.3);
            this.rightMesh.rotation.y = -0.1 - (progress * 0.3);
        });

        this.canvas.addEventListener('touchend', () => {
            if (!this.isDragging) return;
            this.isDragging = false;
            const delta = this.dragCurrentX - this.dragStartX;
            if (Math.abs(delta) > this.dragThreshold) {
                if (delta < 0) this.nextPage();
                else this.previousPage();
            } else {
                this.resetRotation();
            }
        });
    }

    resetRotation() {
        if (this.isAnimating) return;
        this.isAnimating = true;
        const start = Date.now();
        const animate = () => {
            const elapsed = Date.now() - start;
            const progress = Math.min(elapsed / 300, 1);
            const ease = 1 - Math.pow(1 - progress, 3);
            this.leftMesh.rotation.y = 0.1 + ((1 - ease) * 0.3);
            this.rightMesh.rotation.y = -0.1 - ((1 - ease) * 0.3);
            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                this.leftMesh.rotation.y = 0.1;
                this.rightMesh.rotation.y = -0.1;
                this.isAnimating = false;
            }
        };
        animate();
    }

    async nextPage() {
        if (this.isAnimating) return;
        const next = this.currentPage + 2;
        if (next <= this.totalPages) await this.goToPage(next);
        else this.resetRotation();
    }

    async previousPage() {
        if (this.isAnimating) return;
        const prev = this.currentPage - 2;
        if (prev >= 1) await this.goToPage(prev);
        else this.resetRotation();
    }

    async goToPage(pageNum) {
        if (this.isAnimating) return;
        this.isAnimating = true;
        try {
            await this.animateTurn();
            await this.loadImages(pageNum, pageNum + 1);
            this.currentPage = pageNum;
            this.updateUI();
            window.dispatchEvent(new CustomEvent('pageChanged', { detail: { page: pageNum } }));
        } catch (error) {
            console.error('Erro:', error);
        } finally {
            this.isAnimating = false;
        }
    }

    animateTurn() {
        return new Promise((resolve) => {
            const start = Date.now();
            const animate = () => {
                const elapsed = Date.now() - start;
                const progress = Math.min(elapsed / 600, 1);
                const ease = progress < 0.5 ? 2 * progress * progress : -1 + (4 - 2 * progress) * progress;
                this.leftMesh.rotation.y = 0.1 + (ease * 0.5);
                this.rightMesh.rotation.y = -0.1 - (ease * 0.5);
                if (progress < 1) {
                    requestAnimationFrame(animate);
                } else {
                    this.leftMesh.rotation.y = 0.1;
                    this.rightMesh.rotation.y = -0.1;
                    resolve();
                }
            };
            animate();
        });
    }

    updateUI() {
        const cp = document.getElementById('current-page');
        const tp = document.getElementById('total-pages');
        if (cp) cp.textContent = this.currentPage;
        if (tp) tp.textContent = this.totalPages;
    }

    updateStatus(msg) {
        const st = document.getElementById('status-text');
        if (st) st.textContent = msg;
    }

    startRenderLoop() {
        this.engine.runRenderLoop(() => { this.scene.render(); });
        window.addEventListener('resize', () => { this.engine.resize(); });
    }
}

document.addEventListener('DOMContentLoaded', () => {
    console.log('📄 DOM carregado - iniciando viewer...');
    window.flipbookViewer = new FlipbookViewer();
});

console.log('✅ viewer.js carregado');

