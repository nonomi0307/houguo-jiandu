/* ============================================================
   侯国简牍 · 数字叙事与知识图谱
   app.js —— 无框架、无依赖，原生 JS
   模块：数据索引 / 卷轴叙事渲染 / 知识图谱（Canvas 力导向）/
        释文对比 / 风格指标统计 / 检索 / 溯源表
   ============================================================ */

(function () {
  'use strict';

  /* ---------- 0. 数据索引 ---------- */
  const E = DATA.entities;
  const R = DATA.relations;
  const S = DATA.slips;
  const SR = DATA.sources;
  const N = DATA.narratives;
  const TERMS = DATA.terms.terms;

  const eById = Object.create(null);
  E.forEach(function (e) { eById[e.id] = e; });
  const sById = Object.create(null);
  S.forEach(function (s) { sById[s.id] = s; });
  const srcById = Object.create(null);
  SR.forEach(function (s) { srcById[s.id] = s; });

  const THEME = {
    site: { label: '封土之下', color: '#a98441' },
    gov: { label: '侯国治理', color: '#9c2f22' },
    cal: { label: '天文历法', color: '#3c5c54' },
    food: { label: '饮食烹饪', color: '#b06a2c' },
    occ: { label: '法律方术', color: '#5b4a7a' }
  };

  const ESC = function (t) {
    return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  };

  /* 引用角标：来源编号 -> 可点击小标 */
  function cite(ids) {
    if (!ids) return '';
    return String(ids).split(',').map(function (id) {
      id = id.trim().replace(/^\[|\]$/g, '');
      const s = srcById[id];
      if (!s) return '';
      return '<a class="cite" href="#sources" data-src="' + id + '" title="' + ESC(s.short) + '">' + id.replace('src_', '') + '</a>';
    }).join('');
  }

  /* ---------- 1. 风格指标（与研究脚本 tools/metrics.py 使用同一算法） ---------- */
  function metrics(text) {
    const han = (text.match(/[\u4e00-\u9fa5]/g) || []).length;
    const sents = text.split(/[。！？；\n]/).filter(function (s) { return s.replace(/\s/g, '').length > 1; }).length;
    let hits = 0;
    TERMS.forEach(function (t) {
      const m = text.match(new RegExp(t, 'g'));
      if (m) hits += m.length;
    });
    const second = (text.match(/[你您]/g) || []).length;
    return {
      han: han,
      sents: sents,
      avg: sents ? +(han / sents).toFixed(1) : 0,
      density: han ? +(hits / han * 1000).toFixed(1) : 0,
      second: second
    };
  }

  /* ---------- 2. 卷首 ---------- */
  const HERO_STRIPS = [
    { no: '简99', t: '廷到長安道函谷三千二百一十九里其四百卅二里沅水' },
    { no: '简58', t: '小耗軍旅逆者偏將死爲嗇夫者廢徙者枝子死' },
    { no: '简46', t: '入糯米半升肉醬滓薑鵠腹中乃釀之沸和以美酒鹽棗' },
    { no: '简101', t: '泣聚戶百卅四口五百廿一人' }
  ];

  function heroHTML() {
    const strips = HERO_STRIPS.map(function (s, i) {
      return '<div class="strip' + (i === 3 ? ' short' : '') + '"><span class="no">' + s.no + '</span>' + ESC(s.t.slice(0, 22)) + '</div>';
    }).join('');
    return '' +
      '<div class="hero">' +
      '<div class="seal"><span>沅</span><span>陵</span><span>侯</span><span>简</span></div>' +
      '<div class="eyebrow">Digital Narrative · Knowledge Graph · 2026</div>' +
      '<h1>一国之簿，<em>一侯之食</em><br>西汉早期侯国简牍的数字叙事</h1>' +
      '<p class="sub">以沅陵虎溪山一号汉墓（第一代沅陵侯吴阳）为轴，以阜阳双古堆、长沙马王堆为参照，把《计簿》《阎昭》《食方》三类简牍拆成四张小型知识图谱，沿七个叙事节点逐卷展开。</p>' +
      '<div class="meta">' +
      '<span><b>3</b> 座列侯墓葬</span>' +
      '<span><b>4</b> 张知识图谱子图</span>' +
      '<span><b>' + S.length + '</b> 条简牍释文对比</span>' +
      '<span><b>3</b> 套 AIGC 受众解说词</span>' +
      '<span><b>' + SR.length + '</b> 条可追溯来源</span>' +
      '</div>' +
      '<div class="strip-row">' + strips + '</div>' +
      '</div>';
  }

  /* ---------- 3. 卷 ---------- */
  function factsHTML(facts) {
    return '<div class="facts">' + facts.map(function (f) {
      return '<div class="fact"><span class="k">' + ESC(f.k) + '</span><span class="v">' + ESC(f.v) + cite(f.s) + '</span></div>';
    }).join('') + '</div>';
  }

  function tabsHTML(sc) {
    const tabs = N.audiences.map(function (a, i) {
      return '<button class="tab' + (i === 0 ? ' on' : '') + '" data-sc="' + sc.id + '" data-aud="' + a.id + '">' + ESC(a.label) + '</button>';
    }).join('');
    const first = N.audiences[0];
    return '' +
      '<div class="tabs">' + tabs + '</div>' +
      '<div class="narr-box" data-narr="' + sc.id + '">' + paragraphs(sc, first.id) + '</div>' +
      '<p class="preset">当前受众预设：' + ESC(first.preset) + '</p>' +
      metricsHTML(sc);
  }

  function paragraphs(sc, aud) {
    const item = sc.narr.filter(function (n) { return n.aud === aud; })[0];
    if (!item) return '';
    return item.text.split('\n').map(function (p) { return '<p>' + ESC(p) + '</p>'; }).join('');
  }

  function metricsHTML(sc) {
    const rows = sc.narr.map(function (n) {
      const m = metrics(n.text);
      const aud = N.audiences.filter(function (a) { return a.id === n.aud; })[0];
      return '<tr><td>' + ESC(aud.label) + '</td><td>' + m.han + '</td><td>' + m.sents +
        '</td><td>' + m.avg + '</td><td>' + m.density +
        '<span class="bar" style="width:' + Math.min(80, m.density * 2.2) + 'px"></span></td><td>' + m.second + '</td></tr>';
    }).join('');
    return '' +
      '<div class="metrics"><table>' +
      '<thead><tr><th>受众版本</th><th>汉字数</th><th>句数</th><th>平均句长</th><th>术语密度（‰）</th><th>第二人称</th></tr></thead>' +
      '<tbody>' + rows + '</tbody></table></div>' +
      '<p class="style-note"><b>风格差异：</b>' + ESC(sc.styleNote) + '</p>' +
      '<p class="preset">指标由页面脚本实时统计：汉字数＝汉字字符数；句＝以“。！？；换行”切分；术语密度＝命中术语表（' + TERMS.length + ' 个简牍学与秦汉史术语）的次数 ÷ 汉字数 × 1000；第二人称＝“你/您”出现次数。</p>';
  }

  function slipsHTML(list, scId) {
    if (!list.length) {
      if (scId === 'j5') {
        return '<div class="slip"><div class="slip-head"><span class="doc">本卷无释文对比</span><span>数据缺口</span></div>' +
          '<div class="slip-note">阜阳双古堆《万物》《刑德》《日书》等篇的释文尚未逐条整理进本项目的可比对表，故本卷以篇目与规模表呈现。' +
          '这不是遗漏，而是本项目刻意保留的边界：<b>没有可靠释文，就不做“原文—今译”的对照</b>。' +
          '缺口本身就是结论的一部分，见本节末的清单。</div></div>';
      }
      return '<div class="slip"><div class="slip-head"><span class="doc">本卷为总起</span><span>释文对比见卷二至卷四</span></div>' +
        '<div class="slip-note">卷一承担“为什么从这里开始”的说明：墓葬、墓主与三类简牍的出土关系。' +
        '具体的“原文—释文—今译”对照，按三类简牍分置于卷二（治理）、卷三（数术）、卷四（饮食）。</div></div>';
    }
    return '<div class="slip-list">' + list.map(function (id) {
      const s = sById[id];
      if (!s) return '';
      return '' +
        '<div class="slip" id="slip-' + s.id + '">' +
        '<div class="slip-head"><span class="doc">' + ESC(s.doc) + ' · ' + ESC(s.no) + '</span><span>' + ESC(s.id) + ' · ' +
        ESC(s.theme === 'gov' ? '侯国治理' : s.theme === 'cal' ? '天文历法' : s.theme === 'food' ? '饮食烹饪' : '法律方术') + '</span></div>' +
        '<div class="slip-body">' +
        '<div class="col"><h5>原简摹录</h5><div class="glyph">' + ESC(s.glyph) + '</div></div>' +
        '<div class="col"><h5>释文</h5>' + ESC(s.reading) + '</div>' +
        '<div class="col"><h5>今译</h5><div class="modern">' + ESC(s.modern) + '</div></div>' +
        '</div>' +
        '<div class="slip-note"><b>按</b>　' + ESC(s.note) + cite(s.source) + '</div>' +
        '</div>';
    }).join('') + '</div>';
  }

  function sceneHTML(list) {
    return '<div class="scene-grid">' + list.map(function (x) {
      return '<div class="scene"><span class="k">' + ESC(x.k) + '</span>' + ESC(x.v) + cite(x.s) + '</div>';
    }).join('') + '</div>';
  }

  function kgHTML(theme, id, allChips) {
    let chips;
    if (allChips) {
      chips = '<button class="chip' + (theme === 'all' ? ' on' : '') + '" data-kgt="all">全部四图</button>' +
        Object.keys(THEME).filter(function (k) { return k !== 'site'; }).map(function (k) {
          return '<button class="chip' + (theme === k ? ' on' : '') + '" data-kgt="' + k + '">' + THEME[k].label + '</button>';
        }).join('');
    } else {
      chips = '<button class="chip on" data-kgt="' + theme + '">' + (THEME[theme] ? THEME[theme].label : '全部') + '</button>' +
        '<button class="chip" data-kgt="all">全部四图</button>';
    }
    return '' +
      '<div class="kg" data-kg="' + theme + '" id="kg-' + id + '">' +
      '<div class="kg-toolbar">' +
      '<span>交互查询：拖拽节点看关系，单击查看释义与出处</span>' + chips +
      '</div>' +
      '<canvas></canvas>' +
      '<div class="kg-legend"><span><i style="background:#9c2f22"></i>文书 / 制度</span><span><i style="background:#3c5c54"></i>数术 / 概念</span><span><i style="background:#b06a2c"></i>食材 / 烹饪</span><span><i style="background:#a98441"></i>墓葬 / 人物</span><span><i style="background:#5b4a7a"></i>方技 / 缺口</span></div>' +
      '</div>' +
      '<div class="kg-detail" data-kgd="' + id + '"><p class="empty">点击图中任一节点，此处显示其释义、关联关系与来源。</p></div>';
  }

  function sectionHTML(sc) {
    const themeName = THEME[sc.theme] ? THEME[sc.theme].label : '';
    let out = '' +
      '<section class="scroll-sec wrap fade" id="' + sc.id + '">' +
      '<div class="sec-head"><span class="sec-no">' + ESC(sc.no) + '</span><h2 class="sec-title">' + ESC(sc.title) + '</h2></div>' +
      '<p class="sec-kicker">' + ESC(sc.kicker) + '</p>' +
      '<p class="lead">' + ESC(sc.lead) + '</p>' +
      '<div class="quote">' + ESC(sc.quote) + '<span class="src">— ' + ESC(sc.quoteFrom) + '</span></div>';

    out += '<div class="block-title">一 · 事实与出处</div>' + factsHTML(sc.facts);
    out += '<div class="block-title">二 · AIGC 解说词：三种受众预设</div>' + tabsHTML(sc);
    out += '<div class="block-title">三 · 简牍原文 · 释文 · 今译</div>' + slipsHTML(sc.slips || [], sc.id);
    out += '<div class="block-title">四 · 知识图谱子图：' + ESC(themeName) + '</div>' + kgHTML(sc.theme, sc.id);
    out += '<div class="block-title">五 · 出土场景信息</div>' + sceneHTML(sc.scene);
    if (sc.id === 'j5') out += gapHTML();
    out += '</section>';
    return out;
  }

  /* ---------- 4. 图谱总览 / 检索 / 溯源 ---------- */
  function overviewHTML() {
    const cards = Object.keys(THEME).map(function (k) {
      const n = E.filter(function (e) { return e.theme === k; }).length;
      return '<div class="card"><span class="n">' + n + ' 个实体</span><h4>' + THEME[k].label + '</h4><p>' + glossOf(k) + '</p></div>';
    }).join('');
    return '' +
      '<section class="scroll-sec wrap fade" id="overview">' +
      '<div class="sec-head"><span class="sec-no">总览</span><h2 class="sec-title">四张子图怎么拼成一张网</h2></div>' +
      '<p class="lead">四个子图不是四个孤立的知识库：它们共享同一批墓葬、人物与政区节点。虎溪山一号汉墓同时是《计簿》《阎昭》《食方》的出土单位，' +
      '沅陵侯国则把户口田亩与“侯廷到长安”的里程串在同一份簿籍里；切到“全部四图”可以观察这种共享。</p>' +
      '<div class="overview">' + cards + '</div>' +
      '<div class="block-title">全图检索</div>' +
      '<div class="search-bar"><input id="q" type="search" placeholder="输入关键词：牛 / 长安 / 小耗 / 复算 / 天鹅 …" aria-label="检索实体与简牍释文"><span class="hits" id="hits"></span></div>' +
      '<div class="hit-list" id="hitlist"></div>' +
      '<div class="block-title">知识图谱总图</div>' + kgHTML('all', 'overview', true) +
      '</section>';
  }

  function glossOf(k) {
    return {
      site: '墓葬、人物、政区与出土单位：全网的锚点。',
      gov: '《计簿》所见户口、田亩、牲畜、里程与身分统计。',
      cal: '《阎昭》所见择日、神煞与五行相胜的知识框架。',
      food: '《食方》所见食材、调味、烹饪动词与器具。',
      occ: '方技、数术与“未见成篇律令”的缺口。'
    }[k] || '';
  }

  function gapHTML() {
    const rows = N.gapTable.map(function (r) {
      return '<tr><td>' + ESC(r.doc) + '</td><td>' + ESC(r.scale) + '</td><td>' + ESC(r.use) + cite(r.s) + '</td></tr>';
    }).join('');
    return '<div class="block-title">附 · 阜阳双古堆M1 文献清单（部分）</div>' +
      '<table class="plain"><thead><tr><th>篇目</th><th>规模</th><th>内容与用途</th></tr></thead><tbody>' + rows + '</tbody></table>';
  }

  function methodHTML() {
    const m = N.method;
    const li = function (arr) { return arr.map(function (t) { return '<li>' + ESC(t) + '</li>'; }).join(''); };
    return '' +
      '<section class="scroll-sec wrap fade" id="method">' +
      '<div class="sec-head"><span class="sec-no">方法</span><h2 class="sec-title">怎么做的，以及不做什么</h2></div>' +
      '<p class="lead">数字人文项目最容易犯的错，是把“看起来完整”当成“研究完成”。本页把边界写在前面。</p>' +
      '<div class="block-title">一 · 收录范围与释文依据</div><ul class="method">' + li(m.scope) + '</ul>' +
      '<div class="block-title">二 · AIGC 解说词的生成与比对</div><ul class="method">' + li(m.aigc) + '</ul>' +
      '<div class="block-title">三 · 已知局限</div><ul class="method">' + li(m.limits) + '</ul>' +
      '</section>';
  }

  function sourcesHTML() {
    const rows = SR.map(function (s) {
      const link = s.url && s.url.indexOf('http') === 0
        ? '<a href="' + ESC(s.url) + '" target="_blank" rel="noopener">打开</a>'
        : '<span style="color:#7d7167">书刊</span>';
      return '<tr id="src-' + s.id + '"><td>' + s.id.replace('src_', '') + '</td><td>' + ESC(s.short) + '</td><td>' + ESC(s.full) + '</td><td>' + ESC(s.note) + '</td><td>' + link + '</td></tr>';
    }).join('');
    return '' +
      '<section class="scroll-sec wrap fade" id="sources">' +
      '<div class="sec-head"><span class="sec-no">溯源</span><h2 class="sec-title">来源表</h2></div>' +
      '<p class="lead">页面中每一处角标（如 ' + cite('src_whu') + '）都对应下表中的一条。所有链接为公开可访问地址；专著与典籍注明版本，不提供链接。</p>' +
      '<table class="plain"><thead><tr><th>编号</th><th>文献</th><th>出处</th><th>用于</th><th>链接</th></tr></thead><tbody>' + rows + '</tbody></table>' +
      '<p class="preset">访问日期：2026-12-27。引用格式建议：作者/机构《篇名》，出处，发布时间，URL（2026-12-27 访问）。</p>' +
      '</section>';
  }

  /* ---------- 5. 知识图谱：Canvas 力导向 ---------- */
  const Graphs = [];

  function buildGraph(theme) {
    const nodes = [], idx = Object.create(null);
    const edges = [];

    function add(e) {
      if (idx[e.id] == null) {
        idx[e.id] = nodes.length;
        nodes.push({ id: e.id, e: e, x: 0, y: 0, vx: 0, vy: 0, deg: 0 });
      }
      return idx[e.id];
    }

    // 子图取法：主题内实体 + 一跳内的“锚点”（墓葬/人物/政区），不做传递闭包，
    // 否则四个子图会被全网的连通性拉成一张图（Demo 阶段踩过的坑）。
    let pool;
    if (theme === 'all') {
      pool = E.slice();
    } else {
      const core = E.filter(function (e) { return e.theme === theme; });
      const coreIds = Object.create(null);
      core.forEach(function (e) { coreIds[e.id] = 1; });
      const keep = Object.create(null);
      core.forEach(function (e) { keep[e.id] = 1; });
      R.forEach(function (r) {
        let other = null;
        if (coreIds[r.head]) other = r.tail;
        else if (coreIds[r.tail]) other = r.head;
        if (!other) return;
        const oe = eById[other];
        if (!oe) return;
        if (theme === 'site') {
          if (oe.type === '文书') keep[other] = 1;
        } else if (oe.theme === 'site') {
          keep[other] = 1;
        }
      });
      pool = E.filter(function (e) { return keep[e.id]; });
    }
    pool.forEach(add);

    R.forEach(function (r) {
      const a = idx[r.head], b = idx[r.tail];
      if (a == null || b == null) return;
      edges.push({ a: a, b: b, rel: r.rel });
      nodes[a].deg++; nodes[b].deg++;
    });

    // 主题中心与初始位置
    const themeKeys = ['site', 'gov', 'cal', 'food', 'occ'];
    const centers = {};
    const w = 1, h = 1;
    themeKeys.forEach(function (k, i) {
      const ang = (Math.PI * 2 * i) / themeKeys.length - Math.PI / 2;
      centers[k] = { x: 0.5 + Math.cos(ang) * 0.3, y: 0.5 + Math.sin(ang) * 0.3 };
    });

    nodes.forEach(function (n) {
      if (theme === 'all') {
        const c = centers[n.e.theme] || { x: 0.5, y: 0.5 };
        n.hx = c.x + (Math.random() - 0.5) * 0.17;
        n.hy = c.y + (Math.random() - 0.5) * 0.17;
      } else {
        // 度数越高的节点越靠中心，形成“以文书为核心”的放射结构
        const ang = Math.random() * Math.PI * 2;
        const rr = 0.07 + 0.40 / (1 + n.deg * 0.30);
        n.hx = 0.5 + Math.cos(ang) * rr * 1.55;
        n.hy = 0.5 + Math.sin(ang) * rr;
      }
      n.x = w * n.hx; n.y = h * n.hy;
      n.vx = n.vy = 0;
    });

    return { nodes: nodes, edges: edges, theme: theme, centers: centers };
  }

  function mountGraph(el) {
    const canvas = el.querySelector('canvas');
    const ctx = canvas.getContext('2d');
    const detail = el.parentNode.querySelector('[data-kgd]');
    const g = { el: el, canvas: canvas, ctx: ctx, detail: detail, theme: el.getAttribute('data-kg'), graph: null, selected: null, hover: null, W: 0, H: 0, dpr: 1 };
    g.graph = buildGraph(g.theme);
    resetGraph(g);
    Graphs.push(g);

    function resize() {
      const rect = el.getBoundingClientRect();
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      g.W = Math.max(280, rect.width);
      const isOverview = el.id === 'kg-overview';
      g.H = window.innerWidth < 760 ? (isOverview ? 420 : 360) : (isOverview ? 580 : 460);
      canvas.width = g.W * dpr;
      canvas.height = g.H * dpr;
      canvas.style.height = g.H + 'px';
      g.dpr = dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    resize();
    window.addEventListener('resize', resize);

    let drag = null;
    function pos(ev) {
      const r = canvas.getBoundingClientRect();
      return { x: ev.clientX - r.left, y: ev.clientY - r.top };
    }
    function pick(p) {
      let best = null, bd = 1e9;
      g.graph.nodes.forEach(function (n) {
        const d = Math.hypot(n.x - p.x, n.y - p.y);
        const rad = radius(n) + 8;
        if (d < rad && d < bd) { bd = d; best = n; }
      });
      return best;
    }
    canvas.addEventListener('pointerdown', function (ev) {
      const p = pos(ev), n = pick(p);
      if (n) {
        drag = n; n.fixed = true;
        select(g, n);
        canvas.setPointerCapture(ev.pointerId);
      }
    });
    canvas.addEventListener('pointermove', function (ev) {
      const p = pos(ev);
      if (drag) { drag.x = p.x; drag.y = p.y; drag.vx = drag.vy = 0; }
      const n = pick(p);
      g.hover = n;
      canvas.style.cursor = n ? 'pointer' : 'default';
    });
    canvas.addEventListener('pointerup', function () { if (drag) { drag.fixed = false; drag = null; } });
    canvas.addEventListener('pointerleave', function () { g.hover = null; if (drag) { drag.fixed = false; drag = null; } });

    el.querySelectorAll('[data-kgt]').forEach(function (b) {
      b.addEventListener('click', function () {
        el.querySelectorAll('[data-kgt]').forEach(function (x) { x.classList.remove('on'); });
        b.classList.add('on');
        g.theme = b.getAttribute('data-kgt');
        g.graph = buildGraph(g.theme);
        resetGraph(g);
        g.selected = null;
        if (detail) detail.innerHTML = '<p class="empty">点击图中任一节点，此处显示其释义、关联关系与来源。</p>';
        resize();
      });
    });

    requestAnimationFrame(function () { loop(g); });
    return g;
  }

  function radius(n) {
    return Math.min(24, 7 + Math.sqrt(n.deg) * 3.4);
  }

  function resetGraph(g) {
    const nodes = g.graph.nodes;
    if (!nodes.length) return;
    nodes.forEach(function (n) {
      n.x = n.hx * g.W;
      n.y = n.hy * g.H;
      n.vx = n.vy = 0;
      n.fixed = false;
    });
    // 预热
    for (let i = 0; i < 220; i++) step(g, true);
  }

  function step(g, quiet) {
    const nodes = g.graph.nodes, edges = g.graph.edges;
    const W = g.W || 600, H = g.H || 420;
    const n0 = nodes.length;
    const k = n0 > 52 ? 2400 : n0 > 30 ? 3300 : 4600;
    const rest = n0 > 52 ? 78 : n0 > 30 ? 100 : 120;
    const grav = n0 > 52 ? 0.05 : 0.022;

    for (let i = 0; i < nodes.length; i++) {
      const a = nodes[i];
      for (let j = i + 1; j < nodes.length; j++) {
        const b = nodes[j];
        let dx = b.x - a.x, dy = b.y - a.y;
        let d2 = dx * dx + dy * dy;
        if (d2 < 1) { d2 = 1; dx = Math.random() - 0.5; dy = Math.random() - 0.5; }
        const d = Math.sqrt(d2);
        const f = k / d2;
        const fx = (dx / d) * f, fy = (dy / d) * f;
        a.vx -= fx; a.vy -= fy;
        b.vx += fx; b.vy += fy;
      }
    }
    edges.forEach(function (e) {
      const a = nodes[e.a], b = nodes[e.b];
      let dx = b.x - a.x, dy = b.y - a.y;
      const d = Math.max(1, Math.hypot(dx, dy));
      const f = (d - rest) * 0.028;
      const fx = (dx / d) * f, fy = (dy / d) * f;
      a.vx += fx; a.vy += fy;
      b.vx -= fx; b.vy -= fy;
    });
    nodes.forEach(function (n) {
      // 向主题中心弱吸引
      const hx = n.hx * W, hy = n.hy * H;
      n.vx += (hx - n.x) * grav;
      n.vy += (hy - n.y) * grav;
      if (n.fixed) { n.vx = n.vy = 0; return; }
      n.vx *= 0.82; n.vy *= 0.82;
      n.x += n.vx; n.y += n.vy;
      const pad = 26;
      if (n.x < pad) { n.x = pad; n.vx *= -0.4; }
      if (n.x > W - pad) { n.x = W - pad; n.vx *= -0.4; }
      if (n.y < pad) { n.y = pad; n.vy *= -0.4; }
      if (n.y > H - pad) { n.y = H - pad; n.vy *= -0.4; }
      n.x = Math.max(pad, Math.min(W - pad, n.x));
      n.y = Math.max(pad, Math.min(H - pad, n.y));
    });
  }

  function colorOf(e) {
    if (e.theme === 'site') return '#a98441';
    if (e.theme === 'gov') return e.type === '文书' || e.type === '制度' ? '#9c2f22' : '#c0765c';
    if (e.theme === 'cal') return e.type === '文书' || e.type === '篇目' ? '#3c5c54' : '#6f8b80';
    if (e.theme === 'food') return e.type === '文书' ? '#8a4a12' : '#b06a2c';
    if (e.theme === 'occ') return e.type === '缺口' ? '#2b2438' : '#5b4a7a';
    return '#7d7167';
  }

  function loop(g) {
    step(g, false);
    draw(g);
    requestAnimationFrame(function () { loop(g); });
  }

  function draw(g) {
    const ctx = g.ctx, nodes = g.graph.nodes, edges = g.graph.edges;
    ctx.clearRect(0, 0, g.W, g.H);

    // 边
    edges.forEach(function (e) {
      const a = nodes[e.a], b = nodes[e.b];
      const hot = g.selected && (g.selected === a || g.selected === b);
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.strokeStyle = hot ? 'rgba(156,47,34,.55)' : 'rgba(120,100,72,.22)';
      ctx.lineWidth = hot ? 1.4 : 0.8;
      ctx.stroke();
    });

    // 节点
    nodes.forEach(function (n) {
      const r = radius(n);
      const isSel = g.selected === n, isHov = g.hover === n;
      const c = colorOf(n.e);
      ctx.beginPath();
      ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
      ctx.fillStyle = c;
      ctx.globalAlpha = isSel || isHov ? 1 : 0.86;
      ctx.fill();
      ctx.globalAlpha = 1;
      if (isSel) {
        ctx.beginPath();
        ctx.arc(n.x, n.y, r + 5, 0, Math.PI * 2);
        ctx.strokeStyle = '#9c2f22';
        ctx.lineWidth = 1.6;
        ctx.stroke();
      }
      const dense = nodes.length > 46;
      if (!dense || isSel || isHov || n.deg >= 4) {
        const label = n.e.label.length > 8 ? n.e.label.slice(0, 8) : n.e.label;
        ctx.font = (isSel || isHov ? '600 12px ' : '11px ') + '"Noto Sans SC","PingFang SC",sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';
        const tw = ctx.measureText(label).width;
        ctx.fillStyle = 'rgba(247,239,223,.85)';
        ctx.fillRect(n.x - tw / 2 - 2, n.y + r + 3, tw + 4, 15);
        ctx.fillStyle = isSel ? '#9c2f22' : '#3a3128';
        ctx.fillText(label, n.x, n.y + r + 4);
      }
    });
  }

  function select(g, n) {
    const e = n.e;
    // 同主题其他图同步取消选中
    if (g.detail) {
      const rels = R.filter(function (r) { return r.head === e.id || r.tail === e.id; });
      const list = rels.length
        ? '<ul class="rel">' + rels.map(function (r) {
          const other = r.head === e.id ? r.tail : r.head;
          const oe = eById[other];
          const dir = r.head === e.id ? '—' + r.rel + '→' : '←' + r.rel + '—';
          return '<li>' + ESC(e.label) + ' <b>' + ESC(dir) + '</b> ' + ESC(oe ? oe.label : other) + cite(r.source) + '</li>';
        }).join('') + '</ul>'
        : '<p class="empty">该节点暂无已标注的关系。本项目只著录有来源支撑的关系，宁缺不补。</p>';
      g.detail.innerHTML = '' +
        '<p class="t">' + ESC(e.label) + '</p>' +
        '<p class="ty">' + ESC(e.type) + ' · ' + ESC(THEME[e.theme] ? THEME[e.theme].label : e.theme) + '</p>' +
        '<p class="g">' + ESC(e.gloss) + cite(e.source) + '</p>' + list;
    }
    g.selected = n;
  }

  /* ---------- 6. 检索 ---------- */
  function bindSearch() {
    const input = document.getElementById('q');
    const listEl = document.getElementById('hitlist');
    const hitsEl = document.getElementById('hits');
    if (!input) return;

    function run() {
      const q = input.value.trim();
      if (!q) { listEl.innerHTML = ''; hitsEl.textContent = ''; return; }
      const hits = [];
      E.forEach(function (e) {
        if ((e.label + e.gloss + e.type).indexOf(q) >= 0) {
          hits.push({ kind: '实体', name: e.label, desc: e.gloss, target: e.theme, node: e.id });
        }
      });
      S.forEach(function (s) {
        if ((s.reading + s.modern + s.glyph + s.doc).indexOf(q) >= 0) {
          hits.push({ kind: '简牍', name: s.doc + ' ' + s.no, desc: s.reading.slice(0, 46) + '…', target: s.id, slip: s.id });
        }
      });
      hitsEl.textContent = '命中 ' + hits.length + ' 条';
      listEl.innerHTML = hits.slice(0, 40).map(function (h, i) {
        return '<button class="hit" data-i="' + i + '"><span class="tg">' + h.kind + '</span><b>' + ESC(h.name) + '</b><span>' + ESC(h.desc) + '</span></button>';
      }).join('') || '<p class="empty">没有命中。试试“牛”“长安”“复算”“小耗”。</p>';

      listEl.querySelectorAll('.hit').forEach(function (b) {
        b.addEventListener('click', function () {
          const h = hits[+b.getAttribute('data-i')];
          if (h.slip) {
            const el = document.getElementById('slip-' + h.slip);
            const sec = el ? el.closest('.scroll-sec') : null;
            if (sec) sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
            if (el) {
              el.style.transition = 'box-shadow .4s';
              el.style.boxShadow = '0 0 0 2px #9c2f22';
              setTimeout(function () { el.style.boxShadow = 'none'; }, 2200);
            }
          } else {
            const sec = document.getElementById(h.target === 'site' ? 'j1' : h.target === 'gov' ? 'j2' : h.target === 'cal' ? 'j3' : h.target === 'food' ? 'j4' : 'j5');
            if (sec) sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
            Graphs.forEach(function (g) {
              if (g.theme !== 'all' && g.theme !== 'site' && g.detail) {
                const n = g.graph.nodes.filter(function (x) { return x.e.id === h.node; })[0];
                if (n) { select(g, n); }
              }
            });
          }
        });
      });
    }
    input.addEventListener('input', run);
  }

  /* ---------- 7. 渲染 ---------- */
  function render() {
    const root = document.getElementById('app');
    let html = heroHTML();
    html += '<nav class="rail" id="rail"><div class="prog" id="prog"></div>';
    html += '<a href="#j1">卷一 封土之下</a>';
    N.scrolls.slice(1).forEach(function (sc) { html += '<a href="#' + sc.id + '">' + ESC(sc.no + ' ' + sc.title) + '</a>'; });
    html += '<a href="#overview">四图总览</a><a href="#method">方法</a><a href="#sources">来源</a></nav>';

    html += '<main>' + N.scrolls.map(sectionHTML).join('');
    html += overviewHTML() + methodHTML() + sourcesHTML() + '</main>';
    html += '<footer><span>侯国简牍 · 数字叙事与知识图谱　|　组号 10</span><span>本页所有史料信息均标注来源；解说词为 AIGC 生成并逐条核校</span></footer>';

    root.innerHTML = html;

    // 卷内交互
    N.scrolls.forEach(function (sc) {
      const box = root.querySelector('[data-narr="' + sc.id + '"]');
      const preset = box ? box.parentNode.querySelector('.preset') : null;
      root.querySelectorAll('.tab[data-sc="' + sc.id + '"]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          root.querySelectorAll('.tab[data-sc="' + sc.id + '"]').forEach(function (b) { b.classList.remove('on'); });
          btn.classList.add('on');
          const aud = btn.getAttribute('data-aud');
          box.innerHTML = paragraphs(sc, aud);
          const a = N.audiences.filter(function (x) { return x.id === aud; })[0];
          if (preset) preset.textContent = '当前受众预设：' + a.preset;
        });
      });
    });

    // 图谱
    root.querySelectorAll('.kg').forEach(mountGraph);
    // 默认选中各卷核心文书节点
    const hub = { j2: 'E_JB', j3: 'E_YZ', j4: 'E_SF', j5: 'E_WW', j1: 'E_HX', overview: 'E_HX' };
    Graphs.forEach(function (g) {
      const id = hub[g.el.id.replace('kg-', '')];
      if (!id) return;
      const n = g.graph.nodes.filter(function (x) { return x.e.id === id; })[0];
      if (n) select(g, n);
    });

    bindSearch();

    // 淡入
    const io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { threshold: 0.06 });
    root.querySelectorAll('.fade').forEach(function (el) { io.observe(el); });

    // 进度条 + 导航高亮
    const rail = document.getElementById('rail');
    const prog = document.getElementById('prog');
    const links = Array.prototype.slice.call(rail.querySelectorAll('a'));
    function onScroll() {
      const h = document.documentElement;
      const p = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight);
      prog.style.width = (p * 100) + '%';
      let cur = links[0];
      links.forEach(function (a) {
        const t = document.querySelector(a.getAttribute('href'));
        if (t && t.getBoundingClientRect().top < 120) cur = a;
      });
      links.forEach(function (a) { a.classList.toggle('on', a === cur); });
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    // 来源角标点击
    document.addEventListener('click', function (ev) {
      const a = ev.target.closest && ev.target.closest('.cite');
      if (!a) return;
      const id = a.getAttribute('data-src');
      const row = document.getElementById('src-' + id);
      if (row) {
        setTimeout(function () {
          row.scrollIntoView({ behavior: 'smooth', block: 'center' });
          row.style.background = 'rgba(156,47,34,.12)';
          setTimeout(function () { row.style.background = ''; }, 2400);
        }, 60);
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', render);
  } else {
    render();
  }
})();
