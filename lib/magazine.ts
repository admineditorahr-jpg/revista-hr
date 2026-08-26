export const magazine = {
  title: "HR Magazine",
  theme: "Diversidades",
  edition: "Edição 46",
  year: "Ano 3",
  issn: "ISSN 2965-7105",
  date: "Julho 2026",
  site: "www.editorahr.com",
  totalPages: 60,
}

/** Caminho do arquivo de imagem de cada página (1-indexado). */
export function pagePath(num: number): string {
  return `/pages/p${String(num).padStart(4, "0")}.jpg`
}

/** Lista de todas as páginas da revista. */
export const pages: number[] = Array.from(
  { length: magazine.totalPages },
  (_, i) => i + 1,
)
