const STATUS_LABELS = {
  completed: '已完成',
  pending: '待处理',
  risk: '风险',
};

const ROUTE_LABELS = {
  home: '首页',
  production: '01 内容生产',
  management: '02 内容管理',
  distribution: '03 内容分发',
  replay: '04 数据回测',
};

const PLATFORM_LABELS = {
  instagram: 'Instagram',
  pinterest: 'Pinterest',
  threads: 'Threads',
  system: 'System',
};

const uiState = {
  managementFilters: {},
  selectedItemId: '',
  modalActionId: '',
};

async function loadSnapshot() {
  const response = await fetch('./data/demo-snapshot.json', { cache: 'no-store' });
  if (!response.ok) {
    throw new Error(`快照读取失败：${response.status} ${response.statusText}`);
  }
  return response.json();
}

function escapeHtml(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

function parseHash() {
  const raw = window.location.hash.replace(/^#\/?/, '');
  const [routePart, queryPart] = raw.split('?');
  const route = routePart || 'home';
  const params = Object.fromEntries(new URLSearchParams(queryPart || ''));
  return { route, params };
}

function setHash(route, params = {}) {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value) search.set(key, value);
  });
  const suffix = search.toString();
  window.location.hash = `#/${route}${suffix ? `?${suffix}` : ''}`;
}

function statusPill(status) {
  const label = STATUS_LABELS[status] || status;
  return `<span class="status-pill status-pill--${status}">${label}</span>`;
}

function availabilityPill(action) {
  const label = action.availability === 'future-live' ? '未来动作' : '只读演示';
  return `<span class="availability-pill" data-availability="${escapeHtml(action.availability)}">${label}</span>`;
}

function metaPill(label) {
  return `<span class="meta-pill">${escapeHtml(label)}</span>`;
}

function buttonAction(action) {
  return `<button class="action-button${action.availability === 'future-live' ? ' action-button--ghost' : ''}" data-action-id="${escapeHtml(action.id)}">${escapeHtml(action.label)}</button>`;
}

function outputCard(output) {
  const media = output.assetPaths.length
    ? output.assetPaths
        .slice(0, 3)
        .map(
          (path) => `
            <div class="asset-strip__frame">
              <img src="${escapeHtml(path)}" alt="${escapeHtml(output.title)} 预览" loading="lazy" />
            </div>
          `
        )
        .join('')
    : `<div class="output-card__media--placeholder">当前产出以文档或链接为主</div>`;
  return `
    <article class="output-card" data-output-id="${escapeHtml(output.id)}">
      <div class="meta-row">
        ${statusPill(output.status)}
        ${metaPill(PLATFORM_LABELS[output.platform] || output.platform)}
        ${metaPill(output.runDate)}
      </div>
      <h3 class="card-title">${escapeHtml(output.title)}</h3>
      <p class="card-copy">${escapeHtml(output.summary)}</p>
      <div class="output-card__media">${media}</div>
      <div class="card-link-row" style="margin-top:16px;">
        <button class="ghost-button" data-output-route="${escapeHtml(output.route)}" data-output-target="${escapeHtml(output.targetId || '')}">查看详情</button>
        ${(output.sourceHrefs || [])
          .map((href, index) => `<a class="link-chip" href="${escapeHtml(href)}" target="_blank" rel="noreferrer">源文件 ${index + 1}</a>`)
          .join('')}
      </div>
    </article>
  `;
}

function moduleCard(module, activeRoute) {
  const number = module.label.split(' ')[0];
  const title = module.label.replace(/^\d+\s+/, '');
  return `
    <button class="module-card ${module.id === activeRoute ? 'is-active' : ''}" data-route="${escapeHtml(module.id)}">
      <span class="module-card__number">${escapeHtml(number)}</span>
      <h3 class="module-card__title">${escapeHtml(title)}</h3>
      <p class="module-card__summary">${escapeHtml(module.summary)}</p>
      <div class="module-card__footer">
        ${statusPill(module.status)}
        <div class="module-counts">
          <span class="module-count">已完成 ${module.counts.completed}</span>
          <span class="module-count">待处理 ${module.counts.pending}</span>
          <span class="module-count">风险 ${module.counts.risk}</span>
        </div>
        <span class="module-card__cta">进入模块</span>
      </div>
    </button>
  `;
}

function renderHome(snapshot) {
  const roadmap = [
    {
      title: '演示重点',
      copy: '证明内容生产、内容管理、手动分发与数据回测已经可以被同一界面串起来，而不是分散在文档与聊天记录里。',
    },
    {
      title: 'MVP 边界',
      copy: '当前刻意保持只读 + 准操作，不做真实写入，不做自动分发，只把真正需要被看见的结构和风险摆出来。',
    },
    {
      title: '下一步系统化',
      copy: '后续会把这个壳体升级成 all-in-one 工厂：统一 brief、统一资产、统一分发、统一数据反馈与策略决策。',
    },
  ];

  const factoryVision = [
    '内容生产：Brief -> Draft -> Cover Variant -> QA',
    '内容管理：标签树、对象库、资产格式与版本流转',
    '内容分发：手动发布过渡到半自动 / 自动发布',
    '数据回测：T+2 / T+24 / 转化信号 / 次轮策略',
  ];

  return `
    <section class="view view-home">
      <div class="hero-grid">
        <article class="hero-card">
          <p class="eyebrow">MeridianJournal / Demo MVP</p>
          <h2 class="hero-card__title">这不是 PPT 式原型。<br />这是内容工厂的第一块真实操作面。</h2>
          <p class="hero-card__lead">
            页面只消费真实仓库产物：内容包、图片资产、replay CSV 与决策模板。当前目标不是“看起来自动化”，而是用最小闭环证明 MeridianJournal 已经有了工厂化的骨架。
          </p>
          <div class="hero-card__footer">
            ${statusPill('completed')}
            ${metaPill(`活跃 campaign · ${snapshot.summary.activeCampaign}`)}
            ${metaPill(`窗口 · ${snapshot.summary.window}`)}
            ${metaPill(`最近更新 · ${snapshot.summary.lastUpdated}`)}
          </div>
        </article>
        <div class="dashboard-stats">
          <article class="stat-card">
            <p class="stat-card__label">Pending</p>
            <p class="stat-card__value">${snapshot.summary.pending}</p>
            <p class="stat-card__note">需要补数据、补回填或补动作的模块数量。</p>
          </article>
          <article class="stat-card">
            <p class="stat-card__label">Risk</p>
            <p class="stat-card__value">${snapshot.summary.risk}</p>
            <p class="stat-card__note">当前阻碍闭环可信度的高优先风险。</p>
          </article>
          <article class="stat-card">
            <p class="stat-card__label">Completed</p>
            <p class="stat-card__value">${snapshot.summary.completed}</p>
            <p class="stat-card__note">已经进入可演示状态的模块数量。</p>
          </article>
          <article class="stat-card">
            <p class="stat-card__label">Snapshot</p>
            <p class="stat-card__value">${escapeHtml(snapshot.generatedAt.slice(11, 16))}</p>
            <p class="stat-card__note">当前页面使用的真实快照生成时间。</p>
          </article>
        </div>
      </div>

      <section class="section">
        <div class="narrative-grid">
          ${roadmap
            .map(
              (entry, index) => `
                <article class="detail-card narrative-card">
                  <p class="eyebrow">0${index + 1}</p>
                  <h3 class="card-title">${escapeHtml(entry.title)}</h3>
                  <p class="card-copy">${escapeHtml(entry.copy)}</p>
                </article>
              `
            )
            .join('')}
        </div>
      </section>

      <section class="section">
        <div class="section-header">
          <div>
            <p class="eyebrow">Overview</p>
            <h3 class="section-title">当前系统状态</h3>
          </div>
          <p class="section-copy">点击 01-04 模块块面进入对应全屏页面，查看当前进度、产出结果与准操作入口。</p>
        </div>
        <div class="module-grid">
          ${snapshot.modules.map((module) => moduleCard(module, 'home')).join('')}
        </div>
      </section>

      <section class="section">
        <div class="section-header">
          <div>
            <p class="eyebrow">Outputs</p>
            <h3 class="section-title">当前产出物</h3>
          </div>
          <p class="section-copy">所有卡片都来自真实内容包、replay CSV 和静态图片资产，不依赖后端服务。</p>
        </div>
        <div class="output-grid">
          ${snapshot.outputs.map(outputCard).join('')}
        </div>
      </section>

      <section class="section">
        <div class="section-header">
          <div>
            <p class="eyebrow">Blockers</p>
            <h3 class="section-title">关键阻塞</h3>
          </div>
          <p class="section-copy">演示时需要正面说明这些风险，它们既是当前限制，也是下一轮产品化的优先接口。</p>
        </div>
        <div class="blocker-grid">
          ${snapshot.blockers
            .map(
              (blocker) => `
                <article class="output-card blocker-item">
                  <div class="meta-row">
                    ${statusPill(blocker.status)}
                  </div>
                  <h3 class="card-title">${escapeHtml(blocker.title)}</h3>
                  <p class="card-copy">${escapeHtml(blocker.detail)}</p>
                </article>
              `
            )
            .join('')}
        </div>
      </section>

      <section class="section">
        <div class="section-header">
          <div>
            <p class="eyebrow">Future System</p>
            <h3 class="section-title">未来的一体化内容工厂</h3>
          </div>
          <p class="section-copy">这次演示页的结构不会被推倒重来，后续会直接沿着相同模块边界升级成可写、可编排、可协同的操作系统。</p>
        </div>
        <div class="roadmap-grid">
          ${factoryVision
            .map(
              (item, index) => `
                <article class="detail-card roadmap-card">
                  <p class="eyebrow">Factory 0${index + 1}</p>
                  <p class="card-copy">${escapeHtml(item)}</p>
                </article>
              `
            )
            .join('')}
        </div>
      </section>
    </section>
  `;
}

function renderPageHeader(route, copy) {
  return `
    <header class="page-header">
      <div>
        <a class="breadcrumb" href="#/home">Home / ${escapeHtml(ROUTE_LABELS[route])}</a>
        <h2 class="page-title">${escapeHtml(ROUTE_LABELS[route])}</h2>
        <p class="page-copy">${escapeHtml(copy)}</p>
      </div>
    </header>
  `;
}

function findItem(snapshot, itemId) {
  return snapshot.items.find((item) => item.contentId === itemId) || null;
}

function productionPackCard(pack, snapshot, focusedItemId) {
  const focused = pack.ig.contentId === focusedItemId || pack.threads.contentId === focusedItemId || pack.pinterest.some((pin) => pin.contentId === focusedItemId);
  const actions = snapshot.actions.filter((action) => action.module === 'production');
  return `
    <article class="panel pack-card ${focused ? 'is-focused' : ''}">
      <div class="pack-card__headline">
        <div>
          <p class="eyebrow">Run ${escapeHtml(pack.runDate)}</p>
          <h3>${escapeHtml(pack.coreAngle)}</h3>
        </div>
        ${focused ? metaPill(`聚焦内容 · ${focusedItemId}`) : metaPill(pack.version)}
      </div>
      <div class="pack-card__metrics">
        <div class="metric">
          <p class="metric__label">Hook</p>
          <p class="metric__value">${escapeHtml(pack.ig.hook)}</p>
        </div>
        <div class="metric">
          <p class="metric__label">CTA</p>
          <p class="metric__value">${escapeHtml(pack.ig.cta || '待强调 CTA')}</p>
        </div>
        <div class="metric">
          <p class="metric__label">Caption</p>
          <p class="metric__value">${escapeHtml(pack.ig.caption)}</p>
        </div>
        <div class="metric">
          <p class="metric__label">Threads 改写</p>
          <p class="metric__value">${escapeHtml(pack.threads.text)}</p>
        </div>
      </div>
      <div>
        <p class="eyebrow">IG 图文预览</p>
        <div class="asset-strip">
          ${pack.ig.assetPaths
            .slice(0, 3)
            .map(
              (path) => `
                <div class="asset-strip__frame">
                  <img src="${escapeHtml(path)}" alt="${escapeHtml(pack.ig.title)} 预览" loading="lazy" />
                </div>
              `
            )
            .join('')}
        </div>
      </div>
      <div>
        <p class="eyebrow">来源文档</p>
        <div class="detail-links">
          <a class="link-chip" href="${escapeHtml(pack.sourceHref)}" target="_blank" rel="noreferrer">打开内容包</a>
          <button class="ghost-button" data-route="management" data-item-id="${escapeHtml(pack.ig.contentId)}">查看对象详情</button>
        </div>
      </div>
      <div class="button-row">
        ${actions.map(buttonAction).join('')}
      </div>
    </article>
  `;
}

function renderProduction(snapshot, params) {
  const focusedItemId = params.item || '';
  const packs = snapshot.views.production.packs || [];
  const focusItem = focusedItemId ? findItem(snapshot, focusedItemId) : null;
  return `
    <section class="view">
      ${renderPageHeader('production', '这里展示的是“已经能连续产出”的证据：topic brief、hook、caption、CTA、图片资产和文档来源都被统一挂在同一条生产链上。')}
      <section class="banner">
        <div class="meta-row">
          ${statusPill(snapshot.modules.find((module) => module.id === 'production').status)}
          ${metaPill(`当前窗口 · ${snapshot.summary.window}`)}
          ${metaPill(`快照生成 · ${snapshot.generatedAt.replace('T', ' ')}`)}
        </div>
        <p class="body-copy">
          ${focusItem ? `当前从首页联动聚焦到内容对象 ${focusItem.contentId}。` : '当前页面用于证明：真实内容包已经可以支撑连续产出，而不是临时拼接的展示材料。'}
        </p>
      </section>
      <div class="pack-grid">
        ${packs.map((pack) => productionPackCard(pack, snapshot, focusedItemId)).join('')}
      </div>
    </section>
  `;
}

function filterItems(items) {
  return items.filter((item) =>
    Object.entries(uiState.managementFilters).every(([group, values]) => {
      if (!values || values.length === 0) return true;
      return values.some((value) => (item.tagValues[group] || []).includes(value));
    })
  );
}

function toggleFilter(group, value) {
  const current = uiState.managementFilters[group] || [];
  uiState.managementFilters[group] = current.includes(value) ? current.filter((entry) => entry !== value) : [...current, value];
}

function clearFilters() {
  uiState.managementFilters = {};
}

function managementDetail(item) {
  if (!item) {
    return `
      <article class="detail-card empty-card">
        <p class="eyebrow">No Selection</p>
        <h3 class="detail-card__title">请选择一个内容对象</h3>
        <p class="body-copy">左侧选择标签，中间选择内容对象后，这里会展示对象元数据、资产、来源文件与当前风险标记。</p>
      </article>
    `;
  }

  return `
    <article class="detail-card">
      <div class="detail-card__header">
        <div>
          <p class="eyebrow">Object Detail</p>
          <h3 class="detail-card__title">${escapeHtml(item.title)}</h3>
        </div>
        ${statusPill(item.status)}
      </div>
      <div class="meta-row" style="margin-bottom:14px;">
        ${metaPill(item.contentId)}
        ${metaPill(PLATFORM_LABELS[item.platform] || item.platform)}
        ${metaPill(item.assetType)}
      </div>
      <div class="detail-grid">
        ${[
          ['content_id', item.contentId],
          ['platform', item.platform],
          ['asset_type', item.assetType],
          ['storage_format', item.storageFormat],
          ['storage_path', item.storagePath],
          ['campaign', item.campaign],
          ['version', item.version],
          ['status', item.workflowStage],
          ['risk_flag', item.riskFlag || 'NONE'],
          ['source_doc', item.sourceDoc],
        ]
          .map(
            ([label, value]) => `
              <div class="detail-meta">
                <p class="detail-meta__label">${escapeHtml(label)}</p>
                <p class="detail-meta__value">${escapeHtml(value)}</p>
              </div>
            `
          )
          .join('')}
      </div>
      <div class="section" style="margin-top:18px;">
        <p class="eyebrow">Narrative</p>
        <p class="body-copy">${escapeHtml(item.narrative.coreAngle)}</p>
        <p class="body-copy"><strong>Hook：</strong>${escapeHtml(item.narrative.hook)}</p>
        <p class="body-copy"><strong>Caption：</strong>${escapeHtml(item.narrative.caption)}</p>
        <p class="body-copy"><strong>CTA：</strong>${escapeHtml(item.narrative.cta)}</p>
      </div>
      <div class="section">
        <p class="eyebrow">Assets</p>
        <div class="asset-gallery">
          ${
            item.assetPaths.length
              ? item.assetPaths
                  .map(
                    (path) => `
                      <div class="asset-gallery__frame ${item.assetType === 'pin' ? 'is-pin' : ''}">
                        <img src="${escapeHtml(path)}" alt="${escapeHtml(item.contentId)} 资产" loading="lazy" />
                      </div>
                    `
                  )
                  .join('')
              : `<div class="asset-placeholder">该对象当前以文案 / 文档 / URL 形式存在，没有独立图片资产。</div>`
          }
        </div>
      </div>
      <div class="section">
        <p class="eyebrow">Linked Sources</p>
        <div class="detail-links">
          ${item.sourceHrefs
            .map((href, index) => `<a class="link-chip" href="${escapeHtml(href)}" target="_blank" rel="noreferrer">打开源文件 ${index + 1}</a>`)
            .join('')}
        </div>
      </div>
    </article>
  `;
}

function renderManagement(snapshot, params) {
  if (params.item) uiState.selectedItemId = params.item;
  const items = filterItems(snapshot.items);
  const selected = items.find((item) => item.contentId === uiState.selectedItemId) || items[0] || null;
  if (selected) uiState.selectedItemId = selected.contentId;
  return `
    <section class="view">
      ${renderPageHeader('management', '这不是素材堆放区，而是内容对象层。标签树让每条内容都带着格式、平台、状态、来源和风险，便于后续走向真正的内容工厂。')}
      <div class="management-layout">
        <article class="list-card">
          <div class="list-card__header">
            <div>
              <p class="eyebrow">Tag Tree</p>
              <h3 class="list-card__title">标签树 / 分组过滤</h3>
            </div>
            <button class="ghost-button" data-clear-filters="true">清空筛选</button>
          </div>
          ${snapshot.tagTree
            .map(
              (group) => `
                <section class="tag-group">
                  <h4 class="tag-group__title">${escapeHtml(group.group)}</h4>
                  <div>
                    ${group.children
                      .map((child) => {
                        const active = (uiState.managementFilters[group.group] || []).includes(child.value);
                        return `<button class="tag-chip ${active ? 'is-active' : ''}" data-filter-group="${escapeHtml(group.group)}" data-filter-value="${escapeHtml(child.value)}">${escapeHtml(child.label)}</button>`;
                      })
                      .join('')}
                  </div>
                </section>
              `
            )
            .join('')}
        </article>

        <article class="list-card">
          <div class="list-card__header">
            <div>
              <p class="eyebrow">Items</p>
              <h3 class="list-card__title">内容对象列表</h3>
            </div>
            ${metaPill(`共 ${items.length} 个对象`)}
          </div>
          <div class="list-stack">
            ${
              items.length
                ? items
                    .map(
                      (item) => `
                        <button class="list-row ${item.contentId === uiState.selectedItemId ? 'is-active' : ''}" data-item-id="${escapeHtml(item.contentId)}">
                          <div class="list-row__title">
                            <h4>${escapeHtml(item.title)}</h4>
                            ${statusPill(item.status)}
                          </div>
                          <div class="list-row__meta">
                            ${metaPill(item.contentId)}
                            ${metaPill(item.platform)}
                            ${metaPill(item.assetType)}
                            ${metaPill(item.workflowStage)}
                          </div>
                        </button>
                      `
                    )
                    .join('')
                : `<div class="empty-card"><p class="body-copy">当前筛选条件下没有命中的内容对象。</p></div>`
            }
          </div>
        </article>

        ${managementDetail(selected)}
      </div>
    </section>
  `;
}

function renderDistribution(snapshot) {
  const distributionModule = snapshot.modules.find((module) => module.id === 'distribution');
  const distributionView = snapshot.views.distribution;
  const actions = snapshot.actions.filter((action) => action.module === 'distribution');
  return `
    <section class="view">
      ${renderPageHeader('distribution', '这个模块故意把“现在还是手动发布”说清楚，同时把未来自动分发真正需要的清单、回填字段和接口边界展示出来。')}
      <div class="distribution-layout">
        <div class="manual-list">
          <article class="banner">
            <div class="meta-row">
              ${statusPill(distributionModule.status)}
              ${metaPill(distributionView.manualMode ? '当前模式 · 手动分发' : '当前模式 · 自动分发')}
            </div>
            <p class="body-copy">MVP 阶段不写平台，不做自动发布。这里保留发布清单与准操作入口，演示时需要明确“自动分发待上线”。</p>
            <div class="button-row">
              ${actions.map(buttonAction).join('')}
            </div>
          </article>
          <article class="list-card">
            <div class="list-card__header">
              <div>
                <p class="eyebrow">Checklist</p>
                <h3 class="list-card__title">手动发布清单</h3>
              </div>
              ${metaPill(`共 ${distributionView.checklist.length} 项`)}
            </div>
            <div class="manual-list">
              ${distributionView.checklist
                .map((item, index) => `<div class="manual-item"><strong>${index + 1}.</strong> ${escapeHtml(item)}</div>`)
                .join('')}
            </div>
          </article>
        </div>
        <article class="list-card">
          <div class="list-card__header">
            <div>
              <p class="eyebrow">Rows</p>
              <h3 class="list-card__title">分发状态与回填结果</h3>
            </div>
            ${metaPill(`对象 ${distributionView.rows.length}`)}
          </div>
          <div class="table-stack">
            ${distributionView.rows
              .map(
                (row) => `
                  <article class="table-row">
                    <div class="table-row__col">
                      <p class="table-row__label">对象</p>
                      <p class="table-row__value"><strong>${escapeHtml(row.contentId)}</strong><br />${escapeHtml(PLATFORM_LABELS[row.platform] || row.platform)}</p>
                    </div>
                    <div class="table-row__col">
                      <p class="table-row__label">发布链接 / 时间</p>
                      <p class="table-row__value">
                        ${
                          row.publishUrl
                            ? `<a href="${escapeHtml(row.publishUrl)}" target="_blank" rel="noreferrer">${escapeHtml(row.publishUrl)}</a>`
                            : '待回填 publish_url'
                        }<br />
                        ${escapeHtml(row.publishTimeLocal || '待回填 publish_time_local')}
                      </p>
                    </div>
                    <div class="table-row__col">
                      <p class="table-row__label">检查点</p>
                      <p class="table-row__value">
                        T+2h ${STATUS_LABELS[row.checkpoints['2h']]}<br />
                        T+24h ${STATUS_LABELS[row.checkpoints['24h']]}
                      </p>
                    </div>
                    <div class="table-row__col">
                      <p class="table-row__label">风险说明</p>
                      <p class="table-row__value">${escapeHtml(row.riskNotes.join(' / '))}</p>
                    </div>
                  </article>
                `
              )
              .join('')}
          </div>
        </article>
      </div>
    </section>
  `;
}

function replayCard(row) {
  return `
    <article class="detail-card">
      <div class="detail-card__header">
        <div>
          <p class="eyebrow">${escapeHtml(PLATFORM_LABELS[row.platform] || row.platform)}</p>
          <h3 class="detail-card__title">${escapeHtml(row.contentId)}</h3>
        </div>
        ${statusPill(row.status)}
      </div>
      <div class="meta-row" style="margin-bottom: 16px;">
        ${metaPill(`workflow · ${row.workflowStage}`)}
      </div>
      <div class="checkpoint-grid">
        ${row.checkpoints
          .map(
            (checkpoint) => `
              <article class="checkpoint">
                <div class="checkpoint__title">
                  <h4>T+${checkpoint.hour}h</h4>
                  ${statusPill(checkpoint.status)}
                </div>
                <div class="checkpoint__meta">
                  <div class="checkpoint__meta-item">
                    <p class="table-row__label">publish_url</p>
                    <p class="table-row__value">${escapeHtml(checkpoint.publishUrl || '缺失')}</p>
                  </div>
                  <div class="checkpoint__meta-item">
                    <p class="table-row__label">impressions</p>
                    <p class="table-row__value">${escapeHtml(checkpoint.impressions || '缺失')}</p>
                  </div>
                  <div class="checkpoint__meta-item">
                    <p class="table-row__label">link_clicks</p>
                    <p class="table-row__value">${escapeHtml(checkpoint.linkClicks || '缺失')}</p>
                  </div>
                  <div class="checkpoint__meta-item">
                    <p class="table-row__label">data_quality_flag</p>
                    <p class="table-row__value">${escapeHtml(checkpoint.dataQualityFlag || 'NONE')}</p>
                  </div>
                </div>
              </article>
            `
          )
          .join('')}
      </div>
    </article>
  `;
}

function renderReplay(snapshot) {
  const replayModule = snapshot.modules.find((module) => module.id === 'replay');
  const actions = snapshot.actions.filter((action) => action.module === 'replay');
  const replayView = snapshot.views.replay;
  return `
    <section class="view">
      ${renderPageHeader('replay', '回测页直接读取真实 replay CSV，把缺失数据、检查点进度、风险标记和下一轮策略建议一起展示，避免“看起来有数据，实际不可决策”。')}
      <div class="replay-layout">
        <div class="checkpoint-stack">
          <article class="banner">
            <div class="meta-row">
              ${statusPill(replayModule.status)}
              ${metaPill(`结论可信度 · ${replayView.confidence}`)}
            </div>
            <p class="body-copy">${escapeHtml(replayView.decision.note)}</p>
            <div class="button-row">
              ${actions.map(buttonAction).join('')}
            </div>
          </article>
          <div class="decision-grid">
            <article class="decision-card">
              <p class="eyebrow">Keep</p>
              <div class="manual-list">
                ${replayView.decision.keep.map((entry, index) => `<div class="manual-item"><strong>${index + 1}.</strong> ${escapeHtml(entry)}</div>`).join('')}
              </div>
            </article>
            <article class="decision-card">
              <p class="eyebrow">Stop</p>
              <div class="manual-list">
                ${replayView.decision.stop.map((entry, index) => `<div class="manual-item"><strong>${index + 1}.</strong> ${escapeHtml(entry)}</div>`).join('')}
              </div>
            </article>
            <article class="decision-card">
              <p class="eyebrow">Test Next</p>
              <div class="manual-list">
                ${replayView.decision.testNext.map((entry, index) => `<div class="manual-item"><strong>${index + 1}.</strong> ${escapeHtml(entry)}</div>`).join('')}
              </div>
            </article>
          </div>
        </div>
        <div class="checkpoint-stack">
          ${replayView.rows.map(replayCard).join('')}
        </div>
      </div>
    </section>
  `;
}

function renderView(snapshot, route, params) {
  switch (route) {
    case 'production':
      return renderProduction(snapshot, params);
    case 'management':
      return renderManagement(snapshot, params);
    case 'distribution':
      return renderDistribution(snapshot);
    case 'replay':
      return renderReplay(snapshot);
    case 'home':
    default:
      return renderHome(snapshot);
  }
}

function renderConsole(snapshot) {
  const { route, params } = parseHash();
  const validRoute = ROUTE_LABELS[route] ? route : 'home';
  const root = document.querySelector('#app');
  root.innerHTML = `
    <div class="console">
      <header class="topbar">
        <div class="brand">
          <p class="eyebrow">MeridianJournal / Content Factory Console</p>
          <h1 class="brand__name">Loop Console</h1>
          <p class="brand__meta">一个用真实仓库产物驱动的演示态操作面：先证明闭环，再升级成 all-in-one 内容工厂系统。</p>
        </div>
        <nav class="route-nav" aria-label="模块导航">
          ${['home', 'production', 'management', 'distribution', 'replay']
            .map(
              (itemRoute, index) => `
                <a class="nav-chip ${itemRoute === validRoute ? 'is-active' : ''}" href="#/${itemRoute}">
                  <span class="nav-chip__number">${itemRoute === 'home' ? '00' : `0${index}`}</span>
                  <span>${escapeHtml(ROUTE_LABELS[itemRoute])}</span>
                </a>
              `
            )
            .join('')}
        </nav>
      </header>
      ${renderView(snapshot, validRoute, params)}
    </div>
  `;

  bindInteractions(snapshot);
}

function openActionModal(snapshot, actionId) {
  uiState.modalActionId = actionId;
  const action = snapshot.actions.find((entry) => entry.id === actionId);
  const modalRoot = document.querySelector('#modal-root');
  if (!action) {
    modalRoot.innerHTML = '';
    return;
  }
  modalRoot.innerHTML = `
    <div class="modal-backdrop" data-close-modal="true">
      <div class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
        <div class="modal__header">
          <div>
            <p class="eyebrow">Action / ${escapeHtml(action.module)}</p>
            <h2 class="modal__title" id="modal-title">${escapeHtml(action.label)}</h2>
          </div>
          ${availabilityPill(action)}
        </div>
        <p class="modal__copy">${escapeHtml(action.message)}</p>
        <div class="modal__footer">
          <button class="ghost-button" data-close-modal="true">关闭</button>
        </div>
      </div>
    </div>
  `;
}

function closeModal() {
  uiState.modalActionId = '';
  document.querySelector('#modal-root').innerHTML = '';
}

function bindInteractions(snapshot) {
  document.querySelectorAll('[data-route]').forEach((node) => {
    node.addEventListener('click', (event) => {
      const route = event.currentTarget.getAttribute('data-route');
      if (route) setHash(route);
    });
  });

  document.querySelectorAll('[data-action-id]').forEach((node) => {
    node.addEventListener('click', (event) => {
      const actionId = event.currentTarget.getAttribute('data-action-id');
      if (actionId) openActionModal(snapshot, actionId);
    });
  });

  document.querySelectorAll('[data-output-route]').forEach((node) => {
    node.addEventListener('click', (event) => {
      const route = event.currentTarget.getAttribute('data-output-route');
      const targetId = event.currentTarget.getAttribute('data-output-target');
      if (!route) return;
      if (targetId) {
        const nextRoute = route === 'production' ? 'management' : route;
        setHash(nextRoute, { item: targetId });
      } else {
        setHash(route);
      }
    });
  });

  document.querySelectorAll('[data-item-id]').forEach((node) => {
    node.addEventListener('click', (event) => {
      const contentId = event.currentTarget.getAttribute('data-item-id');
      if (!contentId) return;
      uiState.selectedItemId = contentId;
      renderConsole(snapshot);
    });
  });

  document.querySelectorAll('[data-filter-group]').forEach((node) => {
    node.addEventListener('click', (event) => {
      const group = event.currentTarget.getAttribute('data-filter-group');
      const value = event.currentTarget.getAttribute('data-filter-value');
      if (!group || !value) return;
      toggleFilter(group, value);
      renderConsole(snapshot);
    });
  });

  document.querySelectorAll('[data-clear-filters]').forEach((node) => {
    node.addEventListener('click', () => {
      clearFilters();
      renderConsole(snapshot);
    });
  });

  document.querySelectorAll('[data-close-modal]').forEach((node) => {
    node.addEventListener('click', (event) => {
      if (event.target === event.currentTarget || event.currentTarget.hasAttribute('data-close-modal')) {
        closeModal();
      }
    });
  });
}

async function bootstrap() {
  const root = document.querySelector('#app');
  try {
    const snapshot = await loadSnapshot();
    window.addEventListener('hashchange', () => renderConsole(snapshot));
    if (!window.location.hash) {
      setHash('home');
    } else {
      renderConsole(snapshot);
    }
  } catch (error) {
    root.innerHTML = `
      <div class="error-screen">
        <p class="boot-screen__eyebrow">MeridianJournal / Demo Error</p>
        <h1>演示快照尚未准备好</h1>
        <p>${escapeHtml(error.message)}</p>
        <p>请先运行 <code>python3 meridianjournal/demo/loop-console/scripts/build_snapshot.py</code>，然后通过本地静态服务重新打开页面。</p>
      </div>
    `;
  }
}

bootstrap();
