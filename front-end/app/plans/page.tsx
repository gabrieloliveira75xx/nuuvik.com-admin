"use client"

import { useState } from "react"
import { useAdmin } from "@/contexts/admin-context"
import { Sidebar } from "@/components/sidebar"
import { MobileSidebar } from "@/components/mobile-sidebar"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Check, Pencil } from "lucide-react"
import { EditPlanDialog } from "@/components/edit-plan-dialog"
import type { Plan } from "@/lib/types"

export default function PlansPage() {
  const { plans, stats } = useAdmin()
  const [editingPlan, setEditingPlan] = useState<Plan | null>(null)

  const getPlanColor = (type: string) => {
    const colors = {
      free: "border-slate-200",
      basic: "border-blue-200",
      pro: "border-purple-200",
      enterprise: "border-orange-200",
    }
    return colors[type as keyof typeof colors] || "border-gray-200"
  }

  const getUserCount = (type: string) => {
    return stats.planDistribution[type as keyof typeof stats.planDistribution] || 0
  }

  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto bg-muted/30">
        <div className="sticky top-0 z-10 flex h-16 items-center gap-4 border-b bg-background px-4 md:hidden">
          <MobileSidebar />
          <h1 className="text-lg font-bold">Planos</h1>
        </div>

        <div className="p-4 md:p-8">
          <div className="mb-4 md:mb-8">
            <h1 className="text-2xl md:text-3xl font-bold tracking-tight">Gerenciamento de Planos</h1>
            <p className="text-sm md:text-base text-muted-foreground mt-1">
              Configure e gerencie os planos disponíveis
            </p>
          </div>

          <div className="grid gap-4 md:gap-6 grid-cols-1 sm:grid-cols-2 lg:grid-cols-4">
            {plans.map((plan) => (
              <Card key={plan.id} className={`relative border-2 ${getPlanColor(plan.type)}`}>
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div>
                      <CardTitle className="text-2xl">{plan.name}</CardTitle>
                      <CardDescription className="mt-2">
                        <span className="text-3xl font-bold text-foreground">R$ {plan.price}</span>
                        <span className="text-muted-foreground">/mês</span>
                      </CardDescription>
                    </div>
                    {!plan.active && (
                      <Badge variant="secondary" className="bg-yellow-100 text-yellow-700">
                        Inativo
                      </Badge>
                    )}
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-muted-foreground">Usuários ativos:</span>
                      <span className="font-semibold">{getUserCount(plan.type)}</span>
                    </div>
                    <div className="border-t pt-3">
                      <p className="text-sm font-medium mb-2">Recursos inclusos:</p>
                      <ul className="space-y-2">
                        {plan.features.map((feature, index) => (
                          <li key={index} className="flex items-start gap-2 text-sm">
                            <Check className="h-4 w-4 text-green-600 mt-0.5 flex-shrink-0" />
                            <span>{feature}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </CardContent>
                <CardFooter>
                  <Button variant="outline" className="w-full bg-transparent" onClick={() => setEditingPlan(plan)}>
                    <Pencil className="h-4 w-4 mr-2" />
                    Editar Plano
                  </Button>
                </CardFooter>
              </Card>
            ))}
          </div>

          <div className="mt-6 md:mt-8 rounded-lg border bg-card p-4 md:p-6">
            <h2 className="text-base md:text-lg font-semibold mb-4">Resumo de Receita</h2>
            <div className="grid gap-4 grid-cols-1 sm:grid-cols-3">
              <div>
                <p className="text-sm md:text-base text-muted-foreground">Receita Mensal Total</p>
                <p className="text-2xl font-bold">R$ {stats.totalRevenue.toLocaleString("pt-BR")}</p>
              </div>
              <div>
                <p className="text-sm md:text-base text-muted-foreground">Receita Média por Usuário</p>
                <p className="text-2xl font-bold">R$ {(stats.totalRevenue / stats.totalUsers).toFixed(2)}</p>
              </div>
              <div>
                <p className="text-sm md:text-base text-muted-foreground">Total de Assinantes</p>
                <p className="text-2xl font-bold">{stats.totalUsers}</p>
              </div>
            </div>
          </div>
        </div>
      </main>

      {editingPlan && (
        <EditPlanDialog
          plan={editingPlan}
          open={!!editingPlan}
          onOpenChange={(open) => !open && setEditingPlan(null)}
        />
      )}
    </div>
  )
}
