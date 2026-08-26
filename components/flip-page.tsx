"use client"

import { forwardRef } from "react"
import { pagePath } from "@/lib/magazine"

interface FlipPageProps {
  number: number
  total: number
  eager?: boolean
}

/**
 * Uma folha individual da revista. Precisa ser um componente com forwardRef
 * para que a biblioteca react-pageflip consiga controlar a virada.
 */
export const FlipPage = forwardRef<HTMLDivElement, FlipPageProps>(
  ({ number, total, eager }, ref) => {
    return (
      <div
        ref={ref}
        className="relative h-full w-full overflow-hidden bg-[#faf8f2] shadow-inner"
        data-density={number === 1 || number === total ? "hard" : "soft"}
      >
        <img
          src={pagePath(number) || "/placeholder.svg"}
          alt={`HR Magazine — página ${number}`}
          className="h-full w-full select-none object-contain"
          draggable={false}
          loading={eager ? "eager" : "lazy"}
        />
        {/* Sombra sutil na lombada para dar profundidade ao livro */}
        {number % 2 === 0 ? (
          <div className="pointer-events-none absolute inset-y-0 right-0 w-8 bg-gradient-to-l from-black/25 to-transparent" />
        ) : (
          <div className="pointer-events-none absolute inset-y-0 left-0 w-8 bg-gradient-to-r from-black/25 to-transparent" />
        )}
      </div>
    )
  },
)

FlipPage.displayName = "FlipPage"
