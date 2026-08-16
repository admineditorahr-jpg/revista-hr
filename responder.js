export default function handler(req, res) {
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Método não permitido. Use POST.' });
  }

  const { pergunta } = req.body;

  // Base ágil de inteligência integrada com as pautas da Edição 46
  const baseConhecimento = [
    {
      palavrasChave: ['karen', 'capa', 'cachorro', 'adestramento', 'cães'],
      resposta: 'A capa da Edição 46 traz Karen Jordão, a "Encantadora de Cães", abordando o adestramento consciente e a saúde mental familiar.'
    },
    {
      palavrasChave: ['acessibilidade', 'libras', 'audioleitura', 'ouvir'],
      resposta: 'Esta edição conta com suporte nativo de Audioleitura global e tradução automatizada em Libras para todas as reportagens.'
    },
    {
      palavrasChave: ['editorial', 'joyce', 'inverno', 'solstício'],
      resposta: 'O editorial, assinado por Joyce Reis, aborda o Solstício de Inverno, celebrando o bem-viver e o recolhimento consciente.'
    },
    {
      palavrasChave: ['zoonoses', 'cláudia', 'vacina', 'pet', 'rábico'],
      resposta: 'A Dra. Cláudia Araújo destaca a importância do Dia Mundial das Zoonoses e da vacinação antirrábica preventiva.'
    },
    {
      palavrasChave: ['medo', 'maristela', 'crônica', 'pozitano'],
      resposta: 'A crônica de Maristela Pozitano traz a reflexão sensível: "Quando foi a última vez que você teve medo?", explorando recomeços.'
    },
    {
      palavrasChave: ['luiz', 'roberto', 'homenagem', 'comendador', 'elo social'],
      resposta: 'O Professor Luiz Roberto Nascimento é o homenageado da edição, reconhecido como Comendador do Elo Social.'
    },
    {
      palavrasChave: ['cremildo', 'segurança', 'privada'],
      resposta: 'Cremildo Vigilante atua nesta edição como a voz na defesa e valorização dos profissionais de segurança privada.'
    }
  ];

  // Busca inteligente por correspondência de termos na pergunta do leitor
  const termoEncontrado = baseConhecimento.find(item => 
    item.palavrasChave.some(palavra => pergunta.toLowerCase().includes(palavra))
  );

  if (termoEncontrado) {
    return res.status(200).json({ resposta: termoEncontrado.resposta });
  }

  return res.status(200).json({ 
    resposta: 'Desculpe, não encontrei detalhes específicos sobre isso na Edição 46. Você pode navegar pelo sumário interativo ou utilizar a audioleitura da página.' 
  });
}