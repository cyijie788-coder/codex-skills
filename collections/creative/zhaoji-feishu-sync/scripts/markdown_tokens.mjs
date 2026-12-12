import { marked } from './vendor/marked/marked.mjs';
let source = '';
for await (const chunk of process.stdin) source += chunk;
function decorate(tokens) {
  for (const token of tokens) {
    if (token.type === 'blockquote') {
      const m = token.text.match(/^\[!([^\]]+)\][+-]?(?:[ \t]+([^\n]*))?(?:\n|$)/);
      if (m) {
        token.callout = { kind: m[1].toLowerCase(), title: m[2] || '' };
        token.tokens = marked.lexer(token.text.slice(m[0].length), { gfm: true });
      }
    }
    if (token.tokens) decorate(token.tokens);
    if (token.items) decorate(token.items);
  }
  return tokens;
}
process.stdout.write(JSON.stringify(decorate(marked.lexer(source, { gfm: true }))));
