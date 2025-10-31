"use client"

import type React from "react"

import { useState, useRef } from "react"
import { Sidebar } from "@/components/sidebar"
import { MobileSidebar } from "@/components/mobile-sidebar"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu"
import { NoteDialog } from "@/components/note-dialog"
import { CategoryDialog } from "@/components/category-dialog"
import { useAdmin } from "@/contexts/admin-context"
import {
  PlusIcon,
  SearchIcon,
  MoreVerticalIcon,
  PencilIcon,
  TrashIcon,
  TagIcon,
  DownloadIcon,
  UploadIcon,
  FileDownIcon,
} from "lucide-react"
import type { Note, Category } from "@/lib/types"
import { exportNoteAsFile, exportAllNotes, importNotesFromFile } from "@/lib/file-utils"
import { useToast } from "@/hooks/use-toast"

export default function SettingsPage() {
  const {
    notes,
    categories,
    createNote,
    updateNote,
    deleteNote,
    importNotes,
    createCategory,
    updateCategory,
    deleteCategory,
  } = useAdmin()
  const [search, setSearch] = useState("")
  const [selectedCategory, setSelectedCategory] = useState<string>("all")
  const [noteDialogOpen, setNoteDialogOpen] = useState(false)
  const [categoryDialogOpen, setCategoryDialogOpen] = useState(false)
  const [editingNote, setEditingNote] = useState<Note | undefined>()
  const [editingCategory, setEditingCategory] = useState<Category | undefined>()
  const fileInputRef = useRef<HTMLInputElement>(null)
  const { toast } = useToast()

  const filteredNotes = notes.filter((note) => {
    const matchesSearch =
      note.title.toLowerCase().includes(search.toLowerCase()) ||
      note.content.toLowerCase().includes(search.toLowerCase())
    const matchesCategory = selectedCategory === "all" || note.category === selectedCategory
    return matchesSearch && matchesCategory
  })

  const handleCreateNote = () => {
    setEditingNote(undefined)
    setNoteDialogOpen(true)
  }

  const handleEditNote = (note: Note) => {
    setEditingNote(note)
    setNoteDialogOpen(true)
  }

  const handleSaveNote = (data: { title: string; content: string; category: string }) => {
    if (editingNote) {
      updateNote(editingNote.id, data)
    } else {
      createNote(data)
    }
  }

  const handleCreateCategory = () => {
    setEditingCategory(undefined)
    setCategoryDialogOpen(true)
  }

  const handleEditCategory = (category: Category) => {
    setEditingCategory(category)
    setCategoryDialogOpen(true)
  }

  const handleSaveCategory = (data: { name: string; color: string }) => {
    if (editingCategory) {
      updateCategory(editingCategory.id, data)
    } else {
      createCategory(data)
    }
  }

  const handleExportNote = (note: Note) => {
    exportNoteAsFile(note)
    toast({
      title: "Anotação exportada",
      description: `${note.title} foi exportada com sucesso.`,
    })
  }

  const handleExportAll = () => {
    exportAllNotes(notes)
    toast({
      title: "Todas as anotações exportadas",
      description: `${notes.length} anotações foram exportadas com sucesso.`,
    })
  }

  const handleImportClick = () => {
    fileInputRef.current?.click()
  }

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (!files || files.length === 0) return

    try {
      const allImportedNotes: Note[] = []
      for (let i = 0; i < files.length; i++) {
        const importedNotes = await importNotesFromFile(files[i])
        allImportedNotes.push(...importedNotes)
      }
      importNotes(allImportedNotes)
      toast({
        title: "Anotações importadas",
        description: `${allImportedNotes.length} anotação(ões) importada(s) com sucesso.`,
      })
    } catch (error) {
      toast({
        title: "Erro ao importar",
        description: error instanceof Error ? error.message : "Erro desconhecido",
        variant: "destructive",
      })
    }
    if (fileInputRef.current) {
      fileInputRef.current.value = ""
    }
  }

  const getCategoryById = (id: string) => categories.find((cat) => cat.id === id)

  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto bg-muted/30">
        <div className="sticky top-0 z-10 flex h-16 items-center gap-4 border-b bg-background px-4 md:hidden">
          <MobileSidebar />
          <h1 className="text-lg font-bold">Anotações</h1>
        </div>

        <div className="p-4 md:p-8">
          <div className="mb-4 md:mb-8 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div>
              <h1 className="text-2xl md:text-3xl font-bold tracking-tight">Anotações</h1>
              <p className="text-sm md:text-base text-muted-foreground mt-1">
                Organize suas ideias e tarefas por categorias
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <Button
                variant="outline"
                onClick={handleImportClick}
                size="sm"
                className="flex-1 sm:flex-none bg-transparent"
              >
                <UploadIcon className="h-4 w-4 mr-2" />
                <span className="hidden sm:inline">Importar</span>
              </Button>
              <Button
                variant="outline"
                onClick={handleExportAll}
                disabled={notes.length === 0}
                size="sm"
                className="flex-1 sm:flex-none bg-transparent"
              >
                <FileDownIcon className="h-4 w-4 mr-2" />
                <span className="hidden sm:inline">Exportar</span>
              </Button>
              <Button
                variant="outline"
                onClick={handleCreateCategory}
                size="sm"
                className="flex-1 sm:flex-none bg-transparent"
              >
                <TagIcon className="h-4 w-4 mr-2" />
                <span className="hidden sm:inline">Categorias</span>
              </Button>
              <Button onClick={handleCreateNote} size="sm" className="flex-1 sm:flex-none">
                <PlusIcon className="h-4 w-4 mr-2" />
                Nova
              </Button>
            </div>
          </div>

          <input
            ref={fileInputRef}
            type="file"
            accept=".json"
            multiple
            onChange={handleFileChange}
            className="hidden"
          />

          <div className="mb-4 md:mb-6 flex flex-col gap-3 md:gap-4">
            <div className="relative flex-1">
              <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Buscar anotações..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-9"
              />
            </div>
            <div className="flex gap-2 overflow-x-auto pb-2 md:pb-0">
              <Button
                variant={selectedCategory === "all" ? "default" : "outline"}
                onClick={() => setSelectedCategory("all")}
              >
                Todas
              </Button>
              {categories.map((cat) => (
                <Button
                  key={cat.id}
                  variant={selectedCategory === cat.id ? "default" : "outline"}
                  onClick={() => setSelectedCategory(cat.id)}
                >
                  <div className="w-2 h-2 rounded-full mr-2" style={{ backgroundColor: cat.color }} />
                  {cat.name}
                </Button>
              ))}
            </div>
          </div>

          {filteredNotes.length === 0 ? (
            <Card>
              <CardContent className="flex flex-col items-center justify-center py-12">
                <p className="text-muted-foreground mb-4">Nenhuma anotação encontrada</p>
                <Button onClick={handleCreateNote}>
                  <PlusIcon className="h-4 w-4 mr-2" />
                  Criar primeira anotação
                </Button>
              </CardContent>
            </Card>
          ) : (
            <div className="grid gap-4 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3">
              {filteredNotes.map((note) => {
                const category = getCategoryById(note.category)
                return (
                  <Card key={note.id} className="hover:shadow-md transition-shadow">
                    <CardHeader>
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <CardTitle className="text-lg">{note.title}</CardTitle>
                          <CardDescription className="mt-1">
                            {category && (
                              <Badge variant="secondary" className="gap-1">
                                <div className="w-2 h-2 rounded-full" style={{ backgroundColor: category.color }} />
                                {category.name}
                              </Badge>
                            )}
                          </CardDescription>
                        </div>
                        <DropdownMenu>
                          <DropdownMenuTrigger asChild>
                            <Button variant="ghost" size="icon" className="h-8 w-8">
                              <MoreVerticalIcon className="h-4 w-4" />
                            </Button>
                          </DropdownMenuTrigger>
                          <DropdownMenuContent align="end">
                            <DropdownMenuItem onClick={() => handleExportNote(note)}>
                              <DownloadIcon className="h-4 w-4 mr-2" />
                              Exportar
                            </DropdownMenuItem>
                            <DropdownMenuItem onClick={() => handleEditNote(note)}>
                              <PencilIcon className="h-4 w-4 mr-2" />
                              Editar
                            </DropdownMenuItem>
                            <DropdownMenuItem onClick={() => deleteNote(note.id)} className="text-destructive">
                              <TrashIcon className="h-4 w-4 mr-2" />
                              Excluir
                            </DropdownMenuItem>
                          </DropdownMenuContent>
                        </DropdownMenu>
                      </div>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm text-muted-foreground line-clamp-3">{note.content}</p>
                      <p className="text-xs text-muted-foreground mt-4">
                        Atualizado em {note.updatedAt.toLocaleDateString("pt-BR")}
                      </p>
                    </CardContent>
                  </Card>
                )
              })}
            </div>
          )}
        </div>
      </main>

      <NoteDialog
        open={noteDialogOpen}
        onOpenChange={setNoteDialogOpen}
        note={editingNote}
        categories={categories}
        onSave={handleSaveNote}
      />

      <CategoryDialog
        open={categoryDialogOpen}
        onOpenChange={setCategoryDialogOpen}
        category={editingCategory}
        onSave={handleSaveCategory}
      />
    </div>
  )
}
