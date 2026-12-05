(() => {
  'use strict';
  const key = 'taha.sixth.math-review.v1';
  const byId = id => document.getElementById(id);
  const form = byId('rm-form');
  if (!form) return;
  const questions = Array.from(form.querySelectorAll('[data-q]'));
  const result = byId('rm-result');
  const progress = byId('rm-progress');
  const resume = byId('rm-resume');
  const misses = byId('rm-misses');
  const list = byId('rm-miss-list');
  const answers = Object.create(null);
  let submitted = false;
  const unavailable = () => { byId('rm-privacy').textContent = 'الحفظ مو متاح بهذا المتصفح. تگدر تحل وتصحّح، بس التقدّم ما يبقى إذا سكّرت الصفحة.'; };
  try {
    const saved = JSON.parse(localStorage.getItem(key) || 'null');
    if (saved && typeof saved === 'object' && saved.answers && typeof saved.answers === 'object') {
      for (const q of questions) {
        const id = q.dataset.q;
        const value = saved.answers[id];
        if (typeof value !== 'string' || !/^[012]$/.test(value)) continue;
        const radio = q.querySelector('input[value="' + value + '"]');
        if (radio) { radio.checked = true; answers[id] = value; }
      }
      submitted = saved.submitted === true && questions.every(q => answers[q.dataset.q] !== undefined);
    }
  } catch { unavailable(); }
  const count = () => Object.keys(answers).length;
  const fmt = n => new Intl.NumberFormat('ar-IQ').format(n);
  function save() {
    try { localStorage.setItem(key, JSON.stringify({answers, submitted})); }
    catch { unavailable(); }
  }
  function render() {
    progress.textContent = 'جاوبت ' + fmt(count()) + ' من ' + fmt(questions.length) + ' أسئلة.';
    resume.hidden = count() === 0;
    list.replaceChildren();
    let score = 0;
    for (const q of questions) {
      const id = q.dataset.q;
      const feedback = q.querySelector('.rm-feedback');
      feedback.hidden = !submitted;
      if (!submitted) continue;
      const isCorrect = answers[id] === q.dataset.answer;
      q.querySelector('.rm-mark').textContent = isCorrect ? 'إجابة صحيحة.' : 'هنا تحتاج مراجعة.';
      if (isCorrect) { score += 1; continue; }
      const li = document.createElement('li');
      const a = document.createElement('a');
      a.href = feedback.querySelector('a').getAttribute('href');
      a.textContent = q.querySelector('legend').textContent + ': افتح الشرح';
      li.append(a);
      list.append(li);
    }
    misses.hidden = !submitted || score === questions.length;
    if (submitted) {
      result.textContent = 'نتيجتك: ' + fmt(score) + ' من ' + fmt(questions.length) + (score === questions.length ? '. كل الإجابات صحيحة.' : '. راجع المواضيع الموضّحة أدناه.');
    }
  }
  function focusNext() {
    const q = questions.find(item => answers[item.dataset.q] === undefined);
    if (q) q.querySelector('input').focus();
    else if (submitted) result.focus();
    else form.querySelector('button[type="submit"]').focus();
  }
  form.addEventListener('change', event => {
    const input = event.target;
    if (!input.matches('input[type="radio"]')) return;
    const q = input.closest('[data-q]');
    if (!q) return;
    answers[q.dataset.q] = input.value;
    submitted = false;
    result.textContent = '';
    save();
    render();
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    if (count() < questions.length) {
      result.textContent = 'كمّل الإجابات الباقية حتى تشوف التصحيح.';
      focusNext();
      return;
    }
    submitted = true;
    save();
    render();
    result.focus();
  });
  resume.addEventListener('click', focusNext);
  byId('rm-reset').addEventListener('click', () => {
    form.reset();
    for (const id of Object.keys(answers)) delete answers[id];
    submitted = false;
    result.textContent = 'انمسح التقدّم. تگدر تبدي من جديد.';
    try { localStorage.removeItem(key); } catch { unavailable(); }
    render();
    focusNext();
  });
  render();
})();
