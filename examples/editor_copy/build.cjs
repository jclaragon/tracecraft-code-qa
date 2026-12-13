'use strict';
const build = require('esbuild');
const fs = require('node:fs');
const path = require('node:path');
const corrected = process.argv.includes('--corrected');
const name = corrected ? 'fixed' : 'app';
const entry = 'MarkdownTextInput.web.tsx';
let changed = 0;
const plugin = {
  name: 'copy-selection-test',
  setup(builder) {
    builder.onLoad({ filter: /MarkdownTextInput\.web\.tsx$/ }, (args) => {
      const expected = path.resolve('node_modules/@expensify/react-native-live-markdown/src', entry);
      if (args.path !== expected) throw Error('Unexpected component');
      const input = fs.readFileSync(args.path, 'utf8');
      const original =
        'const text = divRef.current?.value.substring(contentSelection.current.start, contentSelection.current.end);';
      if (input.split(original).length !== 2) throw Error('Expected one matching handler');
      const hook = [
        'const node = divRef.current;',
        'const bounds = e.type === "copy" ? copyBounds(node, contentSelection.current, () => getCurrentCursorPosition(node)) : contentSelection.current;',
        'const text = node.value.substring(bounds.start, bounds.end);',
      ].join('\n      ');
      changed++;
      return {
        loader: 'tsx',
        contents:
          'import {copyBounds} from ' +
          JSON.stringify(path.resolve('selection.ts')) +
          ';\n' +
          input.replace(original, hook),
      };
    });
  },
};
(async () => {
  await build.build({
    entryPoints: ['app.tsx'],
    bundle: true,
    platform: 'browser',
    alias: { 'react-native': 'react-native-web' },
    define: {
      'process.env.NODE_ENV': '"production"',
      global: 'globalThis',
      __DEV__: 'false',
      'global.process.env.JEST_WORKER_ID': 'undefined',
    },
    outfile: 'out/' + name + '.js',
    resolveExtensions: ['.web.tsx', '.web.ts', '.web.js', '.js', '.ts', '.tsx', '.json'],
    plugins: corrected ? [plugin] : [],
    logLevel: 'warning',
  });
  if (changed !== Number(corrected)) throw Error('Wrong transformation count');
  fs.writeFileSync(
    'out/' + name + '.html',
    `<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'"><link rel="stylesheet" href="${name}.css"></head><body style="margin:50px;font-family:system-ui"><div id="root"></div><script src="${name}.js"></script></body></html>`,
  );
})().catch((e) => {
  console.error(e.message);
  process.exitCode = 1;
});
