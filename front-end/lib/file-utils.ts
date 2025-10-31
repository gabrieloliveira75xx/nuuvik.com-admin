import type { Note } from "./types"

export function exportNoteAsFile(note: Note) {
  const fileName = `${note.title.replace(/[^a-z0-9]/gi, "_").toLowerCase()}_${note.id}.json`
  const fileContent = JSON.stringify(note, null, 2)
  const blob = new Blob([fileContent], { type: "application/json" })
  const url = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = url
  link.download = fileName
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}

export function exportAllNotes(notes: Note[]) {
  const fileName = `todas_anotacoes_${new Date().toISOString().split("T")[0]}.json`
  const fileContent = JSON.stringify(notes, null, 2)
  const blob = new Blob([fileContent], { type: "application/json" })
  const url = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = url
  link.download = fileName
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}

export function importNotesFromFile(file: File): Promise<Note[]> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      try {
        const content = e.target?.result as string
        const data = JSON.parse(content)
        // Handle both single note and array of notes
        const notes = Array.isArray(data) ? data : [data]
        // Convert date strings back to Date objects
        const parsedNotes = notes.map((note) => ({
          ...note,
          createdAt: new Date(note.createdAt),
          updatedAt: new Date(note.updatedAt),
        }))
        resolve(parsedNotes)
      } catch (error) {
        reject(new Error("Arquivo inválido. Certifique-se de que é um arquivo JSON válido."))
      }
    }
    reader.onerror = () => reject(new Error("Erro ao ler o arquivo"))
    reader.readAsText(file)
  })
}
