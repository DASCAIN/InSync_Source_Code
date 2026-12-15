(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const workspace = JSON.parse(byId('patch-data').textContent);
  const saved = JSON.parse(byId('submitted-answers').textContent);
  const fields = [];
  const hints = new Map();
  let selectedBlank = null;
  let busy = false;
  let checked = false;
  let submitted = Boolean(saved);
  let timer;
  const clueHelp = byId('clue-help').textContent;

  const escapeText = text => text.replace(/[&<>"']/g, char => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);

  function slot(number) {
    const input = document.createElement('textarea');
    input.className = 'slot';
    input.rows = 1;
    input.wrap = 'off';
    input.spellcheck = false;
    input.autocapitalize = 'off';
    input.setAttribute('aria-label', 'Patch ' + number);
    input.dataset.number = number;
    input.value = saved?.[number - 1] || '';
    const resize = () => {
      const lines = input.value.split('\n');
      input.rows = Math.min(8, lines.length);
      input.style.width = Math.max(8, Math.min(40, Math.max(...lines.map(line => line.length)) + 2)) + 'ch';
    };
    input.addEventListener('focus', () => { selectedBlank = number; });
    input.addEventListener('input', () => {
      resize();
      clearChecks();
      syncControls();
    });
    input.maxLength = 20000;
    fields[number - 1] = input;
    resize();
    return input;
  }

  // Replace only our own markers, after the shared problem formatter handles Markdown.
  let marker = 'PATCHBLANK';
  while (workspace.question.some(part => part.text?.includes(marker))) marker += 'X';
  const question = workspace.question.map(part => part.text ?? (marker + part.blank + 'END')).join('');
  byId('problem').innerHTML = formatPatchProblem(escapeText(question));
  const problem = byId('problem');
  // A selection can even cover part of a Markdown fence. Preserve those blanks in plain text.
  if (workspace.question.some(part => part.blank && !problem.textContent.includes(marker + part.blank + 'END'))) {
    problem.textContent = question;
    problem.style.whiteSpace = 'pre-wrap';
  }
  for (const title of problem.querySelectorAll('.patch-example-heading')) {
    let label = title.nextElementSibling;
    const block = document.createElement('div');
    block.className = 'example-values';
    while (label?.matches('h4') && /^(input|output)$/i.test(label.textContent)) {
      const value = label.nextElementSibling;
      if (!value?.matches('p')) break;
      const next = value.nextElementSibling;
      const row = document.createElement('div');
      row.append(label.textContent + ': ', ...value.childNodes);
      block.append(row);
      label.remove();
      value.remove();
      label = next;
    }
    if (block.childElementCount) title.after(block);
  }
  const walker = document.createTreeWalker(byId('problem'), NodeFilter.SHOW_TEXT);
  const textNodes = [];
  while (walker.nextNode()) textNodes.push(walker.currentNode);
  const splitMarker = new RegExp('(' + marker + '\\d+END)', 'g');
  for (const node of textNodes) {
    if (!node.data.includes(marker)) continue;
    const parts = node.data.split(splitMarker).map((text, i) =>
      i % 2 ? slot(Number(text.slice(marker.length, -3))) : document.createTextNode(text));
    node.replaceWith(...parts);
  }

  function highlight(line) {
    const tokens = /(#.*$|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\b(?:def|class|if|else|elif|for|in|while|return|and|or|not|is|from|import|as|break|continue|pass|raise|try|except|with|yield|None|True|False)\b|\b[A-Za-z_]\w*(?=\())/g;
    return line.split(tokens).map((token, i) => {
      const text = escapeText(token);
      if (i % 2 === 0) return text;
      const style = token.startsWith('#') ? 'comment' : /^["']/.test(token) ? 'literal'
        : /^[A-Za-z_]\w*$/.test(token) && line.slice(0, line.indexOf(token)).endsWith('def ') ? 'function' : 'keyword';
      return '<span class="' + style + '">' + text + '</span>';
    }).join('');
  }

  let lineNumber = 0;
  function codeLine() {
    const row = document.createElement('div');
    row.className = 'code-line';
    row.dataset.line = ++lineNumber;
    const source = document.createElement('span');
    source.className = 'source';
    row.append(source);
    byId('code').append(row);
    return source;
  }
  let source = codeLine();
  for (const part of workspace.code) {
    if (part.blank) {
      source.append(slot(part.blank));
    } else {
      part.text.split('\n').forEach((line, i) => {
        if (i) source = codeLine();
        source.insertAdjacentHTML('beforeend', highlight(line));
      });
    }
  }

  function publishedCases(text) {
    const cases = [];
    let example = null;
    let field = null;
    let inExamples = false;
    for (const raw of text.split('\n')) {
      const line = raw.trim().replace(/^#{1,6}\s*/, '').replace(/\*\*|\x60/g, '').trim();
      if (!line) continue;
      if (/^Example(?:s|\s+\d+)?\s*[:.)]?\s*$/i.test(line)) {
        inExamples = true;
        example = {input: '', output: ''};
        cases.push(example);
        field = null;
        continue;
      }
      if (!inExamples) continue;
      const label = line.match(/^(Input|(?:Expected\s+)?Output)\s*:\s*(.*)$/i);
      if (label) {
        field = label[1].toLowerCase() === 'input' ? 'input' : 'output';
        if (!example || (field === 'input' && example.output)) {
          example = {input: '', output: ''};
          cases.push(example);
        }
        example[field] = label[2];
      } else if (/^(?:Explanation|Constraints?|Complexity|Time complexity|Space complexity|Expected complexity|Function signature|Edge cases?)\b/i.test(line)) {
        field = null;
        if (!/^Explanation/i.test(line)) inExamples = false;
        example = null;
      } else if (example && field) {
        example[field] += (example[field] ? '\n' : '') + raw.trim();
      }
    }
    return cases.filter(item => item.input && item.output);
  }

  const examples = publishedCases(workspace.question.map(part => part.text ?? '…').join(''));
  const detail = byId('case-detail');
  function showCase(index) {
    for (const [i, button] of Array.from(byId('case-buttons').children).entries()) {
      button.setAttribute('aria-pressed', String(i === index));
    }
    detail.replaceChildren();
    for (const [label, value] of [['Input', examples[index].input], ['Expected', examples[index].output]]) {
      const heading = document.createElement('small');
      heading.textContent = label;
      const block = document.createElement('pre');
      block.textContent = value;
      detail.append(heading, block);
    }
  }
  examples.forEach((example, index) => {
    const button = document.createElement('button');
    button.textContent = 'Case ' + (index + 1);
    button.addEventListener('click', () => showCase(index));
    byId('case-buttons').append(button);
  });
  if (examples.length) showCase(0);
  else detail.textContent = 'No input/output examples are listed for this challenge.';

  function showTab(id) {
    for (const name of ['description', 'clues']) {
      const active = id === name;
      const tab = byId(name + '-tab');
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      byId(name).hidden = !active;
    }
  }
  for (const name of ['description', 'clues']) {
    const tab = byId(name + '-tab');
    tab.addEventListener('click', () => {
      showTab(name);
      if (name === 'clues' && !hints.size && !busy && !submitted) getClue();
    });
    tab.addEventListener('keydown', event => {
      if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      const next = event.key === 'Home' ? 'description' : event.key === 'End' ? 'clues'
        : name === 'clues' ? 'description' : 'clues';
      showTab(next);
      byId(next + '-tab').focus();
    });
  }

  function syncControls() {
    const filled = fields.filter(input => input.value.trim()).length;
    byId('counter').querySelector('b').textContent = filled + '/' + fields.length;
    byId('run').disabled = busy || submitted || !filled;
    byId('submit').disabled = busy || submitted || !checked;
    byId('submit').textContent = submitted ? 'Submitted' : 'Submit';
    byId('reset').disabled = busy || !fields.some(input => input.value);
    byId('get-clue').disabled = busy || submitted;
    fields.forEach(input => { input.readOnly = busy || submitted; });
  }
  function feedback(message, success = false) {
    byId('feedback').hidden = !message;
    byId('feedback').textContent = message;
    byId('feedback').classList.toggle('success', success);
  }
  function clearChecks() {
    checked = false;
    fields.forEach(input => {
      input.removeAttribute('aria-invalid');
      input.classList.remove('passed');
    });
    feedback('');
  }

  async function request(action, payload) {
    const response = await fetch(location.pathname, {
      method: 'POST',
      headers: {'Content-Type': 'application/json', 'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value},
      body: JSON.stringify({action, ...payload})
    });
    if (response.redirected) throw new Error('Your session has ended. Sign in again to continue.');
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'The request failed. Please try again.');
    return result;
  }

  async function check(action) {
    busy = true;
    syncControls();
    feedback(action === 'run' ? 'Checking your patches…' : 'Submitting your solution…');
    try {
      const result = await request(action, {answers: fields.map(input => input.value)});
      result.checks.forEach((ok, i) => {
        fields[i].classList.toggle('passed', ok);
        fields[i].setAttribute('aria-invalid', String(!ok));
      });
      checked = result.checks.every(Boolean);
      submitted = result.submitted;
      if (submitted) clearInterval(timer);
      const missed = fields.filter((input, i) => !result.checks[i]).map(input => input.dataset.number);
      selectedBlank = missed.length ? Number(missed[0]) : null;
      feedback(submitted ? 'Code Patch complete. Your solution has been saved.'
        : checked ? 'All patches match. Your solution is ready to submit.'
        : 'Review ' + (missed.length === 1 ? 'patch ' : 'patches ') + missed.join(', ') + '.', checked);
    } catch (error) {
      feedback(error instanceof SyntaxError ? 'Unable to check your patches. Please try again.' : error.message);
    } finally {
      busy = false;
      syncControls();
    }
  }
  byId('run').addEventListener('click', () => check('run'));
  byId('submit').addEventListener('click', () => check('submit'));
  byId('reset').addEventListener('click', () => {
    submitted = false;
    fields.forEach(input => { input.value = ''; input.rows = 1; input.style.width = '8ch'; });
    hints.clear();
    byId('clue-list').replaceChildren();
    byId('clue-help').textContent = clueHelp;
    startTimer();
    clearChecks();
    syncControls();
    showTab('description');
    fields[0].focus();
  });

  async function getClue() {
    const blank = selectedBlank ?? Number((fields.find(input => !input.value.trim()) || fields[0]).dataset.number);
    showTab('clues');
    byId('clues-tab').focus();
    if (hints.has(blank)) {
      byId('clue-list').prepend(hints.get(blank));
      return;
    }
    busy = true;
    syncControls();
    byId('clue-help').textContent = 'Sage is thinking about patch ' + blank + '…';
    try {
      const result = await request('clue', {blank});
      const clue = document.createElement('li');
      const heading = document.createElement('strong');
      heading.textContent = 'Patch ' + blank;
      clue.append(heading, document.createTextNode(result.clue));
      hints.set(blank, clue);
      byId('clue-list').prepend(clue);
      byId('clue-help').textContent = 'Select a different blank to ask Sage about it.';
    } catch {
      byId('clue-help').textContent = 'Sage could not load a clue. Please try again.';
    } finally {
      busy = false;
      syncControls();
    }
  }
  byId('get-clue').addEventListener('click', getClue);

  if (submitted) feedback('Code Patch complete. Your solution has been saved.', true);
  syncControls();
  function startTimer() {
    clearInterval(timer);
    const start = Date.now();
    byId('timer').hidden = false;
    byId('timer').textContent = '00:00';
    timer = setInterval(() => {
      const seconds = Math.floor((Date.now() - start) / 1000);
      byId('timer').textContent = [Math.floor(seconds / 60), seconds % 60]
        .map(value => String(value).padStart(2, '0')).join(':');
    }, 1000);
  }
  if (submitted) byId('timer').hidden = true;
  else startTimer();
})();
