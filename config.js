
// Configurações do Flipbook 3D
const CONFIG = {
    // Diretório de imagens
    imagesPath: './jpg/',
    totalPages: 300,
    imageFormat: 'jpg',
    
    // Qualidade das imagens
    imageQuality: 0.95,
    
    // Configurações 3D
    camera: {
        fov: 75,
        near: 0.1,
        far: 1000,
        position: { x: 0, y: 0, z: 2.5 }
    },
    
    // Física das páginas
    physics: {
        friction: 0.8,
        restitution: 0.3,
        gravity: -9.81
    },
    
    // Animação
    animation: {
        duration: 600, // ms
        easing: 'easeInOutCubic'
    },
    
    // Configurações de performance
    performance: {
        maxTextureSize: 2048,
        enableShadows: true,
        enableReflections: false,
        targetFPS: 60
    }
};

// Exportar para uso global
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CONFIG;
}

