(() => {
  'use strict';

  const THEME_STORAGE_KEY = 'daily-finance-theme';
  const DATA_URL = './data.json';

  // 仅用于 file:// 协议直接双击打开且浏览器 CORS 阻止读取同目录 data.json 时的保底预览数据
  const OFFLINE_FALLBACK_DATA = {
    meta: {
      date: '2026-12-26',
      last_updated: '2026-12-26 16:15:00',
      timezone: 'Asia/Shanghai (北京时间)',
      session_label: '今日示例数据',
      headline_tldr:
        '国内监管层释放谋划增量政策与规范预付卡新规信号，A股指数维持结构性轮动；海外美联储政策信号仍具约束力，黄金与算力存储板块分化加剧，港股加速推进T+1与先进制造指数建设。',
      sources_count: 10,
      source_names: ['中国新闻网', '新华社/新闻联播要闻', 'CNBC', '美联储官网 (Fed)', '英国央行 (BoE)', '香港交易所 (HKEX)'],
      model: 'initial-sample-data'
    },
    xinwen_lianbo_policy: {
      title: '新闻联播与国内政策精要',
      broadcast_window: '每日 19:00–19:30《新闻联播》及中央重要政策通报',
      summary: '近期《新闻联播》与权威政策通报聚焦稳增长宏观政策发力、推动场景开放激发民营企业创新活力，以及高技术引资与工业企业效益稳步修复。',
      policy_themes: ['经济工作重点', '激发民企活力', '高技术产业引资', '资本市场稳市'],
      items: [
        {
          headline: '中共中央政治局召开民主生活会，强调持之以恒推进高质量发展与全面从严治党',
          policy_level: '联播头条',
          key_points: '会议围绕凝心聚力做好经济社会发展各项工作作出部署，要求坚定信心、真抓实干，把党中央决策部署落到实处。',
          strategic_impact: '进一步强化宏观治理定力与政策执行一致性，稳定市场对中长期制度环境与改革落地的预期。',
          source: '央视网《新闻联播》',
          url: ''
        },
        {
          headline: '系列权威述评深入阐释明年经济工作六个重大问题',
          policy_level: '中央决策',
          key_points: '聚焦扩大国内需求、因地制宜发展新质生产力、防范化解重点领域风险及统筹政策协同，明确宏观调控着力点。',
          strategic_impact: '为市场预判财政发力空间、消费扩容路径及产业政策主线提供清晰政策坐标。',
          source: '新华网 / 新华社',
          url: ''
        },
        {
          headline: '多部门政策“组合拳”持续推动场景培育开放，激发民营企业创新活力',
          policy_level: '部委新规',
          key_points: '围绕算力、智能制造、绿色低碳与民生应用等重点领域开放更多应用场景，降低民营企业参与重大创新项目门槛。',
          strategic_impact: '直接利好专精特新民营科技企业及人工智能、商业航天等新质生产力赛道的订单落地。',
          source: '央视新闻',
          url: ''
        },
        {
          headline: '1—11月高技术产业实际使用外资同比增长26.5%，规上工业利润增长14.8%',
          policy_level: '宏观数据',
          key_points: '高技术产业引资保持高速增长，叠加规上工业企业利润同比修复至14.8%，外资与中国制造业转型升级双向奔赴特征明显。',
          strategic_impact: '印证高端制造与外向型高附加值产业链具备较强基本面韧性，对人民币资产估值形成支撑。',
          source: '央视网 / 人民网',
          url: ''
        }
      ]
    },
    section_1_news_brief: {
      title: '今日新闻联播与重磅要闻总结',
      summary: '今日国内要闻聚焦宏观跨周期统筹、资本市场增量政策储备及金融监管规则完善，同时重大交通基建与自动驾驶产业立法过渡取得新进展。',
      items: [
        {
          title: '证监会与央行等部委协同谋划出台更多增量政策',
          category: '宏观与金融政策',
          detail: '多部门围绕稳增长与资本市场平稳运行保持政策协同，着力强化中长期资金入市引导及流动性精准支持。',
          impact: '直接提振A股中长期风险偏好，对券商、大金融及红利低波等核心资产形成预期支撑。',
          source: '中国新闻网',
          url: ''
        },
        {
          title: '央行出台多用途预付卡发行与受理新规',
          category: '金融监管',
          detail: '中国人民银行进一步完善支付机构预付卡业务规范，明确备付金管理、资金存管及线上线下受理边界，防风险与促合规并行。',
          impact: '短期强化第三方支付与预付卡机构合规要求，长期利好头部持牌支付机构与金融科技基础设施。',
          source: '财新 / 金融监管动态',
          url: ''
        },
        {
          title: '统筹近中远发展目标：高质量发展与重大基建项目落地',
          category: '联播与宏观经济',
          detail: '权威述评强调坚持统筹近期稳增长与中长期结构转型；广西横钦零碳货运高速通车及华南最长公路隧道建成通车，区域互联互通持续提速。',
          impact: '稳基建与绿色物流通道建设持续兑现，利好绿色货运、工程机械及区域基建产业链。',
          source: '中国新闻网 / 新华述评',
          url: ''
        },
        {
          title: '行业报告显示中国自动驾驶正迈向运营赋能关键阶段',
          category: '产业升级',
          detail: '最新研究指出我国自动驾驶正处于由制度与立法赋能向商业化运营赋能过渡的窗口期，路侧基础设施与城市级试点协同加深。',
          impact: '加速推动智能驾驶软硬件及车路协同商业闭环预期升温。',
          source: '中国新闻网财经',
          url: ''
        }
      ]
    },
    section_2_markets: {
      title: 'A股与美股核心动态及影响分析',
      a_shares: {
        status_tag: '结构轮动',
        summary: 'A股整体呈现指数窄幅震荡、板块快速轮动格局，年末资金在防御性大金融护盘与稀土、智能驾驶等高景气题材之间切换。',
        highlights: [
          {
            topic: '权重护盘与成长赛道分化',
            analysis: '银行、保险等大金融板块在震荡市发挥稳定器作用，前期涨幅较高的部分成长方向出现资金兑现与高低切换。',
            impact_direction: '中性'
          },
          {
            topic: '稀土永磁与资源品活跃度回升',
            analysis: '受年末供给秩序预期及下游新能源电机补库催化，稀土永磁板块出现阶段性走强。',
            impact_direction: '利好'
          },
          {
            topic: '政策预期托底跨年行情',
            analysis: '证监会与央行增量政策预期逐步升温，限制指数下行空间，市场关注后续配套细则落地节奏。',
            impact_direction: '利好'
          }
        ]
      },
      us_stocks: {
        status_tag: '高位分化',
        summary: '圣诞节后美股交投关注点集中于美联储偏紧缩信号下的利率重定价，AI基础设施内部出现明显分化，存储芯片表现坚挺。',
        highlights: [
          {
            topic: 'AI 算力链条内部结构重估',
            analysis: '市场对部分头部芯片股估值预期出现分歧，资金向定制芯片（ASIC）及高速存储领域扩散。',
            impact_direction: '中性'
          },
          {
            topic: 'AIDC 新建合规与能耗监管讨论升温',
            analysis: '美国部分议员提出全美阶段性暂停新建大型AI数据中心（AIDC）的提案，引发市场对数据中心电力与审批约束的关注。',
            impact_direction: '利空'
          },
          {
            topic: '存储与消费细分板块表现韧性',
            analysis: '受益于AI服务器高带宽内存需求及年末消费数据支撑，存储板块与现金流稳健的零售标的获得配置青睐。',
            impact_direction: '利好'
          }
        ]
      },
      linkage_analysis:
        '跨市场层面，美联储偏鹰信号若维持美债收益率高位，将对全球高估值科技成长股形成折现率压制；但国内增量政策预期与较低估值位置增强了A股内部独立性，内需与自主可控主线有望吸收外部扰动。'
    },
    section_3_global_centers: {
      title: '全球金融中心动态',
      summary: '香港持续强化金融基建与人民币产品生态，美联储与英国央行保持审慎监管与流动性管理，华尔街围绕来年利率路径调整大类资产预期。',
      centers: [
        {
          id: 'hongkong',
          name: '香港 · 国际金融中心',
          badge: '港股与离岸生态',
          summary: '香港金融监管机构与港交所接连推出金融科技与市场制度创新举措，巩固离岸人民币与科创融资枢纽地位。',
          key_developments: [
            '香港金管局成立量子金融专家小组，提升香港银行业与金融基建抗量子安全准备度。',
            '港交所推出「先进制造指数」并推进港币/离岸人民币期货及港股 T+1 结算长远路线图。'
          ],
          market_impact: '中长期提升港股市场流动性效率与国际化产品丰富度，对港交所及先进制造主题形成结构性利好。'
        },
        {
          id: 'wallstreet',
          name: '华尔街 · 纽约资本市场',
          badge: '投行与大类资产',
          summary: '华尔街机构对来年黄金走势及美股核心科技股配置出现激烈博弈，大行在短期波动下重估避险与商品敞口。',
          key_developments: [
            '高盛等机构调整短期黄金目标预期，提示强势美元与实际利率对金价的阶段性压制。',
            '机构资金在半导体细分赛道中进行再平衡，关注资本开支回报率与盈利兑现速度。'
          ],
          market_impact: '大宗商品短期波动率抬升，美元指数维持偏强震荡对非美货币与跨国企业盈利构成汇率压力。'
        },
        {
          id: 'fed',
          name: '美联储 · 货币政策与银行监管',
          badge: 'Fed 动向',
          summary: '美联储近期政策信号维持审慎，同时在大型系统性重要银行资本附加要求方面保持规则连续性。',
          key_developments: [
            '美联储宣布将大型复杂银行的额外资本要求维持在2026年水平至2027年底，直至最终修订规则落地。',
            '市场继续消化美联储偏紧缩的利率指引，关注后续PCE通胀与就业数据对明年降息节奏的再校准。'
          ],
          market_impact: '银行资本监管预期明朗稳定了大型银行资本规划，但偏紧利率路径使长端美债收益率易上难下。'
        },
        {
          id: 'uk_europe',
          name: '英国与欧洲 · 央行与伦敦金融城',
          badge: 'BoE & 欧洲市场',
          summary: '英国央行披露货币市场委员会纪要并强化保险与金融市场协同监管，欧洲市场重点追踪央行利率前景与通胀黏性。',
          key_developments: [
            '英国央行（BoE）公布12月货币市场委员会纪要，审视英镑货币市场流动性与金融稳定缓冲机制。',
            '英国审慎监管局（PRA）与FCA等机构协同推进劳合社保险市场治理与任命流程优化。'
          ],
          market_impact: '伦敦金融城监管协同有助于维持英镑资产与再保险市场稳健，欧英央行与美联储利差继续主导汇率波动。'
        }
      ]
    },
    section_4_sentiment_sectors: {
      title: '市场情绪与利好 / 利空板块总结',
      sentiment: {
        label: '温和谨慎 · 结构偏暖',
        score: 58,
        tone: 'neutral',
        analysis:
          '年末海内外宏观信号交织：国内多部委协同谋划增量政策为A股提供了底部支撑，但海外美联储偏鹰表态及部分科技算力链条估值波动限制了短线风险偏好扩张。',
        key_risks: ['海外利率高位引发的美债波动', '年末机构调仓题材高低切换', '数据中心监管与出口管制不确定性']
      },
      bullish_sectors: [
        {
          sector: '大金融与券商（增量政策预期）',
          level: '强利好',
          reason: '证监会与央行协同谋划增量政策信号明确，直接改善资本市场活跃度与中长期资金入市预期。',
          keywords: ['券商', '保险', '高股息银行']
        },
        {
          sector: '智能驾驶与汽车电子',
          level: '中等利好',
          reason: '自动驾驶向商业化运营赋能过渡，叠加国内多地高速与智慧交通基建陆续通车投运。',
          keywords: ['车路协同', '智能座舱', '域控制器']
        },
        {
          sector: '高速存储芯片与定制算力',
          level: '中等利好',
          reason: '海外存储板块表现强势，AI服务器扩容带动高带宽存储与国产替代链条景气延续。',
          keywords: ['HBM存储', '半导体设备', 'ASIC芯片']
        }
      ],
      bearish_sectors: [
        {
          sector: '高估值海外算力基建与AIDC概念',
          level: '短期承压',
          reason: '美国暂停新建AIDC的立法讨论引发电力审批与资本开支节奏担忧，高位算力股波动加大。',
          keywords: ['北美算力租赁', '高估值光模块', '数据中心地产']
        },
        {
          sector: '黄金与贵金属（短线波段）',
          level: '短期利空',
          reason: '美联储偏紧缩立场与部分大行下调短期目标价引发多头拥挤踩踏风险。',
          keywords: ['黄金采掘', '白银期货映射']
        },
        {
          sector: '未规范中小支付机构',
          level: '监管承压',
          reason: '央行预付卡发行受理新规提高合规与备付金门槛，尾部不规范支付机构利润空间受挤压。',
          keywords: ['中小预付卡运营', '非核心预付服务']
        }
      ]
    }
  };

  function escapeHtml(value) {
    if (value === null || value === undefined) return '';
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function isSafeHttpUrl(url) {
    return typeof url === 'string' && /^https?:\/\//i.test(url.trim());
  }

  function getImpactClass(direction) {
    const text = String(direction || '');
    if (text.includes('利好') || text.includes('积极') || text.includes('正面')) return 'impact-bull';
    if (text.includes('利空') || text.includes('承压') || text.includes('负面')) return 'impact-bear';
    return 'impact-neutral';
  }

  function initTheme() {
    const saved = localStorage.getItem(THEME_STORAGE_KEY);
    const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    applyTheme(saved || (prefersDark ? 'dark' : 'light'));

    const btn = document.getElementById('themeToggleBtn');
    if (btn) {
      btn.addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
        const next = current === 'dark' ? 'light' : 'dark';
        localStorage.setItem(THEME_STORAGE_KEY, next);
        applyTheme(next);
      });
    }
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    const icon = document.getElementById('themeIcon');
    const text = document.getElementById('themeText');
    if (icon) icon.textContent = theme === 'dark' ? '☀️' : '🌙';
    if (text) text.textContent = theme === 'dark' ? '日间' : '夜间';
  }

  function updateBeijingClock() {
    const clockEl = document.getElementById('beijingClock');
    const badgeEl = document.getElementById('cctvWindowBadge');
    const statusEl = document.getElementById('cctvWindowStatus');
    if (!clockEl) return;

    const now = new Date();
    const formatter = new Intl.DateTimeFormat('zh-CN', {
      timeZone: 'Asia/Shanghai',
      hour12: false,
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
    const parts = Object.fromEntries(formatter.formatToParts(now).map((p) => [p.type, p.value]));
    clockEl.textContent = `北京时间 ${parts.year}-${parts.month}-${parts.day} ${parts.hour}:${parts.minute}:${parts.second}`;

    const hourNum = Number(parts.hour);
    const inMorningWindow = hourNum === 7;
    if (badgeEl && statusEl) {
      badgeEl.classList.toggle('in-window', inMorningWindow);
      statusEl.textContent = inMorningWindow ? '07:00-08:00 直播时段进行中' : '央视网官方直播通道';
    }
  }

  function renderMeta(meta = {}) {
    const updatedEl = document.getElementById('lastUpdatedText');
    const sessionEl = document.getElementById('sessionLabel');
    const tldrEl = document.getElementById('tldrText');
    const sourcesEl = document.getElementById('tldrSources');
    const footerEl = document.getElementById('footerSourceInfo');

    const lastUpdated = meta.last_updated || meta.date || '未知时间';
    const tz = meta.timezone ? ` (${meta.timezone.replace('Asia/Shanghai ', '').replace(/[()]/g, '')})` : '';
    if (updatedEl) updatedEl.textContent = `${lastUpdated}${tz}`;
    if (sessionEl) sessionEl.textContent = meta.session_label || '每日简报';
    if (tldrEl) tldrEl.textContent = meta.headline_tldr || '暂无导读摘要';

    const sourceList = Array.isArray(meta.source_names) ? meta.source_names : [];
    const countText = meta.sources_count ? `聚合 ${meta.sources_count} 类公开信源` : '公开信源聚合';
    const sourceDetail = sourceList.length ? ` · 涵盖：${sourceList.join('、')}` : '';
    if (sourcesEl) sourcesEl.textContent = `${countText}${sourceDetail}`;
    if (footerEl) {
      const modelNote = meta.model ? ` · 引擎：${meta.model}` : '';
      footerEl.textContent = `${countText}${modelNote}`;
    }
  }

  function renderLianboPolicy(policy = {}) {
    const sectionEl = document.getElementById('section-lianbo');
    if (!sectionEl) return;

    if (!policy || (!policy.summary && (!Array.isArray(policy.items) || !policy.items.length))) {
      sectionEl.classList.add('hidden');
      return;
    }
    sectionEl.classList.remove('hidden');

    const titleEl = document.getElementById('lianbo-title');
    const windowEl = document.getElementById('lianbo-window');
    const summaryEl = document.getElementById('lianbo-summary');
    const themesEl = document.getElementById('lianbo-themes');
    const gridEl = document.getElementById('lianbo-items');

    if (titleEl && policy.title) titleEl.textContent = policy.title;
    if (windowEl) {
      windowEl.textContent = policy.broadcast_window || '每日 19:00–19:30《新闻联播》及中央部委重要政策';
    }
    if (summaryEl) summaryEl.textContent = policy.summary || '今日《新闻联播》及国内重大政策核心要点汇总。';

    const themes = Array.isArray(policy.policy_themes) ? policy.policy_themes : [];
    if (themesEl) {
      themesEl.innerHTML = themes.map((t) => `<span class="policy-theme-chip"># ${escapeHtml(t)}</span>`).join('');
    }

    const items = Array.isArray(policy.items) ? policy.items : [];
    if (!gridEl) return;
    if (!items.length) {
      gridEl.innerHTML = '<div class="policy-item-card">暂无联播与政策条目</div>';
      return;
    }

    gridEl.innerHTML = items
      .map((item) => {
        const sourceName = escapeHtml(item.source || '权威官媒');
        const sourceHtml = isSafeHttpUrl(item.url)
          ? `<a class="source-link" href="${escapeHtml(item.url.trim())}" target="_blank" rel="noopener noreferrer">${sourceName} ↗</a>`
          : `<span class="source-link">${sourceName}</span>`;

        return `
          <article class="policy-item-card">
            <div class="policy-item-top">
              <span class="policy-level-badge">${escapeHtml(item.policy_level || '联播要闻')}</span>
              ${sourceHtml}
            </div>
            <h3 class="policy-headline">${escapeHtml(item.headline)}</h3>
            <p class="policy-keypoints">${escapeHtml(item.key_points)}</p>
            <div class="policy-impact">
              <strong>政策信号：</strong>${escapeHtml(item.strategic_impact)}
            </div>
          </article>
        `;
      })
      .join('');
  }

  function renderSection1(sec1 = {}) {
    const titleEl = document.getElementById('sec1-title');
    const summaryEl = document.getElementById('sec1-summary');
    const gridEl = document.getElementById('sec1-items');

    if (titleEl && sec1.title) titleEl.textContent = sec1.title;
    if (summaryEl) summaryEl.textContent = sec1.summary || '今日重点时政与财经要闻摘要';

    const items = Array.isArray(sec1.items) ? sec1.items : [];
    if (!gridEl) return;
    if (!items.length) {
      gridEl.innerHTML = '<div class="card news-item-card">暂无要闻数据</div>';
      return;
    }

    gridEl.innerHTML = items
      .map((item) => {
        const sourceName = escapeHtml(item.source || '综合信源');
        const sourceHtml = isSafeHttpUrl(item.url)
          ? `<a class="source-link" href="${escapeHtml(item.url.trim())}" target="_blank" rel="noopener noreferrer">${sourceName} ↗</a>`
          : `<span class="source-link">${sourceName}</span>`;

        return `
          <article class="card news-item-card">
            <div class="news-item-top">
              <span class="category-chip">${escapeHtml(item.category || '重磅要闻')}</span>
              ${sourceHtml}
            </div>
            <h3 class="news-item-title">${escapeHtml(item.title)}</h3>
            <p class="news-item-detail">${escapeHtml(item.detail)}</p>
            <div class="news-item-impact">
              <strong>影响解读：</strong>${escapeHtml(item.impact)}
            </div>
          </article>
        `;
      })
      .join('');
  }

  function renderMarketColumn(containerPrefix, marketData = {}) {
    const statusEl = document.getElementById(`${containerPrefix}Status`);
    const summaryEl = document.getElementById(`${containerPrefix}Summary`);
    const listEl = document.getElementById(`${containerPrefix}Highlights`);

    if (statusEl) statusEl.textContent = marketData.status_tag || '市场追踪';
    if (summaryEl) summaryEl.textContent = marketData.summary || '';

    const highlights = Array.isArray(marketData.highlights) ? marketData.highlights : [];
    if (!listEl) return;
    listEl.innerHTML = highlights
      .map((h) => {
        const badgeCls = getImpactClass(h.impact_direction);
        return `
          <div class="driver-item">
            <div class="driver-head">
              <span class="driver-topic">${escapeHtml(h.topic)}</span>
              <span class="impact-badge ${badgeCls}">${escapeHtml(h.impact_direction || '中性')}</span>
            </div>
            <p class="driver-desc">${escapeHtml(h.analysis)}</p>
          </div>
        `;
      })
      .join('');
  }

  function renderSection2(sec2 = {}) {
    const titleEl = document.getElementById('sec2-title');
    const linkageEl = document.getElementById('linkageAnalysis');
    if (titleEl && sec2.title) titleEl.textContent = sec2.title;

    renderMarketColumn('aShares', sec2.a_shares || {});
    renderMarketColumn('usStocks', sec2.us_stocks || {});

    if (linkageEl) {
      linkageEl.textContent = sec2.linkage_analysis || '暂无跨市场联动分析';
    }
  }

  function renderSection3(sec3 = {}) {
    const titleEl = document.getElementById('sec3-title');
    const summaryEl = document.getElementById('sec3-summary');
    const gridEl = document.getElementById('sec3-centers');

    if (titleEl && sec3.title) titleEl.textContent = sec3.title;
    if (summaryEl) summaryEl.textContent = sec3.summary || '香港、华尔街、美联储与欧洲/英国关键经济与监管动向';

    const centers = Array.isArray(sec3.centers) ? sec3.centers : [];
    if (!gridEl) return;
    gridEl.innerHTML = centers
      .map((center) => {
        const devs = Array.isArray(center.key_developments) ? center.key_developments : [];
        const devsHtml = devs.map((d) => `<li>${escapeHtml(d)}</li>`).join('');
        return `
          <article class="card center-card">
            <div class="center-head">
              <h3 class="center-name">${escapeHtml(center.name)}</h3>
              <span class="center-badge">${escapeHtml(center.badge || '全球动态')}</span>
            </div>
            <p class="center-summary">${escapeHtml(center.summary)}</p>
            <ul class="center-events">${devsHtml}</ul>
            <div class="center-impact">
              <strong>金融市场影响：</strong>${escapeHtml(center.market_impact)}
            </div>
          </article>
        `;
      })
      .join('');
  }

  function renderSectorItems(items, isBull) {
    const cls = isBull ? 'is-bull' : 'is-bear';
    const prefix = isBull ? '▲ 利好' : '▼ 利空';
    return items
      .map((item) => {
        const keywords = Array.isArray(item.keywords) ? item.keywords : [];
        const keywordsHtml = keywords.map((kw) => `<span class="keyword-chip">${escapeHtml(kw)}</span>`).join('');
        return `
          <div class="sector-card ${cls}">
            <div class="sector-card-head">
              <span class="sector-name-badge ${cls}">${prefix} · ${escapeHtml(item.sector)}</span>
              <span class="sector-level ${cls}">${escapeHtml(item.level || '')}</span>
            </div>
            <p class="sector-reason">${escapeHtml(item.reason)}</p>
            ${keywordsHtml ? `<div class="keyword-row">${keywordsHtml}</div>` : ''}
          </div>
        `;
      })
      .join('');
  }

  function renderSection4(sec4 = {}) {
    const titleEl = document.getElementById('sec4-title');
    if (titleEl && sec4.title) titleEl.textContent = sec4.title;

    const sentiment = sec4.sentiment || {};
    const labelEl = document.getElementById('sentimentLabel');
    const scoreEl = document.getElementById('sentimentScoreText');
    const gaugeEl = document.getElementById('sentimentGaugeFill');
    const analysisEl = document.getElementById('sentimentAnalysis');
    const risksEl = document.getElementById('riskWarnings');

    const rawScore = Number(sentiment.score);
    const score = Number.isFinite(rawScore) ? Math.max(0, Math.min(100, Math.round(rawScore))) : 50;
    const tone = ['bullish', 'bearish', 'neutral'].includes(sentiment.tone) ? sentiment.tone : 'neutral';

    if (labelEl) {
      labelEl.textContent = sentiment.label || '中性观望';
      labelEl.className = `sentiment-label tone-${tone}`;
    }
    if (scoreEl) scoreEl.textContent = `${score} / 100`;
    if (gaugeEl) gaugeEl.style.width = `${score}%`;
    if (analysisEl) analysisEl.textContent = sentiment.analysis || '';

    const risks = Array.isArray(sentiment.key_risks) ? sentiment.key_risks : [];
    if (risksEl) {
      risksEl.innerHTML = risks.map((r) => `<span class="risk-pill">⚠️ ${escapeHtml(r)}</span>`).join('');
    }

    const bullish = Array.isArray(sec4.bullish_sectors) ? sec4.bullish_sectors : [];
    const bearish = Array.isArray(sec4.bearish_sectors) ? sec4.bearish_sectors : [];

    const bullishCountEl = document.getElementById('bullishCount');
    const bearishCountEl = document.getElementById('bearishCount');
    const bullishListEl = document.getElementById('bullishList');
    const bearishListEl = document.getElementById('bearishList');

    if (bullishCountEl) bullishCountEl.textContent = `${bullish.length} 个方向`;
    if (bearishCountEl) bearishCountEl.textContent = `${bearish.length} 个方向`;
    if (bullishListEl) bullishListEl.innerHTML = renderSectorItems(bullish, true);
    if (bearishListEl) bearishListEl.innerHTML = renderSectorItems(bearish, false);
  }

  function renderBriefing(data) {
    renderMeta(data.meta);
    renderLianboPolicy(data.xinwen_lianbo_policy);
    renderSection1(data.section_1_news_brief);
    renderSection2(data.section_2_markets);
    renderSection3(data.section_3_global_centers);
    renderSection4(data.section_4_sentiment_sectors);
  }

  function initSectorFilter() {
    const filterButtons = document.querySelectorAll('.filter-btn');
    const splitEl = document.getElementById('sectorsSplit');
    const bullishCol = document.getElementById('bullishColumn');
    const bearishCol = document.getElementById('bearishColumn');

    filterButtons.forEach((btn) => {
      btn.addEventListener('click', () => {
        filterButtons.forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        const mode = btn.getAttribute('data-filter');

        if (!splitEl || !bullishCol || !bearishCol) return;
        if (mode === 'bullish') {
          bullishCol.classList.remove('hidden');
          bearishCol.classList.add('hidden');
          splitEl.classList.add('single-col');
        } else if (mode === 'bearish') {
          bullishCol.classList.add('hidden');
          bearishCol.classList.remove('hidden');
          splitEl.classList.add('single-col');
        } else {
          bullishCol.classList.remove('hidden');
          bearishCol.classList.remove('hidden');
          splitEl.classList.remove('single-col');
        }
      });
    });
  }

  async function loadData() {
    const errorBox = document.getElementById('errorBox');
    const fileNotice = document.getElementById('fileProtocolNotice');
    if (errorBox) errorBox.classList.add('hidden');

    try {
      const response = await fetch(`${DATA_URL}?t=${Date.now()}`, { cache: 'no-store' });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const data = await response.json();
      if (fileNotice) fileNotice.classList.add('hidden');
      renderBriefing(data);
    } catch (err) {
      if (window.location.protocol === 'file:') {
        if (fileNotice) fileNotice.classList.remove('hidden');
        renderBriefing(OFFLINE_FALLBACK_DATA);
        return;
      }
      if (errorBox) {
        errorBox.textContent = `加载 data.json 失败（${err.message}），请检查同目录下是否存在合法的 data.json 文件。`;
        errorBox.classList.remove('hidden');
      }
    }
  }

  function initManualControls() {
    const refreshBtn = document.getElementById('refreshBtn');
    if (refreshBtn) {
      refreshBtn.addEventListener('click', () => {
        loadData();
      });
    }

    const manualInput = document.getElementById('manualJsonInput');
    if (manualInput) {
      manualInput.addEventListener('change', (event) => {
        const file = event.target.files && event.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          try {
            const parsed = JSON.parse(String(reader.result || '{}'));
            renderBriefing(parsed);
            const notice = document.getElementById('fileProtocolNotice');
            if (notice) notice.classList.add('hidden');
          } catch (e) {
            alert(`解析 JSON 失败：${e.message}`);
          }
        };
        reader.readAsText(file, 'utf-8');
      });
    }

    const dismissBtn = document.getElementById('dismissNoticeBtn');
    if (dismissBtn) {
      dismissBtn.addEventListener('click', () => {
        const notice = document.getElementById('fileProtocolNotice');
        if (notice) notice.classList.add('hidden');
      });
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initSectorFilter();
    initManualControls();
    updateBeijingClock();
    setInterval(updateBeijingClock, 1000);
    loadData();
  });
})();
