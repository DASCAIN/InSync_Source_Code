// Input is escaped text, optionally containing our own blank buttons.
function formatPatchProblem(safeText) {
  const blocks = [];
  let code = null;
  const inline = text => text
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  for (const line of safeText.split('\n')) {
    const text = line.trim();
    if (text.startsWith('```')) {
      if (code === null) code = [];
      else { blocks.push('<pre><code>' + code.join('\n') + '</code></pre>'); code = null; }
      continue;
    }
    if (code !== null) { code.push(line); continue; }
    if (!text || /^[-*_]{3,}$/.test(text)) continue;
    const plain = text.replace(/^#{1,6}\s+/, '').replace(/\*\*/g, '');
    const title = plain.match(/^Title\s*:\s*(.+)$/i);
    const difficulty = plain.match(/^Difficulty\s*:\s*(Easy|Medium|Hard)\s*$/i);
    const section = plain.match(/^(Problem(?: statement| description)?|Description|Examples?|Example\s+\d+|Constraints|Function signature|Input(?: definition| format|s)?|Output(?: definition| format|s)?|Explanation|Expected complexity|Time(?: and space)? complexity|Space complexity|Edge cases?)\s*(?::\s*(.*))?$/i);
    const openingTitle = blocks.length === 0 && !section && !difficulty && plain.length <= 100;
    if (title || /^#\s+/.test(text) || openingTitle) {
      blocks.push('<h3>' + inline(title ? title[1] : plain) + '</h3>');
    } else if (difficulty) {
      blocks.push('<span class="patch-difficulty">' + difficulty[1] + '</span>');
    } else if (section) {
      const example = /^Example/i.test(section[1]);
      blocks.push('<h4' + (example ? ' class="patch-example-heading"' : '') + '>' + section[1] + '</h4>');
      if (section[2]) blocks.push('<p>' + inline(section[2]) + '</p>');
    } else if (/^#{2,6}\s+/.test(text)) {
      blocks.push('<h4>' + inline(plain) + '</h4>');
    } else if (/^[-*]\s+/.test(text)) {
      blocks.push('<ul><li>' + inline(text.replace(/^[-*]\s+/, '')) + '</li></ul>');
    } else {
      blocks.push('<p>' + inline(text) + '</p>');
    }
  }
  if (code !== null) blocks.push('<pre><code>' + code.join('\n') + '</code></pre>');
  return blocks.join('');
}
