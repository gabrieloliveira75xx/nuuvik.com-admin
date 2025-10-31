"use client"

import { useAdmin } from "@/contexts/admin-context"
import { Sidebar } from "@/components/sidebar"
import { MobileSidebar } from "@/components/mobile-sidebar"
import { Users, UserCheck, UserX, DollarSign } from "lucide-react"

export default function DashboardPage() {
  const { stats, users } = useAdmin()

  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto bg-background">
        <div className="sticky top-0 z-10 flex h-16 items-center gap-4 border-b bg-background px-4 md:hidden">
          <MobileSidebar />
          <h1 className="text-lg font-bold">Admin SAAS</h1>
        </div>

        <div className="p-4 md:p-8">
          <h1 className="text-xl md:text-2xl font-semibold mb-4 md:mb-8">Dashboard</h1>

          <div className="grid gap-3 md:gap-4 grid-cols-1 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-lg border bg-card p-4 md:p-6">
              <div className="flex items-center gap-2 mb-2">
                <Users className="h-4 w-4 text-muted-foreground" />
                <p className="text-xs md:text-sm text-muted-foreground">Total de Usuários</p>
              </div>
              <p className="text-2xl md:text-3xl font-semibold">{stats.totalUsers}</p>
            </div>

            <div className="rounded-lg border bg-card p-4 md:p-6">
              <div className="flex items-center gap-2 mb-2">
                <UserCheck className="h-4 w-4 text-muted-foreground" />
                <p className="text-xs md:text-sm text-muted-foreground">Contas Ativas</p>
              </div>
              <p className="text-2xl md:text-3xl font-semibold">{stats.activeUsers}</p>
            </div>

            <div className="rounded-lg border bg-card p-4 md:p-6">
              <div className="flex items-center gap-2 mb-2">
                <UserX className="h-4 w-4 text-muted-foreground" />
                <p className="text-xs md:text-sm text-muted-foreground">Contas Inativas</p>
              </div>
              <p className="text-2xl md:text-3xl font-semibold">{stats.inactiveUsers}</p>
            </div>

            <div className="rounded-lg border bg-card p-4 md:p-6">
              <div className="flex items-center gap-2 mb-2">
                <DollarSign className="h-4 w-4 text-muted-foreground" />
                <p className="text-xs md:text-sm text-muted-foreground">Receita Mensal</p>
              </div>
              <p className="text-2xl md:text-3xl font-semibold">R$ {stats.totalRevenue.toLocaleString("pt-BR")}</p>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
