const book = document.getElementById('book');
const pages = document.querySelectorAll('.page');
let currentIndex = 0;

pages.forEach((page, index) => {
    page.addEventListener('click', () => {
        if (index % 2 === 0) {
            // Página ímpar/frente: vira para a esquerda
            page.classList.add('flipped');
            if(index + 1 < pages.length) {
                pages[index + 1].classList.add('flipped');
            }
        } else {
            // Página par/trás: volta para a direita
            page.classList.remove('flipped');
            if(index - 1 >= 0) {
                pages[index - 1].classList.remove('flipped');
            }
        }
    });
});
