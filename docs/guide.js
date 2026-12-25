// The guide works locally. Manuscript paths stay in the document and are never fetched.
(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const show = selector => { $(selector).hidden = false; };
  const reader = $('#reading');
  const body = $('#reading-body');
  const brief = $('#brief');
  const gallery = $('#gallery');
  const examples = all('.study');
  const markButton = (selector, active) => all(selector).forEach(button =>
    button.setAttribute('aria-pressed', String(button === active)));
  const lab = window.zoyaLab;
  const defaultView = lab ? 'live' : 'chart';
  let study = 'wave', mode = defaultView, reference = '';
  let timer;
  function feedback(text) {
    const line = reader.open ? $('#reader-feedback') : $('#notice');
    clearTimeout(timer);
    line.textContent = text;
    timer = setTimeout(() => { line.textContent = ''; }, 2800);
  }

  // Choosing a layout transfers only design guidance, never observations.
  const layouts = {
    wave: ['按时相分列，把曲面、误差图与对应剖面上下对齐。', '按时相分组，分列列出采样条件、误差、极值与增益。'],
    spatial: ['让图像与剖面共用取样位置，分组曲线按相同横轴对齐。', '按特征宽度分组，并列比较各取样条件。'],
    agreement: ['按方法分列，将配对散点、误差分布和分层结果对齐。', '保留分层和总体结果，在对应行标清分母及区间定义。'],
    temporal: ['按相同时间轴对齐曲线与误差热图，标明共用色限。', '按噪声水平分组，区分均值、标准差与四分位数。'],
  };
  function request() {
    const creating = brief.elements.task.value === 'create';
    const scope = brief.elements.scope.value;
    const value = id => $(id).value.trim() || $(id).placeholder;
    const sample = {fig:'代表性面板',tab:'表头和前几行',both:'代表性面板、表头和前几行'}[scope];
    const source = $('#source').value.trim();
    const items = {fig:'各面板',tab:'各列',both:'各面板和各列'}[scope];
    const keep = {fig:'全部面板',tab:'所有字段',both:'全部面板和字段'}[scope];
    const object = {fig:'科研图',tab:'论文表格',both:'论文图表'}[scope];
    return [
      '请用 zoyaplot 帮我' + (creating ? '制作' : '修改') + object + ' ' + value('#object') + '。',
      '正文和图表注释在 ' + value('#paper') + '。',
      '源数据和变量说明在 ' + value('#data') + '。',
      source && (creating ? '草图或参考材料在 ' : '原稿和批注在 ') + source + '。',
      '我希望读者重点比较 ' + value('#goal') + '。',
      reference && '版式参考（按本研究内容调整）' + reference,
      '\n先核对' + items + '的数据来源，把有疑问的地方列出来，等我确认。',
      '按论文实际栏宽试排' + sample + '，先给我看样张。等我确认内容和风格再排整版。',
      '保留原始数据和' + keep + '。若有重复，先说明合并会丢失什么。',
      '每轮另存修改稿，' + (creating ? '有前版时做同宽对照' : '和原稿同宽展示') + '，等我回复后再继续。由我确认最终版本。',
    ].filter(Boolean).join('\n');
  }
  function updateBrief() {
    const creating = brief.elements.task.value === 'create';
    const scope = brief.elements.scope.value;
    $('#object').placeholder = {fig:'[这里填写图号或名称]',tab:'[这里填写表号或名称]',both:'[这里填写图号、表号或名称]'}[scope];
    $('#original-label').textContent = creating ? '草图' : '原稿';
    $('#source').placeholder = creating ? '[草图或参考材料路径，选填]' : '[原稿或批注路径，选填]';
    $('#ref-line').hidden = !reference;
    $('#ref-line span').textContent = reference;
  }
  brief.addEventListener('change', event => {
    if (event.target.name === 'scope') {
      reference = '';
      mode = brief.elements.scope.value === 'tab' ? 'table' : study === 'wave' ? defaultView : 'chart';
      selectStudy();
    }
    updateBrief();
  });
  brief.addEventListener('submit', event => event.preventDefault());
  brief.addEventListener('reset', () => {
    reference = '';
    setTimeout(() => { mode = study === 'wave' ? defaultView : 'chart'; selectStudy(); updateBrief(); }, 0);
  });
  $('#use').onclick = () => {
    const scope = brief.elements.scope.value;
    const parts = layouts[study];
    reference = scope === 'fig' ? parts[0] : scope === 'tab' ? parts[1] :
      mode === 'pair' ? parts.join('') : parts[Number(mode === 'table')];
    updateBrief();
    feedback('已加入请求，可在预览中查看');
    if (matchMedia('(max-width: 800px)').matches) $('#request').scrollIntoView();
  };
  $('#unuse').onclick = () => { reference = ''; updateBrief(); $('#goal').focus(); };
  ['#brief','#use','.chooser','.phase-pick','#expand','#markup','#quiz .toolbar',
   '#count','.report .toolbar'].forEach(show);

  // In-page image inspection and a selectable fallback when clipboard access is unavailable.
  function openReader(title, content) {
    const isText = content.tagName === 'PRE';
    $('#reader-title').textContent = title;
    $('#reader-feedback').textContent = '';
    $('#zoom').textContent = '原始尺寸';
    $('#zoom').hidden = isText;
    $('dialog [data-copy]').hidden = !isText;
    body.className = '';
    body.replaceChildren(content);
    reader.classList.toggle('prompt', isText);
    if (!reader.open) reader.showModal();
    body.scrollTo(0, 0);
  }
  function preview() {
    const text = document.createElement('pre');
    text.textContent = request();
    openReader('协作请求', text);
  }
  $('#preview').onclick = preview;
  $('#zoom').onclick = () => {
    $('#zoom').textContent = body.classList.toggle('actual') ? '适应窗口' : '原始尺寸';
  };
  $('#close').onclick = () => reader.close();
  reader.onclick = event => { if (event.target === reader) reader.close(); };
  all('[data-zoom],#more figure>a').forEach(anchor => {
    anchor.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || !reader.showModal) return;
      event.preventDefault();
      const img = anchor.querySelector('img').cloneNode();
      img.loading = 'eager';
      openReader(anchor.closest('article')?.querySelector('h3').textContent || '同宽预览', img);
    });
  });
  all('[data-copy]').forEach(button => {
    button.addEventListener('click', async () => {
      const kind = button.dataset.copy;
      const text = kind === 'prompt' ? request() : kind === 'record' ? report() :
        button.parentElement.querySelector('pre,span').textContent;
      const incomplete = kind === 'prompt' && ['#object','#paper','#data','#goal'].some(id => !$(id).value.trim());
      try {
        await navigator.clipboard.writeText(text);
        feedback(incomplete ? '已复制模板，请补全方括号中的内容' : '已复制');
      } catch {
        const node = document.createElement('pre');
        node.textContent = text;
        openReader('手动复制', node);
        $('dialog [data-copy]').hidden = true;
        const selection = window.getSelection();
        selection.selectAllChildren(node);
        feedback('已选中文字，请手动复制');
      }
    });
  });

  function selectStudy() {
    const live = study === 'wave' && mode === 'live';
    lab?.show(live);
    $('#drag-hint').hidden = !live;
    $('[data-mode="live"]').hidden = !lab || study !== 'wave';
    $('#wave > .phase-pick').hidden = live;
    $('#wave > .caption').hidden = live;
    $('[data-mode="chart"]').textContent = study === 'wave' ? '论文原图' : '图';
    examples.forEach(item => {
      item.hidden = item.id !== study;
      item.querySelectorAll('figure').forEach(fig => { fig.hidden = mode !== 'pair' && fig.dataset.view !== mode; });
    });
    markButton('[data-demo]', $('[data-demo="'+study+'"]'));
    markButton('[data-mode]', $('[data-mode="'+mode+'"]'));
  }
  all('[data-demo]').forEach(b => b.onclick = () => {
    if (b.dataset.demo === 'wave' && study !== 'wave' && mode === 'chart') mode=defaultView;
    if (b.dataset.demo !== 'wave' && mode === 'live') mode='chart';
    study = b.dataset.demo;
    selectStudy();
    history.replaceState(null, '', '#' + study);
  });
  all('[data-mode]').forEach(b => b.onclick = () => {
    mode = b.dataset.mode;
    selectStudy();
    if (study==='wave') history.replaceState(null,'',mode==='live' ? '#wave-live' : mode==='chart' ? '#wave-paper' : '#wave');
  });

  // Calibration is relative to the exported canvas. No pixels in the original files change.
  const originalCaption = $('#wave .caption').textContent;
  function locate(view, x, y, w, h) {
    const box = document.createElement('span');
    box.setAttribute('aria-hidden','true');
    box.className = 'locator';
    Object.assign(box.style, {left:x+'%',top:y+'%',width:w+'%',height:h+'%'});
    $('#wave [data-view="'+view+'"]').append(box);
  }
  all('[data-phase]').forEach(b => b.onclick = () => {
    markButton('[data-phase]', b);
    all('.locator').forEach(el => el.remove());
    const i = Number(b.dataset.phase);
    if (!Number.isFinite(i)) {
      $('#wave .caption').textContent = originalCaption;
      return;
    }
    const x = (4.3 + i * 25.2) / 1.6;
    [[5,37],[48.7,28.5],[85.7,26]].forEach(([top,height]) => {
      locate('chart',x,top/1.17,25/1.6,height/1.17);
    });
    // Bound the three data rows by the horizontal rules in table-4.png.
    const rules = [180, 312, 442, 572, 704];
    locate('table',0.45,100*rules[i]/836,99.1,100*(rules[i+1]-rules[i])/836);
    const rms = ['0.649','0.551','0.536','0.585'][i];
    $('#wave .caption').textContent = '时相 '+(i*20)+'%　60° 窗宽的网格均方根误差为 '+rms+' mm。对照表中本组第三行与图 c 的舍入值。';
  });
  const note = $('#annotation').textContent;
  $('#markup').onclick = () => {
    const on = $('.pair').classList.toggle('marked');
    $('#markup').setAttribute('aria-pressed',String(on));
    $('#markup').textContent = on ? '隐藏批注' : '追踪 20% 时相';
    $('#annotation').textContent = on ? '红框标出 20% 时相。初稿要向右移两列找误差图，改稿沿第二列就能从曲面看到误差和剖面。' : note;
  };

  // The exercise uses the four rows in examples/audit/records.csv.
  const challenge = $('#challenge');
  const draft = {src:challenge.getAttribute('src'),alt:challenge.alt};
  const quiz = $('#quiz tbody');
  function solve(done) {
    const src = done ? 'assets/examples/coauthor_counts_660.png' : draft.src;
    challenge.src = src;
    challenge.setAttribute('height',done ? '243' : '338');
    challenge.alt = done ? '正确分组，三组依次为 3、0、1 条' : draft.alt;
    challenge.parentElement.href = src;
    $('#challenge-title').firstChild.textContent = done ? '修正稿 ' : '练习稿 ';
    $('#challenge-title span').textContent = done ? '模拟数据' : '故意含一处错误';
    $('#challenge-title').classList.toggle('ok',done);
    quiz.classList.toggle('solved',done);
    $('#grade').disabled = done;
    all('[name="record"]').forEach(input => { input.disabled = done; });
  }
  all('#quiz tr').slice(1).forEach(tr => tr.onclick = e => {
    if (e.target.tagName === 'TD') tr.querySelector('input').click();
  });
  $('#grade').onclick = () => {
    const choice = $('[name="record"]:checked');
    if (!choice) $('#answer').textContent = '请先在表里选一条记录。';
    else if (choice.value === 'demo-02') {
      solve(true);
      $('#answer').textContent = '找到了。demo-02 属于 segmental，却被计入 combined。三组应为 3、0、1。两版总数都是 4，所以还要逐组核对。';
    } else {
      $('#answer').textContent = '这条记录属于 global，图里这一组的数量与表一致。再核对另外两组。';
    }
  };
  $('#retry').onclick = () => {
    solve(false);
    all('[name="record"]').forEach(input => { input.checked = false; });
    $('#answer').textContent = '';
  };

  const checks = all('#items input');
  function updateCount() {
    $('#count').textContent = '已核对 ' + checks.filter(box => box.checked).length + ' / ' + checks.length;
  }
  checks.forEach(box => box.onchange = updateCount);
  function report() {
    return ['# 图表审核记录', '', '版本　' + ($('#version').value.trim() || '[填写版本]'),
      '状态　待作者审核', '', ...checks.map(box =>
        '- [' + (box.checked ? 'x' : ' ') + '] ' + box.parentElement.textContent.trim()),
      '', '## 审核备注', '', $('#notes').value.trim() || '[填写尚待核实的事项]',
      '', '## 作者决定', '', '姓名 [填写]　日期 [填写]　决定 [由作者填写]', ''].join('\n');
  }
  $('#download').onclick = () => {
    const a = document.createElement('a');
    a.download = 'CHECK.md';
    a.href = URL.createObjectURL(new Blob([report()],{type:'text/markdown;charset=utf-8'}));
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 10000);
  };
  const phases = all('.phase');
  const syncExpand = () => {
    $('#expand').textContent = phases.every(p => p.open) ? '全部收起' : '全部展开';
  };
  phases.forEach(p => p.addEventListener('toggle', syncExpand));
  $('#expand').onclick = () => {
    const open = phases.some(p => !p.open);
    phases.forEach(p => { p.open = open; });
    syncExpand();
  };
  const links = all('nav a');
  function active(id) {
    links.forEach(link => {
      if (link.hash === '#' + id) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    });
  }
  function jump() {
    const id = location.hash.slice(1);
    const node = document.getElementById(id);
    if (id === 'wave-live' || id === 'wave-paper') {
      study = 'wave';
      mode = id === 'wave-paper' ? 'chart' : defaultView;
      selectStudy();
      gallery.scrollIntoView();
      active('gallery');
    } else if (examples.some(ex => ex.id === id)) {
      if (id !== 'wave' && mode === 'live') mode='chart';
      study = id;
      selectStudy();
      gallery.scrollIntoView();
      active('gallery');
    } else if (node?.classList.contains('action')) {
      node.closest('.phase').open = true;
      node.scrollIntoView();
      active('steps');
    } else {
      if (id === 'more') $('#more details').open = true;
      if (id === 'types') $('#types').open = true;
      active(id || (matchMedia('(max-width:800px)').matches ? 'gallery' : 'request'));
    }
  }
  addEventListener('hashchange', jump);
  addEventListener('scroll', () => {
    const edge = $('header').offsetHeight + 60;
    const current = links.filter(link => {
      if (link.hash === '#request' && matchMedia('(min-width:801px)').matches && ['#gallery','#wave-live','#wave-paper'].includes(location.hash)) return false;
      if (link.hash === '#gallery' && matchMedia('(min-width:801px)').matches && !['#gallery','#wave-live','#wave-paper'].includes(location.hash)) return false;
      return $(link.hash).getBoundingClientRect().top <= edge;
    }).sort((a,b) => $(a.hash).getBoundingClientRect().top - $(b.hash).getBoundingClientRect().top).pop();
    if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2) active('setup');
    else if (current) active(current.hash.slice(1));
    else active(matchMedia('(max-width:800px)').matches ? 'gallery' : 'request');
  }, {passive:true});
  selectStudy();
  updateBrief();
  updateCount();
  jump();
})();
