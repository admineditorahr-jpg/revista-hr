"use client"

import { type MutableRefObject } from "react"
// @ts-expect-error - react-pageflip não expõe tipos completos
import HTMLFlipBook from "react-pageflip"
import { FlipPage } from "./flip-page"
import { pages } from "@/lib/magazine"

interface FlipbookProps {
  width: number
  height: number
  portrait: boolean
  flipRef: MutableRefObject<any>
  onFlip: (pageIndex: number) => void
  onInit: () => void
}

export default function Flipbook({
  width,
  height,
  portrait,
  flipRef,
  onFlip,
  onInit,
}: FlipbookProps) {
  return (
    <HTMLFlipBook
      ref={flipRef}
      width={width}
      height={height}
      size="fixed"
      minWidth={260}
      maxWidth={900}
      minHeight={360}
      maxHeight={1400}
      showCover
      usePortrait={portrait}
      mobileScrollSupport
      maxShadowOpacity={0.5}
      drawShadow
      flippingTime={700}
      useMouseEvents
      swipeDistance={30}
      showPageCorners
      clickEventForward={false}
      className="hr-flipbook"
      style={{}}
      startPage={0}
      autoSize={false}
      startZIndex={0}
      disableFlipByClick={false}
      onFlip={(e: { data: number }) => onFlip(e.data)}
      onInit={onInit}
    >
      {pages.map((num) => (
        <FlipPage
          key={num}
          number={num}
          total={pages.length}
          eager={num <= 2}
        />
      ))}
    </HTMLFlipBook>
  )
}
