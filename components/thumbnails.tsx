"use client"

import { pages, pagePath } from "@/lib/magazine"

interface ThumbnailsProps {
  current: number
  onSelect: (num: number) => void
}

export function Thumbnails({ current, onSelect }: ThumbnailsProps) {
  return (
    <div className="flex-1 overflow-y-auto px-4 py-6 md:px-8">
      <div className="mx-auto grid max-w-6xl grid-cols-3 gap-3 sm:grid-cols-4 md:grid-cols-6 lg:grid-cols-8">
        {pages.map((num) => {
          const active = num === current + 1
          return (
            <button
              key={num}
              onClick={() => onSelect(num)}
              className={`group relative overflow-hidden rounded-md border-2 bg-card transition-all hover:-translate-y-0.5 ${
                active
                  ? "border-primary ring-2 ring-primary/40"
                  : "border-transparent hover:border-primary/60"
              }`}
              aria-label={`Ir para a página ${num}`}
            >
              <img
                src={pagePath(num) || "/placeholder.svg"}
                alt={`Miniatura da página ${num}`}
                loading="lazy"
                className="aspect-[0.707] w-full object-cover"
              />
              <span className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent px-1 py-1 text-center text-[10px] font-semibold text-primary">
                {num}
              </span>
            </button>
          )
        })}
      </div>
    </div>
  )
}
