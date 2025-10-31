"use client"

import { useState } from "react"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { AlertTriangle } from "lucide-react"
import type { User } from "@/lib/types"

interface BulkDeleteDialogProps {
  users: User[]
  open: boolean
  onOpenChange: (open: boolean) => void
  onConfirm: () => void
}

export function BulkDeleteDialog({ users, open, onOpenChange, onConfirm }: BulkDeleteDialogProps) {
  const [isDeleting, setIsDeleting] = useState(false)

  const handleConfirm = () => {
    setIsDeleting(true)
    setTimeout(() => {
      onConfirm()
      setIsDeleting(false)
      onOpenChange(false)
    }, 500)
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-destructive" />
            Confirmar Exclusão em Lote
          </DialogTitle>
          <DialogDescription>
            Você está prestes a excluir <strong>{users.length}</strong> conta(s) permanentemente. Esta ação não pode ser
            desfeita.
          </DialogDescription>
        </DialogHeader>

        <div className="max-h-[300px] overflow-y-auto rounded-lg border bg-muted/50 p-4">
          <p className="text-sm font-medium mb-2">Contas que serão excluídas:</p>
          <ul className="space-y-1 text-sm">
            {users.map((user) => (
              <li key={user.id} className="flex items-center justify-between py-1">
                <span className="font-medium">{user.name}</span>
                <span className="text-muted-foreground">{user.email}</span>
              </li>
            ))}
          </ul>
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)} disabled={isDeleting}>
            Cancelar
          </Button>
          <Button variant="destructive" onClick={handleConfirm} disabled={isDeleting}>
            {isDeleting ? "Excluindo..." : `Excluir ${users.length} Conta(s)`}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
