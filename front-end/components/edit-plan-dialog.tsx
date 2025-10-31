"use client"

import type React from "react"

import { useState } from "react"
import type { Plan } from "@/lib/types"
import { useAdmin } from "@/contexts/admin-context"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Switch } from "@/components/ui/switch"

interface EditPlanDialogProps {
  plan: Plan
  open: boolean
  onOpenChange: (open: boolean) => void
}

export function EditPlanDialog({ plan, open, onOpenChange }: EditPlanDialogProps) {
  const { updatePlan } = useAdmin()
  const [formData, setFormData] = useState({
    name: plan.name,
    price: plan.price,
    maxUsers: plan.maxUsers,
    maxStorage: plan.maxStorage,
    features: plan.features.join("\n"),
    active: plan.active,
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()

    updatePlan(plan.id, {
      name: formData.name,
      price: formData.price,
      maxUsers: formData.maxUsers,
      maxStorage: formData.maxStorage,
      features: formData.features.split("\n").filter((f) => f.trim()),
      active: formData.active,
    })

    onOpenChange(false)
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[550px]">
        <DialogHeader>
          <DialogTitle>Editar Plano</DialogTitle>
          <DialogDescription>Faça alterações nas configurações do plano</DialogDescription>
        </DialogHeader>
        <form onSubmit={handleSubmit}>
          <div className="grid gap-4 py-4 max-h-[60vh] overflow-y-auto">
            <div className="grid gap-2">
              <Label htmlFor="plan-name">Nome do Plano</Label>
              <Input
                id="plan-name"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                required
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="price">Preço Mensal (R$)</Label>
              <Input
                id="price"
                type="number"
                min="0"
                step="0.01"
                value={formData.price}
                onChange={(e) => setFormData({ ...formData, price: Number.parseFloat(e.target.value) })}
                required
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="maxUsers">Máximo de Usuários</Label>
              <Input
                id="maxUsers"
                type="number"
                min="-1"
                value={formData.maxUsers}
                onChange={(e) => setFormData({ ...formData, maxUsers: Number.parseInt(e.target.value) })}
                required
              />
              <p className="text-xs text-muted-foreground">Use -1 para ilimitado</p>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="maxStorage">Armazenamento (GB)</Label>
              <Input
                id="maxStorage"
                type="number"
                min="0"
                value={formData.maxStorage}
                onChange={(e) => setFormData({ ...formData, maxStorage: Number.parseInt(e.target.value) })}
                required
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="features">Recursos (um por linha)</Label>
              <Textarea
                id="features"
                value={formData.features}
                onChange={(e) => setFormData({ ...formData, features: e.target.value })}
                rows={6}
                placeholder="Digite cada recurso em uma linha"
                required
              />
            </div>
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label htmlFor="active">Plano Ativo</Label>
                <p className="text-xs text-muted-foreground">Desative para ocultar o plano de novos usuários</p>
              </div>
              <Switch
                id="active"
                checked={formData.active}
                onCheckedChange={(checked) => setFormData({ ...formData, active: checked })}
              />
            </div>
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Cancelar
            </Button>
            <Button type="submit">Salvar Alterações</Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}
