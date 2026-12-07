function patchEditor() {
  const editor = S.patch || S.patchDraft?.value;
  if (editor) {
    editor.blanks ??= [];
    editor.questionBlanks ??= [];
  }
  return editor;
}

// Segments preserve exact whitespace and repeated expressions without placeholder tokens.
function patchSegments(field = 'code') {
  const editor = patchEditor();
  const content = editor[field];
  const blanks = field === 'code' ? editor.blanks : editor.questionBlanks;
  const parts = [];
  let cursor = 0;
  for (const {start, end} of blanks) {
    if (cursor < start) parts.push({text: content.slice(cursor, start)});
    parts.push({answer: content.slice(start, end)});
    cursor = end;
  }
  if (cursor < content.length) parts.push({text: content.slice(cursor)});
  return parts;
}

function patchPreview(field = 'code') {
  let number = 0;
  return patchSegments(field).map(part => {
    if ('text' in part) return esc(part.text);
    number++;
    return `<button type="button" class="patch-slot" data-p="unmarkpatch|${number - 1}|${field}"
      title="Restore this selection" aria-label="Unmark blank ${number}">Blank ${number} ×</button>`;
  }).join('');
}

function patchDisplay(field) {
  let number = 0;
  return patchSegments(field).map(part => 'text' in part ? part.text : `[Blank ${++number}]`).join('');
}

function patchSourceSelection(field, start, end) {
  const draft = patchEditor();
  const blanks = field === 'code' ? draft.blanks : draft.questionBlanks;
  let shift = 0;
  let sourceStart = start;
  let sourceEnd = end;
  for (const [index, blank] of blanks.entries()) {
    const displayStart = blank.start + shift;
    const markerLength = `[Blank ${index + 1}]`.length;
    const displayEnd = displayStart + markerLength;
    if (start < displayEnd && end > displayStart) return null;
    const difference = blank.end - blank.start - markerLength;
    if (start >= displayEnd) sourceStart += difference;
    if (end >= displayEnd) sourceEnd += difference;
    shift -= difference;
  }
  return {start: sourceStart, end: sourceEnd};
}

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

async function refreshPatchDraft() {
  const pending = {loading: true};
  S.patchDraft = pending;
  const repaint = () => {
    const card = $('.patch-card');
    if (card && !S.patch) card.outerHTML = patchCard();
  };
  repaint();
  try {
    const response = await fetch('{% url "voice_tutor:api_plan_patch_draft" %}', {
      method: 'POST',
      headers: {'X-CSRFToken': '{{ csrf_token|escapejs }}'},
      body: new URLSearchParams({topic: S.topic, subject: S.subj})
    });
    const data = await response.json();
    if (!response.ok || !data.patch_draft) throw new Error(data.error || 'Draft unavailable.');
    pending.value = data.patch_draft;
  } catch (error) {
    pending.error = error.message || 'Sage could not prepare the draft. Please retry.';
  } finally {
    pending.loading = false;
    if (S.patchDraft === pending) repaint();
  }
}

function patchCard() {
  const added = Boolean(S.patch);
  const editor = patchEditor();
  const loading = S.patchDraft?.loading;
  return `<section class="game-template patch-card">
    <div class="patch-header">
      <div class="game-template-copy"><b>Code Patch</b>
        <p>${loading ? 'Preparing your coding challenge…' : esc(S.patchDraft?.error || 'Highlight code and mark it as a blank. Add the game when it is ready.')}</p></div>
      <div class="patch-actions">
        ${!added ? `<button type="button" class="btn gh sm" data-p="retrypatch" ${loading ? 'disabled' : ''}>${editor ? 'Generate another' : 'Generate template'}</button>` : ''}
        <button type="button" ${!added && (loading || !editor) ? 'disabled' : ''} class="btn sm ${added ? 'gh' : ''}"
          data-p="${added ? 'removepatch' : 'addpatch'}">${added ? 'Remove game' : 'Add Code Patch'}</button>
      </div>
    </div>
    ${editor ? `<div class="patch-workspace">
      <section class="patch-pane" aria-label="Problem statement">
        <div class="patch-toolbar"><strong>Problem statement</strong></div>
        <div class="patch-question-scroll">
          <article id="patch-question-display" class="patch-problem">${formatPatchProblem(patchPreview('question'))}</article>
          <details class="patch-question-editor" ${editor.questionEditing ? 'open' : ''}>
            <summary>Edit question and select blanks</summary>
            <label for="patch-question">Question text</label>
            <textarea id="patch-question" class="inp" rows="8" maxlength="6000"
              ${editor.questionBlanks.length ? 'readonly' : ''}>${'\n' + esc(patchDisplay('question'))}</textarea>
            <button class="btn gh sm" type="button" data-p="markpatch|question">Mark question selection</button>
          </details>
        </div>
      </section>
      <section class="patch-pane" aria-label="Code editor">
        <div class="patch-toolbar">
          <label for="patch-code">Python solution</label>
          <button class="btn sm" type="button" data-p="markpatch|code">Mark as blank</button>
        </div>
        <textarea id="patch-code" class="inp patch-code" wrap="off" spellcheck="false" autocapitalize="off"
          aria-describedby="patch-help" maxlength="20000"
          ${editor.blanks.length ? 'readonly' : ''}>${'\n' + esc(patchDisplay('code'))}</textarea>
        <div class="patch-editor-footer">
          <small id="patch-help">${editor.blanks.length ? 'Select more code to add blanks. Restore the blanks below to edit the solution.' : 'Select an expression or a block of code above, then choose Mark as blank.'}</small>
          <div class="patch-blank-list" aria-label="Selected code blanks">
            ${editor.blanks.map((blank, index) => `<button type="button" class="patch-slot" data-p="unmarkpatch|${index}|code" title="Restore this code" aria-label="Restore code for blank ${index + 1}">Blank ${index + 1} ×</button>`).join('')}
          </div>
        </div>
      </section>
    </div>
` : ''}
  </section>`;
}

function patchBlankCount() {
  const editor = patchEditor();
  return editor ? editor.blanks.length + editor.questionBlanks.length : 0;
}

function markPatchBlank(field) {
  const editor = $('#patch-' + field);
  const draft = patchEditor();
  const blanks = field === 'code' ? draft.blanks : draft.questionBlanks;
  const displayStart = editor.selectionStart;
  const displayEnd = editor.selectionEnd;
  if (!editor.value.slice(displayStart, displayEnd).trim()) {
    toast('Select text in the ' + (field === 'code' ? 'solution' : 'question') + ' first.');
    editor.focus();
    return;
  }
  const selection = patchSourceSelection(field, displayStart, displayEnd);
  if (!selection) {
    toast('Select code or text outside the existing blanks.');
    editor.focus();
    return;
  }
  const {start, end} = selection;
  if (patchBlankCount() >= 32) {
    toast('Use up to 32 blanks per question.');
    return;
  }
  if (field === 'question') draft.questionEditing = true;
  blanks.push({start, end});
  blanks.sort((left, right) => left.start - right.start);
  const scrollTop = editor.scrollTop;
  const scrollLeft = editor.scrollLeft;
  page();
  const next = $('#patch-' + field);
  next.focus({preventScroll: true});
  next.setSelectionRange(displayStart, displayStart);
  next.scrollTop = scrollTop;
  next.scrollLeft = scrollLeft;
}
