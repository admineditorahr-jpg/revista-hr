<script type="module">
  import { NotificacoesEstrategicas } from './NotificacoesService.js';

  const gerenciador = new NotificacoesEstrategicas();

  // Executa o disparo atualizando o log em tempo real
  gerenciador.dispararNotificacoes((progresso) => {
    console.log(`➡️ [${progresso.status.toUpperCase()}] ${progresso.destinatario}`);
  }).then(relatorio => {
    document.getElementById('resultado').innerHTML = `
      ✅ Enviados: ${relatorio.enviados}<br>
      ❌ Erros: ${relatorio.erros}<br>
      📈 Taxa de Sucesso: ${relatorio.taxa_sucesso}
    `;
  });
</script>