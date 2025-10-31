"use client"

import { useState } from "react"
import { useAdmin } from "@/contexts/admin-context"
import { Sidebar } from "@/components/sidebar"
import { MobileSidebar } from "@/components/mobile-sidebar"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Checkbox } from "@/components/ui/checkbox"
import { Search, Pencil, Trash2, Trash } from "lucide-react"
import { EditUserDialog } from "@/components/edit-user-dialog"
import { DeleteUserDialog } from "@/components/delete-user-dialog"
import { BulkDeleteDialog } from "@/components/bulk-delete-dialog"
import { AdvancedFilters, type FilterOptions } from "@/components/advanced-filters"
import type { User } from "@/lib/types"

export default function UsersPage() {
  const { users, deleteBulkUsers } = useAdmin()
  const [searchTerm, setSearchTerm] = useState("")
  const [editingUser, setEditingUser] = useState<User | null>(null)
  const [deletingUser, setDeletingUser] = useState<User | null>(null)
  const [selectedUsers, setSelectedUsers] = useState<Set<string>>(new Set())
  const [showBulkDelete, setShowBulkDelete] = useState(false)
  const [filters, setFilters] = useState<FilterOptions>({
    username: "",
    dateFrom: undefined,
    dateTo: undefined,
  })

  const filteredUsers = users.filter((user) => {
    const matchesSearch =
      user.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      user.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
      user.domain.toLowerCase().includes(searchTerm.toLowerCase())

    const matchesUsername = filters.username ? user.name.toLowerCase().includes(filters.username.toLowerCase()) : true

    const userCreatedDate = new Date(user.createdAt)
    const matchesDateFrom = filters.dateFrom ? userCreatedDate >= filters.dateFrom : true
    const matchesDateTo = filters.dateTo ? userCreatedDate <= filters.dateTo : true

    return matchesSearch && matchesUsername && matchesDateFrom && matchesDateTo
  })

  const handleSelectAll = (checked: boolean) => {
    if (checked) {
      setSelectedUsers(new Set(filteredUsers.map((u) => u.id)))
    } else {
      setSelectedUsers(new Set())
    }
  }

  const handleSelectUser = (userId: string, checked: boolean) => {
    const newSelected = new Set(selectedUsers)
    if (checked) {
      newSelected.add(userId)
    } else {
      newSelected.delete(userId)
    }
    setSelectedUsers(newSelected)
  }

  const handleBulkDelete = () => {
    deleteBulkUsers(Array.from(selectedUsers))
    setSelectedUsers(new Set())
    setShowBulkDelete(false)
  }

  const handleClearFilters = () => {
    setFilters({
      username: "",
      dateFrom: undefined,
      dateTo: undefined,
    })
  }

  const selectedUsersList = Array.from(selectedUsers)
    .map((id) => users.find((u) => u.id === id))
    .filter(Boolean) as User[]

  const allSelected = filteredUsers.length > 0 && selectedUsers.size === filteredUsers.length
  const someSelected = selectedUsers.size > 0 && selectedUsers.size < filteredUsers.length

  const getStatusBadge = (status: string) => {
    const variants = {
      active: "bg-green-100 text-green-700 hover:bg-green-100",
      inactive: "bg-gray-100 text-gray-700 hover:bg-gray-100",
      suspended: "bg-red-100 text-red-700 hover:bg-red-100",
    }
    const labels = {
      active: "Ativo",
      inactive: "Inativo",
      suspended: "Suspenso",
    }
    return <Badge className={variants[status as keyof typeof variants]}>{labels[status as keyof typeof labels]}</Badge>
  }

  const getPlanBadge = (plan: string) => {
    const variants = {
      free: "bg-slate-100 text-slate-700 hover:bg-slate-100",
      basic: "bg-blue-100 text-blue-700 hover:bg-blue-100",
      pro: "bg-purple-100 text-purple-700 hover:bg-purple-100",
      enterprise: "bg-orange-100 text-orange-700 hover:bg-orange-100",
    }
    const labels = {
      free: "Gratuito",
      basic: "Básico",
      pro: "Pro",
      enterprise: "Enterprise",
    }
    return <Badge className={variants[plan as keyof typeof variants]}>{labels[plan as keyof typeof labels]}</Badge>
  }

  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto bg-muted/30">
        <div className="sticky top-0 z-10 flex h-16 items-center gap-4 border-b bg-background px-4 md:hidden">
          <MobileSidebar />
          <h1 className="text-lg font-bold">Usuários</h1>
        </div>

        <div className="p-4 md:p-8">
          <div className="mb-4 md:mb-8">
            <h1 className="text-2xl md:text-3xl font-bold tracking-tight">Gerenciamento de Usuários</h1>
            <p className="text-sm md:text-base text-muted-foreground mt-1">
              Gerencie todas as contas de usuários do sistema
            </p>
          </div>

          <div className="mb-4 md:mb-6 flex flex-col gap-3 md:gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder="Buscar..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10"
              />
            </div>
            <div className="flex flex-wrap gap-2">
              <AdvancedFilters filters={filters} onFiltersChange={setFilters} onClearFilters={handleClearFilters} />
              {selectedUsers.size > 0 && (
                <Button
                  variant="destructive"
                  onClick={() => setShowBulkDelete(true)}
                  className="gap-2 flex-1 sm:flex-none"
                >
                  <Trash className="h-4 w-4" />
                  <span className="hidden sm:inline">Excluir Selecionados</span>
                  <span className="sm:hidden">Excluir</span> ({selectedUsers.size})
                </Button>
              )}
            </div>
          </div>

          <div className="rounded-lg border bg-card overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="w-12">
                    <Checkbox
                      checked={allSelected}
                      onCheckedChange={handleSelectAll}
                      aria-label="Selecionar todos"
                      className={someSelected ? "data-[state=checked]:bg-primary/50" : ""}
                    />
                  </TableHead>
                  <TableHead className="min-w-[150px]">Nome</TableHead>
                  <TableHead className="min-w-[200px]">E-mail</TableHead>
                  <TableHead className="min-w-[150px]">Domínio</TableHead>
                  <TableHead className="min-w-[100px]">Plano</TableHead>
                  <TableHead className="min-w-[100px]">Status</TableHead>
                  <TableHead className="min-w-[120px]">Criado em</TableHead>
                  <TableHead className="text-right min-w-[100px]">Ações</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredUsers.map((user) => (
                  <TableRow key={user.id}>
                    <TableCell>
                      <Checkbox
                        checked={selectedUsers.has(user.id)}
                        onCheckedChange={(checked) => handleSelectUser(user.id, checked as boolean)}
                        aria-label={`Selecionar ${user.name}`}
                      />
                    </TableCell>
                    <TableCell className="font-medium">{user.name}</TableCell>
                    <TableCell>{user.email}</TableCell>
                    <TableCell>{user.domain}</TableCell>
                    <TableCell>{getPlanBadge(user.plan)}</TableCell>
                    <TableCell>{getStatusBadge(user.status)}</TableCell>
                    <TableCell>{new Date(user.createdAt).toLocaleDateString("pt-BR")}</TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end gap-2">
                        <Button variant="ghost" size="icon" onClick={() => setEditingUser(user)}>
                          <Pencil className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="icon" onClick={() => setDeletingUser(user)}>
                          <Trash2 className="h-4 w-4 text-destructive" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>

          {filteredUsers.length === 0 && (
            <div className="text-center py-12">
              <p className="text-muted-foreground">Nenhum usuário encontrado</p>
            </div>
          )}
        </div>
      </main>

      {editingUser && (
        <EditUserDialog
          user={editingUser}
          open={!!editingUser}
          onOpenChange={(open) => !open && setEditingUser(null)}
        />
      )}

      {deletingUser && (
        <DeleteUserDialog
          user={deletingUser}
          open={!!deletingUser}
          onOpenChange={(open) => !open && setDeletingUser(null)}
        />
      )}

      {showBulkDelete && (
        <BulkDeleteDialog
          users={selectedUsersList}
          open={showBulkDelete}
          onOpenChange={setShowBulkDelete}
          onConfirm={handleBulkDelete}
        />
      )}
    </div>
  )
}
