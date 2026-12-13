/**
 * Prefer a selection read at copy time only when its endpoints are inside
 * this editor and the mapped source slice matches the browser's selection.
 * Leave existing source-mapping behavior alone for rich multi-line content.
 */
export function copyBounds(
  editor: HTMLElement & { value: string },
  cached: { start: number; end: number },
  resolve: () => { start: number; end: number } | null,
) {
  const live = editor.ownerDocument.getSelection();
  if (
    !live ||
    live.rangeCount !== 1 ||
    live.isCollapsed ||
    !editor.contains(live.anchorNode) ||
    !editor.contains(live.focusNode)
  ) {
    return cached;
  }
  const mapped = resolve();
  if (
    mapped &&
    Number.isInteger(mapped.start) &&
    Number.isInteger(mapped.end) &&
    mapped.start >= 0 &&
    mapped.start < mapped.end &&
    mapped.end <= editor.value.length &&
    editor.value.slice(mapped.start, mapped.end) === live.toString()
  ) {
    return mapped;
  }
  return cached;
}
