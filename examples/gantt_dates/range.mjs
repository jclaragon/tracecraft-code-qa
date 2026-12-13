// SVG caption for an already resolved, date-only Gantt domain.
// Works on the detached SVG or a mounted one. It does not compute a schedule.
export function labelRange(svg, begin, end) {
  for (const date of [begin, end]) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !Number.isFinite(Date.parse(date)) ||
        new Date(date).toISOString().slice(0,10) !== date) throw new RangeError("Invalid day");
  }
  if (end < begin) throw new RangeError("Reversed interval");
  const v = svg.viewBox.baseVal;
  if (v.width < 340) throw new RangeError("Caption requires 340 viewBox units");
  const caption = svg.querySelector('g[data-schedule-range]') ??
    svg.ownerDocument.createElementNS(svg.namespaceURI, "g");
  if (!caption.parentNode) {
    caption.setAttribute("data-schedule-range", "");
    v.height += 40;
    svg.append(caption);
  }
  caption.replaceChildren();
  const node = (type, attrs, content) => {
    const element = svg.ownerDocument.createElementNS(svg.namespaceURI, type);
    for (const [k, val] of Object.entries(attrs)) element.setAttribute(k, String(val));
    if (content !== undefined) element.textContent = content;
    caption.append(element);
  };
  const y = v.y + v.height - 39;
  node('rect', { x:v.x+4, y, width:v.width-8, height:37, rx:5, fill:'#0a4642' });
  for (const [name,date,x,anchor] of [
    ['Start',begin,v.x+19,'start'], ['End',end,v.x+v.width-19,'end']
  ]) {
    node("text", {x,y:y+24,fill:'#ffffff','text-anchor':anchor,
      style:'font: 600 14px Arial,sans-serif;fill:#fff'}, name+'   '+date);
  }
  return svg;
}
