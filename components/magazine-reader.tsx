"use client"

import { useCallback, useEffect, useRef, useState } from "react"
import dynamic from "next/dynamic"
import { Maximize, Minimize, LayoutGrid, Share2, X } from "lucide-react"
import { magazine, pages, pagePath } from "@/lib/magazine"
import { Thumbnails } from "./thumbnails"

const Flipbook = dynamic(() => import("./flipbook"), { ssr: false })

const RATIO = 0.707 // proporção A4 (largura / altura)

type Device = "mobile" | "tablet" | "desktop"

// Rotina que classifica o dispositivo e decide o modo de leitura
function resolveLayout(availW: number, availH: number) {
  const landscape = availW >= availH

  let device: Device
  if (availW < 640) device = "mobile"
  else if (availW < 1024) device = "tablet"
  else device = "desktop"

  // Telemóvel: sempre página única. Tablet: página dupla apenas na horizontal.
  // Desktop: sempre página dupla (revista aberta).
  const portrait = device === "mobile" || (device === "tablet" && !landscape)

  return { device, portrait }
}

export function MagazineReader() {
  const stageRef = useRef<HTMLDivElement>(null)
  const flipRef = useRef<any>(null)

  const [dims, setDims] = useState<{ w: number; h: number; portrait: boolean; device: Device } | null>(
    null,
  )
  const [page, setPage] = useState(0)
  const [ready, setReady] = useState(false)
  const [gridOpen, setGridOpen] = useState(false)
  const [fullscreen, setFullscreen] = useState(false)

  // Calcula o tamanho ideal do livro conforme o dispositivo e o espaço disponível
  const measure = useCallback(() => {
    const el = stageRef.current
    if (!el) return
    const availW = el.clientWidth
    const availH = el.clientHeight
    const { device, portrait } = resolveLayout(availW, availH)

    let pageH: number
    if (portrait) {
      pageH = Math.min(availH, availW / RATIO)
    } else {
      pageH = Math.min(availH, availW / (2 * RATIO))
    }
    const pageW = pageH * RATIO
    setDims((prev) => {
      const next = { w: Math.round(pageW), h: Math.round(pageH), portrait, device }
      if (
        prev &&
        prev.w === next.w &&
        prev.h === next.h &&
        prev.portrait === next.portrait &&
        prev.device === next.device
      ) {
        return prev
      }
      return next
    })
  }, [])

  useEffect(() => {
    measure()
    const ro = new ResizeObserver(() => measure())
    if (stageRef.current) ro.observe(stageRef.current)
    return () => ro.disconnect()
  }, [measure])

  useEffect(() => {
    const onFs = () => setFullscreen(Boolean(document.fullscreenElement))
    document.addEventListener("fullscreenchange", onFs)
    return () => document.removeEventListener("fullscreenchange", onFs)
  }, [])

  const flip = useCallback((index: number) => {
    const api = flipRef.current?.pageFlip?.()
    if (!api) return
    const clamped = Math.max(0, Math.min(index, pages.length - 1))
    api.flip(clamped)
  }, [])

  const next = useCallback(() => flipRef.current?.pageFlip?.()?.flipNext(), [])
  const prev = useCallback(() => flipRef.current?.pageFlip?.()?.flipPrev(), [])

  // Navegação por teclado
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement)?.tagName === "INPUT") return
      if (e.key === "ArrowRight") next()
      else if (e.key === "ArrowLeft") prev()
      else if (e.key === "Home") flip(0)
      else if (e.key === "End") flip(pages.length - 1)
      else if (e.key === "Escape") setGridOpen(false)
    }
    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [next, prev, flip])

  const toggleFullscreen = useCallback(() => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen?.()
    } else {
      document.exitFullscreen?.()
    }
  }, [])

  const share = useCallback(async () => {
    const data = {
      title: `${magazine.title} — ${magazine.edition}`,
      text: magazine.theme,
      url: typeof window !== "undefined" ? window.location.href : "",
    }
    try {
      if (navigator.share) await navigator.share(data)
      else {
        await navigator.clipboard.writeText(data.url)
        alert("Link copiado para a área de transferência!")
      }
    } catch {
      /* usuário cancelou */
    }
  }, [])

  const goToPage = useCallback(
    (num: number) => {
      flip(num - 1)
      setGridOpen(false)
    },
    [flip],
  )

  const currentLabel = `${page + 1} / ${pages.length}`
  const progress = ((page + 1) / pages.length) * 100

  return (
    <div className="flex h-dvh flex-col overflow-hidden">
      {/* Cabeçalho */}
      <header className="z-20 flex h-14 flex-shrink-0 items-center justify-between border-b border-border bg-card/80 px-4 backdrop-blur md:px-6">
        <div className="flex items-baseline gap-3">
          <span className="font-serif text-lg font-bold tracking-tight text-foreground md:text-xl">
            {magazine.title}
          </span>
          <span className="hidden text-[11px] font-medium uppercase tracking-[0.2em] text-primary sm:inline">
            {magazine.theme}
          </span>
        </div>

        <div className="flex items-center gap-1.5">
          <ToolButton onClick={() => setGridOpen(true)} label="Ver todas as páginas">
            <LayoutGrid className="h-4 w-4" />
            <span className="hidden md:inline">Páginas</span>
          </ToolButton>
          <ToolButton onClick={share} label="Compartilhar">
            <Share2 className="h-4 w-4" />
            <span className="hidden md:inline">Compartilhar</span>
          </ToolButton>
          <ToolButton onClick={toggleFullscreen} label="Tela cheia">
            {fullscreen ? <Minimize className="h-4 w-4" /> : <Maximize className="h-4 w-4" />}
            <span className="hidden md:inline">{fullscreen ? "Sair" : "Tela cheia"}</span>
          </ToolButton>
        </div>
      </header>

      {/* Palco do flipbook */}
      <div
        className="relative flex flex-1 items-center justify-center overflow-hidden px-2 py-4 md:px-6"
        style={{
          background:
            "radial-gradient(ellipse 120% 80% at 50% 30%, oklch(0.26 0.03 265), oklch(0.15 0.02 265) 75%)",
        }}
      >
        <div ref={stageRef} className="relative h-full w-full">
          {dims && (
            <div className="flex h-full w-full items-center justify-center">
              <div
                className="drop-shadow-[0_18px_35px_rgba(0,0,0,0.55)]"
                style={{ opacity: ready ? 1 : 0, transition: "opacity 0.4s ease" }}
              >
                <Flipbook
                  key={`${dims.w}x${dims.h}-${dims.portrait}`}
                  width={dims.w}
                  height={dims.h}
                  portrait={dims.portrait}
                  flipRef={flipRef}
                  onFlip={(i) => setPage(i)}
                  onInit={() => setReady(true)}
                />
              </div>
            </div>
          )}

          {!ready && (
            <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 text-muted-foreground">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-border border-t-primary" />
              <span className="text-xs uppercase tracking-widest">Carregando edição…</span>
            </div>
          )}
        </div>
      </div>

      {/* Barra inferior: progresso e indicador (sem botões de navegação) */}
      <footer className="z-20 flex-shrink-0 border-t border-border bg-card/80 backdrop-blur">
        <div className="h-0.5 w-full bg-secondary">
          <div
            className="h-full bg-primary transition-[width] duration-300"
            style={{ width: `${progress}%` }}
          />
        </div>
        <div className="flex h-11 items-center justify-center gap-3 px-3">
          <span className="text-[11px] uppercase tracking-[0.18em] text-muted-foreground">
            {dims?.device === "mobile"
              ? "Deslize para virar"
              : dims?.device === "tablet"
                ? "Toque nas bordas ou deslize"
                : "Use as setas ou clique nos cantos"}
          </span>
          <span className="h-3 w-px bg-border" aria-hidden />
          <span className="text-xs tabular-nums text-primary">{currentLabel}</span>
        </div>
      </footer>

      {/* Grade de miniaturas */}
      {gridOpen && (
        <div className="fixed inset-0 z-50 flex flex-col bg-background/97 backdrop-blur-sm">
          <div className="flex flex-shrink-0 items-center justify-between border-b border-border px-4 py-4 md:px-8">
            <div className="flex items-baseline gap-3">
              <h2 className="font-serif text-lg font-bold text-foreground">Todas as páginas</h2>
              <span className="text-xs uppercase tracking-widest text-primary">
                {magazine.edition}
              </span>
            </div>
            <button
              onClick={() => setGridOpen(false)}
              className="flex items-center gap-1.5 rounded-md border border-border px-3 py-1.5 text-sm text-foreground transition-colors hover:border-primary hover:text-primary"
            >
              <X className="h-4 w-4" /> Fechar
            </button>
          </div>
          <Thumbnails current={page} onSelect={goToPage} />
        </div>
      )}
    </div>
  )
}

function ToolButton({
  children,
  onClick,
  label,
}: {
  children: React.ReactNode
  onClick: () => void
  label: string
}) {
  return (
    <button
      onClick={onClick}
      aria-label={label}
      title={label}
      className="flex items-center gap-1.5 rounded-md border border-transparent px-2.5 py-1.5 text-xs font-medium text-muted-foreground transition-colors hover:border-border hover:bg-secondary hover:text-primary md:px-3"
    >
      {children}
    </button>
  )
}


