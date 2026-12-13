import React from 'react';
import { createRoot } from 'react-dom/client';
import MarkdownTextInput from './node_modules/@expensify/react-native-live-markdown/src/MarkdownTextInput.web';
import parseExpensiMark from './node_modules/@expensify/react-native-live-markdown/src/parseExpensiMark';
import { getCurrentCursorPosition } from './node_modules/@expensify/react-native-live-markdown/src/web/utils/cursorUtils';
function snap(event, extra = {}) {
  const node = document.querySelector('[role=textbox]') as any;
  if (!node) return {};
  const sel = getSelection();
  const range = sel?.rangeCount ? sel.getRangeAt(0) : undefined;
  const endpoint = (n?: Node, o?: number) =>
    n ? [n.nodeName, (n as Element).getAttribute?.('data-type') || '', o] : null;
  const t = {
    event,
    native: sel?.toString(),
    cached: node.selection && { ...node.selection },
    computed: node.tree ? getCurrentCursorPosition(node) : null,
    from: endpoint(range?.startContainer, range?.startOffset),
    to: endpoint(range?.endContainer, range?.endOffset),
    dom: node.textContent,
    value: node.value,
    ...extra,
  };
  (window as any).events.push(t);
  return t;
}
Object.assign(window, { events: [], snap });
for (const kind of ['input', 'beforeinput', 'copy', 'selectionchange', 'mouseup', 'keydown']) {
  document.addEventListener(
    kind,
    (e: any) => {
      snap(kind, {
        inputType: e.inputType,
        key: e.key,
        targets: e
          .getTargetRanges?.()
          .map((r: StaticRange) => [
            r.startContainer.nodeName,
            r.startOffset,
            r.endContainer.nodeName,
            r.endOffset,
          ]),
      });
    },
    true,
  );
}
function App() {
  const controlled = location.hash === '#controlled';
  const [text, setText] = React.useState('');
  const [selection, setSelection] = React.useState({ start: 0, end: 0 });
  const onSelect = (event: any) => {
    snap('react-select');
    if (controlled) setSelection({ ...event.nativeEvent.selection });
  };
  return (
    <>
      <h2>Editor copy regression test</h2>
      <MarkdownTextInput
        value={text}
        onChangeText={setText}
        onSelectionChange={onSelect}
        selection={controlled ? selection : undefined}
        parser={parseExpensiMark}
        style={{ fontSize: 24, width: 620, padding: 12, minHeight: 80 }}
        multiline
        autoCorrect={false}
        spellCheck={false}
      />
      <p id="outcome">{text}</p>
    </>
  );
}
createRoot(document.getElementById('root')!).render(<App />);
